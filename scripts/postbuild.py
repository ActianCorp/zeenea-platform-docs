#!/usr/bin/env python3
"""Post-build steps for the Zensical site.

Run after `zensical build`:  python scripts/postbuild.py

  1. Raw Markdown copies   - every docs/**/*.md is copied to site/ at the same
       relative path, so the "View as Markdown" button and in-app doc browsers work.
  2. Meta descriptions     - pages without a front-matter `description` get one from
       their first paragraph (<= 150 chars) instead of the site-wide default.
  3. "Last updated" date   - the last git commit date of each page is added to the
       page footer.
  4. Release-notes feeds   - feed_rss_{created,updated}.xml and
       feed_json_{created,updated}.json, scoped to release-notes pages, with the
       rss.xsl browser preview stylesheet.

Feed URLs are built from the version-less canonical base URL
(extra.rss_canonical_base_url in zensical.toml; the RSS_CANONICAL_BASE_URL env var
overrides it).

Git history needs a full checkout (fetch-depth: 0 in CI). With a shallow or missing
history, dates are skipped with a warning rather than failing the build.
"""
from __future__ import annotations

import email.utils
import html
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urljoin
from xml.sax.saxutils import escape

try:  # Python 3.11+
    import tomllib
except ModuleNotFoundError:  # pragma: no cover - Python 3.10
    import tomli as tomllib  # type: ignore

ROOT = Path(__file__).resolve().parent.parent
CONFIG = tomllib.loads((ROOT / "zensical.toml").read_text(encoding="utf-8"))["project"]
DOCS = ROOT / CONFIG.get("docs_dir", "docs")
SITE = ROOT / CONFIG.get("site_dir", "site")

# Feed scope and settings.
FEED_MATCH = re.compile(r"technical-documentation/(scanners|connectors)/.*release-notes.*")
FEED_LENGTH = 300
FEED_TTL = 1440
FEED_TITLE = "Actian Data Intelligence Platform - Release notes"
FEED_DESCRIPTION = "Get notified when a new connector or scanner version ships."
DESCRIPTION_MAX = 150


def log(msg: str) -> None:
    print(f"postbuild: {msg}")


# --------------------------------------------------------------------------- git
def git_dates() -> dict[str, tuple[int, int]]:
    """{docs-relative .md path: (created_ts, updated_ts)} from one git log pass."""
    try:
        out = subprocess.run(
            ["git", "log", "--format=%x00%ct", "--name-only", "--no-renames", "--", str(DOCS)],
            cwd=ROOT, capture_output=True, text=True, check=True,
        ).stdout
    except (OSError, subprocess.CalledProcessError) as exc:
        log(f"warning: git history unavailable ({exc}); dates skipped")
        return {}
    dates: dict[str, tuple[int, int]] = {}
    ts = 0
    prefix = DOCS.relative_to(ROOT).as_posix() + "/"
    for line in out.splitlines():
        if line.startswith("\x00"):
            ts = int(line[1:])
        elif line.startswith(prefix) and line.endswith(".md"):
            rel = line[len(prefix):]
            # git log is newest-first: the first sighting is the latest change
            # (updated); each later sighting pushes `created` further back.
            if rel in dates:
                dates[rel] = (ts, dates[rel][1])
            else:
                dates[rel] = (ts, ts)
    if os.path.exists(ROOT / ".git" / "shallow"):
        log("warning: shallow clone - dates are approximate (use fetch-depth: 0)")
    return dates


def fmt_date(ts: int) -> str:
    d = datetime.fromtimestamp(ts, tz=timezone.utc)
    return f"{d:%B} {d.day}, {d.year}"  # e.g. "December 15, 2026" (Babel 'long', en)


# ------------------------------------------------------------------------ helpers
def icon(name: str) -> str:
    import zensical  # located via the installed package, same icons the theme uses

    path = Path(zensical.__file__).parent / "templates" / ".icons" / "material" / f"{name}.svg"
    return path.read_text(encoding="utf-8") if path.exists() else ""


def page_html_for(md_rel: str) -> Path:
    return SITE / Path(md_rel).with_suffix(".html")


ARTICLE = re.compile(r"(<article[^>]*>)(.*?)(</article>)", re.S)
FIRST_P = re.compile(r"<p[^>]*>(.*?)</p>", re.S)
TAG = re.compile(r"<[^>]+>")
H1 = re.compile(r"<h1[^>]*>(.*?)</h1>", re.S)
DESC_META = re.compile(r'<meta name="description" content="([^"]*)">')


def text_of(fragment: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(TAG.sub("", fragment))).strip()


def make_description(article: str) -> str:
    txt = ""
    for m in FIRST_P.finditer(article):
        if "admonition-title" in m.group(0)[:60] or "summary" in m.group(0)[:20]:
            continue  # callout titles are not page prose
        txt = text_of(m.group(1))
        if txt:
            break
    if len(txt) > DESCRIPTION_MAX:
        txt = txt[:DESCRIPTION_MAX].rsplit(" ", 1)[0].rstrip(" ,.;:") + "..."
    return txt


# ------------------------------------------------------------------------- steps
def copy_markdown_sources() -> int:
    n = 0
    for src in DOCS.rglob("*.md"):
        dst = SITE / src.relative_to(DOCS)
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        n += 1
    return n


def enrich_pages(dates: dict[str, tuple[int, int]]) -> None:
    site_desc = CONFIG.get("site_description", "")
    svg_updated = icon("clock-edit-outline")
    n_desc = n_date = 0
    for md in DOCS.rglob("*.md"):
        rel = md.relative_to(DOCS).as_posix()
        page = page_html_for(rel)
        if not page.exists():
            continue
        doc = page.read_text(encoding="utf-8")
        am = ARTICLE.search(doc)
        if not am:
            continue
        changed = False

        # 2. meta description (only where the theme fell back to the site default)
        dm = DESC_META.search(doc)
        if dm and html.unescape(dm.group(1)) == site_desc:
            desc = make_description(am.group(2))
            if desc:
                doc = doc.replace(dm.group(0), f'<meta name="description" content="{html.escape(desc, quote=True)}">', 1)
                n_desc += 1
                changed = True

        # 3. last updated date only (created is available in `dates` if ever wanted)
        if rel in dates and "md-source-file" not in doc:
            created, updated = dates[rel]
            aside = (
                '<aside class="md-source-file">'
                f'<span class="md-source-file__fact"><span class="md-icon" title="Last update">{svg_updated}</span> {fmt_date(updated)}</span>'
                "</aside>"
            )
            # Place it where the theme would: after the content, before feedback.
            am = ARTICLE.search(doc)
            doc = doc[: am.end(2)] + aside + doc[am.end(2):]
            n_date += 1
            changed = True

        if changed:
            page.write_text(doc, encoding="utf-8")
    log(f"meta descriptions set on {n_desc} pages; dates on {n_date} pages")


# Page chrome that must not appear inside feed items.
CHROME = [
    re.compile(r'<a [^>]*class="md-raw-link[^"]*".*?</a>', re.S),
    re.compile(r'<aside class="md-source-file">.*?</aside>', re.S),
    re.compile(r'<form class="md-feedback".*?</form>', re.S),
    re.compile(r'<nav class="md-pagenav".*?</nav>', re.S),
    re.compile(r'<nav class="md-content__actions".*?</nav>', re.S),
]


def strip_chrome(fragment: str) -> str:
    for rx in CHROME:
        fragment = rx.sub("", fragment)
    return fragment.strip()


def absolutize(fragment: str, base: str) -> str:
    """Make relative href/src absolute so feed readers can resolve them."""
    def fix(m: re.Match) -> str:
        attr, url = m.group(1), m.group(2)
        if re.match(r"^([a-z][a-z0-9+.-]*:|//|#|mailto:)", url, re.I):
            return m.group(0)
        return f'{attr}="{urljoin(base, url)}"'
    return re.sub(r'\b(href|src)="([^"]*)"', fix, fragment)


def build_feeds(dates: dict[str, tuple[int, int]]) -> None:
    base = (os.environ.get("RSS_CANONICAL_BASE_URL")
            or CONFIG.get("extra", {}).get("rss_canonical_base_url")
            or CONFIG.get("site_url") or "").rstrip("/") + "/"
    if base == "/":
        log("warning: no site_url / rss_canonical_base_url - feeds skipped")
        return

    items = []
    for md in sorted(DOCS.rglob("*.md")):
        rel = md.relative_to(DOCS).as_posix()
        if not FEED_MATCH.search(rel) or rel not in dates:
            continue
        page = page_html_for(rel)
        if not page.exists():
            continue
        doc = page.read_text(encoding="utf-8")
        am = ARTICLE.search(doc)
        if not am:
            continue
        link = urljoin(base, Path(rel).with_suffix(".html").as_posix())
        h1 = H1.search(am.group(2))
        created, updated = dates[rel]
        items.append({
            "title": text_of(h1.group(1)).rstrip("¶").strip() if h1 else md.stem,
            "link": link,
            "created": created,
            "updated": updated,
            "content": absolutize(strip_chrome(am.group(2)), link),
        })

    now = email.utils.formatdate(usegmt=True)
    image = urljoin(base, "assets/img/logos/actian-logo.svg")
    for kind in ("created", "updated"):
        feed = sorted(items, key=lambda i: i[kind], reverse=True)[:FEED_LENGTH]
        rss = ['<?xml version="1.0" encoding="UTF-8"?>',
               '<?xml-stylesheet type="text/xsl" href="rss.xsl"?>',
               '<rss xmlns:atom="http://www.w3.org/2005/Atom" xmlns:dc="http://purl.org/dc/elements/1.1/" version="2.0">',
               "<channel>",
               f"<title>{escape(FEED_TITLE)}</title>",
               f"<link>{escape(base)}</link>",
               f"<description>{escape(FEED_DESCRIPTION)}</description>",
               f"<docs>{escape(CONFIG.get('repo_url', base))}</docs>",
               f"<generator>scripts/postbuild.py (Zensical site)</generator>",
               f"<language>{CONFIG.get('theme', {}).get('language', 'en')}</language>",
               f'<atom:link href="{escape(urljoin(base, f"feed_rss_{kind}.xml"))}" rel="self" type="application/rss+xml"/>',
               f"<pubDate>{now}</pubDate>",
               f"<lastBuildDate>{now}</lastBuildDate>",
               f"<ttl>{FEED_TTL}</ttl>",
               f"<image><url>{escape(image)}</url><title>{escape(FEED_TITLE)}</title><link>{escape(base)}</link></image>"]
        for i in feed:
            rss += ["<item>",
                    f"<title>{escape(i['title'])}</title>",
                    f"<link>{escape(i['link'])}</link>",
                    f"<pubDate>{email.utils.formatdate(i[kind], usegmt=True)}</pubDate>",
                    f'<guid isPermaLink="true">{escape(i["link"])}</guid>',
                    f'<source url="{escape(urljoin(base, f"feed_rss_{kind}.xml"))}">{escape(FEED_TITLE)}</source>',
                    f"<description><![CDATA[{i['content'].replace(']]>', ']]]]><![CDATA[>')}]]></description>",
                    "</item>"]
        rss += ["</channel>", "</rss>"]
        (SITE / f"feed_rss_{kind}.xml").write_text("\n".join(rss) + "\n", encoding="utf-8")

        jf = {
            "version": "https://jsonfeed.org/version/1.1",
            "title": FEED_TITLE,
            "home_page_url": base,
            "feed_url": urljoin(base, f"feed_json_{kind}.json"),
            "description": FEED_DESCRIPTION,
            "icon": image,
            "items": [{
                "id": i["link"], "url": i["link"], "title": i["title"],
                "content_html": i["content"],
                "date_published": datetime.fromtimestamp(i["created"], tz=timezone.utc).isoformat(),
                "date_modified": datetime.fromtimestamp(i["updated"], tz=timezone.utc).isoformat(),
            } for i in feed],
        }
        (SITE / f"feed_json_{kind}.json").write_text(json.dumps(jf, ensure_ascii=False, indent=2), encoding="utf-8")
    log(f"feeds written for {len(items)} release-notes pages (base {base})")


def main() -> int:
    if not SITE.is_dir():
        sys.exit(f"{SITE} not found - run `zensical build` first")
    n = copy_markdown_sources()
    log(f"copied {n} markdown sources")
    dates = git_dates()
    enrich_pages(dates)
    build_feeds(dates)
    return 0


if __name__ == "__main__":
    sys.exit(main())
