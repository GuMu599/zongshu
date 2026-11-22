"""成品综述审查（review QA）：对 `article.md` 做机器可判的合格性检查。

用法：
    python review_study/review_qa.py <article.md> [--json out.json]

每条检查输出 PASS / WARN / FAIL、证据与「改哪一节」的修法；退出码 0=PASS，1=WARN/FAIL。

阈值口径（重要，来源写在 THRESHOLDS 注释里）：
  * 「样本参照」= 对 20 篇已发表综述中的 17 篇实测（3 篇因标题截断未匹配到 PDF）：
      - 参考文献：min 4 / P10 33 / median 85 / max 329（英文 P10 69）
      - 中文正文汉字：min 4678 / median ≈7459 / max 13335
      - 英文正文词数：min 3943 / P10 4434 / median 7681
      - 结果章二级小节：min 0 / median 2
  * 「工程下限」= 为防"太短/太薄"设的硬底线，**不是样本统计**：参考文献 15 条、中文正文 4000 汉字、
    英文正文 3000 词。低于工程下限判 FAIL；在工程下限与样本最小值之间判 WARN（低于样本最小值）。
  * 早期版本把"结果章段落 ≥8"当硬指标——那是没有样本依据的代理指标，已删除；改为看结果章二级小节数。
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

# 工程下限（heuristic）与样本参照（sample-derived, n=17）
REF_HARD, REF_SAMPLE = 15, 33
ZH_HARD, ZH_SAMPLE = 4000, 4678
EN_HARD, EN_SAMPLE = 3000, 3943
SUBS_HARD, SUBS_SAMPLE = 1, 2
L1_MIN, L1_MAX = 3, 9

txt = open(MD, encoding="utf-8").read()
lines = txt.splitlines()
H2 = [(i + 1, ln[3:].strip()) for i, ln in enumerate(lines) if ln.startswith("## ")]
body = "\n".join(ln for ln in lines if not ln.startswith("#"))
body_no_ref = body.split("## 参考文献")[0]
refs_sec = txt.split("## 参考文献")[1] if "## 参考文献" in txt else ""
cjk = len(re.findall(r"[\u4e00-\u9fff]", txt))
words = len(re.findall(r"[A-Za-z][A-Za-z\-']+", body_no_ref))
is_zh = cjk >= 1000
L1 = [t for _, t in H2 if re.match(r"^\s*\d{1,2}(?!\.\d)[\.\s]", t)]
res_subs = [t for _, t in H2 if re.match(r"^\s*3\.\d", t)]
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


def band(name, value, hard, sample, ev, fix):
    """三段判定：≥样本参照 PASS；≥工程下限 WARN；＜工程下限 FAIL。"""
    if value >= sample:
        add(name, True, "WARN", ev, fix)
    elif value >= hard:
        add(name, False, "WARN", ev + "（低于样本参照 %d）" % sample, fix)
    else:
        add(name, False, "FAIL", ev + "（低于工程下限 %d）" % hard, fix)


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
if is_zh:
    band("体量：正文汉字数", cjk, ZH_HARD, ZH_SAMPLE, "汉字 %d（样本 min %d）" % (cjk, ZH_SAMPLE),
         "扩写：先补方法与讨论，再按主题扩写结果；不要堆形容词")
else:
    band("体量：正文词数", words, EN_HARD, EN_SAMPLE, "英文词 %d（样本 min %d）" % (words, EN_SAMPLE),
         "扩写：先补方法与讨论，再按主题扩写结果；不要堆形容词")
band("体量：参考文献条数", len(refs), REF_HARD, REF_SAMPLE, "文献 %d 条（样本 P10 %d）" % (len(refs), REF_SAMPLE),
     "扩检索/补纳入研究：参考文献低于样本 P10，跨研究比较会站不住")
band("结构：结果章二级小节数", len(res_subs), SUBS_HARD, SUBS_SAMPLE,
     "结果小节 %d（样本中位 %d）" % (len(res_subs), SUBS_SAMPLE),
     "按主题拆小节（每节比较 2 篇以上），不要一篇一段")
add("标题：一级标题 %d–%d 条、无疑问句" % (L1_MIN, L1_MAX),
    L1_MIN <= len(L1) <= L1_MAX and not any(t.strip().endswith("?") for t in L1),
    "WARN", "一级 %d 条：%s" % (len(L1), " / ".join(L1[:8])),
    "按样本常见做法：数字编号 + 名词短语，3–9 条")
checks.append({"name": "参考：结果章段落数（不计入判定）", "status": "PASS",
               "evidence": "段落 %d" % len(res_paras), "fix": ""})

fails = [c for c in checks if c["status"] == "FAIL"]
warns = [c for c in checks if c["status"] == "WARN"]
verdict = "PASS" if not fails and not warns else ("FAIL" if fails else "NEEDS-POLISH")
print("== 成品综述审查 ==")
print("文件:", MD, "| 汉字", cjk, "| 英文词", words, "| 参考文献", len(refs),
      "| 表格行", tables, "| 结果小节", len(res_subs))
for c in checks:
    print("[%s] %s ｜ %s" % (c["status"], c["name"], c["evidence"]))
    if c["status"] != "PASS" and c["fix"]:
        print("      修法：%s" % c["fix"])
print("结论：", {"PASS": "合格", "FAIL": "不合格：先改 FAIL 项", "NEEDS-POLISH": "可用但未达样本参照，需打磨"}[verdict])
res = {"file": MD, "verdict": verdict, "cjk": cjk, "words": words, "refs": len(refs),
       "tables": tables, "res_subs": len(res_subs), "res_paras": len(res_paras),
       "thresholds": {"ref_hard": REF_HARD, "ref_sample_p10": REF_SAMPLE,
                      "zh_hard": ZH_HARD, "zh_sample_min": ZH_SAMPLE,
                      "en_hard": EN_HARD, "en_sample_min": EN_SAMPLE,
                      "subs_hard": SUBS_HARD, "subs_sample_median": SUBS_SAMPLE,
                      "source": "20 篇样本实测（17 篇可匹配），2026-11-22"},
       "checks": checks}
if OUTJSON:
    json.dump(res, open(OUTJSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
sys.exit(0 if verdict == "PASS" else 1)
