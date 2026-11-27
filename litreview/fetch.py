"""全文获取层：内容嗅探 + 四重校验 + 只有完整文件才进缓存。

四重校验 = `%PDF-` 魔数 / 尾部 `%%EOF` / PyMuPDF 页数 > 0 / 抽取正文字数达标。
判定只看结构事实（magic / complete / pages / text_len），不看错误文案，这样
`litreview fetchtest` 用合成文件就能把这四类分开验证。
四类绝不合并：blocked(403) / not_pdf(返回 HTML) / partial(截断) / scanned(无文本层)
的可修性完全不同——把 11.7MB 大综述的截断说成"拿不到"，会把可修的问题报成不可得。
"""

import os
import re
import threading
import tempfile
import time
import xml.etree.ElementTree as ET

import requests

from . import config as C

EPMC = "https://www.ebi.ac.uk/europepmc/webservices/rest"
# 判定实现版本：矩阵里每行都带它，跨版本混跑时报告能指出哪些行不是同一份判定逻辑。
IMPL = "2026-11-25a"
VERDICTS = ("ok", "blocked", "not_pdf", "partial", "scanned", "error")
MIN_TEXT = 400
BLOCKED_HTTP = (401, 402, 403, 404, 451)
# PyMuPDF 在并发下载线程里被反复开合会出问题：下载并发、解析串行。
_FITZ = threading.Lock()


def _path(url, ext=".pdf"):
    key = re.sub(r"[^A-Za-z0-9._-]", "_", url)[:150].rstrip("_")
    return os.path.join(C.CACHE, key + ext)


def _rm(p):
    try:
        if p and os.path.exists(p):
            os.remove(p)
    except OSError:
        pass


def probe_file(path):
    """校验一本地文件是不是完整 PDF。"""
    size = os.path.getsize(path)
    with open(path, "rb") as f:
        head = f.read(1024)
        f.seek(max(0, size - 4096))
        tail = f.read()
    return {"bytes": size, "magic": head[:5] == b"%PDF-", "eof": b"%%EOF" in tail}


def parse_pdf(path):
    """返回 (页数, 正文字数, 错误)。不返回正文，正文由 evidence 层按需再解析。"""
    try:
        import fitz
    except Exception as e:
        return 0, 0, "no_pymupdf:%s" % e
    try:
        with _FITZ:
            d = fitz.open(path)
            n = d.page_count
            chars = sum(len(d[i].get_text("text") or "") for i in range(n))
            d.close()
        return n, chars, None
    except Exception as e:
        return 0, 0, "fitz:%s: %s" % (type(e).__name__, e)


def classify(res):
    """把一次获取结果归到互斥的六类之一（顺序即优先级）。"""
    if res.get("route") == "xml" or res.get("pmcid"):
        if res.get("complete") and (res.get("text_len") or 0) >= MIN_TEXT:
            return "ok"
        if res.get("parse_error"):
            return "error"
        return "error" if not res.get("bytes") else "not_pdf"
    http = res.get("http") or 0
    if http in BLOCKED_HTTP:
        return "blocked"
    if http >= 500 or http == 429:
        return "error"
    if not res.get("is_pdf"):
        return "not_pdf" if res.get("bytes") else "error"
    if not res.get("complete"):
        return "partial"
    if (res.get("pages") or 0) > 0 and (res.get("text_len") or 0) >= MIN_TEXT:
        return "ok"
    return "error" if res.get("parse_error") else "scanned"


def inspect_file(path):
    """离线复校一个已落盘文件：四重校验不依赖下载过程，可复核、可审计。"""
    if not path or not os.path.exists(path):
        return {"path": path, "route": "pdf", "bytes": 0, "is_pdf": False, "complete": False,
                "pages": 0, "text_len": 0, "error": "文件不存在", "verdict": "error"}
    if path.endswith(".xml"):
        with open(path, "rb") as source:
            data = source.read()
        parse_error = ""
        article_root = False
        text_len = 0
        try:
            root = ET.fromstring(data)
            article_root = root.tag.rsplit("}", 1)[-1].lower() == "article"
            body = next((node for node in root if node.tag.rsplit("}", 1)[-1] == "body"), None)
            if body is not None:
                text_len = len(" ".join(" ".join(body.itertext()).split()))
            article_root = article_root and body is not None
        except ET.ParseError as exc:
            parse_error = "xml_parse:%s" % exc
        res = {"path": path, "route": "xml", "bytes": len(data),
               "is_pdf": False, "complete": article_root, "pages": 0,
               "text_len": text_len, "error": parse_error,
               "parse_error": parse_error, "pmcid": os.path.basename(path).rsplit(".xml", 1)[0]}
    else:
        pr = probe_file(path)
        pages = chars = 0
        err = ""
        if pr["magic"]:
            pages, chars, err = parse_pdf(path)
        res = {"path": path, "route": "pdf", "bytes": pr["bytes"], "is_pdf": pr["magic"],
               "complete": pr["magic"] and pr["eof"], "pages": pages, "text_len": chars,
               "parse_error": err or "", "error": err or ""}
    res["verdict"] = classify(res)
    return res


def _blank(url, route):
    return {"url": url, "route": route, "cached": False, "http": 0, "bytes": 0,
            "is_pdf": False, "complete": False, "pages": 0, "text_len": 0,
            "secs": 0.0, "error": "", "path": "", "timeout": False, "parse_error": ""}


def _keep_partial(tmp, p, out):
    """超时报错时留下半截文件：能探出前缀是否 PDF，才分得清 partial 与 not_pdf。"""
    try:
        if os.path.exists(tmp):
            size = os.path.getsize(tmp)
            with open(tmp, "rb") as f:
                prefix = f.read(8)
            out["is_pdf"] = prefix.startswith(b"%PDF-")
            out["bytes"] = size
            keep = p + ".trunc"
            os.replace(tmp, keep)
            out["path"] = keep
            out["partial_reason"] = "timeout"
            return size
    except OSError:
        pass
    _rm(tmp)
    return 0


def try_pdf(url, pol=None, referer=""):
    pol = pol or C.FetchPolicy()
    out = _blank(url, "pdf")
    t0 = time.time()
    p = _path(url)
    if os.path.exists(p) and os.path.getsize(p) > pol.min_valid_bytes:
        chk = inspect_file(p)
        out.update(cached=True, path=p, bytes=chk["bytes"], is_pdf=chk["is_pdf"],
                   complete=chk["complete"], pages=chk["pages"], text_len=chk["text_len"],
                   parse_error=chk.get("parse_error", ""), error=chk.get("error", ""))
        return out

    hdr = dict(C.UA)
    if referer:
        hdr["Referer"] = referer
    read_to = pol.read_to
    for attempt in range(pol.retries + 1):
        prefix, got, reason, ct = b"", 0, "ok", ""
        tmp = p + ".part"
        try:
            with requests.get(url, headers=hdr, stream=True, timeout=(pol.connect_to, read_to),
                              allow_redirects=True) as r:
                out["http"] = r.status_code
                ct = (r.headers.get("Content-Type") or "").lower()
                if r.status_code in BLOCKED_HTTP or r.status_code >= 400:
                    out["error"] = "HTTP %s（%s）" % (r.status_code, ct or "无 Content-Type")
                    return out
                with open(tmp, "wb") as f:
                    for chunk in r.iter_content(65536):
                        if not chunk:
                            continue
                        f.write(chunk)
                        got += len(chunk)
                        if len(prefix) < 8:
                            prefix = (prefix + chunk)[:8]
                        if len(prefix) >= 5 and not prefix.startswith(b"%PDF"):
                            reason = "not_pdf"
                            out["error"] = "pdf_url 实为 HTML（首字节 %r，Content-Type=%s）" % (prefix, ct)
                            break
                        if got > pol.max_bytes:
                            reason = "trunc_bytes"
                            out["error"] = "超字节预算 %dMB（截断，不可据此判源）" % (pol.max_bytes // 1048576)
                            break
                        if time.time() - t0 > pol.deadline:
                            reason = "trunc_time"
                            out["error"] = "超时限（截断，不可据此判源）"
                            break
        except requests.RequestException as e:
            out["timeout"] = True
            out["error"] = "%s: %s" % (type(e).__name__, str(e)[:160])
            if attempt < pol.retries:
                _rm(tmp)
                read_to = max(read_to, pol.read_to_retry)
                continue
            _keep_partial(tmp, p, out)
            break
        except Exception as e:
            _rm(tmp)
            out["error"] = "%s: %s" % (type(e).__name__, str(e)[:160])
            return out

        out["secs"] = round(time.time() - t0, 1)
        if not out["timeout"]:
            out["bytes"] = got
        if reason == "not_pdf":
            _rm(tmp)
            return out
        if out["bytes"] <= pol.min_valid_bytes:
            out["error"] = out["error"] or "响应过小 %d bytes（Content-Type=%s）" % (out["bytes"], ct)
            _rm(tmp)
            return out
        if not out["timeout"]:
            chk = inspect_file(tmp)
            out["is_pdf"] = chk["is_pdf"]
            out["complete"] = chk["complete"] and reason == "ok"
            if out["complete"]:
                os.replace(tmp, p)
                out["path"] = p
                out.update(pages=chk["pages"], text_len=chk["text_len"],
                           parse_error=chk.get("parse_error", ""), error=chk.get("error", ""))
            else:
                keep = p + ".trunc"
                os.replace(tmp, keep)
                out["path"] = keep
                out["partial_reason"] = reason or "missing_eof"
                if not out["error"]:
                    out["error"] = "文件无 %%EOF（截断）"
        break

    if out["timeout"] and out["bytes"] and not out["error"].startswith("worker"):
        out["complete"] = False
    return out


def _strip_xml(s):
    s = re.sub(r"<[^>]+>", " ", s or "")
    return re.sub(r"\s+", " ", s).strip()


def try_xml(doi, pmcid="", pol=None):
    """PMC 正文走 Europe PMC 的结构化 XML，而不是页面 /pdf/（实测返回 HTML）。"""
    pol = pol or C.FetchPolicy()
    out = _blank(doi or pmcid, "xml")
    d = (doi or "").replace("https://doi.org/", "").strip()
    if not pmcid:
        if not d:
            out["error"] = "既无 PMCID 又无 DOI"
            return out
        try:
            r = requests.get(EPMC + "/search",
                             params={"query": 'DOI:"%s"' % d, "format": "json", "resultType": "lite"},
                             headers=C.UA, timeout=(pol.connect_to, pol.read_to))
            out["http"] = r.status_code
            hits = ((r.json() or {}).get("resultList") or {}).get("result") or []
            pmcid = next((h.get("pmcid") for h in hits if h.get("pmcid")), "")
        except Exception as e:
            out["error"] = "europepmc search %s" % e
            return out
    if not pmcid:
        out["error"] = "Europe PMC 无该 DOI 的全文 XML 记录"
        return out
    p = _path(pmcid, ".xml")
    if os.path.exists(p) and os.path.getsize(p) > 1000:
        chk = inspect_file(p)
        if chk["verdict"] == "ok":
            out.update(cached=True, path=p, bytes=chk["bytes"], complete=chk["complete"],
                       pmcid=pmcid, text_len=chk["text_len"])
            return out
    try:
        x = requests.get("%s/%s/fullTextXML" % (EPMC, pmcid), headers=C.UA,
                         timeout=(pol.connect_to, pol.read_to))
        out["http"] = x.status_code
        if x.status_code != 200:
            out["error"] = "XML HTTP %s 或非 article 文档" % x.status_code
            return out
        fd, tmp = tempfile.mkstemp(prefix=os.path.basename(p) + ".", suffix=".part.xml",
                                   dir=os.path.dirname(p))
        os.close(fd)
        with open(tmp, "wb") as f:
            f.write(x.content)
        chk = inspect_file(tmp)
        if chk["verdict"] != "ok":
            _rm(tmp)
            out.update(bytes=len(x.content), complete=False, text_len=chk["text_len"],
                       parse_error=chk.get("parse_error", ""), error="Europe PMC 返回的 XML 不完整或正文不足")
            return out
        os.replace(tmp, p)
        out.update(path=p, bytes=chk["bytes"], complete=True, pmcid=pmcid,
                   text_len=chk["text_len"])
    except Exception as e:
        _rm(locals().get("tmp", ""))
        out["error"] = "europepmc xml %s: %s" % (type(e).__name__, str(e)[:140])
    return out


def fetch(task, pol=None):
    """task: {"url","route","referer","doi","pmcid"}；返回带 verdict 的结果。"""
    pol = pol or C.FetchPolicy()
    route = task.get("route") or "pdf"
    if route == "xml":
        res = try_xml(task.get("doi", ""), task.get("pmcid", ""), pol)
    else:
        res = try_pdf(task.get("url", ""), pol, task.get("referer", ""))
        if res.get("http") == 404 and task.get("doi"):
            alt = try_xml(task["doi"], "", pol)
            if alt.get("complete"):
                alt["note"] = "PDF 404，已回落到 XML"
                res = alt
    res["verdict"] = classify(res)
    res["fresh"] = not res.get("cached")
    res.update(task.get("meta") or {})
    return res
