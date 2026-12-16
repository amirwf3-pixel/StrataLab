"""Explicit, safe physical-unit handling.

Design
------
StrataLab does not implement its own unit arithmetic. Unit parsing,
conversion and dimensionality checking are delegated to ``pint``, a
long-established, widely used units library that ships inline type
information (``py.typed``). See ``docs/adr/0001-unit-handling.md`` for the
recorded evaluation that led to this decision.

Two rules are enforced here:

1. **Compatible units convert, they do not fail.** ``g`` and ``kg`` both
   measure mass, so a value in grams is converted to kilograms. A
   conversion is never reported as an error.
2. **Incompatible dimensions fail loudly.** Converting ``g`` to ``m``
   raises :class:`Quantity`-level :class:`IncompatibleUnitError` rather
   than silently producing a meaningless number.

All masses are normalised to :data:`CANONICAL_MASS_UNIT` (the kilogram)
before any arithmetic is performed, so that a calculation can never mix
units part-way through.
"""

from __future__ import annotations

import math
from functools import lru_cache
from typing import Any

import pint

#: The SI base unit used internally for every mass calculation.
CANONICAL_MASS_UNIT = "kg"

#: Mass units accepted as input, for documentation and error messages.
#: ``pint`` accepts further spellings of these (``gram``, ``G``, ``kgs``, ...).
SUPPORTED_MASS_UNITS: tuple[str, ...] = ("mg", "g", "kg", "t", "lb", "oz")

#: The unit used internally for every length calculation.
CANONICAL_LENGTH_UNIT = "mm"

#: Length units accepted as input, for documentation and error messages.
#: ``pint`` accepts further spellings, including the micro sign (``µm``).
SUPPORTED_LENGTH_UNITS: tuple[str, ...] = ("mm", "um", "cm", "m", "in")


class UnitError(ValueError):
    """Base class for unit-related failures."""


class UnknownUnitError(UnitError):
    """The unit string could not be interpreted by the unit library."""


class IncompatibleUnitError(UnitError):
    """The unit exists but does not measure mass (for example ``m`` or ``K``)."""


@lru_cache(maxsize=1)
def _registry() -> pint.UnitRegistry[Any]:
    """Return the process-wide unit registry, building it on first use.

    Returns:
        The shared :class:`pint.UnitRegistry`.
    """
    return pint.UnitRegistry()


def _mass_dimensionality() -> object:
    """Return the dimensionality of the kilogram.

    Returns:
        The dimensionality object used to test that a unit measures mass.
    """
    return _registry().kg.dimensionality


def _length_dimensionality() -> object:
    """Return the dimensionality of the millimetre.

    Returns:
        The dimensionality object used to test that a unit measures length.
    """
    return _registry().mm.dimensionality


@lru_cache(maxsize=128)
def parse_mass_unit(unit: str) -> pint.Unit:
    """Parse ``unit`` and confirm that it denotes a mass.

    Args:
        unit: A unit string such as ``"g"``, ``"kg"``, ``" lb "`` or ``"milligram"``.

    Returns:
        The parsed :class:`pint.Unit`.

    Raises:
        UnknownUnitError: If the string is not a recognised unit.
        IncompatibleUnitError: If the unit is recognised but is not a mass.
    """
    if not isinstance(unit, str):
        raise UnknownUnitError(f"unit must be a string, got {type(unit).__name__}")
    text = unit.strip()
    if not text:
        raise UnknownUnitError("unit string is empty")

    try:
        parsed = _registry().Unit(text)
    except (pint.errors.UndefinedUnitError, pint.errors.DefinitionSyntaxError, TypeError) as exc:
        raise UnknownUnitError(
            f"unknown unit {unit!r}; accepted mass units include {', '.join(SUPPORTED_MASS_UNITS)}"
        ) from exc

    dimensionality = parsed.dimensionality
    if dimensionality != _mass_dimensionality():
        raise IncompatibleUnitError(
            f"unit {unit!r} does not measure mass (dimensionality {dimensionality}); "
            f"accepted mass units include {', '.join(SUPPORTED_MASS_UNITS)}. "
            "Unit symbols are case sensitive: 'G' is the gauss, 'g' is the gram."
        )
    return parsed


@lru_cache(maxsize=128)
def parse_length_unit(unit: str) -> pint.Unit:
    """Parse ``unit`` and confirm that it denotes a length.

    Args:
        unit: A unit string such as ``"mm"``, ``"um"``, ``" in "`` or ``"millimetre"``.

    Returns:
        The parsed :class:`pint.Unit`.

    Raises:
        UnknownUnitError: If the string is not a recognised unit.
        IncompatibleUnitError: If the unit is recognised but is not a length.
    """
    if not isinstance(unit, str):
        raise UnknownUnitError(f"unit must be a string, got {type(unit).__name__}")
    text = unit.strip()
    if not text:
        raise UnknownUnitError("unit string is empty")

    try:
        parsed = _registry().Unit(text)
    except (pint.errors.UndefinedUnitError, pint.errors.DefinitionSyntaxError, TypeError) as exc:
        raise UnknownUnitError(
            f"unknown unit {unit!r}; accepted length units include "
            f"{', '.join(SUPPORTED_LENGTH_UNITS)}"
        ) from exc

    dimensionality = parsed.dimensionality
    if dimensionality != _length_dimensionality():
        raise IncompatibleUnitError(
            f"unit {unit!r} does not measure length (dimensionality {dimensionality}); "
            f"accepted length units include {', '.join(SUPPORTED_LENGTH_UNITS)}. "
            "Unit symbols are case sensitive: 'M' is the molar concentration, 'm' the metre."
        )
    return parsed


def is_length_unit(unit: str) -> bool:
    """Report whether ``unit`` denotes a length.

    Args:
        unit: A unit string.

    Returns:
        ``True`` when the unit parses and measures length, otherwise ``False``.
    """
    try:
        parse_length_unit(unit)
    except UnitError:
        return False
    return True


def is_mass_unit(unit: str) -> bool:
    """Report whether ``unit`` denotes a mass.

    Args:
        unit: A unit string.

    Returns:
        ``True`` when the unit parses and measures mass, otherwise ``False``.
    """
    try:
        parse_mass_unit(unit)
    except UnitError:
        return False
    return True


def mass_to(unit: str, value: float, target: str) -> float:
    """Convert a mass ``value`` expressed in ``unit`` into ``target``.

    Args:
        unit: Source unit, for example ``"g"``.
        value: Numeric mass, must be finite.
        target: Destination unit, for example ``"kg"``.

    Returns:
        The mass expressed in ``target``.

    Raises:
        UnitError: If either unit is unknown or does not measure mass.
        ValueError: If ``value`` is not a finite number.
    """
    source_unit = parse_mass_unit(unit)
    target_unit = parse_mass_unit(target)

    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"mass value must be a number, got {type(value).__name__}")
    number = float(value)
    if not math.isfinite(number):
        raise ValueError(f"mass value must be finite, got {value!r}")

    converted = _registry().Quantity(number, source_unit).to(target_unit)
    return float(converted.magnitude)


def to_canonical_mass(unit: str, value: float) -> float:
    """Convert a mass into the canonical internal unit (kilograms).

    Args:
        unit: Unit of ``value``.
        value: Numeric mass, must be finte.

    Returns:
        The mass in kilograms.
    """
    return mass_to(unit, value, CANONICAL_MASS_UNIT)


def length_to(unit: str, value: float, target: str) -> float:
    """Convert a length ``value`` expressed in ``unit`` into ``target``.

    Args:
        unit: Source unit, for example ``"in"``.
        value: Numeric length, must be finite.
        target: Destination unit, for example ``"mm"``.

    Returns:
        The length expressed in ``target``.

    Raises:
        UnitError: If either unit is unknown or does not measure length.
        ValueError: If ``value`` is not a finite number.
    """
    source_unit = parse_length_unit(unit)
    target_unit = parse_length_unit(target)

    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"length value must be a number, got {type(value).__name__}")
    number = float(value)
    if not math.isfinite(number):
        raise ValueError(f"length value must be finite, got {value!r}")

    converted = _registry().Quantity(number, source_unit).to(target_unit)
    return float(converted.magnitude)


def to_canonical_length(unit: str, value: float) -> float:
    """Convert a length into the canonical internal unit (millimetres).

    Args:
        unit: Unit of ``value``.
        value: Numeric length, must be finite.

    Returns:
        The length in millimetres.
    """
    return length_to(unit, value, CANONICAL_LENGTH_UNIT)
