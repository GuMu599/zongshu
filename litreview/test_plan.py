"""plan 模块的离线自检：坏计划必须被拒、熔断必须真断、切片必须与 rows/ 同构。

不联网：search.works 与 fetch.fetch 全程用桩替换，config.OUT 指到临时目录，
绝不真实请求 OpenAlex，也绝不读写真实的 litreview_out/ 与 litreview_cache/。
"""

import json
import os
import shutil
import sys
import tempfile

try:  # 作为包成员运行：`python -m litreview plan --plantest` / `python -m litreview.test_plan`
    from . import config as C
    from . import gate
    from . import plan
    from . import review
except ImportError:  # 作为脚本直跑：`python litreview/test_plan.py`（本文件末尾有 __main__ 入口）
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from litreview import config as C
    from litreview import gate
    from litreview import plan
    from litreview import review


def case(fn):
    fn._is_case = True
    return fn


def _work(wid, host, n=1):
    """一条最小可用的 OpenAlex work：够 gate.screen 与 review.judge 吃。"""
    url = "https://%s/paper-%s-%d.pdf" % (host, wid, n)
    return {"id": "https://openalex.org/" + wid, "doi": "https://doi.org/10.1/%s" % wid,
            "title": "Drone delivery routing under noise %s-%d" % (wid, n),
            "publication_year": 2024, "cited_by_count": 5, "type": "article",
            "language": "en", "open_access": {"is_oa": True, "oa_url": url},
            "best_oa_location": {"pdf_url": url, "landing_page_url": "https://%s/l" % host},
            "abstract_inverted_index": {w: [i] for i, w in enumerate(
                ("This paper plans drone delivery routes. Cost drops 18.2 percent "
                 "on 42 instances.") .split())}}


def _plan(**kw):
    p = {"topic": "无人机配送路径规划", "cell": "主题-无人机配送", "requirement": "近三年，侧重方法对比",
         "intent": {"terms": ["drone", "routing"], "slots": ["number", "comparison"]},
         "queries": [{"q": "drone delivery routing", "side": "en", "since": 2022},
                     {"q": "无人机 配送 路径", "side": "zh", "since": 2022}],
         "sample": {"limit": 10, "hosts": 3, "per_host": 2, "workers": 4, "deadline": 30},
         "budget": {"max_usd": 0.05, "max_secs": 300}}
    p.update(kw)
    return p


class _Sandbox:
    """临时 OUT + 桩化的 search/fetch，记录每次调用。"""

    def __init__(self, rows_by_query=None, fetch_verdicts=None):
        self.calls = []
        self.fetched = []
        self.rows_by_query = rows_by_query or {}
        self.fetch_verdicts = fetch_verdicts or []
        self.saved = {}

    def __enter__(self):
        self.tmp = tempfile.mkdtemp(prefix="lr_plan_")
        self.saved["out"] = C.OUT
        C.OUT = self.tmp
        os.makedirs(os.path.join(C.OUT, "rows"))
        self.saved["works"] = plan.search.works
        self.saved["fetch"] = plan.fetch.fetch
        self.saved["last"] = dict(C.LAST)
        C.LAST["spend_usd"] = 0.0
        state = self

        def fake_works(query, budget=None, side="", disc=None, per_page=100,
                       sort="relevance_score:desc", since=None, oa_only=False, extra_filter=""):
            state.calls.append((query, side, extra_filter))
            C.LAST["spend_usd"] = (C.LAST["spend_usd"] or 0.0) + plan.COST_SEARCH_USD
            rows = state.rows_by_query.get(query, [_work("WQ%d" % len(state.calls), "arxiv.org")])
            return rows, {"query": query, "side": side, "sort": sort, "since": since or 2015,
                          "per_page": per_page, "n_returned": len(rows),
                          "usd_left": 0.99, "spend_usd": C.LAST["spend_usd"], "keyed": True}

        def fake_fetch(task, pol=None):
            state.fetched.append(task["url"])
            v = state.fetch_verdicts[len(state.fetched) - 1] if state.fetch_verdicts else "ok"
            return {"verdict": v, "fresh": True, "cached": False, "pages": 12,
                    "text_len": 20000 if v == "ok" else 0, "is_pdf": True,
                    "complete": v == "ok", "url": task["url"], "route": "pdf",
                    "work": task.get("meta", {}).get("work"),
                    "title": task.get("meta", {}).get("title")}

        plan.search.works = fake_works
        plan.fetch.fetch = fake_fetch
        return self

    def __exit__(self, *exc):
        plan.search.works = self.saved["works"]
        plan.fetch.fetch = self.saved["fetch"]
        C.OUT = self.saved["out"]
        C.LAST.clear()
        C.LAST.update(self.saved["last"])
        shutil.rmtree(self.tmp, ignore_errors=True)


@case
def bad_plans_are_rejected():
    """写错就不许跑：缺字段、非法 side、只有中文、预算非正，全部拒绝。"""
    p = _plan()
    ok_no_query = _plan(queries=[{"q": "", "side": "en"}])
    ok_bad_side = _plan(queries=[{"q": "x", "side": "de"}])
    zh_only = _plan(queries=[{"q": "无人机", "side": "zh"}])
    broke_budget = _plan(budget={"max_usd": 0, "max_secs": 100})
    same_name = _plan(topic="无人机", cell="无人机")
    return [("合规计划通过", plan.validate(p) == []),
            ("缺 topic 被拒", any("topic" in e for e in plan.validate(_plan(topic="")))),
            ("空检索式被拒", any("queries[0].q" in e for e in plan.validate(ok_no_query))),
            ("非法 side 被拒", any("side" in e for e in plan.validate(ok_bad_side))),
            ("只下中文检索式被拒", any("只有中文" in e for e in plan.validate(zh_only))),
            ("预算非正被拒", any("budget" in e for e in plan.validate(broke_budget))),
            ("cell 与 topic 同名被拒", any("cell" in e for e in plan.validate(same_name)))]


@case
def cost_is_stated_before_running():
    """预估必须给出钱与秒，并且是按实测单价算的，不是拍脑袋。"""
    e = plan.estimate(_plan())
    e2 = plan.estimate(_plan(queries=[{"q": "only", "side": "en"}]))
    return [("两次检索按单价计", abs(e["max_usd"] - 2 * plan.COST_SEARCH_USD) < 1e-9),
            ("全文目标数=主机×每主机", e["pdf_targets"] == 3 * 2),
            ("检索条数影响耗时预估", e2["est_secs"] < e["est_secs"]),
            ("熔断线来自 config", e["floor_usd"] == C.BUDGET_FLOOR_USD)]


@case
def slices_match_rows_layout():
    """落盘必须与现有 rows/ 完全同构：review 零改动就能读到新主题切片。"""
    with _Sandbox() as sb:
        plan.run(_write(_plan()), do_grab=False, quiet=True)
        files = review.row_files(cell="主题-无人机配送")
        pool, metas = review.pool_from_rows(cell="主题-无人机配送")
        m = metas["主题-无人机配送__en"]
        return [("两侧切片都落盘", len(files) == 2),
                ("切片顶层是 meta+rows", set(json.load(open(files[0], encoding="utf-8"))) ==
                                          {"meta", "rows"}),
                ("review 按 cell 读得到", len(pool) >= 1),
                ("meta 带口径与主题", m["sort"] and m["topic"] == "无人机配送路径规划"),
                ("意图随切片留档", m["intent"]["slots"] == ["number", "comparison"]),
                ("零真实请求（只打了桩）", len(sb.calls) == 2)]


@case
def resume_costs_nothing():
    """断点续跑：同检索式的已有切片必须复用，一次网络请求都不发。"""
    with _Sandbox() as sb:
        p = _write(_plan())
        plan.run(p, do_grab=False, quiet=True)
        first = len(sb.calls)
        out = plan.run(p, do_grab=False, quiet=True)
        return [("首跑真的下了两次", first == 2),
                ("重跑零新请求", len(sb.calls) == 2),
                ("重跑报告标记复用", out["reused"] == 2),
                ("复用切片仍带 meta", all(m.get("reused") for m in out["metas"]))]


@case
def budget_breaker_stops_and_keeps():
    """预算熔断：到线即停，且已完成切片必须留在磁盘上。"""
    with _Sandbox() as sb:
        C.LAST["spend_usd"] = 0.049
        p = _write(_plan(budget={"max_usd": 0.05, "max_secs": 300}))
        stopped = ""
        try:
            plan.run(p, do_grab=False, quiet=True)
        except plan.PlanError as e:
            stopped = str(e)
        kept = review.row_files(cell="主题-无人机配送")
        return [("熔断被触发", "预算熔断" in stopped),
                ("只跑到第一条检索式就停", len(sb.calls) == 1),
                ("熔断前已完成的切片保留", len(kept) == 1),
                ("熔断不超上限", C.LAST["spend_usd"] <= 0.05)]


@case
def host_diversity_and_gate_exclusion():
    """取样按主机轮转：单主机堆几十条没用，被闸门拉黑的主机一条都不许下。"""
    rows = ([_work("WA%d" % i, "arxiv.org") for i in range(9)] +
            [_work("WB1", "www.mdpi.com"), _work("WC1", "pmc.ncbi.nlm.nih.gov"),
             _work("WD1", next(iter(gate.BLOCKED)))])
    tasks, pool = plan.pick_tasks(rows, hosts=3, per_host=2)
    hosts_used = sorted({plan.gate.host_of(t["url"]) for t in tasks})
    blocked = next(iter(gate.BLOCKED))
    return [("拉黑主机不进候选", blocked not in pool),
            ("每主机不超过 per_host", all(
                sum(1 for t in tasks if plan.gate.host_of(t["url"]) == h) <= 2
                for h in hosts_used)),
            ("候选覆盖多主机", len(hosts_used) >= 2),
            ("任务带 doi 便于回落 XML", all("doi" in t for t in tasks))]


@case
def only_verified_fulltext_counts():
    """可用全文只认 verdict=ok 且正文达标：partial/scanned 一律不算读到了。"""
    rows = [_work("WO%d" % i, "arxiv.org") for i in range(4)]
    with _Sandbox(rows_by_query={"drone": rows},
                  fetch_verdicts=["ok", "ok", "partial", "scanned"]) as sb:
        obj = _plan(queries=[{"q": "drone", "side": "en", "since": 2022}],
                    sample={"limit": 4, "hosts": 1, "per_host": 4,
                            "workers": 2, "deadline": 20})
        p = _write(obj)
        out = plan.run(p, do_grab=True, quiet=True)
        rep = out["fetch"]
        saved = json.load(open(os.path.join(plan.plans_dir(), obj["cell"],
                                            "fetch_report.json"), encoding="utf-8"))
    return [("六类判定不合并", set(rep["verdicts"]) == {"ok", "partial", "scanned"}),
            ("可用全文只数 ok", rep["usable_fulltext"] == 2),
            ("报告落盘", saved["usable_fulltext"] == 2),
            ("下载条数等于取到的任务数", rep["tried"] == 4),
            ("花费写进报告", "spend_usd" in saved)]


@case
def search_errors_never_leak_credentials():
    """失败信息里不许出现 api_key / mailto：requests 的 ProxyError 会把完整 URL 打出来。"""
    s = plan.search
    saved = (C.API_KEY, C.MAILTO)
    try:
        C.API_KEY, C.MAILTO = "TESTKEY-123456", "tester@example.com"
        raw = ("ProxyError: HTTPSConnectionPool(host='api.openalex.org', port=443): "
               "Max retries exceeded with url: /works?mailto=tester%40example.com"
               "&api_key=TESTKEY-123456")
        out = s._scrub(raw)
        return [("api_key 被抹掉", "TESTKEY-123456" not in out),
                ("mailto 被抹掉（含 URL 编码形式）", "tester" not in out and "example.com" not in out),
                ("其余诊断信息保留", "api.openalex.org" in out and "Max retries" in out),
                ("抹掉的位置有标记", "***" in out)]
    finally:
        C.API_KEY, C.MAILTO = saved


def _write(plan_obj):
    d = tempfile.mkdtemp(prefix="lr_plan_p_")
    path = os.path.join(d, "plan.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(plan_obj, f, ensure_ascii=False)
    _write.keep.append(d)
    return path


_write.keep = []


@case
def multiple_queries_on_one_side_are_merged_not_overwritten():
    """同语种多条检索式必须合并去重，不能后一条覆盖前一条（实测丢过前三条的结果）。"""
    rows_a = [_work("WA%d" % i, "arxiv.org") for i in range(3)]
    rows_b = [_work("WA1", "arxiv.org")] + [_work("WB%d" % i, "arxiv.org") for i in range(2)]
    with _Sandbox() as sb:
        sb.rows_by_query = {"q one": rows_a, "q two": rows_b}
        obj = _plan(queries=[{"q": "q one", "side": "en", "since": 2020},
                             {"q": "q two", "side": "en", "since": 2020}])
        p = _write(obj)
        plan.run(p, do_grab=False, quiet=True)
        blob = json.load(open(plan.rows_path(obj["cell"], "en"), encoding="utf-8"))
    ids = [w["id"] for w in blob["rows"]]
    return [("两条检索式的结果都在", len(blob["rows"]) == 5),
            ("重复 id 只留一份", len(ids) == len(set(ids))),
            ("meta 记下两条检索式", (blob["meta"].get("queries") or []) == ["q one", "q two"]),
            ("n_returned 是合并后的条数", blob["meta"]["n_returned"] == 5),
            ("两条都真的请求过", len(sb.calls) == 2)]


@case
def query_filter_is_forwarded_and_recorded():
    """计划里的 filter（如 type:review）要原样传给检索层并写进 meta，否则「只捞综述」做不到。"""
    with _Sandbox() as sb:
        obj = _plan(queries=[{"q": "review of physics education", "side": "en", "since": 2015,
                              "per_page": 50, "filter": "type:review"}])
        p = _write(obj)
        plan.run(p, do_grab=False, quiet=True)
        blob = json.load(open(plan.rows_path(obj["cell"], "en"), encoding="utf-8"))
    return [("filter 传给检索层", sb.calls[0][2] == "type:review"),
            ("filter 写进切片 meta", blob["meta"].get("filter") == "type:review"),
            ("坏 filter 被拒", bool(plan.validate(_plan(queries=[
                {"q": "x", "side": "en", "filter": "type:review\nboom"}]))))]


def run(quiet=False):
    rows = []
    try:
        for fn in list(globals().values()):
            if callable(fn) and getattr(fn, "_is_case", False):
                try:
                    for label, ok in fn():
                        rows.append((fn.__name__, label, bool(ok)))
                except Exception as e:
                    rows.append((fn.__name__, "用例异常 %s: %s" % (type(e).__name__, e), False))
    finally:
        for d in _write.keep:
            shutil.rmtree(d, ignore_errors=True)
    bad = [r for r in rows if not r[2]]
    if not quiet:
        for mod, label, ok in rows:
            print("%s  %-32s %s" % ("PASS" if ok else "FAIL", mod, label))
        print("\n%d/%d 通过" % (len(rows) - len(bad), len(rows)))
    return {"total": len(rows), "failed": len(bad),
            "failures": ["%s :: %s" % (m, l) for m, l, ok in rows if not ok]}


if __name__ == "__main__":
    raise SystemExit(1 if run()["failed"] else 0)
