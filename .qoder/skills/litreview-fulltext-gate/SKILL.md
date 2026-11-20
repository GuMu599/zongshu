---
name: litreview-fulltext-gate
description: 用 litreview 的 gate + fetch 两层判断「一篇文献到底能不能拿到可用全文」。下载前闸门（已知 403 主机、pdf_url 实为 HTML、低信号中文出版商、主机信誉黑名单）决定要不要排队下载，下载后按四重校验（%PDF 魔数 / %%EOF / 页数>0 / 正文≥400 字）与六类互不合并的判定（ok blocked not_pdf partial scanned error）给出档位。当用户问「这个 PDF 为什么不算拿到了」「这批失败是不是同一类」「慢站被误判成不可得」「某个主机该不该进黑名单」「XML 通道能不能当全文」时使用。不用于抽取论点句子（litreview-intent-claims），不用于学科覆盖率数字（litreview-coverage-sweep）。
---

# 全文可得性判定：闸门前置 + 四重校验

> 「硬规则 N」的编号与全文只在总纲技能 `litreview-evidence` 里定义；运行环境（工作目录、`PYTHONIOENCODING=utf-8`、凭证键名）也以总纲为准。

判定版本 `fetch.IMPL = 2026-11-19b`。**任何判定逻辑的改动都必须 bump IMPL 并复判存量**，
否则同一张表里会混两套结论（硬规则 13）。

## 命令

```bash
PYTHONIOENCODING=utf-8 python -m litreview fetchtest          # 离线自证 12 例（不联网、不花额度）
PYTHONIOENCODING=utf-8 python -m litreview key               # key 是否激活 + 剩余额度
PYTHONIOENCODING=utf-8 python -m litreview check --cell 材料|zh   # 真语料复算判定
```

`fetchtest` 的 12 例分两条同构的路，**改动任何一边都要同时验**：

- 文件侧 6 例走 `fetch.inspect_file`：完整 / 截断 / HTML 冒充 PDF / 手绘无文本层 /
  **真论文页栅格化扫描件** / 仅头 16 字节。
- 网络侧 6 例走 `fetch.classify`：403 / 404 / 503 / 线程异常 / Europe PMC XML 成 / XML 败。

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
