"""给 10 篇钙钛矿稳定性论文做结构画像：复用 review_study/profile.py 的抽取函数。

只做算术与版面抽取，不做语义判断。产出 review_gen/profile_psc.json 与
review_gen/matrix_psc.md（综述的"语料表"与"责任分担"数字都从这里取）。
"""

import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "review_study"))

import profile as P            # noqa: E402  复用抽取器
from litreview import evidence  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    ZH = ("ALD-SnOx", "埋底界面", "正丁醇", "柔性力学")
    corpus = json.load(open(os.path.join(HERE, "corpus_psc.json"), encoding="utf-8"))
    out = []
    for rec in corpus:
        side = "zh" if rec["tag"] in ZH else "en"
        doc = evidence.load_pdf(rec["path"])
        pages = doc.pages
        full = "\n".join(pages)
        rows, base, _ = P.scan_layout(rec["path"])
        heads = P.extract_headings(rows, base, side)
        sec = P.ref_section(pages)
        nref, style, refall = P.count_refs(sec)
        abst, ab_src = P.abstract_of(pages, side, "")
        figs = [int(x) for x in P.FIG.findall(full)] or [0]
        tabs = [int(x) for x in P.TAB.findall(full)] or [0]
        out.append({
            "tag": rec["tag"], "title": rec["title"], "journal": rec["journal"],
            "year": rec["year"], "cited": rec["cited"], "tier": rec["tier"],
            "doi": rec["doi"], "pages": len(pages), "chars": len(full),
            "cjk": evidence.cjk_count(full), "base_font": base,
            "n_headings": len(heads), "headings": heads,
            "n_refs": nref, "ref_style": style,
            "ref_years": P.ref_years(sec, rec["year"]),
            "n_figs": max(figs), "n_tabs": max(tabs),
            "abstract_chars": len(abst), "abstract_src": ab_src,
            "flags": P.flags_of(full),
        })
        print("%-12s p%-3d %6dch 章节%-3d 参考%-4d(%s) 图%-3d 表%-3d 近5年%s" % (
            rec["tag"], len(pages), len(full), len(heads), nref, style,
            max(figs), max(tabs), out[-1]["ref_years"].get("recent5_pct", "n/a")))

    json.dump(out, open(os.path.join(HERE, "profile_psc.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)

    L = ["| # | tag | 期刊(年) | 证据层级 | 页 | 千字 | 章节 | 图/表 | 参考文献 | 近5年 | 被引 |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    for i, p in enumerate(out, 1):
        ry = p["ref_years"].get("recent5_pct")
        L.append("| %d | %s | %s (%d) | %s | %d | %.1f | %d | %d/%d | %d | %s | %d |" % (
            i, p["tag"], p["journal"][:22], p["year"], p["tier"].split("（")[0],
            p["pages"], p["chars"] / 1000.0, p["n_headings"], p["n_figs"], p["n_tabs"],
            p["n_refs"], ("%.0f%%" % ry) if ry else "n/a", p["cited"]))
    L.append("")
    L.append("合计：%d 页 / %.1f 万字 / %d 条参考文献 / %d 图 / %d 表 / 跨 %d–%d 年" % (
        sum(p["pages"] for p in out), sum(p["chars"] for p in out) / 10000.0,
        sum(p["n_refs"] for p in out), sum(p["n_figs"] for p in out),
        sum(p["n_tabs"] for p in out), min(p["year"] for p in out), max(p["year"] for p in out)))
    txt = "\n".join(L)
    open(os.path.join(HERE, "matrix_psc.md"), "w", encoding="utf-8").write(txt + "\n")
    print("\n" + txt)


if __name__ == "__main__":
    main()
