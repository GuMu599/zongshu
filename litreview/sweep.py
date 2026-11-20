"""全学科实测扫描：检索 → 闸门 → 抽样下载 → 证据探针 → 逐科落盘（可断点续跑）。

产出矩阵里每个数字都写清分母：
  名义pdf%   = 有 pdf_url 的条数 / 检索返回条数（未过闸门，只是"看起来可得"）
  闸门剔除%  = 被下载前剔除的条数 / 有 pdf_url 的条数（已知 403 主机、pdf_url 实为 HTML）
  可及率%    = Σ(抽样主机份额 × 该主机 verdict=ok 率) / 抽样覆盖份额（主机级，未过闸门的算 0）
  可核验全文% = 同上但只算通过四重校验且抽到正文的；分母是"检索返回条数"
  抽样       = 抽了几条、其中几条是新鲜下载（cached=否）——缓存命中不算本轮实测
"""

import json
import os
import time
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed

from . import config as C
from . import disciplines as D
from . import evidence
from . import fetch
from . import gate
from . import search

STATE = os.path.join(C.OUT, "sweep_state.json")
REP = os.path.join(C.OUT, "host_reputation.json")
TABLE = os.path.join(C.OUT, "coverage_matrix.txt")
LOG = os.path.join(C.OUT, "sweep_log.txt")
MIN_CHARS = 400
VERDICT_KEYS = ("ok", "blocked", "not_pdf", "partial", "scanned", "error")


def merge_rep(cell, per_host):
    """把本轮主机级实测结论回灌闸门名单（按 学科|侧 幂等，重跑不重复计数）。"""
    try:
        with open(REP, encoding="utf-8") as f:
            rep = json.load(f)
    except Exception:
        rep = {}
    if not isinstance(rep, dict):
        rep = {}
    for h, v in (per_host or {}).items():
        e = rep.get(h)
        if not isinstance(e, dict) or not isinstance(e.get("cells"), dict):
            e = {"cells": {}}
        e["cells"][cell] = dict(v.get("verdicts") or {}, n=v.get("n", 0))
        tot = {"n": 0}
        tot.update({k: 0 for k in VERDICT_KEYS})
        for c in e["cells"].values():
            tot["n"] += c.get("n", 0)
            for k in VERDICT_KEYS:
                tot[k] += c.get(k, 0)
        e.update(tot)
        e["cells_seen"] = sorted(e["cells"])
        rep[h] = e
    tmp = REP + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(rep, f, ensure_ascii=False, indent=1)
    os.replace(tmp, REP)
    return rep


def load_state():
    try:
        with open(STATE, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def save_state(st):
    tmp = STATE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(st, f, ensure_ascii=False, indent=1)
    os.replace(tmp, STATE)


class Log:
    def __init__(self, echo=True):
        self.echo = echo
        self.f = open(LOG, "a", encoding="utf-8")

    def __call__(self, s):
        line = "[%s] %s" % (time.strftime("%H:%M:%S"), s)
        self.f.write(line + "\n")
        self.f.flush()
        if self.echo:
            try:
                print(line, flush=True)
            except UnicodeEncodeError:
                print(line.encode("ascii", "ignore").decode(), flush=True)


def bucket(rows, screened):
    """按主机聚合同一条检索结果里"有直达 PDF"的条目。"""
    by_host = defaultdict(list)
    tiers = Counter()
    skip = Counter()
    for w, g in zip(rows, screened):
        tiers[g.tier] += 1
        if g.tier == "skip":
            skip[g.kind or "未归类"] += 1
        if g.url and g.tier in ("fulltext",):
            by_host[g.host or "?"].append((w, g))
    return by_host, tiers, skip


def _probe_line(doc):
    """挑一句"够长且像正文"的行，判定逻辑见 evidence.best_line（中文换行早，
    只按拉丁字符数卡阈值会把中文正文全滤掉，实测 5 页短文 zh 候选 0 条）。"""
    return evidence.best_line(doc.pages)  # (1-based 页码, 行文本)


def span_probe(r):
    """从已通过的全文里真取一句再回查定位——证明 span 级证据成立，而不只是文件下载成功。"""
    try:
        doc = evidence.load(r, r.get("title", ""))
    except Exception as e:
        return {"ok": False, "err": "%s: %s" % (type(e).__name__, str(e)[:70])}
    if doc is None:
        return {"ok": False, "err": "全文未装载"}
    src, line = _probe_line(doc)
    if not line:
        return {"ok": False, "err": "无可引用的完整行", "pages": doc.n_pages, "chars": doc.chars}
    hits, how = doc.locs(line)
    return {"ok": bool(hits) and src in hits, "found": bool(hits),
            "page": hits[0] if hits else 0, "expect_page": src, "n_hits": len(hits),
            "how": how, "chars": doc.chars, "quote": line[:60],
            "pages": doc.n_pages if doc.kind == "pdf" else len(doc.pages)}


def run_one(disc, side, args, pol, log):
    reuse = load_rows(disc.name, side) if getattr(args, "from_rows", False) else None
    if reuse:
        rows, meta = reuse  # 离线复判：检索切片沿用首次落盘的 meta，不再二次花钱、不引入新的检索抖动
    else:
        rows, meta = search.works(disc.en if side == "en" else disc.zh, side=side, disc=disc,
                                  per_page=args.per_page, sort=args.sort)
        dump_rows(disc.name, side, rows, meta)
    screened = [gate.screen(w, year_now=args.year) for w in rows]
    by_host, tiers, skip = bucket(rows, screened)
    ranked = sorted(by_host.items(), key=lambda kv: -len(kv[1]))[:args.hosts]

    tasks, hosts = [], []
    for h, items in ranked:
        hosts.append({"host": h, "share": len(items), "sampled": min(len(items), args.per_host)})
        for w, g in items[:args.per_host]:
            loc = w.get("best_oa_location") or {}
            a = gate.abstract_text(w)[:4000]
            tasks.append({"url": g.url, "route": g.route, "doi": w.get("doi") or "",
                          "referer": loc.get("landing_page_url") or "",
                          "meta": {"host": h, "work": w.get("id"), "doi": w.get("doi") or "",
                                   "title": (w.get("title") or "")[:90],
                                   "year": w.get("publication_year"),
                                   "cited": w.get("cited_by_count") or 0,
                                   "has_abstract": bool(a), "abstract": a,
                                   "low_signal": g.low_signal}})

    results = []
    if tasks:
        with ThreadPoolExecutor(max_workers=pol.workers) as ex:
            futs = {ex.submit(fetch.fetch, t, pol): t for t in tasks}
            for fu in as_completed(futs):
                try:
                    results.append(fu.result())
                except Exception as e:
                    # 线程内异常也要归位到该主机，否则高份额主机会被当成"零成功"压低可及率
                    m = dict(futs[fu].get("meta") or {})
                    m.update({"url": futs[fu].get("url"), "route": futs[fu].get("route") or "pdf",
                              "verdict": "error", "fresh": True, "path": "", "pages": 0,
                              "text_len": 0, "bytes": 0,
                              "error": "worker %s: %s" % (type(e).__name__, str(e)[:150])})
                    results.append(m)

    per_host = defaultdict(lambda: {"n": 0, "v": Counter(), "cached": 0, "text_ok": 0})
    for r in results:
        h = r.get("host") or "?"
        ph = per_host[h]
        ph["n"] += 1
        ph["v"][r.get("verdict", "error")] += 1
        ph["cached"] += 1 if not r.get("fresh") else 0
        ph["text_ok"] += 1 if r.get("verdict") == "ok" and (r.get("text_len") or 0) >= MIN_CHARS else 0

    probes = []
    for r in [x for x in results if x.get("verdict") == "ok"][:args.span_probes]:
        p = span_probe(r)
        p["title"] = r.get("title", "")
        probes.append(p)

    nominal = sum(1 for w, g in zip(rows, screened) if g.url)
    ok_expect = text_expect = 0.0
    sampled_share = unsampled_share = 0
    uncovered = []
    for hh in hosts:
        h, s = hh["host"], hh["share"]
        ph = per_host.get(h)
        if not ph or not ph["n"]:
            unsampled_share += s
            uncovered.append(h)
            continue
        sampled_share += s
        ok_expect += s * ph["v"]["ok"] / ph["n"]
        text_expect += s * ph["text_ok"] / ph["n"]
    covered = sampled_share
    n = meta["n_returned"]
    low_signal = sum(1 for g in screened if g.low_signal)
    samples = [{"work": r.get("work"), "title": r.get("title"), "doi": r.get("doi"),
                "host": r.get("host"), "route": r.get("route") or "pdf", "url": r.get("url"),
                "path": r.get("path"), "verdict": r.get("verdict"), "fresh": r.get("fresh"),
                "pages": r.get("pages") or 0, "text_len": r.get("text_len") or 0,
                "bytes": r.get("bytes") or 0, "secs": r.get("secs"),
                "error": (r.get("error") or "")[:170], "year": r.get("year"),
                "cited": r.get("cited"), "has_abstract": r.get("has_abstract"),
                "abstract": r.get("abstract") or "", "low_signal": r.get("low_signal")}
               for r in results]
    return {
        "samples": samples,
        "signature": "",
        "impl": fetch.IMPL,
        "disc": disc.name, "side": side, "query": meta["query"], "validated": disc.validated,
        "sort": meta["sort"], "since": meta["since"], "per_page": args.per_page,
        "n": n,
        "nominal_pdf": nominal, "nominal_pdf_pct": round(100.0 * nominal / n, 1) if n else 0.0,
        "tiers": dict(tiers), "gate_skip": dict(skip), "gate_skip_pct": skip_pct(skip, nominal),
        "low_signal_zh": low_signal,
        "hosts": hosts,
        "sampled": len(results),
        "sampled_fresh": sum(1 for r in results if r.get("fresh")),
        "sampled_share": sampled_share, "unsampled_share": unsampled_share,
        "uncovered_hosts": uncovered,
        "verdicts": dict(Counter(r.get("verdict", "error") for r in results)),
        "per_host": {h: {"n": v["n"], "verdicts": dict(v["v"]), "cached": v["cached"],
                         "text_ok": v["text_ok"]} for h, v in per_host.items()},
        "reach_pct": round(100.0 * ok_expect / covered, 1) if covered else 0.0,
        "text_pct": round(100.0 * text_expect / covered, 1) if covered else 0.0,
        "fulltext_share_pct": round(100.0 * text_expect / n, 1) if n else 0.0,
        "span_probes": probes,
        "abstract_pct": round(100.0 * tiers.get("abstract", 0) / n, 1) if n else 0.0,
        "usd_left": meta.get("usd_left"),
        "spend_usd": round(meta.get("spend_usd") or 0, 4),
        "attempts": meta.get("attempts"),
        "ts": C.now_iso(),
        "errors": [{"host": r.get("host"), "verdict": r.get("verdict"),
                    "err": (r.get("error") or "")[:110]}
                   for r in results if r.get("verdict") != "ok"][:8],
    }


def skip_pct(skip, nominal):
    return round(100.0 * sum(skip.values()) / nominal, 1) if nominal else 0.0


def signature(args):
    s = "sort=%s per_page=%d hosts=%d per_host=%d deadline=%d" % (
        args.sort, args.per_page, args.hosts, args.per_host, int(args.deadline))
    if getattr(args, "from_rows", False):
        s += " rows=复用首次落盘切片"
    return s


def run(discs, args):
    pol = C.FetchPolicy(deadline=args.deadline, workers=args.workers)
    log = Log(echo=not args.quiet)
    st = load_state()
    sig = signature(args)
    # 快照：本轮所有学科用同一份主机信誉判定，跑完再回灌，避免同一张矩阵前后口径不一致
    rep = gate.load_reputation(REP)
    log("sweep 开始：%d 个学科 × 中英 = %d 次检索 | %s | 并发 %d | 主机信誉 %d 条" %
        (len(discs), 2 * len(discs), sig, pol.workers, len(rep)))
    for disc in discs:
        for side in ("en", "zh"):
            key = "%s|%s" % (disc.name, side)
            old = st.get(key)
            if old and old.get("signature") == sig and not args.force:
                log("跳过 %s（口径一致，已实测）" % key)
                continue
            try:
                row = run_one(disc, side, args, pol, log)
            except search.SearchError as e:
                log("检索失败 %s: %s" % (key, e))
                continue
            except Exception as e:
                log("异常 %s: %s: %s" % (key, type(e).__name__, e))
                continue
            row["signature"] = sig
            st[key] = row
            try:
                save_state(st)
                merge_rep(key, row["per_host"])
            except Exception as e:
                # 记账失败不能带走已完成的实测：结果已在内存，下一科会再试一次
                log("落盘异常 %s: %s: %s" % (key, type(e).__name__, e))
            v = row["verdicts"]
            log("%-10s %s n=%d 名义pdf%5.1f%% 剔除%5.1f%% 抽样%d(新鲜%d) ok=%d partial=%d blocked=%d "
                "not_pdf=%d scanned=%d err=%d -> 可及%5.1f%% 可核验全文%5.1f%% 余额$%s" %
                (disc.name, side, row["n"], row["nominal_pdf_pct"], row["gate_skip_pct"],
                 row["sampled"], row["sampled_fresh"], v.get("ok", 0), v.get("partial", 0),
                 v.get("blocked", 0), v.get("not_pdf", 0), v.get("scanned", 0), v.get("error", 0),
                 row["reach_pct"], row["fulltext_share_pct"], row["usd_left"]))
        render(st, sig)
    render(st, sig)
    log("-> %s" % TABLE)
    return st


def tier_of(row):
    """这一侧在产品里能承诺到哪一档证据。阈值固定写在表注里，任何人可复算：
    全文占检索% >=25 -> 全文级；>=10 -> 全文偏少；摘要% >=50 -> 摘要级；否则只够参考文献级。"""
    if not row:
        return "未测"
    ft, ab = row.get("fulltext_share_pct", 0), row.get("abstract_pct", 0)
    if ft >= 25:
        return "全文级"
    if ft >= 10:
        return "全文偏少"
    return "摘要级" if ab >= 50 else "参考文献级"


def ranked(st):
    """把 80 个单元格压成一张"选哪个学科当主打"的排序表。

    `综合可核验%` = (en 全文占检索% + zh 全文占检索%) / 2，分母都是各自 n=100 的检索切片；
    它只回答"能不能拿到可核查全文"，不回答"这个学科好不好"。
    """
    lines = ["", "=" * 104,
             "学科主打排序（按中英可核验全文占比均值）  分母=各科 top-100 检索切片（relevance 排序）",
             "=" * 104,
             "%-11s | %6s %6s %6s | %6s %6s %6s | %7s %6s %-14s %s" %
             ("学科", "en全文%", "en可及%", "en摘要%", "zh全文%", "zh可及%", "zh摘要%",
              "综合可核验%", "zh水刊%", "建议档 en/zh", "状态")]
    rows = []
    for d in D.DISCIPLINES:
        en, zh = st.get("%s|en" % d.name), st.get("%s|zh" % d.name)
        if not en and not zh:
            continue
        e_ft = en["fulltext_share_pct"] if en else None
        z_ft = zh["fulltext_share_pct"] if zh else None
        avg = round((e_ft + z_ft) / 2, 1) if e_ft is not None and z_ft is not None else None
        z_low = round(100.0 * zh["low_signal_zh"] / zh["n"], 1) if zh and zh["n"] else None
        rows.append((avg if avg is not None else -1, d, en, zh, e_ft, z_ft, z_low))
    rows.sort(key=lambda t: -t[0])
    for avg, d, en, zh, e_ft, z_ft, z_low in rows:
        f = lambda v: "%6.1f" % v if v is not None else "     -"
        lines.append("%-11s | %s %s %s | %s %s %s | %8s %8s %-14s %s" %
                     (d.name,
                      f(e_ft), f(en["reach_pct"]) if en else "     -",
                      f(en["abstract_pct"]) if en else "     -",
                      f(z_ft), f(zh["reach_pct"]) if zh else "     -",
                      f(zh["abstract_pct"]) if zh else "     -",
                      "%.1f" % avg if avg >= 0 else "-",
                      "%.1f" % z_low if z_low is not None else "-",
                      "%s/%s" % (tier_of(en), tier_of(zh)),
                      "已实测" if d.validated else "首轮"))
    lines.append("-" * 104)
    lines.append("注：可及率分母是抽样主机覆盖的份额（每主机抽样 2 条，属量级估计）；"
                 "综合值低不代表学科没文献，只代表公开 OA 池里拿不到可核查全文。")
    lines.append("建议档阈值（固定，可复算）：全文占检索%>=25 全文级；>=10 全文偏少；"
                 "否则摘要%>=50 摘要级，再否则只够参考文献级。摘要级只允许结论级引用，细节需预置全文库。")
    return "\n".join(lines)


def render(st, sig):
    order = [(d.name, s) for d in D.DISCIPLINES for s in ("en", "zh")]
    imps = dict(Counter(str(r.get("impl", "pre-stamp")) for r in st.values()))
    sigs = dict(Counter(str(r.get("signature") or "?") for r in st.values()))
    ts = sorted(str(r.get("ts") or "") for r in st.values())
    lines = ["", "=" * 118,
             "各学科实测覆盖率矩阵  口径: %s  （可及率/全文占比分母见 sweep.py 文档）" % sig,
             "各行口径分布: %s" % (sigs or "无行"),
             "实测时间区间: %s ~ %s" % (ts[0][:19] if ts else "-", ts[-1][:19] if ts else "-"),
             "判定实现版本分布: %s（当前版本由 fetchtest 自证四类互斥；多版本时用 sweep --force 统一重跑）" % (imps or "无行"),
             "=" * 118]
    head = ("%-11s %-3s %5s %8s %8s %7s %7s %9s %9s %8s %6s %s" %
            ("学科", "侧", "n", "名义pdf%", "剔除%", "抽样", "新鲜", "可及率%", "可核验%", "全文占检索%",
             "摘要档%", "span探针"))
    lines.append(head)
    lines.append("-" * 118)
    for key in order:
        r = st.get("%s|%s" % key)
        if not r:
            continue
        pr = r.get("span_probes") or []
        prs = "%d/%d" % (sum(1 for p in pr if p.get("ok")), len(pr))
        lines.append("%-11s %-3s %5d %8.1f %8.1f %7d %7d %9.1f %9.1f %10.1f %6.1f %s%s" %
                     (r["disc"], r["side"], r["n"], r["nominal_pdf_pct"], r["gate_skip_pct"],
                      r["sampled"], r["sampled_fresh"], r["reach_pct"], r["text_pct"],
                      r["fulltext_share_pct"], r["abstract_pct"], prs,
                      "" if r.get("validated") else "  (首轮)"))
        # 逐行口径：抽样明细（份额×抽样条数×ok×新鲜），每主机仅抽 2 条时可及率只是量级估计
        ph = r.get("per_host") or {}
        parts = []
        for hh in r.get("hosts") or []:
            v = ph.get(hh["host"]) or {"n": 0, "verdicts": {}, "cached": 0}
            parts.append("%s 份额%d/抽样%d ok%d 新鲜%d" %
                         (hh["host"][:26], hh["share"], v["n"],
                          (v["verdicts"] or {}).get("ok", 0), v["n"] - v.get("cached", 0)))
        lines.append("    排序=%s 年份>=%s 档位=%s 闸门剔除=%s 失败明细=%s" %
                     (r.get("sort"), r.get("since"), r.get("tiers"), r.get("gate_skip"),
                      {k: v for k, v in (r.get("verdicts") or {}).items() if k != "ok"}))
        if r.get("uncovered_hosts"):
            lines.append("    警告：这些主机没取到样本，其份额 %s%% 不计入可及率分母：%s" %
                         (r.get("unsampled_share"), ", ".join(r["uncovered_hosts"])))
        if parts:
            lines.append("    " + " | ".join(parts))
        q = next((p for p in pr if p.get("ok") and p.get("quote")), None)
        if q:
            lines.append("    探针取词：取第%s页 -> 命中第%s页（%s，同句重复于%d页）：%s" %
                         (q.get("expect_page"), q.get("page"), q.get("how"),
                          q.get("n_hits", 1), (q.get("quote") or "")[:44]))
        low = r.get("low_signal_zh")
        if low:
            lines.append("    注：本侧 %d/%d 条命中低信号中文 OA 出版商（可下载≠高质量）" % (low, r["n"]))
    lines.append("-" * 118)
    tot = [st[k] for k in st]
    lines.append("合计 %d 个学科×侧；检索花费 $%.4f；剩余额度 $%s" %
                 (len(tot), sum(t.get("spend_usd") or 0 for t in tot),
                  max([t.get("usd_left") or 0 for t in tot] or [0])))
    txt = "\n".join(lines) + "\n" + ranked(st) + "\n"
    with open(TABLE, "w", encoding="utf-8") as f:
        f.write(txt + "\n")
    return txt


ROWS_DIR = os.path.join(C.OUT, "rows")


def dump_rows(name, side, rows, meta):
    """原始检索结果落盘：矩阵里的数字要能离线复算，不依赖再次联网。"""
    os.makedirs(ROWS_DIR, exist_ok=True)
    p = os.path.join(ROWS_DIR, "%s__%s.json" % (name.replace("/", "-"), side))
    with open(p, "w", encoding="utf-8") as f:
        json.dump({"meta": meta, "rows": rows}, f, ensure_ascii=False)
    return p


def load_rows(name, side):
    """读回首次落盘的检索切片；缺失返回 None（调用方回落在线检索）。"""
    p = os.path.join(ROWS_DIR, "%s__%s.json" % (name.replace("/", "-"), side))
    if not os.path.exists(p):
        return None
    try:
        with open(p, encoding="utf-8") as f:
            blob = json.load(f)
        rows = blob.get("rows") or []
        meta = blob.get("meta") or {}
        if not rows:
            return None
        meta = dict(meta)
        meta["reused_rows"] = True
        return rows, meta
    except (OSError, ValueError):
        return None


class Args:
    """CLI 之外复用同一套扫描口径。"""

    def __init__(self, **kw):
        self.per_page = kw.get("per_page", 100)
        self.hosts = kw.get("hosts", 4)
        self.per_host = kw.get("per_host", 2)
        self.deadline = kw.get("deadline", 300)
        self.workers = kw.get("workers", 8)
        self.sort = kw.get("sort", "relevance_score:desc")
        self.span_probes = kw.get("span_probes", 2)
        self.year = kw.get("year", 2026)
        self.force = kw.get("force", False)
        self.from_rows = kw.get("from_rows", False)
        self.quiet = True


def cell_row(name, side, args=None):
    args = args or Args()
    disc = D.BY_NAME.get(name)
    if disc is None:
        raise KeyError("未登记学科：%s" % name)
    pol = C.FetchPolicy(deadline=args.deadline, workers=args.workers)
    row = run_one(disc, side, args, pol, Log(echo=False))
    row["signature"] = signature(args)
    return row
