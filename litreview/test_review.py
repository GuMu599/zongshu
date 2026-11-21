"""review 模块的离线自检：坏引文必须被抓出来，好引文必须一路放行。

不联网：全文档用内存里的 evidence.Doc 构造；端到端用例把 PDF 生成到临时目录，
并临时把 fetch._path 指向该目录，绝不读写真实的 litreview_cache/ 与 litreview_out/。
"""

import html
import json
import os
import re
import shutil
import tempfile

from . import evidence
from . import fetch
from . import review
from . import verify

ABSTRACT = ("This paper studies retrieval augmentation for low-resource Chinese tasks. "
            "Accuracy improves 12.4 points on four benchmarks.")

DOC = evidence.Doc([
    "Journal Header Vol 12 No 3. Copyright notice and licensing text for the paper.",
    "We benchmark 42 models on 9 datasets and report an average accuracy of 81.7 percent.",
    "本文提出一种面向中文少样本场景的检索增强方法，实验在四个公开数据集上完成。",
    "Fig. 3: an illustration of the pipeline stages and their connections in the figure.",
], "pdf", "", "Test Doc")

# 一篇「多个方向都能引」的全文：成本/能耗、人群接受度、算法各自有独立正文句
UAV_DOC = evidence.Doc([
    "Journal of Low-Altitude Logistics, editorial board, subscription and copyright notices.",
    "The routing cost grows 18.6 percent when the payload exceeds 5 kilograms on the 12 km corridor.",
    "Prior work ignores energy use, so we report flight time in minutes for each baseline.",
    "A questionnaire of 312 respondents shows that residents accept night flights only below 42 decibels.",
    "本文提出一种改进遗传算法，在 8 组配送算例上将总航程缩短 14.2%。",
    "Fig. 2: a map of the study area with the roads and the weather stations.",
], "pdf", "", "UAV Doc")

INTENT_COST = {"terms": ["cost", "kilograms", "payload", "energy", "flight"],
               "slots": ["cost", "number"], "avoid": []}
INTENT_PEOPLE = {"terms": ["questionnaire", "respondents", "residents", "decibels"],
                 "slots": ["dataset", "number"], "avoid": []}


def _rec(wid="W1", **kw):
    """一条已复核完毕的取样记录（字段与 review.judge 的产物同构）。"""
    r = {"work": "https://openalex.org/" + wid, "title": "A survey test paper", "doi": "",
         "host": "example.org", "url": "https://example.org/%s.pdf" % wid, "route": "pdf",
         "has_abstract": True, "abstract": ABSTRACT, "year": 2024, "cited": 50,
         "type": "article", "tier_gate": "fulltext", "gate_kind": "", "gate_reasons": [],
         "low_signal": False, "path": "/tmp/%s.pdf" % wid, "verdict": "ok",
         "pages": 4, "text_len": 12000, "is_pdf": True, "complete": True,
         "recheck_error": ""}
    r.update(kw)
    return r


def _abstract_rec(wid="W2", **kw):
    kw.setdefault("cited", 8)
    return _rec(wid, tier_gate="abstract", verdict="no_fulltext", path="", pages=0,
                text_len=0, is_pdf=False, complete=False, **kw)


def _meta_rec(wid="W3", **kw):
    kw.setdefault("cited", 0)
    return _abstract_rec(wid, has_abstract=False, abstract="", **kw)


def _not_cached_rec(wid="W5", **kw):
    return _rec(wid, verdict="not_cached", path="", pages=0, text_len=0,
                is_pdf=False, complete=False, **kw)


def _skip_rec(wid="W4", **kw):
    return _rec(wid, tier_gate="skip", gate_kind="blocked_host", verdict="", path="",
                pages=0, text_len=0, is_pdf=False, complete=False, **kw)


def _corpus(recs, docs=None):
    """走真实的 corpus_from_row 定档，再把内存 Doc 挂进全文档条目（离线自证的唯一妥协点）。"""
    cor = verify.corpus_from_row({"samples": recs})
    for wid, d in (docs or {}).items():
        if wid in cor:
            cor[wid]["doc"] = d
    return cor


def case(fn):
    fn._is_case = True
    return fn


@case
def tier_decided_by_recheck():
    """档位只认复核结论：verdict 不是 ok、或正文不足 400 字，一律降档。"""
    return [("ok + 正文达标 = 全文档", review.tier_of(_rec("W1")) == "fulltext"),
            ("ok + 正文不足 400 字要降档", review.tier_of(_rec("W1b", text_len=120)) == "abstract"),
            ("partial 不算全文档", review.tier_of(_rec("W1c", verdict="partial")) == "abstract"),
            ("not_cached 不算全文档", review.tier_of(_not_cached_rec("W1d")) == "abstract"),
            ("无摘要 = 元数据档", review.tier_of(_meta_rec("W3")) == "metadata")]


@case
def claims_graded_by_tier():
    """全文档给可定位片段 + 页码，摘要档只给结论级转述且不给页码，元数据档只进参考文献。"""
    recs = [_rec("W1"), _abstract_rec("W2"), _meta_rec("W3")]
    claims, dropped = review.claims_from(recs, {"https://openalex.org/W1": DOC})
    by = {c["source"]: c for c in claims}
    ft = by["https://openalex.org/W1"]
    return [("三档各有论点", len(claims) >= 3 and not dropped),
            ("全文档片段可逐字定位", bool(ft["quote"]) and ft["page"] in DOC.locs(ft["quote"])[0]),
            ("全文档论点带页码", ft["need"] == "detail" and ft["page"] > 0),
            ("摘要档不给页码", by["https://openalex.org/W2"]["page"] == 0),
            ("摘要档 need 是 conclusion", by["https://openalex.org/W2"]["need"] == "conclusion"),
            ("元数据档只进参考文献", by["https://openalex.org/W3"]["need"] == "reference"
             and not by["https://openalex.org/W3"]["quote"])]


@case
def abstract_numbers_do_not_upgrade():
    """摘要里出现数值也不许升 detail——detail 必须有全文页码。"""
    rec = _abstract_rec("W2", abstract="Overall accuracy rises 12.4 percent on the test set.")
    claim = review.claims_from([rec], {})[0][0]
    return [("带数值的摘要档仍是 conclusion", claim["need"] == "conclusion"),
            ("它不带页码", claim["page"] == 0)]


@case
def cjk_span_selectable():
    """中文一行 30 字上下就换行：抽句必须能命中中文正文行，不能只剩英文行。"""
    lines = [ln for _p, ln in evidence.body_lines(DOC.pages)]
    cjk = [ln for ln in lines if re.search(r"[一-鿿]", ln)]
    quote, page, alts = review.best_span(_rec("W1"), DOC)
    hits = DOC.locs(quote)[0]
    return [("中文正文行进 body_lines 候选", bool(cjk)),
            ("抽出的片段可定位", bool(quote) and page > 0),
            ("标注页码在全部命中页里", page in hits),
            ("同篇其它候选片段一并留档", len(alts) >= 1)]


@case
def intent_changes_the_quote():
    """综述方向调整必须真的换证据：同一篇文献，两种意图抽出不同句子，命中不了就不给证据。"""
    rec = _rec("W1", title="Energy-aware routing for cargo drones")
    q_cost, p_cost, _a = review.best_span(rec, UAV_DOC, intent=INTENT_COST)
    q_ppl, p_ppl, _b = review.best_span(rec, UAV_DOC, intent=INTENT_PEOPLE)
    q_plain, _pc, _c = review.best_span(rec, UAV_DOC)
    q_avoid, _pa, _aa = review.best_span(rec, UAV_DOC,
                                         intent=dict(INTENT_PEOPLE, avoid=["decibels"]))
    narrow = {"terms": ["quantum cryptography"], "slots": [], "avoid": []}
    q_narrow, pn, an = review.best_span(rec, UAV_DOC, intent=narrow)
    w_cost = review.intent_of(rec, INTENT_COST)
    w_ppl = review.intent_of(rec, INTENT_PEOPLE)
    return [("同一篇换意图就换片段", q_cost and q_ppl and q_cost != q_ppl),
            ("成本方向落到能耗句", "18.6 percent" in q_cost),
            ("人群方向落到问卷句", "312 respondents" in q_ppl),
            ("两个方向都可逐字定位", bool(UAV_DOC.locs(q_cost)[0]) and bool(UAV_DOC.locs(q_ppl)[0])),
            ("标注页码都在全部命中页里", p_cost in UAV_DOC.locs(q_cost)[0]
             and p_ppl in UAV_DOC.locs(q_ppl)[0]),
            ("槽位标注随方向变", "cost" in review.slots_of(q_cost, w_cost)
             and "dataset" in review.slots_of(q_ppl, w_ppl)),
            ("avoid 命中即不作该方向证据", q_avoid != q_ppl and "decibels" not in q_avoid),
            ("方向太窄时宁缺毋滥", q_narrow == "" and pn == 0 and an == []),
            ("无计划意图时仍按通用偏好抽句", bool(q_plain) and bool(UAV_DOC.locs(q_plain)[0])),
            ("无计划意图取自标题词", review.intent_of(rec)["source"] == "title"
             and review.intent_of(rec, INTENT_COST)["source"] == "plan")]


@case
def per_doc_multi_claims_are_distinct():
    """一篇只引一句会低估证据：多篇多点抽取，但同篇内不得重复引同一句。"""
    rec = _rec("W1", title="Energy-aware route planning for cargo drone delivery")
    docs = {"https://openalex.org/W1": UAV_DOC}
    one, _d1 = review.claims_from([rec], docs, per_doc=1)
    three, _d2 = review.claims_from([rec], docs, per_doc=3)
    q3 = [c["quote"] for c in three]
    cor = _corpus([rec], docs)
    rep = verify.audit([verify.Claim(c["text"], c["source"], c["need"], c["quote"], c["page"])
                       for c in three], cor)
    return [("per_doc=1 只出一条", len(one) == 1),
            ("per_doc=3 抽出多条", len(three) > len(one)),
            ("同篇片段互不重复", len(set(q3)) == len(q3)),
            ("每条都带连续 rank", sorted(c["rank"] for c in three) == list(range(1, len(three) + 1))),
            ("每条都能逐字定位", all(UAV_DOC.locs(q)[0] for q in q3)),
            ("多点抽取仍零违规", not rep.findings and rep.clean == rep.total)]


@case
def intent_decides_sampling_order():
    """取样顺序：有方向时方向命中压过被引数，没方向时才退回被引降序。"""
    def work(wid, title, cited, url):
        return {"id": "https://openalex.org/" + wid, "doi": "", "title": title,
                "display_name": title, "cited_by_count": cited, "publication_year": 2024,
                "type": "article", "language": "en",
                "primary_location": {"pdf_url": url, "landing_page_url": url}}
    pool = {
        "https://openalex.org/U1": {"work": work(
            "U1", "Energy-aware route planning for cargo drone delivery", 1,
            "https://arxiv.org/pdf/2401.00001.pdf"), "sides": {"en"}},
        "https://openalex.org/U2": {"work": work(
            "U2", "Graph neural networks for protein folding prediction", 999,
            "https://arxiv.org/pdf/2401.00002.pdf"), "sides": {"en"}}}
    intent = review.merge_intent({"c__en": {"intent": {
        "terms": ["drone", "cargo", "routing"], "slots": ["cost"], "avoid": []}}})
    hot, _j, _k = review.select(pool, 2, intent)
    cold, _j2, _k2 = review.select(pool, 2, None)
    return [("计划 intent 被并出来", bool(intent) and "drone" in intent["terms"]),
            ("按方向命中排到前面", hot[0]["title"].startswith("Energy-aware")),
            ("无方向时按被引排", cold[0]["title"].startswith("Graph neural")),
            ("没有 intent 的切片返回 None", review.merge_intent({"c__en": {"sort": "x"}}) is None),
            ("多切片 intent 合并去重", review.merge_intent({
                "a__en": {"intent": {"terms": ["drone", "routing"], "slots": ["cost"], "avoid": []}},
                "b__zh": {"intent": {"terms": ["routing", "无人机"], "slots": ["cost", "gain"],
                                     "avoid": ["综述"]}}}) == {
                "terms": ["drone", "routing", "无人机"], "slots": ["cost", "gain"],
                "avoid": ["综述"]})]


@case
def reference_entries_and_steps_rejected():
    """ACS 式参考条目、「出版方: 城市, 年.」与算法步骤行不算正文（真语料里实测漏进来过）。"""
    lines = [
        "Intro paragraph that ends with a normal sentence.",
        "Larsen, A. The Dynamic Vehicle Routing Problem; Technical University of Denmark:"
        " Kogens Lyngby, Denmark, 2000.",
        "Poikonen, S.; Wang, X.; Golden, B. The vehicle routing problem with drones:"
        " Extended models and connections.",
        "Technical Report Midwest Transportation Center; Institute for Transportation"
        " Iowa State University: Ames, IA, 2019.",
        "Step 2: Check whether the vehicle's capacity and battery status requirements are met.",
        "《工程与技术创新》 ISSN 3058-4353 2025 年第8 期 等部门,但该平台监管对象仅为登记在册的",
        "Dantzig, G.B.; Ramser, J.H. The truck dispatching problem. Manag. Sci. 1959, 6, 80–91."
        " [CrossRef]",
        "Our dispatcher cuts total travel cost by 9.4 percent over the greedy baseline on 25 instances.",
        "Li, F.; Wei, Y. Hybrid Genetic Algorithm for Capacitated Vehicle Routing Problem"
        " with Stochastic Travel Times.",
        "138. Lawson, A.E. Sound and Faulty Arguments Generated by Preservice Biology"
        " Teachers When Testing. J. Res. Sci. Teach. 2002, 39,",
    ]
    junked = [bool(review._junk_line(t)) for t in lines[1:5]]
    junked += [bool(review._junk_line(t)) for t in lines[5:7]]
    d = evidence.Doc(lines, "pdf", "", "Ref Doc")
    q, pg, _ = review.best_span(_rec("W1", title="Drone delivery cost optimisation"), d,
                                want_numbers=True)
    mix = evidence.Doc([
        "Title block of the manuscript with the journal name and the submission date.",
        "We used a 3 x 3 design with four repeated trials of the",
        "The total delivery cost drops 7.5 percent when the drone fleet size is set to 6.",
    ], "pdf", "", "Mix Doc")
    qm, _pm, _ = review.best_span(_rec("W1", title="drone delivery cost"), mix, want_numbers=True,
                                  intent={"terms": ["drone", "delivery", "cost"],
                                          "slots": ["number"], "avoid": []})
    up = evidence.Doc([
        "Title block of the manuscript with the journal name and the submission date.",
        "Dantzig, G.B.; Ramser, J.H. The truck dispatching problem. Manag. Sci. 1959, 6, 80–91.\n"
        "The measured latency of the dispatch loop grows with the number of waypoints,\n"
        "which we sample at 100 Hz on the four routes of the field trial.",
    ], "pdf", "", "Up Doc")
    qu, _pu, _au = review.best_span(_rec("W1", title="drone dispatch latency"), up)
    return [("向上扩句不带进参考条目行", "Dantzig" not in qu and qu.startswith("The measured")),
            ("向上扩句仍接成整句", qu.rstrip().endswith(".") and "100 Hz" in qu),
            ("单人作者缩写条目判噪声", junked[0]),
            ("多作者连排条目判噪声", junked[1]),
            ("出版方加城市的条目判噪声", junked[2]),
            ("算法步骤行判噪声", junked[3]),
            ("中文期刊页眉 ISSN 行判噪声", junked[4]),
            ("MDPI 式年卷页加 CrossRef 判噪声", junked[5]),
            ("两字姓氏的作者连排也判噪声", bool(review._junk_line(lines[8]))),
            ("编号开头的参考条目判噪声", bool(review._junk_line(lines[9]))),
            ("编号参考条目不被当成结果句", "RMSE" not in review._clean(lines[9])),
            ("真结果句不判噪声", not review._junk_line(lines[7])),
            ("抽句落到真结果句", pg == 8 and "9.4 percent" in q),
            ("接不成句的残行不当引文", qm.rstrip().endswith(".") and "trials of the" not in qm)]


@case
def junk_and_captions_rejected():
    """单位行/邮编串/参考文献条目/图注都不许当正文——实测它们会最先被选中。"""
    d = evidence.Doc([
        "Journal Header Vol 12 No 3. Copyright notice and licensing text for the paper.",
        "1. 上海交通大学计算机学院,上海 200240; 2. 清华大学智能产业研究院,北京 100084;",
        "[4]胡晓峰.AI 赋能客服热线的用户体验优化与个性化服务机制探索[J].中国电子商情,2025,(15):121-123.",
        "Fig. 4 | Synthetic testbed for exploring hypothetical intervention strategies here.",
        "Our method improves top-1 accuracy by 5.3 points over the strongest baseline model.",
    ], "pdf", "", "Junk Doc")
    picked = [review._clean(ln) for _p, ln in evidence.body_lines(d.pages)
              if not review._junk_line(review._clean(ln))]
    quote, page, _alts = review.best_span(_rec("W1"), d, want_numbers=True)
    return [("中文单位邮编行被判噪声", not any("200240" in x for x in picked)),
            ("参考文献条目行被判噪声", not any("中国电子商情" in x for x in picked)),
            ("图注行被判噪声", not any("Fig. 4" in x for x in picked)),
            ("正文句留在候选里", any("5.3 points" in x for x in picked)),
            ("抽句落到正文页", page == 5 and "5.3" in quote)]


@case
def prose_preferred_over_caption():
    """带「提高/改善/yields」这类叙述词的行要压过纯图注与关键词行。"""
    d = evidence.Doc([
        "Title page only: authors, affiliations and the submission date of this manuscript.",
        "Figure 2: Average scores across the three conditions for all 51.7 participants here.",
        "实验表明该方法的召回率提高了 12.4 个百分点，同时在四个数据集上保持稳定。",
    ], "pdf", "", "Prose Doc")
    quote, page, _ = review.best_span(_rec("W1"), d, want_numbers=True)
    return [("优先选中中文叙述句", page == 3 and "提高了" in quote)]


@case
def sentence_rejoin_across_lines():
    """PDF 一行不等于一句：同页内的换行要接成整句，接不回的断词行宁可不引。"""
    wrap = evidence.Doc([
        "Title block of the manuscript with the journal name and the submission date.",
        "In 2025 we report an average accuracy of\n81.7 percent on the four test splits.",
    ], "pdf", "", "Wrap Doc")
    q, pg, _ = review.best_span(_rec("W1"), wrap, want_numbers=True)
    hits, how = wrap.locs(q)
    hy = evidence.Doc([
        "Title block of the manuscript with the journal name and the submission date.",
        "This 2 x 2 design yields four controlled scenar-\nios with distinct outcomes.",
    ], "pdf", "", "Hyphen Doc")
    q2, _p2, _ = review.best_span(_rec("W1"), hy, want_numbers=True)
    zh = evidence.Doc([
        "页面顶部的期刊名与收稿日期占位行，用于模拟非正文区域的内容。",
        "实验表明该方法的召回率提高了 12.4 个百分点，同\n时在四个公开数据集上保持稳定，"
        "说明收益并非来自单\n一数据源的过拟合，而是跨任务的普遍改进。",
    ], "pdf", "", "CJK Doc")
    q3, p3, _ = review.best_span(_rec("W1"), zh, want_numbers=True)
    hits3 = zh.locs(q3)[0]
    long = evidence.Doc([
        "Intro line that ends the paragraph properly here.",
        " ".join(["clause %d continues without any terminator at all" % i for i in range(9)])
        + "\nand still no sentence terminator appears in this continuation line either.",
    ], "pdf", "", "Long Doc")
    q4, _p4, _ = review.best_span(_rec("W1"), long, want_numbers=True)
    return [("断行使句子接完整", "81.7 percent on the four test splits." in q),
            ("接完按整句逐字命中", bool(hits) and how in ("norm", "tight") and pg > 0),
            ("断词行不被引成半截话", not q2.rstrip().endswith("-") and "scenar-" not in q2),
            ("中文硬换行接成整句", q3.endswith("。") and len(q3) > 40),
            ("中文接完仍可逐字定位", bool(hits3) and p3 in hits3),
            ("接不出整句时退回可定位的原行", bool(long.locs(q4)[0]) and len(q4) <= 300)]


@case
def good_claims_pass_audit():
    """装配出来的论点必须全过校验器（用的是 sweep/audit 同一个 verify.audit）。"""
    recs = [_rec("W1"), _abstract_rec("W2"), _meta_rec("W3")]
    docs = {"https://openalex.org/W1": DOC}
    claims, _ = review.claims_from(recs, docs)
    rep = verify.audit([verify.Claim(c["text"], c["source"], c["need"], c["quote"], c["page"])
                        for c in claims], _corpus(recs, docs))
    return [("论点全部通过", rep.clean == rep.total),
            ("零违规", not rep.findings),
            ("论点计数不为零", rep.total >= 3)]


@case
def injected_bad_citations_caught():
    """六类能在成稿层面复现的坏引文，逐条注入必须逐条抓到。"""
    recs = [_rec("W1"), _abstract_rec("W2"), _meta_rec("W3")]
    docs = {"https://openalex.org/W1": DOC}
    cor = _corpus(recs, docs)
    good = review._clean(DOC.pages[1])
    page = DOC.locs(good)[0][0]
    wid, aid, mid = ("https://openalex.org/" + x for x in ("W1", "W2", "W3"))
    inj = [
        (verify.Claim("编造片段", wid, "detail",
                      "These experiments conclusively demonstrate a 99.997 percent improvement "
                      "on all twelve datasets simultaneously.", page), "span_not_found"),
        (verify.Claim("页码错位", wid, "detail", good, page + 1), "page_mismatch"),
        (verify.Claim("细节论点不给片段", wid, "detail"), "no_quote_for_detail"),
        (verify.Claim("摘要档冒充全文给页码", aid, "conclusion", ABSTRACT[:60], 7),
         "truncated_as_fulltext"),
        (verify.Claim("只有元数据却写进正文", mid, "conclusion", good, 0), "metadata_in_body"),
        (verify.Claim("引用不存在的文献", "https://openalex.org/W9999", "conclusion", good, 0),
         "unknown_source"),
    ]
    out = []
    for claim, kind in inj:
        rep = verify.audit([claim], cor)
        hit = sorted({f.kind for f in rep.findings})
        out.append(("注入 %-22s -> %s" % (kind, hit), kind in hit and rep.clean == 0))
    return out


@case
def cites_roundtrip_through_draft():
    """骨架里的 <cite> 锚点必须能被成稿回查原样读回（含页码、档位与逐字片段）。"""
    recs = [_rec("W1"), _abstract_rec("W2"), _meta_rec("W3")]
    claims, _ = review.claims_from(recs, {"https://openalex.org/W1": DOC})
    md = review.render_draft(recs, claims, {"pool": 4}, "计算机/AI",
                             "relevance_score:desc", "2018")
    parsed = review.parse_cites(md)
    md_i = review.render_draft(recs, claims, {"pool": 4}, "计算机/AI",
                               "relevance_score:desc", "2018",
                               review.intent_line({"intent": INTENT_COST, "per_doc": 2}))
    ft = [c for c in parsed if c["page"]]
    cor = _corpus(recs, {"https://openalex.org/W1": DOC})
    rep = verify.audit([verify.Claim(c["text"], c["source"], c["need"], c["quote"], c["page"])
                        for c in ft], cor)
    return [("锚点被读回", len(parsed) >= 2),
            ("页码原样回到论点", len(ft) >= 1),
            ("读回的锚点仍全过校验", rep.clean == rep.total and rep.total >= 1),
            ("非全文档锚点不升 detail", all(c["need"] != "detail" for c in parsed
                                       if c.get("tier") != "fulltext")),
            ("口径行进骨架", "relevance_score:desc" in md and "计算机/AI" in md),
            ("方向与每篇条数进骨架", "方向：intent terms=cost" in md_i and "每篇最多取 2 条" in md_i),
            ("加方向行不影响锚点回查", len(review.parse_cites(md_i)) == len(parsed)),
            ("锚点片段够长可审", all(len(c["quote"]) >= 12 for c in parsed))]


@case
def coverage_gaps_are_reported():
    """覆盖缺口必须显式列出：闸门拦了多少、缓存缺多少、方法族少了哪几类。"""
    recs = [_rec("W1"), _abstract_rec("W2")]
    judged = recs + [_skip_rec("W4"), _not_cached_rec("W5")]
    kept = [_rec("W1"), _abstract_rec("W2"), _abstract_rec("W2b")]
    claims, _ = review.claims_from(recs, {"https://openalex.org/W1": DOC})
    g = review.coverage_gaps(recs, claims, judged, kept)
    gi = review.coverage_gaps(recs, claims, judged, kept, review.merge_intent(
        {"c__en": {"intent": INTENT_COST}}))
    return [("报告全文占取样", "全文占取样" in g),
            ("报告 detail 级论点条数", "detail级论点" in g),
            ("报告方法族缺口", "方法族缺口" in g),
            ("无 intent 时说明换方向不会换证据", "无计划 intent" in g["方向意图"]),
            ("有 intent 时报告槽位命中", "命中方向槽位" in gi["方向意图"]
             and "数值" in gi["方向意图"]),
            ("缓存缺口数到 not_cached", g["缓存缺口"].startswith("1 条")),
            ("闸门拦截数到 skip", g["闸门拦截"].startswith("1 条"))]


def _ledger(recs, claims, uncov=None, findings=None):
    docs_led = {"signature": {"cell": "计算机/AI", "sort": ["relevance_score:desc"],
                              "since": ["2022"], "impl": fetch.IMPL, "limit": 3, "pool": 4},
                "counts": {"sampled": len(recs), "claims": len(claims), "clean": len(claims),
                           "violations": len(findings or []), "dropped": 0},
                "verdicts": {}, "tiers": review._count(review.tier_of(r) for r in recs),
                "needs": review._count(c["need"] for c in claims),
                "uncov": uncov or {"全文占取样": "1/3 = 33.3%"},
                "records": recs, "claims": claims, "findings": findings or []}
    return docs_led


@case
def chain_html_is_self_contained():
    """单页证据链：不外链、不靠 JS，逐字片段与页码要肉眼可见，恶意文本必须被转义。"""
    recs = [_rec("W1", doi="https://doi.org/10.1/x1"), _abstract_rec("W2"), _meta_rec("W3")]
    claims, _ = review.claims_from(recs, {"https://openalex.org/W1": DOC})
    h = review.render_html(_ledger(recs, claims))
    evil = dict(claims[0])
    evil["text"] = '恶意文本 <script>alert(1)</script> & "引号"'
    h2 = review.render_html(_ledger(recs, [evil]))
    h3 = review.render_html(_ledger(
        recs, claims, findings=[{"kind": "span_not_found", "source": claims[0]["source"],
                                 "claim": "x", "detail": "片段不在全文里"}]))
    long_claim = dict(claims[0])
    long_claim["text"] = long_claim["quote"] = "长" * 200
    h4 = review.render_html(_ledger(recs, [long_claim]))
    head = h4.split('<span class="q">')[1].split("</summary>")[0]
    led_i = _ledger(recs, claims)
    led_i["signature"]["intent"] = review.merge_intent({"c__en": {"intent": INTENT_COST}})
    led_i["signature"]["per_doc"] = 5
    h5 = review.render_html(led_i)
    return [("覆盖缺口写进页面", "全文占取样" in h),
            ("无 intent 时页面说明方向", "无计划 intent" in h),
            ("有 intent 时页面标出方向与每篇条数",
             "方向：intent terms=cost" in h5 and "每篇最多取 5 条" in h5),
            ("长论点在行内截断显示", "…" in head and len(head) < 200),
            ("展开后仍是完整句子", "长" * 200 in h4),
            ("不外链样式与脚本", "<link" not in h and "<script" not in h),
            ("每条论点一个展开块", h.count("<details") == len(claims)),
            ("逐字片段进页面", html.escape(claims[0]["quote"]) in h),
            ("页码肉眼可见", "第 %d 页" % claims[0]["page"] in h),
            ("摘要档标无页码", "无页码" in h),
            ("元数据档只留参考文献级说明", "仅进参考文献" in h),
            ("无片段时显式写明档位不允许", "（无逐字片段：档位不允许）" in h),
            ("出处链接指向本机缓与 DOI", "/tmp/W1.pdf" in h and "DOI" in h),
            ("尖括号与 & 被转义", "<script>alert" not in h2 and "&lt;script&gt;" in h2
             and "&amp;" in h2),
            ("违规论点标红", 'class="bad"' in h3 and 'class="ok"' in h3)]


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
    """全离线跑通：临时缓存放一份真生成的 PDF，档位对、页码在页数内、审计与回查零违规。"""
    tmp = tempfile.mkdtemp(prefix="lr_review_")
    real_path = fetch._path
    try:
        rdir = os.path.join(tmp, "rows")
        cdir = os.path.join(tmp, "cache")
        out_dir = os.path.join(tmp, "out")
        os.makedirs(rdir)
        os.makedirs(cdir)
        fetch._path = lambda url, ext=".pdf": os.path.join(
            cdir, re.sub(r"[^A-Za-z0-9._-]", "_", url)[:150].rstrip("_") + ext)
        _make_pdf(fetch._path("https://example.org/cached.pdf"), [
            "We benchmark 42 models on 9 datasets and report an average accuracy of 81.7 percent.",
            "Retrieval augmentation reduces hallucination rates from 18.2 to 6.5 percent overall.",
            "The ablation removes the reranker and loses 3.1 points of recall on the test split.",
            "Training takes 4.6 GPU hours per run on eight accelerators with a batch size of 256.",
            "Latency grows linearly with corpus size beyond one million documents in production.",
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
        }, {
            "id": "https://openalex.org/WA3", "doi": "https://doi.org/10.1/test.a3",
            "title": "Notes on indexing strategies for search", "publication_year": 2022,
            "cited_by_count": 0, "type": "article", "language": "en",
            "best_oa_location": None, "abstract_inverted_index": None,
        }]
        with open(os.path.join(rdir, "测试学科__en.json"), "w", encoding="utf-8") as f:
            json.dump({"meta": {"query": "retrieval augmentation", "side": "en",
                                "sort": "relevance_score:desc", "since": 2018,
                                "disc": "测试学科", "n_returned": 3}, "rows": works},
                      f, ensure_ascii=False)
        led = review.run(cell="测试学科", limit=10, out_dir=out_dir, rdir=rdir, quiet=True)
        res = review.check(out_dir, quiet=True)
        draft = open(os.path.join(out_dir, "review_draft.md"), encoding="utf-8").read()
        audit_md = open(os.path.join(out_dir, "review_audit.md"), encoding="utf-8").read()
        full = [r for r in led["records"] if review.tier_of(r) == "fulltext"]
        paged = [c for c in led["claims"] if c["page"]]
        return [("四份产物落盘", all(os.path.exists(os.path.join(out_dir, x))
                                    for x in ("review_draft.md", "review_audit.md",
                                              "review_ledger.json", "review_chain.html"))),
                ("有缓存的那条判为全文档", len(full) == 1),
                ("全文档论点带页码", len(paged) >= 1),
                ("页码落在文档页数内", bool(full)
                 and all(1 <= c["page"] <= full[0]["pages"] for c in paged)),
                ("无缓存的两条不声称全文档", led["tiers"].get("fulltext") == 1),
                ("账本零违规", led["counts"]["violations"] == 0),
                ("成稿逐字回查零违规", not res["violations"]),
                ("骨架带口径行", "sort=`relevance_score:desc`" in draft),
                ("审计带覆盖缺口小节", "覆盖缺口" in audit_md),
                ("单页链路论点数与账本一致", open(
                    os.path.join(out_dir, "review_chain.html"), encoding="utf-8").read()
                    .count("<details") == led["counts"]["claims"])]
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
            print("%s  %-32s %s" % ("PASS" if ok else "FAIL", mod, label))
        print("\n%d/%d 通过" % (len(rows) - len(bad), len(rows)))
    return {"total": len(rows), "failed": len(bad),
            "failures": ["%s :: %s" % (m, l) for m, l, ok in rows if not ok]}


if __name__ == "__main__":
    raise SystemExit(1 if run()["failed"] else 0)
