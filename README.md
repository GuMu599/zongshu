# 综枢

![综枢 · Literature Synthesis Engine](.github/assets/zongshu-readme-banner.png)

综枢帮助本地 Agent 根据一句研究需求，结合用户论文文件夹和 OpenAlex 检索结果，分析证据并撰写文献综述。项目还包含一个三页网页演示，用于公开文献摘要级检索、样例阅读与改写。

## 能力概览

- 递归读取指定文件夹中的 PDF、DOCX、TXT 和 Markdown 文件。
- 按研究主题检索 OpenAlex，保存题录、摘要、DOI 和检索记录。
- 合并重复检索结果，按本地全文与在线摘要区分证据来源。
- 整理主题、方法、结果异同和研究缺口，由 Agent 撰写综述并审校引文。
- 在项目的 `review_workspace/` 下保存文献素材、证据矩阵、检索记录和 Markdown 综述。

本地论文抽取脚本不会把文件上传到 OpenAlex。抽取文本会进入当前 Agent 的上下文，是否发送到远程模型由 Agent 与模型服务配置决定。

## 快速开始

安装 Python 3.10 或更新版本，克隆项目并安装依赖：

```bash
git clone https://github.com/GuMu599/zongshu.git
cd zongshu
python -m pip install -r requirements.txt
```

在支持项目级 Agent Skills 的 Agent 中打开 `zongshu/` 项目根目录。把文献放进 `papers/`，或设置 `LITERATURE_REVIEW_PAPERS` 指向文献文件夹。之后可以直接提出一句话，例如：

> 请综述肠道菌群与抑郁的研究进展，重点比较临床研究和动物研究，并总结证据局限。

也可以在请求中直接附上文件夹路径。目录解析顺序是请求中的路径、`LITERATURE_REVIEW_PAPERS`、项目内的 `papers/`。没有可用目录时，Agent 会询问路径。

Agent 调用本项目的准备脚本抽取本地文件、生成检索词并搜索 OpenAlex，然后读取素材、综合证据、撰写文章并审校引文。最终输出位于 `review_workspace/<时间-主题>/`，通常包含：

- `review.md`：文献综述正文与参考文献；
- `evidence_matrix.md`：纳入文献、研究设计、主要结果和证据出处；
- `search_log.json`：检索词、检索时间、命中数量和失败记录；
- `manifest.json`、`papers/`：本地文件抽取清单与文本；
- `online_papers.json`、`review_input.json`：联网检索结果和本次任务摘要。

`review_workspace/` 已加入 `.gitignore`，避免本地论文文本和生成材料意外进入版本库。

## 六个 Agent Skills

项目 Skills 位于 `.agents/skills/`。`literature-review` 是完整综述入口，其余 Skills 可独立调用。

| Skill | 职责 |
|---|---|
| `literature-review` | 接收一句研究需求，编排读取、检索、证据综合、写作和引文审校 |
| `paper-library` | 读取本地论文文件夹，生成文本与抽取清单 |
| `literature-search` | 使用 OpenAlex 搜索文献并记录检索覆盖 |
| `evidence-synthesis` | 建立证据矩阵，综合主题、异同和研究缺口 |
| `review-writing` | 按文献综述语体组织、起草和修订正文 |
| `citation-audit` | 对照来源审查论点、文内引用和参考文献 |

## 文件格式与证据边界

本地抽取支持 PDF、DOCX、TXT、Markdown。扫描版 PDF 需要先进行 OCR。加密、损坏、空白或无法读取的文件会记入失败清单，不计为已读。

OpenAlex 搜索返回公开题录和摘要，不等于获取或阅读了论文全文。综述会区分本地全文和在线摘要证据。若没有在线结果，工作流会停止成稿并说明原因，不会把本地材料伪装成同时满足联网检索的结果。

OpenAlex 不配置 key 时使用共享额度，可能返回 HTTP 429。可在系统环境变量中设置个人 `OPENALEX_API_KEY` 获得独立额度。不要把 key 写进命令历史、README、代码或生成文件。

综述是基于当前可读文件和检索结果形成的研究草稿。研究者仍需核对纳入范围、原文事实和引文支持。缺失的作者、年份、方法或结果不会被补猜。

## 手动运行素材准备

Agent 通常会自行调用脚本。需要单独检查准备阶段时，可从项目根目录执行：

```bash
python .agents/skills/literature-review/scripts/prepare_review.py --request "综述肠道菌群与抑郁的研究进展" --papers "D:/research/papers" --query "gut microbiome depression" --query "肠道菌群 抑郁" --max-results 20
```

省略 `--papers` 时，脚本使用环境变量 `LITERATURE_REVIEW_PAPERS` 或项目内 `papers/`。省略 `--query` 时，会把完整请求作为默认检索词。每次准备结果写入独立目录。该脚本负责抽取和检索素材，综述正文由 Agent 按 `literature-review` Skill 完成。

也可分别调用：

```bash
python .agents/skills/literature-review/scripts/extract_papers.py "D:/research/papers" --output review_workspace/paper-library
python .agents/skills/literature-review/scripts/search_openalex.py --query "gut microbiome depression" --max-results 20
```

## 网页演示

网页端是独立于 Agent Skills 的三页站点：首页、写作页和样例论文页。在线检索仅处理 OpenAlex 公开题录与摘要，不读取本地文件夹。

```bash
python -m pip install -r requirements.txt
python review_study/build_site.py --theme 肠道菌群抑郁
python web/dev_server.py
```

打开 <http://127.0.0.1:8781/>。网页写作页需要在设置中填写 OpenAlex 和兼容 Chat Completions 的 AI 服务配置。密钥仅用于当前页面会话及本机服务请求，不写入浏览器持久存储或项目文件。

部署到 Qoder Sites 时，`webDirectory` 应指向 `web/dist`。纯静态托管不包含本机 API，因此写作页需要本机服务才能运行。

## 构建与测试

发布网页前运行项目门禁：

```bash
python review_study/build_site.py --theme 肠道菌群抑郁 --out web/dist
python review_study/release_gate.py check --theme 肠道菌群抑郁 --dist web/dist
python web/test_dev_server.py
```

Agent 素材工具测试：

```bash
python -m unittest discover -s .agents/skills/literature-review/scripts -p "test_*.py" -v
```

`web/dist/` 是可重建构建产物，不入库。不要提交 `review_workspace/`、缓存、凭据或本地用户论文。

## 项目结构

- `.agents/skills/`：六个项目级 Agent Skills；
- `.agents/skills/literature-review/scripts/`：本地论文抽取、OpenAlex 搜索、综述素材准备与测试；
- `web/src/`：三页站点源文件；
- `web/dev_server.py`：本地静态服务和网页 API；
- `review_study/build_site.py`：构建网页演示；
- `review_study/release_gate.py`、`review_study/qa_rules.py`：网页发布检查；
- `litreview_out/`：仓库内的样例文章、抽取数据和审校记录。

## 插件状态

当前仓库提供兼容 Agent Skills 的项目级 Skills 和本地脚本。它还没有 MCP Server、Agent 专属插件清单或 Marketplace 发布配置。打开本项目的兼容 Agent 可以使用这些 Skills；要安装为可发现的独立插件，还需要按目标 Agent 实现相应的工具服务、安装描述和分发入口。
