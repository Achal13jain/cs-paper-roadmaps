# Papers in Order

> The shortest path through computer science research: 318 landmark papers across 12 fields, sequenced by prerequisite with TL;DRs and focused reading paths.

<br/>

[![Papers](https://img.shields.io/badge/total%20papers-318-16a34a?style=flat-square)](https://github.com/Achal13jain/cs-paper-roadmaps)
[![Roadmaps](https://img.shields.io/badge/roadmaps-12-16a34a?style=flat-square)](https://github.com/Achal13jain/cs-paper-roadmaps)
[![License](https://img.shields.io/badge/license-CC%20BY%204.0-16a34a?style=flat-square)](LICENSE-CONTENT)
[![Contributions Welcome](https://img.shields.io/badge/contributions-welcome-brightgreen.svg)](CONTRIBUTING.md)

<br/>

<br/>

![CS Paper Roadmaps Preview](s.png)

🌐 **[Browse the interactive website →](https://achal13jain.github.io/cs-paper-roadmaps)**

> Search across all 318 papers from the homepage, filter roadmaps by area, jump straight to your experience level, expand concise explanations inline, explore related fields, and track progress in your browser.
>
> Every roadmap also has its own shareable URL (e.g. [`/roadmaps/llm-transformers/`](https://achal13jain.github.io/cs-paper-roadmaps/roadmaps/llm-transformers/)), plus an [RSS updates feed](https://achal13jain.github.io/cs-paper-roadmaps/feed.xml).

<br/>

---

## How to Use This

Each roadmap is structured as a series of field-specific levels: **start at your current knowledge level** and read forward. Level labels live in [`papers.yml`](papers.yml), because "Level 4" means different things in LLMs, databases, programming languages, and computational biology.

Every paper entry includes:

| Field | What it tells you |
|---|---|
| **TL;DR** | What the paper actually does in 2–3 sentences |
| **Why read this** | How it fits into the broader field and why it matters |
| **Prerequisites** | What to read first so you're not lost |
| **Key takeaway** | The single insight you should walk away with |
| **Link** | Always arXiv or open-access (never paywalled) |

### What makes this different

Most paper collections help you discover *what exists*. Papers in Order focuses on *what to read next*. Each field has an intentionally small minimum viable reading path, then a deeper sequence for readers who want the historical and technical context.

The lists prioritize durable conceptual understanding over chasing every new release. See the [editorial policy](EDITORIAL_POLICY.md) for inclusion, ordering, correction, and review rules.

---

## Minimum Viable Reading Paths

Don't have time to read everything? Each roadmap has a curated **minimum viable reading path**: the papers that give you 80% of the understanding with 30% of the effort.

**Example: LLMs & Transformers**

```
[04] Attention Is All You Need  →  [06] GPT-1  →  [08] GPT-2  →  [10] GPT-3
→  [18] InstructGPT  →  [21] LLaMA  →  [25] Llama 3  →  [30] Chain-of-Thought
→  [32] RAG  →  [36] DeepSeek-R1  →  [39] LoRA
```

---

## Roadmap Catalog

| Roadmap | Papers | Levels | MVRP |
|---|---:|---:|---:|
| LLMs & Transformers | 43 | 0-8 | 11 |
| Computer Vision | 37 | 0-7 | 6 |
| Reinforcement Learning | 31 | 0-7 | 4 |
| Distributed Systems | 26 | 0-7 | 4 |
| Graph Neural Networks | 27 | 0-6 | 4 |
| Database Systems | 24 | 0-6 | 3 |
| Cryptography | 22 | 0-6 | 3 |
| Information Retrieval | 26 | 0-5 | 6 |
| Computer Architecture | 22 | 0-6 | 5 |
| Computational Biology | 20 | 0-5 | 5 |
| Programming Languages | 20 | 0-6 | 7 |
| Machine Learning Systems | 20 | 0-4 | 5 |

---

## Data Pipeline

`papers.yml` is the single source of truth:

```text
papers.yml → scripts/validate_papers.py → scripts/generate_html.py → index.html + roadmaps/<id>/ + search-index.json + feed.xml + sitemap.xml → scripts/audit_site.py → GitHub Pages
```

For paper additions, contributors edit `papers.yml`. The generated `index.html`, per-roadmap pages under `roadmaps/`, `search-index.json`, `feed.xml`, `sitemap.xml`, and `robots.txt` are rebuilt automatically after merge and deployed to GitHub Pages.

PR validation checks the YAML schema and only verifies **new or changed links**. Full link checking is available locally with `make check-links` (or `python scripts/check_links.py`).

---

## Repository Structure

```
cs-paper-roadmaps/
│
├── README.md
├── index.html                        ← auto-generated; do NOT edit manually
├── roadmaps/<id>/index.html          ← auto-generated shareable page per roadmap
├── search-index.json                 ← auto-generated homepage search index
├── feed.xml                          ← auto-generated RSS 2.0 feed from CHANGELOG.md
├── sitemap.xml / robots.txt          ← auto-generated
├── papers.yml                        ← single source of truth for content (EDIT THIS)
├── CONTRIBUTING.md
├── EDITORIAL_POLICY.md                ← inclusion, ordering, and review standard
├── CHANGELOG.md / ROADMAP.md           ← releases and product direction
├── CITATION.cff / CODE_OF_CONDUCT.md / SECURITY.md
├── docs/DEPLOYMENT.md                  ← GitHub Pages and Cloudflare configuration
├── LICENSE-CODE
├── LICENSE-CONTENT
├── scripts/
│   ├── validate_papers.py            ← schema and rule validation
│   ├── check_links.py                ← link health checker
│   ├── generate_html.py              ← regenerates homepage, roadmaps, search index, feed, sitemap
│   ├── audit_site.py                 ← verifies generated pages, canonicals, JSON-LD, index, RSS
│   └── README.md
└── .github/
    ├── workflows/
    │   ├── validate-pr.yml           ← validates schema and changed links on PRs
    │   └── build-site.yml            ← validates, regenerates, audits, and deploys to Pages
    ├── ISSUE_TEMPLATE/
    │   ├── bug-report.yml
    │   ├── config.yml
    │   ├── correction.yml
    │   ├── reader-feedback.yml
    │   ├── roadmap-review.yml
    │   ├── subject-review.yml
    │   ├── suggest-paper.yml
    │   └── suggest-topic.yml
    └── PULL_REQUEST_TEMPLATE.md
```

---

## Contributing

Contributions are very welcome. If you know a paper that belongs in a roadmap, a TL;DR that could be sharper, or a new field that deserves its own list, please open a PR.

**To add a paper:**

1. Fork the repo
2. Edit `papers.yml`
3. Add the paper in the correct roadmap and level
4. Fill in `tldr`, `why`, `prerequisites`, and `key_takeaway`
5. Open a PR with the title: `[Add Paper] Field: Paper Title`

**Useful local commands:**

```bash
make validate      # validate papers.yml (or: python scripts/validate_papers.py)
make generate      # regenerate site outputs (or: python scripts/generate_html.py)
make audit         # validate generated HTML, search index, and RSS feed
make dev           # serve the generated site at http://localhost:8080
```

**Rules:**
- Links must point to arXiv, the author's page, or another open-access source (**never a paywall**)
- One paper per PR keeps reviews fast
- Papers must be peer-reviewed or widely cited in the field
- Do not edit `index.html` in paper PRs; it is generated from `papers.yml`

See [CONTRIBUTING.md](CONTRIBUTING.md) for the full guide.

---

## FAQ

**Why not just use Semantic Scholar / Papers With Code?**

Those are great for discovery. This is for *sequenced learning*: knowing what to read, *in what order*, and *why* each paper matters before you open it.

**Are these the only important papers?**

No. These are the papers that build the clearest conceptual path through each field. Some influential papers are omitted if they're superseded or better understood after the ones listed. PRs for missing papers are welcome.

**Is this a live feed of new papers?**

No. It is a curated learning resource, not a news feed. New papers are added when they materially change a field's mental model or make an existing path clearer. Every roadmap should show its review status transparently rather than claiming to contain every frontier result.

**Can I use this for a university course or reading group?**

Absolutely. All content is under CC BY 4.0, so you can use, adapt, and share it with attribution.

---

## License

All bibliographic information (titles, authors, dates) and links are factual and not subject to copyright. All original commentary, TL;DRs, and descriptions in this repository are licensed under [CC BY 4.0](LICENSE-CONTENT).

All linked papers remain the intellectual property of their respective authors and publishers. This repository contains no paper content, only links and original commentary.

---

<div align="center">

Built for readers who want understanding, not an endless bookmark folder.

[Website](https://achal13jain.github.io/cs-paper-roadmaps) · [Contribute](CONTRIBUTING.md) · [Issues](https://github.com/Achal13jain/cs-paper-roadmaps/issues)

</div>
