"""Tests of the passing-band plot.

The plot is the one place where the interface could quietly invent engineering
content, by drawing a single curve between the engine's bounds. These tests pin
the geometry to the engine's numbers: the band's width in percentage points must
equal the unrecovered percentage the engine reports, at every opening.
"""

from __future__ import annotations

import json
from collections.abc import Mapping
from pathlib import Path
from typing import Any

import pytest

from stratalab.procedures import registered_procedures
from stratalab.serialization import build_output
from stratalab.web import chart

FIXTURES_DIR = Path(__file__).resolve().parents[1] / "fixtures"


def engine_result(document: Mapping[str, Any]) -> dict[str, Any]:
    """Return the particle size distribution result for ``document``.

    Args:
        document: A sieve analysis input document.

    Returns:
        The engine's ``result`` mapping.

    Raises:
        AssertionError: If the engine does not produce a result.
    """
    contract, calculate = registered_procedures()["particle_size_distribution"]
    output = build_output(document, calculate(document), contract)
    assert output["status"] == "ok", output["diagnostics"]
    result = output["result"]
    assert result is not None
    return result


def fixture_result(name: str) -> dict[str, Any]:
    """Return the result of an input fixture.

    Args:
        name: Fixture filename.

    Returns:
        The engine's ``result`` mapping.
    """
    return engine_result(json.loads((FIXTURES_DIR / name).read_text(encoding="utf-8")))


@pytest.mark.parametrize(
    "fixture",
    [
        "psd_case_b_small_loss.json",
        "psd_case_c_significant_loss.json",
        "psd_case_d_material_loss.json",
        "psd_case_e_coarse_set.json",
    ],
)
def test_points_mirror_the_engine_bounds(fixture: str) -> None:
    """Each plotted point carries the engine's two bounds unchanged."""
    result = fixture_result(fixture)
    points = chart.band_points(result)

    assert len(points) == len(result["curve"])
    for point, row in zip(points, result["curve"], strict=True):
        assert point.opening_mm == pytest.approx(row["opening_mm"])
        assert point.lower_percent == pytest.approx(row["percent_passing_lower_bound"])
        assert point.upper_percent == pytest.approx(row["percent_passing_upper_bound"])


def test_band_width_is_the_unrecovered_mass() -> None:
    """The band's height is the unrecovered percentage, at every opening."""
    result = fixture_result("psd_case_c_significant_loss.json")
    unrecovered = result["mass_balance"]["unrecovered_percent"]
    assert unrecovered > 0

    geometry = chart.geometry_from_result(result)

    for point in geometry.points:
        assert point.width_percent == pytest.approx(unrecovered, abs=1e-9)
        height = geometry.y_px(point.lower_percent) - geometry.y_px(point.upper_percent)
        assert height == pytest.approx(geometry.plot_height * unrecovered / 100.0, abs=1e-9)


def test_complete_recovery_has_coincident_bounds() -> None:
    """When the mass balance closes, both plotted bounds coincide."""
    result = fixture_result("psd_e1_complete.json")
    assert result["mass_balance"]["unrecovered_percent"] == pytest.approx(0.0, abs=1e-12)

    geometry = chart.geometry_from_result(result)

    assert geometry.bounds_coincide
    assert all(point.width_percent == pytest.approx(0.0) for point in geometry.points)


def test_svg_draws_two_bounds_and_one_band() -> None:
    """The figure contains two polylines and a band, never a single curve."""
    svg = chart.passing_band_svg(fixture_result("psd_case_b_small_loss.json"))

    assert svg.startswith("<svg")
    assert svg.endswith("</svg>")
    assert svg.count("<polyline") == 2
    assert svg.count("<polygon") == 1
    assert "<path" not in svg
    assert "<script" not in svg


def test_horizontal_axis_is_logarithmic() -> None:
    """Equal ratios in opening size occupy equal horizontal distances."""
    geometry = chart.geometry_from_result(fixture_result("psd_case_b_small_loss.json"))

    first_decade = geometry.x_px(1.0) - geometry.x_px(0.1)
    second_decade = geometry.x_px(10.0) - geometry.x_px(1.0)

    assert first_decade == pytest.approx(second_decade, abs=1e-6)


def test_vertical_axis_runs_from_zero_to_one_hundred_percent() -> None:
    """Zero percent is at the bottom of the plot and one hundred at the top."""
    geometry = chart.geometry_from_result(fixture_result("psd_case_b_small_loss.json"))

    assert geometry.y_px(0.0) == pytest.approx(geometry.plot_top + geometry.plot_height)
    assert geometry.y_px(100.0) == pytest.approx(geometry.plot_top)


def test_single_opening_still_produces_a_plot() -> None:
    """A one-sieve record is plotted without inventing neighbours."""
    document = {
        "mass_unit": "g",
        "opening_unit": "mm",
        "total_dry_mass": 1000.0,
        "pan_mass": 0.0,
        "sieves": [{"opening": 19.0, "retained_mass": 1000.0}],
    }
    result = engine_result(document)
    assert len(result["curve"]) == 1

    geometry = chart.geometry_from_result(result)

    assert geometry.x_min_mm < geometry.x_max_mm
    svg = chart.passing_band_svg(result)
    assert svg.count("<polyline") == 0
    assert svg.count("<circle") == 2


def test_an_empty_curve_cannot_be_plotted() -> None:
    """A result without curve rows is reported as unplottable."""
    with pytest.raises(ValueError, match="at least one sieve opening"):
        chart.geometry_from_result({"curve": []})
