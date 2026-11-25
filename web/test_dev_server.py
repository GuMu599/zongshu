"""离线测试本机文献检索与摘要分析 API；所有服务端响应均为合成数据。"""

import unittest

import dev_server as service


class FakeResponse:
    def __init__(self, payload, status=200):
        self.payload = payload
        self.status_code = status
        self.ok = status < 400

    def json(self):
        return self.payload


class FakeSession:
    def __init__(self, model_replies, search_replies):
        self.model_replies = list(model_replies)
        self.search_replies = list(search_replies)
        self.post_count = 0
        self.get_count = 0

    def post(self, *args, **kwargs):
        self.post_count += 1
        return FakeResponse({"choices": [{"message": {"content": self.model_replies.pop(0)}}]})

    def get(self, *args, **kwargs):
        self.get_count += 1
        return FakeResponse({"results": self.search_replies.pop(0)})


def work(work_id="https://openalex.org/W123", title="Sample study"):
    return {
        "id": work_id,
        "title": title,
        "publication_year": 2024,
        "doi": "https://doi.org/10.0000/sample",
        "authorships": [{"author": {"display_name": "A. Author"}}],
        "cited_by_count": 3,
        "abstract_inverted_index": {"Abstract": [0], "evidence.": [1]},
    }


class ResearchServiceTests(unittest.TestCase):
    def setUp(self):
        self.config = {
            "openalex_key": "test-only-openalex-key",
            "openalex_url": "https://api.openalex.org",
            "ai_key": "test-only-model-key",
            "ai_url": "https://provider.example/v1",
            "model": "mock-model",
        }

    def test_research_returns_only_linked_results_and_real_stages(self):
        wid = "https://openalex.org/W123"
        session = FakeSession(
            [
                '{"english_query":"sample research","chinese_query":"样本研究"}',
                '{"summary":"本次检索主题概述。","findings":[{"text":"摘要报告了研究结果。","work_ids":["' + wid + '"]}],"limitations":"仅基于摘要。"}',
            ],
            [[work()], [work()]],
        )
        events = []
        service.run_research({"topic": "样本研究", "config": self.config},
                             lambda kind, **fields: events.append((kind, fields)), session)
        self.assertEqual(session.post_count, 2)
        self.assertEqual(session.get_count, 2)
        self.assertEqual([kind for kind, _ in events], ["stage"] * 8 + ["result"])
        self.assertEqual([fields["status"] for kind, fields in events if kind == "stage"],
                         ["running", "done"] * 4)
        result = events[-1][1]["result"]
        self.assertEqual(result["search_count"], 1)
        self.assertEqual(result["analysis_count"], 1)
        self.assertEqual(result["works"][0]["id"], wid)
        self.assertEqual(result["findings"][0]["work_ids"], [wid])

    def test_rejects_model_claim_without_matching_source(self):
        session = FakeSession(
            [
                '{"english_query":"sample research","chinese_query":"样本研究"}',
                '{"summary":"概述。","findings":[{"text":"无来源的结论。","work_ids":["https://openalex.org/W999"]}]}',
            ],
            [[work()], []],
        )
        with self.assertRaisesRegex(service.TaskError, "没有用本次检索论文 ID"):
            service.run_research({"topic": "样本研究", "config": self.config}, lambda *_a, **_k: None, session)

    def test_rejects_non_https_provider_endpoint(self):
        with self.assertRaisesRegex(service.TaskError, "必须使用 HTTPS"):
            service.safe_endpoint("http://provider.example/v1", "AI 服务地址")

    def test_abstract_inverted_index_is_rebuilt_in_order(self):
        self.assertEqual(service.abstract_text({"text": [1], "A": [0]}), "A text")


if __name__ == "__main__":
    unittest.main()
