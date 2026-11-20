"""锁定「钙钛矿太阳能电池稳定性」10 篇本机语料，并重跑四重校验。

选题理由（可复算）：材料|en 与 材料|zh 两个格子合计 14 篇已校验全文（review_gen/inventory.json），
是"同领域可凑满 10 篇且期刊层级够硬"的唯一簇：含 Nature Energy ×2、Nature Communications、
Advanced Energy Materials，中文侧有发光学报 ×2 与科学通报。

选篇判据（写进综述的方法章）：
1. 主题必须是 PSC 的稳定性（机理/策略/表征/量化四类至少占一类）；
2. 同行评议优先，预印本只在它能填补关键机理争议时纳入，并在正文标注证据层级；
3. 中英各半（6:4），覆盖"界面—力学—晶界/相分离—封装—表征—数据驱动"六条线索；
4. 每篇正文 ≥ 1.8 万字（页级文本），保证能抽出条件与量化指标，而不是只有摘要。

本文件只读本机缓存，不联网。
"""

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from litreview import fetch   # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
INV = os.path.join(HERE, "cache_inventory.json")

# (短标签, 学科格子, 标题片段)  —— 短标签用于引文校验时归属篇目
PICKS = [
    ("NE2018", "材料|en", "Tailored interfaces of unencapsulated perovskite solar cells"),
    ("AEM2018", "材料|en", "Engineering Stress in Perovskite Solar Cells to Improve Stability"),
    ("NatComm2022", "材料|en", "Big data driven perovskite solar cell stability analysis"),
    ("NE2026", "材料|en", "Photoswitchable isomers to improve grain boundary resilience"),
    ("Energies2023", "材料|en", "Impedance Spectroscopy Analysis of Perovskite Solar Cell Stability"),
    ("arXiv2025", "材料|en", "Separation of Hoke and Schottky effects"),
    ("ALD-SnOx", "材料|zh", "通过氧源调控原子层沉积的SnOx层"),
    ("埋底界面", "材料|zh", "埋底界面修饰实现高效稳定钙钛矿太阳能电池"),
    ("正丁醇", "材料|zh", "正丁醇添加剂制备"),
    ("柔性力学", "材料|zh", "Strategy of improving mechanical stability of flexible"),
]

TIER = {  # 证据层级：正文与表格都要标，预印本不能和 Nature 子刊混为一谈
    "NE2018": "同行评议（Nature Energy）",
    "AEM2018": "同行评议（Adv. Energy Mater.）",
    "NatComm2022": "同行评议（Nature Communications）",
    "NE2026": "同行评议（Nature Energy）",
    "Energies2023": "同行评议（Energies）",
    "arXiv2025": "预印本（arXiv，未经同行评议）",
    "ALD-SnOx": "中文核心（发光学报）",
    "埋底界面": "中文核心（发光学报）",
    "正丁醇": "中文核心（科学通报）",
    "柔性力学": "中文核心（光学精密工程）",
}


def main():
    inv = json.load(open(INV, encoding="utf-8"))
    corpus, missing = [], []
    for tag, cell, frag in PICKS:
        pool = [x for x in inv.get(cell, []) if frag in x["title"]]
        if not pool:
            missing.append((tag, cell, frag))
            continue
        x = dict(pool[0])
        chk = fetch.inspect_file(x["path"])
        rec = {
            "tag": tag, "title": x["title"], "journal": x["journal"], "year": x["year"],
            "cited": x["cited"], "doi": x["doi"], "host": x["host"],
            "is_core": x["is_core"], "tier": TIER[tag], "path": x["path"],
            "verdict": chk["verdict"], "pages": chk["pages"], "chars": chk["text_len"],
            "bytes": chk["bytes"], "magic": chk["is_pdf"], "eof": chk["complete"],
        }
        corpus.append(rec)
        print("%-12s %-5s p%-3d %7dch 被引%-5d %-28s %s" % (
            tag, chk["verdict"], chk["pages"], chk["text_len"], x["cited"],
            x["journal"][:28], x["title"][:46]))

    # 引文校验用的语料与别名表：check_quotes.py 通过 REVIEW_CORPUS / REVIEW_ALIAS 读取
    json.dump(corpus, open(os.path.join(HERE, "corpus_psc.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    json.dump({r["tag"]: r["title"] for r in corpus},
              open(os.path.join(HERE, "aliases.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)

    bad = [r["tag"] for r in corpus if r["verdict"] != "ok"]
    print("\n取到 %d/10；四重校验 ok=%d；不合格=%s；未匹配=%s" % (
        len(corpus), len(corpus) - len(bad), bad or "无", missing or "无"))


if __name__ == "__main__":
    main()
