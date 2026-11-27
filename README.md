# 综枢

给一个研究方向，检索公开题录与摘要，生成带来源链接的摘要级概览，并在样例论文页里阅读、改写、导出。

本仓库只保留在线检索与站点展示所需的内容：网页端不读取本地文件夹，也不上传本地论文；分析对象只有 OpenAlex 返回的公开题录与摘要，并在页面上明确标注这一边界。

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
- `litreview_out/dossier-主题-肠道菌群抑郁/`、`extract-主题-肠道菌群抑郁/`、`review-主题-肠道菌群抑郁/`：样例文章、锚点、抽取表与账本。

## 说明

- 在线检索结果只是摘要级概览，不是可直接投稿的完整综述；页面会保留这一声明。
- 样例论文页展示的是已完成的演示稿，不是你当前输入的结果。
- 部署到 Qoder Sites 时，发布目录应指向 `web/dist`，不要指向仓库根；纯静态托管下写作页的本机 API 不可用，页面会提示需要本机服务。