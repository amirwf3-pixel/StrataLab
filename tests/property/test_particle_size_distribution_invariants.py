"""Property-based invariants of the sieve-based particle size distribution.

These properties must hold for *every* valid specimen, not merely for the
examples someone thought to write down.
"""

from __future__ import annotations

from typing import Any

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from stratalab.procedures.particle_size_distribution import (
    CHARACTERISTIC_TARGETS,
    CLASSIFICATION_COMPLETE,
    CLASSIFICATION_OUTSIDE,
    CLASSIFICATION_WITHIN,
    FINALITY_WITHHELD,
    calculate,
    classify_mass_balance,
    size_on_curve,
)

_OPENINGS = [19.0, 9.5, 4.75, 2.36, 1.18, 0.6, 0.425, 0.3, 0.15, 0.075]
_MASS = st.floats(min_value=0.0, max_value=200.0, allow_nan=False, allow_infinity=False)
_PAN = st.floats(min_value=0.0, max_value=200.0, allow_nan=False, allow_infinity=False)
_SCALE = st.floats(min_value=1e-2, max_value=1e2, allow_nan=False, allow_infinity=False)


def _document(masses: list[float], pan: float, scale: float = 1.0) -> dict[str, Any]:
    """Build a document whose total mass is consistent with its parts."""
    return {
        "mass_unit": "g",
        "opening_unit": "mm",
        "total_dry_mass": 1000.0 * scale,
        "pan_mass": pan * scale,
        "sieves": [
            {"opening": opening, "retained_mass": mass * scale}
            for opening, mass in zip(_OPENINGS, masses, strict=True)
        ],
    }


_MASSES = st.lists(_MASS, min_size=len(_OPENINGS), max_size=len(_OPENINGS))


@settings(max_examples=150, deadline=None)
@given(masses=_MASSES, pan=_PAN)
def test_the_band_width_is_always_the_unrecovered_percentage(
    masses: list[float], pan: float
) -> None:
    """No fraction ever absorbs missing mass: the two bounds differ by U % at every sieve."""
    outcome = calculate(_document(masses, pan))
    if not outcome.ok:
        return
    assert outcome.result is not None
    result = outcome.result
    for row in result.curve:
        width = row.percent_passing_upper_bound - row.percent_passing_lower_bound
        assert width == pytest.approx(result.mass_balance.unrecovered_percent, abs=1e-9)


@settings(max_examples=150, deadline=None)
@given(masses=_MASSES, pan=_PAN)
def test_bounds_are_ordered_and_inside_the_unit_interval(masses: list[float], pan: float) -> None:
    """Lower never exceeds upper, and both stay within 0 % to 100 %."""
    outcome = calculate(_document(masses, pan))
    if not outcome.ok:
        return
    assert outcome.result is not None
    for row in outcome.result.curve:
        # The bounds are exact results of a subtraction, so a value may sit a few
        # units in the last place below zero when nothing is left; it is never
        # clamped, and the reported figure is rounded.
        assert row.percent_passing_lower_bound >= -1e-9
        assert row.percent_passing_lower_bound <= row.percent_passing_upper_bound + 1e-12
        assert row.percent_passing_upper_bound <= 100.0 + 1e-9
        assert row.percent_passing_lower_bound_reported >= 0.0


@settings(max_examples=150, deadline=None)
@given(masses=_MASSES, pan=_PAN)
def test_size_bounds_are_ordered_wherever_both_exist(masses: list[float], pan: float) -> None:
    """The upper passing curve reaches a target first, so it gives the smaller diameter."""
    outcome = calculate(_document(masses, pan))
    if not outcome.ok:
        return
    assert outcome.result is not None
    bounds = outcome.result.size_bounds
    for name, _target in CHARACTERISTIC_TARGETS:
        lower = getattr(bounds, f"{name}_lower_bound")
        upper = getattr(bounds, f"{name}_upper_bound")
        if lower is not None and upper is not None:
            assert lower <= upper * (1.0 + 1e-12)


@settings(max_examples=100, deadline=None)
@given(masses=_MASSES, pan=_PAN, scale=_SCALE)
def test_scale_invariance(masses: list[float], pan: float, scale: float) -> None:
    """Recording the same specimen in different units of the same dimension changes nothing."""
    unit_result = calculate(_document(masses, pan))
    scaled_result = calculate(_document(masses, pan, scale))
    if not unit_result.ok:
        assert not scaled_result.ok
        return
    assert scaled_result.ok
    assert unit_result.result is not None
    assert scaled_result.result is not None
    assert scaled_result.result.mass_balance.unrecovered_percent == pytest.approx(
        unit_result.result.mass_balance.unrecovered_percent, abs=1e-9
    )
    for name, _target in CHARACTERISTIC_TARGETS:
        for end in ("lower", "upper"):
            first = getattr(unit_result.result.size_bounds, f"{name}_{end}_bound")
            second = getattr(scaled_result.result.size_bounds, f"{name}_{end}_bound")
            if first is None:
                assert second is None
            else:
                assert second == pytest.approx(first, rel=1e-9)


@settings(max_examples=100, deadline=None)
@given(masses=_MASSES, pan=_PAN)
def test_reordering_the_sieves_cannot_change_the_result(masses: list[float], pan: float) -> None:
    """Only openings and masses matter, never the order in which they were written."""
    document = _document(masses, pan)
    reversed_document = dict(document)
    reversed_document["sieves"] = list(reversed(document["sieves"]))
    forward = calculate(document)
    backward = calculate(reversed_document)
    assert forward.ok == backward.ok
    if not forward.ok:
        return
    assert forward.result is not None
    assert backward.result is not None
    assert [row.opening_mm for row in forward.result.curve] == [
        row.opening_mm for row in backward.result.curve
    ]
    assert backward.result.mass_balance.unrecovered_percent == pytest.approx(
        forward.result.mass_balance.unrecovered_percent, abs=1e-12
    )
    assert backward.result.size_bounds == forward.result.size_bounds


@settings(max_examples=150, deadline=None)
@given(masses=_MASSES, pan=_PAN)
def test_finality_is_always_withheld(masses: list[float], pan: float) -> None:
    """Whatever the specimen, this version never grants finality, and never rejects."""
    outcome = calculate(_document(masses, pan))
    if not outcome.ok:
        assert all(diagnostic.severity.value == "error" for diagnostic in outcome.diagnostics)
        return
    assert outcome.result is not None
    assert outcome.result.engineering_finality.state == FINALITY_WITHHELD
    assert outcome.result.engineering_finality.blockers
    assert not any(d.severity.value == "error" for d in outcome.diagnostics)


@settings(max_examples=150, deadline=None)
@given(masses=_MASSES, pan=_PAN)
def test_classification_matches_the_reported_percentages(masses: list[float], pan: float) -> None:
    """The published classification follows from the published balance."""
    outcome = calculate(_document(masses, pan))
    if not outcome.ok:
        return
    assert outcome.result is not None
    balance = outcome.result.mass_balance
    expected = classify_mass_balance(balance.unrecovered_mass_kg, balance.total_dry_mass_kg)
    assert balance.classification == expected
    if balance.unrecovered_percent > 1.0:
        assert balance.classification == CLASSIFICATION_OUTSIDE
    elif balance.unrecovered_mass_kg == 0.0:
        assert balance.classification == CLASSIFICATION_COMPLETE
    else:
        assert balance.classification == CLASSIFICATION_WITHIN


@settings(max_examples=100, deadline=None)
@given(masses=_MASSES, pan=_PAN)
def test_a_reported_size_lies_on_the_reported_curve(masses: list[float], pan: float) -> None:
    """Every determined size, read back through the curve, returns its target percentage."""
    outcome = calculate(_document(masses, pan))
    if not outcome.ok:
        return
    assert outcome.result is not None
    result = outcome.result
    upper_curve = [(row.opening_mm, row.percent_passing_upper_bound) for row in result.curve]
    lower_curve = [(row.opening_mm, row.percent_passing_lower_bound) for row in result.curve]
    for name, target in CHARACTERISTIC_TARGETS:
        lower = getattr(result.size_bounds, f"{name}_lower_bound")
        upper = getattr(result.size_bounds, f"{name}_upper_bound")
        if lower is not None:
            reading = size_on_curve(target, upper_curve)
            assert reading.value_mm == pytest.approx(lower, rel=1e-12)
        if upper is not None:
            reading = size_on_curve(target, lower_curve)
            assert reading.value_mm == pytest.approx(upper, rel=1e-12)


def test_an_empty_sieve_list_is_always_refused() -> None:
    """No specimen, however degenerate, becomes a curve without openings."""
    outcome = calculate({"mass_unit": "g", "total_dry_mass": 1000.0, "pan_mass": 0.0, "sieves": []})
    assert not outcome.ok
    assert outcome.result is None
