"""离线测试本机文献检索与摘要分析 API；所有服务端响应均为合成数据。"""

import unittest
import threading
import uuid
from unittest.mock import Mock, patch

import requests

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

    def test_cancelled_task_stops_before_first_upstream_call(self):
        session = FakeSession([], [])
        cancelled = threading.Event()
        cancelled.set()
        with self.assertRaises(service.TaskCancelled):
            service.run_research({"topic": "样本研究", "config": self.config},
                                 lambda *_a, **_k: None, session, cancelled)
        self.assertEqual(session.post_count, 0)
        self.assertEqual(session.get_count, 0)

    def test_cancellation_after_planning_stops_before_any_search_call(self):
        cancelled = threading.Event()

        class CancelsAfterPlan(FakeSession):
            def post(self, *args, **kwargs):
                result = super().post(*args, **kwargs)
                cancelled.set()
                return result

        session = CancelsAfterPlan(
            ['{"english_query":"sample research","chinese_query":"样本研究"}'], [],
        )
        with self.assertRaises(service.TaskCancelled):
            service.run_research({"topic": "样本研究", "config": self.config},
                                 lambda *_a, **_k: None, session, cancelled)
        self.assertEqual(session.post_count, 1)
        self.assertEqual(session.get_count, 0)

    def test_cancel_during_plan_prevents_following_search(self):
        cancelled = threading.Event()

        class CancellingSession(FakeSession):
            def post(self, *args, **kwargs):
                reply = super().post(*args, **kwargs)
                cancelled.set()
                return reply

        session = CancellingSession(
            ['{"english_query":"sample research","chinese_query":"样本研究"}'], [])
        with self.assertRaises(service.TaskCancelled):
            service.run_research({"topic": "样本研究", "config": self.config},
                                 lambda *_a, **_k: None, session, cancelled)
        self.assertEqual(session.post_count, 1)
        self.assertEqual(session.get_count, 0)


class ModelDiscoveryTests(unittest.TestCase):
    def test_model_urls_and_authorization(self):
        cases = {
            "https://provider.example": "https://provider.example/models",
            "https://provider.example/v1/": "https://provider.example/v1/models",
            "https://provider.example/v1/chat/completions": "https://provider.example/v1/models",
            "https://provider.example/v1/models": "https://provider.example/v1/models",
        }
        for base, expected in cases.items():
            with self.subTest(base=base):
                session = Mock()
                session.get.return_value = FakeResponse({"data": [{"id": "model-a"}]})
                self.assertEqual(service.discover_models({"ai_key": "test-key", "ai_url": base}, session), ["model-a"])
                session.get.assert_called_once_with(expected, headers={"Authorization": "Bearer test-key"},
                                                    timeout=(15, 30), allow_redirects=False)

    def test_models_are_unique_valid_ids(self):
        session = Mock()
        session.get.return_value = FakeResponse({"data": [
            {"id": "model-b"}, {"id": " model-a "}, {"id": "model-b"},
            {"id": ""}, {"id": 4}, {}, None, {"id": "x" * 161},
        ]})
        self.assertEqual(service.discover_models({"ai_key": "test-key", "ai_url": "https://provider.example/v1"}, session),
                         ["model-b", "model-a"])

    def test_invalid_credentials_or_endpoint_never_contact_provider(self):
        session = Mock()
        for payload in ([], {}, {"ai_key": "test-key", "ai_url": "http://provider.example/v1"},
                        {"ai_key": "test-key", "ai_url": "https://provider.example/v1?key=secret"}):
            with self.subTest(payload=payload), self.assertRaises(service.TaskError):
                service.discover_models(payload, session)
        session.get.assert_not_called()

    def test_provider_errors_and_empty_results_remain_actionable(self):
        for status, payload, expected in ((401, {}, "HTTP 401"), (404, {}, "未提供模型列表接口"),
                                          (200, {}, "未返回兼容"), (200, {"data": []}, "未检测到可用模型")):
            with self.subTest(status=status, payload=payload):
                session = Mock()
                session.get.return_value = FakeResponse(payload, status)
                with self.assertRaisesRegex(service.TaskError, expected):
                    service.discover_models({"ai_key": "test-key", "ai_url": "https://provider.example/v1"}, session)


class RewriteTests(unittest.TestCase):
    def setUp(self):
        self.payload = {"text": "研究纳入 20 例。", "instruction": "使表达更简洁。", "config": {
            "ai_key": "test-only-key", "ai_url": "https://provider.example/v1", "model": "model-a"}}

    def test_sends_selected_text_and_requirements_to_configured_model(self):
        session = Mock()
        session.post.return_value = FakeResponse({"choices": [{"message": {"content": "纳入 20 例。"}}]})
        self.assertEqual(service.rewrite_text(self.payload, session), "纳入 20 例。")
        args, kwargs = session.post.call_args
        self.assertEqual(args[0], "https://provider.example/v1/chat/completions")
        self.assertEqual(kwargs["headers"], {"Authorization": "Bearer test-only-key"})
        self.assertEqual(kwargs["json"]["model"], "model-a")
        self.assertEqual(service.json.loads(kwargs["json"]["messages"][1]["content"]),
                         {"text": "研究纳入 20 例。", "instruction": "使表达更简洁。"})
        self.assertFalse(kwargs["allow_redirects"])

    def test_invalid_selection_or_config_never_calls_provider(self):
        session = Mock()
        for payload in ([], {}, {**self.payload, "text": ""}, {**self.payload, "text": "x" * 12001},
                        {**self.payload, "instruction": "x" * 1201}, {**self.payload, "config": {}},
                        {**self.payload, "config": {**self.payload["config"], "ai_url": "http://provider.example"}}):
            with self.subTest(payload_type=type(payload).__name__), self.assertRaises(service.TaskError):
                service.rewrite_text(payload, session)
        session.post.assert_not_called()

    def test_empty_model_output_is_rejected(self):
        session = Mock()
        session.post.return_value = FakeResponse({"choices": [{"message": {"content": " "}}]})
        with self.assertRaisesRegex(service.TaskError, "没有返回可用文本"):
            service.rewrite_text(self.payload, session)

    def test_multi_paragraph_selection_is_sent_and_returned_together(self):
        selected = "第一段正文。\n\n第二段有两句话。下一句仍在第二段。\n\n第三段正文。"
        rewritten = "第一段修改。\n\n第二段修改。\n\n第三段修改。"
        session = Mock()
        session.post.return_value = FakeResponse({"choices": [{"message": {"content": rewritten}}]})
        self.assertEqual(service.rewrite_text({**self.payload, "text": selected}, session), rewritten)
        messages = session.post.call_args.kwargs["json"]["messages"]
        self.assertEqual(service.json.loads(messages[1]["content"])["text"], selected)


class ModelEndpointTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = service.ThreadingHTTPServer(("127.0.0.1", 0), service.Handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.url = "http://127.0.0.1:%d/api/models" % cls.server.server_port

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=2)

    def test_json_contract_and_no_store(self):
        with patch.object(service, "discover_models", return_value=["model-a", "model-b"]):
            response = requests.post(self.url, json={"ai_key": "test-key", "ai_url": "https://provider.example/v1"}, timeout=3)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"models": ["model-a", "model-b"]})
        self.assertEqual(response.headers["Cache-Control"], "no-store")

    def test_unexpected_upstream_errors_do_not_echo_credentials(self):
        with patch.object(service, "discover_models", side_effect=requests.Timeout("private-test-key")):
            response = requests.post(self.url, json={"ai_key": "private-test-key"}, timeout=3)
        self.assertEqual(response.status_code, 502)
        self.assertIn("error", response.json())
        self.assertNotIn("private-test-key", response.text)

    def test_cross_origin_request_never_contacts_provider(self):
        with patch.object(service, "discover_models") as discover:
            response = requests.post(self.url, json={}, headers={"Origin": "https://other.example"}, timeout=3)
        self.assertEqual(response.status_code, 403)
        discover.assert_not_called()

    def test_rewrite_response_is_plain_text_in_json_and_not_cached(self):
        with patch.object(service, "rewrite_text", return_value="待确认的修改内容。"):
            response = requests.post(self.url.replace("models", "rewrite"), json={}, timeout=3)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"text": "待确认的修改内容。"})
        self.assertEqual(response.headers["Cache-Control"], "no-store")

    def test_rewrite_errors_do_not_echo_credentials(self):
        with patch.object(service, "rewrite_text", side_effect=requests.Timeout("private-test-key")):
            response = requests.post(self.url.replace("models", "rewrite"), json={}, timeout=3)
        self.assertEqual(response.status_code, 502)
        self.assertNotIn("private-test-key", response.text)

    def test_cancel_endpoint_signals_only_the_named_active_task(self):
        task_id = str(uuid.uuid4())
        event = service._register_task(task_id)
        self.assertIsNotNone(event)
        try:
            response = requests.post(self.url.replace("/api/models", "/api/cancel"),
                                     json={"task_id": task_id}, timeout=3)
            self.assertEqual(response.status_code, 200)
            self.assertTrue(response.json()["cancelled"])
            self.assertTrue(event.is_set())
            missing = requests.post(self.url.replace("/api/models", "/api/cancel"),
                                    json={"task_id": str(uuid.uuid4())}, timeout=3)
            self.assertEqual(missing.status_code, 200)
            self.assertTrue(missing.json()["cancelled"])
            invalid = requests.post(self.url.replace("/api/models", "/api/cancel"),
                                    json={"task_id": "not-a-uuid"}, timeout=3)
            self.assertEqual(invalid.status_code, 400)
        finally:
            service._forget_task(task_id, event)

    def test_cancel_arriving_before_task_registration_is_not_lost(self):
        task_id = str(uuid.uuid4())
        self.assertTrue(service._cancel_task(task_id))
        event = service._register_task(task_id)
        self.assertIsNotNone(event)
        self.assertTrue(event.is_set())
        service._forget_task(task_id, event)


if __name__ == "__main__":
    unittest.main()
