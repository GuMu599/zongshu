#!/usr/bin/env python3
"""Download openly accessible PDFs discovered through OpenAlex."""

from __future__ import annotations

import hashlib
import ipaddress
import json
import os
import socket
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

import requests


MAX_PAPER_BYTES = 25 * 1024 * 1024
MAX_REDIRECTS = 5
USER_AGENT = "ZongshuLiteratureReview/1.0 (OpenAlex OA full-text retrieval)"


def public_https_url(value: str) -> bool:
    try:
        parsed = urlsplit(value)
        if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
            return False
        host = parsed.hostname.rstrip(".").lower()
        if host == "localhost" or host.endswith((".localhost", ".local", ".internal")):
            return False
        try:
            addresses = [ipaddress.ip_address(host)]
        except ValueError:
            addresses = [
                ipaddress.ip_address(result[4][0])
                for result in socket.getaddrinfo(host, None, type=socket.SOCK_STREAM)
            ]
        return bool(addresses) and all(address.is_global for address in addresses)
    except (OSError, ValueError):
        return False


def safe_source_url(value: str) -> str:
    parsed = urlsplit(value)
    return urlunsplit((parsed.scheme, parsed.netloc, parsed.path, "", ""))


def work_filename(paper: dict) -> str:
    work_id = str(paper.get("id") or "")
    if work_id.startswith("https://openalex.org/"):
        work_id = work_id.rsplit("/", 1)[-1]
    if work_id and all(character.isalnum() or character in "-_" for character in work_id):
        return work_id + ".pdf"
    doi = str(paper.get("doi") or paper.get("title") or "unknown")
    return hashlib.sha256(doi.encode("utf-8")).hexdigest()[:20] + ".pdf"


def is_cached_pdf(path: Path) -> bool:
    if not path.is_file() or path.is_symlink() or path.stat().st_size > MAX_PAPER_BYTES:
        return False
    with path.open("rb") as cached:
        return b"%PDF-" in cached.read(1024)


def download_one(url: str, destination: Path, session) -> tuple[bool, str]:
    current_url = url
    headers = {"User-Agent": USER_AGENT, "Accept": "application/pdf,application/octet-stream;q=0.9,*/*;q=0.1"}
    temporary_path = None
    try:
        for redirect_number in range(MAX_REDIRECTS + 1):
            if not public_https_url(current_url):
                return False, "blocked_or_invalid_url"
            response = session.get(current_url, headers=headers, stream=True,
                                   timeout=(10, 60), allow_redirects=False)
            if response.status_code in (301, 302, 303, 307, 308):
                location = response.headers.get("Location")
                response.close()
                if not location or redirect_number == MAX_REDIRECTS:
                    return False, "redirect_limit_or_missing_location"
                current_url = requests.compat.urljoin(current_url, location)
                continue
            if response.status_code != 200:
                response.close()
                return False, "http_%d" % response.status_code

            content_length = response.headers.get("Content-Length")
            if content_length:
                try:
                    if int(content_length) > MAX_PAPER_BYTES:
                        response.close()
                        return False, "file_too_large"
                except ValueError:
                    pass

            destination.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(dir=destination.parent, suffix=".part", delete=False) as temporary:
                temporary_path = Path(temporary.name)
                first_chunk = b""
                total_bytes = 0
                for chunk in response.iter_content(chunk_size=64 * 1024):
                    if not chunk:
                        continue
                    if not first_chunk:
                        first_chunk = chunk[:1024]
                    total_bytes += len(chunk)
                    if total_bytes > MAX_PAPER_BYTES:
                        response.close()
                        return False, "file_too_large"
                    temporary.write(chunk)
            response.close()
            if b"%PDF-" not in first_chunk:
                return False, "response_is_not_pdf"
            os.replace(temporary_path, destination)
            temporary_path = None
            return True, "downloaded"
        return False, "redirect_limit"
    except requests.RequestException:
        return False, "network_error"
    except OSError:
        return False, "local_write_error"
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)


def download_papers(papers: list[dict], output_folder: Path, limit: int = 20,
                    session=None) -> dict:
    if not 0 <= limit <= 100:
        raise ValueError("download limit must be between 0 and 100")
    session = session or requests.Session()
    output_folder.mkdir(parents=True, exist_ok=True)
    records = []
    attempted = 0

    for paper in papers:
        urls = paper.get("oa_pdf_urls") or []
        record = {
            "id": paper.get("id", ""),
            "doi": paper.get("doi", ""),
            "title": paper.get("title", ""),
            "status": "no_open_access_pdf",
            "file": None,
            "source_url": None,
        }
        if not paper.get("is_open_access") or not urls:
            records.append(record)
            continue
        if attempted >= limit:
            existing = output_folder / work_filename(paper)
            if is_cached_pdf(existing):
                record.update({"status": "cached", "file": existing.name,
                               "bytes": existing.stat().st_size})
                records.append(record)
                continue
            record["status"] = "download_limit_reached"
            records.append(record)
            continue

        file_path = output_folder / work_filename(paper)
        if is_cached_pdf(file_path):
            record.update({"status": "cached", "file": file_path.name,
                           "bytes": file_path.stat().st_size})
            records.append(record)
            continue
        attempted += 1
        failures = []
        for url in urls:
            success, status = download_one(url, file_path, session)
            if success:
                record.update({
                    "status": "downloaded",
                    "file": file_path.name,
                    "source_url": safe_source_url(url),
                    "bytes": file_path.stat().st_size,
                })
                break
            failures.append(status)
        else:
            record["status"] = failures[-1] if failures else "no_open_access_pdf"
        records.append(record)

    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "download_limit": limit,
        "attempted_count": attempted,
        "downloaded_count": sum(record["status"] in ("downloaded", "cached") for record in records),
        "papers": records,
    }


def write_manifest(manifest: dict, path: Path) -> None:
    path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
