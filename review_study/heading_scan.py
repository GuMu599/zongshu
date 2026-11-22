"""从 PDF 里抽标题层级（L1–L4），给「综述写法研究」做样本清单与标题树。

复用 review_study/profile.py 已经实测过的标题判定（编号优先 + 字号分带 + 去页眉页脚/图注/
作者署名），本脚本只做三件事：
  1. 把 10 篇旧样本（review_study/corpus.json）与 20 篇新样本（综述样本 review ledger）合成清单；
  2. 逐篇抽 L1–L4，统计每级条数与编号风格，检查「可疑」（L4 暴涨、L1 里混进作者/页眉）；
  3. 生成人读 digest（review_digests.txt + outlines_v2/*.txt），供人工归纳与盲评复核。

用法：python review_study/heading_scan.py
"""

import json
import os
import re
import sys

import fitz  # PyMuPDF

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, ROOT)

import profile  # noqa: E402

LEDGER = os.path.join(ROOT, "litreview_out", "review", "review_ledger.json")
OLD = os.path.join(HERE, "corpus.json")
OUT = HERE
VID = os.path.join(OUT, "outlines_v2")
SECTIONS = ("introduction", "background", "method", "result", "discussion", "conclusion",
            "challenge", "future", "limitation", "gap", "taxonomy", "framework")


def cjk_ratio(path, pages=3):
    doc = fitz.open(path)
    txt = "".join(doc[i].get_text("text") for i in range(min(pages, doc.page_count)))
    doc.close()
    if not txt:
        return 0.0
    return sum(1 for ch in txt if "\u4e00" <= ch <= "\u9fff") / float(len(txt))


def manifest():
    items, seen = [], set()
    if os.path.isfile(OLD):
        for x in json.load(open(OLD, encoding="utf-8")):
            p = x.get("path") or x.get("cache_path")
            if p and os.path.isfile(p) and p not in seen:
                seen.add(p)
                items.append({"title": x.get("title"), "year": x.get("year"),
                              "venue": x.get("journal") or x.get("host") or "",
                              "path": p, "source": "review_study"})
    if os.path.isfile(LEDGER):
        d = json.load(open(LEDGER, encoding="utf-8"))
        for r in d.get("records") or []:
            p = r.get("path")
            if r.get("verdict") == "ok" and p and os.path.isfile(p) and p not in seen:
                seen.add(p)
                items.append({"title": r.get("title"), "year": r.get("year"),
                              "venue": r.get("host") or "", "path": p, "source": "综述样本"})
    return items


PAGE_NUM = re.compile(r"^\s*\d{1,3}\s*/\s*\d{1,3}\s*$|^\s*\d{1,3}\s*$|^\s*[ivxlcdm]{1,5}\s*$", re.I)


def fallback_heads(rows, base, zh):
    """编号/大写标题都抓不到时的兜底：只认「比正文略大的短行」，按字号分带定级。

    这些 PDF 的标题只比正文大半磅（实测 9.8→10.3），profile 的规则会全部漏掉；
    兜底规则刻意保守：字号≥正文+0.45pt、≤60 字、首字符大写/汉字、不以句号收尾、
    不是图注/单位/作者行。
    """
    cands = []
    for r in rows:
        t = r["text"].strip()
        if not (3 <= len(t) <= 60):
            continue
        if r["size"] < base + 0.45:
            continue
        if profile.BAD.search(t) or profile.is_affiliation(t) or profile.CAPTION.match(t):
            continue
        if re.search(r"[。.;；]\s*$", t) and len(t) > 40:
            continue
        if PAGE_NUM.match(t) or re.search(r"\d\s*,[\d\s,\*]*$", t):
            continue
        if not (t[0].isupper() or "\u4e00" <= t[0] <= "\u9fff"):
            continue
        if zh and not any("\u4e00" <= ch <= "\u9fff" for ch in t):
            continue
        cands.append((round(r["size"], 1), t, r["page"]))
    bands = sorted({c[0] for c in cands}, reverse=True)
    out, seen = [], set()
    for size, t, page in cands:
        k = re.sub(r"\s+", "", t)
        if k in seen:
            continue
        seen.add(k)
        out.append({"page": page, "text": t, "level": min(4, bands.index(size) + 1), "num": ""})
    out.sort(key=lambda h: (h["page"], h["level"]))
    return out


def scan(path):
    rows, base, _ = profile.scan_layout(path)
    side = "zh" if cjk_ratio(path) >= 0.30 else "en"
    heads = profile.extract_headings(rows, base, side=side)
    heads = [h for h in heads if not PAGE_NUM.match(h["text"]) and len(h["text"]) >= 3]
    if sum(1 for h in heads if h["level"] == 1) < 2:
        heads = fallback_heads(rows, base, side == "zh") or heads
    counts = {i: sum(1 for h in heads if h["level"] == i) for i in range(1, 5)}
    return {"pages": fitz.open(path).page_count, "body_size": base, "zh": side == "zh",
            "counts": counts, "headings": heads}


def suspect(m, s):
    """抽得可疑的样本：L1 太多、L4 暴涨、L1 里混进页眉/作者。"""
    l1 = [h["text"] for h in s["headings"] if h["level"] == 1]
    why = []
    if s["counts"][4] > 80:
        why.append("L4>80")
    if s["counts"][1] > 30:
        why.append("L1>30")
    if any(re.search(r"(Journal|学报|大学|学院)|^\s*\d+\s*$", t) and len(t) < 60 for t in l1):
        why.append("L1混页眉")
    return why


def digest(i, m, s):
    L = ["# [%02d] %s" % (i, m["title"]),
         "    venue=%s | year=%s | pages=%s | body=%spt | 中文=%s | 来源=%s" % (
             (m["venue"] or "")[:60], m.get("year"), s["pages"], s["body_size"],
             "是" if s["zh"] else "否", m["source"]),
         "    counts L1=%d L2=%d L3=%d L4=%d" % tuple(s["counts"][k] for k in (1, 2, 3, 4))]
    for lv in (1, 2, 3, 4):
        hs = [h for h in s["headings"] if h["level"] == lv]
        if not hs:
            continue
        cap = {1: 40, 2: 16, 3: 12, 4: 8}[lv]
        L.append("    L%d(%d): %s" % (lv, len(hs), " | ".join(h["text"][:64] for h in hs[:cap])))
    blob = " ".join(h["text"].lower() for h in s["headings"])
    hit = [k for k in SECTIONS if k in blob]
    L.append("    section-words: %s" % (",".join(hit) or "—"))
    return "\n".join(L)


def run():
    items = manifest()
    os.makedirs(VID, exist_ok=True)
    trees, digests, bad = [], [], []
    for i, m in enumerate(items, 1):
        try:
            s = scan(m["path"])
        except Exception as e:
            bad.append((m["title"], "scan error %s" % type(e).__name__))
            continue
        why = suspect(m, s)
        if why:
            bad.append((m["title"], ",".join(why)))
        if s["counts"][1] < 2:
            bad.append((m["title"], "L1<2"))
            continue
        trees.append(dict(m, **s, suspect=why))
        d = digest(i, m, s)
        digests.append(d)
        slug = re.sub(r"[^0-9A-Za-z\u4e00-\u9fff]+", "-", (m["title"] or "")[:40]).strip("-")
        open(os.path.join(VID, "%02d-%s.txt" % (i, slug)), "w", encoding="utf-8").write(d + "\n")
    json.dump(trees, open(os.path.join(OUT, "heading_trees.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    open(os.path.join(OUT, "review_digests.txt"), "w", encoding="utf-8").write(
        "\n\n".join(digests) + "\n")
    print("samples", len(trees), "| excluded", len(bad))
    for t, w in bad:
        print("  EXCL", (t or "")[:60], "|", w)
    print("L1", sum(t["counts"][1] for t in trees), "L2", sum(t["counts"][2] for t in trees),
          "L3", sum(t["counts"][3] for t in trees), "L4", sum(t["counts"][4] for t in trees))


if __name__ == "__main__":
    run()
