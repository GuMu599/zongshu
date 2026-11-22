---
name: litreview-topic-plan
description: 用 litreview 的 plan 层把「一个领域 + 一句要求」变成本主题专属的检索计划（litreview_out/plans/<主题>.plan.json）并执行：校验检索式写法、按实测单价预估美元与秒数、下检索切片到 litreview_out/rows/、闸门后按主机轮转预取全文、断点续跑、超预算熔断。当用户要求「换个新主题做综述」「这个主题能不能拿到全文」「先估算这次要花多少钱/时间」「上一条检索计划跑挂了要续」时使用。不用于 40 个已预扫描学科的覆盖率矩阵（那是 litreview-coverage-sweep），不用于从已落盘切片里抽证据（那是 litreview-intent-claims）。
---

# 新主题检索计划（plan 层）

> 「硬规则 N」的编号与全文只在总纲技能 `litreview-evidence` 里定义；运行环境（工作目录、`PYTHONIOENCODING=utf-8`、凭证键名）也以总纲为准。

语义解析**不在代码里**：检索式、方向词、槽位由作者/agent 写进 plan.json，`plan.py` 只做校验、
预估、落盘、续跑、熔断。分工写死在模块 docstring 里，别指望它"读懂"自然语言。

## 入口：方向不明确就不许发请求（硬规则 20）

**开工的最低信息是一个范围可判定的问句**：对象 + 要比较的方面（+ 可选年份/语种侧重）。只给学科名不算方向明确，必须先追问，一次问全，不许先花额度跑起来再回头猜：

| 要问清 | 为什么必须问 |
| --- | --- |
| 具体问句（比较什么、给谁看） | 学科尺度上管线无法自证代表性：`search.py` 只落 `n_returned`，从不记 OpenAlex 的 `meta.count`，"看了该学科多少分之一"磁盘上答不出来 |
| 年份窗口与语种侧重 | `since` 与中英双腿直接决定池子；只写 en 会被 `validate` 拒（除非主题本身是中文专题） |
| 要细节还是要全景 | 细节（数值、样本量、条件）只有 `tier=fulltext` 锚点撑得住；全景要的是覆盖率，而覆盖率现在测不到 |
| 预算档 | 按 `sweep_state.json` 的实测全文率配 `queries` 与 `sample.limit`，别照抄上一条 |

参数给小了会被自己造出 FAIL：无人机配送当时 `limit=12`、只下 15 篇 → 38 篇参考文献判 QA FAIL，而闸门候选 323 篇根本没用完。**体量不足是参数没给够，不是数据不给**，所以也不许拿"这个主题拿不到全文"当提前收工的理由——先按 `--dry` 报预估，再让使用者决定花不花。

窄主题的经验量级：池 400–1100 条、`queries` 6 条（3 英 3 中）、`sample.limit` 80、`hosts`≥12、`per_host` 4，实测墙钟 200 s、$0.006。

## 命令

```bash
PYTHONIOENCODING=utf-8 python -m litreview plan --file litreview_out/plans/<主题>.plan.json --dry
PYTHONIOENCODING=utf-8 python -m litreview plan --file litreview_out/plans/<主题>.plan.json
PYTHONIOENCODING=utf-8 python -m litreview plan --file ... --no-fetch   # 只下切片，不下载全文
PYTHONIOENCODING=utf-8 python -m litreview plan --plantest              # 离线自检（桩替换 search/fetch）
```

`--dry` 只校验 + 报预估，**绝不发请求**；真实运行会花额度并写盘。任何"先看看要花多少"的诉求
都走 `--dry`，不要靠删小 `per_page` 来试。

## plan.json 契约

必填 `topic`、`cell`、`queries`；`validate` 会拒绝：`side` 不是 en/zh、`per_page`/预算非正、
**`cell == topic`**（切片文件名会撞车，`cell` 是短标签）、以及**只有 en 检索式**的集合。

```json
{
 "topic": "低空经济下无人机配送路径规划与调度",
 "cell": "主题-无人机配送",
 "requirement": "使用者原话（逐字存下来，成稿口径要能对上）",
 "intent": {
   "question": "这份综述要回答什么",
   "terms": ["uav", "drone", "delivery", "routing", "dispatch", "路径规划", "调度", "无人机配送"],
   "slots": ["number", "method", "dataset", "baseline", "limitation"],
   "prefer": ["comparison", "ablation"],
   "avoid": ["综述以外的科普与政策解读"]
 },
 "queries": [{"q": "uav drone delivery routing", "side": "en", "since": 2018, "per_page": 200},
             {"q": "无人机配送 路径规划", "side": "zh", "since": 2019, "per_page": 100}],
 "sample": {"limit": 12, "hosts": 5, "per_host": 3, "workers": 8, "deadline": 60},
 "budget": {"max_usd": 0.02, "max_secs": 420}
}
```

- `intent.terms/slots/avoid` 会写进每条切片的 `meta`，`review` 靠它做方向条件化抽句
  （见 litreview-intent-claims）。**换方向 = 改 intent 重跑 review，不必重新检索。**
- `slots` 只认 7 个键：`number method dataset baseline limitation cost gain`，写错的会被静默丢掉。
- `queries` 一条就够铺面：`per_page=200` 与 `per_page=100` 的单价一样（都是 $0.001/次），
  多写几条只多花一次的钱。

## 预估口径（`estimate`）

```
queries × $0.001                       = max_usd
queries × 3.5s + hosts×per_host × 12s  = est_secs
pdf_targets = hosts × per_host
floor_usd = 0.02                       （config.BUDGET_FLOOR_USD，报数时要一起给）
```
12s/PDF 是 `PDF_SECS_MEDIAN` 实测中位数；真正的墙钟瓶颈是下载，不是检索。

## 落盘与续跑

- 切片：`litreview_out/rows/<cell>__<side>.json`，结构 `{"meta": {...}, "rows": [...]}`，
  与 40 学科 sweep 的 rows **同构**（`meta["disc"] = cell`），所以 `review --cell <cell>` 直接能读。
- 续跑：同一 `meta.query` 且 `rows` 非空 → 跳过该条检索式，零花费、不重复请求。
- 熔断：`max_usd` / `max_secs` 任一超线即停，**已落盘的切片保留**，下次续跑接着用。
- 抓取报告：`litreview_out/plans/<cell>/fetch_report.json`，字段
  `pool / gate_pdf_candidates / hosts_seen / tried / verdicts / usable_fulltext / secs / spend_usd`。
  对外只报 `usable_fulltext`（过了四重校验的），不要报 `gate_pdf_candidates`。

## 实测基线（2026-11-20 keyed）

「无人机配送」：3 条检索式 = $0.003，去重 400 篇，闸门放行 323 篇，
`hosts=5 × per_host=3 = 15 篇`全文 8 并发 42 秒全部通过四重校验，成稿 12 条论点逐字可回溯、违规 0。
新主题第一次就要凑够一节的证据，按这个规模起量，不要一上来要 100 篇。

## 三条会咬人的规则

1. 中文侧名义 OA 率虚高：同主题 100 条里 89 条有 `pdf_url`，但 45 条集中在 `ojs.omniscient.sg`
   一类低信号主机。**必须过闸门**，不能拿名义 `is_oa` 对外说话（硬规则 1）。
2. 现场演示不走 `plan` 的真实运行：检索 + 下载都在秒级到分钟级，改成预置切片 + 缓存兜底（硬规则 9）。
3. `plan` 与 `sweep` 都往 `rows/` 写，别并发跑，会让 `sweep_state.json` 前后口径不一致（硬规则 6）。
