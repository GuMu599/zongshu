"""研究计划层：把「一个领域 + 一句要求」变成可校验、可预算、可续跑的联网作业。

分工按第一性原理定死：检索式与意图由作者（或 agent）写进计划文件，本模块不猜主题、
不内置任何模型调用，只做四件事——
  * 校验计划：字段缺失、side 非法、预算非正一律拒绝执行，绝不静默降级；
  * 预估成本：按实测单价算美元与秒数，超预算立即熔断并保留已完成部分；
  * 落盘检索切片：写成与 litreview_out/rows/ 完全同构的 {"meta","rows"}，review 零改动可吃；
  * 预取全文：闸门放行 -> 按主机分批 -> fetch 四重校验进 litreview_cache/。

实测单价（2026-11-20，keyed）：带 search= 的查询 $0.001/次、约 3 秒；纯 filter $0.0001。
"""

import json
import os
import time
from collections import Counter, OrderedDict
from concurrent.futures import ThreadPoolExecutor

from . import config as C
from . import fetch
from . import gate
from . import search

COST_SEARCH_USD = 0.001
PDF_SECS_MEDIAN = 12.0
SORTS = ("relevance_score:desc", "cited_by_count:desc", "publication_date:desc")
REQUIRED = ("topic", "cell", "queries")


class PlanError(Exception):
    pass


def plans_dir():
    return os.path.join(C.OUT, "plans")


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def validate(plan):
    """返回错误列表；空列表代表可执行。计划写错就拒绝，不带病跑网络。"""
    errs = []
    for k in REQUIRED:
        if not plan.get(k):
            errs.append("缺少必填字段 %s" % k)
    if not errs and str(plan.get("topic", "")) == str(plan.get("cell", "")):
        errs.append("cell 要与 topic 区分：cell 是落盘切片名（建议加 主题- 前缀），"
                    "避免与 40 个学科切片混名")
    for i, q in enumerate(plan.get("queries") or []):
        if not (q.get("q") or "").strip():
            errs.append("queries[%d].q 为空" % i)
        if q.get("side") not in ("en", "zh"):
            errs.append("queries[%d].side 必须是 en 或 zh（当前 %r）" % (i, q.get("side")))
        if q.get("sort", SORTS[0]) not in SORTS:
            errs.append("queries[%d].sort 只认 %s" % (i, " / ".join(SORTS)))
        since = q.get("since")
        if since is not None and not (1900 < int(since) < 2100):
            errs.append("queries[%d].since 不是年份" % i)
        flt = q.get("filter")
        if flt is not None and (not isinstance(flt, str) or "\n" in flt or not flt.strip()):
            errs.append("queries[%d].filter 必须是非空单行字符串（如 type:review）" % i)
    sides = {q.get("side") for q in (plan.get("queries") or [])}
    if errs == [] and "zh" in sides and "en" not in sides:
        errs.append("只有中文检索式：英文覆盖通常更高，必须两条腿都下（除非 topic 本身就是中文专题）")
    b = plan.get("budget") or {}
    if b and (float(b.get("max_usd", 0)) <= 0 or float(b.get("max_secs", 0)) <= 0):
        errs.append("budget.max_usd 与 budget.max_secs 必须是正数")
    smp = plan.get("sample") or {}
    if smp.get("limit", 1) < 1:
        errs.append("sample.limit 至少 1 条")
    return errs


def estimate(plan):
    """跑之前先把钱与秒说出来：这是现场演示能不能依赖的唯一依据。"""
    qs = plan.get("queries") or []
    smp = plan.get("sample") or {}
    n_pdf = int(smp.get("hosts", 4)) * int(smp.get("per_host", 5))
    usd = len(qs) * COST_SEARCH_USD
    secs = len(qs) * 3.5 + n_pdf * PDF_SECS_MEDIAN / max(1, int(smp.get("workers", 8)))
    return {"queries": len(qs), "per_page": [q.get("per_page", 100) for q in qs],
            "max_usd": round(usd, 4), "est_secs": round(secs, 1),
            "pdf_targets": n_pdf,
            "floor_usd": C.BUDGET_FLOOR_USD}


def rows_path(cell, side):
    return os.path.join(C.OUT, "rows", "%s__%s.json" % (cell, side))


def _load_slice(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def _already_fetched(path, query):
    """续跑：同名切片里已经下过这条检索式就不再花钱（多检索式合并落盘，见 fetch_rows）。"""
    if not os.path.exists(path):
        return None
    try:
        with open(path, encoding="utf-8") as f:
            blob = json.load(f)
    except Exception:
        return None
    meta = blob.get("meta") or {}
    qs = meta.get("queries") if isinstance(meta.get("queries"), list) else [meta.get("query")]
    if query in [x for x in (qs or []) if x] and (blob.get("rows") or []):
        return blob
    return None


def _merge_blob(old, query, rows, meta):
    """同一 cell/side 的多条检索式合并成一份切片：不覆盖、按 id 去重、把检索式清单记进 meta。

    实测踩过：一个语种写 4 条检索式，只有最后一条留在盘上，前三条的结果被覆盖——
    「检索到的论文有限」有一半是这么来的。
    """
    if not old or not old.get("rows"):
        meta["queries"] = [query]
        return rows, meta
    seen = {w.get("id") or w.get("doi") for w in old["rows"]}
    merged = list(old["rows"])
    for w in rows:
        k = w.get("id") or w.get("doi")
        if k and k not in seen:
            seen.add(k)
            merged.append(w)
    prev = (old.get("meta") or {}).get("queries")
    if not isinstance(prev, list):
        prev = [(old.get("meta") or {}).get("query")]
    meta["queries"] = [x for x in (prev or []) if x] + [query]
    meta["merged_rows"] = len(old["rows"])
    meta["n_returned"] = len(merged)
    return merged, meta


def fetch_rows(plan, quiet=False):
    """按计划下检索式，落成 review 能直接吃的切片；逐式落盘，熔断时不丢已完成部分。"""
    os.makedirs(os.path.join(C.OUT, "rows"), exist_ok=True)
    budget = plan.get("budget") or {}
    max_usd = float(budget.get("max_usd") or 1.0)
    max_secs = float(budget.get("max_secs") or 600.0)
    t0 = time.time()
    metas, reused = [], 0
    for i, q in enumerate(plan["queries"]):
        spent = C.LAST["spend_usd"] or 0.0
        if spent + COST_SEARCH_USD > max_usd:
            raise PlanError("预算熔断：已花 $%.4f / 上限 $%.4f，停在第 %d 条检索式"
                            % (spent, max_usd, i + 1))
        if time.time() - t0 > max_secs:
            raise PlanError("时限熔断：%.0fs / 上限 %.0fs" % (time.time() - t0, max_secs))
        path = rows_path(plan["cell"], q["side"])
        old = _already_fetched(path, q["q"])
        if old:
            reused += 1
            metas.append(dict(old["meta"], reused=True))
            if not quiet:
                print("  复用 %-10s %-26s（零花费）" % (q["side"], q["q"][:26]))
            continue
        rows, meta = search.works(q["q"], side=q["side"], disc=None,
                                  per_page=int(q.get("per_page", 100)),
                                  sort=q.get("sort", SORTS[0]), since=q.get("since"),
                                  extra_filter=q.get("filter") or "")
        meta["disc"] = plan["cell"]
        meta["cell"] = plan["cell"]
        meta["topic"] = plan["topic"]
        meta["filter"] = q.get("filter") or ""
        meta["intent"] = plan.get("intent") or {}
        meta["requirement"] = plan.get("requirement", "")
        old = _load_slice(path)
        rows, meta = _merge_blob(old, q["q"], rows, meta)
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"meta": meta, "rows": rows}, f, ensure_ascii=False)
        metas.append(meta)
        if not quiet:
            print("  %-2s %-34s n=%3d 有pdf_url=%3d 有摘要=%3d  累计 $%.4f" % (
                q["side"], q["q"][:34], meta["n_returned"],
                sum(1 for w in rows if gate.pdf_url(w)),
                sum(1 for w in rows if gate.abstract_text(w)),
                C.LAST["spend_usd"] or 0.0))
    return metas, reused


def pick_tasks(rows, hosts=6, per_host=4):
    """闸门先筛，再按主机轮转取样：单主机堆几十条对综述没有意义。"""
    by_host = OrderedDict()
    for w in rows:
        gr = gate.screen(w)
        if gr.tier != "fulltext" or not gr.url:
            continue
        by_host.setdefault(gr.host, []).append({"url": gr.url, "route": gr.route,
                                                "doi": w.get("doi") or "",
                                                "referer": w.get("id") or "",
                                                "meta": {"work": w.get("id"),
                                                         "title": w.get("title")}})
    ordered = sorted(by_host.items(), key=lambda kv: -len(kv[1]))[:hosts]
    tasks = []
    for k in range(per_host):
        for _h, lst in ordered:
            if k < len(lst):
                tasks.append(lst[k])
    return tasks, {h: len(v) for h, v in by_host.items()}


def grab(plan, quiet=False):
    """下载 + 四重校验，只把 verdict=ok 且正文达标的算作可用全文。"""
    smp = plan.get("sample") or {}
    pol = C.FetchPolicy(deadline=float(smp.get("deadline", 90.0)),
                        workers=int(smp.get("workers", 8)))
    rows = []
    for q in plan["queries"]:
        p = rows_path(plan["cell"], q["side"])
        if os.path.exists(p):
            rows.extend(load(p).get("rows") or [])
    seen, uniq = set(), []
    for w in rows:
        wid = w.get("id") or w.get("doi")
        if wid and wid not in seen:
            seen.add(wid)
            uniq.append(w)
    tasks, host_pool = pick_tasks(uniq, int(smp.get("hosts", 6)), int(smp.get("per_host", 4)))
    t0 = time.time()
    res = []
    if tasks:
        with ThreadPoolExecutor(max_workers=pol.workers) as ex:
            res = list(ex.map(lambda t: fetch.fetch(t, pol), tasks))
    verdicts = Counter(r.get("verdict", "error") for r in res)
    usable = sum(1 for r in res if r.get("verdict") == "ok"
                 and (r.get("text_len") or 0) >= fetch.MIN_TEXT)
    rep = {"cell": plan["cell"], "topic": plan["topic"], "impl": fetch.IMPL,
           "pool": len(uniq), "gate_pdf_candidates": sum(host_pool.values()),
           "hosts_seen": len(host_pool), "tried": len(res), "verdicts": dict(verdicts),
           "usable_fulltext": usable, "secs": round(time.time() - t0, 1),
           "spend_usd": round(C.LAST["spend_usd"] or 0.0, 4), "at": C.now_iso()}
    d = os.path.join(plans_dir(), plan["cell"])
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "fetch_report.json"), "w", encoding="utf-8") as f:
        json.dump(rep, f, ensure_ascii=False, indent=1)
    if not quiet:
        print("  下载 %d 条：%s ｜ 可用全文 %d ｜ %.0fs" % (
            rep["tried"], " ".join("%s=%d" % kv for kv in sorted(verdicts.items())),
            usable, rep["secs"]))
    return rep


def run(path, dry=False, do_grab=True, quiet=False):
    plan = load(path)
    errs = validate(plan)
    if errs:
        raise PlanError("计划不可执行：\n  - " + "\n  - ".join(errs))
    est = estimate(plan)
    d = os.path.join(plans_dir(), plan["cell"])
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "plan.json"), "w", encoding="utf-8") as f:
        json.dump({"plan": plan, "estimate": est}, f, ensure_ascii=False, indent=1)
    print("计划：%s ｜ %s" % (plan["topic"], plan["requirement"] or "（未写要求原文）"))
    print("预估：检索 %d 次 ≤ $%.4f ｜ 全文目标 %d 篇 ≈ %.0fs ｜ 熔断线 $%.4f / %.0fs" % (
        est["queries"], est["max_usd"], est["pdf_targets"], est["est_secs"],
        float((plan.get("budget") or {}).get("max_usd") or 1.0),
        float((plan.get("budget") or {}).get("max_secs") or 600.0)))
    if dry:
        print("--dry：未发起任何网络请求。")
        return {"plan": plan, "estimate": est}
    metas, reused = fetch_rows(plan, quiet)
    out = {"plan": plan, "estimate": est, "metas": metas, "reused": reused}
    if do_grab:
        out["fetch"] = grab(plan, quiet)
    print("下一步：python -m litreview review --cell %s --limit %d" % (
        plan["cell"], int((plan.get("sample") or {}).get("limit", 40))))
    return out
