---
name: litreview-coverage-sweep
description: 用 litreview 的 sweep + audit 层产出并解读「40 个学科 × 中英双语 = 80 格」实测覆盖率矩阵，以及目标验收审计。矩阵每列口径（名义pdf% / 闸门剔除% / 抽样 / 新鲜 / 可及率% / 可核验% / 全文占检索% / 摘要档% / span探针）、固定可复算的建议档阈值（全文占检索%≥25 全文级、≥10 全文偏少、摘要%≥50 摘要级、否则参考文献级）、口径签名 signature、判定版本 impl 分组与存量复判（--from-rows --force）、断点续跑与同口径跳过。当用户问「某学科能不能拿到全文」「矩阵这列数字什么意思」「为什么中文侧可及率高但没证据」「能不能说覆盖 30+ 学科」「改了判定实现要不要重跑存量」「audit 那十二条各查什么」时使用。不用于单个新主题的联网检索（litreview-topic-plan，零矩阵花费），不解释九类引文违规（litreview-citation-audit）。
---

# 学科覆盖率矩阵与目标验收（litreview/sweep.py + audit.py）

> 「硬规则 N」的编号与全文只在总纲技能 `litreview-evidence` 里定义；运行环境（工作目录、`PYTHONIOENCODING=utf-8`、凭证键名）也以总纲为准。

定位：**矩阵是产品的能力边界声明，不是成绩表。** 它回答"哪些学科可以承诺 detail 级证据"，所以每一列都必须能被别人从磁盘产物重算出来。

## 产物与命令

| 文件 | 内容 |
|---|---|
| `litreview_out/sweep_state.json` | 80 格机器可读状态（含每格 samples：url/route/verdict/path） |
| `litreview_out/coverage_matrix.txt` | 人读矩阵 + 逐格口径行 + 探针取词明细 |
| `litreview_out/sweep_log.txt` | 逐科日志，「同口径跳过」事件是续跑证据 |
| `litreview_out/host_reputation.json` | 主机信誉回灌结果（下一轮闸门的输入） |
| `litreview_out/rows/<学科>|<侧>.rows.json` | 原始检索切片，`--from-rows` 的输入 |

```bash
PYTHONIOENCODING=utf-8 python -m litreview sweep --only 计算机 --per-page 100 --hosts 4 --per-host 2
PYTHONIOENCODING=utf-8 python -m litreview sweep --from-rows --force     # 离线复判存量：不花检索额度
PYTHONIOENCODING=utf-8 python -m litreview report                       # 只重画矩阵，不联网
PYTHONIOENCODING=utf-8 python -m litreview check --cell 计算机/AI --k 6  # 单格真语料引文基线
PYTHONIOENCODING=utf-8 python -m litreview audit                        # 目标验收（只读、零网络）
PYTHONIOENCODING=utf-8 python -m litreview audit --full                 # 额外要求 30+ 学科中英双列全落盘
```

`audit` 与 `check` 只读磁盘，随时可跑；`sweep` 会真联网，跑前清楚额度是滚动窗口（约 1 美元 / 1 万次，见 litreview-openalex-cost）。

## 当前数字（2026-11-20）

登记学科 **40 个、中英双列 100% 齐备**，`validated=True`（已复核过证据链）10 科，状态里 **80 格**全部落盘。中文侧的结构性事实：名义 OA 率高（如无人机配送主题 100 条里 89 条带 `pdf_url`），但其中大量集中在低信号中文 OA 出版商（矩阵里 `low_signal_zh` 列，如某科 45/100）——**可下载 ≠ 可核查**，所以矩阵同时报"名义pdf%"和"可核验%"两列，只看前者会得出错误结论。

## 每列口径（分母必须写清，否则数字无意义）

`signature` 决定一行能不能和别的行比：`sort=… per_page=… hosts=… per_host=… deadline=…`（`--from-rows` 时追加标记）。签名一致才允许"同口径跳过"，因此改任一参数会让该格重跑而不是被跳过——这是特性不是 bug。

- `n`：该次检索切片条数（`per_page` 上限）。
- `名义pdf%`：OpenAlex `best_oa_location` 里带 pdf_url 的比例——**元数据口径**，不代表可下载。
- `剔除%`：闸门在下载前剪掉的比例（分母是"名义可下载"数，见 `skip_pct`）。
- `抽样 / 新鲜`：真发起下载的条数 / 其中非缓存命中的条数。每主机只抽 2 条 → **可及率是量级估计，不是精确值**，表注已明写。
- `可及率%`：抽样里 HTTP 成功收完的比例。
- `可核验%`：抽样里通过四重校验的比例（PDF/XML 双口径，见 litreview-fulltext-gate）。
- `全文占检索%`：**建议档的分母是"检索到的 n 条"而不是"抽样的几条"** —— 这一列才决定能不能对外承诺 detail 级证据。
- `摘要档%`：只有摘要可用的比例。
- `span探针`：`ok/total`，真取几句原文回查"取词页 == 命中页"。

## 目标验收 audit 的十二条（顺序即输出顺序）

1. 覆盖 30+ 学科 × 中英 —— 先自证"登记层"（40 科双列齐备）再自证"实测层"，防止靠临时加学科凑数。
2. 所有下载经四重校验 —— 拿 `verdict=ok` 的样本文件**重新跑一遍** `fetch.inspect_file`，按通道分 PDF/XML 两套等价四项。
3. 失败严格分 blocked/not_pdf/partial/scanned 四类且不合并 —— 合成用例（`fetchtest`）现跑 + 真实样本出现过的失败类清点，出现归并即 FAIL。
4. 质量闸门前置于下载 —— 不靠"本轮没命中黑名单"，而是扫**全部缓存文件名**（文件名是 URL 脱敏形式，主机名原样保留）；`EXPECT_HTML` 主机存成 `.pdf` 也算违规。
5. 每个数字带口径 —— 13 个字段（sort/n/sampled/sampled_fresh/signature/ts/per_page/nominal_pdf_pct/gate_skip_pct/reach_pct/fulltext_share_pct/abstract_pct）缺一格即 FAIL。
6. span 级证据可定位到页 —— **按 `fetch.IMPL` 分组**：当前实现造的探针必须 100% 命中，旧版本存量另报计数待 `--from-rows` 复判，不算当前实现的失败。
7. 校验器对构造坏引文 100% 检出 —— `verify.selftest()` 的 missed / false_positives / kinds_unexercised 三者皆空。
8. 校验器在真语料上同样不漏不误 —— `verify.realtest()` 抽 en/zh 各若干格，`good_claims>=2` 才算真测到。
9. sweep 逐科落盘、可断点续跑 —— 状态格数 ≤ 切片文件数，且日志里有「同口径跳过」事件。
10. 凭证不出现在交付产物里 —— 扫矩阵/日志/报告/**`sweep_state.json`/rows 切片/缓存文件名**（见硬规则 10）。
11. 使用者自备文献不进版本库 —— `.gitignore` 里 `litreview_inbox/*` 规则必须在，且 `git ls-files litreview_inbox`
    只允许 README；git 不可用时**直接 FAIL**（"查不了"不等于"没问题"）。见硬规则 21。
12. 网络检索切片不带顶层 `abstract` —— 复算 `rows/` 全部记录，`gate.abstract_text()` 的摘要兜底
    只服务自备文献侧车元数据；一旦 OpenAlex 的 `select` 字段表加上 abstract，摘要档会在没读全文的情况下静默扩量。

## 四条会咬人的规则

1. **改了判定实现就复判存量**（硬规则 13/15）：bump `fetch.IMPL` 后旧行注定命中不了新探针。用 `sweep --from-rows --force` 离线复判——沿用首次落盘的 meta 与切片，不二次花钱、不引入检索抖动；不要在矩阵里把旧行删掉装作没发生。
2. **主机信誉快照在一轮内固定**：本轮所有学科共用开跑时那份 reputation，跑完才回灌。同一张矩阵前后口径必须一致，中途改黑名单会让相邻两行不可比。
3. **"综合值低"不是"这个学科没文献"**（表注原话）：它只说明公开 OA 池里拿不到可核查全文。对外表述要用建议档（全文级/全文偏少/摘要级/参考文献级），阈值固定写在表注里，任何人不依赖本仓库代码也能复算。
4. **审计是磁盘证据复算，不是记忆**：任何"我们已经做到 X"的说法，若不在上面十二条里，就还没被验收。加新能力时同步加一条 `_chk`，否则它只在演示里成立。
