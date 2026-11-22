"""对 20 篇样本实测：参考文献条数、正文词/字、页数、结果章小节数。

输出分位数，用来校准 review_qa.py 的阈值。阈值来源必须可复跑：qa_calibration.py -> review_qa.py 的常量。
"""

import json
import os
import re
import statistics
import sys

import fitz

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import profile  # noqa: E402

samples = json.load(open(os.path.join(HERE, "review_samples.json"), encoding="utf-8"))["samples"]
trees = json.load(open(os.path.join(HERE, "heading_trees.json"), encoding="utf-8"))
by_title = {(t["title"] or "").strip(): t for t in trees}

rows = []
for s in samples:
    t = by_title.get((s["title"] or "").strip())
    if not t:
        print("MISS", s["id"], s["title"][:50])
        continue
    d = fitz.open(t["path"])
    pages = [d[i].get_text("text") for i in range(d.page_count)]
    d.close()
    refs_sec = profile.ref_section(pages)
    n_refs, style, _ = profile.count_refs(refs_sec)
    body = "\n".join(pages)
    if refs_sec:
        body = body[:body.rfind(refs_sec[:200])] if refs_sec[:200] in body else body
    words = len(re.findall(r"[A-Za-z][A-Za-z\-']+", body))
    chars = len(re.findall(r"[\u4e00-\u9fff]", body))
    heads = t["headings"]
    subs = sum(1 for h in heads if str(h.get("num") or "").startswith("3."))
    rows.append({"id": s["id"], "lang": s["lang"], "pages": t["pages"], "refs": n_refs,
                 "words": words, "chars": chars, "l1": t["counts"]["1"], "res_subs": subs})


def q(vals, p):
    vals = sorted(vals)
    k = max(0, min(len(vals) - 1, int(round(p * (len(vals) - 1)))))
    return vals[k]


def trimmed_mean(vals):
    """去掉一个最小值和一个最大值后取平均——项目标准（2026-11-22 用户定）。"""
    v = sorted(vals)
    if len(v) <= 2:
        return statistics.mean(v)
    return statistics.mean(v[1:-1])


print("%3s %3s %5s %5s %7s %6s %4s %4s" % ("id", "pg", "refs", "L1", "words", "chars", "sub", "lang"))
for r in rows:
    print("%3d %3d %5d %5d %7d %6d %4d %4s" % (
        r["id"], r["pages"], r["refs"], r["l1"], r["words"], r["chars"], r["res_subs"], r["lang"]))
for key in ("pages", "refs", "words", "chars", "l1", "res_subs"):
    vals = [r[key] for r in rows]
    print("%-8s n=%d min=%d max=%d median=%.0f trimmed=%.1f (标准=%d)" % (
        key, len(vals), min(vals), max(vals), statistics.median(vals),
        trimmed_mean(vals), round(trimmed_mean(vals))))
en = [r for r in rows if r["lang"] == "en"]
zh = [r for r in rows if r["lang"] == "zh"]
print("EN n=%d refs trimmed=%.1f (标准=%d) | words trimmed=%.1f (标准=%d)" % (
    len(en), trimmed_mean([r["refs"] for r in en]), round(trimmed_mean([r["refs"] for r in en])),
    trimmed_mean([r["words"] for r in en]), round(trimmed_mean([r["words"] for r in en]))))
print("ZH n=%d refs trimmed=%.1f (标准=%d) | chars trimmed=%.1f (标准=%d)" % (
    len(zh), trimmed_mean([r["refs"] for r in zh]), round(trimmed_mean([r["refs"] for r in zh])),
    trimmed_mean([r["chars"] for r in zh]), round(trimmed_mean([r["chars"] for r in zh]))))
