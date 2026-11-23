---
name: litreview-dossier
description: 写作契约层（dossier）——把 review/extract/analysis 四份已落盘产物装配成写作素材包（S#### 论点锚点 + N#### 数值锚点 + 契约 + 草稿格式），对写好的 draft.json 做引用结构校验（档位、编号、参考文献池、缺口声明、分节覆盖率、数字逐字回读、禁用词），过检后渲染 article.md。当用户要「把已核验证据写成综述」「成稿前先过契约」「这句的数字能不能回溯」「按素材包写 draft」「为什么草稿被拒」时使用。不用于联网检索（topic-plan）、下载判定（fulltext-gate）、选句（intent-claims）、数值抽取（structured-extract）、可比性判断（corpus-analysis）；本层不写正文（硬规则 16）。
---

# 写作契约层（dossier，全程离线）

> 「硬规则 N」的编号与全文只在总纲 `litreview-evidence` 里定义；运行环境（`PYTHONIOENCODING=utf-8`、凭证键名）也以总纲为准。

这一层解决的是「写作者不编造」的最后一公里：成稿的每一句都必须**声明引用哪几条锚点**，
锚点字面串是原文、页码随锚点留存；数字要能在所引锚点的字面串里逐字读回。
它只验**引用关系**，不验文采、不生成句子（硬规则 16）。

> 本层只验引用关系、只渲染学术内容：`article.md` 里不出现锚点编号、缺口编号、覆盖率、契约违规数——
> 这些过程信息留在 `draft_audit.md` 与对话框（项目规则，见 `AGENTS.md` 与 `litreview-review-writing` 技能）。

## 命令

```bash
PYTHONIOENCODING=utf-8 python -m litreview dossier --cell 主题-无人机配送   # 装配素材包
PYTHONIOENCODING=utf-8 python -m litreview dossier --draft "…/draft.json"  # 契约校验 + 渲染交付稿
PYTHONIOENCODING=utf-8 python -m litreview dossiertest                     # 离线自检（80 条断言）
PYTHONIOENCODING=utf-8 python -m litreview inbox                           # 自备文献逐份报四重校验结论
PYTHONIOENCODING=utf-8 python -m litreview inboxtest                       # 通道自检（8 例 51 条断言）
```

本层**不认得「本地」这个概念**，也不该认：使用者自备的 PDF 由 `inbox` 层产出 `LOCAL-<sha8>` 编号与带页码的
逐字论点，进到 `review_ledger.json` 的 `claims` 之后，`quote_anchors()` 照样把它们变成 `S####` 锚点、
`reference_pool()` 照样把那篇收进参考文献池（档位 `fulltext`、host 记 `local`），锚点号**不给本地通道另造前缀**。
这条落点由 `litreview/test_inbox.py` 的第 8 例 `dossier_carries_local_evidence`（8 条断言）把守——它同时证明
「纳入证据链」不止走到 review 层，也走到了写作层。

装配会自动定位三份上游产物（`review/review_ledger.json`、`extract/extract.json`、`analysis/analysis.json`，
`--cell` 时优先 `litreview_out/<base>-<cell>/`），三份 `signature.cell` 必须一致，否则直接拒绝。

## 产物六件

| 文件 | 内容 |
| --- | --- |
| `contract.json` | 契约：分节、锚点池、参考文献池、禁令、缺口清单、违规码 |
| `anchors.json` | 锚点池（写作取词的唯一来源） |
| `dossier.md` | 人读版素材包：分节可用锚点、可比性、缺口、禁令、草稿格式 |
| `draft.example.json` | 草稿模板（照它填） |
| `draft.json` | 写作者填的成稿草稿（本层只读） |
| `article.md` + `draft_audit.md` | 过检后渲染的交付稿与校验报告 |

## 锚点编号规则（重跑稳定）

- 论点锚点 `S####`：按 `(文献, 页码, 字面串)` 排序后编号；同一篇里重复片段去重。
- 数值锚点 `N####`：按 `(文献, 页码, 指标, 值, 单位, 字面串)` 排序；`tokens` 含 `value`、区间两端与样本量，
  所以「区间右端」「区间左端」「样本量」都能被回读。
- 档位沿用 review：`fulltext` 支撑 `detail`，`abstract` 只能支撑 `conclusion`，`metadata` 不进正文。

## 契约里的分节

| 节 | kind | 来路 |
| --- | --- | --- |
| `S1..Sn` | theme | 分析层指标组合簇（可比的那一组），`min_cites` 至少 1 |
| `X1` | comparison | 跨篇分歧；两侧锚点都要给 |
| `B1` | corpus | 摘要档文献：只用于交代研究版图，不能当实验证据 |
| `Z1` | corpus | 中文侧证据：条数少就显式说明 |
| `G1` | gap | 缺口节，`must_state_gaps` 逐条声明；`gap_notes` 带人读说明 |

## 草稿格式

```json
{"rules":"契约版本","cell":"主题","title":"…",
 "sections":[{"id":"S1","title":"可选：成稿里的小节名",
              "sentences":[{"s":"正文句子。","strength":"detail","anchors":["N0001","S0007"]}]},
             {"id":"G1","gaps":["g2","g5"],"sentences":[{"s":"…","strength":"conclusion","anchors":["S0002"]}]}],
 "references":["https://openalex.org/W…"]}
```

- `strength` 只允许 `detail` / `conclusion`；`reference` 档不进正文。
- `gaps` 只对 `G1` 有意义，必须覆盖 `must_state_gaps` 全集。
- `references` 是**草稿自己的**参考文献表：列了的必须被正文引用，没列的素材池条目不算违规（池是备料，不是配额）。
- 正文句子**不要**写锚点编号（`S0001` 会被数字回读当成 `0001`）；编号走 `anchors` 字段。

## 14 个违规码

| 码 | 判据 | 修法 |
| --- | --- | --- |
| `stale_contract` | 草稿 `rules` ≠ 契约版本 | 重跑装配，按新契约改 |
| `section_missing` | theme/comparison/gap 节缺失 | 契约要求的节必须有 |
| `section_empty` | 该节没有句子 | 补句或说明为何为空 |
| `no_evidence` | 句子没引锚点 | 每句至少一条锚点 |
| `anchor_unknown` | 锚点编号不在池里 | 用 `anchors.json` 里的编号 |
| `detail_on_abstract` | detail 级引了摘要档锚点 | 降为 conclusion，或换 fulltext 锚点 |
| `work_not_in_pool` | 引了没列进参考文献的文献 | 补 `references` 或换锚点 |
| `reference_not_in_pool` | 列了池外文献 | 删掉；池外没有证据 |
| `reference_uncited` | 列进参考文献却没被正文引用 | 引用它，或从 `references` 删掉 |
| `gap_not_stated` | G1 没声明 must_state 缺口 | 补齐 `gaps` |
| `bad_strength` | 档位不是 detail/conclusion | 改档位 |
| `number_not_anchored` | 句子里的数字在所引锚点字面串里读不回来 | 换锚点、删数字或补检索 |
| `section_under_cited` | 本节引用本簇文献数 < `min_cites` | 补引本簇锚点 |
| `forbidden_term` | 主题/对照节出现 0 命中词（`dispatch`/`uav`/`低空物流`/`无人机配送`/`调度`/`路径规划`） | 换中性表述；检索范围说明放进 Z1/B1/G1 |

## 数字回读口径

- 用**值**比对：`4,777.05` 与 `4777.05`、`39` 与 `39.0` 视为同值；锚点字面串本身一个字不改（硬规则 17）。
- 区间两端都要出现在所引锚点的字面串里；只写右端可以，但要能读回。
- 年份由锚点 `year` 元数据背书（「2023 年的实验」不算编造）；但 `2025 次` 这种计数必须真的出现在字面串里。
- 只查**所引**锚点，不查全部池子：引用哪几条，就只能在哪几条里读。

## 渲染规则（`article.md`）

- 标题取自草稿；每节标题优先用草稿的 `title`（可写成「二、成本」），否则回落到契约标题。
- 引用编号按 `references` 顺序，一句多锚点合并成一个编号，不重复上标。
- G1 的缺口按 `gap_notes` 逐条落成文字，不让读者对编号猜。
- 文首给「引用几篇 / 正文几句 / 用到多少条锚点」的分级说明；渲染只做映射，**不改写句子**。

## 自检覆盖（`dossiertest`）

编号稳定与可回查、文献池口径（元数据档无锚点不进池）、分节来路、禁令分区（主题节判、缺口节放行）、
好草稿零违规、14 类注入违规逐条命中、数字回读（千分位/年份/区间/编造/计数）、
渲染引用顺序与缺口文字、真实契约结构核对（产物缺失时跳过那一组）。

## 已知局限

- 锚点质量受上游抽取影响：参考条目、版式行、作者简介也会成为 quote 锚点。**写稿前先读 literal**；
  实测 `W4394867680`、`W4411550704` 的锚点不可用，本轮成稿因此没有引用它们（池里仍保留）。
- 参考文献的**编号**由本层管，**著录**不在本层：`article.md` 里是 `W*` / `LOCAL-*` 裸编号，
  成稿后必须由 `python review_study/postprocess_article.py <article.md> --table … --refs` 换成
  GB/T 7714 条目（T10，已实现）。两种编号两种来路，绝不混用：`W*` 联网按 id 批量补著录，
  `LOCAL-*`（使用者自备文献，硬规则 21）**不在任何数据库里**，只能离线读 review 产物目录的
  `local_meta.json`（`--local-meta` 指定，缺省按成稿同目录→上一级→`litreview_out/*/` 找）；
  找不到就直接退出报错，**绝不把裸编号留在成品里**，也不编造作者、刊名或访问路径。
- `min_cites` 只能防「整节没引本簇文献」，防不了内容空泛；语义是否成立仍要靠评审与回查。
- 渲染是结构映射，不做润色，也不判断句子与锚点的语义距离——机器能证结构与数字，证不了「这句话说得对不对」。

## 实测基线（2026-11-20，`主题-无人机配送`）

素材包 82 条锚点（论点 69 / 数值 13）、8 个分节、40 篇文献池、装配期自证 0 条；
成稿 34 句、38 篇参考文献、违规 0；`article.md` 6 页（项目规则：只有最终文献文章可另存 Word，其余一律 Markdown，不导出 PDF）。
其中 B1 25 篇摘要档只作研究版图，S1–S4 各靠 1–2 篇全文的数值支撑，Z1 的 9 篇中文里只有 2 篇直接相关——
这正是本层要逼出来的诚实结果：证据不够就按缺口写，不拿相邻领域冒充主题结论。
