import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from docx import Document
from pypdf import PdfWriter

import extract_papers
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

    def test_reports_non_pdf_caj_variant_as_unsupported(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "library"
            source.mkdir()
            (source / "article.caj").write_bytes(b"KDH 2.00")

            result = extract_papers.extract_folder(source, root / "output")

            self.assertEqual(result["paper_count"], 0)
            self.assertEqual(result["failure_count"], 1)
            self.assertIn("unsupported CAJ variant", result["failures"][0]["error"])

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
        }]})

        result = search_openalex.search("example topic", 5, "test-key", session)

        self.assertEqual(result["returned_count"], 1)
        paper = result["papers"][0]
        self.assertEqual(paper["abstract"], "Useful evidence.")
        self.assertEqual(paper["id"], "https://openalex.org/W1")
        self.assertEqual(paper["authors"], ["A. Author"])
        self.assertEqual(session.get.call_args.kwargs["params"]["api_key"], "test-key")
        self.assertEqual(session.get.call_args.kwargs["allow_redirects"], False)

    def test_rejects_http_errors_without_returning_api_response_body(self):
        session = Mock()
        session.get.return_value = Mock(ok=False, status_code=429, text="private response")

        with self.assertRaisesRegex(RuntimeError, "HTTP 429.*OPENALEX_API_KEY") as error:
            search_openalex.search("example topic", 5, session=session)

        self.assertNotIn("private response", str(error.exception))


class ReviewPreparationTests(unittest.TestCase):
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
