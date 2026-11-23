"""extract 模块的离线自检：抽取层不得产生原文之外的任何字符串。

四件事必须同时成立，否则下游对照表就是假的：
  1. 每个字段都是 span 的字面子串，且偏移能复算（`span[i:j] == t`）；
  2. `num` 能从同一个字面串里读回来（数值幻觉在这一层被拦下）；
  3. 每条记录都能逐字定位回它声称的那一页；
  4. 人为注入假偏移/假数值/假页码/假方法名，`verify_records` 必须逐条抓出。

全程离线：全文档用内存 evidence.Doc；端到端用例把 PDF 生成到临时目录并临时改
fetch._path，绝不读写真实的 litreview_cache/ 与 litreview_out/。
"""

import json
import os
import re
import shutil
import sys
import tempfile

try:  # 作为包成员运行：`python -m litreview extracttest` / `python -m litreview.test_extract`
    from . import evidence
    from . import extract
    from . import fetch
    from . import review
except ImportError:  # 作为脚本直跑：`python litreview/test_extract.py`（本文件末尾有 __main__ 入口）
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from litreview import evidence
    from litreview import extract
    from litreview import fetch
    from litreview import review

ABSTRACT = ("This paper studies drone delivery routing. Total travel distance falls "
            "14.2 percent on eight instances.")

LINES = [
    "Journal Header Vol 12 No 3. Copyright notice and licensing text for the paper.",
    "We benchmark 42 models on 9 datasets and report an average accuracy of 81.7 percent.",
    "The improved genetic algorithm cuts total travel distance by 14.2% on 8 instances.",
    "本文提出一种改进遗传算法，在 8 组配送算例上将总航程缩短 14.2%。",
    "Latency falls from 320 ms to 96 ms once the dispatcher is cached on 12 routes.",
    "Accuracy increases from 81.7 to 92.3 percent with the reranker on 8 baselines.",
    "Fig. 2: a map of the study area with the roads and the weather stations.",
    "The method is a hybrid genetic algorithm with a local search operator.",
]


def case(fn):
    fn._is_case = True
    return fn


def _doc():
    return evidence.Doc(list(LINES), "pdf", "", "Extract Doc")


def _recs(intent=None, per_doc=9):
    d = _doc()
    return d, extract.records_from_doc("W9", d, intent, per_doc, 2025, "Extract Doc")


def _by_page(page):
    d, rs = _recs()
    for r in rs:
        if r["page"] == page:
            return d, r
    raise AssertionError("第 %d 页没有产出记录" % page)


@case
def every_field_is_a_literal_substring():
    d, rs = _recs()
    probs = extract.verify_records(rs, {"W9": d})
    subs = all(r["span"][f["i"]:f["j"]] == f["t"] for r in rs for f in r["fields"].values())
    pages = all(r["page"] in d.locs(r["span"])[0] for r in rs)
    nums = all(abs(extract._num_of(f["t"]) - f["num"]) < 1e-9
               for r in rs for f in r["fields"].values()
               if isinstance(f.get("num"), float))
    return [("自证零问题", not probs),
            ("字段全部是 span 的字面子串", subs),
            ("记录都能逐字定位到声称的那页", pages),
            ("数值都能从同一字面串读回", nums),
            ("八行里只留下有结果的那五行", len(rs) == 5)]


@case
def number_nearest_the_metric_wins():
    _d, r = _by_page(2)
    return [("取 81.7 而不是行首的 42", r["value"] == 81.7),
            ("数值字面串就是 81.7", r["fields"]["value"]["t"] == "81.7"),
            ("单位跟着取到 percent", r["unit"] == "percent"),
            ("样本量取离指标最近的 9 datasets", r["n"] == 9.0
             and r["fields"]["n"]["t"] == "9")]


@case
def delta_reports_the_endpoint():
    _d, lat = _by_page(5)
    _d2, acc = _by_page(6)
    return [("latency 报 96 而不是改进前的 320", lat["value"] == 96.0),
            ("单位跟着换成右端的 ms", lat["unit"] == "ms"),
            ("变化区间原样留证", lat["delta"] == [320.0, 96.0]),
            ("区间字面串含 from…to", "from" in lat["fields"]["delta"]["t"]),
            ("accuracy 报 92.3", acc["value"] == 92.3),
            ("升档方向判 up", acc["dir"] == "up"),
            ("下降方向判 down", lat["dir"] == "down")]


@case
def direction_comes_only_from_the_adjacent_verb():
    _d, r = _by_page(3)
    _d2, plain = _by_page(2)
    return [("'cuts' 判 down，不被 improved 带成 up", r["dir"] == "down"),
            ("方向词字面串就是 cuts", r["fields"]["dir"]["t"] == "cuts"),
            ("report 这类中性词不判方向", plain["dir"] == "" and "dir" not in plain["fields"]),
            ("risk 不再被 ris\\w* 误判成上升",
             not extract._DIR_UP_RE.search("collision risk stays below the threshold"))]


@case
def chinese_record_keeps_its_own_literals():
    _d, r = _by_page(4)
    return [("中文指标归一到词典名", r["metric"] == "travel distance"),
            ("原文字面仍是总航程", r["fields"]["metric"]["t"] == "总航程"),
            ("词典名不冒充原文", r["metric"] not in r["span"]),
            ("中文方法名逐字保留", r["model"] == "改进遗传算法"),
            ("量词短语算样本量", r["n"] == 8.0),
            ("缩短判 down", r["dir"] == "down"),
            ("百分号留原样", r["unit"] == "%")]


@case
def lines_without_results_produce_nothing():
    no_num = evidence.Doc([
        "Fig. 2: a map of the study area with the roads and the weather stations.",
        "The method is a hybrid genetic algorithm with a local search operator.",
        "We release all prompts and evaluation scripts to support reproducibility.",
    ], "pdf", "", "Quiet Doc")
    d, rs = _recs()
    spans = " || ".join(x["span"] for x in rs)
    return [("无数字的方法句不产记录", not extract.records_from_doc("Q", no_num, per_doc=9)),
            ("图注行不产记录", "Fig" not in spans),
            ("页眉行不产记录", "Copyright" not in spans),
            ("只有数值没有指标不算结果", not extract.is_result({"value": {"t": "12", "i": 0, "j": 2, "num": 12.0}})),
            ("有指标也有数值才算结果", extract.is_result(
                {"value": {"t": "12", "i": 0, "j": 2, "num": 12.0},
                 "metric": {"t": "accuracy", "i": 3, "j": 11, "num": None}}))]


@case
def reference_entries_never_become_records():
    """参考条目里的期刊缩写（J. Res.）不许被当成 RMSE，条目本身不产记录。

    实测踩过：`138. Lawson, A.E. … J. Res. Sci. Teach. 2002, 39,` 被抽成 `RMSE=2002.0`——
    `(?i)R[MSE]{2,}` 把 "Res" 匹配成了 RMSE，再把年份 2002 当成测量值。
    """
    ref = ("138. Lawson, A.E. Sound and Faulty Arguments Generated by Preservice Biology"
           " Teachers When Testing. J. Res. Sci. Teach. 2002, 39,")
    d = evidence.Doc([ref], "pdf", "", "Ref Doc")
    recs = extract.records_from_doc("R1", d, per_doc=9)
    return [("编号参考条目不产记录", not recs),
            ("期刊缩写 Res 不算 RMSE", extract.extract_line(ref).get("metric", {}).get("which") != "RMSE"),
            ("真正的 RMSE 仍能命中", extract.extract_line(
                "The model reaches an RMSE of 3.2 percent on the test split.").get(
                    "metric", {}).get("which") == "RMSE")]


@case
def injected_violations_are_all_caught():
    doc = _doc()
    cases = []

    _, rs = _recs()
    rs[0]["fields"]["value"]["t"] = "99.9"
    cases.append(("假字面串（偏移对不上）被抓",
                  any("不是 span 的字面子串" in p for p in extract.verify_records(rs, {"W9": doc}))))

    _, rs = _recs()
    rs[0]["fields"]["value"]["num"] = 99.9
    cases.append(("数值读不回字面串被抓",
                  any("读不回字面串" in p for p in extract.verify_records(rs, {"W9": doc}))))

    _, rs = _recs()
    rs[0]["page"] = 7
    cases.append(("页码写歪被抓",
                  any("实际命中" in p for p in extract.verify_records(rs, {"W9": doc}))))

    _, rs = _recs()
    rs[0]["span"] = "Total travel distance improves by 88.8 percent on 3 instances only."
    cases.append(("span 在原文里找不到被抓",
                  any("无法逐字定位" in p for p in extract.verify_records(rs, {"W9": doc}))))

    _, rs = _recs()
    rs[0]["model"] = "Transformer-XL"
    cases.append(("方法名不在 span 里被抓",
                  any("字段 model" in p for p in extract.verify_records(rs, {"W9": doc}))))

    _, rs = _recs()
    for x in rs:
        if x["delta"]:
            x["fields"]["delta"]["num"] = [320.0, 999.0]
    cases.append(("变化区间里的假数值也被抓",
                  any("读不回字面串" in p for p in extract.verify_records(rs, {"W9": doc}))))

    _, rs = _recs()
    cases.append(("未装载的文献单独报，不当成零问题",
                  any("全文未装载" in p for p in extract.verify_records(rs, {}))))
    return cases


@case
def per_doc_cap_keeps_the_best():
    _d, all_recs = _recs(per_doc=9)
    _d2, top2 = _recs(per_doc=2)
    return [("截断后只剩两条", len(top2) == 2),
            ("留下的就是分数最高的两条", [r["score"] for r in top2]
             == sorted((r["score"] for r in all_recs), reverse=True)[:2]),
            ("信息量大的记录排在前面", max(r["score"] for r in all_recs)
             > min(r["score"] for r in all_recs))]


@case
def intent_reorders_without_inventing():
    _d, by_lat = _recs(intent={"terms": ["latency", "dispatcher"], "slots": [], "avoid": []})
    _d2, by_acc = _recs(intent={"terms": ["accuracy", "reranker"], "slots": [], "avoid": []})
    return [("方向命中会换掉第一条", by_lat[0]["span"] != by_acc[0]["span"]),
            ("命中 latency 的方向优先取 latency 句", by_lat[0]["page"] == 5),
            ("命中 accuracy 的方向优先取 accuracy 句", by_acc[0]["metric"] == "accuracy"),
            ("换方向不增删记录数", len(by_lat) == len(by_acc)),
            ("两个方向都零自证问题", not extract.verify_records(by_lat, {"W9": _doc()})
             and not extract.verify_records(by_acc, {"W9": _doc()}))]


CORPUS_LINES = [
    "As shown in Table 8, the total cost decreases from 2721.92 to 2697.17 for the 50-customer case.",
    "The delivery cost falls from -4.9% to -1.9% between the two dispatch cases.",
    "3.4. Drone Energy Consumption Model The energy use grows 8 percent with payload.",
    "Maximum utilization coefficient of drone battery (<1) is set in Equation (5).",
    "the unit delivery distance cost ratio of the truck and drone is set to 5:1 in this study.",
    "As shown in Figure 9, we observed an average accuracy of 88.1 percent on four datasets.",
    "Accuracy on the Stanford Drone Dataset reaches 91.4 percent over 5000 images.",
    "The energy overhead is -3.2 percent relative to the diesel baseline on 12 routes.",
]


@case
def label_numbers_never_become_measurements():
    f = [extract.extract_line(t) for t in CORPUS_LINES]
    return [("表号 8 不当数值，取区间末端", f[0]["value"]["num"] == 2697.17),
            ("复合修饰 50-customer 不当数值", f[0]["value"]["t"] != "50"),
            ("负值取区间末端 -1.9", f[1]["value"]["t"] == "-1.9" and f[1]["value"]["num"] == -1.9),
            ("变化区间两端都带符号", f[1]["delta"]["num"] == [-4.9, -1.9]),
            ("无区间的负值也带符号落地", f[7]["value"]["t"] == "-3.2" and f[7]["value"]["num"] == -3.2),
            ("章节号 3.4 不当数值", f[2]["value"]["num"] == 8.0),
            ("括号里的符号定义不产记录", not extract.is_result(f[3])),
            ("比值 5:1 的两端都不当测量值", not extract.is_result(f[4])),
            ("图号 9 不当数值", f[5]["value"]["num"] == 88.1),
            ("小写 four datasets 不算数据集", "dataset" not in f[5].get("dataset", {}).get("t", "")),
            ("专名数据集整名保留", f[6]["dataset"]["t"] == "Stanford Drone Dataset"),
            ("跨过窗口右界的单位不会被丢", f[6]["unit"]["t"] == "percent"),
            ("字面串仍可逐字回读", all(t[x["i"]:x["j"]] == x["t"]
                                    for t, fl in zip(CORPUS_LINES, f) for x in fl.values()))]


@case
def corpus_shaped_lines_survive_the_verifier():
    doc = evidence.Doc(list(CORPUS_LINES), "pdf", "", "Corpus Shaped Doc")
    recs = extract.records_from_doc("W8", doc, None, 9, 2026, "Corpus Shaped Doc")
    probs = extract.verify_records(recs, {"W8": doc})
    return [("自证零问题", not probs),
            ("确实产出了记录", len(recs) >= 3),
            ("负值进了记录", any(r["value"] is not None and r["value"] < 0 for r in recs)),
            ("符号定义行不进记录", not any("utilization coefficient" in r["span"] for r in recs)),
            ("比值行不进记录", not any("5:1" in r["span"] for r in recs)),
            ("每条都还带着数值", all(r["value"] is not None for r in recs))]


@case
def unit_must_belong_to_the_metric():
    lines = [
        "The average speed is 30 km/h, and the unit delivery cost is about 2 dollars per km.",
        "Total travel distance falls by 12 percent when the payload grows to 5 kg.",
        "Noise reaches 62 dB near the depot, while the acceptance rate is 71 percent.",
        "Latency drops to 96 ms while the energy use is 1.4 kWh per flight.",
        "customer numbers rose from 10 to 50, whereas our method keeps the routes",
    ]
    f = [extract.extract_line(t) for t in lines]
    return [("成本不取速度：2 dollars 而不是 30 km/h",
             f[0]["value"]["num"] == 2.0 and f[0]["unit"]["t"] == "dollars"),
            ("航程取百分比而不是 5 kg", f[1]["value"]["num"] == 12.0
             and f[1]["unit"]["t"] == "percent"),
            ("噪声取 dB", f[2]["metric"]["which"] == "noise" and f[2]["unit"]["t"] == "dB"),
            ("时延取 ms", f[3]["value"]["num"] == 96.0 and f[3]["unit"]["t"] == "ms"),
            ("没有指标只有区间 → 不成记录", not extract.is_result(f[4]) and "delta" in f[4])]


@case
def range_must_wrap_the_chosen_number():
    f = extract.extract_line("As the number of no-entry zones increases from 1 to 3, "
                             "the total cost decreases from 2826.41 to 2411.09 in this run.")
    g = extract.extract_line("When the horizontal flight speed is 0, the hovering power and "
                             "energy consumption of the drone can be derived as follows.")
    return [("实验规模区间不当成本变化区间", f["delta"]["num"] == [2826.41, 2411.09]),
            ("数值取这条区间自己的末端", f["value"]["num"] == 2411.09),
            ("条件设定里的裸 0 不配当能耗结果", not extract.is_result(g)),
            ("裸 0 也确实没进数值字段", "value" not in g),
            ("『labelled as 2』是条目编号不是取值", not extract.is_result(
                extract.extract_line("The goal of the function labelled as 2 is to minimise "
                                     "the distance or travel time for each vehicle here.")))]


@case
def unit_can_sit_on_either_side_of_the_number():
    money = "We provide delivery services to all customers, at a total delivery cost of $232.1869."
    post = "the unit delivery cost is about 1.5 $ per kilometer in the pricing table."
    wrong_dim = "Total travel distance falls to 7 dollars per route in the cheapest plan."
    f, g, h = (extract.extract_line(t) for t in (money, post, wrong_dim))
    return [("前置货币符号也算这个数值的单位", f["unit"]["t"] == "$"),
            ("前置单位不吞掉数值本身", f["value"]["num"] == 232.1869),
            ("后置货币符号同样采纳", g["unit"]["t"] == "$" and g["value"]["num"] == 1.5),
            ("量纲不配的整行都不成记录", not extract.is_result(h) and "unit" not in h),
            ("三行都还能逐字回读", all(t[x["i"]:x["j"]] == x["t"]
                                      for t, fl in zip((money, post, wrong_dim), (f, g, h))
                                      for x in fl.values()))]


@case
def chinese_interval_takes_the_after_value():
    lines = [
        "总成本由 4777.05 元降至 4723.62 元。",
        "准确率由 91.4% 提升至 95.2%。",
        "总配送时间由12min缩短至9min。",
        "在 8 组配送算例上，总航程由 320 km 优化至 96 km。",
    ]
    f = [extract.extract_line(t) for t in lines]
    return [("元区间取末端而不是改进前", f[0]["value"]["num"] == 4723.62),
            ("末端自己的单位跟着走", f[0]["unit"]["t"] == "元"),
            ("带 % 的中文区间也认", f[1]["value"]["num"] == 95.2 and f[1]["delta"]["num"] == [91.4, 95.2]),
            ("数字与单位之间不写空格也认", f[2]["value"]["num"] == 9.0
             and f[2]["unit"]["t"] == "min"),
            ("优化至 这种动词并入区间", f[3]["delta"]["num"] == [320.0, 96.0]),
            ("23 字无空格的中文结果句不再被 24 字符门槛丢掉",
             review.sent_min_len("总成本由4777.05元降至4723.62元。") == review._MIN_SENT_CJK
             and len("总成本由4777.05元降至4723.62元。") < 24
             and extract.extract_line("总成本由4777.05元降至4723.62元。")["value"]["num"] == 4723.62),
            ("拉丁短句仍按 24 字符门槛", review.sent_min_len("The cost falls.") == review._MIN_SENT),
            ("区间两端都还能逐字回读", all(t[x["i"]:x["j"]] == x["t"]
                                         for t, fl in zip(lines, f) for x in fl.values()))]


@case
def delta_and_direction_read_differently_in_the_table():
    lines = ["Journal Header Vol 4 No 1. Copyright notice and licensing text here.",
             "总成本由 4777.05 元降至 4723.62 元。",
             "The total cost falls by 8.29 percent on 100 instances.",
             "We provide delivery services at a total delivery cost of $232.1869."]
    doc = evidence.Doc(lines, "pdf", "", "Change Doc")
    recs = extract.records_from_doc("W7", doc, None, 9, 2026, "Change Doc")
    md = extract.render_table(recs, {"cell": "测试"})
    return [("改进前后写成区间", "变化 4777.05→4723.62" in md),
            ("只有方向词时不冒充数值", "变化 仅方向词：down" in md),
            ("两种强弱不混在同一格而无标注", "变化 - " in md or "变化 - ｜" in md),
            ("货币单位进了表", "232.1869 $" in md),
            ("表仍然零自证问题", not extract.verify_records(recs, {"W7": doc}))]


@case
def chinese_section_numbers_are_not_measurements():
    lines = [
        "2.3 性能适配与能耗协同管控技术",
        "5.2 高精度传感器与多元化数据融合的创新方法",
        "只有57%且平均路径调整还延迟超2.3s,由于火场环境不",
        "该模型的求解时间见 3.4 节，实验参数见表 2。",
        "3 Methods and Materials The drone fleet used in this study has 12 rotors.",
    ]
    f = [extract.extract_line(t) for t in lines]
    return [("章节标题 2.3 不配当能耗", not extract.is_result(f[0])),
            ("章节标题 5.2 不配当准确率", not extract.is_result(f[1])),
            ("裸 s 也是秒：延迟 2.3s 成记录", f[2]["value"]["num"] == 2.3
             and f[2]["unit"]["t"] == "s" and f[2]["metric"]["which"] == "latency"),
            ("后置「节」是标号", not extract.is_result(f[3]) or f[3]["value"]["t"] != "3.4"),
            ("英文章节标题 3 Methods 不当数值", not extract.is_result(f[4])
             or f[4]["value"]["num"] != 3.0),
            ("标题行整行不进记录", not any(
                r["span"].startswith(("2.3", "5.2"))
                for r in extract.records_from_doc(
                    "W6", evidence.Doc(["Journal Header Vol 4 No 1. Copyright notice text.", *lines],
                                       "pdf", "", "ZH Doc"), None, 9, 2025, "ZH Doc")))]


@case
def bare_years_are_not_measurements():
    """年份守卫：`latency = 2016` 这类假记录全部来自把参考文献年份当成取值。"""
    lines = [
        "Latency was reported in 2016 for the same routing problem.",
        "The cohort recruited patients from 2015 to 2020, and accuracy reached 81.7 percent.",
        "Precision improved after 2018 when the pipeline was rebuilt.",
    ]
    f = [extract.extract_line(t) for t in lines]
    return [("裸年份 2016 不配当时延取值", "value" not in f[0]),
            ("年份区间不配当变化区间", "delta" not in f[1]),
            ("同句里的真数值照旧保住", f[1]["value"]["num"] == 81.7
             and f[1]["unit"]["t"] == "percent"),
            ("精度不取 2018", "value" not in f[2])]


@case
def number_glued_to_a_letter_is_a_symbol_not_a_value():
    lines = ["16S rRNA sequencing showed increased Shannon diversity.",
             "The 5-HT level fell after the intervention."]
    f = [extract.extract_line(t) for t in lines]
    return [("16S 不配当 Shannon 指数的取值", not extract.is_result(f[0])),
            ("指标仍然识别出来", f[0]["metric"]["which"] == "Shannon index"),
            ("5-HT 不配当任何取值", not extract.is_result(f[1]))]


@case
def biomedicine_metrics_read_their_own_literals():
    """生医词表：量表分、多样性指数、丰度、浓度各自只吃自己量纲的字面数字。"""
    lines = [
        "HAMD scores fell from 24.6 to 12.3 points in the probiotic group (n = 62 patients).",
        "The Shannon index was 3.42 in responders versus 2.87 in non-responders.",
        "Relative abundance of Bacteroides reached 18.4 percent after the intervention.",
        "Serum BDNF was 21.5 ng/mL at baseline and 28.9 ng/mL at week 8.",
        "SAS 9.4 software was used for all statistical analyses.",
        "肠道菌群干预后抑郁评分由 45.12 分降至 20.33 分，共 60 例。",
    ]
    f = [extract.extract_line(t) for t in lines]
    doc = evidence.Doc(lines, "pdf", "", "Biomed Doc")
    recs = extract.records_from_doc("W77", doc, None, 9, 2025, "Biomed Doc")
    return [("量表分取区间右端", f[0]["metric"]["which"] == "HAMD"
             and f[0]["value"]["num"] == 12.3),
            ("英文样本量读回 62", f[0]["n"]["num"] == 62.0),
            ("变化区间两端都来自字面", f[0]["delta"]["num"] == [24.6, 12.3]),
            ("多样性指数成记录", f[1]["metric"]["which"] == "Shannon index"
             and f[1]["value"]["num"] == 3.42),
            ("丰度取百分比", f[2]["unit"]["t"] == "percent"),
            ("浓度单位跟着数值走", f[3]["metric"]["which"] == "BDNF"
             and f[3]["unit"]["t"] == "ng/mL"),
            ("统计软件 SAS 9.4 不是量表", not extract.is_result(f[4])),
            ("中文量表分取降后的值与「分」", f[5]["value"]["num"] == 20.33
             and f[5]["unit"]["t"] == "分"),
            ("中文「60 例」算样本量", f[5]["n"]["num"] == 60.0),
            ("每个字段仍是 span 字面子串", not extract.verify_records(
                recs, {"W77": doc}))]


def _make_pdf(path, lines):
    import fitz
    d = fitz.open()
    for i in range(0, len(lines), 6):
        pg = d.new_page()
        for j, ln in enumerate(lines[i:i + 6]):
            pg.insert_text((54, 90 + 34 * j), ln, fontsize=9)
    d.save(path)
    d.close()


@case
def run_offline_end_to_end():
    """切片 + 缓存 PDF → 抽取出对照表，全程离线且抽取层自证零问题。"""
    tmp = tempfile.mkdtemp(prefix="lr_extract_")
    real_path = fetch._path
    try:
        rdir, cdir, out_dir = (os.path.join(tmp, x) for x in ("rows", "cache", "out"))
        os.makedirs(rdir)
        os.makedirs(cdir)
        fetch._path = lambda url, ext=".pdf": os.path.join(
            cdir, re.sub(r"[^A-Za-z0-9._-]", "_", url)[:150].rstrip("_") + ext)
        _make_pdf(fetch._path("https://example.org/cached.pdf"), [
            "We benchmark 42 models on 9 datasets and report an average accuracy of 81.7 percent.",
            "Retrieval augmentation reduces hallucination rates from 18.2 to 6.5 percent overall.",
            "The ablation removes the reranker and loses 3.1 points of recall on the test split.",
            "Training takes 4.6 GPU hours per run on eight accelerators with a batch size of 256.",
            "Latency falls from 320 ms to 96 ms once the dispatcher is cached on 12 routes.",
            "Human evaluation prefers the augmented outputs in 63 percent of the paired trials.",
            "Cross-lingual transfer stays positive when the pivot language is not English only.",
            "Error analysis shows retrieval failures dominate the remaining bad generations here.",
            "We release all prompts and evaluation scripts to support the reproducibility claims.",
        ])
        works = [{
            "id": "https://openalex.org/WA1", "doi": "https://doi.org/10.1/test.a1",
            "title": "A benchmark of retrieval augmentation for low resource tasks",
            "publication_year": 2024, "cited_by_count": 12, "type": "article", "language": "en",
            "best_oa_location": {"pdf_url": "https://example.org/cached.pdf",
                                 "landing_page_url": "https://example.org/a1"},
            "abstract_inverted_index": {w: [i] for i, w in enumerate(ABSTRACT.split())},
        }, {
            "id": "https://openalex.org/WA2", "doi": "https://doi.org/10.1/test.a2",
            "title": "A survey of evaluation protocols for retrieval systems",
            "publication_year": 2023, "cited_by_count": 3, "type": "review", "language": "en",
            "best_oa_location": {"pdf_url": "https://example.org/absent.pdf",
                                 "landing_page_url": "https://example.org/a2"},
            "abstract_inverted_index": {w: [i] for i, w in enumerate(ABSTRACT.split())},
        }]
        with open(os.path.join(rdir, "测试学科__en.json"), "w", encoding="utf-8") as f:
            json.dump({"meta": {"query": "retrieval augmentation", "side": "en",
                                "sort": "relevance_score:desc", "since": 2018,
                                "disc": "测试学科", "n_returned": 2}, "rows": works},
                      f, ensure_ascii=False)
        res = extract.run(cell="测试学科", limit=10, out_dir=out_dir, rdir=rdir, quiet=True)
        sig, recs, probs = res["signature"], res["records"], res["problems"]
        led = json.load(open(res["files"]["json"], encoding="utf-8"))
        table = open(res["files"]["table"], encoding="utf-8").read()
        return [("两份产物落盘", all(os.path.exists(p) for p in res["files"].values())),
                ("抽取层自证零问题", not probs),
                ("只有已核验全文那篇出记录", len({r["work"] for r in recs}) == 1),
                ("确实抽到了结果记录", sig["records"] >= 3),
                ("每条都带数值", all(r["value"] is not None for r in recs)),
                ("至少一条点名了指标", sig["with_metric"] >= 1),
                ("json 与内存记录同数", led["signature"]["records"] == len(recs)
                 and len(led["records"]) == len(recs)),
                ("对照表有表头与口径行", "| 指标 | 记录数 |" in table and "字面子串" in table),
                ("抽到了带变化区间的记录", sig["with_delta"] >= 1),
                ("变化区间在明细行里渲染成 起→止", all(
                    "%g→%g" % (x["delta"][0], x["delta"][1]) in table
                    for x in recs if x["delta"])),
                ("表里出现抽到的指标", any(r["metric"] in table for r in recs if r["metric"])),
                ("摘要档文献不进抽取", sig["fulltext"] == 1),
                ("产物带抽取规则版本，数字能对回规则", sig["rules"] == extract.RULES)]
    finally:
        fetch._path = real_path
        shutil.rmtree(tmp, ignore_errors=True)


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
            print("%s  %-34s %s" % ("PASS" if ok else "FAIL", mod, label))
        print("\n%d/%d 通过" % (len(rows) - len(bad), len(rows)))
    return {"total": len(rows), "failed": len(bad),
            "failures": ["%s :: %s" % (m, l) for m, l, ok in rows if not ok]}


if __name__ == "__main__":
    raise SystemExit(1 if run()["failed"] else 0)
