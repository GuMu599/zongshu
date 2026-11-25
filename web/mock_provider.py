"""本机浏览器联调桩：只返回合成 OpenAlex/模型数据，绝不访问外网。"""

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse


WORK_ID = "https://openalex.org/WMOCK123"


class Handler(BaseHTTPRequestHandler):
    def log_message(self, _format, *_args):
        return

    def send_json(self, payload):
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if urlparse(self.path).path == "/v1/models":
            if self.headers.get("Authorization") != "Bearer test-only-model-key":
                self.send_error(401)
                return
            self.send_json({"data": [{"id": "mock-model"}, {"id": "mock-reasoner"}]})
            return
        if urlparse(self.path).path != "/openalex/works":
            self.send_error(404)
            return
        self.send_json({"results": [{
            "id": WORK_ID, "title": "Mock study about research workflows",
            "publication_year": 2024, "doi": "https://doi.org/10.0000/mock",
            "authorships": [{"author": {"display_name": "Mock Author"}}],
            "cited_by_count": 1,
            "abstract_inverted_index": {
                "A": [0], "synthetic": [1], "abstract": [2], "for": [3],
                "local": [4], "integration": [5], "tests.": [6],
            },
        }]})

    def do_POST(self):
        if urlparse(self.path).path != "/v1/chat/completions":
            self.send_error(404)
            return
        size = int(self.headers.get("Content-Length", "0"))
        payload = json.loads(self.rfile.read(size))
        system = payload["messages"][0]["content"]
        if "学术文字改写助手" in system:
            request = json.loads(payload["messages"][1]["content"])
            content = "改写测试：" + request["text"]
        elif "检索规划助手" in system:
            topic = payload["messages"][1]["content"]
            content = json.dumps({
                "english_query": topic + " evidence",
                "chinese_query": topic,
            }, ensure_ascii=False)
        else:
            request = json.loads(payload["messages"][1]["content"])
            ids = [work["id"] for work in request["works"]]
            content = json.dumps({
                "summary": "## 输入主题分析\n\n本次回答基于 **测试输入**。\n\n- 发现一：题录包含摘要\n- 发现二：引用与记录对应\n\n| 项目 | 状态 |\n| --- | --- |\n| 输入 | 已接收 |\n| 引用 | 可跳转 |",
                "findings": [{
                    "text": "摘要描述了**测试流程**，不是正式结论。\n\n> 仅用于显示格式。",
                    "work_ids": ids[:1],
                }],
                "limitations": "Synthetic test data only; not a real research result.",
            }, ensure_ascii=False)
        self.send_json({"choices": [{"message": {"content": content}}]})


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 8782), Handler).serve_forever()
