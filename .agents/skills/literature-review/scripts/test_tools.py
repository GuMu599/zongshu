import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from docx import Document
from pypdf import PdfWriter

import extract_papers
import caj_converter
import download_open_access
import prepare_review
import search_openalex


class PaperExtractionTests(unittest.TestCase):
    def test_extracts_supported_files_and_keeps_output_out_of_source_set(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "library"
            nested = source / "nested"
            nested.mkdir(parents=True)
            (nested / "study.TXT").write_text("A supported finding.", encoding="utf-8")
            (nested / "empty.md").write_text("  ", encoding="utf-8")
            output = source / "review_workspace"

            result = extract_papers.extract_folder(source, output)

            self.assertEqual(result["paper_count"], 1)
            self.assertEqual(result["failure_count"], 1)
            self.assertEqual(result["papers"][0]["relative_path"], "nested/study.TXT")
            extracted = output / result["papers"][0]["text_file"]
            text = extracted.read_text(encoding="utf-8")
            self.assertIn(result["papers"][0]["source_id"], text)
            self.assertIn("A supported finding.", text)
            self.assertFalse((nested / "study.TXT").read_text(encoding="utf-8").startswith("# "))
            self.assertEqual(json.loads((output / "manifest.json").read_text(encoding="utf-8"))["failure_count"], 1)

    def test_reports_scanned_pdf_without_claiming_it_was_read(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "library"
            source.mkdir()
            writer = PdfWriter()
            writer.add_blank_page(width=72, height=72)
            with (source / "scan.pdf").open("wb") as stream:
                writer.write(stream)

            result = extract_papers.extract_folder(source, root / "output")

            self.assertEqual(result["paper_count"], 0)
            self.assertEqual(result["failures"][0]["relative_path"], "scan.pdf")
            self.assertIn("OCR", result["failures"][0]["error"])

    def test_extracts_pdf_compatible_caj_file(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "library"
            source.mkdir()
            writer = PdfWriter()
            writer.add_blank_page(width=72, height=72)
            with (source / "article.caj").open("wb") as stream:
                writer.write(stream)

            page = Mock(extract_text=Mock(return_value="CAJ full text"))
            reader = Mock(is_encrypted=False, pages=[page])
            with patch("extract_papers.PdfReader", return_value=reader):
                result = extract_papers.extract_folder(source, root / "output")

            self.assertEqual(result["paper_count"], 1)
            self.assertEqual(result["failure_count"], 0)
            extracted = root / "output" / result["papers"][0]["text_file"]
            self.assertIn("CAJ full text", extracted.read_text(encoding="utf-8"))
            converted = root / "output" / result["papers"][0]["converted_pdf"]
            self.assertTrue(converted.read_bytes().startswith(b"%PDF-"))

    def test_converts_non_pdf_caj_variant_and_extracts_full_text(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "library"
            source.mkdir()
            (source / "article.caj").write_bytes(b"KDH 2.00")

            def convert(source_path, output_path, session=None):
                output_path.parent.mkdir(parents=True, exist_ok=True)
                output_path.write_bytes(b"%PDF-1.7 converted")

            reader = Mock(is_encrypted=False, pages=[Mock(extract_text=Mock(return_value="KDH full text"))])
            with patch("extract_papers.caj_converter.convert_to_pdf", side_effect=convert), \
                    patch("extract_papers.PdfReader", return_value=reader):
                result = extract_papers.extract_folder(source, root / "output")

            self.assertEqual(result["paper_count"], 1)
            self.assertEqual(result["failure_count"], 0)
            record = result["papers"][0]
            self.assertIn("KDH full text", (root / "output" / record["text_file"]).read_text(encoding="utf-8"))
            self.assertTrue((root / "output" / record["converted_pdf"]).is_file())

    def test_extracts_docx_paragraphs_and_table_cells(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "library"
            source.mkdir()
            document = Document()
            document.add_paragraph("A study finding.")
            row = document.add_table(rows=1, cols=2).rows[0]
            row.cells[0].text = "Outcome"
            row.cells[1].text = "Improved"
            document.save(source / "study.docx")

            result = extract_papers.extract_folder(source, root / "output")
            text = (root / "output" / result["papers"][0]["text_file"]).read_text(encoding="utf-8")

            self.assertEqual(result["paper_count"], 1)
            self.assertIn("A study finding.", text)
            self.assertIn("Outcome | Improved", text)


class OpenAlexSearchTests(unittest.TestCase):
    def test_reconstructs_abstract_and_preserves_source_metadata(self):
        session = Mock()
        session.get.return_value = Mock(ok=True, json=lambda: {"results": [{
            "id": "https://openalex.org/W1",
            "doi": "https://doi.org/10.1000/example",
            "title": "Example paper",
            "publication_year": 2024,
            "authorships": [{"author": {"display_name": "A. Author"}}],
            "primary_location": {"source": {"display_name": "Example journal"}},
            "type": "article",
            "cited_by_count": 2,
            "abstract_inverted_index": {"evidence.": [1], "Useful": [0]},
            "open_access": {"is_oa": True},
            "best_oa_location": {"is_oa": True, "pdf_url": "https://papers.example.org/paper.pdf"},
            "locations": [],
        }]})

        result = search_openalex.search("example topic", 5, "test-key", session)

        self.assertEqual(result["returned_count"], 1)
        paper = result["papers"][0]
        self.assertEqual(paper["abstract"], "Useful evidence.")
        self.assertEqual(paper["id"], "https://openalex.org/W1")
        self.assertEqual(paper["authors"], ["A. Author"])
        self.assertEqual(paper["oa_pdf_urls"], ["https://papers.example.org/paper.pdf"])
        self.assertTrue(paper["is_open_access"])
        self.assertEqual(session.get.call_args.kwargs["params"]["api_key"], "test-key")
        self.assertEqual(session.get.call_args.kwargs["allow_redirects"], False)

    def test_rejects_http_errors_without_returning_api_response_body(self):
        session = Mock()
        session.get.return_value = Mock(ok=False, status_code=429, text="private response")

        with self.assertRaisesRegex(RuntimeError, "HTTP 429.*OPENALEX_API_KEY") as error:
            search_openalex.search("example topic", 5, session=session)

        self.assertNotIn("private response", str(error.exception))


class OpenAccessDownloadTests(unittest.TestCase):
    def test_downloads_pdf_and_rejects_non_pdf_responses(self):
        with tempfile.TemporaryDirectory() as temporary:
            paper = {
                "id": "https://openalex.org/W123",
                "doi": "https://doi.org/10.1000/example",
                "title": "Example paper",
                "is_open_access": True,
                "oa_pdf_urls": ["https://papers.example.org/paper.pdf?token=secret"],
            }
            pdf_response = Mock(status_code=200, headers={"Content-Length": "14"},
                                iter_content=lambda chunk_size: [b"%PDF-1.7 body"])
            session = Mock()
            session.get.return_value = pdf_response

            with patch.object(download_open_access, "public_https_url", return_value=True):
                manifest = download_open_access.download_papers([paper], Path(temporary), session=session)

            record = manifest["papers"][0]
            self.assertEqual(record["status"], "downloaded")
            self.assertEqual(record["file"], "W123.pdf")
            self.assertNotIn("token=secret", record["source_url"])
            self.assertTrue((Path(temporary) / "W123.pdf").read_bytes().startswith(b"%PDF-"))

            bad_response = Mock(status_code=200, headers={},
                                iter_content=lambda chunk_size: [b"<html>not a PDF</html>"])
            session.get.return_value = bad_response
            bad_paper = {**paper, "id": "https://openalex.org/W456"}
            with patch.object(download_open_access, "public_https_url", return_value=True):
                failed = download_open_access.download_papers([bad_paper], Path(temporary), session=session)
            self.assertEqual(failed["papers"][0]["status"], "response_is_not_pdf")
            self.assertFalse((Path(temporary) / "W456.pdf").exists())

    def test_rejects_private_addresses_and_caps_download_count(self):
        self.assertFalse(download_open_access.public_https_url("http://example.org/paper.pdf"))
        self.assertFalse(download_open_access.public_https_url("https://127.0.0.1/paper.pdf"))
        papers = [{
            "id": "https://openalex.org/W%d" % number,
            "is_open_access": True,
            "oa_pdf_urls": ["https://papers.example.org/%d.pdf" % number],
        } for number in range(2)]
        with tempfile.TemporaryDirectory() as temporary:
            with patch.object(download_open_access, "public_https_url", return_value=True):
                response = Mock(status_code=503, headers={})
                manifest = download_open_access.download_papers(
                    papers, Path(temporary), limit=1, session=Mock(get=Mock(return_value=response))
                )
        self.assertEqual(manifest["attempted_count"], 1)
        self.assertEqual(manifest["papers"][0]["status"], "http_503")
        self.assertEqual(manifest["papers"][1]["status"], "download_limit_reached")

    def test_reuses_cached_pdf_without_spending_download_limit(self):
        with tempfile.TemporaryDirectory() as temporary:
            folder = Path(temporary)
            (folder / "W1.pdf").write_bytes(b"%PDF-1.7 cached")
            papers = [{
                "id": "https://openalex.org/W1", "is_open_access": True,
                "oa_pdf_urls": ["https://papers.example.org/1.pdf"],
            }, {
                "id": "https://openalex.org/W2", "is_open_access": True,
                "oa_pdf_urls": ["https://papers.example.org/2.pdf"],
            }]
            response = Mock(status_code=503, headers={})
            session = Mock(get=Mock(return_value=response))
            with patch.object(download_open_access, "public_https_url", return_value=True):
                manifest = download_open_access.download_papers(papers, folder, limit=1, session=session)

            self.assertEqual(manifest["papers"][0]["status"], "cached")
            self.assertEqual(manifest["papers"][1]["status"], "http_503")
            self.assertEqual(manifest["downloaded_count"], 1)
            self.assertEqual(manifest["attempted_count"], 1)
            session.get.assert_called_once()


class CajConverterTests(unittest.TestCase):
    def test_downloads_only_the_pinned_and_checksum_verified_converter(self):
        import hashlib
        import io
        import zipfile

        archive_buffer = io.BytesIO()
        with zipfile.ZipFile(archive_buffer, "w") as archive:
            archive.writestr("caj2pdf.exe", b"verified converter")
            archive.writestr("LICENSE", b"MIT license")
            archive.writestr("../outside.txt", b"must not be extracted")
        content = archive_buffer.getvalue()
        digest = hashlib.sha256(content).hexdigest()
        release = {"assets": [{"name": "pinned.zip", "url": "https://api.example/asset",
                               "digest": "sha256:" + digest}]}
        session = Mock()
        session.get.side_effect = [
            Mock(ok=True, json=Mock(return_value=release)),
            Mock(ok=True, content=content),
        ]

        with tempfile.TemporaryDirectory() as temporary, \
                patch.object(caj_converter, "PLATFORMS", {
                    ("Windows", "amd64"): ("pinned.zip", digest, "caj2pdf.exe", "zip")
                }), \
                patch.object(caj_converter, "TOOL_CACHE", Path(temporary) / "tools"), \
                patch.object(caj_converter.platform, "system", return_value="Windows"), \
                patch.object(caj_converter.platform, "machine", return_value="AMD64"):
            executable = caj_converter.ensure_converter(session)

            self.assertEqual(executable.read_bytes(), b"verified converter")
            self.assertEqual((executable.parent / "LICENSE").read_bytes(), b"MIT license")
            self.assertFalse((Path(temporary) / "outside.txt").exists())
            self.assertEqual(session.get.call_count, 2)

    def test_rejects_converter_archive_checksum_mismatch(self):
        with self.assertRaisesRegex(RuntimeError, "SHA-256 校验失败"):
            caj_converter._asset_archive(
                {"digest": "sha256:" + "0" * 64, "url": "https://api.example/asset"},
                "0" * 64,
                Mock(get=Mock(return_value=Mock(ok=True, content=b"not the expected archive"))),
            )


class ReviewPreparationTests(unittest.TestCase):
    def test_downloads_and_extracts_open_access_full_text_during_preparation(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            output = root / "review"
            search_result = {
                "source": "OpenAlex", "query": "focused query", "searched_at": "2026-01-01T00:00:00Z",
                "returned_count": 1, "papers": [{
                    "id": "https://openalex.org/W1", "doi": "https://doi.org/10.1000/example",
                    "title": "Open paper", "abstract": "Abstract.", "is_open_access": True,
                    "oa_pdf_urls": ["https://papers.example.org/open.pdf"],
                }],
            }

            def download(papers, folder, limit):
                folder.mkdir(parents=True, exist_ok=True)
                (folder / "W1.pdf").write_bytes(b"%PDF-1.7 test")
                return {"downloaded_count": 1, "attempted_count": 1, "download_limit": limit,
                        "papers": [{"id": "https://openalex.org/W1", "doi": papers[0]["doi"],
                                    "title": papers[0]["title"], "status": "downloaded",
                                    "file": "W1.pdf", "source_url": "https://papers.example.org/open.pdf",
                                    "bytes": 13}]}

            with patch.object(prepare_review.search_openalex, "search", return_value=search_result), \
                    patch.object(prepare_review.download_open_access, "download_papers", side_effect=download), \
                    patch.object(prepare_review.extract_papers, "read_paper", return_value="Downloaded full text"):
                package = prepare_review.prepare_review(
                    "Review an open paper", None, output, ["focused query"]
                )

            online = json.loads((output / "online_papers.json").read_text(encoding="utf-8"))[0]
            self.assertEqual(online["full_text_download"], "downloaded")
            self.assertEqual(online["full_text_characters"], len("Downloaded full text"))
            self.assertTrue((output / online["downloaded_pdf"]).is_file())
            self.assertTrue((output / online["full_text_file"]).is_file())
            self.assertEqual(package["downloaded_fulltext_count"], 1)
            self.assertEqual(package["downloaded_fulltext_failure_count"], 0)

    def test_prepares_local_and_deduplicated_online_sources_from_one_request(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            papers = root / "papers"
            papers.mkdir()
            (papers / "local.md").write_text("A local finding.", encoding="utf-8")
            output = root / "review"
            results = [
                {"source": "OpenAlex", "query": query, "searched_at": "2026-01-01T00:00:00Z",
                 "returned_count": 1, "papers": [{"id": "https://openalex.org/W1",
                 "doi": "https://doi.org/10.1000/example", "title": "Online paper", "abstract": "Evidence."}]}
                for query in ("gut microbiome", "depression")
            ]

            with patch.object(prepare_review.search_openalex, "search", side_effect=results) as search:
                package = prepare_review.prepare_review(
                    "Review gut microbiome and depression", papers, output,
                    ["gut microbiome", "depression"], api_key="test-key",
                )

            self.assertEqual(search.call_count, 2)
            self.assertEqual(package["local_paper_count"], 1)
            self.assertEqual(package["online_unique_paper_count"], 1)
            online = json.loads((output / "online_papers.json").read_text(encoding="utf-8"))
            self.assertEqual(online[0]["matched_queries"], ["gut microbiome", "depression"])
            manifest = json.loads((output / "manifest.json").read_text(encoding="utf-8"))
            self.assertTrue((output / manifest["papers"][0]["text_file"]).is_file())
            self.assertTrue((output / "search_log.json").is_file())
            self.assertTrue((output / "review_input.json").is_file())

    def test_refuses_to_write_review_materials_into_the_input_folder(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            papers = root / "papers"
            papers.mkdir()
            (papers / "local.md").write_text("A local finding.", encoding="utf-8")

            with self.assertRaisesRegex(ValueError, "outside the input paper folder"):
                prepare_review.prepare_review("Review this topic", papers, papers / "review")

    def test_uses_the_configured_folder_or_conventional_project_folder(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            papers = root / "papers"
            papers.mkdir()
            with patch.dict("os.environ", {}, clear=True), patch("pathlib.Path.cwd", return_value=root):
                self.assertEqual(prepare_review.resolve_papers_folder(None), papers.resolve())
                with patch.dict("os.environ", {"LITERATURE_REVIEW_PAPERS": str(papers)}):
                    self.assertEqual(prepare_review.resolve_papers_folder(None), papers.resolve())

    def test_allows_online_only_review_when_no_local_folder_is_configured(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            output = root / "review"
            result = {
                "source": "OpenAlex", "query": "focused query", "searched_at": "2026-01-01T00:00:00Z",
                "returned_count": 1, "papers": [{"id": "https://openalex.org/W1",
                "doi": "https://doi.org/10.1000/example", "title": "Online paper", "abstract": "Evidence."}],
            }

            with patch("pathlib.Path.cwd", return_value=root), patch.dict("os.environ", {}, clear=True), \
                    patch.object(prepare_review.search_openalex, "search", return_value=result):
                package = prepare_review.prepare_review(
                    "Review this topic", None, output, ["focused query"]
                )

            self.assertEqual(package["local_paper_count"], 0)
            self.assertIsNone(package["local_manifest"])
            self.assertIsNone(package["local_manifest_path"])
            self.assertEqual(package["online_unique_paper_count"], 1)
            self.assertFalse((output / "manifest.json").exists())
            self.assertTrue((output / "online_papers.json").is_file())

    def test_deduplicates_search_queries_before_requesting_openalex(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            papers = root / "papers"
            papers.mkdir()
            (papers / "local.md").write_text("A local finding.", encoding="utf-8")
            result = {
                "source": "OpenAlex", "query": "focused query", "searched_at": "2026-01-01T00:00:00Z",
                "returned_count": 0, "papers": [],
            }

            with patch.object(prepare_review.search_openalex, "search", return_value=result) as search:
                prepare_review.prepare_review(
                    "Review this topic", papers, root / "review",
                    [" focused   query ", "FOCUSED QUERY"],
                )

            self.assertEqual(search.call_count, 1)

    def test_resolves_no_local_folder_when_project_has_no_papers_directory(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            with patch("pathlib.Path.cwd", return_value=root), patch.dict("os.environ", {}, clear=True):
                self.assertIsNone(prepare_review.resolve_papers_folder(None))

    def test_records_a_failed_query_and_uses_successful_query_results(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            papers = root / "papers"
            papers.mkdir()
            (papers / "local.md").write_text("A local finding.", encoding="utf-8")
            successful_result = {
                "source": "OpenAlex", "query": "second query", "searched_at": "2026-01-01T00:00:00Z",
                "returned_count": 1, "papers": [{"id": "https://openalex.org/W1",
                "doi": "https://doi.org/10.1000/example", "title": "Online paper", "abstract": "Evidence."}],
            }

            with patch.object(prepare_review.search_openalex, "search",
                              side_effect=[RuntimeError("HTTP 429"), successful_result]):
                package = prepare_review.prepare_review(
                    "Review this topic", papers, root / "review", ["first query", "second query"]
                )

            log = json.loads((root / "review" / "search_log.json").read_text(encoding="utf-8"))
            self.assertEqual(package["online_unique_paper_count"], 1)
            self.assertEqual(log[0]["status"], "failed")
            self.assertEqual(log[1]["status"], "completed")


if __name__ == "__main__":
    unittest.main()
