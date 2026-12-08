#!/usr/bin/env python3
"""Open a generated review in the local visual reader."""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import webbrowser
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent
REVIEW_ROOT = (PROJECT_ROOT / "review_workspace").resolve()
SERVER_URL = "http://127.0.0.1:8781"


def resolve_review(value: str) -> Path:
    path = Path(value)
    if not path.is_absolute():
        path = PROJECT_ROOT / path
    path = path.resolve(strict=True)
    try:
        path.relative_to(REVIEW_ROOT)
    except ValueError:
        raise ValueError("文章必须保存在项目 review_workspace/ 目录中。") from None
    if path.name != "review.md" or not path.is_file():
        raise ValueError("请指定已生成的 review_workspace/**/review.md 文件。")
    return path


def service_ready() -> bool:
    try:
        with urllib.request.urlopen(SERVER_URL + "/api/reviews", timeout=1) as response:
            return response.status == 200
    except (OSError, urllib.error.URLError):
        return False


def ensure_dist() -> None:
    dist = PROJECT_ROOT / "web" / "dist"
    required = (dist / "index.html", dist / "review.html") + tuple(
        dist / "assets" / ("openalex-step-%d.png" % number) for number in range(1, 4))
    obsolete_pages = (dist / "read.html", dist / "key-guide.html")
    if all(path.is_file() for path in required) and not any(path.exists() for path in obsolete_pages):
        return
    command = [sys.executable, str(PROJECT_ROOT / "review_study" / "build_site.py"),
               "--out", "web/dist"]
    result = subprocess.run(command, cwd=PROJECT_ROOT, capture_output=True,
                            text=True, encoding="utf-8", errors="replace")
    if result.returncode:
        detail = (result.stderr or result.stdout).strip().splitlines()
        message = detail[-1] if detail else "构建网页失败。"
        raise RuntimeError("阅读器页面尚未构建，自动构建失败：" + message)


def start_service() -> None:
    command = [sys.executable, str(PROJECT_ROOT / "web" / "dev_server.py"), "--no-browser"]
    options = {"cwd": PROJECT_ROOT, "stdin": subprocess.DEVNULL,
               "stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL}
    if os.name == "nt":
        options["creationflags"] = subprocess.CREATE_NO_WINDOW | subprocess.DETACHED_PROCESS
    else:
        options["start_new_session"] = True
    subprocess.Popen(command, **options)
    deadline = time.monotonic() + 12
    while time.monotonic() < deadline:
        if service_ready():
            return
        time.sleep(0.2)
    raise RuntimeError("本机阅读服务未能启动，请先运行 python web/dev_server.py 检查错误。")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--review", help="path to a generated review.md")
    target.add_argument("--home", action="store_true", help="start the local service and open its homepage")
    args = parser.parse_args()
    try:
        if args.home:
            if service_ready():
                print("本机阅读服务已运行，保留当前浏览器页面。")
                return 0
            ensure_dist()
            start_service()
            if not webbrowser.open(SERVER_URL + "/"):
                raise RuntimeError("浏览器未能打开，请访问 " + SERVER_URL + "/")
            print("本机阅读服务已启动并打开项目首页。")
            return 0

        review = resolve_review(args.review)
        relative = review.relative_to(REVIEW_ROOT).as_posix()
        ensure_dist()
        if not service_ready():
            start_service()
        url = SERVER_URL + "/review.html?path=" + urllib.parse.quote(relative, safe="/")
        if not webbrowser.open(url):
            raise RuntimeError("浏览器未能打开，请访问 " + url)
    except (OSError, ValueError, RuntimeError) as exc:
        print(str(exc), file=sys.stderr)
        return 2
    print("已在本机阅读器打开：" + str(review))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
