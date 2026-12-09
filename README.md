# 综枢

![综枢 · Literature Synthesis Engine](.github/assets/zongshu-readme-banner.png)

用一句研究需求，让本地 Agent 完成文献整理、学术检索、证据综合、综述写作和引文审校。完成后可在浏览器中阅读、修改并导出文章。

## 快速开始

```bash
git clone https://github.com/GuMu599/zongshu.git
cd zongshu
```

在支持项目级 Agent Skills 的 Agent 中打开项目根目录并提出研究需求。Agent 会检查依赖，在缺少依赖时安装项目要求，然后启动本机服务并自动打开首页。完成综述后，Agent 会在同一阅读器中打开文章。

如果当前 Agent 还没有加载本项目，把下面的指令发给它即可快速获取并使用：

```text
请在当前工作区获取并使用综枢文献综述项目：如果当前工作区还没有 zongshu 仓库，请执行 `git clone https://github.com/GuMu599/zongshu.git`。然后读取仓库根目录的 AGENTS.md 和 `.agents/skills/literature-review/SKILL.md`，按项目 Skill 自动完成综述流程。请围绕【研究主题】写一篇研究综述，重点讨论【关注方向】；优先使用【本地论文文件夹路径】中的文献，没有本地文献时通过 OpenAlex 检索。完成后在本地阅读器中打开成稿。
```

也可以直接把下面这条指令发给 Agent，替换方括号中的内容：

> 请围绕【研究主题】写一篇中外研究综述，重点讨论【核心问题或关注方向】。优先阅读【本地论文文件夹路径】中的文献；如果没有本地论文，请通过 OpenAlex 检索。请按项目工作流完成证据整理、论证设计、综述撰写和引文核验，最后在本地阅读器中打开成稿。

首次运行也可以由 Agent 在终端执行依赖安装：

```bash
python -m pip install -r requirements.txt
```

将论文放入 `papers/`，或在请求中指定论文文件夹。也可以设置环境变量 `LITERATURE_REVIEW_PAPERS`。没有本地论文时，Agent 可以直接检索 OpenAlex。

然后用自然语言提出研究需求。Agent 会根据需求推断常规读者、篇幅和引用格式。只有缺失信息会实质改变研究问题、证据范围或中心论点时，才会集中追问。

## 一次综述会完成什么

1. 读取指定文件夹中的 PDF 型 CAJ、PDF、DOCX、TXT 和 Markdown 文献，并记录无法读取的文件。其他 CAJ 变体会在清单中标记为无法解析。
2. 根据研究问题检索 OpenAlex，保存题录、摘要和检索记录。
3. 区分全文和摘要证据，比较研究主题、方法、发现、分歧与适用边界。
4. 依据研究问题和证据设计文章论证，解释关键研究的贡献及其局限。
5. 撰写综述并核对文内引用和参考文献，再打开本地阅读器。

一般中文综述包含摘要、关键词、编号章节和参考文献。章节围绕论证展开。文章不会罗列检索、去重或筛选数量，也不会把内部来源编号写进正文。

每次任务会在 `review_workspace/` 下建立独立目录，通常包含：

- `review.md`，可继续编辑的综述正文。
- `evidence_matrix.md`，来源、证据、研究方法和论证作用。
- `search_log.json`，检索词、时间、结果与失败记录。
- `manifest.json` 和 `papers/`，本地文献抽取清单与文本。
- `online_papers.json` 和 `review_input.json`，在线检索结果与任务需求。

## 项目 Skills

项目级 Skills 位于 `.agents/skills/`。`literature-review` 是综述工作流入口，也可以按需单独调用其他 Skills。

| Skill | 用途 |
| --- | --- |
| `literature-review` | 编排需求理解、检索、综合、写作、审校和阅读器交付 |
| `paper-library` | 抽取本地文献并记录可读性 |
| `literature-search` | 使用 OpenAlex 检索并记录覆盖范围 |
| `evidence-synthesis` | 建立证据矩阵并比较研究发现 |
| `review-logic` | 设计研究问题、论证结构和文献详略 |
| `review-writing` | 起草或修订综述正文 |
| `citation-audit` | 核对论点、文内引用和参考文献 |

## 浏览、修改与导出

Agent 会启动本地服务并打开浏览器阅读器。阅读器支持目录导航、来源核对、选区改写，以及 Markdown、LaTeX 和 Word 导出。项目网页提供首页和 OpenAlex API key 图文教程，不承担综述写作。

## 检索与隐私说明

本地文献由项目脚本读取，不会上传到 OpenAlex。抽取文本会进入当前 Agent 的上下文，是否发送给远程模型取决于 Agent 和模型服务的配置。扫描版 PDF 需要先进行 OCR。

OpenAlex 返回公开题录和摘要，不代表已经获取或阅读论文全文。综述会标明证据来自本地全文还是在线摘要。没有可读来源时，Agent 会说明具体限制，不补猜缺失的研究信息。

OpenAlex 可不配置 key 使用共享额度，服务可能返回 HTTP 429。需要时可设置个人 `OPENALEX_API_KEY` 环境变量。不要将密钥写入 README、代码、命令历史或生成文件。

## 构建与测试

```bash
python review_study/build_site.py --out web/dist
python review_study/release_gate.py check-site --dist web/dist
python web/test_dev_server.py
python -m unittest discover -s .agents/skills/literature-review/scripts -p "test_*.py" -v
```

`web/dist/` 是可重建的站点产物。不要提交本地论文、`review_workspace/` 中的用户材料、缓存或凭据。

如果安装了麻烦动一下发财的小手点一个star呗
