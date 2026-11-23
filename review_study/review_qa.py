"""成品综述审查（review QA）的 CLI 壳：读 `article.md`、打印人类可读报告、写 `review_qa.json`、定退出码。

用法：
    python review_study/review_qa.py <article.md> [--json out.json]

每条检查输出 PASS / WARN / FAIL、证据与「改哪一节」的修法；退出码 0=PASS，1=WARN/FAIL。

**判据本体不在这里**——词表、阈值、`RULES_VER` 与所有「输入文本/结构 → 判定结果」的纯函数都在
`review_study/qa_rules.py`（可 import、无副作用）。站点构建器与 CI 断言请 import `qa_rules`，
不要 import 本模块（本模块只在 `__main__` 下才执行）。要改判定，改 `qa_rules.py` 并升 `RULES_VER`。

阈值 = 20 篇样本的「去极值均值」口径与其来源见 `qa_calibration.py`，说明写在 `qa_rules` 的 docstring。
"""

import datetime
import hashlib
import json
import os
import sys

try:  # 作为包成员被 import：`import review_study.review_qa`
    from . import qa_rules
except ImportError:  # 作为脚本直跑：`python review_study/review_qa.py`
    import qa_rules

DEFAULT_MD = os.path.join("litreview_out", "dossier-主题-中学物理教材", "article.md")
VERDICT_CN = {"PASS": "合格", "FAIL": "不合格：先改 FAIL 项",
              "NEEDS-POLISH": "可用但未达样本参照，需打磨"}


def run(md_path, out_json=""):
    """跑全部检查，返回写进 `review_qa.json` 的那份 dict（不打印、不退出）。"""
    md_bytes = qa_rules.canon_bytes(open(md_path, "rb").read())
    md_sha256 = hashlib.sha256(md_bytes).hexdigest()
    run_at = datetime.datetime.now().astimezone().isoformat(timespec="seconds")

    txt = md_bytes.decode("utf-8")
    lines = txt.splitlines()
    H2, H3, HEAD = qa_rules.headings(lines)
    body = qa_rules.prose_lines(lines)
    body_no_ref = qa_rules.prose_without_references(body)
    refs_sec = qa_rules.references_section(txt)
    cjk = qa_rules.count_cjk(txt)
    words = qa_rules.count_latin_words(body_no_ref)
    is_zh = qa_rules.is_chinese_text(cjk)
    L1 = qa_rules.first_level_titles(H2)
    refs = qa_rules.ref_entry_numbers(refs_sec)
    cites = qa_rules.inline_citation_numbers(body_no_ref)
    ref_nums = set(int(x) for x in refs)
    tables = qa_rules.count_table_lines(lines)
    ai_hits = qa_rules.ai_flavor_hits(body_no_ref)
    internal = qa_rules.process_info_hits(body_no_ref)

    res_nos = qa_rules.result_chapter_nos(H2)
    res_subs = qa_rules.result_subsection_titles(HEAD, res_nos)
    res_txt = qa_rules.result_block_text(lines, res_nos)
    res_paras = qa_rules.result_paragraphs(res_txt)
    meth_txt = qa_rules.chapter_section_text(lines, qa_rules.METHOD_SECTION_PAT)

    checks = []

    def add(name, ok, level, ev, fix):
        checks.append({"name": name, "status": "PASS" if ok else level, "evidence": ev, "fix": fix})

    def band(name, value, std, ev, fix):
        """低于项目标准（去极值均值）即 FAIL。"""
        add(name, qa_rules.meets_standard(value, std), "FAIL", ev + "（标准 %d）" % std, fix)

    ledger_hits = qa_rules.ledger_term_hits(meth_txt)
    add("结构：方法/结果/讨论/结论四块齐备",
        qa_rules.has_core_blocks(H2, res_nos),
        "FAIL", "、".join(t for _, t in H2),
        "缺哪节补哪节：方法章界定材料与纳排；方法章与讨论章之间的章节按内容命名并承载综合（不要求标题写「结果」）；讨论对比前人；结论独立成节")
    add("结构：方法章交代材料范围与纳排标准",
        qa_rules.method_chapter_declares_materials_and_criteria(meth_txt),
        "FAIL", "方法章 %d 字" % len(meth_txt),
        "方法章只写三件事：材料范围（来源一句交代）、纳入/排除的实质标准、综合与可比性规则；检索式、时间窗、获取与筛选过程不进正文")
    add("结构：有摘要与关键词",
        qa_rules.has_abstract(txt) and qa_rules.has_keywords(txt),
        "WARN", "摘要=%s 关键词=%s" % (qa_rules.has_abstract(txt), qa_rules.has_keywords(txt)),
        "补 150–250 字摘要（目的—方法—结果—结论）与 4–6 个关键词")
    add("结构：结果章有对照表", tables >= qa_rules.TABLES_MIN, "WARN", "表格行 %d" % tables,
        "加 1–2 张汇总表（纳入研究特征表或分类对照表）")
    add("纪律：正文无过程信息", not internal, "FAIL", "命中 %s" % (internal[:6] or "无"),
        "删掉锚点/缺口编号、素材包/契约/覆盖率等表述；过程信息留在 draft_audit 与对话框")
    add("纪律：参考文献已作者化",
        bool(refs) and not qa_rules.has_raw_ref_entry_ids(refs_sec),
        "FAIL", "条目 %d 条" % len(refs),
        "用 GB/T 7714 或 APA 补作者、刊名、卷期页；不能以 OpenAlex ID（W…）或自备文献编号（LOCAL-…）充当条目")
    add("纪律：正文引用与参考文献闭合", qa_rules.citation_closure_ok(cites, ref_nums),
        "FAIL", "正文引用 %s ｜ 文献 %s" % (sorted(cites)[:6], sorted(ref_nums)[:6]),
        "删除未被引用的条目，或补上对应引用")
    add("文风：无 AI 味高频词", not ai_hits, "WARN", str(ai_hits or "无"),
        "按 review-writing 技能的黑名单替换：直接给结论、拆排比句、去空转词")
    add("语域：方法章不含文献获取台账",
        not ledger_hits,
        "WARN", "方法章命中 %s" % (sorted(set(ledger_hits)) or "无"),
        "已发表综述不讲文献从哪来、怎么筛：方法章只留材料范围一句、纳排的实质标准、综合与可比性规则；"
        "检索式、时间窗、筛选与获取计数、评级流程退回 plan.json/fetch_report.json 与交接文档")
    if is_zh:
        band("体量：正文汉字数", cjk, qa_rules.ZH_STD, "汉字 %d" % cjk,
             "扩写：先补方法与讨论，再按主题扩写结果；不要堆形容词")
        band("体量：参考文献条数", len(refs), qa_rules.REF_STD_ZH, "文献 %d 条" % len(refs),
             "扩检索/补纳入研究：文献未达样本标准，跨研究比较会站不住")
    else:
        band("体量：正文词数", words, qa_rules.EN_STD, "英文词 %d" % words,
             "扩写：先补方法与讨论，再按主题扩写结果；不要堆形容词")
        band("体量：参考文献条数", len(refs), qa_rules.REF_STD_EN, "文献 %d 条" % len(refs),
             "扩检索/补纳入研究：文献未达样本标准，跨研究比较会站不住")
    band("结构：结果章二级小节数", len(res_subs), qa_rules.SUBS_STD,
         "结果小节 %d" % len(res_subs), "按主题拆小节（每节比较 2 篇以上），不要一篇一段")
    add("标题：一级标题 %d–%d 条、无疑问句" % (qa_rules.L1_MIN, qa_rules.L1_MAX),
        qa_rules.first_level_titles_ok(L1),
        "WARN", "一级 %d 条：%s" % (len(L1), " / ".join(L1[:8])),
        "按样本常见做法：数字编号 + 名词短语，3–9 条")
    checks.append({"name": "参考：结果章段落数（不计入判定）", "status": "PASS",
                   "evidence": "段落 %d" % len(res_paras), "fix": ""})

    fails = [c for c in checks if c["status"] == "FAIL"]
    warns = [c for c in checks if c["status"] == "WARN"]
    verdict = "PASS" if not fails and not warns else ("FAIL" if fails else "NEEDS-POLISH")

    print("== 成品综述审查 ==")
    print("判据版本:", qa_rules.RULES_VER, "| 运行时间:", run_at, "| 稿子 sha256:", md_sha256[:16])
    print("文件:", md_path, "| 汉字", cjk, "| 英文词", words, "| 参考文献", len(refs),
          "| 表格行", tables, "| 结果小节", len(res_subs))
    for c in checks:
        print("[%s] %s ｜ %s" % (c["status"], c["name"], c["evidence"]))
        if c["status"] != "PASS" and c["fix"]:
            print("      修法：%s" % c["fix"])
    print("结论：", VERDICT_CN[verdict])

    res = {"file": md_path, "rules": qa_rules.RULES_VER, "run_at": run_at, "sha256": md_sha256,
           "verdict": verdict, "cjk": cjk, "words": words, "refs": len(refs),
           "tables": tables, "res_subs": len(res_subs), "res_paras": len(res_paras),
           "thresholds": {"method": "sample trimmed mean (drop 1 min + 1 max, then average)",
                          "source": "review_study/qa_calibration.py（20 篇样本，17 篇可匹配）",
                          "ref_zh": qa_rules.REF_STD_ZH, "ref_en": qa_rules.REF_STD_EN,
                          "chars_zh": qa_rules.ZH_STD, "words_en": qa_rules.EN_STD,
                          "res_subs": qa_rules.SUBS_STD},
           "checks": checks}
    if out_json:
        json.dump(res, open(out_json, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return res


def main(argv):
    md = argv[1] if len(argv) > 1 else DEFAULT_MD
    out_json = ""
    if "--json" in argv:
        out_json = argv[argv.index("--json") + 1]
    res = run(md, out_json)
    return 0 if res["verdict"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
