---
name: litreview-evidence
description: 用 litreview 包做「可验证证据链」文献综述的数据层：检索 OpenAlex、下载前质量闸门、全文四重校验获取、span 级证据定位、引文一致性审计，以及各学科实测覆盖率矩阵的产出与解读。当用户要求生成综述、核对某学科能不能拿到全文、判断引用档位、或复现/扩展覆盖率数字时使用。
---

# litreview：证据分级的文献综述管线

产品定位不是「AI 写综述」，而是**每一句话都能回溯到已核验的原文**。所有结论必须落在
`evidence.py` 能定位到页的片段上；拿不到全文就降档，不许编细节。

## 目录与命令

工作目录 `E:/Qoder/黑客松作品`（Windows，Git Bash）。控制台是 GBK，**任何跑 Python 的命令都要带
`PYTHONIOENCODING=utf-8`**，否则中文日志会抛 `UnicodeEncodeError`。

```bash
PYTHONIOENCODING=utf-8 python -m litreview selftest   # 校验器自检（构造坏引文必须 100% 检出）
PYTHONIOENCODING=utf-8 python -m litreview fetchtest  # 离线自证四重校验与四类不合并（12 例：文件侧含真页栅格化扫描件）
PYTHONIOENCODING=utf-8 python -m litreview audit --full  # 验收：把任务书每条硬性要求跑成磁盘证据检查
PYTHONIOENCODING=utf-8 python -m litreview key        # 确认 OpenAlex key 已激活 + 剩余额度
PYTHONIOENCODING=utf-8 python -m litreview sweep --only 计算机   # 单学科冒烟
PYTHONIOENCODING=utf-8 python -m litreview sweep       # 40 个学科 × 中英，逐科落盘可续跑
PYTHONIOENCODING=utf-8 python -m litreview sweep --from-rows --force  # 判定逻辑改版后统一复判全部格子（零检索花费；必须等在线扫描退出后单独跑，别并发写状态）
PYTHONIOENCODING=utf-8 python -m litreview report      # 只重画矩阵表
PYTHONIOENCODING=utf-8 python -m litreview check --cell 材料|zh  # 真语料审计（可加 --live 现跑一科）
PYTHONIOENCODING=utf-8 python -m litreview plan --file litreview_out/plans/<主题>.plan.json --dry  # 只校验计划与预估，绝不发请求
PYTHONIOENCODING=utf-8 python -m litreview plan --file litreview_out/plans/<主题>.plan.json        # 新主题：检索落盘 + 预取全文（花额度、花时间）
PYTHONIOENCODING=utf-8 python -m litreview plan --plantest       # plan 模块离线自检（桩替换 search/fetch，零真实请求）
PYTHONIOENCODING=utf-8 python -m litreview review --cell 计算机    # 离线装配骨架 + 引文审计 + 单页证据链
PYTHONIOENCODING=utf-8 python -m litreview review --check        # 对已装配成稿做逐字回查
PYTHONIOENCODING=utf-8 python -m litreview reviewtest            # review 模块离线自检
```

产物：`litreview_out/sweep_state.json`（机器可读，含每科每侧全部明细、signature 与抽样样本清单）、
`litreview_out/coverage_matrix.txt`（矩阵）、`litreview_out/sweep_log.txt`（时间线）、
`litreview_out/host_reputation.json`（主机信誉，由实测回灌闸门）、
`litreview_out/rows/<学科>__<侧>.json`（原始检索结果，数字可离线复算）、
`litreview_cache/`（只存**完整**文件；截断文件另存为 `*.trunc`，永不进缓存）。

## 模块职责

| 模块 | 职责 |
| --- | --- |
| `config.py` | 凭证（env / `.env`，键名 `OPENALEX_API_KEY`、`OPENALEX_MAILTO`）、路径、`FetchPolicy`、`Budget` |
| `disciplines.py` | 40 个学科的 en/zh 检索式与年份窗口；`validated=True` 标记已双层实测过的学科 |
| `search.py` | OpenAlex `/works`；记账、退避、401/403 不重试、排序口径随结果落盘 |
| `gate.py` | 下载前闸门：已知 403 主机不排队、`pdf_url` 实为 HTML 的改道或降档、低信号中文 OA 出版商标记、主机信誉快照 |
| `fetch.py` | 流式下载 + `%PDF` 魔数 / `%%EOF` / 页数 / 正文字数四重校验；六类判定；Europe PMC XML 通道 |
| `fetchtest.py` | 离线自证四类失败互不合并：文件侧 6 例（完整/截断/HTML 冒充/手绘无文本层/**真论文页栅格化扫描件**/仅头 16 字节）走 `inspect_file`，网络侧 6 例（403/404/503/线程异常/XML 成与败）走 `classify`——两条路必须同构 |
| `evidence.py` | 完整全文 → 页级文本 + 归一化索引 → `Doc.find(quote)` 返回页码与命中方式 |
| `verify.py` | 引文一致性审计（9 类）：`selftest()` 合成语料、`corpus_from_row()` + `realtest()` 真语料 |
| `sweep.py` | 全学科扫描、抽样、span 探针、主机信誉回灌、原始检索落盘、矩阵渲染 |
| `audit.py` | 验收审计：把每条硬性要求复算成 PASS/FAIL 表（重验 ok 文件、闸门黑名单求交、凭证扫描） |
| `review.py` | 离线成稿装配：档位定表述强度 → 抽逐字片段 + 页码 → 审计 + 单页证据链 HTML；`--check` 回查成稿 |
| `plan.py` | 研究计划层：校验作者写的检索计划 → 按实测单价预估钱与秒 → 下检索切片（与 `rows/` 同构、可续跑）→ 闸门后按主机轮转预取全文；语义解析不在此，检索式由作者/agent 写 |

## 一个新主题要花多少（2026-11-20 keyed 实测）

- 检索：带 `search=` 的查询 **$0.001/次、约 3 秒**（纯 filter $0.0001）；`per_page` 200 一条查询即够铺面。
- 中文侧的 `is_oa`/`pdf_url` 比例严重虚高：`低空经济 无人机 物流` 100 条里 89 条有 pdf_url、95 条 is_oa，
  但 45 条集中在 `ojs.omniscient.sg` 一类低信号主机——**必须过闸门，不能拿名义 OA 率说话**。
  同主题英文侧 100 条只有 35 条有 pdf_url，但主机质量高得多。
- 全文：`hosts=5 × per_host=3 = 15 篇`，8 并发 42 秒全部四重校验通过（新主题第一次就能凑够一节的证据）。
- 「无人机配送」全链路实测：3 条检索式 = **$0.003**、去重 400 篇、闸门放行 323 篇、15 篇可用全文、
  成稿 12 条论点逐字可回溯、违规 0。
- 额度是**滚动窗口**（`X-RateLimit-Limit-USD: 1`、`Limit: 10000` 请求），不是充值余额；
  所以真正的约束是并发与秒数，不是钱。`plan.py` 的 `budget.max_secs` 就是为这个存在的。

## 硬规则（都是实测换来的，别绕）

1. **闸门前置于下载。** 中文 zh+OA 池里 PDF 名义覆盖 75–99%，但零被引占 40–88%，多数学科的
   中文第一 PDF 主机是灌水出版商。先放行再下载，预取预算会全花在水刊上。
2. **四类失败绝不合并。** `blocked`(403) / `not_pdf`(返回 HTML) / `partial`(截断) / `scanned`(无文本层)
   的可修性完全不同：`partial` 是预算问题，`blocked` 是版权墙。把 `partial` 记成"不可得"会低估覆盖率。
2b. **四重校验按通道两套口径，不能拿 PDF 的标准去判 XML。** Europe PMC 的 `fullTextXML` 没有 `%PDF`
    头也没有"页"，它的等价四项是：整篇收完 / 能解析出可定位的节 / 正文字数达标。用 PDF 标准会造出
    假失败（实测 3 条 PMC 全文被判 `magic=False pages=0`，实际是完整可定位的正文）。
3. **每个数字带口径。** `sort=relevance_score:desc` 与 `cited_by_count:desc` 的 pdf% 差约 2 倍；
   矩阵表头的 `signature` 必须和引用数字一起给出。缓存命中要单独说明——`sampled_fresh` 才是本轮实测。
4. **档位决定表述强度。** `metadata` 只进参考文献；`abstract` 只支撑结论级转述（`need=conclusion`）；
   `detail`（数值/样本量/方法）必须有 `verdict=ok` 的全文 + 可定位 `quote`。审计器会抓下 9 类违规。
5. **页码只允许出现在全文档。** 摘要档写"第 12 页"即 `truncated_as_fulltext`；摘要档给的片段要和
   **存下来的摘要正文**逐字比对，比不中就是 `span_not_found`——"反正没全文"不是放过编造的理由。
6. **闸门名单由实测回灌。** sweep 每跑完一科就把主机级判定写进 `host_reputation.json`；某主机抽样
   ≥2 条且零成功且全为同一失败类型时，下一轮在下载前就被踢掉（实测例：`ojs.aaai.org` 2/2 返回 HTML）。
   一次运行只在开始时读入快照，跑完再写，避免同一张矩阵前后口径不一致。
7. **中文判定不信 `language` 字段。** 用标题 CJK 计数；`language:zh` 会把英文文献标成 zh。
8. **慢站要放宽读超时。** `timeout=(10,30)` 曾让 `sci-open.net` 从 8/16 假阴成"半数不可得"；
   现默认读超时 60s、慢站重试 120s、`max_bytes` 24–32MB（11.7MB 的大综述很常见）。
9. **全文抓取只能离线并发预取。** 8 worker 下 arXiv 单流约 11kB/s，100 篇英文要 40–60 分钟，
   绝不能放进现场演示的同步路径。现场用预置结果 + 缓存兜底。
10. **凭证不外泄。** `litreview_out/*` 与 `litreview_cache/*` 不进 git，演示稿不出现 key 与邮箱。
11. **取行阈值对中文另算。** 中文一行 30 字上下就换行：按拉丁 40/60 字符筛，zh 短文候选 0 条，
    span 探针只能命中英文摘要行（实测 计算机/AI|zh 探针 0/2）。一律走 `evidence.body_lines`。
12. **页码要按"全部命中页"判。** 页眉与重复摘要会让同一行出现在多页，`claim.page ∈ doc.locs()` 才算
    对上；只比第一个命中页会在中文 PDF 上造出假 `page_mismatch`（实测 材料|zh 的一条页脚行）。
13. **复判不重跑检索。** `sweep --from-rows` 复用 `rows/` 里首次落盘的切片：零检索花费，也不会把
    `relevance_score` 排序抖动误读成覆盖率变化。改了判定逻辑必须用它统一重跑，否则矩阵混两套 `impl`。

14. **验收只认 `audit --full`。** 它不复述矩阵数字，而是重新打开每个 `verdict=ok` 的样本文件跑一遍四重
    校验、把全部已下载 URL 主机**以及整个缓存目录的文件名**与闸门黑名单求交集（缓存名是 URL 脱敏形式，
    主机名原样保留，所以历史上偷下载过一次就会留痕）、现跑 `fetchtest`/`selftest`/真语料 `realtest`，
    再扫产物里有没有 api_key/邮箱——扫描含 `sweep_state.json` 与缓存文件名，不只含人读的表。
    任何"已经做到"的说法都要能在这张审计表里对上号。
15. **span 探针按 `impl` 分组判定。** 审计只要求**当前判定版本**的行取词页==命中页全中；旧版本存量单列
    为"待复判"。这样改判定逻辑后不会因为存量行没重跑而误报通过，也不会因为存量而误报失败。

## 读矩阵

- `名义pdf%`：有 `pdf_url` 的条数 / 检索返回条数 —— 只是"看起来可得"。
- `剔除%`：闸门在下载前踢掉的比例（分母是"有 pdf_url 的条数"）。
- `可及率%`：Σ(主机份额 × 该主机 ok 率) / 抽样覆盖份额 —— **主机级**，抽样每主机仅 2 条时是量级估计。
- `可核验%`：同分母，但只算通过四重校验且抽出正文 ≥400 字的。
- `全文占检索%`：分母换成"检索返回条数"，这是可以对外引用的学科绝对下界。
- `摘要档%`：只能支撑结论级引用的比例——它不是失败，是降档空间。
- `span探针`：真取一句原文再回查定位的成功次数/探针数，证明 span 级证据成立（不只是文件下载成功）。

## 已知不能回答的问题

中文真核心（CSSCI 2025-2026 674+261、CSCD 1646）大多不在 OpenAlex 的 OA 池里，本管线**测不到**
其全文可及性。名单只部分带 ISSN，匹配要靠规范化中文刊名。报告里这一格留空并注明原因，
不许用水刊数字顶替。
