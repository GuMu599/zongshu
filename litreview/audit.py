"""目标验收审计：把任务书里每条硬性要求变成可重跑的磁盘证据检查。

只读、不发网络请求。用法：
    python -m litreview audit            # 检查当前已有产物
    python -m litreview audit --full     # 额外要求 30+ 学科中英双列全部落盘

判定标准来自产物本身而不是记忆："四重校验"是拿 verdict=ok 的样本文件重新跑一遍
`fetch.inspect_file`；"闸门前置"是把全部样本的下载 URL 主机与闸门黑名单求交集；
"四类不合并"靠 `fetchtest` 的合成 PDF 现跑一遍。矩阵再好看也只是自述，这些能复核。
"""

import json
import os
import re
import subprocess
from urllib.parse import urlparse

from . import config as C
from . import disciplines as D
from . import evidence
from . import fetch
from . import fetchtest
from . import gate
from . import inbox
from . import sweep
from . import verify

MIN_CHARS = fetch.MIN_TEXT


def _chk(name, ok, ev):
    return {"name": name, "ok": bool(ok), "evidence": ev}


def _samples(st):
    for key, r in st.items():
        for s in r.get("samples") or []:
            yield key, s


def check_fourfold(st):
    """重验 verdict=ok 的每个文件，按通道分两套等价校验：

    PDF 通道 = magic / EOF / 页数 / 正文字数四项缺一不可；
    XML 通道（Europe PMC fullTextXML，PMC 正文的正确入口）没有 `%PDF` 头、也没有"页"这个
    物理概念，它的等价四项是：整篇收完 / 能解析出可定位的节 / 正文字数达标。
    把 XML 当 PDF 判会造出假失败（实测 3 条 PMC 全文被误判 magic=False pages=0）。
    """
    tot = miss_file = bad = xml_tot = 0
    worst = []
    for key, s in _samples(st):
        if s.get("verdict") != "ok":
            continue
        tot += 1
        p = s.get("path") or ""
        if not p or not os.path.exists(p):
            miss_file += 1
            worst.append("%s 文件缺失 %s" % (key, p[-40:]))
            continue
        chk = fetch.inspect_file(p)
        if s.get("route") == "xml" or p.endswith(".xml"):
            xml_tot += 1
            try:
                doc = evidence.load_xml(p)
                n_sec = doc.n_pages
            except Exception as e:
                n_sec = 0
                worst.append("%s XML 解析失败 %s" % (key, type(e).__name__))
            if not (chk["complete"] and n_sec > 0 and chk["text_len"] >= MIN_CHARS):
                bad += 1
                worst.append("%s %s eof=%s 节数=%s chars=%s" % (
                    key, chk["verdict"], chk["complete"], n_sec, chk["text_len"]))
            continue
        if not (chk["is_pdf"] and chk["complete"] and chk["pages"] > 0 and chk["text_len"] >= MIN_CHARS):
            bad += 1
            worst.append("%s %s magic=%s eof=%s pages=%s chars=%s" % (
                key, chk["verdict"], chk["is_pdf"], chk["complete"], chk["pages"], chk["text_len"]))
    return tot, miss_file, bad, worst, xml_tot


def check_gate_before_download(st):
    """闸门前置这件事不能只靠"本轮样本没命中黑名单"——缓存文件名就是 URL 的脱敏形式
    （主机名原样保留，只有斜杠和问号被换掉），所以历史上只要对黑名单主机发过一次成功
    下载，目录里就一定留痕。EXPECT_HTML 里的主机同理：它们只能以 XML 形式落地。"""
    hit = []
    cells_with_skip = 0
    reasons = {}
    for key, r in st.items():
        if r.get("gate_skip"):
            cells_with_skip += 1
            for k, v in r["gate_skip"].items():
                reasons[k] = reasons.get(k, 0) + v
        for s in r.get("samples") or []:
            h = urlparse(s.get("url") or "").netloc
            if h in gate.BLOCKED:
                hit.append("%s -> %s" % (key, h))
    files = sorted(os.listdir(C.CACHE)) if os.path.isdir(C.CACHE) else []
    dirty = sorted({h for n in files for h in gate.BLOCKED if h in n})
    html_as_pdf = sorted({h for n in files if n.endswith(".pdf") for h in gate.EXPECT_HTML if h in n})
    return hit, cells_with_skip, reasons, files, dirty, html_as_pdf


def check_labels(st):
    """判定标签只能落在六类里，且四类失败各自独立计数（不做任何归并）。"""
    keys = set()
    for r in st.values():
        keys |= set((r.get("verdicts") or {}).keys())
    illegal = sorted(keys - set(fetch.VERDICTS))
    kept = sorted(k for k in keys if k in ("blocked", "not_pdf", "partial", "scanned"))
    return illegal, kept


def check_provenance(st):
    need = ("sort", "n", "sampled", "sampled_fresh", "signature", "ts", "per_page",
            "nominal_pdf_pct", "gate_skip_pct", "reach_pct", "fulltext_share_pct", "abstract_pct")
    missing = []
    for key, r in st.items():
        gap = [f for f in need if f not in r]
        if gap:
            missing.append("%s 缺 %s" % (key, gap))
    return missing


def check_secrets():
    """凭证不得出现在任何交付产物里（key 与邮箱都按字面搜）。

    要扫的不止矩阵和日志：`sweep_state.json` 存了每条样本的 URL 与摘要，缓存文件名是 URL 的
    脱敏形式——只查人读得到的那张表，等于放任机器可读产物带 key。
    """
    needles = [x for x in (C.API_KEY, C.MAILTO) if x]
    files = [sweep.TABLE, sweep.LOG, sweep.REP, sweep.STATE]
    rd = sweep.ROWS_DIR
    if os.path.isdir(rd):
        files += [os.path.join(rd, f) for f in sorted(os.listdir(rd))[:6]]
    dirty = []
    for f in files:
        if not os.path.exists(f):
            continue
        try:
            txt = open(f, encoding="utf-8", errors="ignore").read()
        except OSError:
            continue
        for nd in needles:
            if nd in txt:
                dirty.append("%s 含 %s…" % (os.path.basename(f), nd[:6]))
    names = sorted(os.listdir(C.CACHE)) if os.path.isdir(C.CACHE) else []
    for n in names:
        for nd in needles:
            if nd in n:
                dirty.append("缓存文件名 %s… 含 %s…" % (n[:24], nd[:6]))
    return dirty, len(files) + len(names)


def check_inbox_private():
    """自备文献通道的两条硬约束：使用者的 PDF 不进版本库、`.gitignore` 规则还在。

    入库就等于把"某个人 downloaded 的文献"变成仓库体积与他人的下载痕迹；
    `.gitignore` 规则被删则下一份 PDF 会静默进 git，两者都得有机检。
    """
    bad, how = [], ""
    gi = os.path.join(C.ROOT, ".gitignore")
    txt = open(gi, encoding="utf-8", errors="ignore").read() if os.path.exists(gi) else ""
    if "litreview_inbox/*" not in txt:
        bad.append(".gitignore 缺少 litreview_inbox/* 规则")
    how = "gitignore 规则 %s" % ("在" if "litreview_inbox/*" in txt else "缺")
    try:
        r = subprocess.run(["git", "ls-files", "-z", inbox.INBOX], cwd=C.ROOT,
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode != 0:
            return bad + ["git ls-files 失败：%s" % (r.stderr or "").strip()[:80]], how
        tracked = [p for p in (r.stdout or "").split("\0") if p]
        leak = [p for p in tracked if not p.replace("\\", "/").endswith("README.md")]
        if leak:
            bad.append("版本库里出现自备文献文件：%s" % leak[:4])
        how += "；已跟踪 %d 个（只允许 README）" % len(tracked)
    except OSError as e:
        bad.append("git 不可用，无法证明未入库：%s" % e)
    return bad, how


def check_slices_no_abstract():
    """网络检索切片不得带顶层 `abstract` 字段。

    `gate.abstract_text()` 在倒排缺失时兜底读 `work["abstract"]`，这条兜底只为自备文献的
    侧车元数据服务。一旦 OpenAlex 的 select 字段表加上 abstract（或有人改了切片形状），
    摘要档就会在没读全文的情况下静默扩量——所以兜底的"不影响网络侧档位"必须机检，不能靠记忆。
    """
    files = []
    if os.path.isdir(sweep.ROWS_DIR):
        files = [os.path.join(sweep.ROWS_DIR, f) for f in sorted(os.listdir(sweep.ROWS_DIR))
                 if f.endswith(".json")]
    n_rows, offenders = 0, []
    for f in files:
        try:
            blob = json.load(open(f, encoding="utf-8"))
        except Exception:
            continue
        for row in blob.get("rows") or []:
            n_rows += 1
            if isinstance(row, dict) and (row.get("abstract") or "").strip():
                offenders.append("%s:%s" % (os.path.basename(f), str(row.get("id"))[-12:]))
    return offenders, len(files), n_rows


def run(full=False, audit_cells=10):
    st = sweep.load_state()
    checks = []

    discs = sorted({r.get("disc") for r in st.values() if r.get("disc")})
    both = sorted({d for d in discs if st.get("%s|en" % d) and st.get("%s|zh" % d)})
    # 登记层先自证"30+ 学科 × 中英"不是靠临时加学科凑数：每一科都得有中英两条检索式。
    reg_both = [d for d in D.DISCIPLINES if d.en and d.zh]
    unmeasured = [d.name for d in D.DISCIPLINES
                  if not (st.get("%s|en" % d.name) and st.get("%s|zh" % d.name))]
    checks.append(_chk(
        "覆盖 30+ 个专业学科方向 × 中英双语",
        (len(both) >= 30) if full else (len(reg_both) >= 30 and bool(both)),
        "登记且中英双列齐备的学科 %d 个；已实测 %d 格、双列齐全 %d 科；未测完 %d 科 %s%s" % (
            len(reg_both), len(st), len(both), len(unmeasured),
            unmeasured[:5], "…" if len(unmeasured) > 5 else "")))

    tot, miss_file, bad, worst, xml_tot = check_fourfold(st)
    checks.append(_chk(
        "所有下载经 magic/EOF/页数/正文四重校验", tot > 0 and not miss_file and not bad,
        "重验 verdict=ok 样本 %d 个（PDF 通道 %d 走 magic/EOF/页数/正文，XML 通道 %d 走完整/可解析节/正文）："
        "文件缺失 %d，四重校验不过 %d%s" % (
            tot, tot - xml_tot, xml_tot, miss_file, bad,
            ("；例：%s" % worst[0]) if worst else "")))

    ft_ok, ft_text, ft_n, ft_bad = fetchtest.run()
    illegal, kept = check_labels(st)
    checks.append(_chk(
        "失败严格分 blocked/not_pdf/partial/scanned 四类且不合并",
        ft_ok and not illegal and len(kept) >= 3,
        "合成用例 %d/%d 判定符合预期；真实样本里出现过的失败类 %s（其余类只有合成证据）；"
        "非法标签 %s" % (ft_n - ft_bad, ft_n, kept, illegal or "无")))

    hit, cells_skip, reasons, cached, dirty, html_as_pdf = check_gate_before_download(st)
    checks.append(_chk(
        "质量闸门前置于下载", not hit and not dirty and not html_as_pdf and cells_skip > 0,
        "全缓存 %d 个落地文件里主机属于黑名单 %s、属于已知返回 HTML 却存成 PDF %s；"
        "已下载样本命中黑名单 %d 条；%d 格有下载前剔除记录，累计原因 %s" % (
            len(cached), dirty or "无", html_as_pdf or "无", len(hit), cells_skip, reasons)))

    gap = check_provenance(st)
    checks.append(_chk(
        "报告中每个数字带口径（排序/样本量/缓存命中）", not gap,
        "%d 格口径字段齐全；缺字段 %d 格%s" % (len(st) - len(gap), len(gap), ("；" + gap[0]) if gap else "")))

    # 探针按判定版本分组：旧实现（拉丁字符阈值）造的 zh 行注定命中不了，
    # 那属于"待用 sweep --from-rows 统一复判"的存量，不能算当前实现的失败，
    # 但当前实现自己的行必须全中，否则 span 级证据这条就是空的。
    cur = [p for k, r in st.items() if r.get("impl") == fetch.IMPL
           for p in (r.get("span_probes") or [])]
    old = [p for k, r in st.items() if r.get("impl") != fetch.IMPL
           for p in (r.get("span_probes") or [])]
    cur_ok = sum(1 for p in cur if p.get("ok"))
    old_ok = sum(1 for p in old if p.get("ok"))
    checks.append(_chk(
        "span 级证据可定位到页", bool(cur) and cur_ok == len(cur),
        "当前判定版本(%s)的探针 %d/%d 取词页==命中页；旧版本存量 %d/%d 命中，"
        "待 sweep --from-rows 统一复判；重复命中页数见 coverage_matrix.txt 行内" %
        (fetch.IMPL, cur_ok, len(cur), old_ok, len(old))))

    rep = verify.selftest()
    checks.append(_chk(
        "校验器对构造的坏引文 100% 检出",
        not rep["missed"] and not rep["false_positives"] and not rep["kinds_unexercised"],
        "合成语料：%d/%d 类坏引文全检出=%s，误报=%s；未覆盖的类=%s" % (
            rep["kinds_exercised"], rep["kinds_defined"],
            rep["missed"] or "无", rep["false_positives"] or "无",
            rep["kinds_unexercised"] or "无")))

    cells = [k for k, r in st.items() if r.get("samples")]
    picks = (cells[:audit_cells] + [k for k in cells if k.endswith("|zh")][:audit_cells])[:audit_cells]
    rt_bad, rt_good = [], 0
    for k in picks:
        res = verify.realtest(st[k], k=5)
        if res["missed"] or res["false_positives"] or res["good_claims"] < 2:
            rt_bad.append("%s 漏=%s 误=%s good=%s" % (k, res["missed"], res["false_positives"],
                                                     res["good_claims"]))
        else:
            rt_good += 1
    checks.append(_chk(
        "校验器在真语料上同样不漏不误", picks and not rt_bad,
        "实跑 %d 格（%s）：全部通过 %d，异常 %d%s" % (
            len(picks), ",".join(p.split("|")[-1] for p in picks[:12]), rt_good, len(rt_bad),
            ("；" + rt_bad[0]) if rt_bad else "")))

    log = ""
    if os.path.exists(sweep.LOG):
        log = open(sweep.LOG, encoding="utf-8", errors="ignore").read()
    skips = len(re.findall("跳过", log))
    rowfiles = len(os.listdir(sweep.ROWS_DIR)) if os.path.isdir(sweep.ROWS_DIR) else 0
    checks.append(_chk(
        "sweep 逐科落盘、可断点续跑", bool(st) and rowfiles >= len(st) and (skips > 0 or full),
        "状态里 %d 格、原始检索切片 %d 份、日志中「同口径跳过」事件 %d 次" % (len(st), rowfiles, skips)))

    dirty, nf = check_secrets()
    checks.append(_chk("凭证不出现在交付产物里", not dirty,
                       "扫 %d 个产物文件未发现 api_key / mailto%s" % (nf, ("；违规：" + str(dirty)) if dirty else "")))

    bad_inbox, how_inbox = check_inbox_private()
    checks.append(_chk(
        "使用者自备文献（litreview_inbox/）不进版本库", not bad_inbox,
        "%s；违规 %s" % (how_inbox, bad_inbox or "无")))

    abs_off, n_files, n_rows = check_slices_no_abstract()
    checks.append(_chk(
        "网络切片不带 abstract 字段（摘要兜底只作用于自备文献）", not abs_off,
        "复算 %d 份检索切片、%d 条记录：带非空顶层 abstract %d 条%s" % (
            n_files, n_rows, len(abs_off), ("；例：%s" % abs_off[:3]) if abs_off else "")))

    L = ["", "=" * 96, "目标验收审计  （只读复算，不联网）  %s" % ("--full" if full else ""), "=" * 96]
    for c in checks:
        L.append("[%s] %s" % ("PASS" if c["ok"] else "FAIL", c["name"]))
        L.append("       %s" % c["evidence"])
    n_fail = sum(1 for c in checks if not c["ok"])
    L.append("-" * 96)
    L.append("结论：%d/%d 项通过%s" % (len(checks) - n_fail, len(checks),
                                   "" if not n_fail else "；未通过项见上"))
    return n_fail == 0, "\n".join(L)
