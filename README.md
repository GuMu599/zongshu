# litreview · 可验证证据链文献综述管线

一条把「综述里的每句话能不能回溯到原文献」做成机器判据的 Python 管线：检索 → 全文闸门与四重校验
→ 逐字页级引文定位 → 结构化数值抽取 → 语料分析 → 写作契约与草稿 → 成稿 QA 门禁。
**核心不变量：不产生原文之外的字符串**——每个引文片段、每个数值都是所在页正文的字面子串，偏移可复算。

本文件只写「怎么跑起来」；项目的完整背景、实测数字与剩余待办以 [`交接文档.md`](交接文档.md) 为唯一权威状态源，
参赛接入方案与机器断言见 [`大赛对接_要求差距与接入方案.md`](大赛对接_要求差距与接入方案.md)，
参赛者本人要做的四项待办与可直接粘贴的作品帖见 [`大赛对接_作品帖草稿与用户侧待办.md`](大赛对接_作品帖草稿与用户侧待办.md)，
站点改版为「三页」的规格与开发计划见 [`UI三页改版_交接与待开发文档.md`](UI三页改版_交接与待开发文档.md)（11-24 定案，现站点结构按此重做）。

## 装

```bash
python -m pip install -r requirements.txt      # Python 3.10+
```

联网检索需要两个环境变量（**不要写进任何产物、示例或提交**）：`OPENALEX_API_KEY`、`OPENALEX_MAILTO`。
不配也能离线复算已落盘的产物（`selftest` / `audit` / 各层 `*test` 都不联网）。

Windows 控制台请先 `set PYTHONIOENCODING=utf-8`（否则中文输出是乱码——那是显示口径，不是产物坏了）。

## 跑

```bash
PYTHONPATH=. python -m litreview --help          # 命令地图
PYTHONPATH=. python -m litreview plan   --topic 主题 --requirements "要多讲局限"
PYTHONPATH=. python -m litreview review --cell 主题-短名 --limit 100 --per-doc 2
PYTHONPATH=. python -m litreview extract|analyze|dossier ...
PYTHONPATH=. python review_study/review_qa.py litreview_out/dossier-主题-<短名>/article.md
PYTHONPATH=. python review_study/evidence_gate_selftest.py     # 引文闸自证：strict 0 / loose 1 / 缺输入 3
PYTHONPATH=. python review_study/release_gate.py record --theme <短名>     # 作者机：全量 strict 结论落盘
PYTHONPATH=. python review_study/release_gate.py manifest --theme <短名>   # 钉死发布集字节
PYTHONPATH=. python review_study/release_gate.py check --theme <短名>      # 发布前判据，两种环境都能跑
PYTHONPATH=. python review_study/build_site.py --theme <短名>              # 发布集 + web/src → web/dist（页面数据唯一生成入口）
PYTHONPATH=. python review_study/release_gate.py check --theme <短名> --dist web/dist   # 上站字节也要复算（13 项判据）
PYTHONPATH=. python review_study/release_gate_selftest.py                  # 反例自证：15 类注入逐个打红 + 1 类必须保持绿
```

`web/dist/` 是构建产物、不入库（`.gitignore`），克隆后跑上面第二条即可重建。重建是**可复现**的：页面里的
打包时刻取自清单钉定的 `run_at`（不是跑脚本那一刻的墙钟），所以另一台机器上构建出的两份 HTML 与作者机
**逐字节相同**（11-23 干净克隆实测 `cmp -l` 差异 0 字节），且发布闸第 12 项就判这件事。指纹同样走
`qa_rules.canon_bytes`（CRLF/LF 检出行尾不算内容差异），否则作者机与克隆态当场对不上。

## 自备文献

把自己下载的 PDF 放进仓库根 `litreview_inbox/`（同名 `<名>.meta.json` 可补著录），管线会把它并入同一池子、
走**同一条**四重校验与逐字定位，编号为 `LOCAL-<内容 sha8>`。文件夹为空时三份产物逐字节等于 `--no-local` 的结果。
详见 `litreview_inbox/README.md` 与方案 §六。

## 自检

```bash
PYTHONPATH=. python -m litreview selftest        # 合成语料，不联网
PYTHONPATH=. python -m litreview audit --full    # 12 项仓内守护
PYTHONPATH=. python -m litreview inboxtest       # 自备文献通道 51 条断言
```

产物一律 Markdown/JSON；只有最终文献文章允许另存 Word，且必须保留其 Markdown 源（见 `AGENTS.md` 规则 1）。
