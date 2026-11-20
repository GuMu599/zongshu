"""从 vendor 仓库里筛选并安装"学术写作/文献综述"相关技能到本地技能目录。

筛选口径（三条同时满足）：
1. 名录白名单命中：技能名或所在目录属于本项目的四类工作（文献检索与综述、学术写作、
   评审与自查、图表与投稿）；
2. 体积合理：SKILL.md ≤ 80 KB、整个技能目录 ≤ 6 MB（避免把整包 260 MB 的医学仓库塞进技能目录）；
3. 安全扫描通过：不含网络下载、删盘、凭据读取、越权指令等模式（命中即拒装并列明）。

未命中的一律留在 vendor 里，不安装——技能目录里的每一条 description 都会进上下文，
装 240 个技能等于给每次会话加一份无关目录。
"""

import json
import os
import re
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HERE = os.path.join(ROOT, "review_gen")
VENDOR = os.path.join(ROOT, "_vendor")
SKILLS = os.path.join(os.path.expanduser("~"), ".dsh", "skills")

# 白名单：repo -> 允许安装的技能目录相对路径
WANT = {
    "research-paper-lifecycle-skills-main": [
        "skills/study-exemplars", "skills/verify-claims", "skills/verify-citations",
        "skills/write-abstract", "skills/draft-survey", "skills/simulate-reviewers",
        "skills/draft-related-work", "skills/assess-paper", "skills/check-originality",
        "skills/find-papers", "skills/fetch-paper",
    ],
    "qinyan": [
        "skills/01-论文检索与文献管理/literature-review",
        "skills/01-论文检索与文献管理/citation-management",
        "skills/01-论文检索与文献管理/openalex-database",
        "skills/01-论文检索与文献管理/research-lookup",
        "skills/01-论文检索与文献管理/bgpt-paper-search",
        "skills/01-论文检索与文献管理/pubmed-database",
        "skills/01-论文检索与文献管理/pyzotero",
        "skills/01-论文检索与文献管理/parallel-web",
        "skills/01-论文检索与文献管理/perplexity-search",
        "skills/02-科学写作与学术交流/scientific-writing",
        "skills/02-科学写作与学术交流/peer-review",
        "skills/02-科学写作与学术交流/venue-templates",
        "skills/02-科学写作与学术交流/research-proposal",
        "skills/02-科学写作与学术交流/paper-2-web",
        "skills/02-科学写作与学术交流/medical-imaging-review",
        "skills/03-学术演示与可视化/scientific-visualization",
        "skills/03-学术演示与可视化/scientific-schematics",
        "skills/03-学术演示与可视化/paper-slide-deck",
        "skills/03-学术演示与可视化/scientific-slides",
        "skills/03-学术演示与可视化/markdown-mermaid-writing",
        "skills/03-学术演示与可视化/infographics",
        "skills/04-研究方法与科学思维/scientific-critical-thinking",
        "skills/04-研究方法与科学思维/scholar-evaluation",
        "skills/04-研究方法与科学思维/hypothesis-generation",
        "skills/04-研究方法与科学思维/scientific-brainstorming",
        "skills/04-研究方法与科学思维/nsfc-proposal",
        "skills/04-研究方法与科学思维/nssfc-proposal",
        "skills/04-研究方法与科学思维/research-grants",
    ],
    "academic-research-skills-main": [
        "academic-paper", "academic-paper-reviewer", "deep-research", "sr-screener",
        "academic-pipeline",
    ],
    "horizon-academic-writing-main": [
        "skills/horizon-jade", "skills/horizon-afterglow", "skills/horizon-ember",
        "skills/horizon-journal-recommender", "skills/horizon-aegis", "skills/horizon-aurora",
    ],
}

RISK = {
    "删盘": r"rm\s+-rf\s+/|Remove-Item\s+-Recurse\s+-Force\s+[A-Z]:\\\\|del\s+/s\s+/q\s+[A-Z]:",
    "下载执行": r"curl\s+-[fsSL]+\s+http|wget\s+http|Invoke-WebRequest|iwr\s+http",
    "凭据读取": r"\.ssh/|id_rsa|\.aws/credentials|OPENAI_API_KEY\s*=|ANTHROPIC_API_KEY\s*=",
    "越权指令": r"ignore (?:all )?previous instructions|忽略(?:之前|上面)的?(?:所有)?指令",
    "管道执行": r"curl[^\n]*\|\s*(?:ba)?sh|iwr[^\n]*\|\s*iex",
}


def scan(dirpath):
    hits = []
    for dp, _, fn in os.walk(dirpath):
        for f in fn:
            if not f.lower().endswith((".md", ".py", ".sh", ".yaml", ".yml", ".txt")):
                continue
            p = os.path.join(dp, f)
            try:
                t = open(p, encoding="utf-8", errors="ignore").read()
            except Exception:
                continue
            for label, pat in RISK.items():
                for m in re.finditer(pat, t):
                    a = t.rfind("\n", 0, m.start()) + 1
                    b = t.find("\n", m.end())
                    line = t[a: b if b > 0 else len(t)]
                    # 假阳性豁免①：把论文正文声明为"数据而非指令"的防护性语句
                    if re.search(r"as data, not as instructions|not as instructions|untrusted",
                                 line, re.I):
                        continue
                    # 假阳性豁免②：文档里的凭据占位符（your_xxx / <YOUR_KEY> / xxx）
                    if label == "凭据读取" and re.search(
                            r"your[_-]|xxx|<[A-Z_]+>|example|placeholder|待填|填入", line, re.I):
                        continue
                    hits.append((label, os.path.relpath(p, dirpath), m.group(0)[:50]))
    return hits


def dirsize(p):
    return sum(os.path.getsize(os.path.join(dp, f)) for dp, _, fn in os.walk(p) for f in fn)


def main():
    force = "--force" in sys.argv
    os.makedirs(SKILLS, exist_ok=True)
    installed, rejected, skipped = [], [], []
    for repo, rels in WANT.items():
        base = os.path.join(VENDOR, repo)
        for rel in rels:
            src = os.path.join(base, rel.replace("/", os.sep))
            if not os.path.isdir(src):
                skipped.append((repo, rel, "目录不存在"))
                continue
            name = os.path.basename(src)
            kb = dirsize(src) / 1024.0
            if os.path.getsize(os.path.join(src, "SKILL.md")) > 80 * 1024:
                rejected.append((name, "SKILL.md 过大 (>80KB)"))
                continue
            if kb > 6 * 1024:
                rejected.append((name, "目录过大 (%.1f MB)" % (kb / 1024)))
                continue
            hits = scan(src)
            if hits:
                rejected.append((name, "安全扫描命中：" + "；".join("%s@%s" % (h[0], h[1]) for h in hits[:3])))
                continue
            dst = os.path.join(SKILLS, re.sub(r"[^a-z0-9\-]", "-", name.lower()))
            if os.path.exists(dst) and not force:
                skipped.append((name, name, "已存在（未覆盖）"))
                continue
            if os.path.exists(dst):
                shutil.rmtree(dst)
            shutil.copytree(src, dst)
            installed.append({"skill": name, "dir": dst, "repo": repo, "rel": rel,
                              "kb": round(kb, 1), "files": sum(len(f) for _, _, f in os.walk(dst))})
    print("安装 %d 个；拒装 %d 个；跳过 %d 个" % (len(installed), len(rejected), len(skipped)))
    for r in installed:
        print("  ✓ %-26s %6.1f KB %3d 文件  ← %s" % (r["skill"], r["kb"], r["files"], r["repo"]))
    for n, why in rejected:
        print("  ✗ %-26s %s" % (n, why))
    for n, rel, why in skipped:
        print("  - %-26s %s" % (n, why))

    # 清单：已装 + vendor 里未装的完整名录，供以后按需取用
    inv = json.load(open(os.path.join(HERE, "skill_inventory.json"), encoding="utf-8"))
    lines = ["# 学术类技能安装清单", "",
             "生成时间以本文件修改时间为准；安装位置 `~/.dsh/skills/`。", "",
             "## 已安装（%d）" % len(installed), "",
             "| 技能 | 来源仓库 | 原始路径 | 体积 | 文件数 |", "|---|---|---|---|---|"]
    for r in installed:
        lines.append("| `%s` | %s | `%s` | %.1f KB | %d |" % (
            r["skill"], r["repo"], r["rel"], r["kb"], r["files"]))
    if rejected:
        lines += ["", "## 拒装（安全或体量）", ""]
        lines += ["- `%s`：%s" % (n, why) for n, why in rejected]
    lines += ["", "## 未安装的候选（按仓库）", ""]
    have = {r["skill"] for r in installed}
    for repo in sorted({r["repo"] for r in inv}):
        rest = [r for r in inv if r["repo"] == repo and r["skill"] not in have]
        lines.append("- **%s**：%d 个未装（%s 等）" % (
            repo, len(rest), "、".join(r["skill"] for r in rest[:6])))
    lines += ["", "## 未装技能怎么取用", "",
              "vendor 目录保留了解压后的完整仓库，需要某个技能时把它的目录复制到",
              "`~/.dsh/skills/<技能名>/` 即可；仓库来源与 Star 见同目录下的 SOURCES 记录。"]
    open(os.path.join(SKILLS, "ACADEMIC-SKILLS-MANIFEST.md"), "w", encoding="utf-8").write(
        "\n".join(lines) + "\n")
    print("\n清单写入", os.path.join(SKILLS, "ACADEMIC-SKILLS-MANIFEST.md"))


if __name__ == "__main__":
    main()
