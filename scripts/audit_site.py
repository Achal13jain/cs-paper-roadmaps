#!/usr/bin/env python3
"""Audit generated pages for discoverability and broken internal navigation."""

from __future__ import annotations

import json
import re
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlsplit

import yaml


ROOT = Path(__file__).resolve().parents[1]

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


class PageParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.canonicals: list[str] = []
        self.descriptions: list[str] = []
        self.hrefs: list[str] = []
        self.h1_count = 0
        self.title_count = 0
        self._in_title = False
        self._json_ld = False
        self._json_chunks: list[str] = []
        self.json_documents: list[object] = []

    def handle_starttag(self, tag: str, attrs) -> None:
        values = dict(attrs)
        if tag == "title":
            self.title_count += 1
            self._in_title = True
        elif tag == "h1":
            self.h1_count += 1
        elif tag == "a" and values.get("href"):
            self.hrefs.append(values["href"])
        elif tag == "link" and values.get("rel") == "canonical":
            self.canonicals.append(values.get("href", ""))
        elif tag == "meta" and values.get("name") == "description":
            self.descriptions.append(values.get("content", ""))
        elif tag == "script" and values.get("type") == "application/ld+json":
            self._json_ld = True
            self._json_chunks = []

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self._in_title = False
        elif tag == "script" and self._json_ld:
            self._json_ld = False
            raw = "".join(self._json_chunks).strip()
            if raw:
                self.json_documents.append(json.loads(raw))

    def handle_data(self, data: str) -> None:
        if self._json_ld:
            self._json_chunks.append(data)


def local_target(page: Path, href: str) -> Path | None:
    parsed = urlsplit(href)
    if parsed.scheme or parsed.netloc or href.startswith(("#", "mailto:", "javascript:")):
        return None
    relative = unquote(parsed.path)
    if not relative:
        return None
    target = ROOT / relative.lstrip("/") if relative.startswith("/") else page.parent / relative
    target = target.resolve()
    if ROOT not in target.parents and target != ROOT:
        return Path("__outside_site_root__")
    if relative.endswith("/") or target.is_dir():
        target /= "index.html"
    return target


def main() -> int:
    errors: list[str] = []
    data = yaml.safe_load((ROOT / "papers.yml").read_text(encoding="utf-8"))
    expected_roadmaps = {roadmap["id"] for roadmap in data["roadmaps"]}
    roadmaps_by_id = {roadmap["id"]: roadmap for roadmap in data["roadmaps"]}
    roadmap_pages = {path.parent.name for path in (ROOT / "roadmaps").glob("*/index.html")}
    if roadmap_pages != expected_roadmaps:
        errors.append(
            f"Roadmap pages differ from papers.yml: missing={sorted(expected_roadmaps-roadmap_pages)}, "
            f"extra={sorted(roadmap_pages-expected_roadmaps)}"
        )

    pages = [ROOT / "index.html", *(ROOT / "roadmaps").glob("*/index.html")]
    canonical_urls: set[str] = set()
    home_canonical = ""
    for page in pages:
        text = page.read_text(encoding="utf-8")
        parser = PageParser()
        try:
            parser.feed(text)
        except json.JSONDecodeError as exc:
            errors.append(f"{page.relative_to(ROOT)}: invalid JSON-LD ({exc})")
            continue

        label = str(page.relative_to(ROOT))
        if parser.title_count != 1:
            errors.append(f"{label}: expected one title, found {parser.title_count}")
        if parser.h1_count != 1:
            errors.append(f"{label}: expected one h1, found {parser.h1_count}")
        if len(parser.descriptions) != 1 or not parser.descriptions[0].strip():
            errors.append(f"{label}: expected one non-empty meta description")
        if len(parser.canonicals) != 1:
            errors.append(f"{label}: expected one canonical URL")
        else:
            canonical_urls.add(parser.canonicals[0])
            if page == ROOT / "index.html":
                home_canonical = parser.canonicals[0]

        for href in parser.hrefs:
            target = local_target(page, href)
            if target is not None and not target.exists():
                errors.append(f"{label}: broken internal link {href}")

        if page == ROOT / "index.html":
            expected_catalog_links = {
                f"roadmaps/{roadmap_id}/" for roadmap_id in expected_roadmaps
            }
            catalog_links = {
                href for href in parser.hrefs if href.startswith("roadmaps/")
            }
            if catalog_links != expected_catalog_links:
                errors.append(
                    "index.html: roadmap catalog links differ from papers.yml: "
                    f"missing={sorted(expected_catalog_links-catalog_links)}, "
                    f"extra={sorted(catalog_links-expected_catalog_links)}"
                )
            if 'id="roadmaps"' not in text:
                errors.append("index.html: missing roadmap catalog anchor")
            if "MVRP" not in text:
                errors.append("index.html: should explain/use MVRP terminology consistently")
            if 'id="global-paper-search"' not in text:
                errors.append("index.html: missing global paper search input")
            if "ROADMAP_DATA" in text or '<details class="paper"' in text:
                errors.append("index.html: home page should not embed the paper-reading application")
            if text.count('class="card-icon"') != len(expected_roadmaps):
                errors.append("index.html: every roadmap card should have a dedicated icon")
            if text.count('class="product-mark"') < 2:
                errors.append("index.html: product mark should appear in the header and footer")
            for roadmap in data["roadmaps"]:
                legacy_icon = roadmap.get("icon", "")
                if legacy_icon and legacy_icon in text:
                    errors.append(
                        f"index.html: roadmap {roadmap['id']} still renders its legacy emoji icon"
                    )

        if page.parent.parent.name == "roadmaps":
            roadmap = roadmaps_by_id[page.parent.name]
            required = [
                "progress-bar",
                "paper-done",
                'class="starter-bar"',
                'class="related-section"',
                'aria-live="polite"',
                '<label for="paper-filter" class="sr-only">Filter papers</label>',
                "BreadcrumbList",
                'class="review-panel"',
                'aria-label="Roadmap feedback"',
                "Missing an important paper?",
                "Disagree with this ordering?",
                "Report a problem",
                'href="../../">Home</a>',
                'href="../../#roadmaps">All roadmaps</a>',
            ]
            for marker in required:
                if marker not in text:
                    errors.append(f"{label}: missing generated feature {marker}")
            if not parser.json_documents:
                errors.append(f"{label}: missing JSON-LD")
            if f'datetime="{roadmap["last_reviewed"]}"' not in text:
                errors.append(f"{label}: review date differs from papers.yml")
            reviewer = roadmap["reviewed_by"]
            if reviewer["name"] not in text or reviewer["url"] not in parser.hrefs:
                errors.append(f"{label}: maintainer review attribution differs from papers.yml")
            if text.count('class="p-report"') != len(roadmap["papers"]):
                errors.append(f"{label}: every paper should have a pre-filled report action")
            displayed_nums = re.findall(r'<span class="p-num">(\d+)</span>', text)
            expected_nums = [f"{idx:02d}" for idx in range(1, len(roadmap["papers"]) + 1)]
            if displayed_nums != expected_nums:
                errors.append(f"{label}: displayed paper numbers should be sequential 01..{len(roadmap['papers']):02d}")
            issue_queries = [
                parse_qs(urlsplit(href).query)
                for href in parser.hrefs
                if href.startswith("https://github.com/Achal13jain/cs-paper-roadmaps/issues/new?")
            ]
            roadmap_prefills = {
                query.get("template", [""])[0]: query.get("roadmap", [""])[0]
                for query in issue_queries
                if query.get("template", [""])[0]
                in {"subject-review.yml", "suggest-paper.yml", "roadmap-review.yml", "reader-feedback.yml"}
            }
            for template in ("subject-review.yml", "suggest-paper.yml", "roadmap-review.yml", "reader-feedback.yml"):
                if roadmap_prefills.get(template) != roadmap["title"]:
                    errors.append(f"{label}: {template} does not pre-fill the roadmap title")
            reported_papers = {
                query.get("paper", [""])[0]
                for query in issue_queries
                if query.get("template", [""])[0] == "correction.yml"
            }
            for paper in roadmap["papers"]:
                expected_context = (
                    f"{paper['title']} ({roadmap['title']} roadmap, Level {paper['level']})"
                )
                if expected_context not in reported_papers:
                    errors.append(
                        f"{label}: correction link does not pre-fill paper {paper['id']}"
                    )
                for prereq in paper.get("prerequisites", []):
                    if isinstance(prereq, int):
                        expected_href = f'class="p-prereq" href="#paper-{prereq}"'
                        if expected_href not in text:
                            errors.append(
                                f"{label}: prerequisite paper #{prereq} is not linked for paper {paper['id']}"
                            )

    sitemap_text = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    sitemap_urls = {
        part.split("</loc>", 1)[0]
        for part in sitemap_text.split("<loc>")[1:]
    }
    if sitemap_urls != canonical_urls:
        errors.append("sitemap URLs do not match page canonical URLs")

    robots_text = (ROOT / "robots.txt").read_text(encoding="utf-8")
    expected_sitemap = f"{home_canonical.rstrip('/')}/sitemap.xml"
    if not home_canonical or expected_sitemap not in robots_text:
        errors.append("robots.txt does not reference the generated sitemap")

    search_index_file = ROOT / "search-index.json"
    if not search_index_file.exists():
        errors.append("search-index.json is missing")
    else:
        try:
            search_entries = json.loads(search_index_file.read_text(encoding="utf-8"))
            expected_pairs = {
                (r["id"], p["id"]) for r in data["roadmaps"] for p in r["papers"]
            }
            if not isinstance(search_entries, list):
                errors.append("search-index.json must be a JSON array")
            else:
                indexed_pairs = {
                    (entry.get("r"), entry.get("id"))
                    for entry in search_entries
                    if isinstance(entry, dict)
                }
                if len(search_entries) != len(expected_pairs) or indexed_pairs != expected_pairs:
                    errors.append(
                        "search-index.json entries do not match papers.yml "
                        f"({len(search_entries)} vs {len(expected_pairs)})"
                    )
        except json.JSONDecodeError as exc:
            errors.append(f"search-index.json is invalid JSON: {exc}")

    feed_file = ROOT / "feed.xml"
    if not feed_file.exists():
        errors.append("feed.xml is missing")
    else:
        try:
            feed_root = ET.fromstring(feed_file.read_text(encoding="utf-8"))
            if feed_root.tag != "rss" or feed_root.find("./channel/item") is None:
                errors.append("feed.xml must be valid RSS 2.0 with at least one item")
        except ET.ParseError as exc:
            errors.append(f"feed.xml is invalid XML: {exc}")

    if errors:
        for error in errors:
            print(f"❌ {error}")
        return 1

    print(f"✅ Site audit passed: {len(pages)} pages, {len(canonical_urls)} canonical URLs, no broken internal links.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
