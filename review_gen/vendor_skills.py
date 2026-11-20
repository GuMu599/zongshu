"""解压 vendor 包并清点技能清单：从每个 SKILL.md 的 frontmatter 取 name/description/size。

Windows 自带 tar 对中文目录名会报 "Invalid empty pathname"，故用 Python tarfile；
文件名按 UTF-8 解码，避免中文技能目录丢失。
"""

import io
import json
import os
import re
import sys
import tarfile

HERE = os.path.dirname(os.path.abspath(__file__))
VENDOR = os.path.join(os.path.dirname(HERE), "_vendor")
DL = os.path.join(VENDOR, "dl")


def extract(name, tar_name):
    dst = os.path.join(VENDOR, name)
    if os.path.isdir(dst) and os.listdir(dst):
        print("已存在，跳过解压：", name)
        return
    os.makedirs(dst, exist_ok=True)
    path = os.path.join(DL, tar_name)
    with tarfile.open(path, "r:gz") as t:
        for m in t.getmembers():
            if not m.name or m.name.startswith("/"):
                continue
            parts = m.name.split("/", 1)
            if len(parts) < 2 or not parts[1]:
                continue
            m.name = parts[1]
            try:
                t.extract(m, dst, filter="data")
            except Exception as e:
                print("跳过", m.name, type(e).__name__)
    n = sum(len(f) for _, _, f in os.walk(dst))
    print("解压 %-32s %d 文件" % (name, n))


FM = re.compile(r"^---\s*\n(.*?)\n---", re.S)


def meta(p):
    try:
        head = open(p, encoding="utf-8", errors="ignore").read(4000)
    except Exception:
        return "", ""
    m = FM.search(head)
    if not m:
        return "", ""
    name = desc = ""
    for line in m.group(1).splitlines():
        if line.startswith("name:"):
            name = line[5:].strip().strip("\"'")
        elif line.startswith("description:"):
            desc = line[12:].strip().strip("\"'")
    return name, desc


def inventory():
    rows = []
    for repo in sorted(os.listdir(VENDOR)):
        root = os.path.join(VENDOR, repo)
        if not os.path.isdir(root) or repo == "dl":
            continue
        for dp, dn, fn in os.walk(root):
            if "SKILL.md" not in fn:
                continue
            p = os.path.join(dp, "SKILL.md")
            name, desc = meta(p)
            size = os.path.getsize(p)
            rel = os.path.relpath(dp, root).replace("\\", "/")
            rows.append({"repo": repo, "path": rel, "skill": name or os.path.basename(dp),
                         "desc": desc, "kb": round(size / 1024.0, 1)})
    rows.sort(key=lambda r: (r["repo"], r["path"]))
    json.dump(rows, open(os.path.join(HERE, "skill_inventory.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("\n共 %d 个技能" % len(rows))
    for r in rows:
        print("%-28s %-52s %5.1fKB %s" % (r["repo"][:28], r["path"][:52], r["kb"], r["skill"][:34]))


if __name__ == "__main__":
    if "--extract" in sys.argv:
        extract("qinyan", "qinyan.tar.gz")
    inventory()
