"""dossier（写作契约层）离线自检：锚点可回查、编号稳定、坏草稿必须逐条抓出。

四件事同时成立，这一层才配交付给写作者：
  1. 锚点编号只由（文献, 页码, 字面串）决定，重跑不跳号；数值锚点的 token 含 value/delta/n；
  2. 契约里的分节、缺口、禁令都能从 analysis.json 复算出来，不多加一个凭空的节；
  3. 好草稿零违规；注入的结构性问题（档位、编号、参考、缺口、数字回读、禁用词）逐条命中；
  4. 过了校验就渲染交付稿，引用编号与参考文献顺序一致，缺口逐条落成文字。

全程离线：不建索引、不读缓存、不联网；真实素材包只做结构核对，产物缺失就跳过那一条。
"""

import copy
import json
import os
import sys

try:  # 作为包成员运行：`python -m litreview dossiertest` / `python -m litreview.test_dossier`
    from . import config as C
    from . import dossier
    from . import fetch
except ImportError:  # 作为脚本直跑：`python litreview/test_dossier.py`（本文件末尾有 __main__ 入口）
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from litreview import config as C
    from litreview import dossier
    from litreview import fetch

MIN_TEXT = fetch.MIN_TEXT
W1 = "https://openalex.org/W1"
W2 = "https://openalex.org/W2"
W3 = "https://openalex.org/W3"
W4 = "https://openalex.org/W4"


def case(fn):
    fn._is_case = True
    return fn


# ---------------------------------------------------------------- 素材

CLAIMS = [
    {"source": W1, "title": "Time dependent delivery routing with drones", "year": 2025,
     "page": 8, "tier": "fulltext", "need": "detail", "slots": ["number"],
     "quote": "The total delivery cost falls from 4777.05 to 4723.62 under the proposed schedule.",
     "family": "result", "alt_spans": []},
    {"source": W2, "title": "A survey of drone routing for parcel delivery", "year": 2024,
     "page": 0, "tier": "abstract", "need": "conclusion", "slots": [],
     "quote": "A drone routing survey reports average cost deviations between 6.17% and 10.1%.",
     "family": "survey", "alt_spans": []},
    {"source": W3, "title": "Heuristic routing for last mile drones", "year": 2023,
     "page": 3, "tier": "fulltext", "need": "detail", "slots": ["method"],
     "quote": "A tabu search heuristic reduces the average route length by 12.5% on the benchmark set.",
     "family": "result", "alt_spans": []},
    {"source": W2, "title": "A survey of drone routing for parcel delivery", "year": 2024,
     "page": 0, "tier": "abstract", "need": "conclusion", "slots": [],
     "quote": "Open problems in drone delivery include energy constraints and urban regulation.",
     "family": "gap", "alt_spans": []},
    {"source": W4, "title": "Energy aware drone logistics", "year": 2022,
     "page": 0, "tier": "abstract", "need": "conclusion", "slots": [],
     "quote": "Energy efficient drone logistics remains an open problem for dense urban delivery.",
     "family": "survey", "alt_spans": []},
]


def _rec(work, page, metric, value, unit, span, delta=None, n=None, year=2025, title=""):
    return {"work": work, "page": page, "span": span, "fields": {}, "metric": metric,
            "value": value, "unit": unit, "model": "", "dataset": "", "n": n,
            "delta": delta, "dir": "", "year": year, "title": title, "score": 0}


RECORDS = [
    _rec(W1, 8, "cost", 4723.62, "",
         "The total delivery cost falls from 4777.05 to 4723.62 under the proposed schedule.",
         delta=[4777.05, 4723.62], year=2025),
    _rec(W1, 8, "cost", 6.17, "%",
         "the total distribution cost drops by an average of 6.17% compared with the baseline",
         year=2025),
    _rec(W3, 3, "travel distance", 12.5, "%",
         "the tabu search heuristic reduces the average route length by 12.5% on the benchmark set",
         year=2023),
]


def _meta(work, year, title, verdict="ok", text_len=MIN_TEXT + 100, has_abstract=True):
    return {"work": work, "title": title, "year": year, "doi": "https://doi.org/10.1/" + work[-2:],
            "host": "", "verdict": verdict, "text_len": text_len,
            "has_abstract": has_abstract, "path": "x.pdf", "route": "pdf"}


POOL_RECS = [
    _meta(W1, 2025, "Time dependent delivery routing with drones"),
    _meta(W2, 2024, "A survey of drone routing for parcel delivery",
          verdict="blocked", text_len=0),
    _meta(W3, 2023, "Heuristic routing for last mile drones"),
    _meta(W4, 2022, "Energy aware drone logistics", verdict="blocked", text_len=0),
    # 元数据档且没有摘要、也没有锚点：只配进元数据表，不该进参考文献池。
    _meta("https://openalex.org/W5", 2021, "Metadata only record",
          verdict="blocked", text_len=0, has_abstract=False),
]


def _analysis():
    return {
        "clusters": [{"label": "cost", "metrics": ["cost"], "works": [W1],
                      "years": ["2025"], "zh": 0, "records": 2}],
        "conflicts": [{"metric": "cost", "unit": "%", "spread": 0.51, "cond": "口径未对齐",
                       "works": [W1, W3],
                       "low": {"work": W1, "short": "W1", "page": 8, "value": 6.17},
                       "high": {"work": W3, "short": "W3", "page": 3, "value": 12.5}}],
        "gaps": [
            {"id": "g1", "kind": "槽位", "gap": "number：有 3 处证据", "must_state": False, "close": ""},
            {"id": "g2", "kind": "槽位", "gap": "method：0 处证据（只能写未见报告）",
             "must_state": True, "close": ""},
            {"id": "g3", "kind": "槽位", "gap": "dataset：0 处证据（只能写未见报告）",
             "must_state": True, "close": ""},
            {"id": "g10", "kind": "切面",
             "gap": "检索意图里 2 个词在可见原文里一次都没出现：dispatch、低空物流",
             "terms": ["dispatch", "低空物流"], "must_state": True, "close": ""},
            {"id": "g11", "kind": "切面",
             "gap": "2 个意图词命中率≥60%，只能当背景词：delivery、drone",
             "terms": ["delivery", "drone"], "must_state": False, "close": ""},
        ],
        "matrix": [{"method": "W9", "named": False}],
        "angles": [{"term": "delivery", "role": "背景词", "ratio": 0.8, "df": 1, "works": [W1]}],
        "signature": {},
    }


def _env():
    """按 build() 的顺序装配素材包：锚点 → 文献池 → 分节 → 禁令 → 契约。"""
    anchors = dossier.quote_anchors(CLAIMS) + dossier.number_anchors(RECORDS)
    pool = dossier.reference_pool(POOL_RECS, anchors)
    an = _analysis()
    secs = dossier.sections(an, anchors, pool)
    forb = dossier.forbidden(an, pool)
    src = {"review": {"signature": {"intent": None}, "claims": CLAIMS, "records": POOL_RECS},
           "extract": {"signature": {}}, "analysis": {"signature": {}, "analysis": an},
           "paths": {"review": "r.json", "extract": "e.json", "analysis": "a.json"}}
    ct = dossier.contract_of("测试主题", src, anchors, pool, secs, forb)
    return ct, anchors


def _aid(anchors, work, kind, idx=0, value=None):
    got = [a for a in anchors if a["work"] == work and a["kind"] == kind
           and (value is None or dossier._num_key(a.get("value")) == dossier._num_key(value))]
    return got[idx]["id"]


def _good(ct=None, anchors=None):
    if ct is None or anchors is None:
        _ct, _anchors = _env()
        ct, anchors = ct or _ct, anchors or _anchors
    return {
        "rules": ct["rules"], "cell": ct["cell"], "title": "测试主题研究综述",
        "sections": [
            {"id": "S1", "sentences": [
                {"s": "在同一组配送算例上，总成本由 4777.05 降至 4723.62。",
                 "strength": "detail", "anchors": [_aid(anchors, W1, "number", value=4723.62)]},
                {"s": "与基准算法相比，平均成本降低 6.17%。",
                 "strength": "detail", "anchors": [_aid(anchors, W1, "number", value=6.17)]},
            ]},
            {"id": "X1", "sentences": [
                {"s": "两篇报告的降幅分别为 6.17% 与 12.5%，只能按口径未对齐处理。",
                 "strength": "detail",
                 "anchors": [_aid(anchors, W1, "number", value=6.17),
                             _aid(anchors, W3, "number", value=12.5)]},
            ]},
            {"id": "G1", "gaps": ["g2", "g3", "g10"], "sentences": [
                {"s": "方法维度未见报告。", "strength": "conclusion",
                 "anchors": [_aid(anchors, W2, "quote"), _aid(anchors, W4, "quote")]},
            ]},
        ],
        "references": [W1, W2, W3, W4],
    }


def _codes(rep):
    return [x["code"] for x in rep["violations"]]


# ---------------------------------------------------------------- 用例

@case
def anchors_are_sorted_numbered_and_recomputable():
    anchors = dossier.quote_anchors(CLAIMS) + dossier.number_anchors(RECORDS)
    q = [a for a in anchors if a["kind"] == "quote"]
    n = [a for a in anchors if a["kind"] == "number"]
    delta = next(a for a in n if a["value"] == 4723.62)

    def toks(a):
        return {dossier._num_key(t) for t in a["tokens"]}

    return [
        ("论点锚点按（文献,页,字面）排序",
         q == sorted(q, key=lambda a: (a["short"], a["page"], a["literal"]))),
        ("编号连续不跳号", [a["id"] for a in q] == ["S%04d" % i for i in range(1, len(q) + 1)]),
        ("数值锚点编号独立连续", [a["id"] for a in n] == ["N%04d" % i for i in range(1, len(n) + 1)]),
        ("数值锚点 token 含 value", all(dossier._num_key(a["value"]) in toks(a) for a in n)),
        ("区间锚点两端都能回读", dossier._num_key(4777.05) in toks(delta)
         and dossier._num_key(4723.62) in toks(delta)),
        ("每条锚点都带 tier/need/page", all(a["tier"] and a["need"] and a["page"] >= 0 for a in anchors)),
        ("锚点带字面串与所属文献", all(a["literal"] and a["work"] for a in anchors)),
    ]


@case
def reference_pool_drops_metadata_without_anchors():
    anchors = dossier.quote_anchors(CLAIMS) + dossier.number_anchors(RECORDS)
    pool = dossier.reference_pool(POOL_RECS, anchors)
    works = {p["work"] for p in pool}
    w1 = next(p for p in pool if p["work"] == W1)
    return [
        ("有锚点的四篇全部进池", works == {W1, W2, W3, W4}),
        ("池里每篇都登记了自己那几条锚点", all(p["anchors"] for p in pool)),
        ("数值锚点挂在该篇名下", _aid(anchors, W1, "number", value=6.17) in w1["anchors"]),
        ("摘要档标注为摘要", next(p for p in pool if p["work"] == W2)["tier"] == "abstract"),
        ("全文档档标注为全文档", w1["tier"] == "fulltext"),
        ("元数据档且无锚点的条目被丢掉", "https://openalex.org/W5" not in works),
        ("空锚点池下元数据条目一个都不收",
         {p["work"] for p in dossier.reference_pool(POOL_RECS, [])} == {W1, W2, W3, W4}),
    ]


@case
def sections_come_from_clusters_conflicts_gaps_and_language():
    ct, anchors = _env()
    by = {s["id"]: s for s in ct["sections"]}
    return [
        ("指标簇成主题节", "S1" in by and by["S1"]["kind"] == "theme" and by["S1"]["works"] == [W1]),
        ("分歧节带两侧锚点", "X1" in by and len(by["X1"]["anchors"]) == 2),
        ("缺口节的 must_state 只认标记过的", by["G1"]["must_state_gaps"] == ["g2", "g3", "g10"]),
        ("本节最少引用数来自可用锚点", by["S1"]["min_cites"] == 1),
        ("没有中文锚点就不硬造中文节", "Z1" not in by),
        ("契约的可数项与内容一致", ct["countable"]["must_state_gaps"] == 3
         and ct["countable"]["sections"] == len(ct["sections"])),
        ("契约带上新的违规码", "number_not_anchored" in ct["draft_codes"]
         and "forbidden_term" in ct["draft_codes"]),
        ("契约版本与草稿要求同一版", ct["rules"] == dossier.RULES),
    ]


@case
def forbidden_terms_distinguish_zero_hit_from_background():
    ct, _ = _env()
    zero = {f["what"]: f for f in ct["forbidden"]}
    return [
        ("0 命中的词进禁令", "dispatch" in zero and "低空物流" in zero),
        ("背景词也记下来", "delivery" in zero and "drone" in zero),
        ("0 命中的词只许描述检索范围", "检索范围" in zero["dispatch"]["allow"]),
        ("背景词允许叙述总体背景", "背景" in zero["delivery"]["allow"]),
        ("成因写清命中率", "0 次命中" in zero["dispatch"]["why"]),
    ]


@case
def good_draft_passes_clean_and_counts():
    ct, anchors = _env()
    rep = dossier.audit_draft(_good(ct, anchors), ct)
    return [
        ("好草稿零违规", rep["clean"] and not rep["violations"]),
        ("句子数如实统计", rep["counts"]["sentences"] == 4),
        ("用到的锚点跨四篇", rep["counts"]["anchors_used"] == 4),
        ("参考文献条数如实统计", rep["counts"]["references"] == 4),
    ]


@case
def injected_structural_violations_are_caught():
    ct, anchors = _env()
    good = _good(ct, anchors)
    rows = []

    def run(mutate, want):
        d = copy.deepcopy(good)
        mutate(d)
        codes = _codes(dossier.audit_draft(d, ct))
        rows.append(("注入 %s → %s" % (want, ",".join(codes) or "无"), want in codes))

    run(lambda d: d.update(rules="2026-11-01a"), "stale_contract")
    run(lambda d: d["sections"].pop(0), "section_missing")
    run(lambda d: d["sections"][0].update(sentences=[]), "section_empty")
    run(lambda d: d["sections"][0]["sentences"][0].update(anchors=[]), "no_evidence")
    run(lambda d: d["sections"][0]["sentences"][0].update(anchors=["N9999"]), "anchor_unknown")
    run(lambda d: d["sections"][1]["sentences"][0].update(strength="reference"), "bad_strength")
    run(lambda d: d["sections"][0]["sentences"][0].update(
        anchors=[_aid(anchors, W2, "quote")]), "detail_on_abstract")
    run(lambda d: d["references"].remove(W3), "work_not_in_pool")
    run(lambda d: d["references"].append("https://openalex.org/W8"), "reference_not_in_pool")
    run(lambda d: d["sections"][2].update(gaps=[]), "gap_not_stated")
    run(lambda d: d["sections"][0]["sentences"][1].update(
        s="与基准算法相比，平均成本降低 11.11%。"), "number_not_anchored")
    run(lambda d: d["sections"][0]["sentences"][1].update(
        s="用 dispatch 规则排程，平均成本降低 6.17%。"), "forbidden_term")
    # 本节两句都改引别簇的锚点：本簇一篇都没被引用，min_cites 才算没满足。
    run(lambda d: d["sections"][0].update(sentences=[
        {"s": "平均航程缩短 12.5%。", "strength": "detail",
         "anchors": [_aid(anchors, W3, "number", value=12.5)]}]), "section_under_cited")
    return rows


@case
def injected_uncited_reference_is_caught():
    ct, anchors = _env()
    d = _good(ct, anchors)
    # W4 在素材池里有锚点，但草稿既没列它也没引它：备料不是配额，不该报错。
    d["references"] = [W1, W2, W3]
    d["sections"][2]["sentences"][0]["anchors"] = [_aid(anchors, W2, "quote")]
    clean = dossier.audit_draft(d, ct)
    listed = dossier.audit_draft(dict(copy.deepcopy(d), references=[W1, W2, W3, W4]), ct)
    return [
        ("池里有锚点但没列进参考文献不算违规", clean["clean"]),
        ("列进参考文献却没引才算违规", "reference_uncited" in _codes(listed)),
    ]


@case
def number_readback_allows_years_and_thousands_but_not_invention():
    ct, anchors = _env()
    delta = next(a for a in anchors if a["work"] == W1 and a["kind"] == "number"
                 and a["value"] == 4723.62)
    pct = next(a for a in anchors if a["work"] == W1 and a["kind"] == "number" and a["value"] == 6.17)
    return [
        ("区间两端可回读", dossier.unreadable_numbers("由 4777.05 降至 4723.62。", [delta]) == []),
        ("千分位写法等价", dossier.unreadable_numbers("总成本 4,723.62。", [delta]) == []),
        ("百分数可回读", dossier.unreadable_numbers("降低 6.17%", [pct]) == []),
        ("编造的数字被抓", dossier.unreadable_numbers("降低 9.99%", [pct]) == ["9.99"]),
        ("年份由锚点元数据背书", dossier.unreadable_numbers("2025 年的实验。", [delta]) == []),
        ("年份不能顶替计数", dossier.unreadable_numbers("重复 2025 次。", [delta]) == ["2025"]),
        ("区间中间值不算两端之一", dossier.unreadable_numbers("降低 8.0%", [delta]) == ["8.0"]),
        ("没有数字的句子不报错", dossier.unreadable_numbers("这是一句纯文字。", [delta]) == []),
    ]


@case
def forbidden_terms_only_apply_to_theme_and_comparison_sections():
    ct, anchors = _env()
    d = _good(ct, anchors)
    d["sections"][0]["sentences"][1].update(s="用 dispatch 规则排程，成本降低 6.17%。")
    theme_codes = _codes(dossier.audit_draft(d, ct))
    d2 = _good(ct, anchors)
    d2["sections"][2]["sentences"].append(
        {"s": "检索范围包含 dispatch 与低空物流两类检索式。", "strength": "conclusion",
         "anchors": [_aid(anchors, W2, "quote")]})
    gap_codes = _codes(dossier.audit_draft(d2, ct))
    return [
        ("主题节里的 0 命中词被抓", "forbidden_term" in theme_codes),
        ("缺口节允许交代检索范围", "forbidden_term" not in gap_codes),
        ("其余结构仍然干净", gap_codes == []),
    ]


@case
def render_draft_keeps_citation_order_and_gap_declarations():
    ct, anchors = _env()
    md = dossier.render_draft(_good(ct, anchors), ct)
    return [
        ("标题取自草稿", md.startswith("# 测试主题研究综述")),
        ("每节都有小标题", "## S1" in md and "## X1" in md and "## G1" in md),
        ("引用编号按参考文献顺序", "<sup>[1]</sup>" in md and "<sup>[2]</sup>" in md),
        ("同篇多锚点不重复上标", "<sup>[1][1]</sup>" not in md),
        ("参考文献四条都在", all(("[%d]" % i) in md for i in (1, 2, 3, 4))),
        ("成稿不出现内部信息", "证据分级说明" not in md and "本节显式声明的证据缺口" not in md
         and "`g2`" not in md),
        ("缺口仍由正文句承载", "方法维度未见报告" in md),
    ]


@case
def render_draft_uses_heading_level_from_numbered_title():
    """章节分级：`3 结果` 是 H2，`3.1 纳入研究特征` 是 H3——否则成稿只有一层平铺标题。"""
    ct, anchors = _env()
    d = _good(ct, anchors)
    d["sections"][0]["title"] = "3 证据构成"
    d["sections"][1]["title"] = "3.1 纳入研究的特征"
    md = dossier.render_draft(d, ct)
    return [
        ("一位编号渲染成一级章节", "\n## 3 证据构成\n" in md),
        ("两位编号渲染成二级子节", "\n### 3.1 纳入研究的特征\n" in md),
        ("二级子节不会被当成一级章节", "\n## 3.1 " not in md),
    ]


@case
def real_dossier_contract_is_structurally_sound():
    """真实素材包：锚点编号、分节引用、参考挂载、可数项全部对得上（产物缺失则跳过）。"""
    path = os.path.join(C.OUT, "dossier-主题-无人机配送", "contract.json")
    if not os.path.isfile(path):
        return [("真实素材包存在（缺产物时跳过本组）", True)]
    ct = json.load(open(path, encoding="utf-8"))
    ids = [a["id"] for a in ct["anchors"]]
    by = {a["id"]: a for a in ct["anchors"]}
    quote_ids = [a["id"] for a in ct["anchors"] if a["kind"] == "quote"]
    num_ids = [a["id"] for a in ct["anchors"] if a["kind"] == "number"]
    return [
        ("锚点编号唯一", len(ids) == len(set(ids))),
        ("论点与数值各自连续有序", quote_ids == sorted(quote_ids) and num_ids == sorted(num_ids)),
        ("每节引用的锚点都在池里",
         all(i in by for s in ct["sections"] for i in s.get("anchors") or [])),
        ("每一篇挂的锚点都在池里",
         all(i in by for p in ct["references"] for i in p.get("anchors") or [])),
        ("可数项与内容一致", ct["countable"]["anchors"] == len(ct["anchors"])
         and ct["countable"]["works"] == len(ct["references"])),
        ("缺口节声明了必须声明的缺口",
         any(s["id"] == "G1" and s.get("must_state_gaps") for s in ct["sections"])),
        ("数值锚点的 value 能从 token 读回", all(
            dossier._num_key(a["value"]) in {dossier._num_key(t) for t in a["tokens"]}
            for a in ct["anchors"] if a["kind"] == "number")),
        ("新增的违规码进了契约", "number_not_anchored" in ct["draft_codes"]),
    ]


@case
def forbidden_skips_terms_that_appear_in_sampled_titles():
    """样本极少时，「0 命中」会把主题词全判成禁词；标题里出现的词不许进禁令。"""
    an = _analysis()
    an["gaps"].append({"id": "g99", "kind": "切面",
                       "gap": "检索意图里 1 个词在 1 篇有数值记录的文献里一次都没出现：physics",
                       "terms": ["physics"], "must_state": False, "close": ""})
    recs = [{"title": "Physics textbook analysis in secondary school"}]
    forb = {f["what"] for f in dossier.forbidden(an, [], recs)}
    return [("标题里出现的词不进禁令", "physics" not in forb),
            ("标题里没有的词仍进禁令", "dispatch" in forb),
            ("背景词仍保留", "delivery" in forb)]


@case
def author_sections_need_no_anchors_but_evidence_sections_do():
    """综述的方法/讨论/结论由作者写，不是证据断言：允许不引锚点；证据节仍必须引。"""
    ct, anchors = _env()
    d = _good(ct, anchors)
    d["sections"].append({"id": "M1", "kind": "author", "title": "方法",
                          "sentences": [{"s": "检索在 OpenAlex 进行，时间窗为 2018 年以后。",
                                         "strength": "conclusion"}]})
    clean = dossier.audit_draft(d, ct)
    d2 = _good(ct, anchors)
    d2["sections"][0]["sentences"][0]["anchors"] = []
    miss = dossier.audit_draft(d2, ct)
    return [("作者节不引锚点也过", clean["clean"]),
            ("证据节不引锚点仍报 no_evidence", "no_evidence" in _codes(miss))]


@case
def audit_scope_does_not_claim_semantic_entailment():
    """契约检查字面定位/结构，不得把它描述成自动证明主张受引文支持。"""
    ct, anchors = _env()
    draft = _good(ct, anchors)
    draft["sections"][0]["sentences"][0]["s"] = "该干预必然治愈所有患者并且没有任何风险。"
    structurally_clean = dossier.audit_draft(draft, ct)["clean"]
    notice = dossier.SEMANTIC_SCOPE_NOTICE
    return [("极端改写仍只说明结构校验不检查语义蕴含", structurally_clean),
            ("契约审计输出明确要求作者核对语义支持",
             "不判断引文在语义上是否支持整句主张" in notice and "逐条核对原文" in notice)]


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
            print("%s  %-52s %s" % ("PASS" if ok else "FAIL", mod, label))
        print("\n%d/%d 通过" % (len(rows) - len(bad), len(rows)))
    return {"total": len(rows), "failed": len(bad),
            "failures": ["%s :: %s" % (m, l) for m, l, ok in rows if not ok]}


if __name__ == "__main__":
    raise SystemExit(1 if run()["failed"] else 0)
