#!/usr/bin/env python3
"""Prepare local papers and OpenAlex results for one Agent-authored review."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import extract_papers
import requests
import search_openalex


def configure_utf8_output() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")


def default_output(request: str) -> Path:
    slug = re.sub(r"[^\w-]+", "-", request.lower(), flags=re.UNICODE).strip("-")[:32]
    timestamp = datetime.now().astimezone().strftime("%Y%m%d-%H%M%S-%f")
    return Path("review_workspace") / (timestamp + ("-" + slug if slug else ""))


def resolve_papers_folder(explicit: Path | None) -> Path | None:
    configured = explicit or (Path(os.environ["LITERATURE_REVIEW_PAPERS"])
                              if os.environ.get("LITERATURE_REVIEW_PAPERS") else None)
    if configured is not None:
        resolved = configured.resolve()
        if not resolved.is_dir():
            raise ValueError("the specified paper folder does not exist or is not a directory")
        return resolved

    conventional = Path.cwd() / "papers"
    return conventional.resolve() if conventional.is_dir() else None


def _doi_key(paper: dict) -> str:
    doi = str(paper.get("doi") or "").strip().lower()
    doi = re.sub(r"^https?://(dx\.)?doi\.org/", "", doi).rstrip("./")
    return "doi:" + doi if doi else "id:" + str(paper.get("id") or "").lower()


def prepare_review(
    request: str,
    papers_folder: Path | None,
    output_folder: Path,
    queries: list[str] | None = None,
    max_results: int = 20,
    api_key: str = "",
) -> dict:
    request = request.strip()
    if not request or len(request) > 5000:
        raise ValueError("request must contain 1 to 5000 characters")
    if not 1 <= max_results <= 100:
        raise ValueError("max_results must be between 1 and 100")

    source_root = resolve_papers_folder(papers_folder)
    output_root = output_folder.resolve()
    manifest = None
    if source_root is not None:
        try:
            output_root.relative_to(source_root)
        except ValueError:
            pass
        else:
            raise ValueError("output folder must be outside the input paper folder")
        manifest = extract_papers.extract_folder(source_root, output_root)

    search_queries = []
    seen_queries = set()
    for raw_query in queries or []:
        query = " ".join(raw_query.split())
        query_key = query.casefold()
        if query and query_key not in seen_queries:
            search_queries.append(query)
            seen_queries.add(query_key)
    if not search_queries:
        if len(request) > 500:
            raise ValueError("provide a focused --query when the complete request exceeds 500 characters")
        search_queries = [request]
    if len(search_queries) > 6 or any(len(query) > 500 for query in search_queries):
        raise ValueError("provide at most 6 search queries, each no longer than 500 characters")

    search_log = []
    online_papers = {}
    for query in search_queries:
        try:
            result = search_openalex.search(query, max_results, api_key)
        except (requests.RequestException, RuntimeError, ValueError) as exc:
            search_log.append({"query": query, "status": "failed", "error": str(exc)})
            continue
        search_log.append({
            "query": query,
            "status": "completed",
            "searched_at": result["searched_at"],
            "returned_count": result["returned_count"],
        })
        for paper in result["papers"]:
            key = _doi_key(paper)
            existing = online_papers.get(key)
            if existing:
                existing["matched_queries"].append(query)
            else:
                online_papers[key] = {**paper, "matched_queries": [query]}

    local_paper_count = manifest["paper_count"] if manifest else 0
    local_failure_count = manifest["failure_count"] if manifest else 0
    package = {
        "request": request,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "paper_folder": source_root.name if source_root else None,
        "local_manifest": "manifest.json" if manifest else None,
        "local_paper_count": local_paper_count,
        "local_failure_count": local_failure_count,
        "search_queries": search_log,
        "online_unique_paper_count": len(online_papers),
        "online_papers_file": "online_papers.json",
    }
    output_root.mkdir(parents=True, exist_ok=True)
    (output_root / "online_papers.json").write_text(
        json.dumps(list(online_papers.values()), ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    (output_root / "search_log.json").write_text(
        json.dumps(search_log, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (output_root / "review_input.json").write_text(
        json.dumps(package, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    package["output_folder"] = str(output_root)
    package["local_manifest_path"] = str(output_root / "manifest.json") if manifest else None
    package["online_papers_path"] = str(output_root / "online_papers.json")
    package["search_log_path"] = str(output_root / "search_log.json")
    return package


def main(argv: list[str] | None = None) -> int:
    configure_utf8_output()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--request", required=True, help="the user's complete research request")
    parser.add_argument("--papers", type=Path, help="local papers folder; defaults to env or ./papers")
    parser.add_argument("--output", type=Path, help="output folder; defaults to a unique review_workspace path")
    parser.add_argument("--query", action="append", help="focused OpenAlex query; repeat up to 6 times")
    parser.add_argument("--max-results", type=int, default=20,
                        help="results per query, from 1 to 100")
    args = parser.parse_args(argv)
    try:
        result = prepare_review(
            args.request,
            args.papers,
            args.output or default_output(args.request),
            args.query,
            args.max_results,
            os.environ.get("OPENALEX_API_KEY", "").strip(),
        )
    except (OSError, ValueError, RuntimeError) as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
