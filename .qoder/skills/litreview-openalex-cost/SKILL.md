---
name: litreview-openalex-cost
description: litreview 联网层的成本、限流与熔断事实表——OpenAlex 带 search 的请求单价 $0.001、纯 filter $0.0001（差 10 倍），per-page 上限 200，单次请求墙钟约 3.5s，额度是滚动窗口（X-RateLimit-Limit-USD / Remaining-USD / Limit）而不是日预算；Budget(floor_usd=0.02, max_retries=8, backoff_cap=90s, pacing=0.6s) 与 search.py 的重试分类（401/403 确定性失败绝不重试、429/5xx 认 Retry-After、额度见底抛 SearchError 熔断）；真正瓶颈是 PDF 下载的墙钟而非钱。当用户问「这次要花多少钱/多久」「额度还剩多少」「为什么一直不重试这个 key」「无 key 能不能跑」「跑一半被熔断了怎么续」「演示前该预热什么」时使用。不用于写检索式与预估公式本身（litreview-topic-plan），不用于下载失败分类（litreview-fulltext-gate）。
---

# OpenAlex 成本与熔断（litreview/config.py + search.py）

> 「硬规则 N」的编号与全文只在总纲技能 `litreview-evidence` 里定义；运行环境（工作目录、`PYTHONIOENCODING=utf-8`、凭证键名）也以总纲为准。

## 单价表（本仓库写死在代码注释里，config.py:36）

| 请求形态 | 单价 | 用法 |
|---|---|---|
| 带 `search=` 的检索 | **$0.001** | `plan.COST_SEARCH_USD` 就取这个值做预估 |
| 纯 `filter=`（无 search） | **$0.0001** | 便宜 10 倍；只做元数据探测时优先这个形态 |
| `per-page` | 上限 **200**（`min(per_page, 200)`） | 默认 100；超过 200 会被静默夹到 200，不会报错 |

一次「一个主题、6 条检索式」≈ **$0.006 上限、约 21 秒**（实测无人机配送主题 3 条检索式花掉 $0.003）。对比之下：这些切片对应的全文下载才是分钟级开销（单 PDF 中位 12s，几十条就是十几分钟）——**决定"能不能现场跑"的是下载墙钟，不是美元。**

## 额度是滚动窗口

```bash
PYTHONIOENCODING=utf-8 python -m litreview key
```

输出只有 `API_KEY=已配置/缺失`、`MAILTO=…`、`HTTP <code>` 与三个响应头（`X-RateLimit-Limit-USD` / `Remaining-USD` / `Limit`）——**这个命令被刻意设计成不回显 key 本身**（硬规则 10）。实测读数：`Limit-USD: 1`、`Limit: 10000`，即窗口内约 1 美元 / 1 万次；`Remaining-USD` 会随窗口滑回。所以：

- 不要把"还剩 $0.9"读成"今天还能花 $0.9"，也不要因为一次 429 就断定额度用尽。
- 演示/长跑前用 `key` 确认**当前窗口余量**，这是唯一权威读数；日志里每格记的 `usd_left` / `spend_usd` 来自响应头（`search.py:58-61`），是轨迹而非承诺。

## Budget 与重试分类（这是本层的全部纪律）

`C.Budget(floor_usd=0.02, max_retries=8, backoff_cap=90.0, pacing=0.6)`：

- `pacing=0.6`：全进程共享的请求间隔（`wait_pacing()`）。**必须跨查询累积**，所以用模块级 `C.BUDGET` 而不是每次 new 一个——否则并发/多查询会把间隔打回 0。
- `401 / 403` → 立刻 `raise SearchError("auth … 确定性失败，不重试")`。教训写在 `search.py:5`：曾经对未激活的 key 重试，白烧 14 分钟。认证类错误重试是纯粹的浪费时间，不是"再试一次也许好"。
- `429 / 500 / 502 / 503 / 504` → 先查额度：`Remaining-USD < floor_usd(0.02)` 就直接熔断抛错，**不再退避等待**；否则按 `Retry-After`（没有就 5·(i+1) 秒，封顶 90s）退避后重试，最多 `max_retries` 次。
- 其他状态码 → 立即抛错，不归类为可重试。
- 网络异常（超时/连接失败）→ 退避后重试，不计入"额度见底"判定。

`floor_usd=0.02` 是刻意高于单次成本两个数量级的：它保证熔断时还剩够跑一次 `key` 或一条检索的余量，不会把额度精确打到 0 而失去观测手段。

## 预估公式（要花钱之前先算）

```
美元 ≈ 检索式条数 × $0.001
秒   ≈ 检索式条数 × 3.5s + 主机数 × 每主机条数 × 12s
```

`plan.py --dry` 就是打印这两项再加熔断值（`plan.estimate()`，见 litreview-topic-plan）。**没有 `--dry` 输出就不要提交检索任务。** 熔断走 `plan --file` 的 `max_usd`：累计花费再加一次检索就超限时停手并落盘已完成部分，续跑不重复扣费（切片按 `(topic, side, sort, query)` 缓存）。

## 无 key 的处境

无 key 走 IP 共享池，`Remaining-USD` 会在几个请求内见底，表现为反复 429 → 本层会正确地熔断而不是硬扛。因此批量任务的先决条件是环境里有**已激活**的 `OPENALEX_API_KEY`；`MAILTO`（`OPENALEX_MAILTO`）只是进 polite pool，不能替代 key。两者只从环境读，不写进代码、产物或演示稿；`audit` 第 10 条会扫全部产物与缓存文件名确认没带出去（硬规则 10）。

## 三条会咬人的规则

1. **省钱的杠杆是检索式条数，不是 per-page**：同一条 `search` 取 100 条和取 200 条单价一样。要更多文献就翻页/加条件，别为此多写一条检索式。
2. **`fetch_report.json` 里的 `usd_left` 是历史轨迹**：判断"现在还能不能跑"要现跑 `key`，不要引用上一轮日志里的余额做决定。
3. **重试次数不等于等待时间**：`max_retries=8 × backoff_cap=90s` 最坏是十几分钟，比一次检索本身贵得多。看到反复退避就该查是不是没有可用 key，而不是加大重试。
