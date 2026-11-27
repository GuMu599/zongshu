---
name: litreview-fulltext-gate
description: 用 litreview 的 gate + fetch 两层判断「一篇文献到底能不能拿到可用全文」。下载前闸门（已知 403 主机、pdf_url 实为 HTML、低信号中文出版商、主机信誉黑名单）决定要不要排队下载，下载后按四重校验（%PDF 魔数 / %%EOF / 页数>0 / 正文≥400 字）与六类互不合并的判定（ok blocked not_pdf partial scanned error）给出档位；使用者自备 PDF 走 `litreview_inbox/` 的同一条判定（`LOCAL-<sha8>` + `local://`，含入池去重与缓存落点）。当用户问「这个 PDF 为什么不算拿到了」「这批失败是不是同一类」「慢站被误判成不可得」「某个主机该不该进黑名单」「XML 通道能不能当全文」「自己下的论文放进去算不算全文」时使用。不用于抽取论点句子（litreview-intent-claims），不用于学科覆盖率数字（litreview-coverage-sweep）。
---

# 全文可得性判定：闸门前置 + 四重校验

> 「硬规则 N」的编号与全文只在总纲技能 `litreview-evidence` 里定义；运行环境（工作目录、`PYTHONIOENCODING=utf-8`、凭证键名）也以总纲为准。

判定版本 `fetch.IMPL = 2026-11-25a`。XML 以 well-formed `<article><body>…` 结构及正文 ≥400 字判定；仅摘要、错误根节点、截断 XML 均不算全文。**任何判定逻辑的改动都必须 bump IMPL 并复判存量**，
否则同一张表里会混两套结论（硬规则 13）。

## 命令

```bash
PYTHONIOENCODING=utf-8 python -m litreview fetchtest          # 离线自证至少 22 例（有真扫描页缓存时 23；不联网、不花额度）
PYTHONIOENCODING=utf-8 python -m litreview inbox   [--dir X] [--json]  # 自备 PDF 逐份四重校验结论（不联网）
PYTHONIOENCODING=utf-8 python -m litreview inboxtest          # 自备通道自检 51 条、8 例（含空文件夹零影响与写作层落点）
PYTHONIOENCODING=utf-8 python -m litreview key               # key 是否激活 + 剩余额度
PYTHONIOENCODING=utf-8 python -m litreview check --cell 材料|zh   # 真语料复算判定
```

`fetchtest` 分文件复校、网络结果分类和实际下载入口三组同构用例，**改动任何一边都要同时验**：

- 文件侧至少 10 例走 `fetch.inspect_file`：PDF 完整/截断/非 PDF/扫描件/极短文件，以及 XML 完整/截断/仅摘要/短正文/错误根节点；若缓存有可栅格化真论文页，再加 1 例。
- 网络侧 9 例走 `fetch.classify`：403 / 404 / 503 / 线程异常，以及 XML 成功、HTML/短文、截断、well-formed 与 malformed 结果。
- 3 例通过实际 `try_xml` 下载入口校验：完整 XML 入缓存；截断响应和只有摘要的 XML 均拒绝且不入缓存。

## 六类判定绝不合并（硬规则 2）

| verdict | 含义 | 可修性 |
| --- | --- | --- |
| `ok` | 四重校验全过 | 可用，才算全文档 |
| `partial` | 下载预算/超时截断 | **是预算问题**：加大 `max_bytes`、放宽 `read_to` 就能救 |
| `blocked` | 403 版权墙 | 不可修，只能降档到 abstract |
| `not_pdf` | 返回的是 HTML | 可改道（Europe PMC XML）或降档 |
| `scanned` | 无文本层的栅格图 | 需要 OCR，本管线不做 |
| `error` | 线程/网络异常 | 重试或换主机 |

把 `partial` 记成"不可得"会直接低估覆盖率——这是实测换来的第一条教训。

## 四重校验的两套口径（硬规则 2b）

- PDF 通道：`%PDF` 魔数 + `%%EOF` + `pages > 0` + 正文字数 ≥ `fetch.MIN_TEXT = 400`。
- XML 通道（Europe PMC `fullTextXML`）没有 `%PDF` 也没有"页"，等价四项改成：
  整篇收完 / 能解析出可定位的节 / 正文字数达标。**拿 PDF 标准判 XML 会造出假失败**
  （实测 3 条完整 PMC 全文被判 `magic=False pages=0`）。

## 闸门（下载前，`gate.screen`）

`GateResult(tier, host, reasons, url, low_signal, route, retry_read_to, max_bytes)`；
`tier ∈ fulltext / abstract / metadata / skip`，skip 的理由写在 `reasons` 里
（`kind` 字段是给报表用的结构化原因，`screen` 目前不填）。

- `gate.BLOCKED`（8 个已知 403 主机）：`sciencedirect.com`、`dl.acm.org`、
  `onlinelibrary.wiley.com`、`iopscience.iop.org`、`pubs.rsc.org`、`cell.com`、
  `www.jstage.jst.go.jp`、`ojs.s-p.sg`——命中即 skip，**不排队、不花预算**。
- `gate.EXPECT_HTML`：`pdf_url` 其实是 HTML 的站点（实测例 `ojs.aaai.org` 2/2 返回 HTML）直接 skip。
- `gate.LOW_SIGNAL_ZH`（9 个低信号中文 OA 出版商，含 `ojs.omniscient.sg`、`pdf.hanspub.org`、
  `journals.viserdata.com`）：可下载但标 `low_signal=True`，对外报数必须带这个标记。
- `gate.SLOW`（4 个慢站，含 `www.sci-open.net`、`cjl.lightpublishing.cn`）：读超时放宽到
  `read_to_retry=120s`。
- 零被引且非新文标"信号存疑"，发表不足 2 年按新文豁免。

## 自备文献分支（硬规则 21）：同一条判定，不是第二条

使用者自己下的 PDF 放 `litreview_inbox/`（递归收 `.pdf`，跳过 `.` 与 `~$` 开头），
判定链**一个字不改**地复用上面那套：

- `gate.LOCAL_SCHEME = "local://"`，`gate.is_local(url)` 是 `screen` 里的独立分支：
  直接返回 `GateResult("fulltext", "local", …)`，**不参与下载排队**、不查黑名单、不算信誉。
  它的 `abstract_inverted_index` 来自同名 `<名>.meta.json` 侧车（`inbox.read_meta`），
  所以侧车写坏会点名而不是静默变空（`_meta_error`）。
- `review.judge` 只认 `cache_path()` 找不找得到文件，所以 `inbox.merge_into` **必须在并池那一刻**
  调 `inbox.stage()` 把字节复制进 `litreview_cache/`（落点由 `fetch._path(local_url(sha8), ".pdf")`
  算，与网络文献同一个命名函数）。没铺字节 → 一律 `not_cached` 降档 → 「自备文献能升到原文级」落空。
  这是 v3 实测抓到的缺陷，不是理论风险。
- `stage` 目标已存在但内容对不上这个 `sha8` → 返回 `conflict` 并**拒绝并入**（宁可少一篇，
  也不能让 `LOCAL-<sha8>` 挂到另一篇文献的字节上）；复制后还会复算一次 SHA，不符就删掉副本报 `copy_mismatch`。
- `merge_into` 同时做**同 DOI 去重**（`_norm_doi` 剥掉 `https://doi.org/`、`doi:` 前缀并小写）：
  网络切片已有这篇就不再并第二条，否则同一项发现会被计两遍。
- 四重校验与降档口径完全同网络侧：`verdict=ok` 且正文 ≥400 字才 `fulltext`；
  扫描件只有侧车摘要 → `abstract`；两者都没有 → `metadata`（只进参考文献）。
  `inbox.render_report` 把每条降档原因与缺哪项著录逐条打出来。
- **文件夹为空 = 零影响**（评审冷启动的硬约束）：不新增池条目、不动档位、不进 `signature`，
  `ledger` 不出现 `local` 键、不落 `local_meta.json`。`inboxtest` 的 `empty_folder_is_a_no_op`
  用合成语料跑两遍（一遍经本通道、一遍 `--no-local`），断言三份产物**字节相等**；
  真语料（已发货的肠道菌群主题）另用 SHA256 复算过一致性，见 `交接文档.md` §八之二。

## 主机信誉回灌（硬规则 6）

`sweep` 每跑完一科把主机级判定写进 `litreview_out/host_reputation.json`：
某主机**抽样 ≥2 条、零成功、且全为同一失败类型** → 下一轮下载前直接踢掉。
一次运行只在开头读快照、跑完再写，避免同一张矩阵前后口径不一致。
`audit --full` 会把「已下载 URL 的主机 + 整个缓存目录的文件名」与黑名单求交集——
缓存文件名是 URL 脱敏形式（`fetch._path`：非 `[A-Za-z0-9._-]` 换 `_`、截 150 字符），
主机名原样保留，所以历史上偷下载过一次就会留痕。

## 超时与体量默认值（`config.FetchPolicy`）

```
connect_to=15s  read_to=60s  read_to_retry=120s  deadline=300s
max_bytes=32MB  min_valid_bytes=2000  retries=2  workers=8
```
`timeout=(10,30)` 那版曾把 `sci-open.net` 从 8/16 假阴成"半数不可得"（硬规则 8）；
`max_bytes` 低于 24MB 会截断 10MB 级的大综述。截断文件另存 `*.trunc`，**永不进缓存**。

## 缓存纪律

`litreview_cache/` 只存完整文件；`review`/`sweep` 离线复用靠 `cache_path(work)` 反查脱敏文件名，
所以改 URL 拼接方式会让全部缓存失效（表现为一律 `not_cached`，不是真的不可得）。
