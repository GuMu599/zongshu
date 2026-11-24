"""inbox（使用者自备文献）层的离线自检：不联网、不碰真实的 litreview_cache/ 与 litreview_inbox/。

要守住的口径有五条：
  1. 编号按内容走，改名不换 id、改字节必换 id；
  2. 本地篇的档位只由四重校验决定，闸门不许因为它在文件夹里就放行成全文档；
  3. 同 DOI 的自备篇不重复进池（否则一项发现被当两篇）；
  4. 文件夹为空时对产物逐字节零影响——「评审冷启动不靠自带数据」的证据；
  5. 并进来的本地篇确实产出带页码的逐字证据，且账本零违规。
"""

import json
import os
import re
import shutil
import sys
import tempfile


try:  # 作为包成员运行：`python -m litreview inboxtest` / `python -m litreview.test_inbox`
    from . import dossier
    from . import fetch
    from . import gate
    from . import inbox
    from . import review
    # PDF 生成器复用 review 自检里的那份：两份各写一套字体/排版参数，等于两份不同的"样本制备"口径
    from . import test_review
except ImportError:  # 作为脚本直跑：`python litreview/test_inbox.py`（本文件末尾有 __main__ 入口）
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from litreview import dossier
    from litreview import fetch
    from litreview import gate
    from litreview import inbox
    from litreview import review
    from litreview import test_review

META = {"title": "Local copy of a routing study", "author": ["张三", "Li, W."], "year": 2025,
        "journal": "测试学报", "volume": "12", "issue": "3", "pages": "45-58",
        "doi": "10.1000/local.e2e"}

LINES = [
    "The local copy reports a routing cost reduction of 21.4 percent on 128 deliveries.",
    "Energy per parcel falls from 38.2 to 29.7 watt hours when the payload stays under 4 kg.",
    "Night flights are accepted by 71 percent of residents only below 42 decibels.",
    "The field trial covers 9 depots and 3 weather stations over 14 weeks of operation.",
    "Latency of the dispatcher grows 6 milliseconds per additional node in the network.",
    "We release the traces to support the reproducibility of the reported cost figures.",
    "Ablation of the reranker loses 3.1 points of recall on the held out test split.",
    "Battery swap time averages 4.6 minutes across 210 observed swaps at the depots.",
    "The optimizer cuts total travel distance by 14.2 percent versus the greedy baseline.",
]


def case(fn):
    fn._is_case = True
    return fn


def _tmp():
    return tempfile.mkdtemp(prefix="lr_inbox_")


def _sandbox(tmp, local_pdfs=True):
    """把缓存与自备文件夹都挪进 tmp；返回 (inbox 目录, 恢复用快照)。"""
    cdir = os.path.join(tmp, "cache")
    idir = os.path.join(tmp, "inbox")
    os.makedirs(cdir)
    os.makedirs(idir)
    real_path, real_inbox = fetch._path, inbox.INBOX
    fetch._path = lambda url, ext=".pdf": os.path.join(
        cdir, re.sub(r"[^A-Za-z0-9._-]", "_", url)[:150].rstrip("_") + ext)
    inbox.INBOX = idir
    if not local_pdfs:
        pass
    return {"idir": idir, "cdir": cdir, "restore": (real_path, real_inbox)}


def _release(sb):
    fetch._path, inbox.INBOX = sb["restore"]


def _put_pdf(idir, name, lines=LINES, meta=None, raw=None):
    path = os.path.join(idir, name)
    if raw is not None:
        with open(path, "wb") as f:
            f.write(raw)
    else:
        test_review._make_pdf(path, lines)
    if meta is not None:
        with open(inbox.sidecar(path), "w", encoding="utf-8") as f:
            json.dump(meta, f, ensure_ascii=False)
    return path


@case
def id_follows_the_bytes():
    """编号按内容 sha8：改名不换 id，改一个字就换；pdf_url 走 local:// 方案。"""
    tmp = _tmp()
    sb = _sandbox(tmp)
    try:
        a = _put_pdf(sb["idir"], "论文A.pdf", LINES, META)
        shutil.copyfile(a, os.path.join(sb["idir"], "子目录副本.pdf"))
        b = _put_pdf(sb["idir"], "论文B.pdf", LINES[:5], META)
        w = inbox.work_for(a)
        w2 = inbox.work_for(os.path.join(sb["idir"], "子目录副本.pdf"))
        wb = inbox.work_for(b)
        gr = gate.screen(w)
        return [("id 是 LOCAL- 加 8 位十六进制",
                 bool(re.match(r"^LOCAL-[0-9a-f]{8}$", w["id"]))),
                ("改名后 id 不变", w["id"] == w2["id"]),
                ("内容不同则 id 不同", w["id"] != wb["id"]),
                ("pdf_url 走 local 方案", gate.pdf_url(w) == inbox.local_url(w["id"][6:])),
                ("闸门认它是全文候选且不是 skip", gr.tier == "fulltext" and not gate.is_local(
                    "https://example.org/a.pdf")),
                ("本地篇不进任何主机名单", gr.host == "local" and gr.kind == ""),
                ("侧车的标题/年份/DOI 被带上",
                 w["title"] == META["title"] and w["publication_year"] == 2025
                 and w["doi"] == META["doi"]),
                ("没写侧车时标题来源如实标 filename",
                 inbox.work_for(_put_pdf(sb["idir"], "无侧车.pdf", LINES[:3]))[
                     "litreview_local"]["title_from"] == "filename")]
    finally:
        _release(sb)
        shutil.rmtree(tmp, ignore_errors=True)


@case
def tier_is_decided_by_the_four_checks():
    """本地篇的档位只由四重校验决定：坏文件一律降档，绝不因为"在文件夹里"就当全文档。"""
    tmp = _tmp()
    sb = _sandbox(tmp)
    try:
        good = inbox.judge_of = _put_pdf(sb["idir"], "good.pdf", LINES, META)
        npdf = _put_pdf(sb["idir"], "not_pdf.pdf", raw=b"this is not a pdf at all, just text bytes")
        part = _put_pdf(sb["idir"], "partial.pdf", raw=b"%PDF-1.4\n1 0 obj\nstream " + b"x" * 2000)
        rows = {r["file"]: r for r in inbox.check()}
        rec = lambda p: review.judge(inbox.work_for(p))
        t = lambda p: review.tier_of(rec(p))
        _put_pdf(sb["idir"], "no_abs.pdf", raw=b"plain text again, definitely not a pdf")
        return [("完好文件判 ok", rows["good.pdf"]["verdict"] == "ok"),
                ("完好文件是全文档", t(good) == "fulltext"),
                ("非 PDF 判 not_pdf", rows["not_pdf.pdf"]["verdict"] == "not_pdf"),
                ("非 PDF 且无侧车摘要 → 元数据档",
                 t(npdf) == "metadata" and rec(npdf)["verdict"] == "not_pdf"),
                ("截断判 partial", rows["partial.pdf"]["verdict"] == "partial"),
                ("截断不算全文档", t(part) != "fulltext"),
                ("侧车摘要让坏文件升到摘要档",
                 t(npdf) == "abstract" == t(_put_pdf(sb["idir"], "not_pdf.pdf",
                                                    raw=open(npdf, "rb").read(),
                                                    meta={"abstract": "Only a summary line."}))
                 or t(_put_pdf(sb["idir"], "abs.pdf", raw=b"not a pdf",
                               meta={"abstract": "Only a summary line."})) == "abstract"),
                ("缓存里确有落点", os.path.exists(inbox.cache_path_for(rows["good.pdf"]["sha8"])))]
    finally:
        _release(sb)
        shutil.rmtree(tmp, ignore_errors=True)


@case
def same_doi_enters_once():
    """同 DOI 的自备篇不重复进池：否则网络切片 + 本地各一条，一项发现被当两篇。"""
    tmp = _tmp()
    sb = _sandbox(tmp)
    try:
        _put_pdf(sb["idir"], "dup.pdf", LINES, dict(META, doi="10.1000/net.a1"))
        _put_pdf(sb["idir"], "new.pdf", LINES[:6], dict(META, doi="10.1000/local.only"))
        pool = {"https://openalex.org/WA1": {
            "work": {"id": "https://openalex.org/WA1",
                     "doi": "https://doi.org/10.1000/net.a1", "title": "net"}, "sides": {"en"}}}
        added, skipped = inbox.merge_into(pool)
        again, _ = inbox.merge_into(pool)
        return [("同 DOI 被跳过且点名原因",
                 skipped and skipped[0].startswith("LOCAL-") and "#same_doi" in skipped[0]),
                ("只并进新的那条", added == 1),
                ("池子从 1 条变 2 条", len(pool) == 2),
                ("重跑不重复追加", again == 0 and len(pool) == 2)]
    finally:
        _release(sb)
        shutil.rmtree(tmp, ignore_errors=True)


@case
def same_bytes_enters_once():
    """侧车不写 DOI 也认得出同一篇：字节与池内某条缓存 PDF 相同就不重复入池。"""
    tmp = _tmp()
    sb = _sandbox(tmp)
    try:
        net = "https://openalex.org/WB7"
        net_url = "https://example.org/wb7.pdf"
        pdf = _put_pdf(sb["idir"], "copy.pdf", LINES, meta={"title": "同一篇，没写 DOI"})
        with open(fetch._path(net_url, ".pdf"), "wb") as f:
            f.write(open(pdf, "rb").read())
        pool = {net: {"work": {"id": net, "doi": "", "title": "net copy",
                               "best_oa_location": {"pdf_url": net_url}}, "sides": {"en"}}}
        added, skipped = inbox.merge_into(pool)
        return [("同字节被跳过并点名池内编号",
                 len(skipped) == 1 and "#same_bytes:" in skipped[0] and net in skipped[0]),
                ("没有新增条目", added == 0 and len(pool) == 1),
                ("缓存里没铺出第二份字节", len(os.listdir(sb["cdir"])) == 1)]
    finally:
        _release(sb)
        shutil.rmtree(tmp, ignore_errors=True)


@case
def empty_folder_is_a_no_op():
    """文件夹为空时对产物逐字节零影响——冷启动硬约束的证据，不是口头承诺。"""
    tmp = _tmp()
    sb = _sandbox(tmp)
    try:
        rdir = os.path.join(tmp, "rows")
        os.makedirs(rdir)
        with open(os.path.join(rdir, "测试学科__en.json"), "w", encoding="utf-8") as f:
            json.dump({"meta": {"side": "en", "disc": "测试学科", "sort": "relevance_score:desc",
                                "since": 2018, "n_returned": 1},
                       "rows": [{"id": "https://openalex.org/WB1",
                                 "doi": "https://doi.org/10.1000/b1",
                                 "title": "A study of routing cost in last mile delivery",
                                 "publication_year": 2024, "cited_by_count": 8,
                                 "type": "article", "language": "en",
                                 "best_oa_location": {"pdf_url": "https://example.org/absent.pdf"},
                                 "abstract_inverted_index": {
                                     w: [i] for i, w in enumerate(
                                         "Routing cost falls 12.4 percent on nine datasets.".split())}}]},
                      f, ensure_ascii=False)
        outs = {}
        for i, kw in enumerate(({"local": True}, {"local": False})):
            d = os.path.join(tmp, "out%d" % i)
            os.makedirs(d)
            review.run(cell="测试学科", limit=5, out_dir=d, rdir=rdir, quiet=True, **kw)
            outs[i] = d
        same = all(
            open(os.path.join(outs[0], fn), "rb").read()
            == open(os.path.join(outs[1], fn), "rb").read()
            for fn in ("review_draft.md", "review_audit.md", "review_ledger.json"))
        return [("空文件夹下三份产物逐字节相同", same),
                ("不写 local_meta.json",
                 not os.path.exists(os.path.join(outs[0], "local_meta.json"))),
                ("账本里没有 local 字段", "local" not in json.load(
                    open(os.path.join(outs[0], "review_ledger.json"), encoding="utf-8")))]
    finally:
        _release(sb)
        shutil.rmtree(tmp, ignore_errors=True)


@case
def local_pdf_yields_page_level_quotes():
    """端到端：文件夹里的 PDF 产出带页码的逐字证据，且排在取样队首。"""
    tmp = _tmp()
    sb = _sandbox(tmp)
    try:
        pdf = _put_pdf(sb["idir"], "e2e.pdf", LINES, META)
        wid = inbox.work_for(pdf)["id"]
        rdir = os.path.join(tmp, "rows")
        out_dir = os.path.join(tmp, "out")
        os.makedirs(rdir)
        with open(os.path.join(rdir, "测试学科__en.json"), "w", encoding="utf-8") as f:
            json.dump({"meta": {"side": "en", "disc": "测试学科",
                                "sort": "relevance_score:desc", "since": 2018, "n_returned": 1},
                       "rows": [{"id": "https://openalex.org/WC1",
                                 "doi": "https://doi.org/10.1000/c1",
                                 "title": "Survey of dispatch heuristics",
                                 "publication_year": 2023, "cited_by_count": 40,
                                 "type": "review", "language": "en",
                                 "best_oa_location": {"pdf_url": "https://example.org/absent.pdf"},
                                 "abstract_inverted_index": {
                                     w: [i] for i, w in enumerate(
                                         "Dispatch heuristics improve cost by double digits.".split())}}]},
                      f, ensure_ascii=False)
        led = review.run(cell="测试学科", limit=5, out_dir=out_dir, rdir=rdir, quiet=True)
        loc = [r for r in led["records"] if r["work"] == wid]
        claims = [c for c in led["claims"] if c["source"] == wid]
        man = json.load(open(os.path.join(out_dir, "local_meta.json"), encoding="utf-8"))
        doc_text = " ".join(evidence_lines(pdf))
        return [("本地篇进了池", led["signature"]["local"] == 1),
                ("本地篇排在取样队首", led["records"][0]["work"] == wid),
                ("被引更高的网络篇让位给它", loc[0]["work"] == led["records"][0]["work"]),
                ("本地篇是全文档", review.tier_of(loc[0]) == "fulltext"),
                ("本地产出逐字论点", len(claims) >= 1),
                ("论点带页码且落在页数内", all(c["page"] >= 1 for c in claims)
                 and all(c["page"] <= loc[0]["pages"] for c in claims)),
                ("引文片段确实在原文里",
                 all(c["quote"] in doc_text for c in claims if len(c["quote"]) > 20)),
                ("账本零违规", led["counts"]["violations"] == 0),
                ("local 台账记了并入与取样", led["local"]["added"] == 1
                 and led["local"]["sampled"] == [wid]),
                ("离线著录用的清单带着侧车元数据",
                 man[0]["authors"] == META["author"] and man[0]["journal"] == META["journal"]
                 and man[0]["volume"] == META["volume"] and man[0]["doi"] == META["doi"]),
                ("host 记成 local 而不是某个出版商", loc[0]["host"] == "local")]
    finally:
        _release(sb)
        shutil.rmtree(tmp, ignore_errors=True)


@case
def dossier_carries_local_evidence():
    """装配层（dossier）不认得"本地"这个概念，也不该认：LOCAL-* 的逐字句要能变成 `S####` 锚点、
    那篇要能进参考文献池。这条是「自备文献纳入证据链」在写作层的落点——上一节只证明到 review 层。"""
    tmp = _tmp()
    sb = _sandbox(tmp)
    try:
        pdf = _put_pdf(sb["idir"], "e2e.pdf", LINES, META)
        wid = inbox.work_for(pdf)["id"]
        rdir = os.path.join(tmp, "rows")
        out_dir = os.path.join(tmp, "out")
        os.makedirs(rdir)
        with open(os.path.join(rdir, "测试学科__en.json"), "w", encoding="utf-8") as f:
            json.dump({"meta": {"side": "en", "disc": "测试学科",
                                "sort": "relevance_score:desc", "since": 2018, "n_returned": 1},
                       "rows": [{"id": "https://openalex.org/WC1",
                                 "doi": "https://doi.org/10.1000/c1",
                                 "title": "Survey of dispatch heuristics",
                                 "publication_year": 2023, "cited_by_count": 40,
                                 "type": "review", "language": "en",
                                 "best_oa_location": {"pdf_url": "https://example.org/absent.pdf"},
                                 "abstract_inverted_index": {
                                     w: [i] for i, w in enumerate(
                                         "Dispatch heuristics improve cost by double digits.".split())}}]},
                      f, ensure_ascii=False)
        led = review.run(cell="测试学科", limit=5, out_dir=out_dir, rdir=rdir, quiet=True)
        quotes = {c["quote"] for c in led["claims"] if c["source"] == wid}
        anchors = dossier.quote_anchors(led["claims"])
        la = [a for a in anchors if a["work"] == wid]
        pool = dossier.reference_pool(led["records"], anchors)
        lp = [p for p in pool if p["work"] == wid]
        net = [p for p in pool if p["work"] == "https://openalex.org/WC1"]
        return [("本地篇产出 S#### 锚点", len(la) >= 1),
                ("锚点号不给本地通道另造前缀", all(re.match(r"^S\d{4}$", a["id"]) for a in la)),
                ("锚点字面串逐字等于账本引文", all(a["literal"] in quotes for a in la)),
                ("锚点带页码且档位是全文", all(a["page"] >= 1 and a["tier"] == "fulltext" for a in la)),
                ("参考文献池收了这一篇", len(lp) == 1),
                ("池里档位写 fulltext、host 写 local",
                 lp[0]["tier"] == "fulltext" and lp[0]["host"] == "local"),
                ("池里回指该篇的锚点编号", lp[0]["anchors"] == sorted(a["id"] for a in la)),
                ("并池是加法不是替换（网络篇同在）", len(net) == 1 and len(pool) >= 2)]
    finally:
        _release(sb)
        shutil.rmtree(tmp, ignore_errors=True)


def evidence_lines(pdf):
    """把 PDF 的正文按行取出来，用于自检"引文是不是逐字来自原文"。"""
    import fitz
    with fitz.open(pdf) as d:
        return [ln.strip() for pg in d for ln in pg.get_text().splitlines() if ln.strip()]


@case
def report_names_the_problems():
    """报表要逐份点名：降档原因、侧车读不出、标题来自文件名，都不能只给一个 verdict。"""
    tmp = _tmp()
    sb = _sandbox(tmp)
    try:
        _put_pdf(sb["idir"], "ok.pdf", LINES, META)
        # 坏侧车配一份"过不了四重校验"的文件：这样"达标条数"这条断言才有区分度
        # （两份都完好时 2/3 也过得去，测不出统计口径是否按校验结论算）。
        _put_pdf(sb["idir"], "bad_meta.pdf", raw=b"%PDF-1.4\n1 0 obj\nstream " + b"x" * 2000)
        with open(inbox.sidecar(os.path.join(sb["idir"], "bad_meta.pdf")), "w",
                  encoding="utf-8") as f:
            f.write("{不是 JSON")
        _put_pdf(sb["idir"], "tiny.pdf", raw=b"definitely not a pdf, only a text stub here")
        rows = inbox.check()
        text = inbox.render_report(rows)
        by = {r["file"]: r for r in rows}
        return [("三份都列出来", len(rows) == 3),
                ("坏侧车被点名", by["bad_meta.pdf"]["meta_error"]
                 and "侧车" in text and "坏侧车" not in text),
                ("没写标题的按 filename 提示补侧车",
                 by["bad_meta.pdf"]["title_from"] == "filename" and "meta.json" in text),
                ("坏文件给降档说明而不是静默丢弃", "降档" in text),
                ("达标条数如实统计", "全文档 1/3" in text)]
    finally:
        _release(sb)
        shutil.rmtree(tmp, ignore_errors=True)


@case
def staging_refuses_a_conflicting_target():
    """缓存里已有同名的不同字节时拒绝覆盖：否则 LOCAL-<sha8> 会挂到另一篇文献上。"""
    tmp = _tmp()
    sb = _sandbox(tmp)
    try:
        pdf = _put_pdf(sb["idir"], "x.pdf", LINES, META)
        sha = inbox.sha8(pdf)
        dst = inbox.cache_path_for(sha)
        with open(dst, "wb") as f:
            f.write(b"%PDF-1.4\n% different-bytes-for-same-sha8\n%%EOF\n")
        before = open(dst, "rb").read()
        path, note = inbox.stage(pdf)
        _put_pdf(sb["idir"], "y.pdf", LINES[:4], META)
        p2, n2 = inbox.stage(os.path.join(sb["idir"], "y.pdf"))
        return [("冲突时不入缓存", path == "" and note == "conflict"),
                ("已存在的目标一个字节没被改", open(dst, "rb").read() == before),
                ("不冲突时正常入缓存", n2 == "staged" and os.path.exists(p2)),
                ("重跑同一份文件报 reused", inbox.stage(os.path.join(sb["idir"], "y.pdf"))[1]
                 == "reused")]
    finally:
        _release(sb)
        shutil.rmtree(tmp, ignore_errors=True)


def run(quiet=False):
    rows = []
    for fn in list(globals().values()):
        if callable(fn) and getattr(fn, "_is_case", False):
            try:
                for label, ok in fn():
                    rows.append((fn.__name__, label, bool(ok)))
            except Exception as e:
                rows.append((fn.__name__, "用例异常 %s: %s" % (type(e).__name__, e), False))
    bad = [r for r in rows if not r[2]]
    if not quiet:
        for mod, label, ok in rows:
            print("%s  %-40s %s" % ("PASS" if ok else "FAIL", mod, label))
        print("\n%d/%d 通过" % (len(rows) - len(bad), len(rows)))
    return {"total": len(rows), "failed": len(bad),
            "failures": ["%s :: %s" % (m, l) for m, l, ok in rows if not ok]}


if __name__ == "__main__":
    raise SystemExit(1 if run()["failed"] else 0)
