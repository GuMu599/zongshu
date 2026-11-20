---
name: litreview-citation-audit
description: 用 litreview 的 verify 层判定「一条引文有没有证据」——九类违规（unknown_source / cited_undownloaded / truncated_as_fulltext / metadata_in_body / abstract_tier_detail / no_quote_for_detail / span_not_found / page_mismatch / unverifiable_quote）各自的触发条件、严重度和修法，以及校验器自身的两层自证（selftest 合成注入必须 100% 检出且零误报、realtest 真语料注入）。当用户问「这条引用算不算幻觉」「为什么报 page_mismatch」「摘要档能不能带页码」「无片段引用要不要放行」「怎么证明检查器自己不是摆设」「改了 verify 要跑什么」，或需要把成稿引文审计清零时使用。不用于抽论点句子（litreview-intent-claims）、判断能不能拿全文（litreview-fulltext-gate）、产出覆盖率矩阵与目标验收（litreview-coverage-sweep）。
---

# 引文一致性审计（litreview/verify.py）

> 「硬规则 N」的编号与全文只在总纲技能 `litreview-evidence` 里定义；运行环境（工作目录、`PYTHONIOENCODING=utf-8`、凭证键名）也以总纲为准。

一句话定位：**论点措辞归模型，引文证据归代码。** `verify` 不评价句子写得好不好，只回答一个问题——这句话声称的证据，在磁盘上那份已核验文件里能不能逐字找回来、页码对不对、档位配不配。

## 数据契约

```python
from litreview import verify
claims = [verify.Claim(text="…综述里的一句话…", source="W2718…",   # OpenAlex work id，必须 ∈ corpus
                       need="detail",        # detail | conclusion | reference（NEEDS）
                       quote="原文逐字片段", page=7)]
corpus = verify.corpus_from_row(row, load_docs=True)   # {work_id: {tier, verdict, doc, abs_doc}}
rep = verify.audit(claims, corpus)
print(rep.total, rep.clean, rep.to_dict()["by_kind"])  # clean_rate_pct 只作概览，交付看 by_kind
```

- `Claim.need` 三档之一；写成别的值不会崩，会按最严档处理并报 `no_quote_for_detail`（未知 `need` 也归这一类，detail 里注明"未知证据要求"）。
- `corpus[id].tier ∈ (fulltext, abstract, metadata)`：由 `verdict=="ok"` + 文件在盘 决定 fulltext；只有 `abstract_inverted_index` 的是 abstract；两者皆无的是 metadata。
- `page_mismatch` 的判据是**全部命中页**（`doc.locs(quote)` 的 hits）而不是第一命中页：页眉、重复摘要会让同一行出现在多页，声称页 ∈ hits 即放过，真错位照抓。这是刻意的宽松，别收紧成"必须等于首命中页"。
- 归一化匹配（`evidence` 的大小写/空白/连字符折叠）意味着 `how` 可能是 `norm`/`tight`/`prefix40`/`too_short`；`too_short` 的片段虽然"找得到"，但不足以支撑 detail 表述——短到无法定位时走 `span_not_found`。

## 九类违规：触发条件 → 怎么修

| kind | 触发（verify.py:82-148） | 正确修法 |
|---|---|---|
| `unknown_source` | `source` 不在 corpus 里 | 只能删掉，或把它移进参考文献并改 `need="reference"`。**绝不许伪造 id** |
| `metadata_in_body` | 该条目只有元数据（无摘要无全文），却被当作正文依据 | 降为 `reference`。唯一放行组合：`need=="reference"` 且 `quote==""` 且 `page==0`（verify.py:96） |
| `abstract_tier_detail` | `need=="detail"` 而 `tier!="fulltext"` | 降级成 conclusion 式表述，或换一条 verdict=ok 的文献支撑数值 |
| `no_quote_for_detail` | `need=="detail"` 且 `quote==""`（含未知 need） | 补逐字片段；补不出就降级 |
| `truncated_as_fulltext` | 两条路径：非全文档写了页码（verify.py:108）；或 `verdict != "ok"` 却给了片段 | 删页码 / 换文献。**不许把 partial、scanned 当全文** |
| `cited_undownloaded` | 给了片段但该条目未进下载流程（无 verdict），或缓存缺失 `doc is None` | 先跑 `plan --file` 预取，或改用该篇的摘要档表述 |
| `unverifiable_quote` | `tier=="abstract"` 却没留摘要文本，片段无从比对 | 重跑检索切片让 `abs_doc` 有内容 |
| `span_not_found` | 归一化后全文/摘要里找不到该片段 | 重新逐字复制；**这是幻觉引文的直接指标** |
| `page_mismatch` | 声称页 ∉ 实际命中页；或页码 > 全文页数 | 用 `doc.locs(quote)` 返回的页重写 |

## 命令

```bash
PYTHONIOENCODING=utf-8 python -m litreview review --check      # 对已装配成稿跑全量审计
PYTHONIOENCODING=utf-8 python -m litreview check --cell 计算机/AI --k 6   # 真语料基线（读磁盘，不联网）
PYTHONIOENCODING=utf-8 python -m litreview selftest            # verify 自检（合成注入，零网络）
PYTHONIOENCODING=utf-8 python -m litreview reviewtest          # 含"坏引文注入"的成稿链路自检
```

`litreview_out/review/verify.json` 是交付物：只要 `by_kind` 非空就不算完成（硬规则 4/5）。

## 校验器自己的两层自证

`verify.selftest()` 返回三组必须为空/全中的计数：

- `missed`：构造的坏引文没被抓到的类 → 检出率不是 100%，**审计本身失效**。
- `false_positives`：正确引文被报错 → 检查器在制造假违规，会让下游学会忽略它。
- `kinds_unexercised`：定义了但没有任何合成用例覆盖的类 → 这一类是"看着有、其实没测"的死代码。

三类判据全过才算绿。当前口径：`kinds_exercised == kinds_defined`（9/9）且 `review.py` 端到端 7 条论点 0 违规（2026-11-20 复跑）。

`verify.realtest(row, k=5)` 在**真全文**上做同样的注入：从真页面取句当基线（`good_claims` 必须 ≥2，否则等于没测），再注入错位/错页/摘要档冒充全文等坏引文。`audit` 命令默认抽 `en`/`zh` 各若干格实跑，判据是"不漏不误"。

## 三条会咬人的规则

1. **档位对齐是前置条件**：本层只验「引用 ↔ 已核验证据」，验不了综述该不该分档。分档规则看 litreview-intent-claims；混档表述会同时触发 `abstract_tier_detail` 和 `truncated_as_fulltext`，后者才是根因。
2. **改 verify 只跑 selftest 不算过**：合成语料能覆盖逻辑分支，覆盖不了 PDF 排版噪声导致的"字面找不到"。改完至少跑 `selftest` + `review --check` + `audit`，并加一条注入用例（否则新分支落在 `kinds_unexercised` 之外也可能悄悄漏检）。
3. **零违规不是"过滤掉违规行"**：把报错论点从 `claims` 里删掉会让 `total` 变小、`clean_rate_pct` 变高，但问题只是被藏起来。正确做法只有两种：补真证据，或降表述强度并同步改文案。
