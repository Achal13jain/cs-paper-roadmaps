"""Regression tests for generator prerequisite linking, link checker resilience, and audit rules."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

import requests

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import check_links
import generate_html


class PrerequisiteRenderingTests(unittest.TestCase):
    def test_mixed_prerequisites_render_links_and_escaped_text(self) -> None:
        papers_by_id = {
            1: {"id": 1, "title": "Word2Vec & <Embeddings>"},
            4: {"id": 4, "title": "Attention Is All You Need"},
        }
        paper = {
            "id": 6,
            "level": 2,
            "title": "GPT-1",
            "authors": "Radford et al.",
            "institution": "OpenAI",
            "date": "Jun 2018",
            "link": "https://example.org/gpt1",
            "tldr": "Decoder-only Transformer.",
            "why": "Origin of GPT.",
            "prerequisites": [1, "Linear <algebra>", 99, 6],
            "key_takeaway": "Generative pretraining transfers.",
            "minimum_viable_path": True,
        }
        html_out = generate_html.paper_card(paper, "LLMs & Transformers", 6, papers_by_id)
        self.assertIn('<a class="p-prereq" href="#paper-1">Word2Vec &amp; &lt;Embeddings&gt;</a>', html_out)
        self.assertIn("Linear &lt;algebra&gt;", html_out)
        self.assertIn("Paper #99", html_out)
        self.assertNotIn('href="#paper-6"', html_out)

    def test_forward_prerequisite_id_does_not_link(self) -> None:
        papers_by_id = {10: {"id": 10, "title": "Later Paper"}}
        rendered = generate_html.render_prerequisites([10], paper_id=5, papers_by_id=papers_by_id)
        self.assertEqual(rendered, "Later Paper")


class AccessibilityTests(unittest.TestCase):
    def test_roadmap_page_filter_label_is_sr_only(self) -> None:
        roadmap = {
            "id": "demo",
            "title": "Demo Roadmap",
            "description": "Demo description.",
            "timeline": "2020 - 2024",
            "last_reviewed": "2026-12-19",
            "reviewed_by": {"name": "Maintainer", "url": "https://example.org/m"},
            "subject_reviewer": {"status": "seeking"},
            "levels": [{"n": 0, "name": "Basics"}],
            "papers": [
                {
                    "id": 1,
                    "level": 0,
                    "title": "Seed Paper",
                    "authors": "Author",
                    "date": "Jan 2020",
                    "link": "https://example.org/1",
                    "tldr": "Summary.",
                    "why": "Motivation.",
                    "prerequisites": ["Basics"],
                    "key_takeaway": "Takeaway.",
                    "minimum_viable_path": True,
                }
            ],
        }
        page = generate_html.roadmap_page(roadmap, None, None, 1, {"demo": roadmap})
        self.assertIn('<label for="paper-filter" class="sr-only">Filter papers</label>', page)
        self.assertNotIn('<label for="paper-filter" class="hidden"', page)


class LinkCheckerResilienceTests(unittest.TestCase):
    def test_streaming_success_and_close(self) -> None:
        mock_resp = MagicMock(status_code=200)
        with patch.object(check_links.requests, "get", return_value=mock_resp) as mock_get:
            ok, detail = check_links.check_url("https://example.org/paper.pdf")
        self.assertTrue(ok)
        self.assertEqual(detail, "HTTP 200")
        self.assertTrue(mock_get.call_args.kwargs["stream"])
        mock_resp.close.assert_called()

    def test_non_2xx_status(self) -> None:
        mock_resp = MagicMock(status_code=404)
        with patch.object(check_links.requests, "get", return_value=mock_resp):
            ok, detail = check_links.check_url("https://example.org/missing")
        self.assertFalse(ok)
        self.assertEqual(detail, "HTTP 404")
        mock_resp.close.assert_called()

    def test_timeout_and_chunked_transfer_failures_retry_without_crashing(self) -> None:
        with patch.object(check_links.time, "sleep"):
            with patch.object(
                check_links.requests,
                "get",
                side_effect=requests.exceptions.ChunkedEncodingError("truncated"),
            ):
                ok, detail = check_links.check_url("https://example.org/broken-stream")
            self.assertFalse(ok)
            self.assertEqual(detail, "ChunkedEncodingError")

            with patch.object(
                check_links.requests,
                "get",
                side_effect=requests.Timeout("timed out"),
            ):
                ok_t, detail_t = check_links.check_url("https://example.org/slow")
            self.assertFalse(ok_t)
            self.assertEqual(detail_t, "ConnectTimeout" if "Connect" in detail_t else "Timeout")


if __name__ == "__main__":
    unittest.main()
