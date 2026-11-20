"""统计 10 篇已发表综述里真实出现的"学术套话"：每类给出频次、代表句与出处页码。

为什么只统计而不"总结"：套话是否地道，取决于它在母语文献里的实际分布。
本脚本把每类表述在 10 篇里的出现次数、出现在哪些篇、原句是什么全部落盘，
写成可直接查用的表述库；任何一条都能回到原文页码核对。

用法：python review_gen/phrase_bank.py
产物：review_gen/phrase_bank.md
"""

import json
import os
import re
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from litreview import evidence  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
CORPUS = os.path.join(os.path.dirname(HERE), "review_study", "corpus.json")

# 中文综述的七类功能句（括号内是判据正则；只用文献里真出现的写法）
ZH = {
    "开篇与背景": [r"近年来", r"随着[^，。]{2,20}的(?:发展|提高|推进)", r"已成为", r"受到(?:了)?广泛关注",
              r"备受关注", r"日益(?:增长|突出|重要)"],
    "综述他人工作": [r"已有研究(?:表明|发现|显示)", r"研究表明", r"研究发现", r"学者(?:们)?(?:提出|认为|指出)",
               r"文献\s*\[\d+\]", r"[①②③]", r"课题组"],
    "交代范围与数据": [r"本文(?:综述|梳理|总结|归纳|聚焦|关注|从)", r"本文认为", r"据统计", r"占比", r"已达到"],
    "指出缺口": [r"然而", r"但(?:是)?(?:目前|现有|当前)", r"尚(?:不|未|无)", r"缺乏", r"有待", r"不足",
             r"关注有限", r"尚未.{0,8}统一", r"亟需", r"亟须"],
    "处理分歧": [r"存在(?:较大)?(?:差异|分歧|争议)", r"不一致", r"相反", r"与之相比", r"相比之下", r"可能(?:是)?由于"],
    "限定与克制": [r"可能", r"在一定(?:程度|范围)上", r"倾向于", r"提示", r"或可", r"仍需", r"难以"],
    "收束与展望": [r"综上所述", r"综上", r"总体(?:而言|来看)", r"展望", r"未来(?:研究|发展|方向)",
              r"值得(?:指出|注意)的是", r"进一步(?:研究|探索|验证)"],
}

EN = {
    "Opening & background": [r"over the (?:past|last) (?:few )?(?:decade|year)", r"has (?:attracted|drawn) (?:increasing|considerable)",
                             r"have (?:emerged|been developed)", r"is (?:of|becoming) (?:great|increasing)"],
    "Reporting prior work": [r"(?:studies|researchers) have (?:shown|reported|demonstrated|found)",
                             r"it (?:has been|was) (?:shown|reported|suggested)",
                             r"[A-Z][a-z]+ et al\.", r"has been (?:widely )?used"],
    "Scope & data": [r"this (?:review|paper|study) (?:reviews|provides|focuses|summarizes|aims)",
                     r"we (?:review|summarize|focus|propose)", r"\d+(?:\.\d+)?\s?%", r"\d+\s?(?:devices|studies|participants|papers)"],
    "Identifying gaps": [r"however", r"remains? (?:unclear|unknown|controversial|challenging)",
                         r"has (?:not|never) been", r"little is known", r"is still lacking",
                         r"rarely (?:investigated|reported)", r"few studies"],
    "Handling disagreement": [r"in contrast", r"whereas", r"inconsistent", r"discrepan", r"contrasting",
                              r"attributed to", r"may (?:be )?(?:result|account)"],
    "Hedging": [r"\bmay\b", r"\bmight\b", r"\bsuggests?\b", r"\bappears? to\b", r"\blikely\b",
                r"it is possible", r"should be (?:interpreted|treated) with"],
    "Concluding & outlook": [r"in (?:summary|conclusion)", r"overall", r"future (?:studies|work|research)",
                             r"further (?:studies|research|investigation)", r"we (?:recommend|suggest)"],
}

SENT_SPLIT = re.compile(r"(?<=[。；;])\s*|(?<=[.!?])\s+")


def sentences(pages):
    for i, pg in enumerate(pages, 1):
        flat = re.sub(r"\s+", " ", pg or "")
        for s in SENT_SPLIT.split(flat):
            s = s.strip()
            if 12 <= len(s) <= 200:
                yield i, s


def scan(doc, patterns):
    hits = defaultdict(list)          # 类别 -> [(句, 页, 命中的写法)]
    counts = Counter()
    for page, s in sentences(doc.pages):
        for cat, pats in patterns.items():
            for p in pats:
                if re.search(p, s, re.I):
                    counts[cat] += 1
                    if len(hits[cat]) < 6:
                        hits[cat].append((s, page, p))
                    break
    return counts, hits


def main():
    corpus = json.load(open(CORPUS, encoding="utf-8"))
    zh = [r for r in corpus if r["side"] == "zh"]
    en = [r for r in corpus if r["side"] == "en"]
    out = ["# 综述常用表述库（从 10 篇已发表综述中统计）", "",
           "口径：句子按 。；.!? 切分后逐句匹配下列写法；频次是该写法在 5 篇中文（或 5 篇英文）综述中"
           "命中的句子数之和；示例句照抄原文，括号内为篇名缩写与页码。", ""]
    agg = {}
    for side, group, pats, label in (("zh", zh, ZH, "中文"), ("en", en, EN, "英文")):
        total = Counter()
        examples = defaultdict(list)
        per_paper = []
        for rec in group:
            doc = evidence.load_pdf(rec["path"])
            c, h = scan(doc, pats)
            total.update(c)
            for k, v in h.items():
                for s, page, p in v:
                    if len(examples[k]) < 8:
                        examples[k].append((rec["title"][:16], page, s, p))
            per_paper.append((rec["title"][:22], sum(c.values())))
        agg[side] = total
        out += ["## %s综述（%d 篇）" % (label, len(group)), "",
                "各篇命中句数：" + "；".join("%s %d" % (t, n) for t, n in per_paper), ""]
        for cat in pats:
            out.append("### %s（共 %d 句）" % (cat, total[cat]))
            out.append("可用的写法：" + "；".join("`%s`" % p.replace("\\b", " ") for p in pats[cat][:6]))
            for title, page, s, p in examples[cat][:4]:
                out.append("- 「%s」（%s p%d）" % (s[:90], title, page))
            out.append("")
    out += ["## 统计摘要", "",
            "中文侧命中数前五：" + "、".join("%s %d" % (k, v) for k, v in agg["zh"].most_common(5)) + "；",
            "英文侧命中数前五：" + "、".join("%s %d" % (k, v) for k, v in agg["en"].most_common(5)) + "。"]
    open(os.path.join(HERE, "phrase_bank.md"), "w", encoding="utf-8").write("\n".join(out) + "\n")
    print("写出 review_gen/phrase_bank.md")
    for side in ("zh", "en"):
        print(side, dict(agg[side]))


if __name__ == "__main__":
    main()
