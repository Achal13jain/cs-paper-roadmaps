# Contributing

Thanks for helping improve Papers in Order. Curation is the product here: every paper should sharpen the reading path, not just increase the count.

## The Golden Rule

For paper additions and roadmap content changes, contributors edit only `papers.yml`.

Do not edit generated files (`index.html`, `roadmaps/`, `search-index.json`, `feed.xml`, `sitemap.xml`) in paper contribution PRs. The site is regenerated from `papers.yml` after merge, and GitHub Actions deploys the updated site automatically. Tooling or documentation PRs should edit their relevant source files cleanly.

## How to Add a Paper

1. Fork the repo.
2. Open `papers.yml`.
3. Find the right roadmap by `id`.
4. Add the paper under the correct roadmap and level.
5. Optionally run `python scripts/validate_papers.py` locally.
6. Open a PR titled `[Add Paper] <Roadmap>: <Paper Title>`.

Use this schema for each paper:

```yaml
- id: 30
  level: 8
  title: "Paper Title"
  authors: "First Author et al."
  institution: "Institution"
  date: "Mon YYYY"
  link: "https://arxiv.org/abs/..."
  tldr: "Two or three sentences in your own words explaining what the paper does."
  why: "Why this paper belongs at this point in the roadmap."
  prerequisites: [4, 12]
  key_takeaway: "The one idea a reader should remember."
  minimum_viable_path: false
```

Notes:

- `id` is the next paper number within that roadmap.
- `level` must match one of the roadmap's declared `levels`.
- `prerequisites` should preferably reference IDs of earlier papers in the same roadmap. Use short strings only when the prerequisite is a concept rather than an existing paper.
- `minimum_viable_path` should be `true` only for the small critical reading path.

## How to Add a New Roadmap Topic

Open an issue first using the new roadmap topic template so we can discuss scope.

If accepted, add a new top-level entry under `roadmaps:` in `papers.yml`. A new roadmap must include:

- `id` in kebab-case
- `title`
- `description`
- `icon`
- `timeline`
- `last_reviewed` as an ISO date (`YYYY-MM-DD`)
- a linked `reviewed_by` maintainer record
- a `subject_reviewer` status or confirmed reviewer record
- `levels`
- at least 5 seed papers

## How to Review an Existing Roadmap

Use the **Volunteer as a subject reviewer** issue form and choose one bounded roadmap. Include a university page, GitHub account, ORCID record, or professional profile that demonstrates relevant subject knowledge.

A subject review should:

- Check the conceptual sequence and prerequisites.
- Verify bibliographic facts and broad technical or historical claims against primary sources.
- Identify a missing paper only when its absence creates a specific conceptual gap.
- Use original wording rather than copied abstracts.
- Disclose authorship or close involvement with any paper under discussion.

The maintainer reviews proposed changes before merge. Reviewer attribution is added only after the review is complete and the reviewer agrees to have their name, affiliation, and profile shown publicly.

## Paper Quality Guidelines

- Prefer primary research papers or authoritative open technical reports whose role in the learning sequence can be explained specifically.
- The link must be arXiv, OpenReview, an author's page, a conference archive, or another open-access source. Never link to a paywall.
- TL;DR text must be your own words, not the abstract.
- The paper should fill a real gap in the sequence.
- Prerequisites should point backward in the roadmap, not forward.
- Avoid hype words. Placement in the roadmap should communicate importance.
- Follow the project's [editorial policy](EDITORIAL_POLICY.md), including its guidance on evidence, ordering, conflicts, and recent work.

## What Happens After You Open a PR

1. `validate-pr.yml` validates `papers.yml` against the schema and rules.
2. `validate-pr.yml` verifies new or changed paper links are reachable.
3. A maintainer manually reviews paper quality, ordering, and wording.
4. Once merged to `main`, `build-site.yml` validates `papers.yml`, regenerates `index.html`, `roadmaps/`, `search-index.json`, `feed.xml`, `sitemap.xml`, and `robots.txt`, runs `audit_site.py`, and deploys to GitHub Pages.

## Local Development

Install dependencies:

```bash
pip install pyyaml jsonschema requests
```

Validate the YAML and run tests:

```bash
python -m unittest discover -s tests -v
python scripts/validate_papers.py
```

Preview the generated site locally:

```bash
python scripts/generate_html.py
python scripts/audit_site.py
python -m http.server 8080
```

If you run `generate_html.py` while preparing a paper PR, do not commit generated site outputs unless you are maintaining the site generator itself.

## License of Contributions

By contributing, you agree that:

- Your prose contributions are licensed under [CC BY 4.0](./LICENSE-CONTENT).
- Your code contributions are licensed under [MIT](./LICENSE-CODE).
- You have the right to license what you contribute.
