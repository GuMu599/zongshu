#!/usr/bin/env python3
"""Search OpenAlex works and return source-linked metadata and abstracts as JSON."""

from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone

import requests


API_URL = "https://api.openalex.org/works"
SELECT = ",".join((
    "id", "doi", "title", "publication_year", "authorships", "primary_location",
    "type", "cited_by_count", "abstract_inverted_index", "open_access",
    "best_oa_location", "locations",
))


def configure_utf8_output() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")


def abstract_text(inverted_index: dict | None) -> str:
    if not isinstance(inverted_index, dict):
        return ""
    words = {}
    for word, positions in inverted_index.items():
        if isinstance(positions, list):
            for position in positions:
                if isinstance(position, int) and 0 <= position < 100_000:
                    words[position] = word
    return " ".join(words[index] for index in sorted(words))


def search(query: str, limit: int, api_key: str = "", session=None) -> dict:
    session = session or requests.Session()
    params = {
        "search": query,
        "per-page": min(limit, 100),
        "sort": "relevance_score:desc",
        "select": SELECT,
    }
    if api_key:
        params["api_key"] = api_key
    try:
        response = session.get(API_URL, params=params, timeout=(15, 45), allow_redirects=False)
    except requests.RequestException:
        raise RuntimeError("OpenAlex request failed due to a network error") from None
    if not response.ok:
        if response.status_code == 429:
            raise RuntimeError(
                "OpenAlex request failed (HTTP 429); set OPENALEX_API_KEY or try again later"
            )
        raise RuntimeError("OpenAlex request failed (HTTP %d)" % response.status_code)
    payload = response.json()
    papers = []
    for work in payload.get("results", [])[:limit]:
        authorships = work.get("authorships") or []
        authors = [
            (item.get("author") or {}).get("display_name", "")
            for item in authorships
            if isinstance(item, dict)
        ]
        location = work.get("primary_location") or {}
        source = location.get("source") or {}
        oa_locations = [work.get("best_oa_location")]
        oa_locations.extend(work.get("locations") or [])
        pdf_urls = []
        for oa_location in oa_locations:
            if not isinstance(oa_location, dict) or not oa_location.get("is_oa"):
                continue
            pdf_url = oa_location.get("pdf_url")
            if isinstance(pdf_url, str) and pdf_url.startswith("https://") and pdf_url not in pdf_urls:
                pdf_urls.append(pdf_url)
        open_access = work.get("open_access") or {}
        papers.append({
            "id": work.get("id", ""),
            "doi": work.get("doi", ""),
            "title": work.get("title", ""),
            "year": work.get("publication_year"),
            "authors": [author for author in authors if author],
            "venue": source.get("display_name", ""),
            "type": work.get("type", ""),
            "cited_by_count": work.get("cited_by_count"),
            "abstract": abstract_text(work.get("abstract_inverted_index")),
            "is_open_access": bool(open_access.get("is_oa")),
            "oa_pdf_urls": pdf_urls,
        })
    return {
        "source": "OpenAlex",
        "query": query,
        "searched_at": datetime.now(timezone.utc).isoformat(),
        "returned_count": len(papers),
        "papers": papers,
    }


def main(argv: list[str] | None = None) -> int:
    configure_utf8_output()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--query", required=True, help="search terms, preserving the research question")
    parser.add_argument("--max-results", type=int, default=20, help="number of results, from 1 to 100")
    args = parser.parse_args(argv)
    query = args.query.strip()
    if not query or len(query) > 500:
        parser.error("--query must contain 1 to 500 characters")
    if not 1 <= args.max_results <= 100:
        parser.error("--max-results must be between 1 and 100")
    try:
        result = search(query, args.max_results, os.environ.get("OPENALEX_API_KEY", "").strip())
    except (requests.RequestException, RuntimeError, ValueError) as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
