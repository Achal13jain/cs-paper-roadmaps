#!/usr/bin/env python3
"""Check paper links in papers.yml."""

from __future__ import annotations

import argparse
import subprocess
import sys
import threading
import time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Iterable
from urllib.parse import urlsplit

import requests
import yaml


ROOT = Path(__file__).resolve().parents[1]
PAPERS_FILE = ROOT / "papers.yml"
TIMEOUT_SECONDS = 10
MAX_RETRIES = 2
DEFAULT_WORKERS = 8
HEADERS = {"User-Agent": "Mozilla/5.0"}
RETRY_STATUSES = {429, 502, 503, 504}
_HOST_LOCKS: dict[str, threading.Lock] = defaultdict(threading.Lock)
_LOCKS_GUARD = threading.Lock()


def _lock_for(url: str) -> threading.Lock:
    host = urlsplit(url).netloc.lower()
    with _LOCKS_GUARD:
        return _HOST_LOCKS[host]

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


LinkEntry = tuple[str, str, str, str, str]


def load_papers_file() -> dict:
    with PAPERS_FILE.open("r", encoding="utf-8") as handle:
        return yaml.safe_load(handle)


def load_base_papers(base_ref: str) -> dict | None:
    result = subprocess.run(
        ["git", "show", f"{base_ref}:papers.yml"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if result.returncode != 0:
        return None
    return yaml.safe_load(result.stdout)


def flatten_links(data: dict) -> dict[tuple[str, int], LinkEntry]:
    links: dict[tuple[str, int], LinkEntry] = {}
    for roadmap in data.get("roadmaps", []):
        roadmap_id = roadmap.get("id", "")
        roadmap_title = roadmap.get("title", roadmap.get("id", "Unknown roadmap"))
        for paper in roadmap.get("papers", []):
            paper_id = paper.get("id")
            if not isinstance(paper_id, int):
                continue
            links[(roadmap_id, paper_id)] = (
                roadmap_id,
                str(paper_id),
                roadmap_title,
                paper.get("title", "Untitled paper"),
                paper.get("link", ""),
            )
    return links


def iter_links(skip_arxiv: bool) -> Iterable[LinkEntry]:
    links = flatten_links(load_papers_file()).values()
    for entry in links:
        url = entry[4]
        if skip_arxiv and url.startswith("https://arxiv.org"):
            continue
        yield entry


def iter_changed_links(base_ref: str, skip_arxiv: bool) -> Iterable[LinkEntry]:
    current_links = flatten_links(load_papers_file())
    base_data = load_base_papers(base_ref)
    if base_data is None:
        print(f"ℹ️ No baseline papers.yml found at {base_ref}; skipping changed-only link check.")
        return []

    base_links = flatten_links(base_data)
    changed = []
    for key, entry in current_links.items():
        url = entry[4]
        base_entry = base_links.get(key)
        base_url = base_entry[4] if base_entry else None
        if url != base_url:
            if skip_arxiv and url.startswith("https://arxiv.org"):
                continue
            changed.append(entry)
    return changed


def check_url(url: str) -> tuple[bool, str]:
    if not url:
        return False, "missing URL"

    attempts = MAX_RETRIES + 1
    last_error = ""
    host_lock = _lock_for(url)
    for attempt in range(1, attempts + 1):
        response = None
        try:
            with host_lock:
                response = requests.get(
                    url,
                    headers=HEADERS,
                    timeout=TIMEOUT_SECONDS,
                    allow_redirects=True,
                    stream=True,
                )
                status_code = response.status_code
                response.close()
            if 200 <= status_code < 300:
                return True, f"HTTP {status_code}"
            last_error = f"HTTP {status_code}"
            if status_code in RETRY_STATUSES and attempt < attempts:
                time.sleep(2 * attempt)
                continue
            return False, last_error
        except (requests.Timeout, requests.ConnectionError, requests.exceptions.ChunkedEncodingError) as exc:
            last_error = exc.__class__.__name__
            if attempt < attempts:
                time.sleep(2 * attempt)
                continue
            return False, last_error
        except requests.RequestException as exc:
            return False, exc.__class__.__name__
        finally:
            if response is not None:
                response.close()
    return False, last_error or "unknown error"


def main() -> int:
    parser = argparse.ArgumentParser(description="Check paper links in papers.yml")
    parser.add_argument("--skip-arxiv", action="store_true", help="Skip https://arxiv.org links")
    parser.add_argument("--changed-only", action="store_true", help="Check only links added or changed versus base")
    parser.add_argument("--base-ref", default="origin/main", help="Git ref to compare against for --changed-only")
    parser.add_argument(
        "--workers",
        type=int,
        default=DEFAULT_WORKERS,
        help=f"Concurrent requests (default: {DEFAULT_WORKERS})",
    )
    args = parser.parse_args()

    if args.changed_only:
        links = list(iter_changed_links(args.base_ref, args.skip_arxiv))
    else:
        links = list(iter_links(args.skip_arxiv))

    if args.changed_only and not links:
        print("✅ No new or changed links to check.")
        return 0

    ok_count = 0
    results = []
    with ThreadPoolExecutor(max_workers=max(1, args.workers)) as executor:
        pending = {executor.submit(check_url, entry[4]): entry for entry in links}
        for future in as_completed(pending):
            entry = pending[future]
            results.append((entry, *future.result()))

    for entry, ok, detail in sorted(results, key=lambda result: (result[0][0], int(result[0][1]))):
        _roadmap_id, _paper_id, roadmap_title, paper_title, url = entry
        if ok:
            ok_count += 1
            print(f"✅ OK    {url} ({roadmap_title}: {paper_title})")
        else:
            label = "DEAD " if detail.startswith("HTTP ") else "ERROR"
            print(f"❌ {label} {url} ({roadmap_title}: {paper_title}, {detail})")

    total = len(links)
    print(f"{ok_count}/{total} links OK.")
    return 0 if ok_count == total else 1


if __name__ == "__main__":
    sys.exit(main())
