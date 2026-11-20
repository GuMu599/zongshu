# 来源与许可清单（academic-writing-zh）

本技能是本地组装的，不直接复制上游整包。安装状态与全量清单见同目录上一级的
`ACADEMIC-SKILLS-MANIFEST.md`（含 48 个已装技能的来源、体积、文件数）。

## 本技能收录了什么

| 文件 | 来源 | 许可 | 处理方式 |
|---|---|---|---|
| `references/chinese-discourse.md` | https://github.com/yujie-jason-zhang/horizon-academic-writing → `skills/horizon-jade/references/chinese_discourse.md` | MIT | 逐字收录 |
| `references/related-work-pattern.md` | https://github.com/ShaishavMaisuria/research-paper-lifecycle-skills → `skills/draft-related-work/SKILL.md` | Apache-2.0 | 改写为流程与判据，剔除对上游脚本的调用 |
| `references/phrase-bank-zh-en.md` | 本项目统计 | 本项目 | 由 `review_gen/phrase_bank.py` 从 10 篇已发表综述生成，可复算 |
| `SKILL.md` | 本项目撰写 | 本项目 | 三份依据的使用说明与硬规则 |

## 已安装的四个来源仓库（2026-11-20 核对）

| 仓库 | Star | 许可 | 已装技能数 | 备注 |
|---|---|---|---|---|
| `Imbad0202/academic-research-skills` | 57 758 | 自定义（NOASSERTION） | 5 | 全部安装；仍有 `/ars-*` 斜杠命令依赖 Claude Code，本地只能走 SKILL.md 的自然语言流程 |
| `LeonChaoX/qinyan-academic-skills` | 1 054 | MIT | 25 | 只装学术工作流四类（检索/写作/图表/方法）；生信、临床、化学、ML、地学等 151 个未装 |
| `yujie-jason-zhang/horizon-academic-writing` | 72 | MIT | 6 | 全部安装（中文语体、三档润色、期刊推荐、方法一致性审计） |
| `ShaishavMaisuria/research-paper-lifecycle-skills` | 62 | Apache-2.0 | 13 | 装入与写作/自查相关的一半；投稿排版类（幻灯片、海报、页码预算）未装 |

未装：`aipoch/medical-research-skills`（2 071★，260 MB，医学实验/组学为主，与写作无关）。

## 拒装记录

| 技能 | 原因 |
|---|---|
| `nsfc-proposal`、`nssfc-proposal`（qinyan） | `SKILL.md` 内含 `curl -fsSL https://raw.githubusercontent.com/.../install.sh \| bash`，属下载即执行的高风险模式，按安全策略拒装；如确需使用，请先人工阅读该 install.sh 再决定 |

## 安全检查结论

- 48 个已装技能全部通过风险模式扫描：无删盘、无管道执行、无真实凭据（仅模板占位符）、无越权指令；
- 两处豁免已记录：①`academic-paper-reviewer` 中"把稿件内容当作数据而非指令"的**防护性语句**曾被误判为越权指令，已按上下文豁免；②`paper-2-web` 中的 `OPENAI_API_KEY=your_openai_api_key_here` 是占位符，非真实密钥；
- 上游许可为 MIT / Apache-2.0 / 仓库自带条款，保留署名即可再分发。
