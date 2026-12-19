"""Regression tests for the source-level accessibility corrections.

Each test here reads the HTML the application actually renders, or the
behaviour the application actually has, for one finding from the Phase 1
accessibility audit. Nothing here measures a rendered page: there is no browser
and no screen reader in this environment, so these tests establish the markup and
the association between controls and their descriptions, not how any assistive
technology announces them.

The one exception is the sieve-row script: a browser test of it would need a DOM,
so the last test reads ``app.js`` and says in its docstring that it does.
"""

from __future__ import annotations

import re
from collections.abc import Callable, Mapping
from pathlib import Path
from typing import Any

import pytest
from flask.testing import FlaskClient

WEB = Path(__file__).resolve().parents[2] / "src" / "stratalab" / "web"
APP_JS = WEB / "static" / "app.js"
APP_CSS = WEB / "static" / "app.css"

#: A water-content submission that the engine accepts.
VALID_WATER_CONTENT = {
    "mass_unit": "g",
    "container_mass": "40",
    "container_plus_moist_mass": "115",
    "container_plus_dry_mass": "100",
}


def identifiers(body: str) -> list[str]:
    """Return every ``id`` attribute in the order it appears.

    Args:
        body: Rendered HTML.

    Returns:
        The id values.
    """
    return re.findall(r'\sid="([^"]+)"', body)


def references(body: str) -> list[str]:
    """Return every id named by an ``aria-describedby`` attribute.

    Args:
        body: Rendered HTML.

    Returns:
        The referenced ids, with multi-id attributes split.
    """
    named = re.findall(r'aria-describedby="([^"]+)"', body)
    return [item for attribute in named for item in attribute.split()]


def described_by(body: str, element_id: str) -> str:
    """Return the ``aria-describedby`` value of one element.

    Args:
        body: Rendered HTML.
        element_id: The element's id.

    Returns:
        The attribute's value, or an empty string when it has none.
    """
    match = re.search(rf'id="{re.escape(element_id)}"[^>]*?aria-describedby="([^"]+)"', body)
    assert match is not None, f"{element_id} has no aria-describedby"
    return match.group(1)


def assert_references_resolve(body: str) -> None:
    """Assert that every ``aria-describedby`` points at an element on the page.

    Args:
        body: Rendered HTML.
    """
    present = set(identifiers(body))
    missing = sorted({item for item in references(body) if item not in present})
    assert missing == [], f"aria-describedby names ids that are not on the page: {missing}"


def assert_ids_are_unique(body: str) -> None:
    """Assert that no id is used twice.

    Args:
        body: Rendered HTML.
    """
    found = identifiers(body)
    duplicates = sorted({item for item in found if found.count(item) > 1})
    assert duplicates == [], f"duplicate ids: {duplicates}"


def test_every_page_opens_with_a_skip_link_to_the_main_region(client: FlaskClient) -> None:
    """The first focusable element skips the navigation and reaches ``main``."""
    for path in ("/", "/water-content", "/specific-gravity", "/particle-size-distribution"):
        body = client.get(path).data.decode()
        opener = re.search(r"<body>\s*(<a\b[^>]*>)", body)
        assert opener is not None, f"{path} does not open with a link"
        assert 'class="skip"' in opener.group(1), f"{path}: the first element is not the skip link"
        assert 'href="#main"' in opener.group(1), f"{path}: the skip link targets another element"

        main = re.search(r"<main\b([^>]*)>", body)
        assert main is not None, f"{path} has no main element"
        assert 'id="main"' in main.group(1), f"{path}: the skip link's target is missing"
        assert 'tabindex="-1"' in main.group(1), f"{path}: the target cannot receive focus"
        assert identifiers(body).count("main") == 1, f"{path}: the target id is ambiguous"


def test_the_skip_link_is_styled_to_appear_on_focus() -> None:
    """A stylesheet rule moves the link into view when it takes focus.

    Source-level: whether a browser paints the rule is not established here.
    """
    css = APP_CSS.read_text(encoding="utf-8")
    rule = re.search(r"\.skip\s*\{([^}]*)\}", css)
    assert rule is not None, "the skip link has no styling"
    assert "position: absolute" in rule.group(1)
    assert re.search(r"\.skip:focus\s*\{[^}]*top:", css) is not None, (
        "the skip link never becomes visible"
    )


def test_every_column_header_declares_its_scope(
    client: FlaskClient,
    form_of: Callable[[Mapping[str, Any]], dict[str, list[str]]],
    load_fixture: Callable[[str], Any],
) -> None:
    """Column headers are scoped, in the sieve table and in every result table."""
    document = load_fixture("psd_case_d_material_loss.json")
    body = client.post("/particle-size-distribution", data=form_of(document)).data.decode()

    headers = re.findall(r"<th\b([^>]*)>", body)
    assert len(headers) >= 26, "the page's tables are missing"
    unscoped = [attributes for attributes in headers if 'scope="col"' not in attributes]
    assert unscoped == [], f"headers without a scope: {unscoped}"

    for row in re.findall(r"<thead>.*?</thead>", body, re.S):
        cells = re.findall(r"<th\b([^>]*)>", row)
        assert cells, "a header row has no headers"
        assert all('scope="col"' in cell for cell in cells)


def test_an_invalid_field_is_marked_and_describes_its_message(client: FlaskClient) -> None:
    """The field that failed is marked invalid and points at its own message."""
    body = client.post(
        "/water-content",
        data={**VALID_WATER_CONTENT, "container_mass": "not a mass"},
    ).data.decode()

    assert body.count('aria-invalid="true"') == 1
    assert described_by(body, "container_mass") == "container_mass-hint container_mass-error"
    assert re.search(r'id="container_mass-error">Container mass must be a number', body) is not None
    assert_references_resolve(body)
    assert_ids_are_unique(body)


@pytest.mark.parametrize("state", ["untouched", "accepted"])
def test_no_field_is_marked_invalid_unless_it_failed(client: FlaskClient, state: str) -> None:
    """A pristine form and an accepted submission carry no invalid state."""
    if state == "untouched":
        body = client.get("/water-content").data.decode()
    else:
        body = client.post("/water-content", data=VALID_WATER_CONTENT).data.decode()

    assert "aria-invalid" not in body
    assert_references_resolve(body)
    assert described_by(body, "container_mass") == "container_mass-hint"


def test_the_label_names_the_control_and_holds_nothing_else(client: FlaskClient) -> None:
    """Hint and message sit outside the label, so they cannot enter its name."""
    body = client.post(
        "/water-content",
        data={**VALID_WATER_CONTENT, "container_mass": "not a mass"},
    ).data.decode()

    label = re.search(r'<label[^>]*for="container_mass"[^>]*>(.*?)</label>', body, re.S)
    assert label is not None, "the container mass field lost its label"
    assert "Container mass" in label.group(1)
    assert "must be a number" not in label.group(1)
    assert "Empty container" not in label.group(1)

    order = [
        body.index('for="container_mass"'),
        body.index('id="container_mass"'),
        body.index('id="container_mass-hint"'),
        body.index('id="container_mass-error"'),
    ]
    assert order == sorted(order), "the message is not rendered after its control"


def test_a_refused_selector_reports_its_own_error(client: FlaskClient) -> None:
    """A unit the engine does not offer is marked on the selector itself."""
    submitted = {**VALID_WATER_CONTENT, "mass_unit": "stone"}
    body = client.post("/water-content", data=submitted).data.decode()

    assert 'id="mass_unit"' in body
    assert described_by(body, "mass_unit") == "mass_unit-hint mass_unit-error"
    assert re.search(r'id="mass_unit-error">Mass unit must be one of', body) is not None
    assert re.search(r'id="mass_unit"[^>]*aria-invalid="true"', body) is not None
    assert_references_resolve(body)


def test_sieve_rows_have_unique_ids_and_distinct_names(client: FlaskClient) -> None:
    """Every sieve row carries its own ids, names and remove control."""
    body = client.get("/particle-size-distribution").data.decode()

    assert_ids_are_unique(body)
    assert_references_resolve(body)
    rows = re.findall(r'<tr class="sieve-row">.*?</tr>', body, re.S)
    assert len(rows) == 8
    for number, row in enumerate(rows, start=1):
        for field, label in (
            ("label", "Sieve label"),
            ("opening", "Opening"),
            ("mass", "Retained mass"),
        ):
            assert f'id="sieve-{number}-{field}"' in row, f"row {number}: no id for {field}"
            assert f'aria-label="{label}, row {number}"' in row, (
                f"row {number}: wrong name for {field}"
            )
        assert f'aria-label="Remove sieve row {number}"' in row, (
            f"row {number}: the remove button is not distinguishable"
        )


def test_a_failing_sieve_cell_points_at_its_own_message(client: FlaskClient) -> None:
    """Only the offending cell is invalid, and it names its own message cell."""
    body = client.post(
        "/particle-size-distribution",
        data={
            "mass_unit": "g",
            "opening_unit": "mm",
            "total_dry_mass": "1000",
            "pan_mass": "10",
            "sieve": ["", "", ""],
            "opening": ["4.75", "bad", "2.0"],
            "retained_mass": ["100", "150", "120"],
        },
    ).data.decode()

    assert body.count('aria-invalid="true"') == 1
    assert described_by(body, "sieve-2-opening") == "sieve-2-opening-error"
    assert (
        re.search(
            r'<tr class="row-error" data-field="opening">\s*'
            r'<td colspan="5" id="sieve-2-opening-error">Sieve row 2: opening must be a number',
            body,
        )
        is not None
    )
    assert_references_resolve(body)


@pytest.mark.parametrize(
    ("path", "data"),
    [
        ("/", None),
        ("/water-content", VALID_WATER_CONTENT),
        ("/specific-gravity", None),
        ("/particle-size-distribution", None),
    ],
)
def test_no_page_renders_an_id_twice(
    client: FlaskClient, path: str, data: dict[str, str] | None
) -> None:
    """Ids stay unique on the pages that hold form fields and tables."""
    response = client.post(path, data=data) if data else client.get(path)

    assert response.status_code == 200
    assert_ids_are_unique(response.data.decode())


def test_the_sieve_script_writes_row_state_from_one_place() -> None:
    """Source-level: the script rebuilds every row-dependent attribute together.

    This is a reading of ``app.js``. It is not a browser test: the script is not
    executed by this suite, and the assertions say which text it expects to find
    rather than that a browser resolves references as intended.
    """
    script = APP_JS.read_text(encoding="utf-8")
    renumber = re.search(r"function renumberRows\(body\) \{(.*?)\n  \}", script, re.S)
    assert renumber is not None, "renumberRows is missing from app.js"
    body = renumber.group(1)
    for fragment in ("data-field", "input.id", "aria-label", "aria-describedby", "aria-invalid"):
        assert fragment in body, f"renumberRows does not maintain {fragment}"
    assert 'remove.setAttribute("aria-label"' in body, "the remove control keeps a stale name"

    removal = re.search(r'closest\("button\.remove-row"\)(.*?)\n    \}\);', script, re.S)
    assert removal is not None, "the remove-row handler is missing from app.js"
    assert "row-error" in removal.group(1), "a removed row leaves its message behind"
