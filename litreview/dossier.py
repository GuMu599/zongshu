"""写作契约层（dossier）：把已落盘的四份产物装配成「写作素材包 + 编号锚点 + 契约」。

分工说清楚：`review` 给逐字论点句，`extract` 给指标×数值，`analysis` 给能不能放一起比的结论，
本层**只做装配与引用结构校验**，不重算任何证据判定，也不写一句话——写作由 agent 完成（硬规则 16）。
装配出来的锚点池是 agent 唯一的取词处：正文句子只能引 `S####`（论点句）或 `N####`（数值记录），
`audit_draft()` 验的是引用关系（档位、参考文献池、分节覆盖、缺口声明）；
句子内容本身（数字与实体的逐字回读）由 `verify` 层负责（硬规则 4/5/12 那一套）。
"""

import json
import os
import re

from . import analysis, config as C, evidence, extract, review, verify

RULES = "2026-11-20c"
SEMANTIC_SCOPE_NOTICE = "- 本检查不判断引文在语义上是否支持整句主张；作者仍须逐条核对原文。"
STRENGTHS = ("detail", "conclusion")          # 正文句子只允许这两档；reference 档不进正文
SECTION_KINDS = ("theme", "comparison", "gap", "corpus")
DRAFT_CODES = ("stale_contract", "section_missing", "section_empty", "no_evidence",
               "anchor_unknown", "detail_on_abstract", "work_not_in_pool",
               "reference_not_in_pool", "reference_uncited", "gap_not_stated",
               "bad_strength", "number_not_anchored", "section_under_cited",
               "forbidden_term")
YEAR_RE = re.compile(r"^(?:19|20)\d{2}$")

# 成稿草稿的样子：写综述的人（agent）照这个填，填完必须过 audit_draft。
DRAFT_SCHEMA = {
    "rules": RULES,
    "cell": "主题-无人机配送",
    "title": "……研究综述",
    "sections": [{"id": "S1",
                  "sentences": [{"s": "正文句子。",
                                 "strength": "detail",
                                 "anchors": ["N0001", "S0007"]}]},
                 {"id": "M1", "kind": "author", "title": "方法",
                  "sentences": [{"s": "可复现的方法描述（不引锚点）。", "strength": "conclusion"}]},
                 {"id": "G1", "gaps": ["g1", "g5"],
                  "sentences": [{"s": "方法维度未见报告。",
                                 "strength": "conclusion", "anchors": ["S0002"]}]}],
    "references": ["https://openalex.org/W7165837744"],
}


class DossierError(Exception):
    """产物缺失、口径对不上、草稿结构不合法——都是装配层该拒绝而不是硬着头皮往下跑的事。"""


def _jload(path):
    if not os.path.isfile(path):
        raise DossierError("缺少产物文件：%s（先跑对应命令）" % path)
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _candidates(base, fname, cell):
    """同名产物的几种落盘位置：`--out litreview_out/<base>-<cell>/` 是常态，默认目录也要能兜住。"""
    out = []
    if cell:
        out.append(os.path.join(C.OUT, "%s-%s" % (base, cell), fname))
    out.append(os.path.join(C.OUT, base, fname))
    return out


def resolve(cell="", review_dir="", extract_path="", analysis_path=""):
    """定位 review/extract/analysis 三份产物，并要求三者口径（signature.cell）与要装配的主题一致。"""
    paths = {}
    for base, fname, want in (("review", "review_ledger.json", review_dir),
                              ("extract", "extract.json", extract_path),
                              ("analysis", "analysis.json", analysis_path)):
        cands = [want] if want else _candidates(base, fname, cell)
        hit = next((p for p in cands if os.path.isfile(p)), "")
        if not hit:
            raise DossierError("找不到 %s 产物，找过：%s" % (base, "、".join(cands)))
        paths[base] = hit
    src = {k: _jload(v) for k, v in paths.items()}
    cells = {k: (v.get("signature") or {}).get("cell", "") for k, v in src.items()}
    if cell and any(c != cell for c in cells.values()):
        raise DossierError("三份产物口径不一致，不能装配成一份素材包：%s" % cells)
    if not cell and len(set(cells.values())) > 1:
        raise DossierError("三份产物分属不同主题 %s，请显式给 --cell" % cells)
    return src, paths, (cell or cells["review"])


def _zh(t):
    return bool(evidence.is_cjk_text(t or ""))


def quote_anchors(claims):
    """review 层的逐字论点句 → `S####`：档位、页码、方向槽位原样带过来，一个字都不改。"""
    seen, out = set(), []
    for c in claims:
        q = c.get("quote") or ""
        key = (c.get("source", ""), c.get("page", 0), q)
        if len(q) < 12 or key in seen:
            continue
        seen.add(key)
        out.append({"id": "", "kind": "quote", "work": c["source"],
                    "short": analysis._short(c["source"]), "title": c.get("title", ""),
                    "year": c.get("year"), "tier": c.get("tier", "fulltext"),
                    "need": c.get("need", "conclusion"), "page": int(c.get("page") or 0),
                    "literal": q, "tokens": extract.num_tokens(q), "zh": _zh(q),
                    "slots": c.get("slots") or [], "family": c.get("family", ""),
                    "alt_spans": c.get("alt_spans") or []})
    out.sort(key=lambda a: (a["short"], a["page"], a["literal"]))
    for i, a in enumerate(out, 1):
        a["id"] = "S%04d" % i
    return out


def number_anchors(records):
    """extract 层的结构化数值 → `N####`：锚点字面串就是那条 span，字段全在 span 里。"""
    seen, out = set(), []
    for r in records:
        span = r.get("span") or ""
        key = (r.get("work", ""), r.get("page", 0), r.get("metric"), r.get("value"),
               r.get("unit"), span)
        if key in seen:
            continue
        seen.add(key)
        toks = list(extract.num_tokens(span))
        for x in (r.get("value"), (r.get("delta") or [None, None])[0],
                  (r.get("delta") or [None, None])[1], r.get("n")):
            for t in extract.num_tokens("" if x is None else str(x)):
                if t not in toks:
                    toks.append(t)
        out.append({"id": "", "kind": "number", "work": r["work"],
                    "short": analysis._short(r["work"]), "title": r.get("title", ""),
                    "year": r.get("year"), "tier": "fulltext", "need": "detail",
                    "page": int(r.get("page") or 0), "literal": span, "tokens": toks,
                    "zh": _zh(span), "slots": ["number"], "fields": r.get("fields") or {},
                    "family": "", "metric": r.get("metric") or "", "value": r.get("value"),
                    "unit": r.get("unit") or "", "model": r.get("model") or "",
                    "dataset": r.get("dataset") or "", "n": r.get("n"),
                    "delta": r.get("delta"), "dir": r.get("dir") or ""})
    out.sort(key=lambda a: (a["short"], a["page"], a["metric"], str(a["value"]),
                           a["unit"], a["literal"]))
    for i, a in enumerate(out, 1):
        a["id"] = "N%04d" % i
    return out


def reference_pool(records, anchors):
    """参考文献池：只有落进锚点池的文献 + 档位说明。元数据档本来就只配进参考文献，所以照列。"""
    by = {}
    for a in anchors:
        by.setdefault(a["work"], []).append(a["id"])
    pool, seen = [], set()
    for r in records:
        w = r["work"]
        if w in seen:
            continue
        seen.add(w)
        tier = review.tier_of(r)
        if tier == "metadata" and not by.get(w):
            continue                      # 没有锚点也没档位可写的元数据条目，不进池：宁缺不灌
        pool.append({"work": w, "short": analysis._short(w), "tier": tier,
                     "title": r.get("title", ""), "doi": r.get("doi") or "",
                     "year": r.get("year"), "host": r.get("host") or "",
                     "verdict": r.get("verdict") or "", "anchors": sorted(by.get(w, []))})
    pool.sort(key=lambda p: (p["short"], p["work"]))
    return pool


def sections(an, anchors, pool):
    """分节只认两个来路：分析层的指标组合簇（可比的那一组）与缺口。意图词命中率不够格分节（硬规则 18）。"""
    secs = []
    for i, cl in enumerate(an["clusters"], 1):
        ws = set(cl["works"])
        ids = [a["id"] for a in anchors if a["work"] in ws
               and (a["kind"] == "quote" or (a["metric"] or "") in cl["metrics"])]
        yrs = sorted(cl["years"], key=lambda y: int(y))
        secs.append({"id": "S%d" % i, "kind": "theme", "basis": "cluster:" + cl["label"],
                     "title": "指标 %s（%s 篇文献）" % (cl["label"], len(ws)),
                     "metrics": cl["metrics"], "works": sorted(ws),
                     "years": yrs, "zh_records": cl.get("zh", 0), "anchors": ids,
                     "min_cites": 1 if ids else 0,
                     "rules": ["跨篇比较只在本簇内的同指标、同量纲之间做",
                               "簇内只有 1 篇时写成个案，不写成『研究表明』"]})
    conf = an["conflicts"]
    if conf:
        ids = [a["id"] for a in anchors if a["kind"] == "number"
               and any((a["work"], a["page"], a["value"]) ==
                       (c["low"]["work"], c["low"]["page"], c["low"]["value"]) or
                       (a["work"], a["page"], a["value"]) ==
                       (c["high"]["work"], c["high"]["page"], c["high"]["value"])
                       for c in conf)]
        secs.append({"id": "X1", "kind": "comparison", "basis": "conflicts",
                     "title": "跨篇分歧与口径", "works": sorted({w for c in conf for w in c["works"]}),
                     "anchors": ids, "min_cites": 1 if ids else 0,
                     "rules": ["分歧只能写成『口径未对齐』或『条件不同』，"
                               "除非同一指标同量纲同条件下方向相反",
                               "每组分歧都要给出两侧锚点编号"]})
    ab = [a for a in anchors if a["kind"] == "quote" and a["tier"] == "abstract"]
    if ab:
        secs.append({"id": "B1", "kind": "corpus", "basis": "tier:abstract",
                     "title": "摘要档文献（只能结论级转述）",
                     "works": sorted({a["work"] for a in ab}),
                     "anchors": [a["id"] for a in ab], "min_cites": 1,
                     "rules": ["摘要档锚点只支撑结论级转述，写页码或数值细节即违规",
                               "综述与建模类文献只用于交代研究版图，不当作本主题的实验证据"]})
    if sum(1 for a in anchors if a["zh"]):
        secs.append({"id": "Z1", "kind": "corpus", "basis": "language",
                     "title": "中文侧证据", "works": sorted({a["work"] for a in anchors if a["zh"]}),
                     "anchors": [a["id"] for a in anchors if a["zh"]], "min_cites": 1,
                     "rules": ["中文侧条数少就显式说明，不拿英文结论冒充中文文献结论"]})
    must = [g["id"] for g in an["gaps"] if g.get("must_state")]
    secs.append({"id": "G1", "kind": "gap", "basis": "gaps", "title": "局限与证据缺口",
                 "works": [], "anchors": [], "min_cites": 0,
                 "must_state_gaps": must,
                 "gap_notes": {g["id"]: g["gap"] for g in an["gaps"]},
                 "rules": ["这一节不许省略、不许留空；没证据的维度写『未见报告』，"
                           "孤证写成个案", "draft 里必须用 `gaps` 字段逐条对上编号"]})
    return secs


def forbidden(an, pool, records=None):
    """从分析层能算出来的东西导出写作禁令——不是风格建议，是会被 audit 抓的硬约束。

    但「0 命中」只在**数值记录**里算过：样本很少时（实测某主题只有 1 条记录），
    整个主题词表都会被判成 0 命中，连「physics」「教材」都成了禁词——那样的禁令没法写。
    所以再过一道：出现在样本标题里的词不算禁词，它显然不是「只存在于检索式」。
    """
    blob = " ".join(str(r.get("title") or "") for r in (records or [])).lower()
    items = []
    for g in an["gaps"]:
        if g["kind"] != "切面":
            continue
        zero = "一次都没出现" in g["gap"]
        terms = [t for t in g.get("terms", []) if t and t.lower() not in blob]
        for t in terms:
            items.append({
                "what": t,
                "why": ("只存在于检索式，可见原文里 0 次命中（%s）" % g["id"] if zero
                        else "命中率≥%.0f%%，是背景词（%s）" % (analysis.BG_RATIO * 100, g["id"])),
                "allow": "只在描述检索范围时出现，不能用来分节或当论文内容表述" if zero
                else "可以叙述总体背景，不能用来给文献分节"})
    return items


def _matrix_named(an):
    """方法×指标对照里没点名的文献：正文不许给它编一个方法名。"""
    return [m for m in (an.get("matrix") or []) if not m.get("named")]


def contract_of(cell, src, anchors, pool, secs, forb):
    an = src["analysis"]["analysis"]
    named = [m["method"] for m in _matrix_named(an) if m.get("method")]
    return {
        "rules": RULES,
        "cell": cell,
        "sources": {k: v for k, v in src["paths"].items()},
        "signatures": {k: src[k].get("signature", {}) for k in ("review", "extract", "analysis")},
        "intent": (src["review"]["signature"] or {}).get("intent"),
        "requirement": ((src["analysis"].get("analysis") or {}).get("signature") or {}).get("requirement"),
        "strengths": list(STRENGTHS),
        "sections": secs,
        "anchors": anchors,
        "references": pool,
        "forbidden": forb,
        "methods_not_named": named,
        "countable": {
            "anchors": len(anchors),
            "quote_anchors": sum(1 for a in anchors if a["kind"] == "quote"),
            "number_anchors": sum(1 for a in anchors if a["kind"] == "number"),
            "works": len(pool),
            "sections": len(secs),
            "must_state_gaps": sum(len(s.get("must_state_gaps", [])) for s in secs),
            "forbidden_terms": len(forb),
        },
        "draft_codes": list(DRAFT_CODES),
        "invariants": [
            "正文句子的每个数字都必须能在所引锚点的字面串里读回（数字逐字回读由 verify 层复算）",
            "detail 档只能引 tier=fulltext 的锚点；摘要档锚点只支撑 conclusion 级转述",
            "参考文献池外的文献不许出现；池里挂名却没被正文引用的条目要删掉",
            "缺口节必须显式声明 must_state 的每条缺口，不许用措辞掩盖",
            "未点名方法的文献不许在正文里被安上方法名（见 methods_not_named）",
        ],
    }


def _short(t, n=90):
    t = review._clean(t or "")
    return t if len(t) <= n else t[:n].rstrip() + "…"


def render(cell, src, ct, problems):
    a = src["analysis"]["analysis"]
    sig = ct["signatures"]
    L = ["# 写作素材包（dossier）", ""]
    L.append("- 主题：`%s` ｜ 契约版本 `%s` ｜ 锚点 %d 条（论点句 %d ｜ 数值 %d）｜ 文献池 %d 篇" % (
        cell or "全部切片", RULES, ct["countable"]["anchors"], ct["countable"]["quote_anchors"],
        ct["countable"]["number_anchors"], ct["countable"]["works"]))
    L.append("- 口径：全文判定 `%s` ｜ 抽取规则 `%s` ｜ 分析规则 `%s`" % (
        sig["review"].get("impl"), sig["extract"].get("rules"), sig["analysis"].get("rules")))
    if ct.get("requirement"):
        L.append("- 使用者原话：%s" % _short(ct["requirement"], 160))
    L.append("- %s" % review.intent_line(src["review"]["signature"]))
    L.append("")
    L.append("> 这一份就是写作要读的全部素材。每个句子只能引下面的锚点编号；"
             "锚点字面串是原文，改写措辞可以，**增删数字、加方法名、补页码都不行**。"
             "写完填 draft.json，跑 `python -m litreview dossier --check`。")
    if problems:
        L.append("")
        L.append("## 装配期自证未通过 %d 条（先修上游再来写作）" % len(problems))
        for p in problems[:20]:
            L.append("- %s" % p)
    L.append("")
    L.append("## 一、分节与可用锚点")
    for s in ct["sections"]:
        L.append("")
        L.append("### `%s` %s ｜ 依据 `%s`" % (s["id"], s["title"], s["basis"]))
        if s.get("years"):
            L.append("- 年份：%s ｜ 中文侧数值 %d 条" % ("、".join(s["years"]), s.get("zh_records", 0)))
        if s.get("works"):
            L.append("- 文献：%s" % "、".join("`%s`" % w for w in s["works"]))
        if s.get("must_state_gaps"):
            L.append("- 必须声明的缺口编号：%s" % "、".join("`%s`" % g for g in s["must_state_gaps"]))
        for r in s.get("rules", []):
            L.append("- 规则：%s" % r)
        ids = s.get("anchors") or []
        if not ids:
            L.append("- 本节没有可用锚点（那就只能写『没有可核验证据』）。")
            continue
        by = {x["id"]: x for x in ct["anchors"]}
        for i in ids:
            a_ = by[i]
            head = ("%s ｜ %s ｜ 第%d页" % (a_["id"], a_["short"], a_["page"])
                    if a_["page"] else ("%s ｜ %s ｜ 摘要档" % (a_["id"], a_["short"])))
            if a_["kind"] == "number":
                val = "%s=%s%s" % (a_["metric"], analysis._num(a_["value"]),
                                   (" " + a_["unit"]) if a_["unit"] else "")
                extra = []
                if a_.get("delta"):
                    extra.append("区间 %s→%s" % (analysis._num(a_["delta"][0]),
                                                 analysis._num(a_["delta"][1])))
                if a_["dir"]:
                    extra.append("方向 %s" % ("↑" if a_["dir"] == "up" else "↓"))
                if a_["n"] not in (None, ""):
                    extra.append("样本 %s" % a_["n"])
                if a_.get("model"):
                    extra.append("方法「%s」" % a_["model"])
                L.append("- %s ｜ `%s`%s ｜ %s" % (
                    head, val, ("｜" + "，".join(extra)) if extra else "", _short(a_["literal"])))
            else:
                tag = "细节论点" if a_["need"] == "detail" else "结论级转述"
                L.append("- %s ｜ %s（%s档）｜ %s" % (
                    head, tag, review.TIER_ZH.get(a_["tier"], a_["tier"]), _short(a_["literal"])))
    L.append("")
    L.append("## 二、可比性（分析层已判，不许自己放宽）")
    L.append("- 主题簇按指标组合归（%d 个）；意图词命中率见下，不够格分节的已进禁令表。" % len(a["clusters"]))
    L.append("- 切面命中率（分母：%d 篇有数值记录的文献）：%s" % (
        (sig["analysis"] or {}).get("works") or 0,
        "、".join("`%s`%s %d%%" % (x["term"], x["role"], int(x["ratio"] * 100)) for x in a["angles"])))
    if a["conflicts"]:
        for c in a["conflicts"]:
            L.append("- 分歧：指标 `%s`（%s）在 `%s` 第%d页=%s 与 `%s` 第%d页=%s 之间差 %.0f%% ｜ 条件：%s" % (
                c["metric"], c["unit"], c["low"]["short"], c["low"]["page"],
                analysis._num(c["low"]["value"]), c["high"]["short"], c["high"]["page"],
                analysis._num(c["high"]["value"]), c["spread"] * 100, c["cond"]))
    else:
        L.append("- 没有满足可比条件的跨篇分歧（可比条件：同指标 + 同量纲 + 不同文献）。")
    L.append("")
    L.append("## 三、缺口（逐条声明，编号要对上 draft 的 gaps 字段）")
    for g in a["gaps"]:
        L.append("- `%s`%s ｜ %s ｜ %s ｜ 补法：%s" % (
            g["id"], "（必须声明）" if g.get("must_state") else "", g["kind"], g["gap"],
            g["close"] or "—"))
    L.append("")
    L.append("## 四、禁用表述")
    if ct["forbidden"]:
        for f in ct["forbidden"]:
            L.append("- `%s` ｜ 原因：%s ｜ 允许的用法：%s" % (f["what"], f["why"], f["allow"]))
    else:
        L.append("- 无（本轮没有 0 命中或背景词级别的禁令）。")
    if ct["methods_not_named"]:
        L.append("- 以下文献全文没有点名方法，正文不许给它安方法名：%s" % "、".join(
            "`%s`" % w for w in ct["methods_not_named"]))
    L.append("")
    L.append("## 五、参考文献池")
    L.append("- 池外的文献不许出现在正文；`metadata` 档只能出现在这一节。作者/期刊字段不在检索切片里，"
             "交付导出时按 GB/T 7714 另取（见 T10）。")
    for p in ct["references"]:
        L.append("- `%s` ｜ %s ｜ %s ｜ %s ｜ %s ｜ 锚点：%s" % (
            p["short"], p["year"] or "—", review.TIER_ZH.get(p["tier"], p["tier"]),
            _short(p["title"], 70), p["doi"] or p["host"] or "—",
            "、".join(p["anchors"]) or "无"))
    L.append("")
    L.append("## 六、成稿草稿格式")
    L.append("```json")
    L.append(json.dumps(DRAFT_SCHEMA, ensure_ascii=False, indent=1))
    L.append("```")
    L.append("- 违规码：%s" % " ｜ ".join("`%s`" % c for c in DRAFT_CODES))
    for x in ct["invariants"]:
        L.append("- %s" % x)
    L.append("")
    return "\n".join(L) + "\n"


def build(cell="", out_dir="", review_dir="", extract_src="", analysis_src="", quiet=False):
    src, paths, cell = resolve(cell, review_dir, extract_src, analysis_src)
    src["paths"] = paths
    claims = src["review"]["claims"]
    records = src["review"]["records"]
    an = src["analysis"]["analysis"]
    anchors = quote_anchors(claims) + number_anchors(src["extract"]["records"])
    pool = reference_pool(records, anchors)
    secs = sections(an, anchors, pool)
    forb = forbidden(an, pool, records)
    for m in _matrix_named(an):
        forb.append({"what": "「%s」当作方法名" % m["method"],
                     "why": "该文献全文没点名方法，%s 是文献编号不是方法" % m["method"],
                     "allow": "按文献成行叙述，写『方法未点名』"})
    ct = contract_of(cell, src, anchors, pool, secs, forb)
    problems = selfcheck(src, anchors)
    out_dir = out_dir or _out_dir(cell)
    os.makedirs(out_dir, exist_ok=True)
    files = {"anchors": os.path.join(out_dir, "anchors.json"),
             "contract": os.path.join(out_dir, "contract.json"),
             "dossier": os.path.join(out_dir, "dossier.md"),
             "draft": os.path.join(out_dir, "draft.example.json")}
    md = render(cell, src, ct, problems)
    with open(files["anchors"], "w", encoding="utf-8") as f:
        json.dump({"signature": ct["signatures"], "rules": RULES, "anchors": anchors}, f,
                  ensure_ascii=False, indent=1)
    with open(files["contract"], "w", encoding="utf-8") as f:
        json.dump(ct, f, ensure_ascii=False, indent=1)
    with open(files["dossier"], "w", encoding="utf-8") as f:
        f.write(md)
    with open(files["draft"], "w", encoding="utf-8") as f:
        json.dump(DRAFT_SCHEMA, f, ensure_ascii=False, indent=1)
    res = {"signature": ct["countable"], "cell": cell, "rules": RULES,
           "problems": problems, "files": files, "contract": ct}
    if not quiet:
        print(md)
        print("产物：")
        for k, v in files.items():
            print("  %s -> %s" % (k, v))
        if problems:
            print("\n装配期自证未通过 %d 条" % len(problems))
    return res


def _out_dir(cell):
    return os.path.join(C.OUT, "dossier" + (("-" + cell) if cell else ""))


def load(out_dir="", cell=""):
    dirs = [out_dir] if out_dir else ([_out_dir(cell), os.path.join(C.OUT, "dossier")]
                                      if cell else [os.path.join(C.OUT, "dossier")])
    for d in dirs:
        path = os.path.join(d, "contract.json")
        if os.path.isfile(path):
            return _jload(path)
    raise DossierError("没有素材包，找过：%s（先跑 `python -m litreview dossier`）" % "、".join(dirs))


def check(draft_path, out_dir=""):
    """读草稿、跑契约校验、把报告写在草稿旁边；过了校验就顺手渲染交付稿。"""
    draft = _jload(draft_path)
    ct = load(out_dir, draft.get("cell") or "")
    rep = audit_draft(draft, ct)
    lines = ["# 成稿草稿的契约校验", "",
             "- 素材包：`%s` ｜ 契约版本 `%s`" % (ct["cell"], ct["rules"]),
             "- 句子 %d ｜ 用到的锚点跨 %d 篇 ｜ 参考文献 %d 条 ｜ 违规 %d 条" % (
                 rep["counts"]["sentences"], rep["counts"]["anchors_used"],
                 rep["counts"]["references"], len(rep["violations"])), ""]
    if rep["violations"]:
        for x in rep["violations"]:
            lines.append("- `%s` ｜ %s ｜ %s" % (x["code"], x["where"], x["detail"]))
    else:
        lines.append("- 结构检查通过：档位、数字回读、分节覆盖、缺口声明均符合契约。")
    lines.append(SEMANTIC_SCOPE_NOTICE)
    txt = "\n".join(lines) + "\n"
    path = os.path.join(os.path.dirname(os.path.abspath(draft_path)), "draft_audit.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write(txt)
    rep["file"] = path
    rep["contract"] = {"cell": ct["cell"], "rules": ct["rules"]}
    if rep["clean"]:
        art = os.path.join(os.path.dirname(os.path.abspath(draft_path)), "article.md")
        with open(art, "w", encoding="utf-8") as f:
            f.write(render_draft(draft, ct))
        rep["article"] = art
    return rep


def selfcheck(src, anchors):
    """装配期自证：交给写作者的锚点池本身必须是干净的——论点句再过一遍九类审计，
    数值锚点再过一遍抽取层三类复算。上游一旦退化，这里先响，而不是让整篇成稿建在坏锚点上。"""
    bad = []
    cor = verify.corpus_from_row({"samples": src["review"]["records"]})
    qcl = [a for a in anchors if a["kind"] == "quote"]
    rep = verify.audit([verify.Claim(a["literal"], a["work"], a["need"], a["literal"], a["page"])
                       for a in qcl], cor)
    who = {}
    for a in qcl:
        who.setdefault((a["work"], a["literal"]), []).append(a["id"])
    for f in rep.findings:
        ids = "/".join(who.get((f.source, f.claim), ["?"]))
        bad.append("论点锚点 %s ｜ %s ｜ %s" % (ids, f.kind, f.detail))
    num = [a for a in anchors if a["kind"] == "number"]
    docs = {r["work"]: evidence.load({"path": r["path"], "route": r["route"]}, r["title"])
            for r in src["review"]["records"]
            if review.tier_of(r) == "fulltext" and any(a["work"] == r["work"] for a in num)}
    recs = [{"work": a["work"], "page": a["page"], "span": a["literal"], "fields": a["fields"],
             "metric": a["metric"], "value": a["value"], "unit": a["unit"], "model": a["model"],
             "dataset": a["dataset"], "n": a["n"], "delta": a["delta"], "dir": a["dir"]} for a in num]
    # 一条一条过：verify_records 的报错只带文献号不带编号，逐条调用才能把问题钉到具体锚点上。
    for a, r in zip(num, recs):
        doc = docs.get(a["work"])
        for p in extract.verify_records([r], {a["work"]: doc} if doc else {}):
            bad.append("数值锚点 %s ｜ %s" % (a["id"], p))
    return bad


def _num_key(t):
    """数字比对用值不用的字面：`4,777.05` 与 `4777.05` 是同一个数，`39` 与 `39.0` 也是。

    但**只在回读时放宽千分位与尾零**，锚点字面串本身一个字都不改（硬规则 17）。
    """
    try:
        return round(float(str(t).replace(",", "").replace(" ", "").replace("−", "-")), 9)
    except (TypeError, ValueError):
        return None


def unreadable_numbers(sentence, anchors):
    """句子里哪些数字在**所引锚点**的字面串里读不回来。

    年份单独放行：锚点的 `year` 元数据就是它的来路，正文写「2025 年」不算编造；
    但 `2025 次` 里的 2025 不能靠年份蒙混——它必须真的出现在某个锚点字面串里。
    """
    keys, years = set(), set()
    for a in anchors:
        for t in a.get("tokens") or []:
            k = _num_key(t)
            if k is not None:
                keys.add(k)
        if a.get("year"):
            years.add(str(a["year"]))
    miss = []
    # 句子正文里如果还留着锚点编号（`S0001`/`N0002`），那不是数字证据，先剔掉再数。
    text = re.sub(r"(?<![A-Za-z0-9])[SN]\d{4,}(?![0-9])", " ", sentence or "")
    for t in extract.num_tokens(text):
        k = _num_key(t)
        if k is not None and k in keys:
            continue
        if YEAR_RE.match(t) and t in years and not re.search(t + r"\s*(?:次|个|条|篇|轮)", sentence or ""):
            continue
        miss.append(t)
    return miss


def forbidden_hits(sentence, terms):
    """正文里出现的禁用词：英文按词边界、中文按子串；只查主题/对照节（Z1/G1 允许描述检索口径）。"""
    hits = []
    for t in terms:
        if not t:
            continue
        if re.search(r"[A-Za-z]", t):
            if re.search(r"(?<![A-Za-z])" + re.escape(t) + r"(?![A-Za-z])", sentence or "", re.I):
                hits.append(t)
        elif t in (sentence or ""):
            hits.append(t)
    return hits


def _cite_numbers(work, order):
    return order.get(work)


def render_draft(draft, ct):
    """把过了校验的草稿渲染成成稿：句子原样、引用编号按草稿的参考文献顺序。

    成稿里只出现学术内容——标题、章节、正文、参考文献。锚点编号、缺口编号、覆盖率说明
    都是过程信息，留在 `draft_audit.md` 与对话框里；项目规则要求最终 Word 不能读起来
    像工具产物（见 AGENTS.md 与 litreview-review-writing 技能）。
    """
    by = {a["id"]: a for a in ct["anchors"]}
    pool = {p["work"]: p for p in ct["references"]}
    order = {w: i for i, w in enumerate(draft.get("references") or [], 1)}
    L = ["# %s" % (draft.get("title") or "（未命名）"), ""]
    for s in draft.get("sections") or []:
        sid = s.get("id") or "?"
        head = next((x for x in ct["sections"] if x["id"] == sid), {})
        title = s.get("title") or ("%s %s" % (sid, head.get("title") or ""))
        # 「3 结果」是一级章节，「3.1 纳入研究特征」是它的子节——只有一级标题的成稿
        # 读起来是清单，落 Word 也没法分级排版。按草稿标题的编号形态定级别。
        lvl = "###" if re.match(r"^\s*\d{1,2}\.\d{1,2}(\s|[^\d]|$)", title) else "##"
        L.append("%s %s" % (lvl, title))
        L.append("")
        for t in s.get("sentences") or []:
            cites = []
            for i in t.get("anchors") or []:
                a = by.get(i) or {}
                k = order.get(a.get("work"))
                if k and k not in cites:
                    cites.append(k)
            L.append("%s%s" % (t.get("s"), "".join("<sup>[%d]</sup>" % k for k in cites)))
            L.append("")
    L.append("## 参考文献")
    L.append("")
    for w in draft.get("references") or []:
        p = pool.get(w) or {}
        L.append("[%d] %s. %s. %s. %s" % (
            order[w], p.get("short", ""), _short(p.get("title") or "", 120),
            p.get("year") or "n.d.", p.get("doi") or p.get("host") or w))
    L.append("")
    return "\n".join(L)


def audit_draft(draft, ct):
    """草稿的引用结构校验（内容逐字回查在 verify 层，别在这里重复一套判定）。"""
    v = []

    def bad(code, where, detail):
        v.append({"code": code, "where": where, "detail": detail})

    if draft.get("rules") != ct["rules"]:
        bad("stale_contract", "rules", "草稿按 `%s` 写，契约已是 `%s`：重跑 dossier 再改" % (
            draft.get("rules"), ct["rules"]))
    anc = {a["id"]: a for a in ct["anchors"]}
    ref = set(draft.get("references") or [])
    pool = {p["work"] for p in ct["references"]}
    forb_zero = [f["what"] for f in ct.get("forbidden") or []
                 if "0 次命中" in (f.get("why") or "")]
    used = set()
    want = {s["id"]: s for s in ct["sections"] if s["kind"] in ("theme", "comparison", "gap")}
    got = {s.get("id"): s for s in draft.get("sections") or []}
    for sid in sorted(set(want) - set(got)):
        bad("section_missing", sid, "契约要求有 `%s`（%s），草稿没有这一节" % (
            sid, want[sid]["title"]))
    for s in draft.get("sections") or []:
        sid = s.get("id") or "?"
        req = want.get(sid) or {}
        sents = s.get("sentences") or []
        # 作者节（方法/讨论/结论）不是证据断言：允许不引锚点；正文里的数字仍由 verify 层兜底。
        author = s.get("kind") == "author"
        if req and not sents:
            bad("section_empty", sid, "本节没有句子")
        cited = set()
        for j, t in enumerate(sents, 1):
            where = "%s#%d" % (sid, j)
            strength = t.get("strength")
            if strength not in STRENGTHS:
                bad("bad_strength", where, "strength 只能是 %s，实际 `%s`" % (
                    "/".join(STRENGTHS), strength))
                continue
            ids = t.get("anchors") or []
            if not ids:
                if not author:
                    bad("no_evidence", where, "正文句子没引任何锚点")
                continue
            picked = []
            for i in ids:
                a = anc.get(i)
                if not a:
                    bad("anchor_unknown", where, "锚点 `%s` 不在池里" % i)
                    continue
                picked.append(a)
                used.add(a["work"])
                cited.add(a["work"])
                if strength == "detail" and a["tier"] != "fulltext":
                    bad("detail_on_abstract", where,
                        "`%s` 是%s档，支撑不了 detail 级表述" % (
                            i, review.TIER_ZH.get(a["tier"], a["tier"])))
                if a["work"] not in ref:
                    bad("work_not_in_pool", where, "引用了 `%s` 但参考文献里没有这条" % a["short"])
            if picked:
                miss = unreadable_numbers(t.get("s"), picked)
                if miss:
                    bad("number_not_anchored", where,
                        "句子里的数字在所引锚点字面串里读不回来：%s" % "、".join(miss))
            if req.get("kind") in ("theme", "comparison") and forb_zero:
                hits = forbidden_hits(t.get("s"), forb_zero)
                if hits:
                    bad("forbidden_term", where,
                        "主题节里出现只能在检索范围里出现的词：%s" % "、".join(hits))
        if req and req.get("min_cites"):
            works = {anc[i]["work"] for i in (req.get("anchors") or []) if i in anc}
            if len(cited & works) < req["min_cites"]:
                bad("section_under_cited", sid, "本节要求至少引用 %d 篇本簇文献，实际 %d 篇（本簇有 %s）" % (
                    req["min_cites"], len(cited & works), "、".join(sorted(works)) or "无可用锚点"))
        must = set(req.get("must_state_gaps") or [])
        miss = sorted(must - set(s.get("gaps") or []))
        if miss:
            bad("gap_not_stated", sid, "缺口节没声明 %s" % "、".join(miss))
    for w in sorted(ref - pool):
        bad("reference_not_in_pool", analysis._short(w), "参考文献不在素材池：证据层没有这篇")
    # 只有带锚点的条目才谈得上「正文没用到」；纯元数据条目本来就只配待在参考文献里。
    # 口径是「草稿列了却没引」，不是「素材池里所有条目都得引」——池是备料，不是配额。
    citable = {p["work"] for p in ct["references"] if p["anchors"]}
    for w in sorted((citable & ref) - used):
        bad("reference_uncited", analysis._short(w), "挂名进参考文献却没被正文任何句子引用")
    return {"violations": v, "counts": {"sentences": sum(len(s.get("sentences") or [])
                                                         for s in draft.get("sections") or []),
                                        "anchors_used": len(used),
                                        "references": len(ref)},
            "clean": not v}


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser(prog="python -m litreview dossier")
    ap.add_argument("--cell", default="")
    ap.add_argument("--out", default="")
    ap.add_argument("--draft", default="", help="草稿路径，给了就是做契约校验")
    a = ap.parse_args()
    if a.draft:
        raise SystemExit(0 if check(a.draft, a.out)["clean"] else 1)
    raise SystemExit(0 if not build(a.cell, a.out)["problems"] else 1)
