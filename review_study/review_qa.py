"""成品综述审查（review QA）：对 `article.md` 做机器可判的合格性检查。

用法：
    python review_study/review_qa.py <article.md> [--json out.json]

输出：每条检查的 PASS/WARN/FAIL、证据（行号/计数）、以及「改哪一节」的修法建议。
判定只覆盖可机器判的部分；语义质量（论证是否成立、引用是否被误读）仍需人工/评审代理。

检查项（按性质分三组）：
  A 结构：方法/结果/讨论/结论是否齐备；方法章是否有检索与纳排；是否有摘要与表格。
  B 纪律：正文是否混入锚点/缺口编号/契约/覆盖率等过程信息；参考文献是否作者化；[n] 是否闭合。
  C 文风与体量：AI 味词表；结果章段落数是否够（是否「一篇一段」）；全文字数；一级标题写法。
"""

import json
import os
import re
import sys

MD = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
    "litreview_out", "dossier-主题-中学物理教材", "article.md")
OUTJSON = ""
if "--json" in sys.argv:
    OUTJSON = sys.argv[sys.argv.index("--json") + 1]

txt = open(MD, encoding="utf-8").read()
lines = txt.splitlines()
H2 = [(i + 1, ln[3:].strip()) for i, ln in enumerate(lines) if ln.startswith("## ")]
body = "\n".join(ln for ln in lines if not ln.startswith("#"))
body_no_ref = body.split("## 参考文献")[0]
refs_sec = txt.split("## 参考文献")[1] if "## 参考文献" in txt else ""
cjk = len(re.findall(r"[\u4e00-\u9fff]", txt))
refs = re.findall(r"^\[(\d+)\]\s", refs_sec, re.M)
cites = set(int(x) for x in re.findall(r"\[(\d{1,3})\]", body_no_ref))
ref_nums = set(int(x) for x in refs)
tables = sum(1 for ln in lines if ln.strip().startswith("|") and ln.count("|") >= 3)
ai_words = ["值得注意的是", "综上所述", "不难发现", "赋能", "闭环", "抓手",
            "首先，", "其次，", "最后，", "不仅", "而且"]
ai_hits = {w: body_no_ref.count(w) for w in ai_words if body_no_ref.count(w)}
internal = re.findall(r"\b[SN]\d{4}\b|\bg[1-9]\d?\b|素材包|契约|锚点|本轮|可回溯|违规\s*[0-9]|覆盖率", body_no_ref)


def has(pat):
    return any(re.search(pat, t, re.I) for _, t in H2)


def sections_matching(pat):
    """把标题匹配 pat 的所有 ## 节拼起来（3 / 3.2 / 3.3 都算「结果」区）。"""
    out, on = [], False
    for ln in lines:
        if ln.startswith("## "):
            on = bool(re.search(pat, ln[3:], re.I))
            if on:
                out.append("")
            continue
        if on:
            out.append(ln)
    return "\n".join(out)


res_txt = sections_matching(r"^\s*3(\.|\s)|结果|results?|findings?")
res_paras = [p for p in re.split(r"\n{2,}", res_txt) if len(re.findall(r"[\u4e00-\u9fff]|[A-Za-z]", p)) > 60]
meth_txt = sections_matching(r"^\s*2(\.|\s)|方法|method")
checks = []


def add(name, ok, level, ev, fix):
    checks.append({"name": name, "status": "PASS" if ok else level, "evidence": ev, "fix": fix})


add("结构：方法/结果/讨论/结论四块齐备",
    has(r"方法|method") and has(r"结果|results?|findings?") and has(r"讨论|discussion") and has(r"结论|conclusion"),
    "FAIL", "、".join(t for _, t in H2), "缺哪节补哪节：方法章写检索与纳排，结果按主题综合，讨论对比前人并写局限，结论独立成节")
add("结构：方法章含检索与纳排",
    bool(re.search(r"检索|search", meth_txt, re.I)) and bool(re.search(r"纳入|排除|inclusion|exclusion", meth_txt, re.I)),
    "FAIL", "方法章 %d 字" % len(meth_txt), "方法章补：数据库、时间窗、检索式、纳入/排除标准、质量评估、提取流程")
add("结构：有摘要与关键词", bool(re.search(r"摘要", txt)) and bool(re.search(r"关键词|keywords?", txt, re.I)),
    "WARN", "摘要=%s 关键词=%s" % (bool(re.search(r"摘要", txt)), bool(re.search(r"关键词|keywords?", txt, re.I))),
    "补 150–250 字摘要（目的—方法—结果—结论）与 4–6 个关键词")
add("结构：结果章有对照表", tables >= 3, "WARN", "表格行 %d" % tables,
    "加 1–2 张汇总表（纳入研究特征表或分类对照表）")
add("纪律：正文无过程信息", not internal, "FAIL", "命中 %s" % (internal[:6] or "无"),
    "删掉锚点/缺口编号、素材包/契约/覆盖率等表述；过程信息留在 draft_audit 与对话框")
add("纪律：参考文献已作者化", bool(refs) and not re.search(r"^\[\d+\]\s*W\d", refs_sec, re.M),
    "FAIL", "条目 %d 条" % len(refs), "用 GB/T 7714 或 APA 补作者、刊名、卷期页；不能以 OpenAlex ID 充当作者")
add("纪律：正文引用与参考文献闭合", cites and cites <= ref_nums and ref_nums <= cites,
    "FAIL", "正文引用 %s ｜ 文献 %s" % (sorted(cites)[:6], sorted(ref_nums)[:6]),
    "删除未被引用的条目，或补上对应引用")
add("文风：无 AI 味高频词", not ai_hits, "WARN", str(ai_hits or "无"),
    "按 review-writing 技能的黑名单替换：直接给结论、拆排比句、去空转词")
add("体量：正文 ≥ 4000 汉字", cjk >= 4000, "FAIL", "汉字 %d" % cjk,
    "综述体量不足：先补方法与讨论，再按主题扩写结果，不要堆砌形容词")
add("体量：参考文献 ≥ 15 条", len(refs) >= 15, "WARN", "文献 %d 条" % len(refs),
    "扩检索或补纳入研究；少于 15 条很难支撑跨研究比较")
add("体量：结果章段落 ≥ 8（防一篇一段）", len(res_paras) >= 8, "WARN", "结果段落 %d" % len(res_paras),
    "把「一篇一段」改成按主题聚合，每段比较 2 篇以上")
add("标题：一级标题 3–12 条且无疑问句",
    3 <= len(H2) <= 12 and not any(t.strip().endswith("?") for _, t in H2),
    "WARN", "一级 %d 条" % len(H2), "按样本常见做法：数字编号 + 名词短语，3–9 条")

fails = [c for c in checks if c["status"] == "FAIL"]
warns = [c for c in checks if c["status"] == "WARN"]
verdict = "PASS" if not fails and not warns else ("FAIL" if fails else "NEEDS-POLISH")
print("== 成品综述审查 ==")
print("文件:", MD, "| 汉字", cjk, "| 参考文献", len(refs), "| 表格行", tables)
for c in checks:
    print("[%s] %s ｜ %s" % (c["status"], c["name"], c["evidence"]))
    if c["status"] != "PASS":
        print("      修法：%s" % c["fix"])
print("结论：", {"PASS": "合格", "FAIL": "不合格：先改 FAIL 项", "NEEDS-POLISH": "可用但需打磨 WARN 项"}[verdict])
res = {"file": MD, "verdict": verdict, "cjk": cjk, "refs": len(refs),
       "tables": tables, "checks": checks}
if OUTJSON:
    json.dump(res, open(OUTJSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
sys.exit(0 if verdict == "PASS" else 1)
