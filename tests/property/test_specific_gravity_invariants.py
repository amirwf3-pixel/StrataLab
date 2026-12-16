"""Property-based invariants of the specific-gravity relation.

These tests express properties that must hold for *every* valid determination,
not merely for the examples someone thought to write down.
"""

from __future__ import annotations

import math
from fractions import Fraction
from typing import Any

from hypothesis import given, settings
from hypothesis import strategies as st

from stratalab.core.rounding import round_half_up
from stratalab.procedures.specific_gravity import (
    REPORTED_DECIMALS,
    WATER_DENSITY_AT_REFERENCE_KG_M3,
    calculate,
    water_density_kg_m3,
)

_DENSITY_SOLIDS = st.floats(min_value=1.0, max_value=1000.0, allow_nan=False, allow_infinity=False)
_DISPLACED = st.floats(min_value=1.0, max_value=500.0, allow_nan=False, allow_infinity=False)
_SCALE = st.floats(min_value=1e-3, max_value=1e3, allow_nan=False, allow_infinity=False)
_TEMPERATURE = st.floats(min_value=0.0, max_value=40.0, allow_nan=False, allow_infinity=False)
#: The density of water peaks near 4 degC, so above that point warmer water is
#: less dense. Monotonicity statements are therefore restricted to 4-40 degC.
_TEMPERATURE_ABOVE_THE_DENSITY_MAXIMUM = st.floats(
    min_value=4.0, max_value=40.0, allow_nan=False, allow_infinity=False
)
_WATER_CONTENT = st.floats(min_value=0.0, max_value=200.0, allow_nan=False, allow_infinity=False)


def _oven_dry_document(
    dry_mass: float,
    displaced: float,
    temperature: float = 20.0,
    unit: str = "g",
    pycnometer_water: float = 650.0,
) -> dict[str, Any]:
    """Build an oven-dry document that displaces exactly ``displaced`` of water."""
    return {
        "method": "oven_dry",
        "mass_unit": unit,
        "dry_soil_mass": dry_mass,
        "pycnometer_water_mass": pycnometer_water,
        "pycnometer_soil_water_mass": dry_mass + pycnometer_water - displaced,
        "test_temperature_celsius": temperature,
    }


def _result(document: dict[str, Any]) -> Any:
    outcome = calculate(document)
    assert outcome.ok, outcome.diagnostics
    assert outcome.result is not None
    return outcome.result


@settings(max_examples=200, deadline=None)
@given(dry=_DENSITY_SOLIDS, displaced=_DISPLACED, scale=_SCALE)
def test_scale_invariance(dry: float, displaced: float, scale: float) -> None:
    """Recording the same determination at a different scale cannot change it."""
    base = _result(_oven_dry_document(dry, displaced)).specific_gravity_20c
    scaled = _result(
        _oven_dry_document(dry * scale, displaced * scale, pycnometer_water=650.0 * scale)
    ).specific_gravity_20c
    assert scaled == base or abs(scaled - base) <= 1e-9 * max(1.0, abs(base))


@settings(max_examples=200, deadline=None)
@given(dry=_DENSITY_SOLIDS, displaced=_DISPLACED)
def test_unit_invariance(dry: float, displaced: float) -> None:
    """Expressing the masses in grams or in kilograms gives the same answer."""
    in_grams = _result(_oven_dry_document(dry, displaced, unit="g")).specific_gravity_20c
    in_kilograms = _result(
        _oven_dry_document(dry / 1000.0, displaced / 1000.0, unit="kg")
    ).specific_gravity_20c
    assert in_kilograms == in_grams or abs(in_kilograms - in_grams) <= 1e-9 * max(
        1.0, abs(in_grams)
    )


@st.composite
def _integer_case(draw: Any) -> tuple[int, int]:
    dry = draw(st.integers(min_value=1, max_value=1000))
    displaced = draw(st.integers(min_value=1, max_value=dry))
    return dry, displaced


@settings(max_examples=200, deadline=None)
@given(case=_integer_case())
def test_matches_exact_rational_arithmetic(case: tuple[int, int]) -> None:
    """The computed value equals the exact mass balance, not merely a close one.

    With integer gram masses every recorded number is exactly representable, so
    the mass balance can be evaluated in exact rational arithmetic, which is a
    path independent of the floating-point implementation.
    """
    dry, displaced = case
    expected = float(Fraction(dry) / Fraction(displaced))
    computed = _result(_oven_dry_document(float(dry), float(displaced))).specific_gravity_20c
    assert computed == expected or abs(computed - expected) <= 1e-12 * abs(expected)


@settings(max_examples=200, deadline=None)
@given(dry=_DENSITY_SOLIDS, first=_DISPLACED, extra=st.floats(0.1, 100.0))
def test_gravity_increases_as_less_water_is_displaced(
    dry: float, first: float, extra: float
) -> None:
    """Displacing less water for the same solids means a denser solid."""
    more = _result(_oven_dry_document(dry, first)).specific_gravity_20c
    less = _result(_oven_dry_document(dry, first + extra)).specific_gravity_20c
    assert less < more


@settings(max_examples=200, deadline=None)
@given(dry=_DENSITY_SOLIDS, displaced=_DISPLACED, temperature=_TEMPERATURE)
def test_every_reported_field_is_finite_and_positive(
    dry: float, displaced: float, temperature: float
) -> None:
    """A finite numerator over a finite positive denominator stays finite.

    The denominator is bounded below by one unit in the last place of the sum of
    the recorded masses, so the quotient cannot overflow once the displaced mass
    has been checked; this property holds over the whole random input space.
    """
    result = _result(_oven_dry_document(dry, displaced, temperature=temperature))
    for value in (
        result.specific_gravity_at_test_temperature,
        result.specific_gravity_20c,
        result.temperature_correction_factor,
        result.water_density_kg_m3,
    ):
        assert math.isfinite(value)
        assert value > 0.0
    # The rounded value may legitimately reach zero for a very light solid.
    assert math.isfinite(result.reported_specific_gravity)
    assert result.reported_specific_gravity >= 0.0


@settings(max_examples=200, deadline=None)
@given(dry=_DENSITY_SOLIDS, displaced=_DISPLACED, water_content=_WATER_CONTENT)
def test_moist_route_reproduces_the_oven_dry_route(
    dry: float, displaced: float, water_content: float
) -> None:
    """The specimen's own water cancels: both routes give the same solids."""
    moist = {
        "method": "moist",
        "mass_unit": "g",
        "moist_soil_mass": dry * (1.0 + water_content / 100.0),
        "water_content_percent": water_content,
        "pycnometer_water_mass": 650.0,
        "pycnometer_soil_water_mass": dry + 650.0 - displaced,
        "test_temperature_celsius": 20.0,
    }
    from_moist = _result(moist).specific_gravity_20c
    from_dry = _result(_oven_dry_document(dry, displaced)).specific_gravity_20c
    assert from_moist == from_dry or abs(from_moist - from_dry) <= 1e-9 * max(1.0, abs(from_dry))


@settings(max_examples=200, deadline=None)
@given(
    first=_TEMPERATURE_ABOVE_THE_DENSITY_MAXIMUM,
    second=_TEMPERATURE_ABOVE_THE_DENSITY_MAXIMUM,
)
def test_correction_factor_decreases_with_temperature(first: float, second: float) -> None:
    """Above 4 degC warmer water is less dense, so the correction factor is smaller."""
    lower, higher = sorted((first, second))
    outcome_lower = _result(_oven_dry_document(25.0, 9.375, temperature=lower))
    outcome_higher = _result(_oven_dry_document(25.0, 9.375, temperature=higher))
    assert outcome_higher.temperature_correction_factor <= (
        outcome_lower.temperature_correction_factor
    )
    assert outcome_higher.specific_gravity_20c <= outcome_lower.specific_gravity_20c


def test_correction_factor_is_largest_near_the_density_maximum() -> None:
    """Water is densest near 4 degC, so the correction factor peaks there.

    This is a consequence of the density relation, not an assumption: it is why
    the correction is not described as "increasing as the determination gets
    colder" without a stated interval.
    """
    factors = {
        t: _result(_oven_dry_document(25.0, 9.375, temperature=t)).temperature_correction_factor
        for t in (0.0, 4.0, 20.0, 40.0)
    }
    assert factors[4.0] > factors[0.0]
    assert factors[4.0] > factors[20.0] > factors[40.0]
    assert factors[20.0] == 1.0


@settings(max_examples=100, deadline=None)
@given(temperature=_TEMPERATURE)
def test_correction_factor_is_consistent_with_the_density_relation(
    temperature: float,
) -> None:
    """The factor is exactly the ratio of the two densities the result records."""
    result = _result(_oven_dry_document(25.0, 9.375, temperature=temperature))
    assert result.water_density_kg_m3 == water_density_kg_m3(temperature)
    assert result.temperature_correction_factor == (
        result.water_density_kg_m3 / WATER_DENSITY_AT_REFERENCE_KG_M3
    )


@settings(max_examples=200, deadline=None)
@given(dry=_DENSITY_SOLIDS, displaced=_DISPLACED, temperature=_TEMPERATURE)
def test_reported_value_is_the_rounded_corrected_value(
    dry: float, displaced: float, temperature: float
) -> None:
    """Rounding is applied once, to the corrected value, and to nothing else."""
    result = _result(_oven_dry_document(dry, displaced, temperature=temperature))
    assert result.reported_specific_gravity == round_half_up(
        result.specific_gravity_20c, REPORTED_DECIMALS
    )
    # The corrected value is exactly the documented product of the two factors
    # that precede it, not merely close to it.
    assert result.specific_gravity_20c == (
        result.temperature_correction_factor * result.specific_gravity_at_test_temperature
    )
