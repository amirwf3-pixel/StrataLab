"""Regressions for display defects found while auditing the interface.

Each test here corresponds to one defect that was reproduced before it was
fixed. They are deliberately narrow: they assert what the page says, not what the
engine computes, and no test recomputes a soil value.

What these tests cannot show: that the corrected markup is *announced* correctly,
that the degree sign is rendered by any particular browser's font, or that the
renumbering script behaves in a browser. There is no browser and no screen reader
in this environment; the JavaScript assertions are source-level and say so.
"""

from __future__ import annotations

import re
from collections.abc import Callable, Mapping
from pathlib import Path
from typing import Any

from flask.testing import FlaskClient

#: The stylesheet's sibling script, for the source-level script assertions.
APP_JS = Path(__file__).resolve().parents[2] / "src" / "stratalab" / "web" / "static" / "app.js"


def _units(body: str) -> list[str]:
    """Return the unit labels shown beside the inputs.

    Args:
        body: Rendered HTML.

    Returns:
        The text of every unit badge, in document order.
    """
    return re.findall(r'<span class="unit">([^<]*)</span>', body)


def _selected(body: str) -> list[str]:
    """Return the options the page marks as selected.

    Args:
        body: Rendered HTML.

    Returns:
        The value attribute of every ``selected`` option.
    """
    return re.findall(r'<option value="([^"]*)" selected', body)


def test_the_temperature_unit_is_shown_as_a_degree_sign(client: FlaskClient) -> None:
    """The temperature field's unit is a character, not an escaped HTML entity."""
    body = client.get("/specific-gravity").data.decode()

    assert "°C" in body
    assert "&amp;deg;C" not in body
    assert 'class="unit">&deg;C' not in body


def test_unit_labels_agree_with_the_selector_when_the_unit_is_refused(
    client: FlaskClient,
) -> None:
    """A refused mass unit is not shown as if it were in force.

    Before the fix the three mass fields were labelled with the value the user
    submitted while the selector fell back to an engine unit, so the page
    displayed a unit the form could not submit.
    """
    response = client.post("/water-content", data={"mass_unit": "stone", "container_mass": "40"})

    assert response.status_code == 400
    body = response.data.decode()
    assert _units(body) == ["g", "g", "g"]
    assert _selected(body) == ["g"]
    assert "must be one of" in body


def test_sieve_unit_labels_agree_with_the_selectors_when_units_are_refused(
    client: FlaskClient,
) -> None:
    """Both PSD selectors fall back to the engine's units, and the labels follow."""
    response = client.post(
        "/particle-size-distribution",
        data={"mass_unit": "stone", "opening_unit": "furlong", "total_dry_mass": "1000"},
    )

    assert response.status_code == 400
    body = response.data.decode()
    assert _units(body) == ["g", "g"]
    assert _selected(body) == ["g", "mm"]


def test_a_rejected_result_does_not_deny_the_document_it_shows(client: FlaskClient) -> None:
    """A rejected page shows a document; it must not claim that none exists.

    The engine returns a document with status ``rejected`` and no result value.
    The download section used to say the engine "produced no result document",
    contradicting the JSON section further down the same page.
    """
    response = client.post(
        "/water-content",
        data={
            "mass_unit": "g",
            "container_mass": "0",
            "container_plus_moist_mass": "0",
            "container_plus_dry_mass": "0",
        },
    )

    assert response.status_code == 200
    body = response.data.decode()
    assert "No result." in body
    assert "No file is offered" in body
    assert "produced no result document" not in body
    assert "Complete JSON document" in body
    assert "Status <code>rejected</code>" in body
    assert "cannot be downloaded" in body
    assert "Download result JSON" not in body


def test_the_download_refusal_says_the_document_is_not_offered(client: FlaskClient) -> None:
    """The 409 says the document is not offered, not that it does not exist."""
    response = client.post(
        "/water-content/result.json",
        data={
            "mass_unit": "g",
            "container_mass": "0",
            "container_plus_moist_mass": "0",
            "container_plus_dry_mass": "0",
        },
    )

    assert response.status_code == 409
    assert "no result document is offered" in response.data.decode()


def test_requirement_state_is_readable_by_assistive_technology(
    client: FlaskClient,
    form_of: Callable[[Mapping[str, Any]], dict[str, list[str]]],
    load_fixture: Callable[[str], Any],
) -> None:
    """The met / not-met badge is not hidden from assistive technology.

    The badge is the only text that states whether a prerequisite is met; it was
    marked ``aria-hidden``, so a screen-reader user heard the requirement's name
    and never its state.
    """
    document = load_fixture("psd_case_d_material_loss.json")
    response = client.post("/particle-size-distribution", data=form_of(document))

    assert response.status_code == 200
    body = response.data.decode()
    assert 'class="mark">not met<' in body or 'class="mark">met<' in body
    assert 'aria-hidden="true">met<' not in body
    assert 'aria-hidden="true">not met<' not in body


def test_sieve_row_accessible_names_follow_renumbering() -> None:
    """Source-level: renumbering a sieve row also renumbers its accessible name.

    This is a reading of ``app.js``, not a browser test. The script is not loaded
    anywhere in this suite, and no engine is involved.
    """
    script = APP_JS.read_text(encoding="utf-8")
    renumber = re.search(r"function renumberRows\(body\) \{(.*?)\n  \}", script, re.S)
    assert renumber is not None, "renumberRows is missing from app.js"
    assert "aria-label" in renumber.group(1), "row renumbering leaves the aria-label stale"

    removal = re.search(r'closest\("button\.remove-row"\)(.*?)\n    \}\);', script, re.S)
    assert removal is not None, "the remove-row handler is missing from app.js"
    assert "row-error" in removal.group(1), "a removed row leaves its error line behind"
