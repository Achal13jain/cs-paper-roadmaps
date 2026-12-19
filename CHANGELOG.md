# Changelog

Meaningful content and product changes are documented here. Routine generated-file updates are omitted.

## Unreleased

### Added

- Global paper search across all 306 papers on the homepage via generated `search-index.json`.
- Category filter pills on the homepage catalog (`AI & ML`, `Systems`, `Theory, PL & Bio`).
- Reading analytics events (`roadmap_select`, `global_search_select`, `paper_mark_read`, `paper_open`, `mvrp_jump`, `progress_reset`).
- Visible review dates, linked maintainer attribution, and independent subject-review status for every roadmap.
- Pre-filled roadmap and paper feedback actions, plus a subject-reviewer intake form.
- A Machine Learning Systems roadmap.
- Standalone, indexable pages for all 12 roadmaps.
- Saved per-roadmap reading progress in the browser.
- Sitemap, robots file, canonical URLs, social metadata, and structured data.
- Analytics events for roadmap views, paper opens, and reading progress.
- Editorial policy and production deployment guidance.

### Changed

- Updated LLMs & Transformers, Computer Vision, and Machine Learning Systems with 15 verified 2022-2025 landmark papers and refreshed review dates (`2026-12-19`), bringing the collection to 306 papers across 12 fields.
- Standardised per-roadmap reading order numbering (`01..N`) and unified Minimum Viable Reading Path (MVRP) terminology.
- Expanded the collection from 258 papers across 11 fields to 291 papers across 12 fields.
- Introduced the site identity "Papers in Order" while retaining the `cs-paper-roadmaps` repository slug.
- Reframed the collection as a durable learning resource rather than an exhaustive frontier feed.

## 0.1.0 - 2026-06-06

- Added `papers.yml` as the source of truth.
- Added validation, changed-link checking, static generation, and GitHub Pages deployment.
