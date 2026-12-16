"""Independently computed reference cases for specific gravity.

Each case carries the arithmetic that produced the expected value, so that a
reviewer can confirm it with a pencil. A case without a recorded derivation is
not admitted: see :func:`test_every_case_documents_its_arithmetic`.

The temperature correction is checked twice over: against the arithmetic
recorded in the case, and against an independent published water-density
relation that the procedure does not use.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from stratalab.core.rounding import round_half_up
from stratalab.procedures.specific_gravity import (
    REPORTED_DECIMALS,
    WATER_DENSITY_AT_REFERENCE_KG_M3,
    calculate,
)

_BENCHMARKS = Path(__file__).resolve().parents[1] / "fixtures" / "benchmarks_specific_gravity.json"
_DOCUMENT: dict[str, Any] = json.loads(_BENCHMARKS.read_text(encoding="utf-8"))
_CASES: list[dict[str, Any]] = _DOCUMENT["cases"]


def _kell_water_density(temperature_celsius: float) -> float:
    """Density of water from the Kell (1975) relation, an independent fit.

    Args:
        temperature_celsius: Water temperature in degrees Celsius.

    Returns:
        Density in kilograms per cubic metre.
    """
    t = temperature_celsius
    numerator = (
        999.83952
        + 16.945176 * t
        - 7.9870401e-3 * t**2
        - 46.170461e-6 * t**3
        + 105.56302e-9 * t**4
        - 280.54253e-12 * t**5
    )
    return numerator / (1.0 + 16.879850e-3 * t)


@pytest.mark.benchmark
@pytest.mark.parametrize("case", _CASES, ids=[case["id"] for case in _CASES])
def test_reference_case(case: dict[str, Any]) -> None:
    """The computed value reproduces the independent calculation."""
    outcome = calculate(case["document"])
    assert outcome.ok, outcome.diagnostics
    assert outcome.result is not None
    assert outcome.result.specific_gravity_at_test_temperature == pytest.approx(
        case["expected_at_test_temperature"], rel=1e-12
    )
    assert outcome.result.reported_specific_gravity == case["expected_reported"]


@pytest.mark.benchmark
@pytest.mark.parametrize("case", _CASES, ids=[case["id"] for case in _CASES])
def test_reported_value_is_robust_to_the_choice_of_density_relation(
    case: dict[str, Any],
) -> None:
    """The published number does not depend on which published fit is used.

    The corrected value is recomputed from the recorded masses with the Kell
    relation instead of the relation the procedure uses, and rounded by the same
    documented policy. The two fits differ by at most 3.4e-6 relative, so the
    reported value must be the same.
    """
    outcome = calculate(case["document"])
    assert outcome.result is not None
    temperature = outcome.result.test_temperature_celsius
    independent_correction = _kell_water_density(temperature) / _kell_water_density(20.0)
    independent_value = outcome.result.specific_gravity_at_test_temperature * independent_correction
    assert round_half_up(independent_value, REPORTED_DECIMALS) == (
        outcome.result.reported_specific_gravity
    )


@pytest.mark.benchmark
@pytest.mark.parametrize("case", _CASES, ids=[case["id"] for case in _CASES])
def test_typical_band_flag_matches_the_case(case: dict[str, Any]) -> None:
    """A case outside the typical band is flagged and still reported."""
    outcome = calculate(case["document"])
    codes = [diagnostic.code for diagnostic in outcome.diagnostics]
    assert ("SG_OUTSIDE_TYPICAL_RANGE" in codes) is case["expected_warning"]


@pytest.mark.provenance
def test_every_case_documents_its_arithmetic() -> None:
    """No reference case may be admitted without a recorded derivation."""
    for case in _CASES:
        assert case.get("arithmetic"), f"{case['id']} has no recorded arithmetic"
        assert case.get("description"), f"{case['id']} has no description"


@pytest.mark.provenance
def test_provenance_is_complete_and_honest() -> None:
    """The provenance record exists and does not overstate what was done."""
    provenance = _DOCUMENT["provenance"]
    for key in (
        "description",
        "method",
        "relation",
        "water_density",
        "computed_on",
        "computed_by",
    ):
        assert provenance.get(key), f"provenance is missing {key}"
    # The author of the implementation is not an independent human reviewer.
    assert provenance["human_confirmation"] == "PENDING"
    assert "not a human review" in provenance["computed_by"]


@pytest.mark.provenance
def test_benchmarks_are_internally_consistent() -> None:
    """The unit and route variants of one specimen must agree exactly."""
    by_id = {case["id"]: case for case in _CASES}
    dry = calculate(by_id["SG-B1"]["document"])
    moist = calculate(by_id["SG-B2"]["document"])
    kilograms = calculate(by_id["SG-B3"]["document"])
    assert dry.result is not None
    assert moist.result is not None
    assert kilograms.result is not None
    assert moist.result.specific_gravity_20c == pytest.approx(
        dry.result.specific_gravity_20c, rel=1e-12
    )
    assert kilograms.result.specific_gravity_20c == pytest.approx(
        dry.result.specific_gravity_20c, rel=1e-12
    )
    assert moist.result.reported_specific_gravity == dry.result.reported_specific_gravity
    assert kilograms.result.reported_specific_gravity == dry.result.reported_specific_gravity


@pytest.mark.provenance
def test_temperature_correction_has_the_expected_direction_across_cases() -> None:
    """The same masses corrected from colder water must give a larger value."""
    by_id = {case["id"]: case for case in _CASES}
    corrected: dict[str, float] = {}
    for case_id in ("SG-B6", "SG-B1", "SG-B4", "SG-B7"):
        outcome = calculate(by_id[case_id]["document"])
        assert outcome.result is not None
        corrected[case_id] = outcome.result.specific_gravity_20c
    assert corrected["SG-B6"] > corrected["SG-B1"] > corrected["SG-B4"] > corrected["SG-B7"]
    # The uncorrected values are identical: these are the same masses at
    # different recorded temperatures.
    uncorrected = {
        round(calculate(by_id[case_id]["document"]).result.specific_gravity_at_test_temperature, 15)
        for case_id in ("SG-B6", "SG-B1", "SG-B4", "SG-B7")
    }
    assert len(uncorrected) == 1


@pytest.mark.provenance
def test_the_reference_density_is_used_consistently() -> None:
    """At exactly 20 degC the correction factor is one, not merely close to one."""
    case = next(case for case in _CASES if case["id"] == "SG-B1")
    outcome = calculate(case["document"])
    assert outcome.result is not None
    assert outcome.result.water_density_kg_m3 == WATER_DENSITY_AT_REFERENCE_KG_M3
    assert outcome.result.temperature_correction_factor == 1.0


@pytest.mark.provenance
def test_quartz_case_is_linked_to_the_cited_table() -> None:
    """The quartz cases corroborate the textbook table, and only to 1 %."""
    corroboration = _DOCUMENT["provenance"]["textbook_corroboration"]
    assert corroboration["source_id"] == "das-principles-7e-ch2"
    assert "section 2.4" in corroboration["mapping"].lower()
    assert "table 2.4" in corroboration["mapping"].lower()
    reference = corroboration["quartz_value"]
    assert reference == 2.65
    by_id = {case["id"]: case for case in _CASES}
    for case_id in corroboration["cases"]:
        case = by_id[case_id]
        assert case["textbook_reference"]["value"] == reference
        outcome = calculate(case["document"])
        assert outcome.result is not None
        assert abs(outcome.result.specific_gravity_20c - reference) / reference <= 0.01


@pytest.mark.provenance
def test_the_corroboration_does_not_invent_a_page() -> None:
    """The page was never confirmed from the PDF, so the record says so."""
    corroboration = _DOCUMENT["provenance"]["textbook_corroboration"]
    assert "not recorded" in corroboration["page"]
    assert "not opened the book" in corroboration["verified_by"]
    assert "owner" in corroboration["verified_by"].lower()


@pytest.mark.provenance
def test_the_typical_band_is_recorded_as_a_diagnostic_only() -> None:
    """The band has a provenance now, and it is a warning threshold only."""
    corroboration = _DOCUMENT["provenance"]["textbook_corroboration"]
    text = corroboration["typical_band_origin"].lower()
    assert "warning" in text
    assert "never a rejection criterion" in text
    assert "never a physical limit" in text


@pytest.mark.provenance
def test_outside_band_cases_are_reported_not_refused() -> None:
    """The cases outside the band still produce their value, as the band requires."""
    by_id = {case["id"]: case for case in _CASES}
    for case_id in ("SG-B8", "SG-B9"):
        outcome = calculate(by_id[case_id]["document"])
        assert outcome.ok
        assert outcome.result is not None
        assert outcome.result.reported_specific_gravity == by_id[case_id]["expected_reported"]
