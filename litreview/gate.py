"""下载前的质量闸门 + 证据档位判定。

为什么闸门必须在下载之前（实测）：中文 zh+OA 池里 PDF 名义覆盖 75–99%，但零被引占
40–88%，且多数学科的中文 PDF 第一主机是灌水 OA 出版商；先把它们放行进下载层，
预取预算会全花在水刊上。反过来英文侧的失败是「拿不到」而不是「不该拿」，
所以已知 403 的主机直接不排队——它们浪费的是现场演示的分钟数。

主机清单的证据来自 2026-11-19 的 120 条并发下载实测（每主机抽样 2–20 条），
抽样 <4 条的主机只是量级判断，故 EVIDENCE 里带样本量，报告时必须一起引用。
"""

import json
import re
from dataclasses import dataclass, field
from urllib.parse import urlparse

# 明确 403/连不上，不排队下载
BLOCKED = {
    "dl.acm.org": ("403", "n=4"),
    "onlinelibrary.wiley.com": ("403", "n=6"),
    "pubs.rsc.org": ("403", "n=2"),
    "ojs.s-p.sg": ("403", "n=2"),
    "www.jstage.jst.go.jp": ("不可达", "n=2"),
    "sciencedirect.com": ("付费墙", "n=0 推断"),
    "cell.com": ("付费墙", "n=0 推断"),
    "iopscience.iop.org": ("付费墙", "n=0 推断"),
}
# 返回 HTML 而非 PDF：需要换接口（PMC 走 XML）或按摘要档处理，不能判成"被屏蔽"
EXPECT_HTML = {
    "pmc.ncbi.nlm.nih.gov": "页面 /pdf/ 返回 HTML，正文应走 europepmc REST XML",
    "link.springer.com": "落地页 HTML，非开放 PDF",
    "doi.org": "解析器，需先跟随重定向再嗅探",
    "www.opticsjournal.net": "目录页 HTML",
    "ac.wisvora.com": "慢，且首轮只回 HTML 头",
    "encyclopub.com": "落地页 HTML",
}
# 中文灌水 OA：真下得动、真解析得出中文字，但学术信号弱
LOW_SIGNAL_ZH = {
    "ojs.omniscient.sg", "journals.viserdata.com", "www.sci-open.net",
    "ojs.s-p.sg", "ac.wisvora.com", "encyclopub.com",
    "www.progressingeography.com", "qingpress.com", "pdf.hanspub.org",
}
# 慢站：读超时至少 60s，否则整批假阴性（sci-open.net 8/16 → 放宽后 14/16）
SLOW = {"www.sci-open.net", "cjl.lightpublishing.cn", "www.opticsjournal.net", "ac.wisvora.com"}
# 大文件：>8MB 的综述很常见，截断只能算 partial，不得计入"不可得"
BIG = {"www.mdpi.com", "cjl.lightpublishing.cn", "www.nature.com"}

_CJK = re.compile(r"[㐀-䶿一-鿿豈-﫿]")

# 使用者自备文献（litreview_inbox/）的 pdf_url 方案，由 inbox.local_url 生成。
# 单独一个方案名，是为了让"这篇来自本地文件夹"在闸门里是一个明确分支，
# 而不是伪装成某个 OA 主机——主机信誉、慢站、大文件这些名单都跟本地无关。
LOCAL_SCHEME = "local://"


def is_local(url):
    return str(url or "").startswith(LOCAL_SCHEME)

# 主机信誉：由 sweep 的实测结论回灌，让闸门名单随证据增长而不是靠人维护。
# 一次运行内只在开始时读入快照，运行中不再改判，否则同一张矩阵的口径会自相矛盾。
_REP = {}


def load_reputation(path):
    global _REP
    try:
        with open(path, encoding="utf-8") as f:
            _REP = json.load(f)
    except Exception:
        _REP = {}
    return _REP


def rep_of(host):
    return _REP.get(host) or _REP.get(host.replace("www.", "")) or {}


def host_of(url):
    try:
        return (urlparse(url).netloc or "").lower()
    except Exception:
        return ""


def cjk_count(text):
    return len(_CJK.findall(text or ""))


def pdf_url(work):
    for key in ("best_oa_location", "primary_location"):
        loc = work.get(key) or {}
        u = (loc.get("pdf_url") or "").strip()
        if u:
            return u
    for loc in work.get("locations") or []:
        u = (loc.get("pdf_url") or "").strip()
        if u:
            return u
    return ""


def abstract_text(work):
    inv = work.get("abstract_inverted_index")
    if not inv:
        # OpenAlex 只给倒排（search.py 的 select 里也没有 abstract 字段），这条兜底
        # 只对自备文献的侧车元数据生效；网络切片不会因为它多出一档。
        return (work.get("abstract") or "")[:12000]
    pos = []
    for word, idxs in inv.items():
        for i in idxs:
            pos.append((i, word))
    return " ".join(w for _, w in sorted(pos))[:12000]


@dataclass
class GateResult:
    tier: str                 # fulltext / abstract / metadata / skip
    host: str
    reasons: list = field(default_factory=list)
    url: str = ""
    low_signal: bool = False
    route: str = "pdf"        # pdf / xml / none
    retry_read_to: float = 0.0
    max_bytes: int = 0
    kind: str = ""            # skip 的结构化原因，供报表分类统计


def screen(work, year_now=2026, allow_low_signal=True):
    """把一条元数据转成「该不该花钱下载、能支撑到哪一档证据」的决定。"""
    reasons, url = [], pdf_url(work)
    if is_local(url):
        # 自备文献不进任何主机名单：能支撑到哪一档，只由缓存里那份字节的四重校验说了算
        # （review.judge 会立刻用 fetch.inspect_file 复核）。
        return GateResult("fulltext", "local", ["使用者自备文献（litreview_inbox/）"],
                          url, False, "pdf", 0, 0)
    host = host_of(url)
    abst = abstract_text(work)
    year = work.get("publication_year") or 0
    cited = work.get("cited_by_count") or 0
    title_cjk = cjk_count(work.get("title") or work.get("display_name") or "")
    lang_tag = (work.get("language") or "").lower()
    if title_cjk >= 5:
        reasons.append("中文(按标题CJK判定，非 language 字段)")
    elif lang_tag in ("zh", "chi"):
        reasons.append("language=%s 但标题无 CJK，语言字段不可信" % lang_tag)

    route, tier = "pdf", "fulltext"
    if not url:
        tier = "abstract" if abst else "metadata"
        reasons.append("无 pdf_url" + ("，有摘要" if abst else "，无摘要"))
        return GateResult(tier, "", reasons, "", False, "none", 0, 0)

    hit = next((k for k in BLOCKED if k in host), None)
    if hit:
        return GateResult("skip", host, reasons + ["已知不可得 %s(%s)" % (hit, BLOCKED[hit][0])],
                          url, False, "none", 0, 0, "blocked_host")
    rep = rep_of(host)
    if rep.get("n", 0) >= 2 and not rep.get("ok"):
        if rep.get("blocked") == rep["n"]:
            return GateResult("skip", host, reasons + ["主机信誉：实测 %d 条全 blocked" % rep["n"]],
                              url, False, "none", 0, 0, "reputation_blocked")
        if rep.get("not_pdf") == rep["n"]:
            return GateResult("skip", host, reasons + ["主机信誉：实测 %d 条 pdf_url 全非 PDF" % rep["n"]],
                              url, False, "none", 0, 0, "reputation_html")
    if host in EXPECT_HTML:
        if host == "pmc.ncbi.nlm.nih.gov":
            route = "xml"
            reasons.append("改走 Europe PMC XML")
        else:
            return GateResult("skip", host, reasons + ["pdf_url 指向非 PDF：%s" % EXPECT_HTML[host]],
                              url, False, "none", 0, 0, "html_url")
    if host in LOW_SIGNAL_ZH:
        low = True
        reasons.append("低信号中文 OA 出版商（可下载，但需人工判断质量）")
        if not allow_low_signal:
            return GateResult("skip", host, reasons + ["闸门按 allow_low_signal=False 剔除"],
                              url, True, "none", 0, 0, "low_signal")
    if cited == 0 and year and year < year_now - 2:
        reasons.append("零被引且非新文，信号存疑")
    elif cited == 0:
        reasons.append("零被引，但发表不足 2 年，按新文豁免")

    retry_to = 120.0 if host in SLOW else 60.0
    max_bytes = 32_000_000 if host in BIG else 24_000_000
    return GateResult(tier, host, reasons, url, host in LOW_SIGNAL_ZH, route, retry_to, max_bytes)
