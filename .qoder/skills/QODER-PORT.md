# 学术技能移植记录（.dsh → Qoder 项目技能目录）

生成时间：2026-11-20　｜　执行人：Qoder Desktop 会话　｜　工作目录 `E:\Qoder\黑客松作品`

## 1. 为什么要移植

交接文档第 3.4 节写的技能库在 `C:\Users\GuMu\.dsh\skills\`（48 个上游 + 5 个本地，共 53 个）。
那是 **dsh 的技能目录**：`SKILL.md` 的 frontmatter 格式两边通用，但 Qoder 只扫描

- 项目级：`<项目>\.qoder\skills\<技能名>\SKILL.md`
- 用户级：`C:\Users\GuMu\.qoder-cn\skills\<技能名>\SKILL.md`

所以在 Qoder 里那 53 个技能**一个都调不起来**（本轮之前本项目只有 `.qoder/skills/litreview-evidence` 可用）。
本轮把「需要改写工具特有内容的」+「本项目待办直接相关的」共 19 个技能移植进项目目录，并按 Qoder 的实际能力改写。
`~/.dsh/skills/` 里已移植的 18 个目录按授权删除，其余 35 个原地保留。

## 2. 移植了什么

| 技能 | 上游仓库 | 内容改写 |
|---|---|---|
| `academic-paper` | academic-research-skills | 路由纪律行改为 Qoder 口径；顶部加移植说明（子代理派发／无 Workflow／同级依赖／无 pandoc） |
| `academic-paper-reviewer` | academic-research-skills | 同上 |
| `academic-pipeline` | academic-research-skills | 同上 |
| `deep-research` | academic-research-skills | 同上 |
| `sr-screener` | academic-research-skills | **改写最重**：`references/orchestration.md` 第 1、2 节整体重写（去掉 `/plugin` 安装、`~/.claude/agents/`、插件前缀 agent 名、`journal.jsonl` 路径），`SKILL.md` 的角色表与执行段同步；`Workflow({scriptPath})` 标为不可用，`--emit-prompts` + 逐个 `Agent` 调用成为唯一路径 |
| `paper-profile` | research-paper-lifecycle（**新增**，`.dsh` 里原本没装） | 补装：`verify-claims`／`check-originality`／`simulate-reviewers` 都用 `../paper-profile/` 引它，不装就是断链 |
| `verify-claims` | research-paper-lifecycle | 顶部加本机运行说明 |
| `verify-citations` | research-paper-lifecycle | 同上 |
| `check-originality` | research-paper-lifecycle | 同上 |
| `simulate-reviewers` | research-paper-lifecycle | 同上 |
| `horizon-ember` | horizon-academic-writing | `${CLAUDE_SKILL_DIR}`（本环境不存在）→ 自解析 `SKILL_DIR`，合并 Codex 分支；2 个文件 |
| `horizon-aegis` | horizon-academic-writing | README 安装路径 `~/.claude/skills/` → `~/.qoder-cn/skills/` 与 `.qoder/skills/` |
| `paper-slide-deck` | qinyan | 缺失依赖 `baoyu-danger-gemini-web` 标注为不可用；`gemini-3-pro-image-preview` 无 API key → 改用 `ImageGen` 工具 |
| `scientific-schematics` | qinyan | 出图通道从 Gemini API 改为 Qoder `ImageGen`，质量阈值表保留；本项目优先 Pillow/SVG（先例 `review_gen/logic_fig.py`） |
| `medical-imaging-review` | qinyan | `allowed-tools` 去掉 6 个未配置的 `mcp__*`、`Task` → `Agent`；加检索替代说明；正文 `CLAUDE.md` → `AGENTS.md`（3 个文件） |
| `research-proposal` | qinyan | `allowed-tools` 去掉 8 个 `mcp__zotero__*`、`Task` → `Agent`；Zotero 小节加等价路径说明（保留原调用名作为「意图」） |
| `venue-templates` | qinyan | 脚本注释里的 `.claude/skills/` 路径 → `.qoder/skills/`；顶部加本机运行说明 |
| `markdown-mermaid-writing` | qinyan | **70 处链接修复**：`mermaid_diagrams/` → `diagrams/`、`markdown_templates/` → `../templates/`、模板回链补 `references/`；上游示例占位链接（`../../docs/project/...`、`../adr/...`）在 SKILL.md 里注明不要打开 |
| `academic-writing-zh` | 本地组装（上一轮） | 无改写，原样搬 |

未改任何技能的判据、阈值、模板内容与许可信息；只改与宿主工具／路径绑定的部分。

## 3. 同级依赖目录（不是技能）

`.qoder/skills/` 下另有 4 个目录，是 `academic-research-skills` 的**仓库级同级依赖**，按上游同样的
同级布局放置，技能正文里的 `../shared/...`、`../../docs/...` 才能解析：

- `shared/`（2.1 MB，被 5 个技能引用 330+ 次：`handoff_schemas.md`、`cross_model_verification.md`、`contracts/passport/*.json` 等）
- `docs/`（只取技能真正链接的 8 个文件：`PERFORMANCE.md`、`SETUP.md`、`CONTROL_AVAILABILITY.md`、`DATA_FLOWS.md`、`design/` 6 篇）
- `scripts/adapters/`（`academic-pipeline` 链接的目录）
- `examples/`（`shared/` 内链接的 1 个 passport 样例）

## 4. Qoder 与上游假定的宿主能力差异（改写依据）

| 上游假定 | 本环境 | 处理 |
|---|---|---|
| `.claude/agents/` 自定义子代理注册表 | 无；`Agent` 工具只有 `Explore` / `Plan` / `general-purpose` | `agents/*.md` 降级为「角色简报」，派发时把文件绝对路径写进 prompt |
| `Workflow` 批处理工具 + `journal.jsonl` | 无 | 改为逐个 `Agent` 调用 + 自行落盘 `decisions/` 目录 |
| `mcp__zotero__*` / `arxiv-mcp-server` / `pubmed-mcp-server` | 未配置 | 用 `WebSearch`/`WebFetch`，或本项目 `litreview` 管线（`litreview_cache/` 有 471 篇四重校验全文） |
| Gemini 图像 API（Nano Banana 2） | 无 API key | 用 Qoder `ImageGen` 工具（提示词见 `imagegen` 技能） |
| `${CLAUDE_SKILL_DIR}` | 无此变量 | 相对本 `SKILL.md` 所在目录解析 |
| pandoc / matplotlib | 本机没有 | DOCX 用 `review_study/md2docx.py`，图用 Pillow，PDF 用 LibreOffice |
| `python3` + UTF-8 控制台 | Windows GBK | 命令一律带 `PYTHONIOENCODING=utf-8`，解释器用 `python`（3.13） |

## 5. 校验（全部通过）

- 20 个技能（19 移植 + 原有 `litreview-evidence`）frontmatter 可解析、`name` 与目录名一致：0 异常
- 文件数与 `~/.dsh/skills/` 源逐一比对：18/18 一致（冒烟测试产生的 `__pycache__` 已清）
- 相对链接断链：移植前 133 条 → 现 35 条，且剩余 35 条全部是上游**示例占位链接**（已在 SKILL.md 注明不要打开）与
  `docs/` 内部互链，无技能运行期依赖
- 脚本可执行：`verify-claims`、`venue-templates`、`sr-screener`、`horizon-ember`、`scientific-schematics` 的 `--help` 均正常

## 6. 剩下 35 个怎么再取用

`~/.dsh/skills/` 保留的 35 个技能，以及从未安装的候选，源都在 `E:\Qoder\黑客松作品\_vendor\`
（`academic-research-skills-main`／`qinyan`／`research-paper-lifecycle-skills-main`／`horizon-academic-writing-main`）。
要再移植一个：把目录复制到 `.qoder/skills/<技能名>/`，然后按第 4 节的差异表逐条核对
`grep -rn "\.claude\|CLAUDE_SKILL_DIR\|mcp__\|Workflow\|Task" .qoder/skills/<技能名>`，最后跑第 5 节的链接与
frontmatter 校验脚本。上游仓库解压要用 Python `tarfile`，Windows `tar` 会把中文目录名解坏（交接文档第六节）。
