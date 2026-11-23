---
name: litreview-intent-claims
description: 在已落盘的检索切片与已核验全文上，按使用者的方向生成逐字可回溯的论点集，并装配综述骨架与覆盖缺口表。核心是意图条件化选句（plan 的 terms/slots/avoid 决定抽哪一句）、每篇多点抽取、档位决定表述强度、PDF 排版噪声行剔除。当用户要求「做一篇关于 X 的综述」「把方向改成 Y（要多讲局限/少讲收益）」「为什么这句算证据」「detail/conclusion/reference 档位怎么定」「这句逐字片段和页码在骨架/账本里怎么找」，或需要证明「换个方向确实换了一批证据」时使用。不用于联网检索（litreview-topic-plan），不用于下载失败分类（litreview-fulltext-gate），不用于「指标×数值」结构化对照表（litreview-structured-extract）。
---

# 方向条件化的论点装配（review 层，全程离线）

> 「硬规则 N」的编号与全文只在总纲技能 `litreview-evidence` 里定义；运行环境（工作目录、`PYTHONIOENCODING=utf-8`、凭证键名）也以总纲为准。

只读 `litreview_out/rows/` + `litreview_cache/` + 可选的 `litreview_inbox/`，**零网络、零花费**。产品口径是
「每一句话都能回溯到已核验原文的某一页」，不是「AI 写综述」。

## 命令

```bash
PYTHONIOENCODING=utf-8 python -m litreview review --cell 计算机        # 骨架 + 审计
PYTHONIOENCODING=utf-8 python -m litreview review --cell 主题-无人机配送 --limit 20 --per-doc 3
PYTHONIOENCODING=utf-8 python -m litreview review --cell X --no-local   # 只用网络切片，不并自备文献
PYTHONIOENCODING=utf-8 python -m litreview review --check               # 对已装配成稿逐字回查
PYTHONIOENCODING=utf-8 python -m litreview reviewtest                   # 离线自检（99 条断言）
```

产物三件：`litreview_out/review/review_draft.md`（带 `<cite id page tier>` 锚点的骨架，逐字片段就在锚点体内）、
`review_audit.md`（违规 + 覆盖缺口）、`review_ledger.json`（机器可读全量：每条论点的
quote/page/tier/alt_spans 与出处记录）。论点→片段→页码→出处的回溯链只靠这三件复算，
**不产出 HTML**（项目规则：交付物一律 Markdown）。

## 候选池 = 网络切片 + 自备文献（硬规则 21）

`build_pool(rdir, cell, local=True)` 先读 `rows/`，再 `inbox.merge_into(pool)`（`--no-local` 跳过这步），
账本里的 `lr = {"on", "added", "skipped"}` 就是这一并池动作的台账。三条会影响成稿的口径：

- **同档位内自备文献排在最前**（`_local_first`，`review.py:184`）：`limit` 截断时先保留它们。
  这不是特权而是排序口径——自备文献仍要和网络文献过同一套四重校验才可能进 `fulltext` 组，
  没过就一起待在 `abstract`/`metadata` 组里。
- **`local` 只占 `limit` 名额，不额外扩量**：`--limit 40` 含自备篇目，别以为并进来就多 40 篇。
- **文件夹为空时产物逐字节不变**：`sig["local"]`、`ledger["local"]`、`local_meta.json`
  都只在 `local_ids` 非空时才写入（`review.py:686-724`）——多写一个恒为零的字段就等于把
  「评审冷启动不靠自带数据」这条证据搅浑。

`ledger["local"]` 记 `{on, added, skipped, in_pool, sampled}`：`skipped` 里是 `LOCAL-xxxx#same_doi`
或 `#stage_conflict` 这类**没并进来的理由**，`sampled` 是最终进了成稿的自备编号。
有自备文献入池时额外落 `local_meta.json`（`inbox.manifest()` 过滤到在池编号），
它是参考文献离线著录的唯一来路——`LOCAL-*` 不在任何数据库里，**绝不联网查**。

## 档位 → 表述强度（硬规则 4/5）

| 档位 | 判定 | 能支撑 | 允许写法 |
| --- | --- | --- | --- |
| `fulltext` | `verdict=ok` 且正文 ≥400 字 | `detail` | 逐字片段 + 页码，页码必须 ∈ `doc.locs(quote)` |
| `abstract` | 只有摘要 | `conclusion` | 结论级转述，**写页码即 `truncated_as_fulltext`** |
| `metadata` | 只有元数据 | `reference` | 只进参考文献，出现在正文即 `metadata_in_body` |

摘要里出现数值**不升档**：detail 的前提是"全文 + 可定位片段"，不是"有数字"。

## 方向（intent）怎么改变证据

```python
merge_intent(metas)          # 从各切片 meta["intent"] 并集 terms/slots/avoid，无 intent 返回 None
intent_of(rec, intent)       # 有 plan terms → source="plan"；否则退回复用标题词 source="title"
doc_relevance(rec, want)     # 篇级排序：3×标题命中 + 摘要命中，再按被引/年份
span_score(t, want, hits0)   # 句级打分（见下）
best_span(rec, doc, want_numbers, intent, exclude)   # → (quote, page, alt_spans)
claims_from(records, docs, intent, per_doc)          # 每篇最多 per_doc 条互不重复论点
```

`span_score` 权重（**方向命中必须压过通用偏好**，否则换方向不会换证据）：

```
line_score + 40(带数值) + 30(叙述词) + 20(命中≥2 次) + 20(句末有终止符)
+ 260 × 命中槽位数
+ 300（plan 的 term 命中）／+ 90（标题回退时的 term 命中）+ 60 × min(2, 命中 term 数-1)
avoid 命中 → 该句直接不当候选（打分里另留 -10^6 兜底）
```

槽位只认这 7 个键：`number method dataset baseline limitation cost gain`
（中文标签：数值 / 方法 / 数据与样本 / 对照与基准 / 局限与失败 / 成本与能耗 / 收益幅度）。

**宁缺毋滥**：`source == "plan"` 时，两句既不沾 terms 也不沾 slots 就整句剔除。
方向写窄了会掉进 `dropped`（理由「方向命中的句子抽不出来（计划 terms/slots 太窄）」），
这是诚实结果，不是 bug——不能为了凑数去抽无关句。

## 多点抽取的去重口径

`per_doc > 1` 时第 2、3 轮把已引片段作为 `exclude` 传入；判定用**双向包含**
（`t in e or e in t`），因为上一轮引的是 `as_sentence` 接成的整句，而候选是页面上的原行——
只比字面相等会把同一句重复引成两条论点（实测踩过）。

## PDF 排版噪声行清单（`_junk_line`，全部是实测漏进来过的）

- 单位/邮编行：`1. 上海交通大学计算机学院,上海 200240;`、`_CN_AFFIL_RE`
- 参考文献条目：`[4]胡晓峰.…[J].`、MDPI `Manag. Sci. 1959, 6, 80–91. [CrossRef]`、
  ACS `Larsen, A. …; Technical University of Denmark: …, 2000.`（`_ACS_REF_RE`/`_MDPI_REF_RE`）
- 作者连排：同一行里出现 ≥2 个「姓氏, 名缩写.」即判参考条目（`_ACS_AUTHOR_RUN_RE`）。
  单个可能是正文同位语，所以阈值是 2；这条专治 `Li, F.; Wei, Y. Hybrid Genetic Algorithm…`
  这种两字姓氏开头的条目——旧的 `^[A-Z][\w…]{2,}` 要求姓氏至少 3 个字母，正好放过它们。
- 期刊页眉：`《工程技术前沿》 ISSN 3058-8251 2025 年第7 期`（ISSN/ISBN 不分大小写）
- 图注表题与算法步骤：`Fig. 4 | …`、`表 2 …`、`Step 2: …`（`_CAPTION_RE`）
- 许可/开放获取声明、`doi:`、`et al.`、`vol. 12`、`(2003).`、`@` 邮箱、逗号≥5 的清单行
- 断词行（行尾 `-`）直接排除：接回去就和页面字符序列不一致，逐字回查必挂

`as_sentence` 向上下扩句时，两侧都要过 `_junk_line`——只在尾部检查曾让页眉行被"向上"接进引文。
扩完必须重新 `doc.locs()` 逐字命中才算数，`prefix40` 命中说明后半句接歪了，退回原行。
候选取前 12 句，**句末干净的整句优先**，全篇都接不成句才用残行。真语料（无人机配送，`--limit 40`）
2026-11-20 复跑：69 条论点、detail 级 27、违规 0、逐字回查 69/69；参考条目式 / ISSN 页眉 /
作者连排三类残留各 0 条，句末不干净的残句 4 条（更早未加作者连排规则时是 2 条参考条目 +
双向 A/B 的 16/76 残句）。残句要么换句要么人工补全，不能原样进正文。

## 「换个方向换一批证据」的验收口径

```bash
# 同一 cell、同一批缓存，只换 intent，比片段集合
python -m litreview review --cell 主题-无人机配送 --limit 20
```
2026-11-20 实测（计划方向 vs 「噪声/社区接受度/监管」方向，各 47–49 条论点）：
两方向都取到 15 篇，**片段集合完全相同的篇数 0**；片段重合 20/76；两侧审计违规均 0；
槽位命中率分别 40/44 与 40/42。这就是「按使用者要求调整综述方向」的可核对证据。
`review_audit.md` 的「方向意图」一行会把 terms 数、slots、以及槽位命中比例显式写出来；
无 intent 时那一行会明说「按通用偏好抽句，换方向不会换证据」——不许含糊。

## 已知局限（别对外承诺）

- `dropped` 只统计"抽不出可逐字定位正文行"，不代表这篇没有相关结论，可能只是 PDF 排版差。
- 骨架里「同篇其它可定位片段」（`alt_spans`）是备料，不是并列论点，写稿时不要当两条证据用。
- 骨架不写衔接与论证，`review_draft.md` 之后必须走写作契约（T7）与改写审计（T8），
  改写完一定要再跑 `review --check`。
