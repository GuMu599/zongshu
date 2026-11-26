"""站点构建器：发布集 + `web/src` 模板 → `web/dist`（页面数据的唯一生成入口）。

为什么要有它：`release_gate.py check --dist` 判的是「上站字节与清单一致」，但如果 `web/dist`
是某次手改出来的，就没有任何人在另一台机器上复算过它。这个脚本把「四件发布集 → 页面负载」
这件事变成一条命令，构建口径全部写在这里，并与 `web/src/site.js` 的浏览器侧重算**同一套数**。

负载编码：UTF-8 字节的**小写十六进制**，放进 `<script type="application/octet-stream">`。
选它而不是内联 JSON 的原因有两条，都是实测换来的——`article.md` 里可能出现 `</script>` 的字面串，
而 `draft.json` 的正文里有大量中文引号与反斜杠；hex 只含 `[0-9a-f]`，既不会提前结束标签，
也不依赖任何转义约定（JS 侧 `TextDecoder("utf-8")` 原样还原）。

负载裁剪口径（与 §4.2 的字节预算一一对应）：
  pkg-draft     `draft.json` 的 cell/references/rules/sections/title 五键，逐字不改
  pkg-anchors   `anchors.json` 中**被正文引用**的那些条，按源文件顺序，每条只留页面用到的 10 键
  pkg-article   `article.md` 全文件**二进制**读入后转 hex——换行一个字节都不改，负载解出来与清单钉的字节同值
  pkg-run       使用页那趟过程的六段叙述，字段全部从发布集与 `review_qa.json` / `gate_record.json` 的
                **标量**现算；两份记录里的 `file` / `ledger` / `corpus_files` 是路径，一个都不进页面
                （第 11 项判据扫 `web/dist`，带路径即红）

页面只有三张：`index.html` 首页（Hero + 教学，不带数据）、`use.html` 使用页（对话式，带 pkg-run）、
`read.html` 预览页（带 draft/anchors/article，正文、问题标记与参考文献出链都在这张）。

用法（仓库根）：
  PYTHONIOENCODING=utf-8 PYTHONPATH=. python review_study/build_site.py --theme 肠道菌群抑郁
  ... --out web/dist --print-only          # 只报字节，不落盘
退出码：0 = 三份页面都写出且无残留占位符；3 = 输入缺失（主题目录/模板/清单）。
构建完必须再跑 `release_gate.py check --theme <主题> --dist web/dist`（退出码 0 才算能发布）。
"""

import argparse
import json
import os
import re
import shutil
import sys

try:  # 作为包成员被 import：`python -m review_study.build_site`
    from review_study import release_gate as rg
except ImportError:  # 作为脚本直跑：`python review_study/build_site.py`（冷启动第二种写法）
    import release_gate as rg

DRAFT_KEYS = ("cell", "references", "rules", "sections", "title")
ANCHOR_KEYS = ("id", "work", "title", "year", "page", "kind", "tier", "need", "literal", "tokens")
EXTRACT_DROP = ("score",)
TOKEN_RE = re.compile(r"@@(?:[A-Za-z_]+(?::[a-z_]+)?|TOKEN_[A-Z_]+)@@")


def load(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def read_text(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def hexof(text):
    return text.encode("utf-8").hex()


def pick(obj, keys):
    return {k: obj[k] for k in keys if k in obj}


def build_payloads(root, theme):
    dirs = rg.theme_dirs(root, theme)
    draft = load(os.path.join(dirs["dossier"], "draft.json"))
    anchors = load(os.path.join(dirs["dossier"], "anchors.json"))["anchors"]
    article = rg.read_canon(os.path.join(dirs["dossier"], "article.md"))
    extract = load(os.path.join(dirs["extract"], "extract.json"))

    cited = set()
    for sec in draft["sections"]:
        for s in sec["sentences"]:
            for a in (s.get("anchors") or []):
                i = a if isinstance(a, str) else (a or {}).get("id")
                if i:
                    cited.add(i)

    frags = [pick(a, ANCHOR_KEYS) for a in anchors if a["id"] in cited]
    records = [{k: v for k, v in r.items() if k not in EXTRACT_DROP} for r in extract["records"]]
    return {
        "draft": json.dumps(pick(draft, DRAFT_KEYS), ensure_ascii=False),
        "anchors": json.dumps(frags, ensure_ascii=False),
        "article": article.decode("utf-8"),
        "article_hex": article.hex(),
        "extract": json.dumps(records, ensure_ascii=False),
    }


def build_stats(root, theme, payloads):
    """页面要显示的数：与 site.js 的 recount()/tallyFields() 同口径，两侧必须同值。"""
    dirs = rg.theme_dirs(root, theme)
    draft = load(os.path.join(dirs["dossier"], "draft.json"))
    frags = json.loads(payloads["anchors"])
    tier = {f["id"]: f.get("tier", "?") for f in frags}
    by_id = {f["id"]: f for f in frags}

    total = anchored = refs = 0
    seen = set()
    for sec in draft["sections"]:
        for s in sec["sentences"]:
            total += 1
            ids = [a if isinstance(a, str) else (a or {}).get("id") for a in (s.get("anchors") or [])]
            ids = [i for i in ids if i]
            if ids:
                anchored += 1
                refs += len(ids)
                seen.update(ids)

    recs = json.loads(payloads["extract"])
    fields_total, fields_ok = rg.slice_recompute(root, theme)
    manifest = {}
    mpath = rg.manifest_path(root)
    if os.path.isfile(mpath):
        manifest = load(mpath)

    st = {
        "theme": theme,
        "title": draft["title"],
        "sentences": total,
        "anchored": anchored,
        "narrative": total - anchored,
        "refs": refs,
        "fragments": len(seen),
        "full": sum(1 for i in seen if tier.get(i) != "abstract"),
        "abstract": sum(1 for i in seen if tier.get(i) == "abstract"),
        "works": len({by_id[i]["work"] for i in seen}),
        "records": len(recs),
        "fields": fields_total,
        "fields_ok": fields_ok,
        "metric_works": len({r["work"] for r in recs}),
        "span_chars": sum(len(r.get("span") or "") for r in recs),
        "release_files": len(manifest.get("files") or rg.RELEASE),
        # 取清单钉定的 run_at 而不是跑脚本的这一分钟：否则"克隆重建=逐字节相同"只在同一分钟内成立
        "build_at": (manifest.get("run_at") or rg.now_iso())[:16].replace("T", " "),
    }
    return st


QA_SCALARS = ("verdict", "cjk", "refs", "tables")
GATE_SCALARS = ("corpus_loaded", "claims_total", "claims_no_quote")


def run_payload(root, theme, stats):
    """使用页那趟过程的六段话：只准用标量，路径字段（file/ledger/corpus_files）一律不进页面。"""
    dirs = rg.theme_dirs(root, theme)
    qa, gate = {}, {}
    for name, dst in (("review_qa.json", qa), ("gate_record.json", gate)):
        p = os.path.join(dirs["dossier"], name)
        if os.path.isfile(p):
            src = load(p)
            keep = QA_SCALARS if dst is qa else GATE_SCALARS
            for k in keep:
                v = src.get(k)
                if isinstance(v, (int, float, str)) and len(str(v)) < 24:
                    dst[k] = v

    def num(d, k, default=0):
        return d.get(k, default)

    steps = [
        {
            "title": "先弄清这个方向上到底有什么研究",
            "body": "把你的方向写成中英两组检索式打到文献库，命中的记录合并去重，再按标题和摘要判相关性。"
                    "这一步决定后面能看到什么，所以检索式和纳入排除都会留在工程目录里，不藏在话术里。",
            "fact": "这趟最终引用了 %d 篇研究。" % stats["works"],
        },
        {
            "title": "全文到底拿不拿得到",
            "body": "公开 OA 池里中文文献的全文比英文稀得多，同一篇的 pdf 链接还可能其实是个网页。"
                    "所以下载之前先过闸门，下载之后按魔数、结尾标记、页数、正文字数四道验，验不过的不算拿到。",
            "fact": "进入综合的材料里，%d 篇取到了可核验的正文页；其余按摘要陈述，不编细节。"
                    % num(gate, "corpus_loaded", stats["full"]),
        },
        {
            "title": "每句话按字面回到原文",
            "body": "论点不是转述出来的，是从已核验的那一页里按字符位置截出来的，连页码一起记着。"
                    "只拿到摘要的，截的是摘要，页面会标成「只有摘要」。",
            "fact": "%d 句正文里 %d 句挂着原文，共 %d 段逐字片段（%d 段来自正文页，%d 段来自摘要）；"
                    "%d 句是自己的归纳，页面上如实留着这个标记。"
                    % (stats["sentences"], stats["anchored"], stats["fragments"],
                       stats["full"], stats["abstract"], stats["narrative"]),
        },
        {
            "title": "数字要能读回去",
            "body": "综述里的效应量、样本量、比例，从原文那一段按起止位置切出来，切出的字符串要和记录的字面一致；"
                    "不一致就不许当证据用。抽取层不产生原文之外的任何字符串。",
            "fact": "%d 条数值记录、%d 个字段位置，逐条比对 %d 个成立。"
                    % (stats["records"], stats["fields"], stats["fields_ok"]),
        },
        {
            "title": "成稿：章节跟着证据走",
            "body": "先按结局类型与机制链条分章，再让每节去领它该领的论点锚点；一节里没证据可挂，就宁可没有这一节。"
                    "跨研究只在同指标、同量纲之间比，对不上就写「口径未对齐」，不写成结论冲突。",
            "fact": "正文 %s 字，参考文献 %d 条，对照表 %d 行。"
                    % ("{:,}".format(num(qa, "cjk")), num(qa, "refs", stats["works"]), num(qa, "tables")),
        },
        {
            "title": "交出去之前自己先查一遍",
            "body": "成稿要过成品检查：章节结构、方法章写法、参考文献著录、数字能不能回溯、语域里有没有过程信息。"
                    "不过就不导出 Word。",
            "fact": "这一版的检查结论：%s。" % num(qa, "verdict", "未记录"),
        },
    ]
    return json.dumps({"theme": theme, "steps": steps}, ensure_ascii=False)


def render(tpl, values, tokens):
    out = tpl
    for k, v in sorted(values.items()):
        out = out.replace("@@V:%s@@" % k, str(v))
    for k, v in sorted(tokens.items()):
        out = out.replace("@@%s@@" % k, v)
    left = TOKEN_RE.findall(out)
    if left:
        raise SystemExit("模板残留占位符 %s：%s" % (len(left), sorted(set(left))[:6]))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(prog="build_site.py")
    ap.add_argument("--theme", default=os.environ.get("LR_THEME", "肠道菌群抑郁"))
    ap.add_argument("--root", default=os.path.abspath(os.getcwd()))
    ap.add_argument("--src", default="web/src")
    ap.add_argument("--out", default="web/dist")
    ap.add_argument("--print-only", action="store_true")
    args = ap.parse_args(argv)

    root = os.path.abspath(args.root)
    src = os.path.join(root, args.src)
    hero_media = (
        ("dataflow-loop.mp4", "assets/dataflow-loop.mp4"),
        ("dataflow-loop-720.mp4", "assets/dataflow-loop-720.mp4"),
        ("dataflow-loop-poster.webp", "assets/dataflow-loop-poster.webp"),
    )
    for f in ("index.html", "use.html", "read.html", "site.css", "site.js", "latex.js", "hero.css", "hero-video.js"):
        if not os.path.isfile(os.path.join(src, f)):
            print("输入缺失：模板 %s 不存在" % os.path.join(args.src, f))
            return 3
    for source, _destination in hero_media:
        if not os.path.isfile(os.path.join(root, "web", "dataflow-bg", "assets", source)):
            print("输入缺失：首页背景媒体 %s 不存在" % source)
            return 3
    if not os.path.isfile(rg.release_path(root, args.theme, "draft.json")):
        print("输入缺失：主题「%s」的发布集不在盘上（先跑 dossier/extract）" % args.theme)
        return 3

    payloads = build_payloads(root, args.theme)
    stats = build_stats(root, args.theme, payloads)
    run = run_payload(root, args.theme, stats)
    css = read_text(os.path.join(src, "site.css")) + "\n" + read_text(os.path.join(src, "hero.css"))
    vendor = os.path.join(root, "web", "vendor")
    js = "\n;\n".join(read_text(os.path.join(vendor, name)) for name in
                         ("marked.js", "dompurify.js")) + "\n;\n" + "\n;\n".join(
                             read_text(os.path.join(src, name)) for name in ("hero-video.js", "latex.js", "site.js"))
    shared = {"TOKEN_CSS": css, "TOKEN_JS": js}

    pages = {
        # 首页只讲用法与前提，不带数据：它滚动，是门面
        "index.html": (read_text(os.path.join(src, "index.html")), dict(shared)),
        "use.html": (read_text(os.path.join(src, "use.html")),
                     dict(shared, TOKEN_RUN=hexof(run))),
        "read.html": (read_text(os.path.join(src, "read.html")),
                      dict(shared, TOKEN_DRAFT=hexof(payloads["draft"]),
                           TOKEN_ANCHORS=hexof(payloads["anchors"]),
                           TOKEN_RUN=hexof(run),
                           TOKEN_ARTICLE=payloads["article_hex"])),
    }
    if not args.print_only:
        os.makedirs(os.path.join(root, args.out), exist_ok=True)
        for source, destination in hero_media:
            target = os.path.join(root, args.out, destination)
            os.makedirs(os.path.dirname(target), exist_ok=True)
            shutil.copy2(os.path.join(root, "web", "dataflow-bg", "assets", source), target)
            print("  %-12s %9d B　首页背景媒体" % (destination, os.path.getsize(target)))

    total = 0
    print("主题「%s」→ %s/" % (args.theme, args.out))
    for name, (tpl, tokens) in sorted(pages.items()):
        html = render(tpl, stats, tokens)
        n = len(html.encode("utf-8"))
        total += n
        print("  %-12s %9d B　负载 %s" % (name, n, {
            "index.html": "无（静态文案）",
            "use.html": "run %d B（六段过程，路径 0 处）" % len(run.encode("utf-8")),
            "read.html": "draft %d / anchors %d / article %d（hex 后 2 倍）+ run %d B" % (
                tuple(len(payloads[k].encode("utf-8")) for k in ("draft", "anchors", "article"))
                + (len(run.encode("utf-8")),)),
        }[name]))
        if not args.print_only:
            with open(os.path.join(root, args.out, name), "w", encoding="utf-8", newline="\n") as fh:
                fh.write(html)
    print("  合计 %d B　统计 句 %d（挂片段 %d / 叙述 %d）· 片段 %d（正文 %d / 摘要 %d）· 文献 %d · 字段 %d/%d"
          % (total, stats["sentences"], stats["anchored"], stats["narrative"], stats["fragments"],
             stats["full"], stats["abstract"], stats["works"], stats["fields_ok"], stats["fields"]))
    if not args.print_only:
        print("下一步：PYTHONIOENCODING=utf-8 PYTHONPATH=. python review_study/release_gate.py "
              "manifest --theme %s && … check --theme %s --dist %s" % (args.theme, args.theme, args.out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
