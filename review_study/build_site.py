"""构建不嵌入综述正文的静态站点。"""

import argparse
import datetime as dt
import os
import re
import shutil


TOKEN_RE = re.compile(r"@@(?:[A-Za-z_]+(?::[a-z_]+)?|TOKEN_[A-Z_]+)@@")
HERO_MEDIA = (
    ("dataflow-loop.mp4", "assets/dataflow-loop.mp4"),
    ("dataflow-loop-720.mp4", "assets/dataflow-loop-720.mp4"),
    ("dataflow-loop-poster.webp", "assets/dataflow-loop-poster.webp"),
)
GUIDE_IMAGES = ("openalex-step-1.png", "openalex-step-2.png", "openalex-step-3.png")


def read_text(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def render(template, values, tokens):
    output = template
    for key, value in values.items():
        output = output.replace("@@V:%s@@" % key, str(value))
    for key, value in tokens.items():
        output = output.replace("@@%s@@" % key, value)
    leftovers = TOKEN_RE.findall(output)
    if leftovers:
        raise SystemExit("模板残留占位符：%s" % sorted(set(leftovers)))
    return output


def main(argv=None):
    parser = argparse.ArgumentParser(prog="build_site.py")
    parser.add_argument("--root", default=os.path.abspath(os.getcwd()))
    parser.add_argument("--src", default="web/src")
    parser.add_argument("--out", default="web/dist")
    parser.add_argument("--print-only", action="store_true")
    args = parser.parse_args(argv)

    root = os.path.abspath(args.root)
    source = os.path.join(root, args.src)
    required = ("index.html", "read.html", "site.css", "site.js", "latex.js",
                "hero.css", "hero-video.js")
    for name in required:
        path = os.path.join(source, name)
        if not os.path.isfile(path):
            print("输入缺失：模板 %s 不存在" % os.path.join(args.src, name))
            return 3

    for name, _destination in HERO_MEDIA:
        if not os.path.isfile(os.path.join(root, "web", "dataflow-bg", "assets", name)):
            print("输入缺失：首页背景媒体 %s 不存在" % name)
            return 3
    for name in GUIDE_IMAGES:
        if not os.path.isfile(os.path.join(source, "assets", name)):
            print("输入缺失：API key 教程图片 %s 不存在" % name)
            return 3

    css = read_text(os.path.join(source, "site.css")) + "\n" + read_text(os.path.join(source, "hero.css"))
    vendor = os.path.join(root, "web", "vendor")
    js = "\n;\n".join(read_text(os.path.join(vendor, name)) for name in
                         ("marked.js", "dompurify.js")) + "\n;\n" + "\n;\n".join(
                             read_text(os.path.join(source, name))
                             for name in ("hero-video.js", "latex.js", "site.js"))
    shared = {"TOKEN_CSS": css, "TOKEN_JS": js}
    reader = read_text(os.path.join(source, "read.html"))
    values = {
        "title": "我的综述",
        "build_at": dt.datetime.now().astimezone().isoformat(timespec="minutes").replace("T", " ")[:16],
    }
    pages = {
        "index.html": (read_text(os.path.join(source, "index.html")), dict(shared)),
        "review.html": (reader, dict(shared, TOKEN_DRAFT="", TOKEN_ANCHORS="", TOKEN_RUN="", TOKEN_ARTICLE="")),
    }

    if not args.print_only:
        output_dir = os.path.join(root, args.out)
        os.makedirs(output_dir, exist_ok=True)
        for stale_page in ("read.html", "key-guide.html", "use.html"):
            stale_path = os.path.join(output_dir, stale_page)
            if os.path.isfile(stale_path):
                os.remove(stale_path)
        for name, destination in HERO_MEDIA:
            target = os.path.join(output_dir, destination)
            os.makedirs(os.path.dirname(target), exist_ok=True)
            shutil.copy2(os.path.join(root, "web", "dataflow-bg", "assets", name), target)
        for name in GUIDE_IMAGES:
            target = os.path.join(output_dir, "assets", name)
            os.makedirs(os.path.dirname(target), exist_ok=True)
            shutil.copy2(os.path.join(source, "assets", name), target)

    total = 0
    for name, (template, tokens) in sorted(pages.items()):
        html = render(template, values, tokens)
        size = len(html.encode("utf-8"))
        total += size
        print("  %-12s %9d B" % (name, size))
        if not args.print_only:
            path = os.path.join(root, args.out, name)
            with open(path, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(html)
    print("静态站点 → %s/，共 %d B" % (args.out, total))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
