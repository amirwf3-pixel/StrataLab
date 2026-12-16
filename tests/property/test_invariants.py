"""Property-based invariants of the water-content relation.

These tests express properties that must hold for *every* valid specimen,
not merely for the examples someone thought to write down.
"""

from __future__ import annotations

from typing import Any

from hypothesis import given, settings
from hypothesis import strategies as st

from stratalab.procedures.water_content import calculate

_MASS = st.floats(min_value=1.0, max_value=1000.0, allow_nan=False, allow_infinity=False)
_SCALE = st.floats(min_value=1e-3, max_value=1e3, allow_nan=False, allow_infinity=False)


def _document(container: float, solids: float, water: float, unit: str = "g") -> dict[str, Any]:
    dry_total = container + solids
    return {
        "mass_unit": unit,
        "container_mass": container,
        "container_plus_moist_mass": dry_total + water,
        "container_plus_dry_mass": dry_total,
    }


def _percent(container: float, solids: float, water: float, unit: str = "g") -> float:
    outcome = calculate(_document(container, solids, water, unit))
    assert outcome.ok
    assert outcome.result is not None
    return outcome.result.water_content_percent


@settings(max_examples=200, deadline=None)
@given(container=_MASS, solids=_MASS, water=_MASS, scale=_SCALE)
def test_scale_invariance(container: float, solids: float, water: float, scale: float) -> None:
    """Recording the same specimen at a different scale cannot change the result."""
    base = _percent(container, solids, water)
    scaled = _percent(container * scale, solids * scale, water * scale)
    assert scaled == base or abs(scaled - base) <= 1e-9 * max(1.0, abs(base))


@settings(max_examples=200, deadline=None)
@given(container=_MASS, solids=_MASS, water=_MASS)
def test_unit_invariance(container: float, solids: float, water: float) -> None:
    """Expressing the specimen in grams or in kilograms gives the same answer."""
    in_grams = _percent(container, solids, water, unit="g")
    in_kilograms = _percent(container / 1000.0, solids / 1000.0, water / 1000.0, unit="kg")
    assert in_kilograms == in_grams or abs(in_kilograms - in_grams) <= 1e-9 * max(
        1.0, abs(in_grams)
    )


@settings(max_examples=200, deadline=None)
@given(container=_MASS, solids=_MASS, water=_MASS)
def test_result_is_never_negative(container: float, solids: float, water: float) -> None:
    """Valid inputs can never yield a negative water content."""
    assert _percent(container, solids, water) >= 0.0


@settings(max_examples=200, deadline=None)
@given(container=_MASS, solids=_MASS, first_water=_MASS, extra=st.floats(0.1, 100.0))
def test_monotonic_in_water_mass(
    container: float, solids: float, first_water: float, extra: float
) -> None:
    """Adding water to the same specimen strictly increases the water content."""
    lower = _percent(container, solids, first_water)
    higher = _percent(container, solids, first_water + extra)
    assert higher > lower


@settings(max_examples=200, deadline=None)
@given(container=_MASS, solids=_MASS, water=_MASS)
def test_ratio_and_percent_agree(container: float, solids: float, water: float) -> None:
    """The reported ratio and percentage are the same quantity, scaled by 100."""
    outcome = calculate(_document(container, solids, water))
    assert outcome.result is not None
    assert outcome.result.water_content_percent == outcome.result.water_content_ratio * 100.0


@settings(max_examples=100, deadline=None)
@given(container=_MASS, solids=_MASS)
def test_zero_water_is_accepted_and_flagged(container: float, solids: float) -> None:
    """A dry specimen is calculable: zero water content, with a warning."""
    outcome = calculate(_document(container, solids, 0.0))
    assert outcome.ok
    assert outcome.result is not None
    assert outcome.result.water_content_percent == 0.0
    assert any(d.code == "WC_ZERO_WATER_CONTENT" for d in outcome.diagnostics)
