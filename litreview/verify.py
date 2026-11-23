"""引文一致性校验器：成稿里每一句话必须能回溯到已核验的原文，否则报出来。

论点分级（need）决定它对证据的要求：
  detail      具体数值/方法/样本量 —— 必须有全文级可定位片段
  conclusion  结论性转述        —— 摘要档即可
  reference   只进参考文献列表   —— 元数据档即可

两条容易被忽略的硬规则：
  * 页码定位只允许出现在全文档 —— 摘要档给出"第 12 页"本身就是造假信号；
  * 摘要档的片段拿去和摘要正文比，比中了才算可核验，不能因为"反正没全文"就放过。
宁可多报也不能漏报真编造，但归一化匹配要保守：排版差异不算造假。
"""

import re
from dataclasses import dataclass, field

from . import evidence
from .evidence import Doc

KINDS = (
    "unknown_source",        # 引用了检索结果里不存在的文献
    "cited_undownloaded",    # 声称有原文，但该条目从未成功下载
    "truncated_as_fulltext", # 把 partial/blocked/scanned 当全文，或给非全文文档编页码
    "metadata_in_body",      # 只有元数据的条目被写进正文
    "abstract_tier_detail",  # 只有摘要的条目被用来支撑细节
    "no_quote_for_detail",   # 细节论点没给可核验片段
    "span_not_found",        # 声称的原文片段在全文/摘要里找不到
    "page_mismatch",         # 片段存在但页码不符
    "unverifiable_quote",    # 摘要档却没存摘要，片段无法核验
)
NEEDS = ("detail", "conclusion", "reference")
FULLTEXT_OK = "ok"


@dataclass
class Claim:
    text: str
    source: str
    need: str = "conclusion"
    quote: str = ""
    page: int = 0


@dataclass
class Finding:
    kind: str
    claim: str
    source: str
    detail: str
    severity: str = "error"


@dataclass
class AuditReport:
    findings: list = field(default_factory=list)
    total: int = 0
    clean: int = 0

    def by_kind(self):
        out = {}
        for f in self.findings:
            out[f.kind] = out.get(f.kind, 0) + 1
        return out

    def to_dict(self):
        return {
            "claims_total": self.total,
            "claims_clean": self.clean,
            "clean_rate_pct": round(100.0 * self.clean / self.total, 1) if self.total else 0.0,
            "by_kind": self.by_kind(),
            "findings": [{"kind": f.kind, "source": f.source, "claim": f.claim[:80],
                          "detail": f.detail} for f in self.findings],
        }


def _n_pages(entry):
    if entry.get("doc") is not None:
        return entry["doc"].n_pages
    return int(entry.get("n_pages") or 0)


def audit_claim(claim, entry, strict=False):
    """strict=True 是发布闸口径：命中判定全部走 `evidence.strict_hits`，
    摘要档认整串（norm/tight）或"去省略号后整段仍是原文子串"，
    全文档**只认整串**（省略号通道按档位关闭），两边都不再接受 prefix40 兜底。"""
    out = []
    if entry is None:
        return [Finding("unknown_source", claim.text, claim.source,
                        "引用 id 不在本次检索结果内，无法核验")]
    tier = entry.get("tier") or "metadata"
    verdict = entry.get("verdict") or ""
    doc = entry.get("doc")

    if claim.need not in NEEDS:
        out.append(Finding("no_quote_for_detail", claim.text, claim.source,
                           "未知证据要求 %s，按最严格档处理" % claim.need))

    if tier == "metadata":
        if claim.need == "reference" and not claim.quote and not claim.page:
            return out
        out.append(Finding("metadata_in_body", claim.text, claim.source,
                           "该条目只有元数据（无摘要无全文），不得作为正文依据"))
        return out

    if claim.need == "detail" and tier != "fulltext":
        out.append(Finding("abstract_tier_detail", claim.text, claim.source,
                           "仅摘要档却支撑了细节论点"))
    if claim.need == "detail" and not claim.quote:
        out.append(Finding("no_quote_for_detail", claim.text, claim.source,
                           "细节论点缺少可核验原文片段"))
    if claim.page and tier != "fulltext":
        out.append(Finding("truncated_as_fulltext", claim.text, claim.source,
                           "非全文文档（tier=%s verdict=%s）不允许页码定位" % (tier, verdict or "未下载")))

    if claim.quote:
        if tier == "abstract":
            ad = entry.get("abs_doc")
            if ad is None:
                out.append(Finding("unverifiable_quote", claim.text, claim.source,
                                   "摘要档却没留摘要文本，片段无从比对"))
                return out
            if strict:
                pages, how = evidence.strict_hits(claim.quote, ad)
                if not pages:
                    out.append(Finding("span_not_found", claim.text, claim.source,
                                       "严格口径：摘要片段既非整串命中（norm/tight），"
                                       "也不满足截断通道（尾部不可核验），不得上发布闸（命中方式 %s）" % how))
                return out
            page, _ = ad.find(claim.quote)
            if not page:
                out.append(Finding("span_not_found", claim.text, claim.source,
                                   "摘要文本中找不到该片段（摘要级引用也必须逐字对得上）"))
            return out
        if not verdict:
            out.append(Finding("cited_undownloaded", claim.text, claim.source,
                               "给了原文片段，但该条目未进入下载流程"))
            return out
        if verdict != FULLTEXT_OK:
            out.append(Finding("truncated_as_fulltext", claim.text, claim.source,
                               "全文状态为 %s（非完整可解析），不得按全文引用" % verdict))
            return out
        if doc is None:
            out.append(Finding("cited_undownloaded", claim.text, claim.source,
                               "全文未装载（缓存缺失）"))
            return out
        if strict:
            # 全文档**不开**省略号通道：截断只发生在摘要档选句，
            # 否则"砍掉全文引文的尾巴再加个 …"就能绕过整串比对。
            hits, how = evidence.strict_hits(claim.quote, doc, allow_trunc=False)
        else:
            hits, how = doc.locs(claim.quote)
        if not hits:
            out.append(Finding("span_not_found", claim.text, claim.source,
                               "归一化后全文中找不到该片段"))
        elif claim.page and claim.page not in hits:
            # 用"全部命中页"而不是"第一个命中页"：页眉、重复摘要会让同一行出现在多页，
            # 声称页在其中就不算错位；真错位仍然照抓。
            out.append(Finding("page_mismatch", claim.text, claim.source,
                               "片段实际出现在第 %s 页（命中方式 %s），声称第 %d 页"
                               % (hits[:5], how, claim.page)))
        elif claim.page > _n_pages(entry):
            out.append(Finding("page_mismatch", claim.text, claim.source, "页码超出全文页数"))
    return out


def audit(claims, corpus, strict=False):
    rep = AuditReport(total=len(claims))
    for c in claims:
        fs = audit_claim(c, corpus.get(c.source), strict=strict)
        rep.findings.extend(fs)
        if not fs:
            rep.clean += 1
    return rep


def corpus_from_row(row, load_docs=True):
    """把一科一侧的实测样本变成校验器可用的语料库（档位由实测决定，不由作者决定）。"""
    cor = {}
    for s in row.get("samples") or []:
        sid = s.get("work")
        if not sid:
            continue
        fulltext = s.get("verdict") == FULLTEXT_OK
        tier = "fulltext" if fulltext else ("abstract" if s.get("has_abstract") else "metadata")
        e = {"tier": tier, "verdict": s.get("verdict") or "", "n_pages": s.get("pages") or 0,
             "doc": None, "abs_doc": None, "title": s.get("title") or "",
             "path": s.get("path") or "", "host": s.get("host")}
        if s.get("abstract"):
            e["abs_doc"] = Doc([s["abstract"]], "abstract", "", e["title"])
        if fulltext and load_docs:
            try:
                e["doc"] = evidence.load(s, e["title"])
            except Exception:
                e["doc"] = None
        cor[sid] = e
    return cor


def sample_quotes(corpus, k=6):
    """从真实全文里逐字取若干句，作为"好引文"基线。

    每篇最多取 3 个不同页、每页取最长的一行：同一页取多句只会重复验证一次索引，
    跨页才检验"页码定位"这件事；行长阈值交给 evidence.body_lines（中文短行也算正文）。
    """
    out = []
    for sid, e in corpus.items():
        d = e.get("doc")
        if d is None or d.n_pages == 0:
            continue
        by_page = {}
        for pg, line in evidence.body_lines(d.pages):
            if pg not in by_page or evidence.line_score(line) > evidence.line_score(by_page[pg]):
                by_page[pg] = line
        for pg in sorted(by_page, key=lambda p: (-evidence.line_score(by_page[p]), p))[:3]:
            out.append((sid, by_page[pg], pg, e["title"]))
            if len(out) >= k:
                return out
    return out


def abstract_snippet(corpus):
    for sid, e in corpus.items():
        if e["tier"] == "abstract" and e.get("abs_doc") is not None:
            t = e["abs_doc"].pages[0]
            if len(t) > 320:
                return sid, t[180:270].strip(), e["title"]
    return None, None, None


def realtest(row, k=6):
    """在真语料上测校验器：真句子必须全放行，注入的坏引文必须全抓住。"""
    cor = corpus_from_row(row)
    good = [Claim("真实片段#%d" % i, sid, "detail", q, pg)
            for i, (sid, q, pg, _) in enumerate(sample_quotes(cor, k), 1)]
    a_sid, a_snip, _ = abstract_snippet(cor)
    if a_snip:
        good.append(Claim("真实摘要片段", a_sid, "conclusion", a_snip, 0))

    ft = [c for c in good if c.page]
    inj = []
    if ft:
        c0 = ft[0]
        e0 = cor[c0.source]
        inj.append((Claim("编造片段", c0.source, "detail",
                          "These experiments conclusively demonstrate a 99.997 percent improvement "
                          "on all twelve datasets simultaneously.", c0.page), "span_not_found"))
        inj.append((Claim("页码错位", c0.source, "detail", c0.quote, c0.page + 1), "page_mismatch"))
        inj.append((Claim("细节论点不给片段", c0.source, "detail"), "no_quote_for_detail"))
        if e0.get("verdict") == FULLTEXT_OK and c0.page <= _n_pages(e0):
            pass
    else:
        inj.append((Claim("编造片段（无全文可比）", "W-none", "detail",
                          "This invented sentence cannot be located anywhere in the corpus at all.", 1),
                   "span_not_found"))
    inj.append((Claim("引用不存在的文献", "https://openalex.org/W0000000000", "conclusion"),
                "unknown_source"))
    fail = next((s for s in row.get("samples") or [] if s.get("verdict") not in (None, "", "ok")
                 and s.get("has_abstract")), None)
    if fail:
        inj.append((Claim("给摘要档编页码", fail["work"], "detail",
                          (fail.get("abstract") or "")[10:100].strip(), 7), "truncated_as_fulltext"))
    fail_nb = next((s for s in row.get("samples") or [] if s.get("verdict") not in (None, "", "ok")
                    and not s.get("has_abstract")), None)
    if fail_nb:
        inj.append((Claim("只有元数据的条目写进正文", fail_nb["work"], "detail"), "metadata_in_body"))
    if a_sid:
        inj.append((Claim("编造摘要片段", a_sid, "conclusion",
                          "This clause is definitely not part of the stored abstract text, "
                          "it is fabricated for testing purposes.", 0), "span_not_found"))
    det = next((s for s in row.get("samples") or []
                if s.get("verdict") == "ok"), None)
    abs_only = next((s for s in row.get("samples") or []
                     if s.get("verdict") != "ok" and s.get("has_abstract")), None)
    if abs_only:
        inj.append((Claim("摘要档支撑细节", abs_only["work"], "detail"), "abstract_tier_detail"))

    claims = good + [c for c, _ in inj]
    rep = audit(claims, cor)
    hit = {}
    for f in rep.findings:
        hit.setdefault(f.claim, set()).add(f.kind)
    missed = [{"claim": c.text, "expected": kind, "got": sorted(hit.get(c.text, []))}
              for c, kind in inj if kind not in hit.get(c.text, set())]
    fp = [f.claim for f in rep.findings if f.claim.startswith(("真实片段#", "真实摘要片段"))]
    return {
        "cell": "%s|%s" % (row.get("disc"), row.get("side")),
        "corpus_docs": len(cor),
        "corpus_fulltext": sum(1 for e in cor.values() if e["tier"] == "fulltext"),
        "corpus_abstract": sum(1 for e in cor.values() if e["tier"] == "abstract"),
        "corpus_metadata": sum(1 for e in cor.values() if e["tier"] == "metadata"),
        "good_claims": len(good),
        "injected": len(inj),
        "injected_detected": len(inj) - len(missed),
        "missed": missed,
        "false_positives": sorted(set(fp)),
        "by_kind": rep.by_kind(),
        "findings_total": len(rep.findings),
    }


def selftest():
    """构造每类坏引文各一条 + 三条好引文，验证检出率与误报。"""
    pages = [
        "Introduction. Large language model agents are commonly evaluated on tool use and planning.",
        "Methods. We ran 5 seeds on HotpotQA and reported an absolute accuracy gain of 12.4 points.",
        "Results. The gain disappears when the retrieval module is replaced with a random baseline.",
        "Discussion. Limitations include the single-locale evaluation and prompt sensitivity.",
    ]
    doc = Doc(pages, "pdf", "", "selftest")
    abs_txt = ("Background. Prior work on mindfulness-based interventions reported mixed effects on "
               "state anxiety. Objective: we synthesise 34 randomised trials published before 2024. "
               "Main results. Pooled Hedges g was -0.41 favouring the intervention arm.")
    abs_doc = Doc([abs_txt], "abstract", "", "abstract-only")
    corpus = {
        "W1": {"tier": "fulltext", "verdict": "ok", "doc": doc, "n_pages": len(pages)},
        "W2": {"tier": "abstract", "verdict": "", "n_pages": 0, "abs_doc": abs_doc},
        "W3": {"tier": "metadata", "verdict": "", "n_pages": 0},
        "W4": {"tier": "fulltext", "verdict": "partial", "n_pages": 0},
        "W5": {"tier": "fulltext", "verdict": "", "n_pages": 0},
        "W6": {"tier": "fulltext", "verdict": "scanned", "n_pages": 0},
        "W7": {"tier": "fulltext", "verdict": "blocked", "n_pages": 0},
        "W8": {"tier": "abstract", "verdict": "not_pdf", "n_pages": 0, "abs_doc": abs_doc},
        "W9": {"tier": "abstract", "verdict": "", "n_pages": 0},
    }
    claims = [
        Claim("综述的样本与设置", "W1", "detail",
              "We ran 5 seeds on HotpotQA and reported an absolute accuracy gain of 12.4 points.", 2),
        Claim("已有工作关注工具使用", "W1", "conclusion",
              "Large language model agents are commonly evaluated on tool use and planning.", 1),
        Claim("摘要级真实引用", "W2", "conclusion",
              "Pooled Hedges g was -0.41 favouring the intervention arm.", 0),
        Claim("细节来自只有摘要的文献", "W2", "detail"),
        Claim("正文引用了仅元数据条目", "W3", "conclusion"),
        Claim("把截断文件当全文", "W4", "detail", "reported an absolute accuracy gain of 12.4", 2),
        Claim("未下载却给了片段", "W5", "detail", "some quote text that cannot exist here", 3),
        Claim("扫描版当全文", "W6", "detail", "no text layer at all in this scanned page", 1),
        Claim("被屏蔽主机当全文", "W7", "detail", "another fabricated span for blocked host", 1),
        Claim("片段是编造的", "W1", "detail",
              "Our method achieves 99.9 percent accuracy on every benchmark ever tested.", 3),
        Claim("摘要片段是编造的", "W8", "conclusion",
              "All 34 trials reported zero effect and no adverse events whatsoever.", 0),
        Claim("摘要档却没存摘要", "W9", "conclusion", "an unverifiable quote without stored abstract", 0),
        Claim("页码写错", "W1", "detail",
              "The gain disappears when the retrieval module is replaced with a random baseline.", 1),
        Claim("给摘要档编页码", "W8", "conclusion",
              "Pooled Hedges g was -0.41 favouring the intervention arm.", 12),
        Claim("细节论点没给片段", "W1", "detail"),
        Claim("引用了不存在的文献", "W9x", "conclusion"),
    ]
    expect = {
        "unknown_source": ["W9x"], "cited_undownloaded": ["W5"],
        "truncated_as_fulltext": ["W4", "W6", "W7", "W8"], "metadata_in_body": ["W3"],
        "abstract_tier_detail": ["W2"], "span_not_found": ["W1", "W8"],
        "page_mismatch": ["W1"], "no_quote_for_detail": ["W1"], "unverifiable_quote": ["W9"],
    }
    GOOD = ("综述的样本与设置", "已有工作关注工具使用", "摘要级真实引用")
    rep = audit(claims, corpus)
    got = {}
    per_claim = {}
    for f in rep.findings:
        got.setdefault(f.kind, set()).add(f.source)
        per_claim.setdefault(f.claim, []).append(f.kind)
    missed = sorted(k for k, srcs in expect.items() if not (got.get(k, set()) & set(srcs)))
    false_pos = sorted(c for c in GOOD if c in per_claim)
    return {
        "kinds_defined": len(KINDS),
        "kinds_exercised": len(got),
        "kinds_unexercised": sorted(set(KINDS) - set(got)),
        "missed": missed,
        "false_positives": false_pos,
        "claims_total": rep.total,
        "claims_clean": rep.clean,
        "findings_total": len(rep.findings),
        "by_kind": rep.by_kind(),
    }
