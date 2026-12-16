"""Rounding policy: half up on the decimal representation of the value."""

from __future__ import annotations

import decimal

import pytest

from stratalab.core import rounding
from stratalab.core.rounding import RoundingError, round_half_up


class TestHalfUp:
    """Half values round away from zero, unlike Python's banker's rounding."""

    @pytest.mark.parametrize(
        ("value", "expected"),
        [
            (31.25, 31.3),
            (27.45, 27.5),
            (0.25, 0.3),
            (-31.25, -31.3),
            (31.24, 31.2),
            (33.333333333333336, 33.3),
            (25.0, 25.0),
        ],
    )
    def test_one_decimal_place(self, value: float, expected: float) -> None:
        assert round_half_up(value, 1) == expected

    def test_differs_from_bankers_rounding(self) -> None:
        # Python's built-in round() gives 31.2 here; half-up gives 31.3.
        assert round_half_up(31.25, 1) == 31.3
        assert round(31.25, 1) == 31.2

    def test_zero_decimals(self) -> None:
        assert round_half_up(2.5, 0) == 3.0
        assert round_half_up(2.4, 0) == 2.0

    def test_many_decimals_is_lossless_for_representable_values(self) -> None:
        assert round_half_up(12.345, 3) == 12.345


class TestInvalidArguments:
    """Invalid arguments raise rather than silently producing a value."""

    @pytest.mark.parametrize("value", [float("nan"), float("inf"), float("-inf")])
    def test_non_finite_raises(self, value: float) -> None:
        with pytest.raises(ValueError, match="non-finite"):
            round_half_up(value, 1)

    def test_negative_decimals_raises(self) -> None:
        with pytest.raises(ValueError, match="non-negative"):
            round_half_up(1.0, -1)


class TestLargeMagnitudes:
    """Rounding must work outside the default 28-digit decimal context."""

    @pytest.mark.parametrize("value", [1e27, 1e28, 1e30, 1e100, 1e300])
    def test_large_finite_values_round_without_raising(self, value: float) -> None:
        assert round_half_up(value, 1) == value
        assert round_half_up(value, 6) == value

    def test_large_value_with_decimals_keeps_them(self) -> None:
        assert round_half_up(1e30 + 0.55, 1) == 1e30  # beyond float resolution
        assert round_half_up(1234567890123456.75, 1) == 1234567890123456.8

    def test_global_context_is_not_modified(self) -> None:
        before = decimal.getcontext().prec
        round_half_up(1e300, 2)
        assert decimal.getcontext().prec == before

    def test_rounding_error_is_a_value_error(self) -> None:
        with pytest.raises(RoundingError) as excinfo:
            round_half_up(float("inf"), 1)
        assert isinstance(excinfo.value, ValueError)

    def test_error_names_the_offending_value(self) -> None:
        with pytest.raises(RoundingError, match="non-finite"):
            round_half_up(float("nan"), 1)


class TestDecimalFailureHandling:
    """A decimal-level failure must surface as ``RoundingError``, not escape."""

    def test_arithmetic_error_is_converted(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """Inject a failing decimal so the defensive handler is exercised.

        The adaptive context makes this handler unreachable for ordinary finite
        floats, so the failure is injected deliberately rather than left untested.
        """

        class FailingDecimal:
            def __init__(self, value: object) -> None:
                self._value = value

            def adjusted(self) -> int:
                return 0

            def scaleb(self, exponent: int) -> FailingDecimal:
                return self

            def quantize(self, *args: object, **kwargs: object) -> FailingDecimal:
                raise decimal.InvalidOperation("injected")

        monkeypatch.setattr(rounding, "Decimal", FailingDecimal)
        with pytest.raises(RoundingError, match="cannot round"):
            round_half_up(1.0, 1)
