"""analysis 层离线自检：切面命中率、指标组合簇、跨篇分歧、缺口——每条都要能回查 extract.json。

跑法：
    python -m litreview analyzetest
"""

import json
import os
import shutil
import sys
import tempfile

try:  # 作为包成员运行：`python -m litreview analyzetest` / `python -m litreview.test_analysis`
    from . import analysis
except ImportError:  # 作为脚本直跑：`python litreview/test_analysis.py`（本文件末尾有 __main__ 入口）
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from litreview import analysis


def rec(work, page, metric, value, unit, span, year=2025, model="", dataset="",
        n=None, delta=None, direction="", title=""):
    return {"work": work, "page": page, "span": span, "fields": {}, "metric": metric,
            "value": value, "unit": unit, "model": model, "dataset": dataset, "n": n,
            "delta": delta, "dir": direction, "year": year, "title": title, "score": 0}


T1 = "Drone delivery routing with a genetic algorithm"
T2 = "UAV dispatch for parcel delivery by deep reinforcement learning"
T3 = "Drone delivery routing benchmark"
T4 = "Weather impact on urban air mobility policy"


def fixture():
    """四篇作品、三种 cost 取值、一条中文记录、一篇不沾任何意图词。"""
    return [
        rec("W1", 3, "cost", 11.43, "%",
            "Compared with the WOA, the average cost savings ranging from 1.43% to 11.43%.",
            year=2024, title=T1),
        rec("W1", 4, "delivery time", 9, "分钟",
            "配送时间由 12 分钟缩短至 9 分钟。", year=2024, title=T1),
        rec("W2", 5, "cost", 4.0, "%", "the operating cost rises 4 percent each round.",
            year=2025, direction="up", title=T2),
        rec("W2", 6, "latency", 96, "ms", "latency falls to 96 ms with PPO.",
            year=2025, model="PPO", direction="down", title=T2),
        rec("W3", 2, "cost", 60.0, "%", "cost drops 60 percent on Drone-Bench.",
            year=2026, dataset="Drone-Bench", direction="down", title=T3),
        rec("W3", 7, "energy", 12.0, "kWh", "energy use is 12 kWh per sortie.",
            year=2026, title=T3),
        rec("W4", 1, "acceptance", 71.0, "%", "acceptance among residents is 71 percent.",
            year=2025, title=T4),
    ]


def fixture_multiwork():
    """fixture + W5：W5 与 W3 量同一组指标（cost+energy）且取同样的值，
    这样 cost+energy 成为唯一的**多篇**主题簇，其余三组按 MIN_CLUSTER_WORKS 落进单篇组；
    值完全相同是为了不新增分歧组，也不改意图词命中率（篡改用例只验被抓，不验计数）。"""
    return fixture() + [
        rec("W5", 8, "energy", 12.0, "kWh", "energy use is 12 kWh per sortie.",
            year=2026, title=T3),
        rec("W5", 9, "cost", 60.0, "%", "cost drops 60 percent on Drone-Bench.",
            year=2026, dataset="Drone-Bench", direction="down", title=T3),
    ]


TERMS = ["drone", "uav", "delivery", "routing", "dispatch", "低空物流"]
INTENT = {"terms": TERMS,
          "slots": ["number", "method", "dataset", "baseline", "limitation", "costbreakdown"],
          "avoid": []}


def case(fn):
    fn._is_case = True
    return fn


def _res(records=None, intent=None, since=2023, req=""):
    rs = records if records is not None else fixture()
    it = INTENT if intent is None else intent
    terms = it.get("terms", [])
    ang = analysis.angles(rs, terms)
    cls = analysis.clusters(rs)
    theme = [c for c in cls if not c["solo"]]
    solo = [c for c in cls if c["solo"]]
    tl, empty = analysis.timeline(rs, since)
    return {"angles": ang, "clusters": theme, "singleton_clusters": solo,
            "timeline": tl, "timeline_empty_years": empty,
            "matrix": analysis.method_matrix(rs), "conflicts": analysis.conflicts(rs),
            "gaps": analysis.gaps(rs, it, since, ang, cls, empty, req),
            "signature": {"records": len(rs), "rules": analysis.RULES,
                          "clusters": len(theme)}}


@case
def term_roles_separate_background_from_discriminator():
    a = {x["term"]: x for x in _res()["angles"]}
    return [
        ("人人都命中的词判成背景词", a["delivery"]["role"] == "背景词"),
        ("只有一半文献命中的词还能分面", a["drone"]["role"] == "区分词" and a["drone"]["df"] == 2),
        ("命中率算得出来", a["delivery"]["ratio"] == 0.75 and a["routing"]["ratio"] == 0.5),
        ("命中列表就是那几篇", a["uav"]["works"] == ["W2"]),
        ("不沾方向词的文献不硬塞进任何切面", a["dispatch"]["works"] == ["W2"]),
        ("切面按命中率降序", [x["term"] for x in _res()["angles"]][0] == "delivery"),
    ]


@case
def clusters_group_by_metric_signature():
    res = _res()
    cs = {c["label"]: c for c in res["clusters"]}
    solo = {c["label"]: c for c in res["singleton_clusters"]}
    multi = {c["label"]: c for c in _res(records=fixture_multiwork())["clusters"]}
    return [
        # 四篇各量各的指标时，一个主题簇都不成立：单篇指标组合没有对照对象（硬规则 18），
        # 契约也就不该为它逼出一节——上一条中学物理教材 51 簇里 47 簇是单篇，写出来就是一篇一段。
        ("只有 1 篇的指标组合不成簇", cs == {}
         and sorted(solo) == sorted(
             ["cost+delivery time", "cost+energy", "cost+latency", "acceptance"])),
        ("两篇量同一组指标才成簇", sorted(multi) == ["cost+energy"]
         and len(multi["cost+energy"]["works"]) == 2),
        ("单篇组仍然记账，不丢证据", all(c["solo"] for c in solo.values())
         and sum(c["records"] for c in solo.values()) == len(fixture())),
        ("簇名只由记录里的指标名拼成", all(m in {r["metric"] for r in fixture()}
                             for c in list(cs.values()) + list(solo.values())
                             for m in c["metrics"])),
        ("每篇作品只进一组", sum(len(c["works"]) for c in solo.values()) == 4),
        ("中文侧按记录计", solo["cost+delivery time"]["zh"] == 1
         and solo["cost+latency"]["zh"] == 0),
        ("年份在簇里记账", solo["cost+energy"]["years"] == {"2026": 2}),
        ("分节数只数主题簇", _res(records=fixture_multiwork())["signature"]["clusters"] == 1),
    ]


@case
def every_analysis_reference_resolves_to_a_record():
    res = _res()
    return [
        ("零自证问题", analysis.check(res, fixture()) == []),
        ("簇引用只带可回查的四元组", all(set(r) == {"work", "page", "value", "unit", "short"}
                              for c in res["clusters"] for r in c["refs"])),
        ("时间线极值带锚点", all(c["min_ref"] and c["max_ref"]
                         for row in res["timeline"] for m in row["metrics"].values()
                         for c in m.values() if c["min"] is not None)),
        ("文献简称取自原 id 不改写", analysis._short("https://openalex.org/W7165837744") == "W7165837744"),
    ]


@case
def hallucinated_analysis_output_is_caught():
    rs = fixture()
    # 四个簇都只有 1 篇时 clusters 是空的，篡改用例必须有真的主题簇可改，所以按多篇 fixture 建
    rs2 = fixture_multiwork()
    a = _res(records=rs2)
    a["clusters"][0]["refs"][0] = {"work": "W9", "short": "W9", "page": 99, "value": 1.0, "unit": "%"}
    b = _res(records=rs2)
    b["clusters"][0]["label"] = "cost+量子退火"
    c = _res(records=rs2)
    c["clusters"][0]["works"].append("W4")
    d = _res()
    d["angles"][0]["df"] += 1
    e = _res()
    e["angles"][1]["role"] = "背景词"
    f = _res()
    f["matrix"][0]["method"] = "YOLO-v9"
    n = _res()
    n["conflicts"].append({"metric": "cost", "unit": analysis.NOUNIT, "kind": "数值分歧",
                           "cond": "同数据集", "spread": 0.5, "records": 2, "works": ["W1", "W2"],
                           "low": {"work": "W1", "page": 3, "value": 11.43, "unit": ""},
                           "high": {"work": "W2", "page": 5, "value": 4.0, "unit": ""}})
    m = _res(records=rs2)
    m["clusters"][0]["records"] += 1
    return [
        ("引了不存在的文献被抓", any("查不到" in p for p in analysis.check(a, rs2))),
        ("簇名掺进原文没有的词被抓", any("簇名" in p for p in analysis.check(b, rs2))),
        ("把作品塞进量错指标的簇被抓", any("量的不是这组指标" in p for p in analysis.check(c, rs2))),
        ("切面命中数造假被抓", any("复算不成" in p for p in analysis.check(d, rs))),
        ("背景/区分角色标错被抓", any("角色标错" in p for p in analysis.check(e, rs))),
        ("凭空的方法行被抓", any("YOLO-v9" in p for p in analysis.check(f, rs))),
        ("没单位的分歧比较被抓", any("不该进分歧比较" in p for p in analysis.check(n, rs))),
        ("簇记录数不守恒被抓", any("对不上" in p for p in analysis.check(m, rs2))),
    ]


@case
def conflict_is_between_papers_not_inside_one():
    k = [x for x in _res()["conflicts"] if x["metric"] == "cost"]
    inside = analysis.conflicts([
        rec("W1", 3, "cost", 1.0, "%", "cost is 1 percent at idle.", title=T1),
        rec("W1", 4, "cost", 100.0, "%", "cost is 100 percent at peak.", title=T1)])
    return [
        ("同指标同量纲跨篇才比", len(k) == 1),
        ("极值取在不同文献上", k and {k[0]["low"]["work"], k[0]["high"]["work"]} == {"W2", "W3"}),
        ("差异按比例算", k and k[0]["spread"] == 14.0),
        ("方向相反与数值分歧同时报", k and set(k[0]["kind"].split("+")) == {"方向相反", "数值分歧"}),
        ("一篇自己的两种情形不算跨篇矛盾", inside == [])
        ,
    ]


@case
def comparable_or_not_is_decided_by_named_conditions():
    same = analysis.conflicts([
        rec("W1", 3, "cost", 10.0, "%", "cost falls 10 percent on Drone-Bench.",
            dataset="Drone-Bench", title=T1),
        rec("W2", 4, "cost", 80.0, "%", "cost falls 80 percent on Drone-Bench.",
            dataset="Drone-Bench", title=T2)])
    mixed = analysis.conflicts([
        rec("W1", 3, "runtime", 2.0, "s", "runtime is 2 seconds.", title=T1),
        rec("W2", 4, "runtime", 3000.0, "ms", "runtime is 3000 ms.", title=T2)])
    noUnit = analysis.conflicts([
        rec("W1", 3, "cost", 10.0, "", "cost is 10.", title=T1),
        rec("W2", 4, "cost", 80.0, "", "cost is 80.", title=T2)])
    return [
        ("同数据集判成可比", len(same) == 1 and same[0]["cond"] == "同数据集"),
        ("数据集没对齐就明说", [x for x in _res()["conflicts"] if x["metric"] == "cost"]
         [0]["cond"].startswith("口径未对齐")),
        ("s 与 ms 不进同一桶", mixed == []),
        ("没带单位一律不比大小", noUnit == []),
        ("单位折算是唯一口径", analysis.canon_unit("seconds") == "s"
         and analysis.canon_unit("元") != analysis.canon_unit("$")
         and analysis.canon_unit("percent") == "%"),
    ]


@case
def timeline_reports_years_extremes_and_empty_years():
    res = _res()
    tl = {row["year"]: row for row in res["timeline"]}
    return [
        ("年份升序齐全", [r["year"] for r in res["timeline"]] == [2024, 2025, 2026]),
        ("窗口内空年被列出来", res["timeline_empty_years"] == [2023]),
        ("记录数对得上", sum(r["records"] for r in res["timeline"]) == len(fixture())),
        ("增减方向按年计", tl[2025]["up"] == 1 and tl[2025]["down"] == 1),
        ("中文侧记录单独计", tl[2024]["zh"] == 1),
        ("极值落在量纲桶里", tl[2026]["metrics"]["cost"]["%"]["max"] == 60.0),
        ("中文单位折算进同一个桶", tl[2024]["metrics"]["delivery time"]["min"]["unit"] == "分钟"),
    ]


@case
def method_matrix_never_invents_a_method_name():
    res = _res()
    named = [r for r in res["matrix"] if r["named"]]
    back = [r for r in res["matrix"] if not r["named"]]
    return [
        ("论文点名的方法单独成行", len(named) == 1 and named[0]["method"] == "PPO"),
        ("没点名就按文献成行并标注", back and all(not r["named"] for r in back)),
        ("行标只能是点名的方法或存在的文献", all(any(x["model"] == r["method"] for x in fixture())
                              or any(analysis._short(x["work"]) == r["method"] for x in fixture())
                              for r in res["matrix"])),
        ("单元格按指标分列", set(named[0]["cells"]) == {"latency"}),
    ]


@case
def gaps_only_claim_what_the_data_can_show():
    res = _res(req="近三年需要准确率、代价与时效的量化结论")
    kinds = {}
    for g in res["gaps"]:
        kinds.setdefault(g["kind"], []).append(g["gap"])
    return [
        ("number 槽位有证据", any(g.startswith("`number`：有 7 处证据") for g in kinds["槽位"])),
        ("method 槽位只有 1 处", any(g.startswith("`method`：有 1 处证据") for g in kinds["槽位"])),
        ("baseline 靠字面短语命中", any(g.startswith("`baseline`：有 1 处证据") for g in kinds["槽位"])),
        ("没有探测口径的槽位不假装是 0", any("没有探测口径" in g for g in kinds["槽位"])),
        ("孤证指标逐个点名", set(x.split("`")[1] for x in kinds["孤证"]) ==
         {"delivery time", "latency", "energy", "acceptance"}),
        ("cost 有 3 篇支撑所以不算孤证", "cost" not in " ".join(kinds["孤证"])),
        ("检索式里没出现在正文的词被点名", any("低空物流" in g for g in kinds["切面"])),
        ("背景词不能用来分节", any("只能当背景词：delivery" in g for g in kinds["切面"])),
        ("方法未点名的比例进缺口", any("6/7 条记录没有论文点名的方法名" in g for g in kinds["方法"])),
        ("中文侧记录数进缺口描述", any("中文侧数值记录 1/7 条" in g for g in kinds["语言"])),
        ("要求点到的指标没有数值时报警", any("准确率" in g for g in kinds["指标"])),
        ("要求点到的词典外的词不误报", "代价" not in " ".join(kinds.get("指标", []))),
    ]


@case
def analysis_is_deterministic():
    a, b = _res(), _res()
    dump = lambda x: json.dumps({k: v for k, v in x.items() if k != "gaps"}, ensure_ascii=False)
    want = sorted([(c["records"], c["label"]) for c in a["clusters"]], key=lambda t: (-t[0], t[1]))
    return [
        ("同样的记录出同样的表", dump(a) == dump(b)),
        ("簇顺序先按记录数再按簇名", [(c["records"], c["label"]) for c in a["clusters"]] == want),
        ("切面顺序先按命中率再按词", [(x["df"], x["term"]) for x in a["angles"]] ==
         sorted([(x["df"], x["term"]) for x in a["angles"]], key=lambda t: (-t[0], t[1]))),
    ]


@case
def renders_a_readable_report():
    res = _res()
    txt = analysis.render(res)
    return [
        ("六个板块都在", all(h in txt for h in ("主题切面", "指标组合簇", "时间演进",
                              "方法与指标对照", "跨篇分歧", "覆盖缺口"))),
        ("切面表给出角色列", "| 意图词 | 角色 | 命中文献 | 命中率 |" in txt),
        ("簇表里给出中文侧列", "| 中文侧 |" in txt),
        ("空年写成一行", "检索窗口内空年：2023" in txt),
        ("对照表标明来源", "方法未点名，按文献列" in txt),
        ("口径声明留在产物里", "没有任何一条重新判定档位" in txt),
    ]


@case
def end_to_end_offline_run():
    tmp = tempfile.mkdtemp(prefix="lr-an-")
    try:
        rdir = os.path.join(tmp, "rows")
        edir = os.path.join(tmp, "extract")
        os.makedirs(rdir)
        os.makedirs(edir)
        with open(os.path.join(rdir, "TESTCELL__en.json"), "w", encoding="utf-8") as f:
            json.dump({"meta": {"side": "en", "disc": "TESTCELL", "cell": "TESTCELL", "since": 2023,
                                "requirement": "近三年，要代价与准确率量化结论",
                                "intent": INTENT},
                       "rows": [{"id": "W1"}]}, f, ensure_ascii=False)
        with open(os.path.join(edir, "extract.json"), "w", encoding="utf-8") as f:
            json.dump({"signature": {"records": len(fixture()), "rules": "2026-11-20a"},
                       "records": fixture(), "problems": []}, f, ensure_ascii=False)
        out = analysis.run(cell="TESTCELL", src=os.path.join(edir, "extract.json"),
                           out_dir=os.path.join(tmp, "analysis"), rdir=rdir, quiet=True)
        blob = json.load(open(out["files"]["json"], encoding="utf-8"))
        md = open(out["files"]["md"], encoding="utf-8").read()
        return [
            ("零花费跑完且自证通过", out["problems"] == []),
            ("意图词来自 rows 的 meta", out["signature"]["intent_terms"] == len(TERMS)),
            ("年份窗口来自 rows 的 meta", out["signature"]["since"] == 2023),
            ("上游 extract 的口径被带进 signature",
             out["signature"]["extract"]["rules"] == "2026-11-20a"),
            ("产物 json/md 都落盘", all(os.path.exists(p) for p in out["files"].values())),
            ("json 里带分析层版本号", blob["signature"]["rules"] == analysis.RULES),
            ("json 里的簇与 md 里的簇一致",
             all(c["label"] in md for c in blob["analysis"]["clusters"])),
            ("md 里切面角色可读", "背景词" in md and "区分词" in md),
        ]
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


@case
def empty_records_do_not_ban_terms():
    """没有任何数值记录时，切面词不该被当成「0 命中禁词」，语言缺口也不能写 0/0。"""
    res = _res(records=[])
    lang = next(g for g in res["gaps"] if g["kind"] == "语言")
    return [("无记录时不产出切面禁令", not [g for g in res["gaps"] if g["kind"] == "切面"]),
            ("语言缺口写明 0 条", "0 条" in lang["gap"] and "0/0" not in lang["gap"]),
            ("无记录仍给补法", "摘要级" in (lang.get("close") or "")),
            ("簇为空但不报错", res["clusters"] == [])]


def run(quiet=False):
    rows = []
    for fn in list(globals().values()):
        if callable(fn) and getattr(fn, "_is_case", False):
            try:
                for label, ok in fn():
                    rows.append((fn.__name__, label, bool(ok)))
            except Exception as e:
                rows.append((fn.__name__, "用例异常 %s: %s" % (type(e).__name__, e), False))
    bad = [r for r in rows if not r[2]]
    if not quiet:
        for mod, label, ok in rows:
            print("%s  %-40s %s" % ("PASS" if ok else "FAIL", mod, label))
        print("\n%d/%d 通过" % (len(rows) - len(bad), len(rows)))
    return {"total": len(rows), "failed": len(bad),
            "failures": ["%s :: %s" % (m, l) for m, l, ok in rows if not ok]}


if __name__ == "__main__":
    raise SystemExit(1 if run()["failed"] else 0)
