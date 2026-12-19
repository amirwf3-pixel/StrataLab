"""Real-browser QA of the static showcase, served under a project URL prefix."""

from __future__ import annotations

import os
import socket
import threading
from collections.abc import Iterator
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import unquote, urlsplit, urlunsplit

import pytest

pytest.importorskip(
    "playwright.sync_api",
    reason="the browser QA needs the browser extra and an installed browser",
)

pytestmark = pytest.mark.browser

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
SHOWCASE_ROOT = REPOSITORY_ROOT / "static-showcase"
PROJECT_PREFIX = "/StrataLab"


class ProjectSiteHandler(SimpleHTTPRequestHandler):
    """Serve the showcase as a Pages-style project site at ``/StrataLab/``."""

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, directory=str(SHOWCASE_ROOT), **kwargs)

    def translate_path(self, path: str) -> str:
        """Strip the simulated repository prefix before resolving static files."""
        parsed = urlsplit(path)
        request_path = unquote(parsed.path)
        if request_path == PROJECT_PREFIX:
            request_path = "/"
        elif request_path.startswith(f"{PROJECT_PREFIX}/"):
            request_path = request_path[len(PROJECT_PREFIX) :]
        rewritten = urlunsplit(("", "", request_path, parsed.query, parsed.fragment))
        return super().translate_path(rewritten)

    def log_message(self, format: str, *args: Any) -> None:
        """Keep the test output free of routine HTTP server logs."""


@pytest.fixture(scope="session")
def static_site_url() -> Iterator[str]:
    """Start an isolated static HTTP server beneath a project-site prefix."""
    with socket.socket() as reservation:
        reservation.bind(("127.0.0.1", 0))
        port = int(reservation.getsockname()[1])
    server = ThreadingHTTPServer(("127.0.0.1", port), ProjectSiteHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{port}{PROJECT_PREFIX}/"
    finally:
        server.shutdown()
        thread.join(timeout=5)
        server.server_close()


def _open_page(browser: Any, width: int, height: int = 900) -> Any:
    """Open a fresh page at one of the required responsive widths."""
    context = browser.new_context(
        viewport={"width": width, "height": height}, device_scale_factor=1
    )
    page = context.new_page()
    page._qa_context = context
    return page


def _close_page(page: Any) -> None:
    """Close a page and its isolated browser context."""
    page._qa_context.close()


def _measure_layout(page: Any) -> dict[str, Any]:
    """Return browser-computed overflow and grid-column measurements."""
    return page.evaluate(
        """() => {
          const columns = (selector) => {
            const value = getComputedStyle(document.querySelector(selector)).gridTemplateColumns;
            return value.trim().split(/\\s+/).length;
          };
          const viewportWidth = window.innerWidth;
          const overflowElements = [...document.querySelectorAll('body *')]
            .filter((element) => {
              if (element.closest('.hero-orbit')) return false;
              if (element.matches('.skip-link') && document.activeElement !== element) return false;
              const rect = element.getBoundingClientRect();
              const style = getComputedStyle(element);
              return rect.width > 0 && style.visibility !== 'hidden' &&
                (rect.left < -1 || rect.right > viewportWidth + 1);
            })
            .map((element) => ({tag: element.tagName, className: String(element.className),
              left: Math.round(element.getBoundingClientRect().left),
              right: Math.round(element.getBoundingClientRect().right)}));
          const clippedText = [...document.querySelectorAll('body *')]
            .filter((element) => {
              if (element.closest('.hero-orbit') || element.matches('.hero')) return false;
              const style = getComputedStyle(element);
              const hidesOverflow = ['hidden', 'clip'].includes(style.overflowX) ||
                ['hidden', 'clip'].includes(style.overflowY);
              return hidesOverflow &&
                (element.scrollWidth > element.clientWidth + 1 ||
                 element.scrollHeight > element.clientHeight + 1);
            })
            .map((element) => ({tag: element.tagName, className: String(element.className),
              scrollWidth: element.scrollWidth, clientWidth: element.clientWidth,
              scrollHeight: element.scrollHeight, clientHeight: element.clientHeight}));
          return {
            viewportWidth,
            documentWidth: document.documentElement.scrollWidth,
            bodyWidth: document.body.scrollWidth,
            procedureColumns: columns('.procedure-grid'),
            architectureColumns: columns('.architecture-inner'),
            flowColumns: columns('.flow-list'),
            overflowElements,
            clippedText,
          };
        }"""
    )


def test_chromium_responsive_layout_and_screenshots(
    browser: Any, static_site_url: str, artifacts: Path
) -> None:
    """Exercise real Chromium layouts at mobile, tablet, and desktop widths."""
    if os.environ.get("BROWSER", "chromium") != "chromium":
        pytest.skip("the requested viewport sweep and screenshots are Chromium-only")

    artifacts.mkdir(parents=True, exist_ok=True)
    (artifacts / "static-showcase-browser.txt").write_text(
        "\n".join(
            [
                "target: static-showcase/index.html via isolated Python static server",
                f"url: {static_site_url}",
                f"browser: {os.environ.get('BROWSER', 'chromium')}",
                f"browser version: {browser.version}",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    viewport_report = [
        f"Browser: {os.environ.get('BROWSER', 'chromium')} {browser.version}",
        "Target: static showcase served by isolated Python HTTP server",
        "Widths: 360px, 768px, 1280px",
        "",
    ]
    for width, expected_procedure_columns, expected_arch_columns, expected_flow_columns in (
        (360, 1, 1, 1),
        (768, 2, 1, 2),
        (1280, 3, 2, 2),
    ):
        page = _open_page(browser, width)
        try:
            response = page.goto(static_site_url, wait_until="networkidle")
            assert response is not None
            assert response.status == 200
            page.locator("h1").wait_for(state="visible")
            metrics = _measure_layout(page)
            assert metrics["documentWidth"] <= width, (
                f"{width}px horizontal page overflow: {metrics}"
            )
            assert metrics["bodyWidth"] <= width, f"{width}px body overflow: {metrics}"
            assert metrics["overflowElements"] == [], (
                f"{width}px clipped/offscreen content: {metrics}"
            )
            assert metrics["clippedText"] == [], f"{width}px clipped text: {metrics}"
            assert metrics["procedureColumns"] == expected_procedure_columns, metrics
            assert metrics["architectureColumns"] == expected_arch_columns, metrics
            assert metrics["flowColumns"] == expected_flow_columns, metrics
            screenshot_name = f"static-showcase-chromium-{width}.png"
            viewport_report.extend(
                [
                    f"{width}px: PASS",
                    f"  document/body width: {metrics['documentWidth']}/{metrics['bodyWidth']}px",
                    f"  grid columns (procedures/architecture/flow): "
                    f"{metrics['procedureColumns']}/{metrics['architectureColumns']}/"
                    f"{metrics['flowColumns']}",
                    f"  offscreen/clipped items: {len(metrics['overflowElements'])}/"
                    f"{len(metrics['clippedText'])}",
                    f"  screenshot: {screenshot_name}",
                    "",
                ]
            )
            page.screenshot(
                path=str(artifacts / screenshot_name),
                full_page=True,
                animations="disabled",
            )
        finally:
            _close_page(page)
    (artifacts / "static-showcase-viewport-results.txt").write_text(
        "\n".join(viewport_report), encoding="utf-8"
    )


def test_skip_link_and_keyboard_focus_are_visible(browser: Any, static_site_url: str) -> None:
    """The first keyboard stop is the visible skip link, with a painted focus ring."""
    page = _open_page(browser, 1280)
    try:
        page.goto(static_site_url, wait_until="networkidle")
        page.keyboard.press("Tab")
        state = page.evaluate(
            """() => {
              const element = document.activeElement;
              const style = getComputedStyle(element);
              const rect = element.getBoundingClientRect();
              return {
                className: String(element.className),
                text: element.textContent.trim(),
                outlineStyle: style.outlineStyle,
                outlineWidth: style.outlineWidth,
                top: rect.top,
                bottom: rect.bottom,
              };
            }"""
        )
        assert "skip-link" in state["className"], state
        assert state["outlineStyle"] != "none", state
        assert float(state["outlineWidth"].removesuffix("px")) >= 2, state
        assert 0 <= state["top"] < state["bottom"] <= 80, state
        page.keyboard.press("Enter")
        assert page.url.endswith("#main"), page.url
        assert page.locator("main#main").is_visible()
    finally:
        _close_page(page)


def test_all_section_navigation_links_and_static_resources_load(
    browser: Any, static_site_url: str
) -> None:
    """All internal section links work and every referenced resource responds."""
    page = _open_page(browser, 1280)
    resource_responses: list[tuple[str, int]] = []
    page.on(
        "response",
        lambda response: resource_responses.append((response.url, response.status)),
    )
    try:
        response = page.goto(static_site_url, wait_until="networkidle")
        assert response is not None
        assert response.status == 200
        stylesheet = page.locator('link[rel="stylesheet"]').get_attribute("href")
        assert stylesheet == "./styles.css", stylesheet
        assert page.evaluate(
            """() => [...document.styleSheets].some((sheet) =>
              new URL(sheet.href).pathname.endsWith('/StrataLab/styles.css'))"""
        )
        failed_local = [
            (url, status)
            for url, status in resource_responses
            if url.startswith(static_site_url) and status >= 400
        ]
        assert failed_local == [], failed_local

        section_links = page.locator('a[href^="#"]')
        hrefs = sorted(
            set(section_links.evaluate_all("anchors => anchors.map(a => a.getAttribute('href'))"))
            - {"#main"}  # The skip link is tested with keyboard activation above.
        )
        for href in hrefs:
            target_id = href.removeprefix("#")
            target = page.locator(f"#{target_id}")
            assert target.count() == 1, f"{href} target missing or duplicated"
            page.locator(f'a[href="{href}"]').first.click()
            assert page.url.endswith(href), f"click did not navigate to {href}: {page.url}"
            assert target.is_visible(), f"{href} target is not visible"

        for navigation in (
            'nav[aria-label="Main navigation"] a[href="#procedures"]',
            'nav[aria-label="Main navigation"] a[href="#architecture"]',
            'nav[aria-label="Main navigation"] a[href="#get-started"]',
        ):
            page.locator(navigation).click()
            assert page.url.endswith(page.locator(navigation).get_attribute("href"))

        external_urls = sorted(
            set(
                page.locator('a[href^="https://"]').evaluate_all(
                    "anchors => anchors.map(a => a.href)"
                )
            )
        )
        for url in external_urls:
            parsed = urlsplit(url)
            assert parsed.scheme == "https", url
            assert parsed.hostname == "github.com", url
            assert parsed.path.startswith("/amirwf3-pixel/StrataLab"), url
            assert "<" not in url, url
            assert ">" not in url, url
    finally:
        _close_page(page)
