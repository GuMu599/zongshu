"""离线测试本机阅读服务的模型检测与改写 API。"""

import unittest
import io
import threading
import tempfile
from pathlib import Path
from unittest.mock import Mock, patch

import requests

import dev_server as service
import open_review


class FakeResponse:
    def __init__(self, payload, status=200):
        self.payload = payload
        self.status_code = status
        self.ok = status < 400

    def json(self):
        return self.payload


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

    def test_legacy_research_endpoint_is_removed(self):
        response = requests.post(self.url.replace("/api/models", "/api/research"), json={}, timeout=3)
        self.assertEqual(response.status_code, 404)

    def test_reader_is_served_and_writer_page_is_absent(self):
        reader = requests.get(self.url.replace("/api/models", "/read.html"), timeout=3)
        workspace = requests.get(self.url.replace("/api/models", "/review.html"), timeout=3)
        writer = requests.get(self.url.replace("/api/models", "/use.html"), timeout=3)
        home_root = requests.get(self.url.replace("/api/models", "/"), timeout=3)
        home = requests.get(self.url.replace("/api/models", "/index.html"), timeout=3)
        old_guide = requests.get(self.url.replace("/api/models", "/key-guide.html"), timeout=3)
        image = requests.get(self.url.replace("/api/models", "/assets/openalex-step-1.png"), timeout=3)
        self.assertEqual(reader.status_code, 404)
        self.assertEqual(workspace.status_code, 200)
        self.assertIn('data-page="read"', workspace.text)
        self.assertIn('id="pkg-article"></script>', workspace.content.decode("utf-8"))
        for control in ('id="toc-side"', 'id="edit-modal"', 'id="export-menu"'):
            self.assertIn(control, workspace.text)
        homepage = home.content.decode("utf-8")
        for control in ('class="guide-accordion"', '<b>打开图文教学</b>', 'assets/openalex-step-1.png'):
            self.assertIn(control, homepage)
        self.assertEqual(writer.status_code, 404)
        self.assertEqual(old_guide.status_code, 404)
        self.assertEqual(home_root.status_code, 200)
        self.assertEqual(home_root.content, home.content)
        self.assertEqual(image.status_code, 200)
        self.assertTrue(image.content.startswith(b"\x89PNG\r\n\x1a\n"))

    def test_review_endpoints_list_read_save_and_export(self):
        with tempfile.TemporaryDirectory() as folder:
            previous = service.REVIEW_ROOT
            service.REVIEW_ROOT = folder
            path = Path(folder) / "demo" / "review.md"
            path.parent.mkdir()
            path.write_text("# Demo\n\n原文。\n", encoding="utf-8")
            (path.parent / "reader_evidence.json").write_text(
                '{"sources":[{"id":"sample","tier":"abstract"}],"sentences":{"原文。":["sample"]}}',
                encoding="utf-8",
            )
            try:
                base = self.url.replace("/api/models", "")
                listed = requests.get(base + "/api/reviews", timeout=3)
                self.assertEqual(listed.status_code, 200)
                relative = "demo/review.md"
                info = requests.get(base + "/api/review?path=" + relative, timeout=3).json()
                self.assertEqual(info["content"], "# Demo\n\n原文。\n")
                self.assertEqual(info["evidence"]["sentences"], {"原文。": ["sample"]})
                saved = requests.post(base + "/api/review", json={
                    "path": relative, "version": info["version"], "content": "# Demo\n\n修改后。\n",
                }, timeout=3)
                self.assertEqual(saved.status_code, 200)
                conflict = requests.post(base + "/api/review", json={
                    "path": relative, "version": info["version"], "content": "覆盖。",
                }, timeout=3)
                self.assertEqual(conflict.status_code, 409)
                docx = requests.get(base + "/api/review.docx?path=" + relative, timeout=3)
                self.assertEqual(docx.status_code, 200)
                self.assertIn("wordprocessingml.document", docx.headers["Content-Type"])
                self.assertTrue(docx.content.startswith(b"PK"))
                stale_docx = requests.get(base + "/api/review.docx", params={
                    "path": relative, "version": info["version"],
                }, timeout=3)
                self.assertEqual(stale_docx.status_code, 409)
                self.assertEqual(path.read_text(encoding="utf-8"), "# Demo\n\n修改后。\n")
            finally:
                service.REVIEW_ROOT = previous

    def test_review_save_accepts_articles_larger_than_the_old_request_limit(self):
        with tempfile.TemporaryDirectory() as folder:
            previous = service.REVIEW_ROOT
            service.REVIEW_ROOT = folder
            path = Path(folder) / "demo" / "review.md"
            path.parent.mkdir()
            path.write_text("# Demo\n", encoding="utf-8")
            try:
                base = self.url.replace("/api/models", "")
                info = requests.get(base + "/api/review?path=demo/review.md", timeout=3).json()
                content = "# Demo\n\n" + "综述正文。" * 25_000
                self.assertGreater(len(content.encode("utf-8")), 128_000)
                saved = requests.post(base + "/api/review", json={
                    "path": info["path"], "version": info["version"], "content": content,
                }, timeout=5)
                self.assertEqual(saved.status_code, 200, saved.text)
                self.assertEqual(path.stat().st_size, len(content.encode("utf-8")))
            finally:
                service.REVIEW_ROOT = previous

    def test_review_api_rejects_paths_outside_workspace_and_symlinks(self):
        with tempfile.TemporaryDirectory() as folder:
            previous = service.REVIEW_ROOT
            service.REVIEW_ROOT = folder
            link = Path(folder) / "link" / "review.md"
            link.parent.mkdir()
            link.write_text("# Private\n", encoding="utf-8")
            try:
                base = self.url.replace("/api/models", "")
                response = requests.get(base + "/api/review?path=" + requests.utils.quote("../review.md"), timeout=3)
                self.assertEqual(response.status_code, 400)
                with patch.object(Path, "is_symlink", autospec=True,
                                  side_effect=lambda path: path.name == "link"):
                    response = requests.get(base + "/api/review?path=link/review.md", timeout=3)
                self.assertEqual(response.status_code, 400)
            finally:
                service.REVIEW_ROOT = previous

    def test_concurrent_saves_with_same_version_allow_only_one_writer(self):
        with tempfile.TemporaryDirectory() as folder:
            previous = service.REVIEW_ROOT
            service.REVIEW_ROOT = folder
            path = Path(folder) / "demo" / "review.md"
            path.parent.mkdir()
            path.write_text("# Demo\n", encoding="utf-8")
            version = service.review_info(path)["version"]
            barrier = threading.Barrier(3)
            results = []

            def save(content):
                barrier.wait()
                results.append(service.save_review({"path": "demo/review.md", "version": version,
                                                    "content": content}))

            first = threading.Thread(target=save, args=("# First\n",))
            second = threading.Thread(target=save, args=("# Second\n",))
            try:
                first.start()
                second.start()
                barrier.wait()
                first.join(timeout=3)
                second.join(timeout=3)
                self.assertFalse(first.is_alive())
                self.assertFalse(second.is_alive())
                self.assertEqual(sum(result is not None for result in results), 1)
                self.assertEqual(sum(result is None for result in results), 1)
            finally:
                service.REVIEW_ROOT = previous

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


class ServerStartupTests(unittest.TestCase):
    def test_markdown_docx_preserves_emphasis_and_links(self):
        from docx import Document

        content = (
            "# Heading *italic*\n\n"
            "A **strong** and *italic* phrase with [DOI](https://doi.org/10.1/example).\n"
        )
        document = Document(io.BytesIO(service.markdown_docx(content)))
        paragraph = document.paragraphs[1]
        self.assertEqual(paragraph.text, "A strong and italic phrase with DOI.")
        runs = {run.text: run for run in paragraph.runs}
        self.assertTrue(runs["strong"].bold)
        self.assertTrue(runs["italic"].italic)
        self.assertTrue(any(rel.reltype == service.RELATIONSHIP_TYPE.HYPERLINK and
                            rel.target_ref == "https://doi.org/10.1/example"
                            for rel in paragraph.part.rels.values()))

    def test_main_starts_service_before_opening_reader(self):
        events = []
        server = Mock()
        worker = Mock()
        worker.start.side_effect = lambda: events.append("start")
        worker.join.side_effect = lambda: events.append("join")
        browser_open = Mock(side_effect=lambda _url: events.append("browser"))
        site_build = Mock(side_effect=lambda: events.append("build"))

        with patch.object(service, "ensure_site", site_build), \
             patch.object(service, "ThreadingHTTPServer", return_value=server), \
             patch.object(service.threading, "Thread", return_value=worker), \
             patch.object(service.webbrowser, "open", browser_open):
            service.main()

        self.assertEqual(events, ["build", "start", "browser", "join"])
        site_build.assert_called_once_with()
        browser_open.assert_called_once_with("http://127.0.0.1:8781/")
        server.server_close.assert_called_once_with()

    def test_first_start_builds_site_when_homepage_is_missing(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "web").mkdir()
            (root / "review_study").mkdir()
            result = Mock(returncode=0, stdout="", stderr="")
            with patch.object(service, "DIST", str(root / "web" / "dist")), \
                 patch.object(service, "PROJECT_ROOT", str(root)), \
                 patch.object(service.subprocess, "run", return_value=result) as run:
                service.ensure_site()
            run.assert_called_once_with(
                [service.sys.executable, str(root / "review_study" / "build_site.py"),
                 "--out", "web/dist"],
                cwd=str(root), capture_output=True, text=True, encoding="utf-8", errors="replace")

    def test_open_review_builds_missing_static_pages(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "web").mkdir()
            (root / "review_study").mkdir()
            previous = open_review.PROJECT_ROOT
            open_review.PROJECT_ROOT = root
            result = Mock(returncode=0, stdout="", stderr="")
            try:
                with patch.object(open_review.subprocess, "run", return_value=result) as run:
                    open_review.ensure_dist()
                run.assert_called_once_with(
                    [open_review.sys.executable, str(root / "review_study" / "build_site.py"),
                     "--out", "web/dist"],
                    cwd=root, capture_output=True, text=True, encoding="utf-8", errors="replace")
            finally:
                open_review.PROJECT_ROOT = previous

    def test_open_home_starts_the_service_and_opens_homepage(self):
        with patch.object(open_review.sys, "argv", ["open_review.py", "--home"]), \
             patch.object(open_review, "service_ready", return_value=False), \
             patch.object(open_review, "ensure_dist") as ensure_dist, \
             patch.object(open_review, "start_service") as start_service, \
             patch.object(open_review.webbrowser, "open", return_value=True) as browser_open:
            self.assertEqual(open_review.main(), 0)
        ensure_dist.assert_called_once_with()
        start_service.assert_called_once_with()
        browser_open.assert_called_once_with(open_review.SERVER_URL + "/")

    def test_open_home_keeps_current_page_when_service_is_already_running(self):
        with patch.object(open_review.sys, "argv", ["open_review.py", "--home"]), \
             patch.object(open_review, "service_ready", return_value=True), \
             patch.object(open_review, "ensure_dist") as ensure_dist, \
             patch.object(open_review, "start_service") as start_service, \
             patch.object(open_review.webbrowser, "open") as browser_open:
            self.assertEqual(open_review.main(), 0)
        ensure_dist.assert_not_called()
        start_service.assert_not_called()
        browser_open.assert_not_called()

    def test_open_review_does_not_rebuild_when_pages_exist(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "web" / "dist").mkdir(parents=True)
            (root / "web" / "dist" / "index.html").touch()
            (root / "web" / "dist" / "review.html").touch()
            for number in range(1, 4):
                (root / "web" / "dist" / "assets").mkdir(exist_ok=True)
                (root / "web" / "dist" / "assets" / ("openalex-step-%d.png" % number)).touch()
            previous = open_review.PROJECT_ROOT
            open_review.PROJECT_ROOT = root
            try:
                with patch.object(open_review.subprocess, "run", return_value=Mock(returncode=0)) as run:
                    open_review.ensure_dist()
                run.assert_not_called()
            finally:
                open_review.PROJECT_ROOT = previous

    def test_open_review_rebuilds_when_legacy_article_page_exists(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            dist = root / "web" / "dist"
            (dist / "assets").mkdir(parents=True)
            (dist / "index.html").touch()
            (dist / "review.html").touch()
            (dist / "read.html").touch()
            for number in range(1, 4):
                (dist / "assets" / ("openalex-step-%d.png" % number)).touch()
            previous = open_review.PROJECT_ROOT
            open_review.PROJECT_ROOT = root
            try:
                with patch.object(open_review.subprocess, "run", return_value=Mock(returncode=0)) as run:
                    open_review.ensure_dist()
                run.assert_called_once()
            finally:
                open_review.PROJECT_ROOT = previous


if __name__ == "__main__":
    unittest.main()
