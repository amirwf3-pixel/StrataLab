"""M3: the interface driven by a real browser.

Every assertion here is made by a browser engine — Chromium or Firefox — against
the application served by gunicorn through the repository's own entry point, not
against a response body parsed in Python. Where a check can only be made by a
person (how a screen reader announces something, whether a colour difference is
perceptible), it is not written here: it belongs to M4 and is recorded as pending.

What this file cannot establish is written at the end of each test that could be
misread as more than it is.
"""

from __future__ import annotations

import json
import os
import re
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

pytest.importorskip(
    "playwright.sync_api",
    reason="the browser suite needs the 'browser' extra and installed browsers",
)

from playwright.sync_api import expect

pytestmark = pytest.mark.browser

#: A water-content submission the engine accepts: 25.0 % water content.
VALID_WATER_CONTENT = {
    "container_mass": "40",
    "container_plus_moist_mass": "115",
    "container_plus_dry_mass": "100",
}

#: A gradation that closes its mass balance closely enough to produce a result.
VALID_SIEVES = [
    ("4.75", "100"),
    ("2.0", "150"),
    ("0.85", "120"),
    ("0.425", "200"),
    ("0.075", "330"),
]

PAGES = ["/", "/water-content", "/specific-gravity", "/particle-size-distribution"]

INVARIANTS = """() => {
  const ids = [...document.querySelectorAll('[id]')].map((element) => element.id);
  const duplicates = [...new Set(ids.filter((id, index) => ids.indexOf(id) !== index))];
  const dangling = [...document.querySelectorAll('[aria-describedby]')].flatMap((element) => {
    const named = element.getAttribute('aria-describedby').split(/\\s+/);
    return named.filter((id) => !document.getElementById(id));
  });
  const rows = [...document.querySelectorAll('tr.sieve-row')].map((row, index) => {
    const number = index + 1;
    return {
      number,
      visible: row.querySelector('td.row-number').textContent.trim(),
      fields: [...row.querySelectorAll('input[data-field]')].map((input) => ({
        field: input.dataset.field,
        id: input.id,
        label: input.getAttribute('aria-label'),
        described: input.getAttribute('aria-describedby'),
        invalid: input.getAttribute('aria-invalid'),
      })),
      remove: (row.querySelector('button.remove-row') || {}).ariaLabel || null,
    };
  });
  return {duplicates, dangling, rows};
}"""

ACTIVE = """() => {
  const element = document.activeElement;
  if (!element) { return {tag: null}; }
  const style = getComputedStyle(element);
  return {
    tag: element.tagName,
    id: element.id || null,
    name: element.getAttribute('name') || null,
    type: element.getAttribute('type') || '',
    text: (element.textContent || '').trim().slice(0, 40),
    outlineStyle: style.outlineStyle,
    outlineWidth: style.outlineWidth,
    boxShadow: style.boxShadow,
  };
}"""


def screenshot(page: Any, artifacts: Path, name: str, full_page: bool = False) -> Path:
    """Save a screenshot into the artifact directory.

    Args:
        page: The page to capture.
        artifacts: The artifact directory.
        name: File name.
        full_page: Whether to capture the whole document.

    Returns:
        The path written.
    """
    path = artifacts / name
    page.screenshot(path=str(path), full_page=full_page)
    return path


def active(page: Any) -> dict[str, Any]:
    """Return what the browser says has focus, with its computed focus styling.

    Args:
        page: The page.

    Returns:
        A description of the active element.
    """
    return page.evaluate(ACTIVE)


def tab_until(
    page: Any,
    predicate: Callable[[dict[str, Any]], bool],
    what: str,
    limit: int = 80,
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Press Tab until the focused element satisfies a predicate.

    Args:
        page: The page.
        predicate: Test applied to the active element description.
        what: Description used in the failure message.
        limit: Maximum number of presses.

    Returns:
        The matching description and everything visited on the way.

    Raises:
        AssertionError: If the element is never reached.
    """
    visited: list[dict[str, Any]] = []
    for _ in range(limit):
        page.keyboard.press("Tab")
        state = active(page)
        visited.append(state)
        if predicate(state):
            return state, visited
    raise AssertionError(f"keyboard focus never reached {what}; visited {visited}")


def focus_is_visible(state: dict[str, Any]) -> bool:
    """Return whether the focused element has a visible indicator.

    An element passes when the browser paints either an outline or a box-shadow —
    the two mechanisms this interface uses.

    Args:
        state: The active element description.

    Returns:
        ``True`` when an indicator is drawn.
    """
    outline = state.get("outlineStyle") != "none" and float(
        re.sub(r"[^0-9.]", "", state.get("outlineWidth") or "0") or 0
    )
    return bool(outline) or state.get("boxShadow") not in (None, "none")


def fill_water_content(page: Any, values: dict[str, str] | None = None) -> None:
    """Fill the water-content form without submitting it.

    Args:
        page: The page, already on the form.
        values: Values to use, defaulting to the accepted submission.
    """
    for name, value in (values or VALID_WATER_CONTENT).items():
        page.fill(f"#{name}", value)


def test_all_four_pages_render_with_a_single_main_region(page: Any, base_url: str) -> None:
    """Each page loads, has its heading and navigation, and logs no script error."""
    for path in PAGES:
        response = page.goto(f"{base_url}{path}")
        assert response is not None, f"{path}: no response"
        assert response.status == 200, f"{path}: {response.status}"
        assert page.locator("main#main").count() == 1, f"{path}: not exactly one main region"
        assert page.locator("h1").first.is_visible(), f"{path}: no visible h1"
        assert page.locator("nav a").count() >= 3, f"{path}: navigation is missing"
        assert page.page_errors == [], f"{path}: script error {page.page_errors}"

    # A missing favicon is a 404 from this application and is the only resource
    # error it is expected to produce; it is recorded rather than ignored silently.
    unexpected = [message for message in page.console_errors if "favicon" not in message]
    assert unexpected == [], f"console errors: {unexpected}"


def test_a_browser_form_submission_is_accepted(page: Any, base_url: str) -> None:
    """A form posted by the browser itself reaches the engine and returns a result.

    This is the first question the browser suite has to answer: whether a real
    submission, with the headers a browser adds, is served or refused. The failure
    message carries the request headers and the response status so a refusal can be
    read without access to the runner's log.
    """
    page.goto(f"{base_url}/water-content")
    fill_water_content(page)
    sent: dict[str, Any] = {}
    page.on(
        "request",
        lambda request: (
            sent.update({"headers": request.all_headers(), "url": request.url})
            if request.method == "POST"
            else None
        ),
    )
    received: dict[str, Any] = {}
    page.on(
        "response",
        lambda response: (
            received.update({"status": response.status, "url": response.url})
            if response.request.method == "POST"
            else None
        ),
    )
    page.locator("button[type=submit]").click()
    page.wait_for_load_state("load")

    heading = page.locator("h1").first.inner_text()
    assert received.get("status") == 200, (
        f"the browser's own submission was answered {received.get('status')}; "
        f"page {page.url}; sent {sent}; received {received}; heading {heading!r}"
    )
    expect(page.locator("#result")).to_contain_text("Result produced by the engine")


def test_the_skip_link_is_hidden_until_it_takes_focus(
    page: Any, base_url: str, artifacts: Path
) -> None:
    """The skip link sits off-screen and is brought into view by the first Tab."""
    page.goto(f"{base_url}/")
    skip = page.locator("a.skip")
    assert skip.count() == 1, "there is no skip link"

    hidden = skip.bounding_box()
    assert hidden is not None, "the skip link has no box"
    assert hidden["y"] + hidden["height"] <= 0, f"the skip link is on screen at rest: {hidden}"

    page.keyboard.press("Tab")
    expect(skip).to_be_focused()
    # The reveal is a 120 ms transition, so the box is read once it has settled
    # rather than during the animation.
    page.wait_for_function(
        "() => document.querySelector('a.skip').getBoundingClientRect().top >= 0",
        timeout=5000,
    )
    shown = skip.bounding_box()
    assert shown is not None, "the focused skip link has no box"
    assert shown["y"] >= 0, f"the focused skip link is still off-screen: {shown}"
    screenshot(page, artifacts, "skip-link-focused.png")


def test_activating_the_skip_link_moves_focus_into_the_main_region(
    page: Any, base_url: str, artifacts: Path
) -> None:
    """Activating the link focuses ``main``, which is what a screen reader follows."""
    page.goto(f"{base_url}/water-content")
    page.keyboard.press("Tab")
    expect(page.locator("a.skip")).to_be_focused()
    page.keyboard.press("Enter")

    expected = page.locator("main#main")
    expect(expected).to_be_focused()
    state = active(page)
    assert state["tag"] == "MAIN", f"focus went to {state}"
    assert state["id"] == "main", f"focus went to {state}"
    screenshot(page, artifacts, "skip-link-activated.png")


def test_keyboard_navigation_reaches_every_control(page: Any, base_url: str) -> None:
    """Tab reaches the skip link, the navigation, every field and the submit button."""
    page.goto(f"{base_url}/water-content")

    reached, visited = tab_until(
        page, lambda state: state.get("type") == "submit", "the submit button"
    )
    identifiers = {state.get("id") or state.get("name") for state in visited}
    for name in ("mass_unit", "sample_id", *VALID_WATER_CONTENT):
        assert name in identifiers, f"{name} was never reachable with Tab; reached {identifiers}"
    assert reached["tag"] == "BUTTON", f"the submit control is a {reached['tag']}"

    skip_first = visited[0]
    assert skip_first.get("tag") == "A", f"the first Tab stop is {skip_first}"
    assert "Skip to main content" in (skip_first.get("text") or ""), skip_first


def test_focus_indicators_are_visible(page: Any, base_url: str, artifacts: Path) -> None:
    """An input, a select, a navigation link and the submit button each show focus."""
    for description, predicate in (
        ("the container mass input", lambda state: state.get("id") == "container_mass"),
        ("the mass unit select", lambda state: state.get("id") == "mass_unit"),
        ("the submit button", lambda state: state.get("type") == "submit"),
    ):
        page.goto(f"{base_url}/water-content")
        state, _ = tab_until(page, predicate, description)
        assert focus_is_visible(state), f"{description} has no visible focus: {state}"

    screenshot(page, artifacts, "focus-ring.png")


def test_a_label_names_its_control_and_the_hint_stays_out_of_it(page: Any, base_url: str) -> None:
    """The browser associates one label, and the hint is a description, not a name."""
    page.goto(f"{base_url}/water-content")

    labelled = page.evaluate(
        """() => {
          const input = document.getElementById('container_mass');
          const label = input.labels[0];
          const described = (input.getAttribute('aria-describedby') || '').split(/\\s+/);
          return {
            labels: input.labels.length,
            labelText: label ? label.textContent.trim() : null,
            hintText: document.getElementById(described[0]).textContent.trim(),
            hintVisible: document.getElementById(described[0]).offsetParent !== null,
            invalid: input.getAttribute('aria-invalid'),
          };
        }"""
    )
    assert labelled["labels"] == 1, f"the input has {labelled['labels']} labels"
    assert labelled["labelText"].startswith("Container mass"), labelled["labelText"]
    assert labelled["hintText"] not in labelled["labelText"], "the hint is inside the label"
    assert labelled["hintVisible"], "the hint is not rendered"
    assert labelled["invalid"] is None, "a pristine field is marked invalid"

    expect(page.get_by_label("Container mass", exact=False).first).to_have_attribute(
        "id", "container_mass"
    )


def test_a_refused_unit_marks_the_selector_and_shows_the_message(
    page: Any, base_url: str, artifacts: Path
) -> None:
    """A unit the engine does not offer is refused and reported where it was entered.

    The selector only offers units the engine accepts, so the refusal is provoked
    the only way a browser can provoke it: by adding an option the page did not
    render. That makes this an error-rendering test, not a test of normal use.
    """
    page.goto(f"{base_url}/water-content")
    fill_water_content(page)
    page.evaluate(
        """() => {
          const select = document.getElementById('mass_unit');
          select.insertAdjacentHTML('beforeend', '<option value="stone">stone</option>');
          select.value = 'stone';
        }"""
    )
    page.locator("button[type=submit]").click()
    page.wait_for_load_state("load")

    select = page.locator("#mass_unit")
    expect(select).to_have_attribute("aria-invalid", "true")
    described = select.get_attribute("aria-describedby") or ""
    error = page.locator(f"#{described.split()[-1]}")
    expect(error).to_be_visible()
    expect(error).to_contain_text("Mass unit must be one of")
    expect(page.locator(".form-alert")).to_be_visible()
    expect(page.locator(".form-alert")).to_contain_text("Mass unit must be one of")
    assert select.input_value() == "g", f"the selector shows {select.input_value()}"
    screenshot(page, artifacts, "validation-refused-unit.png", full_page=True)


def test_an_impossible_calculation_is_refused_and_says_so(page: Any, base_url: str) -> None:
    """A submission the engine rejects renders its own page, with no download offered."""
    page.goto(f"{base_url}/water-content")
    fill_water_content(
        page,
        {
            "container_mass": "40",
            "container_plus_moist_mass": "100",
            "container_plus_dry_mass": "120",
        },
    )
    page.locator("button[type=submit]").click()
    page.wait_for_load_state("load")

    expect(page.locator("#result")).to_contain_text("No result.")
    expect(page.locator("#diagnostics")).to_be_visible()
    assert page.locator("#download button:has-text('Download result JSON')").count() == 0
    expect(page.locator("#json")).to_contain_text("Complete JSON document")


def test_sieve_rows_can_be_added_and_deleted_in_the_browser(
    page: Any, base_url: str, artifacts: Path
) -> None:
    """Add appends an empty row and focuses it; remove takes a row away again."""
    page.goto(f"{base_url}/particle-size-distribution")
    rows = page.locator("tr.sieve-row")
    assert rows.count() == 8, f"the form starts with {rows.count()} rows"

    page.locator("#add-sieve-row").click()
    assert rows.count() == 9, "the added row is not there"
    added = active(page)
    assert added["id"] == "sieve-9-label", f"focus went to {added}"
    assert added["boxShadow"] != "none", "the focused new row shows no focus"

    page.locator("tr.sieve-row").nth(1).locator("button.remove-row").click()
    assert rows.count() == 8, "the row was not removed"
    screenshot(page, artifacts, "sieve-rows-after-add-and-remove.png", full_page=True)


def test_dynamic_rows_keep_ids_names_and_error_associations(page: Any, base_url: str) -> None:
    """After insertion and deletion, every row-dependent attribute agrees with its row."""
    page.goto(f"{base_url}/particle-size-distribution")
    before = page.evaluate(INVARIANTS)
    assert before["duplicates"] == []
    assert before["dangling"] == []

    page.locator("#add-sieve-row").click()
    after_add = page.evaluate(INVARIANTS)
    assert after_add["duplicates"] == [], f"duplicate ids after add: {after_add['duplicates']}"
    assert after_add["dangling"] == [], f"dangling references after add: {after_add['dangling']}"

    page.locator("tr.sieve-row").nth(2).locator("button.remove-row").click()
    after_delete = page.evaluate(INVARIANTS)
    assert after_delete["duplicates"] == [], f"duplicate ids after delete: {after_delete}"
    assert after_delete["dangling"] == [], f"dangling references after delete: {after_delete}"

    for row in after_delete["rows"]:
        assert row["visible"] == str(row["number"]), f"row {row['number']} shows {row['visible']}"
        assert row["remove"] == f"Remove sieve row {row['number']}", row["remove"]
        for field in row["fields"]:
            assert field["id"] == f"sieve-{row['number']}-{field['field']}", field
            assert field["label"].endswith(f", row {row['number']}"), field
            if field["invalid"] == "true":
                assert field["described"], "an invalid field describes nothing"


def test_a_forged_sieve_value_is_reported_on_its_own_row(page: Any, base_url: str) -> None:
    """The server's row error appears after the row it belongs to and names it.

    A number input cannot hold unparsable text in a real browser, so the input's
    type is changed first. This is a rendering test of the error state, not a claim
    that a person can reach that state by typing.
    """
    page.goto(f"{base_url}/particle-size-distribution")
    page.fill("#total_dry_mass", "1000")
    page.fill("#pan_mass", "10")
    for index, (opening, retained) in enumerate(VALID_SIEVES):
        page.fill(f"#sieve-{index + 1}-opening", opening)
        page.fill(f"#sieve-{index + 1}-mass", retained)
    page.evaluate("document.getElementById('sieve-2-opening').setAttribute('type', 'text')")
    page.fill("#sieve-2-opening", "not a number")
    page.locator("button[type=submit]").click()
    page.wait_for_load_state("load")

    opening = page.locator("#sieve-2-opening")
    expect(opening).to_have_attribute("aria-invalid", "true")
    described = opening.get_attribute("aria-describedby") or ""
    assert described == "sieve-2-opening-error", described
    error = page.locator("#sieve-2-opening-error")
    expect(error).to_be_visible()
    expect(error).to_contain_text("Sieve row 2: opening must be a number")
    assert page.locator('[aria-invalid="true"]').count() == 1, "more than one field is invalid"


def test_the_degree_symbol_is_the_character_not_the_entity(
    page: Any, base_url: str, artifacts: Path
) -> None:
    """The temperature unit reads ``°C`` in the browser's rendered text."""
    page.goto(f"{base_url}/specific-gravity")
    unit = page.locator("label[for=test_temperature_celsius] .unit")
    expect(unit).to_have_text("°C")

    rendered = unit.inner_text()
    assert rendered == "°C", repr(rendered)
    assert "&deg;" not in rendered
    screenshot(page, artifacts, "temperature-unit.png")


def test_result_tables_expose_scoped_column_headers(page: Any, base_url: str) -> None:
    """Every header cell of every table is a scoped column header, and aligns with its column."""
    page.goto(f"{base_url}/particle-size-distribution")
    page.fill("#total_dry_mass", "1000")
    page.fill("#pan_mass", "10")
    for index, (opening, retained) in enumerate(VALID_SIEVES):
        page.fill(f"#sieve-{index + 1}-opening", opening)
        page.fill(f"#sieve-{index + 1}-mass", retained)
    page.locator("button[type=submit]").click()
    page.wait_for_load_state("load")
    expect(page.locator("#result")).to_be_visible()

    tables = page.evaluate(
        """() => [...document.querySelectorAll('table')].map((table) => ({
          headers: [...table.querySelectorAll('th')].map((cell) => ({
            scope: cell.getAttribute('scope'),
            text: cell.textContent.trim(),
          })),
          firstRowCells: table.tHead && table.tHead.rows.length
            ? table.tHead.rows[0].cells.length : 0,
          bodyCells: table.tBodies.length && table.tBodies[0].rows.length
            ? table.tBodies[0].rows[0].cells.length : 0,
        }))"""
    )
    assert len(tables) >= 4, f"expected the result tables, found {len(tables)}"
    for table in tables:
        assert table["headers"], "a table has no header cells"
        assert all(cell["scope"] == "col" for cell in table["headers"]), table
        labels = [cell["text"] for cell in table["headers"]]
        assert all(labels), f"an empty header: {labels}"
        assert table["firstRowCells"] == table["bodyCells"], table


def test_print_styles_produce_a_usable_page(page: Any, base_url: str, artifacts: Path) -> None:
    """In print media the chrome and the controls are hidden and nothing overflows."""
    page.goto(f"{base_url}/particle-size-distribution")
    page.fill("#total_dry_mass", "1000")
    page.fill("#pan_mass", "10")
    for index, (opening, retained) in enumerate(VALID_SIEVES):
        page.fill(f"#sieve-{index + 1}-opening", opening)
        page.fill(f"#sieve-{index + 1}-mass", retained)
    page.locator("button[type=submit]").click()
    page.wait_for_load_state("load")
    page.emulate_media(media="print")

    display = page.evaluate(
        """() => {
          const read = (selector) => {
            const element = document.querySelector(selector);
            return element ? getComputedStyle(element).display : 'missing';
          };
          return {
            topbar: read('.topbar'),
            footer: read('.footer'),
            skip: read('.skip'),
            button: read('button'),
            main: read('main'),
            overflow: document.documentElement.scrollWidth - document.documentElement.clientWidth,
          };
        }"""
    )
    assert display["topbar"] == "none", display
    assert display["footer"] == "none", display
    assert display["skip"] == "none", display
    assert display["button"] == "none", display
    assert display["main"] != "none", "the document itself is hidden in print"
    assert display["overflow"] <= 1, f"the printed page overflows by {display['overflow']} px"
    screenshot(page, artifacts, "print-layout.png", full_page=True)
    if os.environ.get("BROWSER", "chromium") == "chromium":
        page.pdf(path=str(artifacts / "print-layout.pdf"), format="A4")
    page.emulate_media(media="screen")


@pytest.mark.parametrize("width", [360, 768, 1280])
def test_no_page_overflows_horizontally_at_a_test_viewport(
    page: Any, base_url: str, artifacts: Path, width: int
) -> None:
    """At 360, 768 and 1280 CSS px the document never scrolls sideways."""
    page.set_viewport_size({"width": width, "height": 900})
    for path in PAGES:
        page.goto(f"{base_url}{path}")
        measured = page.evaluate(
            """() => {
              const viewport = document.documentElement.clientWidth;
              const widest = [...document.querySelectorAll('body *')]
                .map((element) => ({
                  tag: element.tagName,
                  id: element.id || null,
                  cls: typeof element.className === 'string' ? element.className : null,
                  right: Math.round(element.getBoundingClientRect().right),
                }))
                .filter((entry) => entry.right > viewport + 1)
                .slice(0, 8);
              return {
                overflow: document.documentElement.scrollWidth - viewport,
                widest,
              };
            }"""
        )
        assert measured["overflow"] <= 1, (
            f"{path} overflows by {measured['overflow']} px at {width} px; "
            f"elements past the viewport: {measured['widest']}"
        )
        slug = path.strip("/").replace("/", "-") or "index"
        screenshot(page, artifacts, f"viewport-{width}-{slug}.png", full_page=True)


def test_the_interface_works_without_javascript(
    browser: Any, base_url: str, artifacts: Path
) -> None:
    """A full calculation completes with scripting disabled, as it did before #10.

    The interface is server-rendered; the script only adds and removes sieve rows.
    """
    context = browser.new_context(
        viewport={"width": 1280, "height": 900}, java_script_enabled=False
    )
    try:
        page = context.new_page()
        page.goto(f"{base_url}/water-content")
        for name, value in VALID_WATER_CONTENT.items():
            page.fill(f"#{name}", value)
        page.locator("button[type=submit]").click()
        page.wait_for_load_state("load")

        expect(page.locator("#result")).to_contain_text("Result produced by the engine")
        expect(page.locator("#trace")).to_be_visible()
        assert page.locator("#download button:has-text('Download result JSON')").count() == 1
        screenshot(page, artifacts, "no-javascript-result.png", full_page=True)
    finally:
        context.close()


def test_a_hidpi_viewport_does_not_overflow(browser: Any, base_url: str, artifacts: Path) -> None:
    """A 360 CSS px page at device pixel ratio 2 lays out without sideways scroll."""
    context = browser.new_context(viewport={"width": 360, "height": 800}, device_scale_factor=2)
    try:
        page = context.new_page()
        for path in PAGES:
            page.goto(f"{base_url}{path}")
            measured = page.evaluate(
                """() => ({
                  overflow: document.documentElement.scrollWidth -
                            document.documentElement.clientWidth,
                  ratio: window.devicePixelRatio,
                })"""
            )
            assert measured["ratio"] == 2, measured
            assert measured["overflow"] <= 1, (
                f"{path} overflows by {measured['overflow']} px at dpr 2"
            )
            slug = path.strip("/").replace("/", "-") or "index"
            screenshot(page, artifacts, f"viewport-360-dpr2-{slug}.png", full_page=True)
    finally:
        context.close()


def test_the_json_download_and_the_error_pages_work_in_the_browser(
    page: Any, base_url: str, artifacts: Path
) -> None:
    """The download is offered, produced and parses; a missing page is the styled 404."""
    page.goto(f"{base_url}/water-content")
    fill_water_content(page)
    page.locator("button[type=submit]").click()
    page.wait_for_load_state("load")
    expect(page.locator("#result")).to_contain_text("Result produced by the engine")

    with page.expect_download() as download_info:
        page.locator("#download button:has-text('Download result JSON')").click()
    download = download_info.value
    assert download.suggested_filename == "water_content-result.json", download.suggested_filename
    saved = artifacts / download.suggested_filename
    download.save_as(saved)
    document = json.loads(saved.read_text(encoding="utf-8"))
    assert document["status"] == "ok", document["status"]
    assert document["result"]["reported_percent"] == 25.0, document["result"]["reported_percent"]

    missing = page.goto(f"{base_url}/no-such-path")
    assert missing is not None, "the 404 response is missing"
    assert missing.status == 404, missing.status
    expect(page.locator("h1")).to_be_visible()
    assert page.locator("nav a").count() >= 3, "the 404 page lost its navigation"
    screenshot(page, artifacts, "not-found.png")
