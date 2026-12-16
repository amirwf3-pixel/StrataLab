"""Independently computed reference cases for the particle size distribution.

Each case records the arithmetic that produced its expected values, so that a
reviewer can confirm it with a pencil. The cases are constructed specimens, not
laboratory determinations: reproducing them shows that the reduction is
arithmetically correct, and says nothing about agreement with a test method.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from stratalab.procedures.particle_size_distribution import (
    CLASSIFICATION_COMPLETE,
    CLASSIFICATION_OUTSIDE,
    CLASSIFICATION_WITHIN,
    calculate,
)

_BENCHMARKS = (
    Path(__file__).resolve().parents[1] / "fixtures" / "benchmarks_particle_size_distribution.json"
)
_DOCUMENT: dict[str, Any] = json.loads(_BENCHMARKS.read_text(encoding="utf-8"))
_CASES: list[dict[str, Any]] = _DOCUMENT["cases"]
_RELATIVE = 1e-9


def _bounds(result: Any) -> dict[str, tuple[float | None, float | None]]:
    """Return the three size bounds as plain tuples."""
    return {
        "d10": (result.size_bounds.d10_lower_bound, result.size_bounds.d10_upper_bound),
        "d30": (result.size_bounds.d30_lower_bound, result.size_bounds.d30_upper_bound),
        "d60": (result.size_bounds.d60_lower_bound, result.size_bounds.d60_upper_bound),
    }


@pytest.mark.benchmark
@pytest.mark.parametrize("case", _CASES, ids=[case["id"] for case in _CASES])
def test_reference_case(case: dict[str, Any]) -> None:
    """The computed curve reproduces the independent calculation."""
    outcome = calculate(case["document"])
    assert outcome.ok, outcome.diagnostics
    assert outcome.result is not None
    result = outcome.result
    expected = case["expected"]

    assert result.mass_balance.classification == expected["classification"]
    assert result.mass_balance.unrecovered_percent == pytest.approx(
        expected["unrecovered_percent"], abs=_RELATIVE
    )

    bounds = _bounds(result)
    for name in ("d10", "d30", "d60"):
        lower, upper = bounds[name]
        expected_lower = expected[f"{name}_lower"]
        expected_upper = expected[f"{name}_upper"]
        if expected_lower is None:
            assert lower is None, f"{case['id']} {name} lower bound should be absent"
        else:
            assert lower == pytest.approx(expected_lower, rel=_RELATIVE)
        if expected_upper is None:
            assert upper is None, f"{case['id']} {name} upper bound should be absent"
        else:
            assert upper == pytest.approx(expected_upper, rel=_RELATIVE)

    indicators = result.coefficient_indicators
    for key in ("cu", "cc"):
        for curve in ("upper", "lower"):
            published = getattr(indicators, f"{key}_from_{curve}_passing_bound")
            wanted = expected[f"{key}_{curve}"]
            if wanted is None:
                assert published is None
            else:
                assert published == pytest.approx(wanted, rel=_RELATIVE)

    published_difference = result.max_relative_difference_percent
    wanted_difference = expected["max_relative_difference_percent"]
    if wanted_difference is None:
        assert published_difference is None
    else:
        assert published_difference == pytest.approx(wanted_difference, rel=_RELATIVE)


@pytest.mark.benchmark
@pytest.mark.parametrize("case", _CASES, ids=[case["id"] for case in _CASES])
def test_classification_follows_from_the_mass_balance(case: dict[str, Any]) -> None:
    """Every case classifies itself, without reference to the procedure."""
    document = case["document"]
    total = document["total_dry_mass"]
    recovered = document["pan_mass"] + sum(entry["retained_mass"] for entry in document["sieves"])
    missing_percent = 100.0 * (total - recovered) / total
    if abs(total - recovered) <= 1e-12 * total:
        assert case["expected"]["classification"] == CLASSIFICATION_COMPLETE
    elif missing_percent <= 1.0:
        assert case["expected"]["classification"] == CLASSIFICATION_WITHIN
    else:
        assert case["expected"]["classification"] == CLASSIFICATION_OUTSIDE


@pytest.mark.provenance
def test_every_case_documents_its_arithmetic() -> None:
    """No reference case may be admitted without a recorded derivation."""
    for case in _CASES:
        assert case.get("arithmetic"), f"{case['id']} has no recorded arithmetic"
        assert case.get("description"), f"{case['id']} has no description"
        assert case.get("kind") in {"hand_calculated", "specification_example"}


@pytest.mark.provenance
def test_provenance_is_complete_and_honest() -> None:
    """The provenance record exists and does not overstate what was done."""
    provenance = _DOCUMENT["provenance"]
    for key in ("description", "method", "relation", "computed_on", "computed_by"):
        assert provenance.get(key), f"provenance is missing {key}"
    # The author of the implementation is not an independent human reviewer.
    assert provenance["human_confirmation"] == "PENDING"
    assert "not a human review" in provenance["computed_by"]
    assert "not evidence" in provenance["not_experimental"]
    assert "constructed specimens" in provenance["not_experimental"]


@pytest.mark.provenance
def test_the_cases_are_five_and_cover_the_whole_classification() -> None:
    """The suite exercises all three classifications and a missing bound on each side."""
    assert [case["id"] for case in _CASES] == ["PSD-B1", "PSD-B2", "PSD-B3", "PSD-B4", "PSD-B5"]
    classifications = {case["expected"]["classification"] for case in _CASES}
    assert classifications == {
        CLASSIFICATION_COMPLETE,
        CLASSIFICATION_WITHIN,
        CLASSIFICATION_OUTSIDE,
    }
    bounds = {
        name: [case["expected"][f"{name}_{end}"] for case in _CASES for end in ("lower", "upper")]
        for name in ("d10", "d30", "d60")
    }
    assert any(value is None for value in bounds["d10"])
    assert any(value is None for value in bounds["d60"])
