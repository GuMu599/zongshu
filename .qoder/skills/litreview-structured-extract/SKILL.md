---
name: litreview-structured-extract
description: 用 litreview 的 extract 层把已核验全文变成「指标 × 数值 × 单位 × 样本量 × 变化区间」的结构化对照表（extract.json + extract_table.md），供分析层消费；核心不变量是抽取层**不产生原文之外的任何字符串**——每个字段都是所在 span 的字面子串、偏移可复算、数值能从同一字面串读回，抽不出就留空不推断。同时给出「什么样的数字根本不该当数值」的实测判别清单：表号/图号/公式号/章节号/算例编号/条目号、比值两端、复合修饰语、符号下标、括号里的定义域、裸 0-1、指标与单位量纲不配、from…to 区间没包住所选数值。当用户问「这张对照表的数字能不能回原文核对」「为什么 cost=1 或 energy=2.3 是假的」「方法/数据集/样本量为什么是空的」「负号 -4.9% 是不是被抽成了 4.9%」「中文论文的数值为什么抽不出来」「抽取记录和 review 的证据句是什么关系」，或需要为分析层准备可信数字时使用。不用于选句成稿与档位判定（litreview-intent-claims），不用于下载可得性判定（litreview-fulltext-gate），不用于引文违规审计（litreview-citation-audit），也不用于跨篇归纳与「能不能放一起比」的可比性判定（litreview-corpus-analysis）。
---

# span 级结构化抽取（extract 层，全程离线、零花费）

> 「硬规则 N」的编号与全文只在总纲技能 `litreview-evidence` 里定义；运行环境（工作目录、`PYTHONIOENCODING=utf-8`、凭证键名）也以总纲为准。

抽取规则版本 `extract.RULES = 2026-11-20a`（写进产物 signature 的 `rules` 字段）。
signature 里的 `impl` 是 `fetch.IMPL`（全文判定版本），**它代表不了抽取规则**：判定改过之后
同一张表里会混两套抽取口径，所以抽取代价变一次就要 bump `RULES`。

## 命令

```bash
PYTHONIOENCODING=utf-8 python -m litreview extract --cell 主题-无人机配送 --limit 40 --per-doc 4
PYTHONIOENCODING=utf-8 python -m litreview extract --cell 主题-无人机配送__zh --limit 40   # 只取中文切片
PYTHONIOENCODING=utf-8 python -m litreview extracttest        # 离线自检（133 条断言）
```

产物两件：`litreview_out/extract/extract.json`（`signature` + `records` + `problems`）、
`extract_table.md`（按指标汇总的对照表 + 逐条明细 + 口径行）。`problems` 非空时命令返回码为 1，
**不许把有自证问题的表当交付物**。

输入两样网络产物 + 一个可选文件夹：`litreview_out/rows/` 的检索切片、`litreview_cache/` 里 verdict=ok 的完整全文，
以及 `litreview_inbox/` 里使用者自备的 PDF（硬规则 21，`review.build_pool` 统一并入，`--no-local` 可关）。
自备文献过了同一套四重校验后就是普通的 `fulltext` 记录，抽取层**不需要也不许**为它加特判：
`work` 里的 id 形如 `LOCAL-<sha8>`，其余字段来源与网络文献完全同构。
`--cell` 是按文件名前缀过滤，`主题-无人机配送` 会同时吃到 `__en` 和 `__zh` 两份切片；要分开就写后缀。

## 唯一不变量：抽取层不产生原文之外的字符串

字段集 `FIELDS = ("metric","value","unit","model","dataset","n","delta")`，外加 `dir`（方向词）。
每个字段落成 `{"t","i","j","num"}`，`i/j` 是 **span 内的偏移**，因此偏移本身就是可复算的证据：

| 复算 | 判据 | 违规文案 |
| --- | --- | --- |
| 页码 | `evidence.Doc.locs(span)` 必须命中记录声称的那一页 | `记录定位不到…` |
| 字面 | `span[i:j] == t`（右端只允许去掉空白） | `字段 … 不是 span 的字面子串` |
| 数值 | `num` 要从 `t` 里读回来（区间是两个数都要读回） | `数值 … 读不回字面串` |

抽不出就留空，**不做任何推断、不补任何措辞**。`verify_records` 是这套不变量的执行器，
也是「换方向不会造出假字段」的证明工具，注入假偏移/假数值/假页码/假方法名必须逐条被抓出。

只有 `metric` 的 `which`（词典名，如 `cost`）和 `dir` 的 `which`（`up`/`down`）不是原文——
它们是标签，落在 `fields[k]["which"]` 里，与字面串分开存。

## 一条记录什么时候成立

`is_result(fields)` = **同时点名指标且有数值**。只有区间没有指标（`customer numbers rose from 10 to 50`）
不成记录，只有指标没有数字（`提升施工精度与进度`）也不成记录。这条是数字表能不能读的第一道闸：
早先版本只要求「有数字」，真语料里就冒出 23 条含噪记录（`cost = 1`、`cost = 30 km/h` 这种），
收敛到 13 条之后每条都能对着页面读。

## 「这个数字不是测量值」判别清单（全部是实测换来的）

数值候选只在指标词附近 ±46 字符的窗口里找，**窗口只约束数字起点**（单位常正好跨过右界，
整段裁掉会把 `percent` 丢了），排序先看「在指标之后」再看「离指标近」。以下一律剔除：

| 形态 | 例子 | 判别器 |
| --- | --- | --- |
| 表/图/公式/章节/算例/条目编号 | `As shown in Table 8`、`in Equation (5)`、`labelled as 2` | `_LABEL_BEFORE_RE`、`_NAMED_AS_RE` |
| 行首章节标题号 | `2.3 性能适配与能耗协同管控技术`、`3 Methods and Materials` | `_HEADING_RE`（i==0） |
| 后置中文标号 | `求解时间见 3.4 节`、`参数见表 2` | `_LABEL_AFTER_ZH_RE` |
| 比值两端 | `ratio of the truck and drone is set to 5:1` | `after.startswith(":")` |
| 复合修饰语 | `for the 50-customer case` | `after` 以 `-字母/数字` 开头 |
| 符号下标 | `T 1`、`Z 2`、`utilization coefficient of drone battery (<1)` | 单字母尾巴、括号定义域 |
| 连号 | `Constraints 12 and 13` | `_SERIES_RE` |
| 裸 0/1 不带单位 | `when the speed is 0` | 显式排除：那是开关或编号 |
| 量纲不配 | `the average speed is 30 km/h, and the unit delivery cost is …` | `_UNIT_OK` 指标↔单位表 |

`_UNIT_OK` 只列**已点名指标**的约束：`accuracy/error rate/noise` 只要比例类单位；
`latency/delivery time/travel distance` 要时间或比例（`travel distance` 额外允许 `km`）；
`cost/energy` 要货币或比例（`energy` 再加 `kWh/Wh/MJ`）。货币符号**前后都认**：
`a total delivery cost of $232.1869` 里 `$` 在数字前，只抓后置单位会把它写成无量纲裸数；
`1.5 $ per kilometer` 里 `$` 在后。指标没点名时不设限（宁缺毋滥由 `is_result` 把关）。

## 区间、负号与方向

- `from 320 ms to 96 ms` / `由 4777.05 元降至 4723.62 元`：紧邻指标的数字是**改进前**，
  把它当结果等于把起点报成终点，所以 `value` 取区间**右端**，`unit` 也跟着换成右端那个数字的单位。
- 一行里可能有多个区间（`no-entry zones increases from 1 to 3, the total cost decreases from 2826.41 to …`）：
  只有**包住所选数值**的那个区间才算这条记录的变化区间，否则那是实验规模。
- 负号必须留在字面串里。`_NUM` 是交替式，任何前缀（负号、`from\s+`）必须先包成非捕获组，
  否则前缀只绑到第一个分支——这个 bug 曾把 `−4.9%` 抽成 `4.9`，方向反转比抽不到更糟。
- 中文区间：`由…至/到/为` 之间必然夹着空格、`%`、连接号，gap 类字符集漏了 `\s`
  就整条判不出来，剩下只有改进前那个数字。
- `dir` 只在「指标—数值」这一小段里判，且只认增减动词本身；`improve/achieve` 修饰的是方法
  而不是指标变化（`improved genetic algorithm cuts distance` 里真正说方向的是 `cuts`）。
- 表里 `变化` 一列区分两种强弱：有区间写成 `4777.05→4723.62`，只有方向词写成
  `仅方向词：down`，两者不挤在同一格冒充数值。数字照 `%.10g` 写回，`%g` 只给 6 位有效数字，
  会把 `232.1869` 报成 `232.187`。

## 中文特有的两条坑

1. **数字紧贴汉字是常态**：`成本降低11.43%`、`由12min缩短至9min`。数值的左顾断言写成
   `(?<![\w.])` 会把它们全判成「标识符里的数字」（Python 的 `\w` 含汉字），整批中文数值证据消失。
   现在只挡拉丁字符：`(?<![A-Za-z0-9._])`。
2. **按字符数定的门槛对中文不成立**（同一个错误在两层都出现过）：
   `evidence.body_lines` 的「短于 40 字符不算正文」和 `review.sent_min_len` 的
   「短于 24 字符不值得一句」，都会把完整的中文结果句丢掉——`总成本由4777.05元降至4723.62元。`
   才 23 字符、8 个汉字。判据统一收成一处 `evidence.is_cjk_text`（汉字 ≥6 个且汉字:拉丁字母 ≥1.5），
   **别再新增第三处按字符数硬切的阈值**。

## 已知局限（要写进结论，别靠扩词典掩盖）

- `with_model` / `with_dataset` 在运筹/无人机类主题上实测为 **0**：`_MODEL_RE`/`_DATASET_RE`
  是 CV/NLP/检测那套专名（CIFAR、MNIST、KITTI、GLUE、`改进的X算法`），而该语料的方法名是
  `IWOA / WOA / VNS / memetic` 这类缩写。数据集正则**刻意不加 `(?i)`**——加了就会把
  `on four datasets` 里的 `four datasets` 当成数据集名。
- 中文切片的结构性问题：该 zh 主题 9 篇「全文」里，带数字的正文句 1347 条、命中指标词典 149 条，
  但 `is_result` 只过 1 条。原因不在词典，而是中文 OA 的 PDF 全文常只有**首页（单位+邮编+摘要）
  和粘连的章节标题串**（`1 动态路径规划技术 1.1 数字孪生建模体系 …`），其中的数字是邮编和标题号。
  抽取层拒掉它们是对的；要更多中文数字证据得靠语料（换学科/换主机），不是放宽判别。
- 因此中文主题的对照表薄是**预期结果**，演示与交付时应如实标注，不要为了让表好看而放松判别。

## 实测锚点

`主题-无人机配送`，`--limit 40 --per-doc 4`：pool 400 / fulltext 15 / records 13 /
with_metric 13 / with_n 1 / with_delta 2 / **problems 0**；
指标集 `cost, error rate, delivery time, travel distance, latency`；
数值如 `11.43 %、8.29 %、6.17 %、10.1 %、232.1869 $、4723.62、1.37/1.73/2.69 %、39 %、7 %、2.3 s`。
只取中文切片（`__zh`）：pool 200 / fulltext 9 / records 1。
判别规则收紧前同一份语料是 23 条记录，含 `cost = 1`、`cost = 30 km/h`、`dataset = same dataset` 等假字段。

换方向（改 plan 的 `terms`）只会换**记录顺序和取哪一句**，不会增删记录数、不会引入假字段——
这条有断言固定（`intent_reorders_without_inventing`）。

## 与其他层的分工

| 层 | 产出 | 用途 |
| --- | --- | --- |
| `review.select` / `best_span`（intent-claims） | 逐字论点句 + 页码 + 档位 | 给成稿句子用 |
| `extract.records_from_doc`（本层） | 指标×数值×单位×样本×区间 | 给分析层做对照、冲突、缺口（能不能放一起比由它判：litreview-corpus-analysis） |
| `verify_records`（本层） | 三类自证问题 | 证明这张表能回原文逐字核对 |

两层吃的是**同一批已核验全文**，都不联网、都不花钱；`extract` 不重复档位判定，
它只处理 `tier=fulltext` 的文档（摘要档禁页码也禁这类数值）。
