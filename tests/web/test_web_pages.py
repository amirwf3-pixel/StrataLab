"""End-to-end tests of the interface pages against the real engine.

Every assertion here is about what the engine reported. The tests never compute
an expected soil value themselves: they compare the rendered page and the
downloaded file with the document the engine produced for the same input.
"""

from __future__ import annotations

import html
import importlib
import json
import re
import sys
from collections.abc import Callable, Mapping
from pathlib import Path
from runpy import run_module
from typing import Any

import pytest
from flask import Flask
from flask.testing import FlaskClient

from stratalab.cli import main as cli_main
from stratalab.procedures import registered_procedures
from stratalab.serialization import build_output
from stratalab.web.app import PAGES
from stratalab.web.app import main as web_main

SLUG_BY_ID = {page.procedure_id: page.slug for page in PAGES}


def engine_document(procedure_id: str, document: Mapping[str, Any]) -> dict[str, Any]:
    """Return the engine's output for ``document``.

    Args:
        procedure_id: Canonical procedure identifier.
        document: The input document.

    Returns:
        The output document built by the same function the CLI uses.
    """
    contract, calculate = registered_procedures()[procedure_id]
    return build_output(document, calculate(document), contract)


def echoed_input(body: str) -> dict[str, Any]:
    """Return the input document echoed into a result page.

    Args:
        body: The rendered HTML.

    Returns:
        The parsed input document.
    """
    match = re.search(r'<pre class="json">(.*?)</pre>', body, re.S)
    assert match is not None, "the page does not echo the input document"
    return json.loads(match.group(1))


def test_index_lists_every_registered_procedure(client: FlaskClient) -> None:
    """The start page offers a page for every procedure in the registry."""
    response = client.get("/")

    assert response.status_code == 200
    body = response.data.decode()
    assert set(SLUG_BY_ID) == set(registered_procedures()), (
        "every registered procedure needs a page; register it in stratalab.web.app.PAGES"
    )
    for procedure_id, (contract, _calculate) in registered_procedures().items():
        assert contract.title in body
        assert f"/{SLUG_BY_ID[procedure_id]}" in body


@pytest.mark.parametrize("page", PAGES, ids=[page.slug for page in PAGES])
def test_every_page_renders_a_form(client: FlaskClient, page: Any) -> None:
    """Every procedure page renders with its inputs and no result."""
    response = client.get(f"/{page.slug}")

    assert response.status_code == 200
    body = response.data.decode()
    assert '<form method="post"' in body
    assert "Calculation trace" not in body


def test_water_content_shows_the_engine_document(
    client: FlaskClient,
    form_of: Callable[[Mapping[str, Any]], dict[str, list[str]]],
    load_fixture: Callable[[str], Any],
) -> None:
    """A water content submission renders the result, trace and diagnostics."""
    document = load_fixture("wc_g_basic.json")
    output = engine_document("water_content", document)

    response = client.post("/water-content", data=form_of(document))

    assert response.status_code == 200
    body = response.data.decode()
    result = output["result"]
    assert "Result produced by the engine." in body
    assert f"{result['reported_percent']:.1f}" in body
    assert f"{result['reported_decimals']} decimal place" in body
    diagnostic = output["diagnostics"][0]
    assert diagnostic["code"] in body
    assert diagnostic["severity"] in body
    assert html.escape(output["trace"]["steps"][0]["label"]) in body
    assert f"{len(output['trace']['steps'])} steps" in body
    assert html.escape(output["conformance_note"]) in body
    assert "Download result JSON" in body
    assert echoed_input(body)["container_mass"] == pytest.approx(40.0)


def test_specific_gravity_reports_the_engine_values(
    client: FlaskClient,
    form_of: Callable[[Mapping[str, Any]], dict[str, list[str]]],
    load_fixture: Callable[[str], Any],
) -> None:
    """Both specific gravity routes reach the engine and show its result."""
    for fixture in ("sg_oven_dry_g.json", "sg_moist_g.json"):
        document = load_fixture(fixture)
        output = engine_document("specific_gravity", document)

        response = client.post("/specific-gravity", data=form_of(document))

        assert response.status_code == 200
        body = response.data.decode()
        result = output["result"]
        assert f"{result['reported_specific_gravity']:.2f}" in body
        assert f"{result['specific_gravity_20c']:.6g}" in body
        assert result["method"] in body
        assert echoed_input(body)["method"] == document["method"]


def test_specific_gravity_reports_a_field_the_route_does_not_use(client: FlaskClient) -> None:
    """A mass from the other route is passed through and reported by the engine."""
    response = client.post(
        "/specific-gravity",
        data={
            "method": "moist",
            "mass_unit": "g",
            "test_temperature_celsius": "20",
            "pycnometer_water_mass": "650",
            "pycnometer_soil_water_mass": "665.625",
            "moist_soil_mass": "31.25",
            "water_content_percent": "25",
            "dry_soil_mass": "25",
        },
    )

    assert response.status_code == 200
    assert "SG_FIELD_NOT_USED_BY_METHOD" in response.data.decode()


def test_particle_size_distribution_draws_bounds_and_withholds_finality(
    client: FlaskClient,
    form_of: Callable[[Mapping[str, Any]], dict[str, list[str]]],
    load_fixture: Callable[[str], Any],
) -> None:
    """The gradation page draws two bounds and repeats the withheld finality."""
    document = load_fixture("psd_case_d_material_loss.json")
    output = engine_document("particle_size_distribution", document)
    result = output["result"]

    response = client.post("/particle-size-distribution", data=form_of(document))

    assert response.status_code == 200
    body = response.data.decode()
    assert "Passing band" in body
    assert body.count("<polyline") == 2
    assert body.count("<polygon") == 1
    assert "finality withheld" in body
    assert "PSD_FINALITY_WITHHELD" in body
    for blocker in result["engineering_finality"]["blockers"]:
        assert blocker in body
    assert result["mass_balance"]["classification"] in body
    assert result["acceptance_criterion"]["statement"] in body
    assert f"{result['curve'][-1]['percent_passing_upper_bound_reported']}" in body


@pytest.mark.parametrize(
    ("slug", "fixture", "code"),
    [
        ("water-content", "wc_rejected_zero_solids.json", "WC_ZERO_OR_NEGATIVE_DRY_MASS"),
        ("specific-gravity", "sg_rejected_impossible.json", "SG_DISPLACED_WATER_NOT_POSITIVE"),
        (
            "particle-size-distribution",
            "psd_rejected_over_recovery.json",
            "PSD_RECOVERED_MASS_EXCEEDS_TOTAL",
        ),
    ],
)
def test_rejected_input_is_shown_as_a_rejection(
    client: FlaskClient,
    form_of: Callable[[Mapping[str, Any]], dict[str, list[str]]],
    load_fixture: Callable[[str], Any],
    slug: str,
    fixture: str,
    code: str,
) -> None:
    """When the engine produces no result, the page says so and offers no file."""
    data = form_of(load_fixture(fixture))

    page = client.post(f"/{slug}", data=data)
    assert page.status_code == 200
    body = page.data.decode()
    assert "No result." in body
    assert code in body
    assert "Download result JSON" not in body

    download = client.post(f"/{slug}/result.json", data=data)
    assert download.status_code == 409
    assert "no result document" in download.data.decode()


def test_unparsable_number_is_refused_before_the_engine(client: FlaskClient) -> None:
    """A value that is not a number is a form error, not a calculation."""
    response = client.post(
        "/water-content",
        data={
            "mass_unit": "g",
            "container_mass": "heavy",
            "container_plus_moist_mass": "115",
            "container_plus_dry_mass": "100",
        },
    )

    assert response.status_code == 400
    body = response.data.decode()
    assert "must be a number" in body
    assert "Calculation trace" not in body
    assert "Download result JSON" not in body


def test_download_is_byte_identical_to_the_command_line(
    client: FlaskClient,
    form_of: Callable[[Mapping[str, Any]], dict[str, list[str]]],
    load_fixture: Callable[[str], Any],
    tmp_path: Path,
) -> None:
    """The downloaded file is exactly what ``stratalab calc`` writes."""
    document = load_fixture("sg_oven_dry_g.json")
    data = form_of(document)

    page = client.post("/specific-gravity", data=data)
    assert page.status_code == 200
    submitted_document = echoed_input(page.data.decode())

    download = client.post("/specific-gravity/result.json", data=data)
    assert download.status_code == 200
    assert download.headers["Content-Type"].startswith("application/json")
    assert "attachment" in download.headers["Content-Disposition"]

    input_path = tmp_path / "input.json"
    input_path.write_text(json.dumps(submitted_document), encoding="utf-8")
    output_path = tmp_path / "cli-result.json"
    exit_code = cli_main(["calc", "specific-gravity", str(input_path), "-o", str(output_path)])

    assert exit_code == 0
    assert output_path.read_bytes() == download.data


def test_mass_unit_is_passed_to_the_engine(client: FlaskClient) -> None:
    """Choosing kilograms instead of grams changes nothing but the echo."""
    grams = client.post(
        "/water-content",
        data={
            "mass_unit": "g",
            "container_mass": "40",
            "container_plus_moist_mass": "115",
            "container_plus_dry_mass": "100",
        },
    )
    kilograms = client.post(
        "/water-content",
        data={
            "mass_unit": "kg",
            "container_mass": "0.04",
            "container_plus_moist_mass": "0.115",
            "container_plus_dry_mass": "0.1",
        },
    )

    assert grams.status_code == kilograms.status_code == 200
    assert "25.0" in grams.data.decode()
    assert "25.0" in kilograms.data.decode()
    assert echoed_input(kilograms.data.decode())["mass_unit"] == "kg"


def test_missing_inputs_are_reported_by_the_engine(client: FlaskClient) -> None:
    """An incomplete record reaches the engine and is answered by its diagnostics."""
    response = client.post("/water-content", data={"mass_unit": "g", "container_mass": "40"})

    assert response.status_code == 200
    body = response.data.decode()
    assert "No result." in body
    assert "WC_" in body


def test_unknown_page_is_not_found(client: FlaskClient) -> None:
    """An unknown address renders the not-found page."""
    response = client.get("/no-such-procedure")

    assert response.status_code == 404
    assert "Page not found" in response.data.decode()


def test_download_refuses_an_unparsable_document(client: FlaskClient) -> None:
    """The download route refuses a form it cannot read."""
    response = client.post(
        "/particle-size-distribution/result.json",
        data={"mass_unit": "g", "opening_unit": "mm", "total_dry_mass": "not a mass"},
    )

    assert response.status_code == 400
    assert "could not be read" in response.data.decode()


def test_launcher_binds_the_loopback_interface(monkeypatch: pytest.MonkeyPatch) -> None:
    """The documented launch command serves on 127.0.0.1 and returns cleanly."""
    recorded: dict[str, Any] = {}

    def fake_run(
        self: Flask,
        host: str | None = None,
        port: int | None = None,
        **kwargs: Any,
    ) -> None:
        """Record how the application was asked to serve.

        Args:
            self: The application being served.
            host: Requested bind address.
            port: Requested port.
            kwargs: Further serving options.
        """
        recorded.update(host=host, port=port, debug=kwargs.get("debug"))

    monkeypatch.setattr(Flask, "run", fake_run)

    assert web_main(["--port", "8765"]) == 0
    assert recorded == {"host": "127.0.0.1", "port": 8765, "debug": False}


def test_an_unsupported_unit_is_refused(client: FlaskClient) -> None:
    """A selector value outside the engine's units is a form error."""
    response = client.post("/water-content", data={"mass_unit": "stone", "container_mass": "40"})

    assert response.status_code == 400
    assert "must be one of" in response.data.decode()


def test_a_sieve_cell_that_is_not_a_number_is_refused(client: FlaskClient) -> None:
    """A bad cell names the row and keeps the table for correction."""
    response = client.post(
        "/particle-size-distribution",
        data={
            "mass_unit": "g",
            "opening_unit": "mm",
            "total_dry_mass": "1000",
            "pan_mass": "10",
            "sieve": ["No. 4"],
            "opening": ["4.75"],
            "retained_mass": ["heavy"],
        },
    )

    assert response.status_code == 400
    body = response.data.decode()
    assert "Sieve row 1: retained mass must be a number" in body
    assert 'value="No. 4"' in body


@pytest.mark.parametrize(
    ("data", "code"),
    [
        (
            {
                "mass_unit": "g",
                "opening_unit": "mm",
                "total_dry_mass": "1000",
                "pan_mass": "10",
                "sieve": ["No. 4"],
                "opening": ["4.75"],
                "retained_mass": [""],
            },
            "PSD_SIEVE_ENTRY_INVALID",
        ),
        (
            {"mass_unit": "g", "opening_unit": "mm", "total_dry_mass": "1000", "pan_mass": "10"},
            "PSD_FIELD_MISSING",
        ),
    ],
)
def test_incomplete_sieve_records_are_answered_by_the_engine(
    client: FlaskClient, data: dict[str, Any], code: str
) -> None:
    """An incomplete table is passed through and rejected with a diagnostic."""
    response = client.post("/particle-size-distribution", data=data)

    assert response.status_code == 200
    body = response.data.decode()
    assert "No result." in body
    assert code in body


def test_blank_sieve_rows_are_ignored(client: FlaskClient) -> None:
    """Spare empty rows do not reach the engine as sieve entries."""
    response = client.post(
        "/particle-size-distribution",
        data={
            "mass_unit": "g",
            "opening_unit": "mm",
            "total_dry_mass": "1000",
            "pan_mass": "10",
            "sieve": ["", ""],
            "opening": ["", ""],
            "retained_mass": ["", ""],
        },
    )

    assert response.status_code == 200
    assert "PSD_FIELD_MISSING" in response.data.decode()


def test_sieve_rows_without_labels_reach_the_engine(client: FlaskClient) -> None:
    """A row with an opening and a mass needs no label to be submitted."""
    response = client.post(
        "/particle-size-distribution",
        data={
            "mass_unit": "g",
            "opening_unit": "mm",
            "total_dry_mass": "1000",
            "pan_mass": "10",
            "sieve": [""],
            "opening": ["4.75"],
            "retained_mass": ["400"],
        },
    )

    assert response.status_code == 200
    body = response.data.decode()
    assert echoed_input(body)["sieves"] == [{"opening": 4.75, "retained_mass": 400.0}]


def test_specific_gravity_number_error_is_reported_on_the_form(client: FlaskClient) -> None:
    """A bad number in the specific gravity form is refused before the engine."""
    response = client.post(
        "/specific-gravity",
        data={
            "method": "oven_dry",
            "mass_unit": "g",
            "test_temperature_celsius": "warm",
            "pycnometer_water_mass": "650",
            "pycnometer_soil_water_mass": "665",
            "dry_soil_mass": "25",
        },
    )

    assert response.status_code == 400
    assert "Test temperature must be a number" in response.data.decode()


def test_quantities_the_engine_cannot_determine_are_left_empty(
    client: FlaskClient,
    form_of: Callable[[Mapping[str, Any]], dict[str, list[str]]],
    load_fixture: Callable[[str], Any],
) -> None:
    """A coefficient the engine cannot determine is shown as absent, not filled in."""
    document = load_fixture("psd_case_e_coarse_set.json")
    output = engine_document("particle_size_distribution", document)
    assert output["result"]["characteristic_size_bounds_mm"]["d10"]["lower_bound"] is None

    response = client.post("/particle-size-distribution", data=form_of(document))

    assert response.status_code == 200
    body = response.data.decode()
    assert "PSD_D10_NOT_DETERMINABLE" in body
    assert "&mdash;" in body


def test_the_download_form_on_the_page_returns_the_document(
    client: FlaskClient,
    form_of: Callable[[Mapping[str, Any]], dict[str, list[str]]],
    load_fixture: Callable[[str], Any],
) -> None:
    """The download form a browser would submit yields the same document."""
    document = load_fixture("psd_case_b_small_loss.json")
    page = client.post("/particle-size-distribution", data=form_of(document))
    body = page.data.decode()

    form_html = re.search(
        r'<form method="post" action="/particle-size-distribution/result\.json".*?</form>',
        body,
        re.S,
    )
    assert form_html is not None, "the result page offers no download form"
    fields: dict[str, list[str]] = {}
    for name, value in re.findall(
        r'<input type="hidden" name="([^"]*)" value="([^"]*)">', form_html.group(0)
    ):
        fields.setdefault(html.unescape(name), []).append(html.unescape(value))
    assert fields

    download = client.post("/particle-size-distribution/result.json", data=fields)
    direct = client.post("/particle-size-distribution/result.json", data=form_of(document))

    assert download.status_code == 200
    assert download.data == direct.data


def test_python_dash_m_launches_the_same_interface(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """The documented module entry point serves on the loopback interface too."""
    recorded: dict[str, Any] = {}

    def fake_run(
        self: Flask,
        host: str | None = None,
        port: int | None = None,
        **kwargs: Any,
    ) -> None:
        """Record how the application was asked to serve.

        Args:
            self: The application being served.
            host: Requested bind address.
            port: Requested port.
            kwargs: Further serving options.
        """
        recorded.update(host=host, port=port, debug=kwargs.get("debug"))

    monkeypatch.setattr(Flask, "run", fake_run)
    monkeypatch.setattr(sys, "argv", ["stratalab-web", "--port", "8125"])

    with pytest.raises(SystemExit) as raised:
        run_module("stratalab.web", run_name="__main__")

    assert raised.value.code == 0
    assert recorded == {"host": "127.0.0.1", "port": 8125, "debug": False}
    assert "http://127.0.0.1:8125" in capsys.readouterr().out


def test_importing_the_module_entry_point_has_no_side_effect() -> None:
    """Importing the entry point does not start a server."""
    module = importlib.import_module("stratalab.web.__main__")

    assert module.main is web_main
