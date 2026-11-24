"""使用者自备文献通道：把 litreview_inbox/ 里的 PDF 接进同一条证据链。

为什么这样接（而不是新写一条本地综述链路）：文献能支撑到哪一档，管线只看两件事——
`gate.screen` 给的 tier，和 `review.cache_path` 在 litreview_cache/ 里能不能找到已过
四重校验的文件（见 review.judge）。所以本地 PDF 不需要新的证据类型：按文件内容 sha8
造一条 work，pdf_url 填 `local://<sha8>.pdf`，字节按 `fetch._path` 的既有命名规则复制进
缓存，抽句、逐字回溯、引用审计全部沿用原判据，网络侧的名单与判定不改。

冷启动是硬约束：文件夹为空（评审现场的默认状态）时本模块不新增条目、不动任何档位，
产物与不经过本模块时逐字节相同——inboxtest 的 baseline 用例就是复算这一点。

不联网、不上传、不把 PDF 入库：`.gitignore` 已排除 `litreview_inbox/*`（只留 README）。
"""

import hashlib
import json
import os
import re
import shutil

from . import config as C
from . import fetch
from . import gate

INBOX = os.path.join(C.ROOT, "litreview_inbox")
PREFIX = "LOCAL-"
_YEARS = re.compile(r"(?:1[89]|20)\d{2}")


def _year(v):
    m = _YEARS.search(str(v or ""))
    return int(m.group(0)) if m else 0


def _norm_doi(v):
    s = str(v or "").strip().lower()
    for p in ("https://doi.org/", "http://dx.doi.org/", "doi:"):
        if s.startswith(p):
            s = s[len(p):]
    return s


def sha8(path):
    """内容寻址的编号：同一篇文献改名、换子目录、换电脑都还是同一个 id。"""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()[:8]


def pdf_files(d=None):
    d = d or INBOX
    if not os.path.isdir(d):
        return []
    out = []
    for root, _dirs, files in os.walk(d):
        for fn in sorted(files):
            if fn.lower().endswith(".pdf") and not fn.startswith((".", "~$")):
                out.append(os.path.join(root, fn))
    return sorted(out)


def sidecar(pdf):
    return os.path.splitext(pdf)[0] + ".meta.json"


def read_meta(pdf):
    """侧车元数据。缺文件返回 {}；JSON 写坏返回带 _meta_error 的字典，由报表点名。"""
    p = sidecar(pdf)
    if not os.path.exists(p):
        return {}
    try:
        with open(p, encoding="utf-8") as f:
            blob = json.load(f)
        return blob if isinstance(blob, dict) else {"_meta_error": "侧车不是 JSON 对象"}
    except Exception as e:
        return {"_meta_error": "%s: %s" % (type(e).__name__, e)}


def _authors(meta):
    raw = meta.get("author") or meta.get("authors") or []
    if isinstance(raw, str):
        raw = re.split(r"[;；,，]\s*", raw)
    names = [str(a).strip() for a in raw]
    if not any(names):
        for a in meta.get("authorships") or []:
            names.append(str((a or {}).get("author", {}).get("display_name") or "").strip())
    return [n for n in names if n]


def local_url(sha):
    return gate.LOCAL_SCHEME + "%s.pdf" % sha


def is_local_url(url):
    return gate.is_local(url)


def cache_path_for(sha):
    """本地文献在缓存里的落点——用 fetch 既有的命名函数算，不自己拼路径。"""
    return fetch._path(local_url(sha), ".pdf")


def work_for(pdf, meta=None):
    """把一份 PDF 变成 gate.screen / review.judge 已经认识的那条记录形状。

    `meta=None` 表示"去读同名侧车"（调用方只给路径就够了，漏读侧车会让著录静默变空）；
    要显式忽略侧车就传 `{}`。
    """
    if meta is None:
        meta = read_meta(pdf)
    meta = meta or {}
    sha = sha8(pdf)
    url = local_url(sha)
    sidecar_title = str(meta.get("title") or "").strip()
    title = sidecar_title or os.path.splitext(os.path.basename(pdf))[0]
    work = {
        "id": PREFIX + sha,
        "doi": _norm_doi(meta.get("doi")),
        "title": title,
        "display_name": title,
        "publication_year": _year(meta.get("year")),
        "cited_by_count": 0,
        "primary_location": {"pdf_url": url,
                             "source": {"display_name": str(meta.get("journal") or "").strip()}},
        "best_oa_location": {"pdf_url": url},
        "litreview_local": {"file": os.path.basename(pdf), "sha8": sha,
                            "bytes": os.path.getsize(pdf),
                            "title_from": "sidecar" if sidecar_title else "filename"},
    }
    names = _authors(meta)
    if names:
        work["authorships"] = [{"author": {"display_name": n}} for n in names]
    abst = str(meta.get("abstract") or "").strip()
    if abst:
        work["abstract"] = abst
    return work


def works(d=None):
    return [work_for(p) for p in pdf_files(d)]


def stage(pdf):
    """把 PDF 按缓存命名规则复制进 litreview_cache/，返回 (路径, 说明)。

    复制而不是引用原件路径：下游账本记的是缓存路径，使用者随后把文件改名或移走，
    已生成的证据链仍指向同一份字节。目标已存在但内容对不上这个 sha8 时拒绝覆盖——
    那会让 LOCAL-<sha8> 挂到另一篇文献上，等于把证据链接错原文。
    """
    sha = sha8(pdf)
    dst = cache_path_for(sha)
    if os.path.exists(dst):
        try:
            if sha8(dst) == sha:
                return dst, "reused"
        except OSError:
            pass
        return "", "conflict"
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    try:
        shutil.copyfile(pdf, dst)
    except OSError as e:
        return "", "copy_error:%s" % e.__class__.__name__
    if sha8(dst) != sha:
        fetch._rm(dst)
        return "", "copy_mismatch"
    return dst, "staged"


def check(d=None, stage_files=True):
    """逐份文件给四重校验结论（与网络侧同一套 fetch.inspect_file），不联网。

    stage_files=False 只读不写缓存：给 manifest 这类"只想要著录信息"的调用方用。
    """
    rows = []
    for pdf in pdf_files(d):
        meta = read_meta(pdf)
        sha = sha8(pdf)
        work = work_for(pdf, meta)
        path, note = stage(pdf) if stage_files else (cache_path_for(sha), "staged")
        chk = fetch.inspect_file(path) if (path and os.path.exists(path)) else \
            {"verdict": "error", "pages": 0, "text_len": 0, "bytes": os.path.getsize(pdf),
             "error": note if not path else "未复制到缓存"}
        rows.append({
            "file": os.path.relpath(pdf, d or INBOX).replace(os.sep, "/"),
            "work": PREFIX + sha, "sha8": sha, "stage": note,
            "path": path, "verdict": chk["verdict"], "pages": chk.get("pages", 0),
            "text_len": chk.get("text_len", 0), "bytes": chk.get("bytes", 0),
            "min_text": fetch.MIN_TEXT,
            "error": chk.get("error") or "",
            "title": work["title"], "title_from": work["litreview_local"]["title_from"],
            "year": work["publication_year"], "doi": work["doi"],
            "authors": _authors(meta),
            "journal": str(meta.get("journal") or "").strip(),
            "volume": str(meta.get("volume") or "").strip(),
            "issue": str(meta.get("issue") or "").strip(),
            "pages_cited": str(meta.get("pages") or "").strip(),
            "meta_error": meta.get("_meta_error") or "",
        })
    return rows


def _net_sizes(pool):
    """池内网络文献在缓存里的字节指纹：`{文件大小: [(池内编号, 路径)]}`。

    只用 size 分桶、不逐一打开——同尺寸才值得算一次 sha8。本地条目（`local://`）不进这个表：
    它们的落点本来就由内容哈希决定，比对自已等于 `wid in pool` 那条检查。
    """
    idx = {}
    for wid, e in pool.items():
        url = gate.pdf_url((e or {}).get("work") or {})
        if not url or url.startswith(gate.LOCAL_SCHEME):
            continue
        p = fetch._path(url, ".pdf")
        try:
            size = os.path.getsize(p)
        except OSError:
            continue
        idx.setdefault(size, []).append((wid, p))
    return idx


def merge_into(pool, d=None):
    """把文件夹里的文献并进候选池，返回 (并了几条, 未并入的 `编号#原因`)。

    三件事必须在这里做，而不是留给下游：
    1. **同 DOI 去重**——网络切片里已经有这篇、文件夹里又放一份，池子就会把它当成两个
       独立来源，综述里同一项发现被计入两遍；
    2. **同字节去重**——侧车没写 DOI 时（使用者大多不写）第 1 条形同不存在，而同一篇论文
       从出版商站点和本地文件夹拿到的是同一份字节：按内容寻址的 sha8 兜住这种重复；
    3. **把字节铺进缓存**（`stage`）——`review.judge` 只认 `cache_path()` 找不找得到文件，
       不铺就一律 `not_cached` 降档，"自备文献升到原文级"就落空了。缓存落点已存在但
       内容对不上这个 sha8（`conflict`）时**不并入**：那会把证据链挂到另一篇文献上。

    冷启动：文件夹里没有 PDF 时一个文件都不 stat，池子与纯切片逐条一致。
    """
    have = set()
    for e in pool.values():
        doi = _norm_doi((e.get("work") or {}).get("doi"))
        if doi:
            have.add(doi)
    added, skipped = 0, []
    files = pdf_files(d)
    idx = _net_sizes(pool) if files else {}
    for pdf in files:
        w = work_for(pdf)
        wid = w["id"]
        if wid in pool:
            continue
        if w["doi"] and w["doi"] in have:
            skipped.append(wid + "#same_doi")
            continue
        sha = wid[len(PREFIX):]
        dup = next((wid2 for wid2, p in idx.get(os.path.getsize(pdf), ())
                    if sha8(p) == sha), "")
        if dup:
            skipped.append(wid + "#same_bytes:" + dup)
            continue
        path, note = stage(pdf)
        if not path:
            skipped.append(wid + "#stage_" + note)
            continue
        pool[wid] = {"work": w, "sides": {"local"}}
        if w["doi"]:
            have.add(w["doi"])
        added += 1
    return added, skipped


def manifest(d=None):
    """给成稿后处理用的参考文献元数据：LOCAL-* 不在 OpenAlex 里，只能离线著录。"""
    out = []
    for r in check(d, stage_files=False):
        out.append({"work": r["work"], "title": r["title"], "authors": r["authors"],
                    "year": r["year"], "journal": r["journal"], "volume": r["volume"],
                    "issue": r["issue"], "pages": r["pages_cited"], "doi": r["doi"],
                    "verdict": r["verdict"]})
    return out


def render_report(rows):
    L = ["# 自备文献文件夹检查：%s" % INBOX, ""]
    if not rows:
        L += ["文件夹里没有 PDF。管线照常按网络切片跑，本通道对结果零影响。", ""]
        return "\n".join(L)
    L.append("| 文件 | 编号 | 四重校验 | 页数 | 正文字数 | 标题来源 | 年份 | DOI |")
    L.append("| --- | --- | --- | --- | --- | --- | --- | --- |")
    for r in rows:
        L.append("| %s | %s | %s | %d | %d | %s | %s | %s |" % (
            r["file"], r["work"], r["verdict"], r["pages"], r["text_len"],
            r["title_from"], r["year"] or "—", r["doi"] or "—"))
    ok = [r for r in rows if r["verdict"] == "ok" and r["text_len"] >= fetch.MIN_TEXT]
    L += ["", "全文档 %d/%d；其余按档位只允许结论级转述或只进参考文献。" % (len(ok), len(rows)), ""]
    for r in rows:
        if r["stage"] not in ("staged", "reused"):
            L.append("- %s：入缓存失败（%s），不进证据链。" % (r["file"], r["stage"]))
        elif r["verdict"] != "ok":
            L.append("- %s：%s（页数 %d、正文 %d 字，门槛 %d），降档处理。" % (
                r["file"], r["verdict"], r["pages"], r["text_len"], fetch.MIN_TEXT))
        if r["meta_error"]:
            L.append("- %s：侧车元数据读不出（%s），这一条按无著录信息处理。" % (
                r["file"], r["meta_error"]))
        elif r["title_from"] == "filename":
            L.append("- %s：侧车没写 title，这一条用文件名当标题，著录前请补 `<名>.meta.json`。"
                     % r["file"])
    return "\n".join(L).rstrip() + "\n"


def run(d=None, as_json=False, quiet=False):
    rows = check(d)
    if as_json:
        print(json.dumps(rows, ensure_ascii=False, indent=1))
    else:
        text = render_report(rows)
        if not quiet:
            print(text)
    return rows
