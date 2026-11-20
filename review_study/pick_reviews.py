"""从 litreview 已落盘的检索切片里挑「优质综述」候选，并标出全文是否已在缓存中。

选择口径（都可回溯）：
1. 标题必须带综述信号（en: review/survey/meta-analysis/systematic/advances...；
   zh: 综述/述评/研究进展/元分析/文献计量...）——只用标题，不猜摘要；
2. 主机必须在闸门白名单侧：LOW_SIGNAL_ZH 与 EXPECT_HTML/BLOCKED 一律剔除
   （闸门口径见 litreview/gate.py，实测结论来自 2026-11-19 的 120 条下载）；
3. 期刊 is_core=True 加权（OpenAlex 的核心收录标记）；
4. 被引数是质量代理，但中文侧零被引占 40-88%，所以照抄 gate.py 的零被引降级口径；
5. 全文优先用缓存（零网络），缓存缺失才需要现下载。

产物：review_study/candidates.json（含每条的全部判据，便于复算）
"""

import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from litreview import config as C          # noqa: E402
from litreview import fetch, gate           # noqa: E402

ROWS = os.path.join(C.OUT, "rows")
HERE = os.path.dirname(os.path.abspath(__file__))

# 综述信号：英文按词边界，中文按子串（中文没有词边界可用）
EN_REV = re.compile(
    r"\b(review|survey|meta[- ]analys[ie]s|systematic|scoping|umbrella|"
    r"state[- ]of[- ]the[- ]art|advances|progress|overview|perspective|"
    r"current status|research trends|bibliometric)\b", re.I)
ZH_REV = ("综述", "述评", "研究进展", "进展", "元分析", "研究现状", "现状与", "展望",
          "文献计量", "可视化分析", "回顾与", "系统评价", "研究趋势")


def review_signal(title, side):
    if side == "zh":
        return [k for k in ZH_REV if k in (title or "")]
    m = EN_REV.findall(title or "")
    return sorted({x.lower() for x in m})


def load_cells():
    out = []
    for fn in sorted(os.listdir(ROWS)):
        if not fn.endswith(".json"):
            continue
        d = json.load(open(os.path.join(ROWS, fn), encoding="utf-8"))
        disc, side = fn[:-5].split("__")
        out.append((disc, side, d.get("meta") or {}, d.get("rows") or []))
        yield disc, side, d.get("meta") or {}, d.get("rows") or []


def cache_state(url):
    """复用 fetch._path，保证与管线同一套缓存命名。"""
    if not url:
        return "", "", False, 0, 0
    p = fetch._path(url)
    if not os.path.exists(p):
        return p, "", False, 0, 0
    chk = fetch.inspect_file(p)
    return p, chk["verdict"], True, chk.get("pages") or 0, chk.get("text_len") or 0


def score(w, sig, host, cached, cites, is_core, low_signal, zero):
    # 标题信号越明确越前；被引数按 log 压缩，避免一篇万引综述压掉全部学科多样性
    import math
    s = 0.0
    s += 3.0 if any(k in ("systematic", "meta-analysis", "meta analysis") for k in sig) else 0.0
    s += 2.0 if any(k in ("综述", "review", "survey") for k in sig) else 0.0
    s += 1.0 * min(len(sig), 2)
    s += math.log1p(cites) / 3.0
    s += 0.8 if is_core else 0.0
    s += 0.6 if cached else 0.0
    s -= 2.0 if low_signal else 0.0
    s -= 1.5 if zero else 0.0
    return round(s, 3)


def main():
    cands = []
    for disc, side, meta, rows in load_cells():
        for w in rows:
            title = w.get("title") or ""
            sig = review_signal(title, side)
            if not sig:
                continue
            host = gate.host_of(gate.pdf_url(w))
            if not host:
                continue
            if any(k in host for k in gate.BLOCKED):
                continue
            if host in gate.LOW_SIGNAL_ZH or host in gate.EXPECT_HTML:
                continue
            src = ((w.get("primary_location") or {}).get("source") or {})
            is_core = bool(src.get("is_core"))
            cites = w.get("cited_by_count") or 0
            year = w.get("publication_year") or 0
            zero = cites == 0 and year and year < 2024
            url = gate.pdf_url(w)
            p, verdict, cached, pages, chars = cache_state(url)
            cands.append({
                "discipline": disc, "side": side, "title": title,
                "year": year, "cited": cites, "type": w.get("type"),
                "host": host, "journal": src.get("display_name") or "",
                "is_core": is_core, "doi": w.get("doi") or "",
                "url": url, "cache_path": p, "cache_verdict": verdict,
                "cached": cached, "pages": pages, "text_len": chars,
                "signal": sig, "zero_cited": zero,
                "score": score(w, sig, host, cached, cites, is_core, False, zero),
            })
    cands.sort(key=lambda x: (-x["score"]))
    json.dump(cands, open(os.path.join(HERE, "candidates.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("候选总数 %d；其中全文已在缓存 %d" % (len(cands), sum(1 for c in cands if c["cached"])))
    hdr = ("%-12s %-3s %-52s %5s %6s %-32s %-7s %-9s %s" %
           ("学科", "侧", "标题(截断)", "年份", "被引", "主机", "刊核", "缓存", "得分"))
    print(hdr)
    seen = set()
    for c in cands:
        k = (c["discipline"], c["side"])
        if k in seen:
            continue
        seen.add(k)
        t = c["title"][:50]
        print("%-12s %-3s %-52s %5d %6d %-32s %-7s %-9s %.2f" % (
            c["discipline"][:12], c["side"], t, c["year"], c["cited"],
            c["host"][:32], "Y" if c["is_core"] else "-",
            (c["cache_verdict"] or "-"), c["score"]))


if __name__ == "__main__":
    main()
