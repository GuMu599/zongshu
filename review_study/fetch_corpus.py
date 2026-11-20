"""固定 10 篇综述语料，并对每篇重跑四重校验（与 litreview/fetch.py 同一判定实现）。

本会话 shell 出网被策略代理全量拒绝，故只在 litreview_cache/ 已实测落盘的完整文件里取；
每篇都重新打开文件复校（%PDF- / %%EOF / 页数 / 正文字数），不采信历史 verdict。
数字（被引、年份、期刊）一律从 rows/ 切片复算，不手抄。
"""

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from litreview import fetch   # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))

PICKS = [
    # (学科, 侧, 标题片段)
    ("心理学", "zh", "社交媒体使用与错失焦虑的关系"),
    ("计算机-AI", "zh", "具身智能前沿展望"),
    ("测绘遥感", "zh", "面向遥感图像解译的参数高效微调"),
    ("化学", "zh", "单胺氧化酶荧光探针研究进展"),
    ("药学", "zh", "纳米长余辉发光材料"),
    ("地理学", "en", "Satellite Remote Sensing of Surface Urban Heat Islands"),
    ("生物医学", "en", "Systematic Review of Gut Microbiota and Major Depression"),
    ("畜牧兽医", "en", "Antibiotic Resistance in Bacteria"),
    ("计算机-AI", "en", "Large Language Model Agent: A Survey on Methodology"),
    ("心理学", "en", "acceptance- and mindfulness-based"),
]


def main():
    cands = json.load(open(os.path.join(HERE, "candidates.json"), encoding="utf-8"))
    out, missing = [], []
    for disc, side, frag in PICKS:
        pool = [c for c in cands if c["discipline"] == disc and c["side"] == side
                and frag in (c["title"] or "")]
        pool.sort(key=lambda x: -x["cited"])
        hit = pool[0] if pool else None
        if not hit:
            missing.append((disc, side, frag))
            continue
        rec = dict(hit)
        chk = fetch.inspect_file(rec["cache_path"])
        rec.update({
            "path": rec["cache_path"],
            "verdict": chk["verdict"], "recheck": chk["verdict"],
            "pages": chk["pages"], "text_len": chk["text_len"], "bytes": chk["bytes"],
            "magic": chk["is_pdf"], "eof": chk["complete"],
        })
        out.append(rec)
        print("%-10s %-3s %-6s pages=%-4d chars=%-7d cites=%-5d %s | %s" % (
            rec["discipline"], rec["side"], chk["verdict"], chk["pages"], chk["text_len"],
            rec["cited"], rec["journal"][:34], rec["title"][:44]))

    json.dump(out, open(os.path.join(HERE, "corpus.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    bad = [r for r in out if r["recheck"] != "ok"]
    print("\n取到 %d/10；四重校验 ok=%d；不合格=%s；未匹配=%s" % (
        len(out), len(out) - len(bad), [r["title"][:30] for r in bad] or "无",
        missing or "无"))


if __name__ == "__main__":
    main()
