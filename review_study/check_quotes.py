"""逐字校验笔记里的引文：每条「引文：」必须在对应 PDF 里真实命中，且页码对得上。

用法：
    python review_study/check_quotes.py review_study/notes_zh.md [more.md ...]

判定口径与 litreview/evidence.py 完全一致（norm → tight → prefix40），
页码用 Doc.locs() 的全部命中页比对——页眉/重复摘要会让同一句出现在多页，
只比第一处会把真引文误判成编造（项目里踩过这个坑）。
"""

import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from litreview import evidence  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))

# 引文用「」包裹；内部可能嵌套中文引号（“数据金字塔”），所以取整行的「…」而不是最短匹配
QUOTE = re.compile(r"引文[:：]\s*「(.*)」")
PAGE = re.compile(r"页[:：]\s*[pP]?\.?\s*(\d+)")
PAPER = re.compile(r"篇[:：]\s*([^｜|）)]+)")
H2 = re.compile(r"^#{2,3}\s+(.+?)\s*$")

# 报告里给每篇起的短标签 → 语料标题（人工登记，避免模糊匹配张冠李戴）
ALIAS = {
    "元分析": "社交媒体使用与错失焦虑的关系",
    "具身": "具身智能前沿展望",
    "PEFT": "面向遥感图像解译的参数高效微调",
    "荧光探针": "单胺氧化酶荧光探针研究进展",
    "长余辉": "纳米长余辉发光材料",
    "RS-SUHI": "Satellite Remote Sensing of Surface Urban Heat Islands",
    "GutMicro": "Systematic Review of Gut Microbiota and Major Depression",
    "Antibio": "Antibiotic Resistance in Bacteria",
    "LLM-Agent": "Large Language Model Agent: A Survey",
    "SciRep-meta": "A systematic review and meta-analysis of acceptance-",
}


def _load_alias():
    """默认用内置别名表；REVIEW_ALIAS 指向的 json 会合并进来（用于换语料时复用同一校验器）。"""
    al = dict(ALIAS)
    p = os.environ.get("REVIEW_ALIAS")
    if p and os.path.exists(p):
        al.update(json.load(open(p, encoding="utf-8")))
    return al


ALIAS = _load_alias()


def docs():
    p = os.environ.get("REVIEW_CORPUS") or os.path.join(HERE, "corpus.json")
    corpus = json.load(open(p, encoding="utf-8"))
    out = {}
    for rec in corpus:
        d = evidence.load_pdf(rec["path"])
        out[rec["title"]] = d
    return out


def match_doc(title_line, cache):
    """按短标签→标题别名表归属；别名未登记时退回标题字符重合度。"""
    t = title_line.strip()
    for tag, frag in ALIAS.items():
        if t.startswith(tag) or tag == t:
            hit = next((k for k in cache if frag in k), None)
            if hit:
                return hit
    best, score = None, 0.0
    for k in cache:
        if len(t) >= 4 and t in k:
            return k
        s = len(set(t) & set(k)) / max(1, len(k))
        if s > score:
            best, score = k, s
    return best if score > 0.5 else None


def main(paths):
    cache = docs()
    total = ok = 0
    fails = []
    for path in paths:
        cur = None
        lines = [x.rstrip("\n") for x in open(path, encoding="utf-8")]
        for i, line in enumerate(lines):
            m = H2.match(line)
            if m:
                t = match_doc(m.group(1), cache)
                if t:
                    cur = t
                continue
            q = QUOTE.search(line)
            if not q:
                continue
            quote = q.group(1).strip()
            pm = PAGE.search(line)
            if not pm and i + 1 < len(lines):      # 模板允许「页：pN」单独成行
                pm = PAGE.search(lines[i + 1])
            page = int(pm.group(1)) if pm else 0
            tag = PAPER.search(line)
            if not tag:                            # 也允许「篇：TAG」单独成行
                for k in (1, 2):
                    if i + k < len(lines):
                        tag = PAPER.search(lines[i + k])
                        if tag:
                            break
            owner = cur
            if tag:
                t = match_doc(tag.group(1).strip(), cache)
                if t:
                    owner = t
            total += 1
            if owner is None:
                fails.append((path, quote[:40], "无法归属到任一篇"))
                continue
            d = cache[owner]
            locs, how = d.locs(quote)
            if not locs:
                fails.append((path, quote[:50], "全文未命中"))
            elif page and page not in locs:
                fails.append((path, quote[:50], "页码不符：声称 p%d，实际命中 %s" % (page, locs[:5])))
            else:
                ok += 1
    print("引文校验：%d/%d 通过" % (ok, total))
    for p, q, why in fails:
        print("  FAIL %s | %s | %s" % (os.path.basename(p), q, why))
    return 0 if ok == total else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:] or [os.path.join(HERE, "notes_zh.md"),
                                   os.path.join(HERE, "notes_en.md")]))
