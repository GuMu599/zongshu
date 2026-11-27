import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

from docx import Document
from pypdf import PdfWriter

import extract_papers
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

        with self.assertRaisesRegex(RuntimeError, "HTTP 429") as error:
            search_openalex.search("example topic", 5, session=session)

        self.assertNotIn("private response", str(error.exception))


if __name__ == "__main__":
    unittest.main()
