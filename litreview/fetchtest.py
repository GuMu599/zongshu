"""离线自证：四种全文失败形态必须被分到四个互斥标签，不许合并。

不联网、不花 OpenAlex 额度。为什么需要它：真实样本里某类失败可能整天不出现
（比如 scanned），但产品宣称"失败严格分四类"就必须能被复核——合成文件把每种
形态各造一个，任何人 `python -m litreview fetchtest` 都能重跑一遍判定逻辑。
"""

import os
from unittest.mock import patch

from . import config as C
from . import fetch as F

OK_MIN = 400  # 与 fetch.MIN_TEXT 同义，断言里要用它造"刚好达标"的正文字数

# 文件侧用例 → 期望判定。放在模块级是因为 audit.py 要按同样的条数复核，不能写死数字。
LABEL_EXPECT = {
    "ok": "ok", "partial": "partial", "not_pdf": "not_pdf",
    "scanned": "scanned", "partial_tiny": "partial", "scanned_real": "scanned",
    "xml_ok": "ok", "xml_truncated": "error",
    "xml_metadata_only": "not_pdf", "xml_short_body": "not_pdf", "xml_wrong_root": "not_pdf",
}


def _art_pdf(path, pages=3, chars_per_page=900, with_text=True):
    import fitz
    d = fitz.open()
    for i in range(pages):
        pg = d.new_page()
        if with_text:
            lines = []
            n = 0
            while n < chars_per_page:
                s = "Section %d line %d: the measured coverage of this source is audited at span level." % (i, n // 70 + 1)
                lines.append(s)
                n += len(s)
            y = 40
            for ln in lines:
                pg.insert_text((36, y), ln, fontsize=9)
                y += 12
                if y > 780:
                    pg = d.new_page()
                    y = 40
        else:
            pg.draw_rect(fitz.Rect(40, 40, 500, 700), color=(0, 0, 0), fill=(0.9, 0.9, 0.9))
    d.save(path)
    d.close()


def scanned_from_real_page(outdir):
    """把已下载的**真论文**某一页栅格化成"扫描版"：只留图像层、不留文本层。

    为什么要它：真实样本里 `scanned` 一类可能整天不出现（OA 期刊几乎都带文本层），
    但产品宣称能把它和 `not_pdf`/`partial` 分开，就必须有一个来源真实的用例——
    拿真页栅格化比手绘矩形更接近实际扫描件（同一份版式、同样的图文密度）。
    """
    import glob
    import fitz
    pool = [p for p in glob.glob(os.path.join(C.CACHE, "*.pdf")) if os.path.getsize(p) > 60_000]
    if not pool:
        return ""
    src = fitz.open(min(pool, key=os.path.getsize))
    d = fitz.open()
    for i in range(min(3, src.page_count)):
        pix = src[i].get_pixmap(dpi=110)
        pg = d.new_page(width=pix.width * 0.72, height=pix.height * 0.72)
        pg.insert_image(pg.rect, pixmap=pix)
    src.close()
    p = os.path.join(outdir, "case_scanned_realpage.pdf")
    d.save(p)
    d.close()
    return p


def build(outdir=None):
    outdir = outdir or os.path.join(C.OUT, "fetchtest")
    os.makedirs(outdir, exist_ok=True)
    cases = {}

    good = os.path.join(outdir, "case_ok.pdf")
    _art_pdf(good)
    cases["ok"] = good

    trunc = os.path.join(outdir, "case_partial.pdf")
    raw = open(good, "rb").read()
    cut = raw[: max(0, len(raw) - 1500)]          # 保留 %PDF- 头，削掉尾部 %%EOF/xref
    cut = cut[: cut.rfind(b"%%EOF")] if b"%%EOF" in cut else cut
    open(trunc, "wb").write(cut)
    cases["partial"] = trunc

    html = os.path.join(outdir, "case_not_pdf.pdf")
    open(html, "wb").write(
        b"<!DOCTYPE html><html><head><title>Just a landing page</title></head><body>"
        + b"<p>This is not a PDF.</p>" * 40 + b"</body></html>")
    cases["not_pdf"] = html

    scanned = os.path.join(outdir, "case_scanned.pdf")
    _art_pdf(scanned, pages=4, with_text=False)
    cases["scanned"] = scanned

    tiny = os.path.join(outdir, "case_trailing_tiny.pdf")
    open(tiny, "wb").write(b"%PDF-1.4\n% stub\n")
    cases["partial_tiny"] = tiny

    xml_ok = os.path.join(outdir, "case_xml_ok.xml")
    body = b"Evidence paragraph " + (b"verified text " * 50)
    open(xml_ok, "wb").write(b"<article><body><sec><p>" + body + b"</p></sec></body></article>")
    cases["xml_ok"] = xml_ok

    xml_truncated = os.path.join(outdir, "case_xml_truncated.xml")
    open(xml_truncated, "wb").write(b"<article><body><sec><p>" + body)
    cases["xml_truncated"] = xml_truncated
    for name, raw in (
        ("xml_metadata_only", b"<article><front><abstract>" + body + b"</abstract></front></article>"),
        ("xml_short_body", b"<article><front><abstract>" + body + b"</abstract></front><body><p>tiny</p></body></article>"),
        ("xml_wrong_root", b"<html><body><p>" + body + b"</p></body></html>"),
    ):
        path = os.path.join(outdir, "case_" + name + ".xml")
        open(path, "wb").write(raw)
        cases[name] = path

    rp = scanned_from_real_page(outdir)
    if rp:
        cases["scanned_real"] = rp
    return outdir, cases


def _synth_res(**kw):
    base = {"route": "pdf", "bytes": 0, "is_pdf": False, "complete": False,
            "pages": 0, "text_len": 0, "http": 0, "error": ""}
    base.update(kw)
    return base


class _XmlResponse:
    status_code = 200

    def __init__(self, content):
        self.content = content


def _try_xml_case(outdir, name, content):
    target = os.path.join(outdir, name + ".xml")
    F._rm(target)
    response = _XmlResponse(content)
    with patch.object(F, "_path", return_value=target), \
            patch.object(F.requests, "get", return_value=response):
        result = F.try_xml("10.1234/synthetic", "PMC-SYNTHETIC")
    return result, target


# 网络侧形态用合成 res 验证：这些在真实 sweep 里出现与否不由我们决定，
# 但判定必须与文件侧同构，否则同一份 sweep 里两类标签会互相污染。
NET_CASES = [
    ("blocked_403", _synth_res(http=403, error="HTTP 403（text/html）"), "blocked"),
    ("blocked_404", _synth_res(http=404, error="HTTP 404"), "blocked"),
    ("err_503", _synth_res(http=503, error="HTTP 503"), "error"),
    ("err_worker", _synth_res(http=0, error="worker died"), "error"),
    ("xml_ok", {"route": "xml", "pmcid": "PMC123", "bytes": 90000, "complete": True,
                "text_len": 42000}, "ok"),
    ("xml_being_html", {"route": "xml", "pmcid": "PMC123", "bytes": 8000,
                        "complete": False, "text_len": 40}, "not_pdf"),
    ("xml_truncated", {"route": "xml", "pmcid": "PMC123", "bytes": 900,
                        "complete": False, "text_len": 850,
                        "parse_error": "xml_parse:unclosed token"}, "error"),
    ("xml_well_formed", {"route": "xml", "pmcid": "PMC123", "bytes": 900,
                          "complete": True, "text_len": 850}, "ok"),
    ("xml_malformed", {"route": "xml", "pmcid": "PMC123", "bytes": 900,
                        "complete": False, "text_len": 850,
                        "parse_error": "xml_parse:unclosed token"}, "error"),
]


def run():
    outdir, cases = build()
    rows = []
    for name, path in sorted(cases.items()):
        got = F.inspect_file(path)
        rows.append((name, "file", got["verdict"], got))
    expect = {k: v for k, v in LABEL_EXPECT.items()}

    for name, res, want in NET_CASES:
        rows.append((name, "synthetic", F.classify(res), {"expected": want}))
        expect[name] = want

    xml_text = b"Verified full-text paragraph " + b"source evidence " * 50
    for name, content, want in (
        ("xml_download_ok", b"<article><body><p>" + xml_text + b"</p></body></article>", "ok"),
        ("xml_download_truncated", b"<article><body><p>" + xml_text, "error"),
        ("xml_download_metadata_only", b"<article><front><abstract>" + xml_text + b"</abstract></front></article>", "not_pdf"),
    ):
        result, target = _try_xml_case(outdir, name, content)
        got = F.classify(result)
        if name == "xml_download_ok":
            valid = got == want and result.get("complete") and os.path.isfile(target)
        else:
            valid = got == want and not result.get("complete") and not os.path.exists(target)
        rows.append((name, "download", got, {"expected": want, "valid": valid,
                                             "cached": os.path.exists(target)}))
        expect[name] = want

    bad = [r for r in rows if r[2] != expect.get(r[0]) or
           (r[0].startswith("xml_download_") and not r[3].get("valid"))]
    distinct = {r[0]: r[2] for r in rows if r[0] in ("ok", "partial", "not_pdf", "scanned")}
    merged = len(distinct) != len(set(distinct.values()))

    L = ["", "=" * 78,
         "四重校验 / 失败分类 离线自证   （不联网、不消耗 OpenAlex 额度）",
         "=" * 78,
         f"{'用例':<20}{'来源':<10}{'判定':<10}{'期望':<10}细节"]
    for name, src, got, info in rows:
        det = ""
        if src == "file":
            det = "bytes=%s magic=%s eof=%s pages=%s chars=%s" % (
                info.get("bytes"), info.get("is_pdf"), info.get("complete"),
                info.get("pages"), info.get("text_len"))
        L.append(f"{name:<20}{src:<10}{got:<10}{expect.get(name, '?'):<10}{'' if got == expect.get(name) else '  <-- 不符'} {det}")
    L.append("-" * 78)
    L.append(f"合成产物目录：{outdir}")
    L.append("四分类是否互不合并：" + ("否（存在合并，判定有误）" if merged else
                                   "是 -> ok=%s partial=%s not_pdf=%s scanned=%s" %
                                   (distinct["ok"], distinct["partial"],
                                    distinct["not_pdf"], distinct["scanned"])))
    L.append("结论：" + ("全部 %d 个用例判定符合预期" % len(rows) if not bad and not merged
                     else "有 %d 个用例判定不符：%s" % (len(bad), [b[0] for b in bad])))
    return not bad and not merged, "\n".join(L), len(rows), len(bad)


if __name__ == "__main__":
    ok, text, n, nbad = run()
    print(text)
    raise SystemExit(0 if ok else 1)
