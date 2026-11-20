"""结构剖析器 v3：抽出「综述由哪些部件组成」的可复算证据。

标题层级不靠单一启发式，而是「编号优先 + 字号分带」两路：
  * 带编号的行（1 / 2.1 / 2.1.3 / 0 引言）层级直接取编号深度，中文刊常用全角空格，先归一；
  * 无编号的行按字号分带定层级：存在全大写标题时，全大写=1 级，其余按字号带顺延；
    不存在全大写时，最大字号带=1 级。MDPI/Frontiers/Nature/arXiv 四家的排版差都被这一条覆盖。
  * 行内粗体小节（Nature 的 "Study selection."）保留为最低一级，不丢。
其余部件的判据见 FLAGS；数字都能由 profile.json 复算。
"""

import json
import os
import re
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from litreview import evidence  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUTDIR = os.path.join(HERE, "outlines")

NUM = re.compile(r"^(\d{1,2}(?:\.\s?\d{1,2}){0,3})[.、]?\s+(\S.+)$")
CLASSIFIER = re.compile(r"^(个|项|种|类|篇|条|名|位|年|月|日|页|倍|次|万|亿|小|大|多|以|是|的|和|与|及|中|在)")
EN_HEAD = re.compile(
    r"^(abstract|introduction|background|methods?|materials? and methods|results?|discussion|"
    r"conclusions?|limitations?|future (?:work|directions?|perspectives?)|references|"
    r"acknowledg(?:e)?ments?|related work|literature review|search strategy|study selection|"
    r"data extraction|data synthesis)\b", re.I)
BAD = re.compile(r"( of \d+$|@|https?://|±|E-mail|\bdoi\b|\.{4,}|…|[\u2208\u226a\u22ef\u00d7\u00f7\u2264\u2265\u2211\u222b\u0394\u03c3%]|\bet al\b\.\s*\(\d{4}\))")
CAPTION = re.compile(r"^(Table|Figure|Fig\.|图|表)\s*\d")
UPPER = re.compile(r"^[A-Z][A-Z0-9 ,\-:&/()']{2,58}$")


def norm_line(s):
    return re.sub(r"[ \t\u3000\xa0]+", " ", s).strip()


def is_affiliation(t):
    if re.search(r"(大学|学院|研究所|实验室|医院|公司|研究院)", t) and "，" in t:
        return True
    return bool(re.search(r"\d{6}", t))


def scan_layout(path):
    """一遍扫完：取每行字号/粗体/所在页，以及全文字号加权众数。"""
    import fitz
    doc = fitz.open(path)
    rows, sizes = [], Counter()
    for pi in range(doc.page_count):
        txt = doc[pi].get_text("text") or ""
        page_lines = [norm_line(x) for x in txt.splitlines()]
        for b in doc[pi].get_text("dict")["blocks"]:
            for l in b.get("lines", []):
                t = norm_line("".join(s["text"] for s in l["spans"]))
                if not t:
                    continue
                sz = max(round(s["size"], 1) for s in l["spans"])
                rows.append({"page": pi + 1, "text": t, "size": sz,
                             "bold": any(s["flags"] & 16 for s in l["spans"])})
                if len(t) >= 25:
                    sizes[sz] += len(t)
    doc.close()
    base = sizes.most_common(1)[0][0] if sizes else 10.0
    return rows, base, page_lines


def extract_headings(rows, base, side="en"):
    numbered, free = [], []
    for r in rows:
        t = r["text"]
        if not (2 <= len(t) <= 80) or BAD.search(t) or is_affiliation(t) or CAPTION.match(t):
            continue
        if r["size"] < base - 0.35:   # 图内标签/表格小字：字号明显小于正文，不是章节标题
            continue
        if r["size"] > base + 6:      # 标题区（论文题名）：不是章节
            continue
        if re.search(r"\d\s*,[\d\s,\*]*$", t):   # 作者署名/单位角标（"Decheng Zhou 1,*"）
            continue
        if r["page"] == 1 and len(t.split()) <= 3 and not EN_HEAD.match(t) and not NUM.match(t):
            continue                              # 首页短行多为题名碎片/开放获取标记
        m = NUM.match(t)
        if m:
            rest = norm_line(m.group(2))
            if len(rest) < 2 or CLASSIFIER.match(rest):
                continue
            if "。" in rest or ("，" in rest and len(rest) > 40):
                continue                          # 正文换行被编号误捕
            if re.match(r"^[\d\s.\-–—():,]+$", rest):
                continue
            if len(rest) > 45 and not r["bold"]:
                continue
            depth = len([p for p in re.split(r"\.", m.group(1).replace(" ", "")) if p])
            numbered.append({"page": r["page"], "text": t[:90], "level": max(1, depth),
                             "num": m.group(1)})
        elif side == "zh":
            continue
        elif UPPER.match(t) and (len(t.split()) >= 2 or EN_HEAD.match(t)):
            free.append({"page": r["page"], "text": t[:90], "size": r["size"], "cap": True})
        elif r["bold"] and len(t) <= 45 and t[0].isupper() and t.split()[0][:1].isalpha():
            if (t.endswith(".") and r["size"] >= base + 0.3) or r["size"] >= base + 0.6:
                free.append({"page": r["page"], "text": t[:90], "size": r["size"],
                             "cap": False, "runin": t.endswith(".")})
        elif r["size"] >= base + 1.5 and len(t) <= 60 and EN_HEAD.match(t):
            free.append({"page": r["page"], "text": t[:90], "size": r["size"], "cap": False})

    # Frontiers 式的标题用 12pt 但不加粗、也不匹配标准章节名（"Characteristics of the Studies"）：
    # 只在已确认存在全大写标题时，把「最高字号带」的短行补成二级标题。这样不会在大字号正文
    # 或图表里乱抓（中文刊的正文/图注往往与标题同带，故该规则只对全大写排版生效）。
    if side == "en" and any(h["cap"] for h in free):
        top = max(h["size"] for h in free if h["cap"])
        seen_txt = {h["text"] for h in free}
        for r in rows:
            t = r["text"]
            if abs(r["size"] - top) > 0.05 or r["page"] == 1 or not (3 <= len(t) <= 70):
                continue
            if t in seen_txt or BAD.search(t) or is_affiliation(t) or CAPTION.match(t):
                continue
            if re.search(r"\d\s*,[\d\s,\*]*$", t) or NUM.match(t) or "。" in t:
                continue
            if not t[0].isalpha():
                continue
            free.append({"page": r["page"], "text": t[:90], "size": r["size"], "cap": t.isupper()})

    heads = numbered
    if free:
        bands = sorted({h["size"] for h in free}, reverse=True)
        has_upper = any(h["cap"] for h in free)
        for h in free:
            bi = bands.index(h["size"])
            if has_upper:
                lvl = 1 if h["cap"] else (2 if bi == 0 else min(4, bi + 2))
            else:
                lvl = min(4, bi + 1)
            heads.append({"page": h["page"], "text": h["text"], "level": lvl, "num": ""})

    heads.sort(key=lambda h: (h["page"], h["level"]))
    cut = next((i for i, h in enumerate(heads)
                if re.match(r"^(References|REFERENCES|参\s*考\s*文\s*献)", h["text"])), None)
    if cut is not None:
        heads = heads[:cut]
    seen, out = set(), []
    for h in heads:
        k = re.sub(r"\s+", "", h["text"]).rstrip(".")
        if k in seen:
            continue
        seen.add(k)
        h["text"] = h["text"].rstrip(".")
        out.append(h)
    return out


FLAGS = {
    "检索式/检索策略": [r"检索式", r"检索策略", r"检索词", r"文献检索", r"检索与筛选",
                  r"检索数据库", r"search (?:strategy|string|terms?|query)",
                  r"databases? (?:were|was) searched", r"we searched", r"literature search",
                  r"\bPubMed\b", r"Web of Science", r"\bScopus\b", r"中国知网", r"CNKI", r"万方"],
    "纳排标准": [r"纳入标准", r"排除标准", r"inclusion criteria", r"exclusion criteria",
             r"eligib(?:le|ility)", r"纳入与排除", r"筛选标准", r"inclusion/exclusion"],
    "PRISMA/流程图": [r"PRISMA", r"preferred reporting items"],
    "偏倚/质量评估": [r"risk of bias", r"偏倚风险", r"质量评价", r"Newcastle", r"GRADE",
                 r"quality assessment", r"PROBAST", r"AMSTAR", r"质量评估"],
    "定量合并": [r"meta-?analys", r"Meta分析", r"元分析", r"random[- ]effects", r"随机效应",
             r"异质性", r"heterogeneity", r"effect size", r"效应量", r"漏斗图", r"funnel"],
    "分类/框架": [r"分类", r"taxonomy", r"framework", r"框架", r"分类体系", r"维度"],
    "比较/汇总表": [r"表\s*\d", r"Table\s*\d", r"总结表", r"summary", r"汇总"],
    "挑战与展望": [r"挑战", r"展望", r"challenges?", r"future (?:directions?|perspectives?|work)",
              r"open problems", r"研究趋势", r"关键节点"],
    "局限性": [r"局限性", r"limitations?", r"不足"],
    "结论": [r"结论", r"conclusions?"],
    "基金资助": [r"基金项目", r"国家自然科学基金", r"funding", r"grant", r"资助"],
}

FIG = re.compile(r"(?:图|Fig(?:ure)?\.?)\s*(\d{1,2})")
TAB = re.compile(r"(?:表|Table)\s*(\d{1,2})")
YEAR = re.compile(r"\b(?:19|20)\d{2}\b")


def ref_section(pages):
    for i in range(len(pages) - 1, -1, -1):
        for pat in (r"\n\s*参\s*考\s*文\s*献", r"\n\s*References\b", r"\n\s*REFERENCES\b"):
            m = re.search(pat, pages[i])
            if m:
                return "\n".join(pages[i:])[m.start():]
    return ""


def count_refs(sec):
    if not sec:
        return 0, "none", {}
    lines = sec.splitlines()
    d = {
        "bracket_full": len([l for l in lines if re.match(r"^\s*［\d{1,3}］", l)]),
        "bracket_half": len([l for l in lines if re.match(r"^\s*\[\d{1,3}\]", l)]),
        "numbered": len([l for l in lines if re.match(r"^\s*\d{1,3}\.\s+[A-Z\u4e00-\u9fff]", l)]),
        "apa_year": len(re.findall(r"\((?:19|20)\d{2}[a-z]?\)", sec)),
        "author_year": len(re.findall(r"(?:19|20)\d{2}[a-z]?[.．，,]", sec)),
    }
    cap = max(1, len(sec) // 45)
    for k in ("bracket_full", "bracket_half", "numbered", "apa_year", "author_year"):
        if d[k] >= 10:
            return min(d[k], cap), k, d
    return min(max(d.values() or [0]), cap), "weak", d


def ref_years(sec, pub_year):
    ys = [int(y) for y in YEAR.findall(sec or "")]
    ys = [y for y in ys if 1900 <= y <= (pub_year or 2025) + 1]
    if len(ys) < 10:
        return {"n_years": len(ys)}
    ys.sort()
    recent = sum(1 for y in ys if y >= (pub_year or 2025) - 4)
    return {"n_years": len(ys), "median_year": ys[len(ys) // 2],
            "recent5_pct": round(100.0 * recent / len(ys), 1),
            "span": "%d-%d" % (ys[0], ys[-1])}


def flags_of(text):
    return {k: bool(any(re.search(p, text, re.I) for p in pats)) for k, pats in FLAGS.items()}


def abstract_of(pages, side, row_abst):
    head = "\n".join(pages[:2]).replace("\u3000", " ")
    m = None
    if side == "zh":
        m = re.search(r"摘\s*要[:：]?\s*(.+?)(?:关键词|关键字|Abstract)", head, re.S)
    else:
        m = re.search(r"abstract[:：]?\s*(.+?)(?:key\s?words|(?:^|\n)\s*1\.?\s*introduction)",
                      head, re.I | re.S | re.M)
    a = re.sub(r"\s+", " ", m.group(1)) if m else ""
    if len(a) < 150 and row_abst:
        return row_abst, "openalex"
    return a, ("pdf" if a else "none")


def keywords_of(pages):
    t = "\n".join(pages[:2]).replace("\u3000", " ")
    m = re.search(r"(?:关键词|关键字|Key\s?words)[:：]?\s*", t)
    if not m:
        return []
    raw = t[m.end():]
    raw = re.split(r"(?:\n|摘\s*要|Abstract|DOI|doi|中图法|文章编号|\*?\s*Correspond)", raw)[0]
    parts = re.split(r"[;；,，、]\s*", raw)
    return [x.strip(" .。*") for x in parts if 1 < len(x.strip()) < 40][:12]


def main():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    corpus = json.load(open(os.path.join(HERE, "corpus.json"), encoding="utf-8"))
    rows_cache = {}
    for fn in os.listdir(os.path.join(root, "litreview_out", "rows")):
        if fn.endswith(".json"):
            d = json.load(open(os.path.join(root, "litreview_out", "rows", fn), encoding="utf-8"))
            for w in d.get("rows") or []:
                rows_cache[w.get("doi") or w.get("id")] = w
    os.makedirs(OUTDIR, exist_ok=True)
    prof = []
    for rec in corpus:
        doc = evidence.load_pdf(rec["path"])
        pages = doc.pages
        full = "\n".join(pages)
        rows, base, _ = scan_layout(rec["path"])
        heads = extract_headings(rows, base, rec["side"])
        sec = ref_section(pages)
        nref, style, refall = count_refs(sec)
        w = rows_cache.get(rec["doi"]) or {}
        pos = sorted((i, t) for t, idxs in (w.get("abstract_inverted_index") or {}).items()
                     for i in idxs)
        row_abst = " ".join(t for _, t in pos)[:4000]
        abst, ab_src = abstract_of(pages, rec["side"], row_abst)
        kws = keywords_of(pages)
        figs = [int(x) for x in FIG.findall(full)] or [0]
        tabs = [int(x) for x in TAB.findall(full)] or [0]
        p = {
            "discipline": rec["discipline"], "side": rec["side"], "title": rec["title"],
            "journal": rec["journal"], "year": rec["year"], "cited": rec["cited"],
            "doi": rec["doi"], "pages": len(pages), "chars": len(full),
            "cjk": evidence.cjk_count(full), "body_size": base,
            "n_headings": len(heads), "max_level": max([h["level"] for h in heads] or [0]),
            "headings": heads, "abstract_chars": len(abst), "abstract_src": ab_src,
            "abstract": abst[:1600], "keywords": kws, "n_keywords": len(kws),
            "n_refs": nref, "ref_style": style, "ref_all": refall, "ref_chars": len(sec),
            "ref_years": ref_years(sec, rec["year"]),
            "n_figs": max(figs), "n_tabs": max(tabs), "flags": flags_of(full),
            "abstract_quant": bool(re.search(r"(\d\.\d+|%|95%\s*CI|r\s*=|n\s*=|OR\s*=|RR\s*=)", abst)),
            "abstract_words": len(abst.split()),
        }
        prof.append(p)
        lines = ["# %s ｜ %s ｜ %s %s" % (p["title"], p["journal"], rec["side"], p["year"]),
                 "pages=%d chars=%d cjk=%d base_font=%.1f" % (
                     p["pages"], p["chars"], p["cjk"], p["body_size"]),
                 "abstract=%dchars(%s) keywords=%d refs=%d(%s) figs=%d tabs=%d" % (
                     p["abstract_chars"], ab_src, p["n_keywords"], p["n_refs"],
                     style, p["n_figs"], p["n_tabs"]),
                 "", "## 标题层级（p/L/编号/文本）"]
        lines += ["p%-3d L%d %-7s %s" % (h["page"], h["level"], h["num"], h["text"])
                  for h in heads]
        lines += ["", "## 部件标记"] + ["%-11s %s" % (k, "Y" if v else "-")
                                    for k, v in p["flags"].items()]
        lines += ["", "## 摘要(%s)" % ab_src, p["abstract"], "", "## 关键词", "; ".join(kws)]
        open(os.path.join(OUTDIR, "%s-%s.txt" % (
            rec["side"], re.sub(r"[^\w\u4e00-\u9fff]+", "-", p["title"])[:60])),
            "w", encoding="utf-8").write("\n".join(lines))

    json.dump(prof, open(os.path.join(HERE, "profile.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("%-10s %-3s %-4s %-6s %-5s %-5s %-5s %-5s %-4s %-4s %s" % (
        "学科", "侧", "页", "千字", "标题", "层级", "摘要", "参考", "图", "表", "检索/纳排/PRISMA/合并/挑战"))
    for p in prof:
        f = p["flags"]
        print("%-10s %-3s %-4d %-6.1f %-5d %-5d %-5d %-5d %-4d %-4d %s/%s/%s/%s/%s" % (
            p["discipline"], p["side"], p["pages"], p["chars"] / 1000.0, p["n_headings"],
            p["max_level"], p["abstract_chars"], p["n_refs"], p["n_figs"], p["n_tabs"],
            "Y" if f["检索式/检索策略"] else "-", "Y" if f["纳排标准"] else "-",
            "Y" if f["PRISMA/流程图"] else "-", "Y" if f["定量合并"] else "-",
            "Y" if f["挑战与展望"] else "-"))


if __name__ == "__main__":
    main()
