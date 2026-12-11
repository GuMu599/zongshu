#!/usr/bin/env python3
"""Extract searchable text from a local folder of papers."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

from docx import Document
from pypdf import PdfReader

import caj_converter


SUPPORTED_EXTENSIONS = {".pdf", ".caj", ".docx", ".txt", ".md"}


def configure_utf8_output() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")


def read_paper(path: Path, converted_pdf: Path | None = None) -> str:
    suffix = path.suffix.lower()
    reader_path = path
    if suffix == ".caj":
        with path.open("rb") as source:
            header = source.read(1024)
        if converted_pdf is None:
            raise ValueError("CAJ conversion requires a task output folder")
        if b"%PDF-" in header:
            converted_pdf.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, converted_pdf)
        else:
            caj_converter.convert_to_pdf(path, converted_pdf)
        reader_path = converted_pdf

    if suffix in {".pdf", ".caj"}:
        reader = PdfReader(str(reader_path))
        if reader.is_encrypted:
            raise ValueError("PDF is encrypted")
        pages = [page.extract_text() or "" for page in reader.pages]
        text = "\n\n".join("[Page %d]\n%s" % (index, value.strip())
                             for index, value in enumerate(pages, 1) if value.strip())
    elif path.suffix.lower() == ".docx":
        document = Document(str(path))
        blocks = [paragraph.text.strip() for paragraph in document.paragraphs if paragraph.text.strip()]
        for table in document.tables:
            blocks.extend(" | ".join(cell.text.strip() for cell in row.cells).strip(" |")
                          for row in table.rows)
        text = "\n\n".join(block for block in blocks if block)
    else:
        text = path.read_text(encoding="utf-8-sig")

    if not text.strip():
        raise ValueError("no searchable text found; scanned PDFs need OCR first")
    return text.strip()


def source_id(relative_path: str) -> str:
    digest = hashlib.sha256(relative_path.encode("utf-8")).hexdigest()[:10].upper()
    return "LOCAL-" + digest


def default_output(folder: Path) -> Path:
    slug = re.sub(r"[^\w-]+", "-", folder.name.lower(), flags=re.UNICODE).strip("-")[:32]
    timestamp = datetime.now().astimezone().strftime("%Y%m%d-%H%M%S-%f")
    return Path("review_workspace") / ("paper-library-" + timestamp + ("-" + slug if slug else ""))


def extract_folder(folder: Path, output: Path) -> dict:
    source_root = folder.resolve(strict=True)
    output_root = output.resolve()
    if not source_root.is_dir():
        raise ValueError("input path must be a directory")

    papers_dir = output_root / "papers"
    papers_dir.mkdir(parents=True, exist_ok=True)
    records = []
    failures = []

    for path in sorted(source_root.rglob("*")):
        if not path.is_file() or path.is_symlink() or path.suffix.lower() not in SUPPORTED_EXTENSIONS:
            continue
        try:
            path.resolve().relative_to(output_root)
            continue
        except ValueError:
            pass

        relative_path = path.relative_to(source_root).as_posix()
        paper_key = source_id(relative_path)
        converted_pdf = None
        if path.suffix.lower() == ".caj":
            converted_pdf = output_root / "converted_caj" / (paper_key + ".pdf")
        try:
            text = read_paper(path, converted_pdf)
            content_hash = hashlib.sha256(path.read_bytes()).hexdigest()
            extracted_path = papers_dir / (paper_key + ".md")
            extracted_path.write_text(
                "# %s\n\n- Source ID: `%s`\n- Source file: `%s`\n- SHA-256: `%s`\n\n%s\n"
                % (path.stem, paper_key, relative_path, content_hash, text),
                encoding="utf-8",
            )
            record = {
                "source_id": paper_key,
                "relative_path": relative_path,
                "title": path.stem,
                "sha256": content_hash,
                "text_file": extracted_path.relative_to(output_root).as_posix(),
                "characters": len(text),
            }
            if converted_pdf is not None and converted_pdf.is_file():
                record["converted_pdf"] = converted_pdf.relative_to(output_root).as_posix()
            records.append(record)
        except Exception as exc:
            failure = {"relative_path": relative_path, "error": str(exc)}
            if converted_pdf is not None and converted_pdf.is_file():
                failure["converted_pdf"] = converted_pdf.relative_to(output_root).as_posix()
            failures.append(failure)

    manifest = {
        "input_folder": source_root.name,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "supported_extensions": sorted(SUPPORTED_EXTENSIONS),
        "paper_count": len(records),
        "failure_count": len(failures),
        "papers": records,
        "failures": failures,
    }
    output_root.mkdir(parents=True, exist_ok=True)
    (output_root / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return manifest


def main(argv: list[str] | None = None) -> int:
    configure_utf8_output()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="folder containing papers, scanned recursively")
    parser.add_argument("--output", type=Path,
                        help="output folder, default: a unique folder under ./review_workspace")
    args = parser.parse_args(argv)
    output = args.output or default_output(args.folder)
    try:
        manifest = extract_folder(args.folder, output)
    except (OSError, ValueError) as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2
    print(json.dumps({
        "output_folder": str(output.resolve()),
        "paper_count": manifest["paper_count"],
        "failure_count": manifest["failure_count"],
        "manifest": str((output.resolve() / "manifest.json")),
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
