"""发布闸的自证：引文一致性在「严格口径」下必须过原始语料，且必须拦下七种变异。

为什么要有这个文件：litreview/evidence.py 的 Doc.locs() 在 norm/tight 两级都落空后还有
第三级 prefix40（引文前 40 字定位，尾字符不参与匹配）。用它当发布闸，"尾部被改过"的引文会
被放行——实测全量末字符变异只拦 13/170，单条末字符变异拦 0/1。严格口径的唯一实现是
`litreview.evidence.strict_hits()`，由 `litreview.verify.audit(..., strict=True)` 调用；
本文件不自带判据，只负责把变异喂进**被调用的那条链路**并断言结论。

两条截断规则分开测（第六轮复评指出 v6 之前它们混成一条，全文级引文可以"砍尾 + 加省略号"绕过）：
  * 摘要档：选句层会把超长摘要截到 200 字符并以 … 结尾，故允许「去掉省略号后的整段仍是原文子串」；
  * 全文档：整串比对，**没有省略号通道**——所以"对一条全文级引文砍尾再加 …"必须被判 span_not_found。

退出码：0 = 全部判据达标；1 = 有判据不达标（闸门失效）；3 = 输入缺失（换机重跑时最常见）。

用法（仓库根）：
  PYTHONIOENCODING=utf-8 PYTHONPATH=. python review_study/evidence_gate_selftest.py
反例跑（证明本自测真的会打红）：同一命令前加 `LR_GATE=loose` —— 退回「prefix40 也算命中」的
默认口径，末字符两条判据与截断/砍尾两条必须变红、退出码 1；若 loose 也全绿，说明变异集没生效，
本文件自身失效。
"""

import collections
import json
import os
import sys

from litreview import evidence, verify

LEDGER = os.environ.get("LR_LEDGER", "litreview_out/review-主题-肠道菌群抑郁/review_ledger.json")
DISC = os.environ.get("LR_DISC", "主题")
SIDE = os.environ.get("LR_SIDE", "肠道菌群抑郁")
GATE = os.environ.get("LR_GATE", "strict")


def load():
    led = json.load(open(LEDGER, encoding="utf-8"))
    corpus = verify.corpus_from_row({"disc": DISC, "side": SIDE, "samples": led["records"]})
    claims = [verify.Claim(c["text"], c["source"], c.get("need", "conclusion"), c.get("quote", ""),
                           c.get("page") or 0) for c in led["claims"]]
    return corpus, claims


def clean_count(corpus, claims):
    rep = verify.audit(claims, corpus, strict=(GATE == "strict"))
    return rep.clean, collections.Counter(f.kind for f in rep.findings)


def tail(quote):
    """改正文最后一个字符，保留末尾省略号标记——否则变异顺手毁掉标记，
    截断通道会因"这不是截断引文"而假装的拦下了变异（v5 前就犯过这个错）。"""
    q = quote.rstrip()
    mark = "…" if q.endswith("…") else ("..." if q.endswith("...") else "")
    body = q[:-len(mark)] if mark else q
    return body[:-1] + "§" + mark


def chop(quote, k=18):
    """把一条**不带省略号**的全文级引文砍掉尾部 k 个字符再补上 `…`：
    这是在假装"它只是被选句层截断了"。严格口径下全文档没有省略号通道，必须判不过。"""
    return quote.rstrip()[:-k] + "…"


def mutated(claims, pos=None, idx=None, page_delta=0):
    out = []
    for i, c in enumerate(claims):
        q = c.quote
        if q and pos and (idx is None or i == idx):
            if pos == "head":
                q = "§" + q[1:]
            elif pos == "chop":
                q = chop(q)
            else:
                q = tail(q)
        out.append(verify.Claim(c.text, c.source, c.need, q, (c.page or 0) + page_delta))
    return out


def main():
    if not os.path.isfile(LEDGER):
        print("输入缺失：找不到账本 %s（账本不进 git，换机重跑请先跑 review）" % LEDGER)
        return 3
    corpus, claims = load()
    n = len(claims)
    trunc = [c for c in claims if evidence.truncated(c.quote)]
    ft = [c for c in claims if c.quote and not evidence.truncated(c.quote)
          and len(c.quote) > 40 and (corpus.get(c.source) or {}).get("tier") == "fulltext"]
    ft_marked = [c for c in claims if evidence.truncated(c.quote)
                 and (corpus.get(c.source) or {}).get("tier") == "fulltext"]

    base, _ = clean_count(corpus, claims)
    cols = [("原始语料通过", base, n),
            ("末字符变异(保留省略号)全量拦下", n - clean_count(corpus, mutated(claims, "tail"))[0], n),
            ("末字符变异单条拦下", n - clean_count(corpus, mutated(claims, "tail", 0))[0], 1),
            ("截断引文末字符变异拦下", len(trunc) - clean_count(corpus, [mutated([c], "tail")[0] for c in trunc])[0], len(trunc)),
            ("首字符变异单条拦下", n - clean_count(corpus, mutated(claims, "head", 0))[0], 1),
            ("页码+3全量拦下", n - clean_count(corpus, mutated(claims, page_delta=3))[0], n),
            ("全文级引文砍尾补省略号拦下", len(ft) - clean_count(corpus, [mutated([c], "chop")[0] for c in ft])[0], len(ft))]

    print("账本 %s" % LEDGER)
    print("闸门口径 %s　变异集合 %d 条（其中摘要档截断引文 %d 条、全文级可砍尾引文 %d 条）"
          % (GATE, n, len(trunc), len(ft)))
    for name, got, want in cols:
        print("  %-32s = %d/%d" % (name, got, want))
    print("  %-32s = %d 条（必须为 0，否则全文档也在用省略号通道）" % ("不变量：全文档却带省略号的引文", len(ft_marked)))

    bad = [name for name, got, want in cols if want and got != want]
    if ft_marked:
        bad.append("全文档引文不应带省略号标记")
    if bad:
        print("闸门失效：" + "、".join(bad))
        return 1
    print("PASS：严格闸在真语料上零误伤，七种变异集全部按预期拦下，且省略号通道只对摘要档开放。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
