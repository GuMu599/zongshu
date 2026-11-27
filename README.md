# 综枢

综枢提供一个本地 Agent Skill，帮助 Agent 读取指定文件夹中的论文、检索 OpenAlex 公开研究，并在本地项目中撰写有来源依据的文献综述。仓库也保留三页网页演示，用于公开文献摘要级检索和样例文章阅读、改写。

网页端仍只读取公开题录与摘要，不读取本地文件夹。读取本地文件的能力由 Agent Skill 提供，抽取脚本不上传文件；论文文本会进入当前 Agent 的上下文，实际模型服务的数据处理方式取决于所用 Agent 和模型配置。

## 本地 Agent

从 GitHub 克隆项目后，在兼容 Agent Skills 的 Agent 中打开项目根目录。项目级 Skill 位于 `.agents/skills/literature-review/`。把论文目录放在项目的 `papers/` 下，或设置 `LITERATURE_REVIEW_PAPERS`，之后可直接用一句话提出综述主题。Agent 会抽取本地论文、检索 OpenAlex，并在 `review_workspace/` 中保存文献材料、证据矩阵、检索记录和综述 Markdown。也可以在请求中直接给出论文目录路径。

```bash
git clone https://github.com/GuMu599/zongshu.git
cd zongshu
python -m pip install -r requirements.txt
python .agents/skills/literature-review/scripts/prepare_review.py --request "综述肠道菌群与抑郁的研究进展" --papers "<本地论文文件夹>"
```

支持 PDF、DOCX、TXT 和 Markdown 文件，递归读取子文件夹。扫描版 PDF 需要先做 OCR。抽取失败会单独记录，不计入已读论文。OpenAlex API key 可通过环境变量 `OPENALEX_API_KEY` 提供。无 key 请求使用共享额度，可能触发 HTTP 429；配置个人 key 可获得独立额度。本地论文只用于当前 Agent 的文献分析，不发送到 OpenAlex。

项目附带六个按职责拆分的 Skills：`literature-review` 负责一句话综述编排，`paper-library` 负责本地论文读取，`literature-search` 负责 OpenAlex 检索，`evidence-synthesis` 负责跨文献分析，`review-writing` 负责综述行文，`citation-audit` 负责引文审校。

## 运行

要求 Python 3.10+。

```bash
python -m pip install -r requirements.txt
python review_study/build_site.py --theme 肠道菌群抑郁
python web/dev_server.py
```

打开 <http://127.0.0.1:8781/>。写作页在「设置」中需要填写：

- 文献库 API key（OpenAlex）与接口地址；
- AI 服务商的 API key、baseURL 与模型名称。

密钥只保存在当前页面内存和本机服务请求期间，不写入浏览器存储或文件。没有配置齐时不会启动任务。

## 构建与检查

```bash
python review_study/build_site.py --theme 肠道菌群抑郁 --out web/dist
python review_study/release_gate.py check --theme 肠道菌群抑郁 --dist web/dist
python web/test_dev_server.py
```

`web/dist/` 是构建产物，不入库；克隆后按上面的命令重建即可。站点只有三页：首页、写作页、样例论文页。样例数据来自 `litreview_out/` 下已生成并校验过的三份目录。

## 目录

- `web/src/`：三页模板、样式与浏览器逻辑；
- `web/dev_server.py`：本机静态服务与 `/api/research`、`/api/models`、`/api/rewrite`、`/api/cancel`；
- `web/dataflow-bg/assets/`：首页 Hero 背景素材；
- `web/build_manifest.json`：样例发布集的字节清单；
- `review_study/build_site.py`：把样例发布集与模板装配成 `web/dist`；
- `review_study/release_gate.py`、`review_study/qa_rules.py`：发布前检查与词表；
- `.agents/skills/literature-review/SKILL.md`：本地 Agent 的文献综述工作流与写作规范；
- `.agents/skills/literature-review/scripts/`：本地论文抽取和 OpenAlex 搜索入口；
- `.agents/skills/paper-library/`、`literature-search/`、`evidence-synthesis/`、`review-writing/`、`citation-audit/`：按功能独立调用的 Skills；
- `litreview_out/dossier-主题-肠道菌群抑郁/`、`extract-主题-肠道菌群抑郁/`、`review-主题-肠道菌群抑郁/`：样例文章、锚点、抽取表与账本。

## 说明

- 在线检索结果只是摘要级概览，不是可直接投稿的完整综述；页面会保留这一声明。
- Agent 生成的综述仍需研究者核对文献纳入范围、原文事实和引文支持；Skill 会记录可用证据层级，不会把摘要检索描述成全文阅读。
- 样例论文页展示的是已完成的演示稿，不是你当前输入的结果。
- 部署到 Qoder Sites 时，发布目录应指向 `web/dist`，不要指向仓库根；纯静态托管下写作页的本机 API 不可用，页面会提示需要本机服务。
