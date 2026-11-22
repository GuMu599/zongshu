---
name: litreview-review-audit
description: 成品综述的合格性审查（QA）——对 `article.md` 跑机器可判的检查（结构四块、方法章检索与纳排、摘要与表格、过程信息泄露、参考文献作者化与引用闭合、AI 味词表、体量、结果段落数、标题写法），输出 PASS / NEEDS-POLISH / FAIL 与「改哪一节、怎么改」。当用户问「这篇综述合格吗」「能不能投」「帮我审一下成品」「哪里还不像综述」时使用。不负责写作（review-writing）、不负责证据判定（evidence/citation-audit）、不负责契约校验（dossier）；语义是否被误读仍需人工或评审代理。
---

# 成品综述审查（review QA）

## 命令

```bash
python review_study/review_qa.py "litreview_out/dossier-主题-X/article.md" \
    --json "litreview_out/dossier-主题-X/review_qa.json"
```

退出码：0 = PASS；1 = NEEDS-POLISH 或 FAIL（便于脚本门禁）。
`review_qa.json` 里每条检查都有 `status / evidence / fix`，可直接喂给修改流程。

## 判什么（12 条，按三组）

| 组 | 检查 | 阈值 | FAIL/WARN |
| --- | --- | --- | --- |
| 结构 | 方法/结果/讨论/结论四块齐备 | 标题关键词 | FAIL |
| 结构 | 方法章含检索与纳排 | 正则命中 | FAIL |
| 结构 | 有摘要与关键词 | 标题/正文 | WARN |
| 结构 | 结果章有对照表 | ≥3 行表格 | WARN |
| 纪律 | 正文无过程信息 | 锚点/缺口编号、素材包、契约、覆盖率、本轮、可回溯 | FAIL |
| 纪律 | 参考文献已作者化 | 不以 `W\d+` 开头 | FAIL |
| 纪律 | 正文 [n] 与参考文献闭合 | 集合相等 | FAIL |
| 文风 | 无 AI 味高频词 | 值得注意的是/综上所述/赋能/闭环/抓手/成对排比 | WARN |
| 体量 | 正文 ≥ 4000 汉字 | 计数 | FAIL |
| 体量 | 参考文献 ≥ 15 条 | 计数 | WARN |
| 体量 | 结果章段落 ≥ 8 | 防「一篇一段」 | WARN |
| 标题 | 一级标题 3–12 条、无疑问句 | 计数/正则 | WARN |

阈值是经验值（来自 20 篇样本：正文 12–43 页、文献池 ≥15、结果章按主题聚合），目标期刊要求更高时按刊调整。

## 不合格时改哪（修法映射）

| 失败项 | 改哪里 | 怎么改 |
| --- | --- | --- |
| 四块不全 | 草稿 sections | 补 Methods/Discussion/Conclusions 的作者节（`kind: author`，不强制锚点） |
| 方法章缺检索/纳排 | Methods | 从 `plan.json` 抄检索式与时间窗；写纳入/排除标准、质量评估、提取流程 |
| 正文有过程信息 | 全篇 | 删锚点/缺口编号/「本轮/可回溯」；过程说明改成方法/局限的学术语言 |
| 参考文献是编号 | 文末 | 跑 `review_study/postprocess_article.py --refs` 补作者/刊名/卷期页 |
| 引用不闭合 | 正文或文献表 | 删未引条目，或补对应引用（`dossier --draft` 会报 `reference_uncited`） |
| AI 味词 | 全篇 | 按 review-writing 技能的黑名单替换：直接结论、拆排比、去空转词 |
| 体量不足 | Results/Discussion | 按主题扩写（每主题比较 2 篇以上），不要堆形容词 |
| 结果章段落过少 | Results | 把「一篇一段」改成主题段：一段内比较多项研究 |
| 标题写法 | 各级标题 | 数字编号 + 名词短语；不用问句；L1 3–9 条 |

## 审查流程图

```
article.md ──► review_qa.py ──► FAIL/WARN 清单 ──► 按映射改 draft.json
     ▲                                              │
     └──────── dossier --draft ◄────────────────────┘
                    │
                    └─► postprocess_article.py（表格 + 参考文献）──► 再跑 QA
```

每次改完 `draft.json` 都要重跑 `dossier --draft`（契约）与 `review_qa.py`（成品），两者都过才算交付；最终 Word 由 `md2docx.py` 生成（仅限最终文章，项目规则）。

## 与其它技能的分工

- 写作规范：`litreview-review-writing`（章节骨架、准入线、AI 味黑名单）。
- 证据与契约：`litreview-evidence` / `litreview-dossier`（引用关系、档位、数字回读）。
- 本技能只判「成品是否合格」，不做语义审稿；如果时间允许，再叠一轮无背景评审代理（见 `review_study/judge_verdict.json` 的做法）。

## 已知局限

- 汉字计数把英文摘要也算进正文；中英混排稿会偏松。
- 「结果段落数」是防罗列的低成本代理指标，不能证明综合质量。
- 阈值可按目标期刊下调/上调，但判定口径要写进 `review_qa.json` 以便复算。
