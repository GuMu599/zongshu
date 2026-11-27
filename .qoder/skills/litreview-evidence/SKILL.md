---
name: litreview-evidence
description: litreview 包的入口与总纲——「可验证证据链」综述管线的命令地图、模块职责、以及唯一权威的 21 条硬规则（都是实测换来的教训），并把具体工作路由到十二个子技能：主题检索计划、全文闸门与失败分类、意图选句与成稿装配、结构化数值抽取、语料分析与可比性、写作契约与成稿校验、综述成文与语言规范、成品合格性审查、Word 落版格式、引文一致性审计、覆盖率矩阵与目标验收、OpenAlex 成本与熔断。当用户提「litreview」「证据链综述」「这套东西怎么跑」整体架构、要判断该用哪条链路/哪个子命令，或改代码前需要核对硬规则编号，或问「自己下的论文能不能进来」「自备文献放哪里」时使用。具体的检索式写法/闸门判定/选句档位/数值判别/可比性口径/契约草稿/成文与去 AI 味/成品审查/Word 排版/违规修法/矩阵口径/额度估算请走对应子技能，不在本总纲重复（避免两处真相）。
---

# litreview：证据分级的文献综述管线（总纲 / 路由）

产品定位不是「AI 写综述」，而是**每条引用都能回溯到已核验的原文片段**：`evidence.py` 验证片段的字面存在与位置，不证明片段在语义上支持作者的整句主张。作者必须逐条核对论点与原文是否相符；拿不到全文就降档，不许编细节。界面和自动 QA 不得把“引用可定位”宣传成“结论语义已核验”。

改任何 `litreview/*.py` 之前先读下面的硬规则；改完至少跑 `fetchtest`（碰下载判定逻辑）、`reviewtest`/`selftest`（碰选句、审计逻辑）、`extracttest`（碰抽取判定 `_labelish`/量纲表/区间正则，硬规则 17）、`analyzetest`（碰聚类、可比性与缺口口径，硬规则 18）、`dossiertest`（碰锚点编号、草稿校验与渲染，硬规则 19）或 `inboxtest`（碰自备文献入池、缓存落点与空文件夹零影响，硬规则 21）。

## 环境

工作目录 `E:/Qoder/黑客松作品`（Windows + Git Bash）。控制台是 GBK，**任何跑 Python 的命令都要带 `PYTHONIOENCODING=utf-8`**，否则中文日志抛 `UnicodeEncodeError`。凭证只从环境变量读：`OPENALEX_API_KEY`、`OPENALEX_MAILTO`（键名，值不入库、不进演示稿）。

## 命令地图

| 命令 | 联网 | 用途 | 归口子技能 |
| --- | --- | --- | --- |
| `selftest` | 否 | 九类坏引文必须 100% 检出且零误报 | citation-audit |
| `fetchtest` | 否 | 四重校验 + 六类互不合并（12 例合成，含真页栅格化扫描件） | fulltext-gate |
| `reviewtest` | 否 | 档位、抽句、坏引文注入、端到端产物 | intent-claims |
| `plan --plantest` | 否 | 检索计划层自检（桩替换 search/fetch） | topic-plan |
| `key` | 1 次极便宜 | 确认 key 已激活 + 当前窗口额度余量 | openalex-cost |
| `plan --file … --dry` | 否 | 校验检索式并预估美元/秒 | topic-plan |
| `plan --file …` | 是 | 新主题：检索切片落盘 + 闸门后预取全文 | topic-plan |
| `review --cell X [--per-doc 3]` | 否 | 离线装配骨架 + 引文审计 + 覆盖缺口表（产物全 Markdown/JSON）；默认并入 `litreview_inbox/`，`--no-local` 只用网络切片 | intent-claims |
| `review --check` | 否 | 对已装配成稿逐字回查 | citation-audit |
| `extract --cell X [--limit 40] [--per-doc 4]` | 否 | 已核验全文 → 指标×数值结构化对照表（同样默认并入自备文献，`--no-local` 关掉） | structured-extract |
| `extracttest` | 否 | 抽取层自证（字面回读、标号剔除、注入假字段） | structured-extract |
| `inbox [--dir X] [--json]` | 否 | 逐份自备 PDF 的四重校验结论、`LOCAL-<sha8>` 编号、降档与缺著录原因 | fulltext-gate |
| `inboxtest` | 否 | 自备文献通道自检：入池去重、缓存落点、逐字回溯、**空文件夹产物逐字节相同** | fulltext-gate |
| `analyze --cell X [--src …]` | 否 | extract.json → 切面命中率/指标组合簇/时间演进/跨篇分歧/缺口 | corpus-analysis |
| `analyzetest` | 否 | 分析层自证（引用可回查、可比条件、注入假簇假冲突必抓） | corpus-analysis |
| `dossier --cell X` | 否 | 四份产物 → 写作素材包：锚点池 + 契约 + draft 格式 | dossier |
| `dossier --draft draft.json` | 否 | 草稿契约校验；过检后同时渲染 `article.md` | dossier |
| `dossiertest` | 否 | 契约层自证（编号稳定、坏草稿逐条抓、渲染可复算） | dossier |
| `check --cell 材料\|zh` | 可选 `--live` | 真语料引文基线 | citation-audit |
| （写作规范，非命令） | — | 综述章节骨架、什么能进正文、去 AI 味、投稿前 15 条自检 | review-writing |
| `python review_study/review_qa.py <article.md>` | 否 | 成品合格性检查（14 条，PASS/NEEDS-POLISH/FAIL + 修法） | review-audit |
| `python review_study/md2docx.py <article.md> <out.docx>` | 否 | 按中文论文规范落版（字体/字号/行距/缩进/参考文献悬挂/页码） | word-format |
| `sweep [--only …]` / `--from-rows --force` | 是 / 否 | 40 学科矩阵扫描 / 离线复判存量 | coverage-sweep |
| `report` | 否 | 只重画矩阵表 | coverage-sweep |
| `audit [--full]` | 否 | 目标验收十二条（只读复算磁盘证据，含自备文献不入版本库、网络切片不带 `abstract`） | coverage-sweep |

产物：`litreview_out/sweep_state.json`、`coverage_matrix.txt`、`sweep_log.txt`、`host_reputation.json`、`rows/`（原始检索切片，数字可离线复算）、`plans/`、`review/`（`review_draft.md` 骨架 + `review_audit.md` 审计 + `review_ledger.json` 账本 + `review_check.md` 逐字回查 + 有自备文献时的 `local_meta.json`，全部 Markdown/JSON）、`extract/`、`analysis/`（分析 json/md，引用可回查 extract.json）、`dossier[-<cell>]/`（`contract.json` 契约、`anchors.json` 锚点池、`dossier.md` 素材包、`draft.json`→`article.md` 成稿与 `draft_audit.md`）；`litreview_cache/` 只存**完整**文件，截断另存 `*.trunc` 永不进缓存；`litreview_inbox/` 是使用者自备 PDF 的入口（不进 git，见硬规则 21）。

## 模块职责

| 模块 | 职责 |
| --- | --- |
| `config.py` | 凭证、路径、`FetchPolicy`、`Budget`（pacing / 退避 / 熔断地板） |
| `disciplines.py` | 40 个学科的 en/zh 检索式与年份窗口；`validated=True` 标记已实测复核的学科 |
| `search.py` | OpenAlex `/works`：记账、限流分类、401/403 不重试、排序口径随结果落盘 |
| `gate.py` | 下载前闸门：已知 403 主机、`pdf_url` 实为 HTML、低信号中文 OA 出版商、主机信誉快照；`local://` 走独立分支（判 fulltext、不参与下载排队） |
| `fetch.py` | 流式下载 + 四重校验（`%PDF`/`%%EOF`/页数/正文字数）+ 六类判定 + Europe PMC XML 通道；`IMPL` 判定版本号 |
| `fetchtest.py` | 离线自证：文件侧 6 例走 `inspect_file`、网络侧 6 例走 `classify`，两条路必须同构 |
| `evidence.py` | 完整全文 → 页级文本 + 归一化索引 → `Doc.find/locs` 返回命中页与命中方式 |
| `verify.py` | 引文一致性审计（9 类）：`selftest()` 合成、`corpus_from_row()`+`realtest()` 真语料 |
| `sweep.py` | 全学科扫描、抽样、span 探针、信誉回灌、矩阵渲染 |
| `audit.py` | 目标验收：把每条硬性要求复算成 PASS/FAIL 表 |
| `plan.py` | 研究计划层：校验计划 → 预估钱与秒 → 检索切片（与 `rows/` 同构、可续跑）→ 按主机轮转预取全文。**语义解析不在此**，检索式与 `intent` 由 agent 写 |
| `review.py` | 离线成稿装配：意图条件化选句 → 档位定表述强度 → 审计 → 覆盖缺口表（产物 `review_draft.md` / `review_audit.md` / `review_ledger.json`，不产出 HTML） |
| `extract.py` | 结构化抽取：正文行 → 指标/数值/单位/方法/数据集/样本量/变化区间，字段只存字面子串+偏移；`verify_records` 复算三类证据 |
| `test_extract.py` | 抽取层离线自检（133 条断言，含真语料同构行与端到端产物） |
| `analysis.py` | 分析层：只吃 extract.json + rows 的 meta → 切面命中率、指标组合簇、时间演进、跨篇分歧、缺口；`check()` 复算每条引用 |
| `test_analysis.py` | 分析层离线自检（80 条断言，含注入假簇/假切面/假冲突与端到端产物） |
| `dossier.py` | 写作契约层：四份产物 → `S####`/`N####` 锚点池 + 契约 + 草稿校验 + 交付稿渲染；不写正文（硬规则 16） |
| `test_dossier.py` | 契约层离线自检（80 条断言：编号稳定、14 类违规逐条抓、数字回读、渲染引用顺序） |
| `inbox.py` | 使用者自备文献通道：`litreview_inbox/` 的 PDF → `LOCAL-<sha8>` 记录形状 + 同名侧车元数据 + 并池时同 DOI 去重与复制进缓存（`stage`）；不联网、不改网络侧名单与判定（硬规则 21） |
| `test_inbox.py` | 自备文献通道离线自检（51 条断言，8 例：入池、四重校验降档、逐字回溯与定位、同 DOI 去重、缓存冲突拒绝、**空文件夹产物 SHA256 相同**） |

## 硬规则（唯一权威编号表，子技能按编号引用）

1. **闸门前置于下载。** 中文 zh+OA 池里 PDF 名义覆盖 75–99%，但零被引占 40–88%，多数学科的中文第一 PDF 主机是灌水出版商。先放行再下载，否则预取预算全花在水刊上。
2. **失败四类绝不合并。** `blocked`(403) / `not_pdf`(返回 HTML) / `partial`(截断) / `scanned`(无文本层) 可修性完全不同：`partial` 是预算问题，`blocked` 是版权墙。把 `partial` 记成"不可得"会低估覆盖率。
2b. **四重校验按通道两套口径。** Europe PMC `fullTextXML` 没有 `%PDF` 头也没有"页"，等价四项是：整篇收完 / 能解析出可定位的节 / 正文字数达标。用 PDF 标准会造假失败（实测 3 条 PMC 全文被判 `magic=False pages=0`）。
3. **每个数字带口径。** `sort=relevance_score:desc` 与 `cited_by_count:desc` 的 pdf% 差约 2 倍；矩阵 `signature` 必须和引用数字一起给出；缓存命中另算，`sampled_fresh` 才是本轮实测。
4. **档位决定表述强度。** `metadata` 只进参考文献；`abstract` 只支撑结论级转述；`detail`（数值/样本量/方法）必须有 `verdict=ok` 的全文 + 可定位 `quote` + 页码。
5. **页码只允许出现在全文档。** 摘要档写页码即 `truncated_as_fulltext`；摘要档的片段要和存下来的摘要正文逐字比对，比不中就是 `span_not_found`——"反正没全文"不是放过编造的理由。
6. **闸门名单由实测回灌，一轮内固定。** 某主机抽样 ≥2 条且零成功且全为同一失败类型时，下一轮下载前即踢掉（实测例：`ojs.aaai.org` 2/2 返回 HTML）。一次运行只在开始时读入快照、跑完再写，避免同一张矩阵前后口径不一致；因此不要并发跑两个写状态的命令。
7. **中文判定不信 `language` 字段。** 用标题 CJK 计数；`language:zh` 会把英文文献标成 zh。
8. **慢站要放宽读超时。** `timeout=(10,30)` 曾让 `sci-open.net` 从 8/16 假阴成"半数不可得"；现默认读超时 60s、重试 120s、`max_bytes` 32MB（11.7MB 的大综述很常见）。
9. **全文抓取只能离线并发预取。** 8 worker 下 arXiv 单流约 11kB/s，100 篇英文要 40–60 分钟，绝不能放进现场演示的同步路径。现场用预置结果 + 缓存兜底。
10. **凭证不外泄。** `litreview_out/*`、`litreview_cache/*`、`probe/`、`*/.env` 不进 git；演示稿与任何产物不出现 key 与邮箱；打印配置时只打键名/是否配置。
11. **按字符数定的阈值一律对中文另算。** 中文一行 30 字上下就换行，按拉丁 40/60 字符筛会让 zh 候选 0 条（实测 计算机/AI|zh 探针 0/2）；同样地，"短于 24 字符不值得一句"会把 `总成本由4777.05元降至4723.62元。` 这种完整中文结果句丢掉，而 `(?<![\w.])` 这类顾断言（Python 的 `\w` 含汉字）会把 `成本降低11.43%` 全判成标识符。取行走 `evidence.body_lines`，句子门槛走 `review.sent_min_len`，**"是不是汉字为主"只允许 `evidence.is_cjk_text` 一处判据**。
12. **页码按"全部命中页"判。** 页眉与重复摘要会让同一行出现在多页，`claim.page ∈ doc.locs()` 才算对上；只比首命中页会造假 `page_mismatch`。
13. **复判不重跑检索。** `sweep --from-rows` 复用 `rows/` 首次落盘的切片：零检索花费，也不会把 `relevance_score` 排序抖动误读成覆盖率变化。改了判定逻辑必须用它统一重跑，否则矩阵混两套 `impl`。
14. **验收只认 `audit --full`。** 它不复述矩阵数字，而是重新打开每个 `verdict=ok` 文件跑四重校验、把已下载 URL 主机与**整个缓存目录文件名**同黑名单求交、现跑 `fetchtest`/`selftest`/真语料 `realtest`、再扫产物凭证。任何"已经做到"的说法都要能在这张表里对上号。
15. **span 探针按 `impl` 分组判定。** 只要求**当前判定版本**的行取词页==命中页全中；旧版本存量单列为"待复判"。既不会因存量未重跑而误报通过，也不会因存量而误报失败。
16. **写作由 agent 完成，不引入第二个模型 API。** 本管线只负责「证据 ↔ 表述强度」的代码判定，成文措辞由 agent 在 dossier（切片 + 已核验全文 + 论点集）上手写；缺哪句的证据就补检索或降表述，不许用生成器糊过去，也不许为省事把审计结论当文案模板。

17. **抽取层不产生原文之外的任何字符串，标号数字不是测量值。** 结构化字段只允许存 span 的字面子串 + 可复算偏移，数值要能从同一字面串读回，抽不出就留空不推断。表号/图号/公式号/章节标题号/算例编号/条目号/比值两端/复合修饰语/符号下标/括号里的定义域/裸 0-1/与指标量纲不配的单位，全部不是取值；`from…to`（中文 `由…至…`）紧邻指标的那个数字是**改进前**，结果取区间右端、负号留在字面串里、区间必须包住所选数值。判别放松一条就要有断言收紧一条来兜——实测同一份语料从 23 条含 `cost = 1`、`cost = 30 km/h` 的假记录收敛到 13 条零自证问题。详见 `litreview-structured-extract`。

18. **分析层不比不可比的东西，也不给没来路的名字。** 跨篇数值只在「同指标 + 同量纲（`canon_unit` 折算后）+ 不同文献」之间比；没带单位的记录一律不进比较；同一篇里既有升又有降是它报告了两种情形，不算跨篇矛盾；数据集/方法名没对上就写「口径未对齐」，不写成"结论冲突"。主题簇按**指标组合**归，意图词命中率 ≥60% 只能算背景词、不能拿来分节，命中率 0% 的词（实测 无人机配送/路径规划/调度 在 5 篇有数值记录的文献里一次都没出现）只存在于检索式而不存在于证据句。**切面命中率的分母是有数值记录的文献，不是整个文献池**——写缺口时必须把分母写出来，否则会把「13 条数值记录里没命中」误读成「40 篇文献里都没出现」。方法列只认论文点名的 `model` 字面串，没点名就按文献成行并标「方法未点名」——拿主题名顶替方法名是假归因。详见 `litreview-corpus-analysis`。

19. **写作契约层只验引用关系，不写正文；池是备料不是配额。** `dossier` 把 review/extract/analysis 装配成 `S####`（论点句）/`N####`（数值）锚点池与契约，正文由 agent 写（硬规则 16）。锚点编号只由（文献, 页码, 字面串）决定，重跑不跳号。草稿只允许 `detail`（必须引 `tier=fulltext` 锚点）与 `conclusion`（摘要档只能到这一档）两种表述强度，14 类违规码逐条可复算：正文里的每个数字必须能在**所引锚点**的字面串里读回（`4,777.05` 与 `4777.05` 同值放行，锚点字面一个字不改；年份由锚点 `year` 背书，但 `2025 次` 这种计数不许靠年份蒙混），`min_cites` 按**本簇文献**计，`reference_uncited` 只查草稿**列进参考文献**却没被正文引用的条目（素材池里没引的条目不是违规），禁用词只在主题/对照节判（Z1/B1/G1 允许交代检索范围）。过检后 `check()` 直接渲染 `article.md`：引用编号按参考文献顺序、一句多锚点合并成一个编号、缺口逐条落成文字——渲染只做映射，不改写句子。

20. **入口约束：没有具体方向不开工，方向不明就追问到明确为止。** 用户只报「某门学科的综述」不算方向明确。学科尺度上本管线无法自证代表性：`search.py` 只落 `n_returned`，从不记 OpenAlex 的 `meta.count`，所以"看了该学科多少分之一"在磁盘上答不出来；实测能答的只有窄主题——中学物理教材 80/1099=7.3%、无人机配送 40/400=10.0%。开工的最低信息是**一个范围可判定的问句**（对象 + 要比较的方面 + 可选年份/语种侧重），不是学科名。缺就一次问全，不许先花额度跑起来再回头猜。定好方向后按 `sweep_state.json` 的实测全文率配 `queries` 条数与 `sample.limit`：无人机配送当时 `limit=12`、只下 15 篇 → 38 篇参考文献判 QA FAIL，而闸门候选 323 篇根本没用完——**体量不足是参数没给够，不是数据不给，不许拿它当降级理由**。出稿时必须向使用者申报全文档锚点占比（`anchors.json` 里 `tier=fulltext` 的比例）：QA 那 14 条既测不到代表性、也测不到档位比例（`档位/全文档/可核` 还是正文禁词），**PASS 不等于高质量**。

21. **自备文献走的是同一条证据链，不是第二条。** 使用者把手里的 PDF 放进 `litreview_inbox/`（子目录也收），管线**不新增证据类型**：`inbox.work_for` 按文件内容 `sha8` 造一条 `LOCAL-<sha8>` 记录（形状与 OpenAlex 切片同构，`pdf_url = local://<sha8>.pdf`），`merge_into` 在并池那一刻做两件下游补不了的事——同 DOI 去重、`stage` 把字节复制进 `litreview_cache/`（用 `fetch._path` 既有命名，不自己拼路径）。漏掉 `stage`，`review.judge` 找不到缓存文件就一律 `not_cached` 降档，「自备文献能升到原文级」这句卖点当场落空（v3 评审实测抓到）。档位、逐字回溯、页码判定全部沿用 `fetch.MIN_TEXT`/`evidence`，网络侧的名单与判定一个字不改。三条硬约束：① **冷启动零影响**——文件夹为空时不得新增字段、不得改档位，产物与不经过本通道时逐字节相同（`inboxtest` 用合成语料跑两遍断言三份产物字节相等；真语料另以 SHA256 复算，见 `交接文档.md` §八之二。`sig["local"]`/`ledger["local"]`/`local_meta.json` 只在真并进来时才出现）；② **不进版本库**——`.gitignore` 排除 `litreview_inbox/*` 只留 README，`audit` 用 `git ls-files` 机检；③ **编号不出成品**——`LOCAL-*` 只活在账本，参考文献由 `postprocess_article.py --local-meta` 离线作者化（缺项按 GB/T 7714 省略，绝不联网查不存在的 id，也不编造刊名）。附带一条：网络检索切片**禁止**带顶层 `abstract` 字段（`gate.abstract_text` 的兜底只服务侧车元数据），否则摘要档会在没读全文的情况下静默扩量，同样由 `audit` 机检。详见 `litreview-fulltext-gate`。

## 已知不能回答的问题

中文真核心（CSSCI 2025-2026 674+261、CSCD 1646）大多不在 OpenAlex 的 OA 池里，本管线**测不到**其全文可及性。名单只部分带 ISSN，匹配要靠规范化中文刊名。报告里这一格留空并注明原因，不许用水刊数字顶替。
