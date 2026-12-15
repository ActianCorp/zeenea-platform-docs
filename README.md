# Actian Data Intelligence Platform - Documentation

Source for the **Actian Data Intelligence Platform** documentation site.

**Repository:** https://github.com/ActianCorp/zeenea-platform-docs

Built with [Zensical](https://zensical.org/) (`modern` variant) - catalog design, stewardship,
connectors, APIs, scanners, and more.

## Repository structure

```
.
├── docs/                      # Markdown sources, images, site assets
│   ├── getting-started/
│   ├── features-applications/
│   ├── technical-documentation/   # scanners, connectors, authentication, API
│   └── assets/                # img/, stylesheets/ (extra.css, minichat.css), javascripts/
├── overrides/                 # Zensical template overrides
│   ├── main.html              # <head> extras (robots, og:image)
│   └── partials/              # content, footer, pagenav, integrations/analytics
├── scripts/postbuild.py       # feeds, raw .md copies, meta descriptions, last-updated dates
├── zensical.toml              # site configuration AND navigation
├── requirements.txt           # Python dependencies
└── .github/workflows/         # ci.yml (PR build), deploy.yml (GitHub Pages)
```

## Local setup

Python 3.10 or newer.

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

zensical serve                              # live preview at http://localhost:8000
zensical build --clean && python scripts/postbuild.py   # full build into ./site
```

`scripts/postbuild.py` needs full git history for the "last updated" dates and feeds.

## Authoring

- Pages live under `docs/` as Markdown. Begin with a single `#` heading.
- **Navigation is defined in the `nav` list in `zensical.toml`.** Add a new page there, or it is
  built but not shown in the sidebar.
- Callouts: `!!! note`, `!!! warning`, `!!! important`, collapsible `??? note`.
- Fenced code blocks must name a language (`json`, `bash`, `yaml`, ...).
- Images need alt text: `![Description](./images/example.png)`; click-to-zoom is automatic.
- Link between pages with relative `.md` paths: `[text](../other-page.md)`.
- Status icons in tables: `:material-check-circle:{ .green }` (also `.red`, `.amber`).
- Pre-release features: tag them inline with `<span class="preview-tag">Preview</span>` or `<span class="beta-tag">Beta</span>` (shown as an amber, upper-case badge).
- Exclude a noisy section from search with `## Heading {data-search-exclude}`.
- Release-notes pages (file name contains `release-notes`) are included in the RSS/JSON feeds.

See [CONTRIBUTING.md](CONTRIBUTING.md) for search conventions.

## Technology

| Component | Technology |
| --- | --- |
| Static site generator + theme | [Zensical](https://zensical.org/) 0.0.43 |
| Search | Zensical built-in |
| Image zoom | Zensical `glightbox` support |
| Feeds, markdown copies, dates | `scripts/postbuild.py` |
| CI / deploy | GitHub Actions (`ci.yml`, `deploy.yml`) |
