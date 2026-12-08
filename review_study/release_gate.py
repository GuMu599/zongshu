"""发布闸：把《大赛对接_要求差距与接入方案》§4.4 的机器断言长成被调用的代码。

三个子命令（仓库根运行，需 PYTHONIOENCODING=utf-8 PYTHONPATH=.）：

  record   --theme <主题>         作者机：跑全量严格闸 verify.audit(..., strict=True)，
                                    把结论与参与判定的缓存文件哈希写进 gate_record.json
  manifest --theme <主题>         构建期：给发布集与构建输入算 sha256，写 web/build_manifest.json
  check    --theme <主题>         **两种环境都能跑**：只读字节与已落盘的闸门结论，
                                    不碰 PDF 缓存——干净克隆复算的就是这一条
  check-site                     检查只含首页和空白阅读模板的静态发布站点

为什么要拆成 record / check：全量 strict 需要 1.02 GB 原文缓存，换一台机器没有缓存时
verify.audit 在没有原文缓存时会报告尚未下载的引文。所以作者机跑 record
并随仓提交结论记录，克隆态跑 check 复算「记录自洽 + 发布集字节相符」，而不是重跑 170 条。

退出码：0 = 全部断言成立；1 = 有断言不成立（拒绝发布）；3 = 输入缺失（区分"闸坏了"与"没数据"）。

本文件是判据的**唯一消费方**：README/requirements 存在性、清单字节相符、闸门结论自洽、
QA 戳（rules/run_at/sha256 三件一起判）、发布集形态扫描（路径/凭证/二进制/第三方工具名）、
每条论点必须带引文、草稿统计不许手填、交付形态（除最终文章 Word 与 web/ 例外不许有导出物）
——都从这里判，不在别处再写第二份。
"""

import argparse
import collections
import datetime as dt
import hashlib
import json
import os
import re
import sys

try:  # 作为包成员被 import：`import review_study.release_gate`
    from review_study import qa_rules
except ImportError:  # 作为脚本直跑：`python review_study/release_gate.py`
    import qa_rules

if not __package__:  # 脚本直跑时把仓库根挂上 sys.path：`record` 子命令要 import litreview
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

RELEASE = ("draft.json", "anchors.json", "extract.json", "article.md")
RELEASE_DIRKEY = {"draft.json": "dossier", "anchors.json": "dossier",
                  "article.md": "dossier", "extract.json": "extract"}
PATH_FORMS = (
    ("盘符绝对路径", re.compile(r"[A-Za-z]:\\")),
    ("file 协议", re.compile(r"file://")),
    ("POSIX 家目录", re.compile(r"(^|[\s\"'(])/Users/|(^|[\s\"'(])/home/")),
    ("缓存目录名", re.compile(r"litreview_cache")),
    ("本地通道痕迹", re.compile(r"local://|litreview_inbox|LOCAL-[0-9a-f]{8}")),
    ("凭证形态", re.compile(r"OPENALEX|sk-[A-Za-z0-9]{8,}|-----BEGIN")),
)
TOOL_FORMS = re.compile(r"DeepSeek|ChatGPT|GPT-[0-9]|Claude|Gemini", re.I)
BINARY_EXT = (".docx", ".pdf", ".zip", ".qoder.site")
SITE_TEXT_EXT = (".html", ".htm", ".js", ".css", ".md", ".txt", ".json")


def read_canon(path):
    """发布集指纹一律走 canon_bytes：作者机 CRLF、克隆态检出 LF，
    同一份内容两种字节。行尾不参与指纹，清单才可能在评审机上复算成立。"""
    with open(path, "rb") as fh:
        return qa_rules.canon_bytes(fh.read())


def sha256_file(path):
    return hashlib.sha256(read_canon(path)).hexdigest()


def sha256_raw(path):
    """缓存 PDF 的指纹保持原始字节：那些文件不在仓库里，行尾归一化只会把指纹算歪。"""
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def size_file(path):
    return len(read_canon(path))


def rel(root, path):
    return os.path.relpath(path, root).replace(os.sep, "/")


def theme_dirs(root, theme):
    return {
        "dossier": os.path.join(root, "litreview_out", "dossier-主题-" + theme),
        "extract": os.path.join(root, "litreview_out", "extract-主题-" + theme),
        "review": os.path.join(root, "litreview_out", "review-主题-" + theme),
    }


def release_path(root, theme, name):
    return os.path.join(theme_dirs(root, theme)[RELEASE_DIRKEY[name]], name)


def ledger_path(root, theme):
    return os.path.join(theme_dirs(root, theme)["review"], "review_ledger.json")


def record_path(root, theme):
    return os.path.join(theme_dirs(root, theme)["dossier"], "gate_record.json")


def manifest_path(root):
    return os.path.join(root, "web", "build_manifest.json")


def rules_ver(root):
    """读当前判据版本号：取本模块真正 import 进来跑检查的那份 qa_rules，
    拿不到才退回按字面 grep 源文件。

    不写死行号，也不许在本文件里另存一份版本号——那是 v4 被判过的第二份真相。
    第九轮冷启动补的一课：原先这里自己再 `from review_study import` 一次，
    脚本直跑时包名不在 sys.path、沙箱根下又没有 review_study/ 目录，两条路同时走空，
    于是自测在克隆态把基线判红——"版本号"必须是正在跑的那段代码，而不是某个路径。
    """
    ver = str(getattr(qa_rules, "RULES_VER", ""))
    if ver:
        src = os.path.basename(getattr(qa_rules, "__file__", "") or "qa_rules.py")
        return ver, "%s（import）" % src
    for f in ("review_study/qa_rules.py", "review_study/review_qa.py"):
        p = os.path.join(root, f)
        if os.path.isfile(p):
            m = re.search(r'^RULES_VER\s*=\s*["\']([^"\']+)["\']',
                          open(p, encoding="utf-8").read(), re.M)
            if m:
                return m.group(1), f + "（字面 grep）"
    return "", "找不到 RULES_VER"


def claims_digest(path):
    """论点集的规范化哈希：只取闸门真正用到的五个字段，换机重算不依赖键序。"""
    claims = json.load(open(path, encoding="utf-8"))["claims"]
    canon = [[c.get("text", ""), c.get("source", ""), c.get("need", "conclusion"),
              c.get("quote", ""), c.get("page") or 0] for c in claims]
    blob = json.dumps(canon, ensure_ascii=False, sort_keys=True).encode("utf-8")
    return hashlib.sha256(blob).hexdigest(), len(claims), canon


def slice_recompute(root, theme):
    """构建期复算 extract.json 的偏移：每个带 i/j 的字段都必须 span[i:j] == t。

    §4.4-3 不许构建器自己算偏移（那等于把校验器换成实现者），所以这里只做"原样透传后回读"，
    并和浏览器里那条同一个判据同形——两侧都过才算真复算。
    """
    p = os.path.join(theme_dirs(root, theme)["extract"], "extract.json")
    if not os.path.isfile(p):
        return 0, 0
    rows = json.load(open(p, encoding="utf-8")).get("records") or []
    total = ok = 0
    for x in rows:
        sp = x.get("span") or ""
        for v in (x.get("fields") or {}).values():
            if isinstance(v, dict) and "i" in v and "j" in v:
                total += 1
                ok += 1 if sp[v["i"]:v["j"]] == v.get("t") else 0
    return total, ok


def draft_stats(root, theme):
    """从 draft.json 复算句数/锚点引用数/档位分布——§八-2 的三个口径在这里拆干净。"""
    dirs = theme_dirs(root, theme)
    draft = json.load(open(os.path.join(dirs["dossier"], "draft.json"), encoding="utf-8"))
    anchors = json.load(open(os.path.join(dirs["dossier"], "anchors.json"), encoding="utf-8"))["anchors"]
    tier = {a["id"]: a.get("tier", "?") for a in anchors}
    sent_total = sent_anchored = 0
    cited = set()
    for sec in draft["sections"]:
        for s in sec["sentences"]:
            sent_total += 1
            ids = [a if isinstance(a, str) else a.get("id") for a in (s.get("anchors") or [])]
            if ids:
                sent_anchored += 1
            cited.update(i for i in ids if i)
    _, claims_total, canon = claims_digest(ledger_path(root, theme))
    slice_total, slice_ok = slice_recompute(root, theme)
    return {
        "sentences_total": sent_total,
        "sentences_anchored": sent_anchored,
        "anchors_total": len(anchors),
        "anchors_cited": len(cited),
        "anchors_cited_tier": dict(collections.Counter(tier.get(i, "?") for i in cited)),
        "claims_total": claims_total,
        "claims_no_quote": sum(1 for c in canon if not c[3]),
        "slice_fields": slice_total,
        "slice_ok": slice_ok,
    }


def load_ledger_corpus(root, theme):
    """作者机专用：把账本 records 装成 strict 闸要的 corpus（需要 PDF 缓存）。"""
    from litreview import verify
    led = json.load(open(ledger_path(root, theme), encoding="utf-8"))
    corpus = verify.corpus_from_row({"disc": "主题", "side": theme, "samples": led["records"]})
    claims = [verify.Claim(c.get("text", ""), c.get("source", ""), c.get("need", "conclusion"),
                           c.get("quote", ""), c.get("page") or 0) for c in led["claims"]]
    return corpus, claims


def now_iso():
    return dt.datetime.now().astimezone().isoformat(timespec="seconds")


def cmd_record(root, theme, _args):
    lp = ledger_path(root, theme)
    if not os.path.isfile(lp):
        print("输入缺失：找不到账本 %s（换机重跑先跑 review）" % rel(root, lp))
        return 3
    cache = os.path.join(root, "litreview_cache")
    if not os.path.isdir(cache):
        print("record 只在作者机成立：找不到 litreview_cache/，无缓存时 strict 只能给 clean=30/170。"
              "克隆态请跑 check。")
        return 3
    corpus, claims = load_ledger_corpus(root, theme)
    loaded = sum(1 for e in corpus.values() if e.get("doc") is not None)
    if loaded == 0:
        print("record 只在作者机成立：缓存在但一份全文都没装载（缓存被清空或路径不通）。")
        return 3
    from litreview import verify
    rep = verify.audit(claims, corpus, strict=True)
    ver, src = rules_ver(root)
    digest, total, canon = claims_digest(lp)
    files = []
    for e in sorted(corpus.values(), key=lambda x: x.get("path") or ""):
        p = e.get("path") or ""
        if p and os.path.isfile(p):
            files.append({"name": os.path.basename(p), "size": os.path.getsize(p),
                          "sha256": sha256_raw(p)})
    rec = {
        "theme": theme, "gate": "strict",
        "ledger": rel(root, lp), "ledger_sha256": sha256_file(lp),
        "claims_sha256": digest, "claims_total": total,
        "claims_tier": dict(collections.Counter(c.get("tier") for c in
                              json.load(open(lp, encoding="utf-8"))["claims"])),
        "claims_no_quote": sum(1 for c in canon if not c[3]),
        "total": rep.total, "clean": rep.clean, "by_kind": rep.by_kind(),
        "corpus_loaded": loaded, "corpus_files": files,
        "rules": ver, "rules_from": src, "run_at": now_iso(),
        "note": "全量 strict 依赖 litreview_cache/ 的原文；本记录是它在作者机的结论，"
                "克隆态复算的是 claims_sha256 与本文件的自洽（见 release_gate.py check）。",
    }
    out = record_path(root, theme)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(rec, fh, ensure_ascii=False, indent=1, sort_keys=True)
        fh.write("\n")
    print("gate_record.json → %s" % rel(root, out))
    print("  clean %d/%d　by_kind %s　装载全文 %d/%d　缓存文件 %d 份"
          % (rep.clean, rep.total, rep.by_kind() or "{}", loaded, len(corpus), len(files)))
    if rep.clean != rep.total or rep.by_kind():
        print("  闸门结论不干净：记录已如实落盘，但 check 会据此拒绝发布。")
        return 1
    return 0


def cmd_manifest(root, theme, args):
    missing = [n for n in RELEASE if not os.path.isfile(release_path(root, theme, n))]
    if missing:
        print("输入缺失：发布集少了 %s" % "、".join(missing))
        return 3
    aux = [record_path(root, theme), os.path.join(theme_dirs(root, theme)["dossier"], "review_qa.json"),
           ledger_path(root, theme)]
    missing_aux = [rel(root, p) for p in aux if not os.path.isfile(p)]
    if missing_aux and not args.allow_missing_aux:
        print("输入缺失：构建输入少了 %s（gate_record 由 `record` 生成；确要在没有闸门结论的情况下"
              "出清单，加 --allow-missing-aux，check 会因此判不住）" % "、".join(missing_aux))
        return 3
    ver, src = rules_ver(root)
    m = {"theme": theme, "rules": ver, "rules_from": src, "run_at": now_iso(),
         "canon": "sha256/size 走 qa_rules.canon_bytes（CRLF→LF），行尾不影响指纹",
         "release_dir": "litreview_out/dossier-主题-%s" % theme,
         "files": [{"path": rel(root, release_path(root, theme, n)),
                    "size": size_file(release_path(root, theme, n)),
                    "sha256": sha256_file(release_path(root, theme, n))} for n in RELEASE],
         "inputs": [{"path": rel(root, p), "size": size_file(p),
                     "sha256": sha256_file(p)} for p in aux if os.path.isfile(p)],
         "stats": draft_stats(root, theme)}
    m["total_bytes"] = sum(f["size"] for f in m["files"])
    out = manifest_path(root)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(m, fh, ensure_ascii=False, indent=1, sort_keys=True)
        fh.write("\n")
    print("build_manifest.json → %s（发布集 %d 件 / %d B，构建输入 %d 件）"
          % (rel(root, out), len(m["files"]), m["total_bytes"], len(m["inputs"])))
    print("  复算统计：%s" % json.dumps(m["stats"], ensure_ascii=False, sort_keys=True))
    return 0


def _scan_text(root, path, env_vals, hits):
    text = open(path, encoding="utf-8", errors="replace").read()
    for name, rx in PATH_FORMS:
        n = len(rx.findall(text))
        if n:
            hits.append("%s：%s %d 处" % (name, rel(root, path), n))
    n = len(TOOL_FORMS.findall(text))
    if n:
        hits.append("第三方工具名：%s %d 处" % (rel(root, path), n))
    for label, val in env_vals:
        if val and val in text:
            hits.append("凭证值（%s）出现在 %s" % (label, rel(root, path)))
    return text


def _scan_dist(root, dist_rel, env_vals, hits):
    """扫站点构建产物（D2 的输出）。目录不存在返回 None，由调用方按「还没构建」记账，
    不算失败——发布闸不许在自己的输出目录上打一红包。"""
    dist = os.path.join(root, *dist_rel.split("/"))
    if not os.path.isdir(dist):
        return None
    prose = []
    n = 0
    for dirpath, _dirs, names in os.walk(dist):
        for nm in sorted(names):
            p = os.path.join(dirpath, nm)
            n += 1
            ext = os.path.splitext(nm)[1].lower()
            if ext in BINARY_EXT:
                hits.append("二进制成品或描述符进了发布目录：%s" % rel(root, p))
            elif ext in SITE_TEXT_EXT:
                prose.append((rel(root, p), _scan_text(root, p, env_vals, hits)))
    return n, prose


DELIVERABLE_BAD_EXT = (".html", ".htm", ".doc", ".pptx", ".pdf", ".zip")
# 作用域排除：站点源与产物（项目规则 1 已批准的 web/ 例外，只放 html/js/css）、
# 输入与测试数据（缓存 / 检索原始切片 / fetchtest 合成样本 / inbox 里使用者自己下的 PDF）、
# 技能自带的示例 PDF、以及不入库也不进发布集的过程探针目录 _scratch。
DELIVERABLE_EXEMPT_DIRS = ("web", ".git", ".qoder", ".dsh", "node_modules", "__pycache__",
                           "litreview_cache", "litreview_inbox", "fetchtest", "_scratch", "rows")
FINAL_DOCX_PREFIX = "litreview_out/dossier-主题-"


def scan_deliverables(root):
    """项目规则 1 的机器化：交付物只能是 Markdown，导出形态出现即判红。

    第八轮复评 Z1 就是这条只有文字没有判据——11-22 的「证据链 HTML 下线」只删了老目录
    `litreview_out/review/review_chain.html`，新主题目录里那份 19,521 B 的一直躺在仓里。
    返回 (扫描文件数, 违规清单)。"""
    n, bad = 0, []
    for dirpath, dirnames, names in os.walk(root):
        parts = rel(root, dirpath).replace("\\", "/").split("/")
        if any(p in DELIVERABLE_EXEMPT_DIRS for p in parts):
            dirnames[:] = []
            continue
        for nm in sorted(names):
            n += 1
            p = rel(root, os.path.join(dirpath, nm))
            ext = os.path.splitext(nm)[1].lower()
            if ext in DELIVERABLE_BAD_EXT:
                bad.append("%s（%d B）：导出形态 %s，项目规则 1 禁止随交付物保留" % (p, os.path.getsize(
                    os.path.join(root, *p.split("/"))), ext))
            elif ext == ".docx" and not p.startswith(FINAL_DOCX_PREFIX):
                workspace_export = (
                    p.startswith("review_workspace/") and nm == "review.docx"
                    and os.path.isfile(os.path.join(dirpath, "review.md"))
                )
                if not workspace_export:
                    bad.append("%s：Word 只允许是样例成稿或带 Markdown 源的综述成稿" % p)
    return n, bad


# 清单的构建输入件（gate_record / review_qa / review_ledger）不进站点，但进版本库、评审会逐个读。
# 本条不能套 §4.4-1 那句"禁一切盘符"：账本记下每份 PDF 落在缓存的哪个字节上，是证据链可复核的
# 前提，而那条路径在作者机之外本来就是死的。
# 所以判据要问"指向哪儿"而不是"有没有"：只许指向被 .gitignore 排除的取证目录，
# 指到用户主目录或仓内别处即判红（后者意味着产物里躺着只在这台机器上存在的工作文件）。
INPUT_ABS = (
    re.compile(r"(?<![A-Za-z0-9+])[A-Za-z]:[\\/][^\"'\s,)\]}]*"),
    re.compile(r"(?:^|[\s\"'(,])(/(?:Users|home)/[^\s\"'\t,)\]}]*)"),
)
PROVENANCE_TAILS = ("/litreview_cache/", "/litreview_inbox/")


def scan_inputs(root, man, env_vals):
    """扫清单登记的构建输入件。返回 (件数, 违规清单)。"""
    n, bad = 0, []
    for item in man.get("inputs") or []:
        p = os.path.join(root, *item["path"].split("/"))
        if not os.path.isfile(p):
            bad.append("%s：清单登记为构建输入，但盘上没有" % item["path"])
            continue
        n += 1
        text = open(p, encoding="utf-8", errors="replace").read()
        stray = []
        for rx in INPUT_ABS:
            for tok in rx.findall(text):
                norm = re.sub(r"/{2,}", "/", tok.replace("\\\\", "/").replace("\\", "/"))
                if any(t in norm for t in PROVENANCE_TAILS):
                    continue
                stray.append(norm[:70])
        for label, val in env_vals:
            if val and val in text:
                stray.append("凭证值（%s）" % label)
        nt = len(TOOL_FORMS.findall(text))
        if nt:
            stray.append("第三方工具名 %d 处" % nt)
        if stray:
            bad.append("%s：%d 处绝对路径落在取证目录之外，例如 %s"
                       % (item["path"], len(stray), "、".join(stray[:3])))
    return n, bad


def cmd_check(root, theme, args):
    """两种环境通用：只读字节，不装载 PDF。返回 0 才允许发布。"""
    out, need3 = [], []
    ver, src = rules_ver(root)
    for f in ("README.md", "requirements.txt"):
        ok = os.path.isfile(os.path.join(root, f))
        out.append(("仓库根有 %s（克隆态装依赖的前提）" % f, ok, "存在" if ok else "缺失"))

    mp = manifest_path(root)
    if not os.path.isfile(mp):
        print("输入缺失：找不到 %s（先跑 `manifest`）" % rel(root, mp))
        return 3
    man = json.load(open(mp, encoding="utf-8"))
    grp = []
    for key in ("files", "inputs"):
        for item in man.get(key) or []:
            p = os.path.join(root, *item["path"].split("/"))
            if not os.path.isfile(p):
                grp.append("%s 不存在" % item["path"])
            elif sha256_file(p) != item["sha256"]:
                grp.append("%s 字节与清单不符" % item["path"])
    n = len(man.get("files") or []) + len(man.get("inputs") or [])
    out.append(("清单里每个输入字节复算相符（§4.4-6）", not grp,
                grp or "%d 件全等（指纹走 canon_bytes，行尾不算内容差异）" % n))

    rp = record_path(root, theme)
    if os.path.isfile(rp):
        rec = json.load(open(rp, encoding="utf-8"))
        digest, total, canon = claims_digest(ledger_path(root, theme)) if os.path.isfile(ledger_path(root, theme)) else ("", 0, [])
        problems = []
        if rec.get("clean") != rec.get("total"):
            problems.append("clean %s/%s" % (rec.get("clean"), rec.get("total")))
        if rec.get("by_kind"):
            problems.append("by_kind=%s" % rec.get("by_kind"))
        if rec.get("rules") != ver or not ver:
            problems.append("rules=%s 与当前 %s（%s）不符" % (rec.get("rules"), ver, src))
        if not digest:
            problems.append("账本不在仓里，claims 哈希无从复算")
        elif rec.get("claims_sha256") != digest:
            problems.append("claims_sha256 与账本现算值不符（引文被人动过或换了账本）")
        elif rec.get("claims_total") != total:
            problems.append("claims_total=%s 而账本 %s" % (rec.get("claims_total"), total))
        if rec.get("corpus_files") and any(
                re.search(r"[A-Za-z]:[\\/]|^/", f.get("name", "")) for f in rec["corpus_files"]):
            problems.append("corpus_files 里有绝对路径（换机即失效，还会把盘符带上仓）")
        out.append(("闸门结论自洽（§八-10③，严格口径只在作者机跑）", not problems,
                    problems or "clean==total==%s、by_kind 空、claims 哈希相符、缓存文件 %d 份"
                    % (total, len(rec.get("corpus_files") or []))))
        if canon:
            bad = sum(1 for c in canon if not c[3])
            out.append(("每条论点都带逐字引文（§八-2 分母的前提）", bad == 0,
                        "%d 条空引文" % bad if bad else "%d 条全带 quote" % total))
    else:
        out.append(("闸门结论自洽（§八-10③，严格口径只在作者机跑）", False,
                    "缺 gate_record.json：作者机跑 `record` 并随仓提交"))

    qp = os.path.join(theme_dirs(root, theme)["dossier"], "review_qa.json")
    ap = os.path.join(root, *man["files"][RELEASE.index("article.md")]["path"].split("/"))
    if os.path.isfile(qp):
        qa = json.load(open(qp, encoding="utf-8"))
        problems = []
        if qa.get("rules") != ver or not ver:
            problems.append("rules=%s ≠ 当前 %s（%s）" % (qa.get("rules"), ver, src))
        if not qa.get("run_at"):
            problems.append("没有 run_at")
        if os.path.isfile(ap) and qa.get("sha256") != sha256_file(ap):
            problems.append("sha256 与被审 article.md 现算值不符（QA 之后稿子被改过）")
        if qa.get("verdict") != "PASS":
            problems.append("verdict=%s，只上当日 PASS 的主题" % qa.get("verdict"))
        out.append(("QA 戳三件一起判：rules/run_at/sha256 + PASS（§4.4-5）", not problems,
                    problems or "PASS、%s、sha256 相符" % ver))
    else:
        out.append(("QA 戳三件一起判：rules/run_at/sha256 + PASS（§4.4-5）", False, "缺 review_qa.json"))

    stats = draft_stats(root, theme)
    same = json.dumps(stats, sort_keys=True) == json.dumps(man.get("stats") or {}, sort_keys=True)
    out.append(("草稿统计由构建器复算、不许手填（§4.4-7）", same,
                "现算 %s" % json.dumps(stats, ensure_ascii=False, sort_keys=True)))
    st = stats.get("slice_fields") or 0
    okc = stats.get("slice_ok") or 0
    out.append(("每个数字的偏移逐字段复算 span[i:j]==t（§4.4-3）", st > 0 and okc == st,
                "%d/%d 字段成立" % (okc, st)))

    env_vals = []
    ep = os.path.join(root, ".env")
    if os.path.isfile(ep):
        for line in open(ep, encoding="utf-8", errors="replace"):
            if "=" in line and not line.strip().startswith("#"):
                k, v = line.split("=", 1)
                if v.strip():
                    env_vals.append((k.strip(), v.strip()))
    hits = []
    for item in man.get("files") or []:
        p = os.path.join(root, *item["path"].split("/"))
        if os.path.isfile(p):
            _scan_text(root, p, env_vals, hits)
    dist_ret = _scan_dist(root, args.dist.replace(os.sep, "/"), env_vals, hits)
    dist_n, dist_prose = 0, []
    if dist_ret is None:
        need3.append(args.dist.replace(os.sep, "/"))
    else:
        dist_n, dist_prose = dist_ret

    # §4.4-2：词表必须来自可 import 的 qa_rules，不许构建器自带一份。
    # 作用域只限"上站文字"（article.md 与站点文案），不含 draft/anchors 的 JSON 数据：
    # 今日实测 scan_forbidden 对 draft.json 给 181、anchors.json 给 252，命中全是锚点编号
    # 本身（N0003/S0012…）——编号是 UI 的把手，规则管的是"正文里不许出现裸编号"，
    # 扫数据文件会把证据链自己判成违规（v4 的断言 1 就是这么自红的，同一个错不犯第二次）。
    # 词表只许有 qa_rules 一份：模块顶部那条 import 同时支持包内 import 与脚本直跑
    # （sys.path[0]=review_study），所以 `python review_study/release_gate.py` 不带
    # PYTHONPATH 也不再被判红——第八轮之后冷启动测出来的第二个坑就是这个写法差异。
    groups = getattr(qa_rules, "LEXICON_GROUPS", ())
    if not groups or "LEXICONS" in globals():
        out.append(("投稿黑名单词表来自可 import 的 qa_rules（§4.4-2）", False,
                    "本文件里出现了第二份词表，或 qa_rules 没给出词表：本条按未实现记"))
    else:
        prose = list(dist_prose)
        if os.path.isfile(ap):
            prose.insert(0, (rel(root, ap), open(ap, encoding="utf-8", errors="replace").read()))
        bad = []
        for rp, text in prose:
            for group, term in qa_rules.scan_forbidden(text):
                bad.append("%s：%s 组命中「%s」" % (rp, group, term))
        out.append(("投稿黑名单词表来自可 import 的 qa_rules（§4.4-2）", not bad,
                    bad or "%d 组词表（%s）扫上站文字 %d 份 0 命中；draft/anchors 等数据文件按作用域排除"
                    % (len(getattr(qa_rules, "LEXICONS", {})),
                       "、".join(getattr(qa_rules, "LEXICON_GROUPS", ())), len(prose))))

    out.append(("发布集与站点目录不含路径/凭证/工具名/二进制（§4.4-1/9/10）", not hits,
                hits or "清单 %d 件 + 站点目录 %d 个文件全干净（扫描集=%d 项形态 + .env %d 个非空值）"
                % (len(man.get("files") or []), dist_n, len(PATH_FORMS), len(env_vals))))

    in_n, in_bad = scan_inputs(root, man, env_vals)
    out.append(("构建输入件里的绝对路径只指向取证目录（§4.4-1 补集）", not in_bad,
                in_bad or "%d 件构建输入（gate_record/review_qa/账本）的盘符全部指 litreview_cache/ "
                         "或 litreview_inbox/，无主目录、无凭证值、无工具名" % in_n))

    d_n, d_bad = scan_deliverables(root)
    out.append(("交付形态：仓内除最终文章 Word 与 web/ 例外，无 html/pdf/pptx 导出物（AGENTS.md 规则 1）",
                not d_bad, d_bad or "工作树扫 %d 个文件（作用域排除：%s）0 违规"
                % (d_n, "、".join(DELIVERABLE_EXEMPT_DIRS))))

    # §八-10 可复现构建：页面里的"打包时刻"必须等于清单钉定的 run_at。构建器若取跑脚本那一刻
    # 的墙钟，克隆重建就与作者机差在几分钟里的几个字节上——"换台机器重建出同一份字节"这句
    # 话只有取 run_at 才成立，所以给它一条判据，而不是靠同一分钟内的运气。
    stamp_want = str(man.get("run_at") or "")[:16].replace("T", " ")
    RE_STAMP = re.compile(r"打包于 (\d{4}-\d\d-\d\d \d\d:\d\d)")

    def page_stamp(text):
        m = RE_STAMP.search(text)
        return m.group(1) if m else None

    stamps = [(rp, page_stamp(text)) for rp, text in dist_prose]
    if not stamps:
        out.append(("站点页的打包时刻取自清单 run_at（§八-10 可复现构建）", True,
                    "web/dist 未构建，本条待跑过 build_site.py 后生效（不适用不等于成立）"))
    else:
        wrong = ["%s 页面上是「%s」，清单 run_at 是「%s」" % (rp, got, stamp_want)
                 for rp, got in stamps if got != stamp_want]
        out.append(("站点页的打包时刻取自清单 run_at（§八-10 可复现构建）", not wrong,
                    wrong or "%d 页同为「%s」（换成墙钟即不可复现）" % (len(stamps), stamp_want)))

    w = max(len(n) for n, _ok, _d in out)
    bad = 0
    for name, ok, detail in out:
        print("%s %s　%s" % ("[PASS]" if ok else "[FAIL]", name.ljust(w), detail))
        bad += 0 if ok else 1
    for p in need3:
        print("  注：%s 尚不存在（属 D2 构建器输出），本轮只扫了清单里的文件。" % p)
    print("发布闸 %s：%d 项判据，%d 项不成立。" % ("过" if bad == 0 else "不过", len(out), bad))
    return 0 if bad == 0 else 1


def cmd_check_site(root, args):
    """发布站点只能包含首页和不带文章内容的本地阅读器模板。"""
    dist = os.path.join(root, args.dist)
    checks = []
    expected_files = {
        "index.html", "review.html",
        *("assets/" + name for name in (
            "dataflow-loop.mp4", "dataflow-loop-720.mp4", "dataflow-loop-poster.webp",
            "openalex-step-1.png", "openalex-step-2.png", "openalex-step-3.png",
        )),
    }
    if not os.path.isdir(dist):
        print("发布闸不过：找不到站点目录 %s。" % rel(root, dist))
        return 3

    actual_files = {
        os.path.relpath(os.path.join(directory, name), dist).replace(os.sep, "/")
        for directory, _subdirectories, names in os.walk(dist)
        for name in names
    }
    checks.append(("发布目录只包含首页、阅读模板和必要静态资源",
                   actual_files == expected_files,
                   "多余文件 %s；缺失文件 %s" % (
                       sorted(actual_files - expected_files), sorted(expected_files - actual_files))))

    pages = {}
    for name in ("index.html", "review.html"):
        path = os.path.join(dist, name)
        try:
            pages[name] = open(path, encoding="utf-8").read()
        except OSError:
            pages[name] = ""
    unresolved = [name for name, content in pages.items()
                  if re.search(r"@@(?:V:|TOKEN_)[A-Za-z_]", content)]
    checks.append(("发布页面没有未替换的模板标记", not unresolved,
                   "未完成的页面：%s" % unresolved))

    package_pattern = re.compile(
        r'<script type="application/octet-stream" id="pkg-(?:draft|anchors|run|article)">(.*?)</script>',
        re.DOTALL,
    )
    package_data = [match.group(1).strip() for match in package_pattern.finditer(pages.get("review.html", ""))]
    empty_package = len(package_data) == 4 and not any(package_data)
    checks.append(("阅读模板未嵌入综述或证据数据", empty_package,
                   "发现正文数据" if not empty_package else "4 个数据槽均为空"))

    old_article_page = os.path.join(dist, "read.html")
    checks.append(("发布目录不含静态案例阅读页", not os.path.exists(old_article_page),
                   "read.html 不存在" if not os.path.exists(old_article_page) else "发现 read.html"))

    bad = 0
    for name, ok, detail in checks:
        print("%s %s　%s" % ("[PASS]" if ok else "[FAIL]", name, detail))
        bad += 0 if ok else 1
    print("发布闸 %s：%d 项判据，%d 项不成立。" % ("过" if bad == 0 else "不过", len(checks), bad))
    return 0 if bad == 0 else 1


def main(argv=None):
    ap = argparse.ArgumentParser(prog="release_gate.py", description=__doc__.splitlines()[0])
    ap.add_argument("cmd", choices=("record", "manifest", "check", "check-site"))
    ap.add_argument("--theme", default=os.environ.get("LR_THEME"))
    ap.add_argument("--root", default=os.getcwd())
    ap.add_argument("--dist", default=os.path.join("web", "dist"))
    ap.add_argument("--allow-missing-aux", action="store_true",
                    help="没有 gate_record/QA 产物也出清单（check 会因此判不住，仅用于排错）")
    args = ap.parse_args(argv)
    root = os.path.abspath(args.root)
    if args.cmd == "check-site":
        return cmd_check_site(root, args)
    if not args.theme:
        ap.error("record、manifest 和 check 必须指定 --theme。")
    for name, cmd in (("record", cmd_record), ("manifest", cmd_manifest), ("check", cmd_check)):
        if args.cmd == name:
            return cmd(root, args.theme, args)
    return 3


if __name__ == "__main__":
    sys.exit(main())
