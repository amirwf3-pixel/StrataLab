"""Static showcase output, link integrity, and product-boundary checks."""

from __future__ import annotations

import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
SITE_ROOT = REPOSITORY_ROOT / "static-showcase"
INDEX = SITE_ROOT / "index.html"
STYLESHEET = SITE_ROOT / "styles.css"
PROJECT_SITE_BASE = "https://pages.example/StrataLab/static-showcase/"


class ShowcaseParser(HTMLParser):
    """Collect structural HTML facts needed for dependency-free checks."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.ids: list[str] = []
        self.links: list[str] = []
        self.tags: list[str] = []
        self.headings: list[str] = []
        self.lang: str | None = None
        self.labelled_navigation = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.tags.append(tag)
        attributes = dict(attrs)
        if tag == "html":
            self.lang = attributes.get("lang")
        if element_id := attributes.get("id"):
            self.ids.append(element_id)
        if tag == "a" and (href := attributes.get("href")):
            self.links.append(href)
        if tag == "link" and (href := attributes.get("href")):
            self.links.append(href)
        if tag == "nav" and attributes.get("aria-label"):
            self.labelled_navigation += 1
        if tag in {"h1", "h2", "h3", "h4", "h5", "h6"}:
            self.headings.append(tag)


def _parse_site() -> ShowcaseParser:
    parser = ShowcaseParser()
    parser.feed(INDEX.read_text(encoding="utf-8"))
    parser.close()
    return parser


def test_static_entrypoint_and_stylesheet_exist() -> None:
    """The publishable site is already static output and has no build step."""
    assert INDEX.is_file()
    assert STYLESHEET.is_file()
    assert "./styles.css" in _parse_site().links


def test_semantic_landmarks_and_keyboard_navigation_are_present() -> None:
    """The page provides labelled navigation, a skip link, landmarks, and headings."""
    html = INDEX.read_text(encoding="utf-8")
    parser = _parse_site()

    assert parser.lang == "en"
    assert {"header", "nav", "main", "section", "footer"} <= set(parser.tags)
    assert parser.labelled_navigation >= 2
    assert parser.headings.count("h1") == 1
    assert len(parser.ids) == len(set(parser.ids))
    assert 'href="#main"' in html
    assert 'id="main"' in html


def test_same_page_anchors_and_relative_assets_resolve_under_project_subpath() -> None:
    """Internal links do not assume the site is mounted at the domain root."""
    parser = _parse_site()
    ids = set(parser.ids)

    for href in parser.links:
        original = urlsplit(href)
        if original.scheme or original.netloc:
            assert original.scheme == "https"
            assert original.hostname == "github.com"
            continue

        resolved = urlsplit(urljoin(PROJECT_SITE_BASE, href))
        assert resolved.netloc == "pages.example"
        assert resolved.path.startswith("/StrataLab/static-showcase/")
        relative = resolved.path.removeprefix("/StrataLab/static-showcase/")
        target = SITE_ROOT / relative if relative else INDEX
        assert target.is_file(), f"{href!r} resolves to missing file {target}"
        if resolved.path.rstrip("/") == PROJECT_SITE_BASE.rstrip("/") and resolved.fragment:
            assert resolved.fragment in ids, f"{href!r} points to a missing section id"


def test_site_does_not_include_calculation_or_tracking_runtime() -> None:
    """The showcase is informational, not a browser calculator or data collector."""
    parser = _parse_site()
    html = INDEX.read_text(encoding="utf-8").lower()
    css = STYLESHEET.read_text(encoding="utf-8").lower()

    assert "script" not in parser.tags
    assert not ({"form", "input", "select", "textarea", "iframe"} & set(parser.tags))
    assert "pyodide" not in html
    assert "analytics" not in html
    assert "@import" not in css
    assert "url(http" not in css


def test_required_scope_and_static_app_distinction_are_stated() -> None:
    """Published copy names the implemented procedures and the key exclusions."""
    html = INDEX.read_text(encoding="utf-8").lower()

    for phrase in (
        "water content",
        "specific gravity",
        "particle size distribution",
        "hydrometer",
        "not the calculator",
        "static showcase",
        "flask/jinja",
        "apache license 2.0",
    ):
        assert phrase in html


def test_responsive_and_visible_focus_rules_cover_requested_sizes() -> None:
    """Responsive CSS has mobile/tablet breakpoints and an explicit focus indicator."""
    css = STYLESHEET.read_text(encoding="utf-8").lower()

    assert "@media (max-width: 900px)" in css
    assert "@media (max-width: 680px)" in css
    assert "@media (max-width: 390px)" in css
    assert "a:focus-visible" in css
    assert "outline: 3px solid" in css
    assert "prefers-reduced-motion: reduce" in css


def _relative_luminance(color: str) -> float:
    """Calculate WCAG relative luminance for a six-digit sRGB hex color."""
    channels = [int(color[index : index + 2], 16) / 255 for index in (1, 3, 5)]
    linear = [
        channel / 12.92 if channel <= 0.04045 else ((channel + 0.055) / 1.055) ** 2.4
        for channel in channels
    ]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def test_primary_text_tokens_meet_wcag_aa_contrast_on_light_surfaces() -> None:
    """Core small-text palette pairs meet the 4.5:1 WCAG AA contrast threshold."""
    css = STYLESHEET.read_text(encoding="utf-8")

    def token(name: str) -> str:
        match = re.search(rf"--{name}:\s*(#[0-9a-fA-F]{{6}})", css)
        assert match, f"missing CSS token --{name}"
        return match.group(1)

    backgrounds = (token("paper"), token("surface"))
    foregrounds = (token("ink"), token("ink-soft"), token("ink-faint"), token("accent-text"))
    for foreground in foregrounds:
        for background in backgrounds:
            luminances = sorted(
                (_relative_luminance(foreground), _relative_luminance(background)),
                reverse=True,
            )
            ratio = (luminances[0] + 0.05) / (luminances[1] + 0.05)
            assert ratio >= 4.5, f"{foreground} on {background} has {ratio:.2f}:1 contrast"
