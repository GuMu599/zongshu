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
  pkg-extract   `extract.json` 的全部 records，每条去掉页面不展示的 `score`，其余原样（含 `fields` 偏移）

用法（仓库根）：
  PYTHONIOENCODING=utf-8 PYTHONPATH=. python review_study/build_site.py --theme 肠道菌群抑郁
  ... --out web/dist --print-only          # 只报字节，不落盘
退出码：0 = 两份页面都写出且无残留占位符；3 = 输入缺失（主题目录/模板/清单）。
构建完必须再跑 `release_gate.py check --theme <主题> --dist web/dist`（退出码 0 才算能发布）。
"""

import argparse
import json
import os
import re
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
    for f in ("index.html", "metric.html", "site.css", "site.js"):
        if not os.path.isfile(os.path.join(src, f)):
            print("输入缺失：模板 %s 不存在" % os.path.join(args.src, f))
            return 3
    if not os.path.isfile(rg.release_path(root, args.theme, "draft.json")):
        print("输入缺失：主题「%s」的发布集不在盘上（先跑 dossier/extract）" % args.theme)
        return 3

    payloads = build_payloads(root, args.theme)
    stats = build_stats(root, args.theme, payloads)
    css = read_text(os.path.join(src, "site.css"))
    js = read_text(os.path.join(src, "site.js"))
    shared = {"TOKEN_CSS": css, "TOKEN_JS": js}

    pages = {
        "index.html": (read_text(os.path.join(src, "index.html")),
                       dict(shared, TOKEN_DRAFT=hexof(payloads["draft"]),
                            TOKEN_ANCHORS=hexof(payloads["anchors"]),
                            TOKEN_ARTICLE=payloads["article_hex"])),
        "metric.html": (read_text(os.path.join(src, "metric.html")),
                        dict(shared, TOKEN_EXTRACT=hexof(payloads["extract"]))),
    }
    if not args.print_only:
        os.makedirs(os.path.join(root, args.out), exist_ok=True)

    total = 0
    print("主题「%s」→ %s/" % (args.theme, args.out))
    for name, (tpl, tokens) in sorted(pages.items()):
        html = render(tpl, stats, tokens)
        n = len(html.encode("utf-8"))
        total += n
        print("  %-12s %9d B　负载 %s" % (name, n, {
            "index.html": "draft %d / anchors %d / article %d（hex 后 2 倍）" % tuple(
                len(payloads[k].encode("utf-8")) for k in ("draft", "anchors", "article")),
            "metric.html": "extract %d（%d 条记录 / %d 个字段位置）" % (
                len(payloads["extract"].encode("utf-8")), stats["records"], stats["fields"]),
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
