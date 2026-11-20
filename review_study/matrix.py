"""把 profile.json 汇成报告要用的两张表：逐篇部件矩阵 + 分语言的部件覆盖率。

只做算术：全部输入来自 profile.json（由 profile.py 从已校验全文抽出），
不引入任何人工填写的数字。摘要/关键词/参考文献/图表/章节都带原始口径。
"""

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
PARTS = ["检索式/检索策略", "纳排标准", "PRISMA/流程图", "偏倚/质量评估", "定量合并",
         "分类/框架", "比较/汇总表", "挑战与展望", "局限性", "结论", "基金资助"]


def main():
    prof = json.load(open(os.path.join(HERE, "profile.json"), encoding="utf-8"))
    prof.sort(key=lambda x: (x["side"], -x["cited"]))

    L = []
    L.append("| # | 学科 | 侧 | 期刊(年) | 页 | 千字 | 章节 | 层级 | 图/表 | 摘要字数 | 关键词 | 参考文献 | 近5年占比 | 被引 |")
    L.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for i, p in enumerate(prof, 1):
        ry = p["ref_years"].get("recent5_pct")
        L.append("| %d | %s | %s | %s(%d) | %d | %.1f | %d | %d | %d/%d | %d | %d | %d | %s | %d |" % (
            i, p["discipline"], p["side"], p["journal"][:26], p["year"], p["pages"],
            p["chars"] / 1000.0, p["n_headings"], p["max_level"], p["n_figs"], p["n_tabs"],
            p["abstract_chars"], p["n_keywords"], p["n_refs"],
            ("%.0f%%" % ry) if ry is not None else "n/a", p["cited"]))

    L.append("")
    L.append("| # | 学科 | " + " | ".join(PARTS) + " |")
    L.append("|---|---|" + "---|" * len(PARTS))
    for i, p in enumerate(prof, 1):
        L.append("| %d | %s | " % (i, p["discipline"][:8]) +
                 " | ".join("●" if p["flags"][k] else "·" for k in PARTS) + " |")

    L.append("")
    L.append("## 覆盖率")
    for side in ("zh", "en", "all"):
        sub = prof if side == "all" else [p for p in prof if p["side"] == side]
        row = []
        for k in PARTS:
            n = sum(1 for p in sub if p["flags"][k])
            row.append("%s %d/%d" % (k, n, len(sub)))
        L.append("- %s：%s" % (side, "；".join(row)))

    L.append("")
    L.append("## 体量（中位数）")
    for side in ("zh", "en", "all"):
        sub = prof if side == "all" else [p for p in prof if p["side"] == side]
        med = lambda f: sorted(f(p) for p in sub)[len(sub) // 2]
        L.append("- %s：页 %s｜千字 %.1f｜章节 %s｜参考文献 %s｜摘要 %s 字｜图 %s｜表 %s" % (
            side, med(lambda p: p["pages"]), med(lambda p: p["chars"] / 1000.0),
            med(lambda p: p["n_headings"]), med(lambda p: p["n_refs"]),
            med(lambda p: p["abstract_chars"]), med(lambda p: p["n_figs"]),
            med(lambda p: p["n_tabs"])))

    L.append("")
    L.append("## 参考文献时效")
    for p in prof:
        ry = p["ref_years"]
        L.append("- %s（%s %d）：%s" % (p["title"][:34], p["side"], p["year"],
                                       json.dumps({k: v for k, v in ry.items()
                                                   if k in ("median_year", "recent5_pct", "span")},
                                                  ensure_ascii=False)))

    out = "\n".join(L)
    open(os.path.join(HERE, "matrix.md"), "w", encoding="utf-8").write(out + "\n")
    print(out)


if __name__ == "__main__":
    main()
