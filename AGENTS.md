# 项目规则（本目录下所有会话必须遵守）

## 1. 站点范围

- 产品功能以 `.agents/skills/literature-review/` 下的本地 Agent 工作流为主。根据已提供信息推断常规读者、深度、篇幅和引用格式；只有缺失选择会改变研究问题、证据范围或中心论点时，才用一轮简短提问补齐。
- `web/` 下是首页、OpenAlex API key 图文教学和 Agent 综述工作区，不提供网页综述写作。综述工作区直接读写 `review_workspace/**/review.md`，发布站点不嵌入案例文章或用户本地综述。
- 本地 Agent 可递归读取用户指定文件夹中的论文；本地论文文件不上传至 OpenAlex。
- 发布目录是 `web/dist`；Qoder Sites 的 `webDirectory` 不得指向仓库根。
- 文献综述 Agent 首次使用时检查并安装缺失依赖，再运行 `python web/open_review.py --home` 启动本机阅读服务并打开首页；服务已运行时保留当前浏览器页面。
- Agent 生成 `review.md` 后运行 `python web/open_review.py --review <path>`，启动或复用本机服务并打开对应文章。

## 2. 产物格式

- 文档、报告、说明一律 Markdown（`.md`）。
- 站点源与构建产物允许 `html` / `js` / `css`，但只能落在 `web/`。
- 最终的文献文章可以另存 Word（`.docx`），但必须同时保留 Markdown 源。
- 不产出 `pdf` / `pptx` / `zip` 等导出物，不把缓存、构建产物或凭据提交入库。
- 一般中文研究综述默认包含标题、摘要、关键词、编号章节和参考文献；章节按论证主题或证据推进，遵循用户提供的投稿或作业模板。
- 正文严禁罗列检索、去重、筛选、纳入文献条数或内部抽取编号；这些过程记录放在检索日志和证据矩阵。

## 3. 发布前检查

```bash
python review_study/build_site.py --out web/dist
python review_study/release_gate.py check-site --dist web/dist
python web/test_dev_server.py
```

三条都通过才允许发布；检查失败时先修根因，不绕过判据。
