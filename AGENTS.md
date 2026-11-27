# 项目规则（本目录下所有会话必须遵守）

## 1. 站点范围

- 产品是 `web/` 下的三页站点：首页、写作页、样例论文页；构建入口是 `review_study/build_site.py`。
- 在线端只检索公开题录与摘要，不读取本地文件夹、不上传本地论文。
- 发布目录是 `web/dist`；Qoder Sites 的 `webDirectory` 不得指向仓库根。

## 2. 产物格式

- 文档、报告、说明一律 Markdown（`.md`）。
- 站点源与构建产物允许 `html` / `js` / `css`，但只能落在 `web/`。
- 最终的文献文章可以另存 Word（`.docx`），但必须同时保留 Markdown 源；样例目录内的 Word 属于这一例外。
- 不产出 `pdf` / `pptx` / `zip` 等导出物，不把缓存、构建产物或凭据提交入库。

## 3. 发布前检查

```bash
python review_study/build_site.py --theme 肠道菌群抑郁 --out web/dist
python review_study/release_gate.py check --theme 肠道菌群抑郁 --dist web/dist
python web/test_dev_server.py
```

三条都通过才允许发布；检查失败时先修根因，不绕过判据。