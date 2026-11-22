"""对综述样本的标题体系与语言做统计（供人工归纳与盲评复核）。

输入：review_study/heading_trees.json（heading_scan.py 产出）
输出：review_study/review_style_stats.json + review_study/review_style_table.txt

统计口径：
  * 可靠样本：L1 在 3–15 条之间，且 L1 里没有作者/题名残片（含 "1 & "、邮箱、"et al." 等）；
  * L1 编号风格：`decimal`（1 / 1. / 1 标题）、`caps`（无编号全大写）、`plain`（无编号短名词短语）、`zh_num`（中文数字/阿拉伯数字+空格）；
  * 四级编号：正文里出现 `a.b.c.d` 形态的行数（不是标题层级推断，而是字面证据）；
  * 语言线索：逐篇统计固定短语出现次数，汇总成「每篇平均」与「出现篇数」。
"""

import json
import os
import re
import sys

import fitz

HERE = os.path.dirname(os.path.abspath(__file__))
TREES = os.path.join(HERE, "heading_trees.json")
OUTJ = os.path.join(HERE, "review_style_stats.json")
OUTT = os.path.join(HERE, "review_style_table.txt")

BAD_L1 = re.compile(r"(\d+\s*&\s*|@|©|et al\.|University|学院|学报|Journal|REVIEW ARTICLE|"
                    r"^\s*\d+\s*$|ABSTRACT|KEYWORDS)", re.I)
CUES_EN = ["this review", "this survey", "we searched", "were searched", "was conducted",
           "inclusion criteria", "in total", "of the ", "studies were", "future research",
           "remains", "few studies", "we identify", "gaps", "limitations", "implications",
           "challenges", "taxonomy"]
CUES_ZH = ["本文", "综述", "检索", "纳入", "展望", "不足", "挑战", "进展", "以期", "结果表明",
           "研究现状", "分类"]


def l1_style(l1):
    if not l1:
        return "none"
    caps = sum(1 for t in l1 if t.isupper())
    dec = sum(1 for t in l1 if re.match(r"^\s*\d{1,2}[\.\s、]", t))
    zhnum = sum(1 for t in l1 if re.match(r"^\s*[一二三四五六七八九十]{1,3}[、\.]", t))
    if zhnum >= max(1, len(l1) // 2):
        return "zh_numeral"
    if dec >= max(1, len(l1) // 2):
        return "decimal"
    if caps >= max(1, len(l1) // 2):
        return "caps"
    return "plain"


def l1_len(t):
    words = len(re.findall(r"[A-Za-z][A-Za-z\-']+", t))
    if words:
        return words
    return len(re.sub(r"[^\u4e00-\u9fff]", "", t))


def doc_text(path, cap_pages=60):
    d = fitz.open(path)
    txt = "\n".join(d[i].get_text("text") for i in range(min(cap_pages, d.page_count)))
    d.close()
    return txt


def main():
    trees = json.load(open(TREES, encoding="utf-8"))
    rows = []
    for d in trees:
        l1 = [h["text"] for h in d["headings"] if h["level"] == 1]
        reliable = (3 <= len(l1) <= 15) and not any(BAD_L1.search(t) for t in l1)
        txt = doc_text(d["path"])
        four = len(re.findall(r"(?m)^\s*\d{1,2}\.\d{1,2}\.\d{1,2}\.\d{1,2}\.?\s+\S", txt))
        low = txt.lower()
        en = {c: low.count(c) for c in CUES_EN}
        zh = {c: txt.count(c) for c in CUES_ZH}
        rows.append({
            "title": d["title"], "year": d.get("year"), "venue": d.get("venue"),
            "zh": d["zh"], "pages": d["pages"], "source": d.get("source"),
            "counts": d["counts"], "l1": l1, "l1_n": len(l1),
            "style": l1_style(l1), "l1_words_median": sorted(l1_len(t) for t in l1)[len(l1) // 2] if l1 else 0,
            "four_level_numbering": four, "reliable": reliable,
            "cues_en": en, "cues_zh": zh,
        })
    # 汇总：只统计可靠样本
    rel = [r for r in rows if r["reliable"]]
    agg = {
        "samples_total": len(rows), "samples_reliable": len(rel),
        "l1_median": sorted(r["l1_n"] for r in rel)[len(rel) // 2],
        "l2_median": sorted(r["counts"]["2"] for r in rel)[len(rel) // 2],
        "style_counts": {s: sum(1 for r in rel if r["style"] == s)
                         for s in ("decimal", "caps", "plain", "zh_numeral")},
        "four_level_total": sum(r["four_level_numbering"] for r in rel),
        "sections": {},
    }
    keys = {"intro": r"(introduction|引言|背景|background)",
            "methods": r"(method|方法|methodology|检索|materials)",
            "results": r"(result|结果|findings|发现|研究结果)",
            "discussion": r"(discussion|讨论)",
            "conclusion": r"(conclusion|结论|总结|结语|concluding)",
            "future": r"(future|展望|challenges?|挑战|perspectives?)",
            "limitation": r"(limitation|局限|不足)"}
    for name, pat in keys.items():
        agg["sections"][name] = sum(1 for r in rel
                                    if any(re.search(pat, t, re.I) for t in r["l1"]))
    # 语言线索：出现篇数 + 每篇均值
    cue = {}
    for k in CUES_EN + CUES_ZH:
        vals = [r["cues_en"].get(k, r["cues_zh"].get(k, 0)) for r in rel]
        cue[k] = {"docs": sum(1 for v in vals if v > 0), "avg": round(sum(vals) / max(1, len(vals)), 2)}
    agg["cues"] = cue
    json.dump({"aggregate": agg, "rows": rows}, open(OUTJ, "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    L = ["%2s %-52s %3s %3s %3s %-10s %s" % ("#", "title", "L1", "L2", "L3", "style", "reliable")]
    for i, r in enumerate(rows, 1):
        L.append("%2d %-52s %3d %3d %3d %-10s %s" % (
            i, (r["title"] or "")[:52], r["l1_n"], r["counts"]["2"], r["counts"]["3"],
            r["style"], "Y" if r["reliable"] else "no"))
    open(OUTT, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("reliable", len(rel), "/", len(rows), "| styles", agg["style_counts"],
          "| L1 median", agg["l1_median"], "| four-level total", agg["four_level_total"])
    print("sections", agg["sections"])


if __name__ == "__main__":
    main()
