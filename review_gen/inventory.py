"""盘点本机缓存：按学科统计「已通过四重校验」的全文篇数，挑出能撑起一篇综述的领域。

只读本机文件（litreview_cache/），不联网。判据与 litreview/fetch.inspect_file 同源：
%PDF- 魔数 / %%EOF / 页数>0 / 正文≥400 字。缓存文件名是 URL 的脱敏形式
（fetch._path），所以用同一函数反查，避免"以为在缓存里其实不在"。
"""

import json
import os
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from litreview import config as C   # noqa: E402
from litreview import fetch, gate   # noqa: E402

ROWS = os.path.join(C.OUT, "rows")
HERE = os.path.dirname(os.path.abspath(__file__))
VERDICTS = {}


def verdict_of(path):
    if path in VERDICTS:
        return VERDICTS[path]
    if not os.path.exists(path):
        v, pages, chars = "missing", 0, 0
    else:
        chk = fetch.inspect_file(path)
        v, pages, chars = chk["verdict"], chk["pages"], chk["text_len"]
    VERDICTS[path] = (v, pages, chars)
    return VERDICTS[path]


def main():
    by_cell = defaultdict(list)
    seen = set()
    for fn in sorted(os.listdir(ROWS)):
        if not fn.endswith(".json"):
            continue
        disc, side = fn[:-5].split("__")
        d = json.load(open(os.path.join(ROWS, fn), encoding="utf-8"))
        for w in d.get("rows") or []:
            key = w.get("doi") or w.get("id")
            if not key or key in seen:
                continue
            seen.add(key)
            url = gate.pdf_url(w)
            if not url:
                continue
            p = fetch._path(url)
            v, pages, chars = verdict_of(p)
            if v != "ok":
                continue
            src = ((w.get("primary_location") or {}).get("source") or {})
            by_cell[(disc, side)].append({
                "title": w.get("title") or "", "year": w.get("publication_year") or 0,
                "cited": w.get("cited_by_count") or 0, "journal": src.get("display_name") or "",
                "is_core": bool(src.get("is_core")), "doi": w.get("doi") or "",
                "host": gate.host_of(url), "pages": pages, "chars": chars, "path": p,
                "low_signal": gate.host_of(url) in gate.LOW_SIGNAL_ZH,
            })

    print("%-12s %-3s %-5s %-6s %-7s %s" % ("学科", "侧", "ok篇", "核心刊", "合计页", "样本标题"))
    ranked = sorted(by_cell.items(), key=lambda kv: -len(kv[1]))
    for (disc, side), items in ranked:
        if len(items) < 4:
            continue
        core = sum(1 for x in items if x["is_core"])
        print("%-12s %-3s %-5d %-6d %-7d %s" % (
            disc, side, len(items), core, sum(x["pages"] for x in items),
            items[0]["title"][:40]))
    json.dump({"%s|%s" % k: v for k, v in by_cell.items()},
              open(os.path.join(HERE, "cache_inventory.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("\n合计 %d 个格子、%d 篇已校验全文" % (len(by_cell), sum(len(v) for v in by_cell.values())))


if __name__ == "__main__":
    main()
