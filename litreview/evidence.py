"""证据层：把"完整全文"变成"可定位到页的引文"。

校验器只能在这里获得它需要的东西：段落原文 + 页码 + 归一化后的可匹配文本。
归一化必须保守（只压空白、统一大小写、去引号变体），否则校验器会因为排版差异
误判"引文是编造的"，那种假阳性比漏判更毁产品可信度。
"""

import os
import re
import unicodedata

_QUOTES = "“”‘’\"'「」『』"


def norm(s):
    s = unicodedata.normalize("NFKC", s or "").lower()
    s = "".join(" " if ch in _QUOTES else ch for ch in s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def tight(s):
    """去全部空白，用于中文与被换行打断的英文长句。"""
    return re.sub(r"\s+", "", norm(s))


class Doc:
    """一篇已通过四重校验的全文：页级文本 + 归一化索引。"""

    def __init__(self, pages=None, kind="pdf", path="", title="", chars=0):
        self.pages = pages or []
        self.kind = kind
        self.path = path
        self.title = title
        self.n_pages = len(self.pages)
        self.chars = chars or sum(len(p) for p in self.pages)
        self._npages = [norm(p) for p in self.pages]
        self._tpages = [tight(p) for p in self.pages]
        self.tall = "".join(self._tpages)

    def find(self, quote):
        """返回 (页码 1-based 或 0, 命中方式)；未命中返回 (0, "")。"""
        q = norm(quote)
        if len(q) < 12:
            return 0, "too_short"
        for i, p in enumerate(self._npages):
            if q in p:
                return i + 1, "norm"
        t = tight(quote)
        if len(t) < 12:
            return 0, "too_short"
        for i, p in enumerate(self._tpages):
            if t in p:
                return i + 1, "tight"
        head = t[:40]
        if len(head) >= 20:
            for i, p in enumerate(self._tpages):
                if head in p:
                    return i + 1, "prefix40"
        return 0, ""

    def locs(self, quote, allow_prefix=True):
        """返回 (所有命中页码, 命中方式)。页眉/重复摘要会让同一行出现在多页，
        这时"命中页 != 取词页"不是定位失败，而是文本重复——分开记才不误伤。

        allow_prefix=False 是发布闸用的严格口径：拒绝 prefix40 兜底（尾字符不参与匹配，
        等于放过对引文尾部的任意改写）。"""
        q = norm(quote)
        if len(q) < 12:
            return [], "too_short"
        hits = [i + 1 for i, p in enumerate(self._npages) if q in p]
        how = "norm"
        if not hits:
            t = tight(quote)
            if len(t) < 12:
                return [], "too_short"
            hits = [i + 1 for i, p in enumerate(self._tpages) if t in p]
            how = "tight"
        if not hits and not allow_prefix:
            return [], "none"
        if not hits:
            head = t[:40]
            how = "prefix40"
            hits = [i + 1 for i, p in enumerate(self._tpages)
                    if len(head) >= 20 and head in p]
        return hits, how


# 选句层把过长的摘要引文截到 200 字符并以 … 结尾。这类引文只能证明"原文里有这一段的前缀"，
# 不能证明句子到此为止——严格口径单独给它一个命中方式，便于上层如实标注而非混称逐字整串。
ELLIPSIS = ("…", "...")


def truncated(quote):
    return bool(quote) and quote.rstrip().endswith(ELLIPSIS)


def body_of(quote):
    return tight(quote.rstrip().rstrip("….")).lstrip()


def tight_prefix_pages(quote, doc):
    """截断引文的整段（去掉末尾省略号后）字面出现在原文的哪些页；不是截断引文、或整段太短就返回空。
    整段比对，不是"前若干字符"——否则省略号之后的任意改写都会被判成可核验。"""
    if not truncated(quote):
        return []
    body = body_of(quote)
    if len(body) < 12:
        return []
    return [i + 1 for i, page in enumerate(doc._tpages) if body in page]


def strict_hits(quote, doc, allow_trunc=True):
    """严格口径的命中页与命中方式——发布闸唯一的命中判定入口。
    返回 (命中页列表, 命中方式)。

    allow_trunc=False 用于**全文档**引文：选句层只对摘要档做"超长截断 + …"，
    全文级引文本就该是整串。若这里也开省略号通道，"把全文引文砍掉尾巴加个 …"
    就能绕过整串比对（实测：砍 18 字后 strict 仍判 clean）。"""
    hits, how = doc.locs(quote, allow_prefix=False)
    if hits:
        return hits, how
    if allow_trunc:
        pages = tight_prefix_pages(quote, doc)
        if pages:
            return pages, "trunc_prefix"
    return [], how or "none"


def verifiable(quote, doc, allow_trunc=True):
    """严格口径的可核验判据（`strict_hits` 的布尔外壳，校验器与自测都从这里读）。
    返回 (可核验?, 命中方式)。"""
    pages, how = strict_hits(quote, doc, allow_trunc=allow_trunc)
    return bool(pages), how


def cjk_count(s):
    return sum(1 for ch in (s or "") if "一" <= ch <= "鿿")


def line_score(s):
    """一行的"像正文"程度：中文一个字顶三个拉丁字符——中文一行 30 字的信息量
    不比英文一行 80 字符低，按字符数排会把正文让位给图题和参考文献。"""
    return cjk_count(s) * 3 + sum(ch.isalpha() for ch in s)


def is_cjk_text(t):
    """汉字在这行里是否占主导（只跟拉丁字母比，数字和标点不计）。

    凡按字符数定的门槛都得按这个换算：一句完整的中文结果句
    「总成本由4777.05元降至4723.62元」才 23 个字符、8 个汉字，按 40 字符筛会被整批丢掉。
    """
    c = cjk_count(t)
    a = sum(1 for ch in t if ch.isascii() and ch.isalpha())
    return c >= 6 and c * 2 >= a * 3


def body_lines(pages):
    """产出 (1-based 页码, 归一化后的行)，只留"像正文"的行。

    中文一行 30 字上下就换行：按拉丁的 40/60 字符阈值筛，中文正文会被全滤掉，
    只剩英文摘要行和页眉页脚——那样 span 探针与"好引文"基线都测不到中文正文。
    """
    for i, pg in enumerate(pages):
        for ln in (pg or "").splitlines():
            t = " ".join(ln.split())
            if len(t) < 16:
                continue
            c, a = cjk_count(t), sum(ch.isalpha() for ch in t)
            # 第二条挡的是纯数字/符号行（表体、坐标轴刻度），汉字在 a 里被重复计入，
            # 中文正文天然过得了这条，所以只需要给第一条开中文例外。
            if (len(t) < 40 and not (is_cjk_text(t) and line_score(t) >= 24)) \
                    or (a + c) < len(t) * 0.55:
                continue
            yield i + 1, t


def best_line(pages, prefer_page=2):
    """取信息量最高的一行，优先正文页（第 2 页起）——第 1 页常是标题作者，页码区分度弱。"""
    cands = [(line_score(t), p, t) for p, t in body_lines(pages)]
    if not cands:
        return 0, ""
    later = [x for x in cands if x[1] >= prefer_page]
    _, page, line = max(later or cands, key=lambda x: x[0])
    return page, line


def load_pdf(path):
    import fitz
    d = fitz.open(path)
    pages = [d[i].get_text("text") or "" for i in range(d.page_count)]
    title = (d.metadata or {}).get("title") or ""
    d.close()
    return Doc(pages, "pdf", path, title)


_SEC_T = re.compile(r"<title>(.*?)</title>", re.S)
_TAG = re.compile(r"<[^>]+>")


def load_xml(path):
    """Europe PMC 的 fullTextXML：按 <sec> 切成"页"，标题作为定位标签。"""
    raw = open(path, encoding="utf-8", errors="ignore").read()
    chunks = []
    parts = re.split(r"(?=<sec )", raw)
    for part in parts:
        m = _SEC_T.search(part)
        txt = re.sub(r"\s+", " ", _TAG.sub(" ", m.group(1) if m else "") + " " +
                     _TAG.sub(" ", part)).strip()
        if len(txt) > 200:
            chunks.append(txt)
    if not chunks:
        whole = re.sub(r"\s+", " ", _TAG.sub(" ", raw)).strip()
        chunks = [whole[i:i + 8000] for i in range(0, len(whole), 8000)]
    return Doc(chunks, "xml", path)


def load(res, title=""):
    """按 fetch 结果装载 Doc；只有 verdict=ok 的结果才允许进入 span 级证据。"""
    p = res.get("path") or ""
    if not p or not os.path.exists(p):
        return None
    if res.get("route") == "xml" or p.endswith(".xml"):
        return load_xml(p)
    d = load_pdf(p)
    d.title = title or d.title
    return d
