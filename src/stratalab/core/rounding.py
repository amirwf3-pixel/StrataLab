"""Rounding of *reported* values.

Rounding is a presentation concern. Calculations are carried out in full
double precision; rounding is applied once, at the boundary, to the value
that is written into a report or summary.

The policy is round-half-up on the decimal representation of the number
(``repr``), not on its binary approximation. This matters: the value
``0.145`` stored as a float is slightly below ``0.145`` in binary, so
``round(0.145, 2)`` and Python's own banker's rounding both disagree with
the decimal result a laboratory analyst expects. StrataLab rounds the
shortest decimal representation instead, which is what the recorded
measurement actually says.

The rounding is performed in a local decimal context wide enough for the
magnitude of the value, so that large but perfectly finite results are
rounded rather than rejected. StrataLab does not impose an upper limit on a
value merely because rounding it needs more digits than the default context
provides.
"""

from __future__ import annotations

import math
from decimal import ROUND_HALF_UP, Decimal, localcontext

#: Minimum decimal precision used when rounding. Matches the decimal module's
#: default context, and is ample for any laboratory-scale number.
_MIN_PRECISION = 28


class RoundingError(ValueError):
    """A value could not be rounded for reporting.

    Raised instead of letting a ``decimal`` exception escape, so that callers
    can report the problem as a diagnostic rather than a crash.
    """


def round_half_up(value: float, decimals: int) -> float:
    """Round ``value`` to ``decimals`` places, half away from zero.

    Args:
        value: The number to round. Must be finite.
        decimals: Number of decimal places; must be non-negative.

    Returns:
        The rounded value as a float.

    Raises:
        RoundingError: If ``value`` is not finite, ``decimals`` is negative, or
            the value cannot be represented in the decimal context. This is a
            subclass of :class:`ValueError`.
    """
    if not math.isfinite(value):
        raise RoundingError(f"cannot round a non-finite value: {value!r}")
    if decimals < 0:
        raise RoundingError(f"decimals must be non-negative, got {decimals}")

    text = repr(value)
    quantum = Decimal(1).scaleb(-decimals)
    # The exponent of the most significant digit tells us how many integer
    # digits the value has, and therefore how much precision quantizing needs.
    magnitude = Decimal(text).adjusted()

    try:
        with localcontext() as context:
            context.prec = max(_MIN_PRECISION, magnitude + decimals + 2)
            return float(Decimal(text).quantize(quantum, rounding=ROUND_HALF_UP))
    except ArithmeticError as exc:  # covers decimal.DecimalException
        raise RoundingError(f"cannot round {value!r} to {decimals} decimal places") from exc
