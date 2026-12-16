"""Gravimetric water content of a soil specimen.

Calculation
-----------
Given a container mass ``m_c``, the mass of the container plus the moist
specimen ``m_1`` and the mass of the container plus the oven-dry specimen
``m_2``::

    m_w = m_1 - m_2                    mass of water
    m_s = m_2 - m_c                    mass of dry soil solids
    w   = 100 * m_w / m_s              water content, in percent

Masses may be recorded in any compatible mass unit (mg, g, kg, t, lb, oz).
Every mass is converted to kilograms before subtraction, and the
conversion is recorded as an explicit step in the calculation trace, so
that a reviewer can see exactly which number entered the arithmetic.

Scope of this implementation
----------------------------
Only the gravimetric relation above is implemented. The procedural
requirements of any test standard - specimen size, oven temperature and
drying duration, balance accuracy, number of replicate determinations and
the reporting rules - are **not** implemented. The procedure is therefore
recorded with ``ClauseReviewStatus.NOT_REVIEWED`` and every output carries
that fact. See :data:`CONTRACT` and the generated conformance statement.

This module performs no I/O, reads no clock and uses no randomness.
"""

from __future__ import annotations

import math
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from stratalab.core import units
from stratalab.core.contract import (
    BasisType,
    ClauseReviewStatus,
    ProcedureContract,
    VerificationStatus,
)
from stratalab.core.diagnostics import Diagnostic, Severity, has_errors
from stratalab.core.rounding import RoundingError, round_half_up
from stratalab.core.trace import CalculationTrace, TraceStep

PROCEDURE_ID = "water_content"
PROCEDURE_VERSION = "1.0.0"

#: Decimal places used when reporting a water content.
#: This is a StrataLab presentation default for laboratory reporting, not a
#: requirement taken from a reviewed clause of any standard.
REPORTED_DECIMALS = 1

_MASS_FIELDS: tuple[str, ...] = (
    "container_mass",
    "container_plus_moist_mass",
    "container_plus_dry_mass",
)

REQUIRED_FIELDS: tuple[str, ...] = ("mass_unit", *_MASS_FIELDS)

CONTRACT = ProcedureContract(
    procedure_id=PROCEDURE_ID,
    procedure_version=PROCEDURE_VERSION,
    title="Gravimetric water content",
    basis_type=BasisType.NORMATIVE,
    calculation_method=(
        "Water content is determined gravimetrically as the mass of water removed by "
        "drying, divided by the mass of dry soil solids, expressed as a percentage: "
        "w = 100 * (m1 - m2) / (m2 - mc)."
    ),
    input_units={
        "mass_unit": f"unit selector - one of: {', '.join(units.SUPPORTED_MASS_UNITS)}",
        "container_mass": "<mass_unit>",
        "container_plus_moist_mass": "<mass_unit>",
        "container_plus_dry_mass": "<mass_unit>",
    },
    output_units={
        "water_content_percent": "%",
        "water_content_ratio": "1",
        "mass_water": "kg",
        "mass_solids": "kg",
    },
    standards=("astm-d2216-19",),
    literature=("das-principles-7e-ch3",),
    assumptions=(
        "The three masses are recorded from the same specimen: empty container, "
        "container with the moist specimen, container with the dried specimen.",
        "The mass loss on drying is attributable entirely to free water.",
        "Drying does not alter the mass of the solid particles, which is not true of "
        "gypsum-bearing, highly organic or salt-rich soils.",
        "The container mass does not change during drying.",
    ),
    limitations=(
        "Only the gravimetric relation is implemented. The procedural requirements of "
        "the cited standard - specimen mass, oven temperature and drying duration, "
        "balance accuracy, replicate determinations and reporting rules - are not "
        "implemented.",
        "A single specimen yields a single point value. No replicate averaging, "
        "precision statement or acceptance criterion is applied.",
        "Not valid where drying alters the solid mass: gypsum-bearing, highly organic "
        "or high-salinity soils require a different drying regime chosen by the user.",
        "No propagation of balance resolution or reading uncertainty is performed.",
        "The result is a laboratory index value; it carries no design meaning and "
        "must not be used directly in a design calculation without engineering review.",
    ),
    deviations=(
        "The procedural requirements of the cited standard are not implemented: only "
        "the calculation is performed, on masses supplied by the user.",
    ),
    verification_status=VerificationStatus.BENCHMARK_VERIFIED,
    verification_evidence=(
        "tests/benchmark/test_water_content_benchmarks.py",
        "docs/verification/water_content.md",
    ),
    clause_review_status=ClauseReviewStatus.NOT_REVIEWED,
    human_review=None,
)


@dataclass(frozen=True)
class WaterContentResult:
    """Outcome of a water-content calculation."""

    water_content_ratio: float
    """Mass of water divided by mass of dry solids; dimensionless."""

    water_content_percent: float
    """Water content in percent, at full double precision."""

    reported_percent: float
    """Water content in percent, rounded for reporting."""

    reported_decimals: int
    """Number of decimal places used by :attr:`reported_percent`."""

    mass_water_kg: float
    mass_solids_kg: float
    mass_container_kg: float
    mass_moist_total_kg: float
    mass_dry_total_kg: float

    input_mass_unit: str
    """The mass unit declared by the user; recorded so that the report can echo it."""

    sample_id: str | None = None
    notes: str | None = None

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-serialisable representation.

        Returns:
            Mapping with the reported value, its precision and the normalised masses.
        """
        return {
            "water_content_percent": self.water_content_percent,
            "water_content_ratio": self.water_content_ratio,
            "reported_percent": self.reported_percent,
            "reported_decimals": self.reported_decimals,
            "input_mass_unit": self.input_mass_unit,
            "masses_kg": {
                "container": self.mass_container_kg,
                "container_plus_moist": self.mass_moist_total_kg,
                "container_plus_dry": self.mass_dry_total_kg,
                "water": self.mass_water_kg,
                "solids": self.mass_solids_kg,
            },
            "sample_id": self.sample_id,
            "notes": self.notes,
        }


@dataclass(frozen=True)
class CalculationOutcome:
    """A calculation attempt: either a result or the reasons there is none."""

    procedure_id: str
    procedure_version: str
    result: WaterContentResult | None
    trace: CalculationTrace
    diagnostics: tuple[Diagnostic, ...]

    @property
    def ok(self) -> bool:
        """Whether a result was produced.

        Returns:
            ``True`` when :attr:`result` is present.
        """
        return self.result is not None

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-serialisable representation.

        Returns:
            Mapping with the status, result (or null), trace and diagnostics.
        """
        return {
            "procedure_id": self.procedure_id,
            "procedure_version": self.procedure_version,
            "status": "ok" if self.ok else "rejected",
            "result": None if self.result is None else self.result.to_dict(),
            "trace": self.trace.to_dict(),
            "diagnostics": [diagnostic.to_dict() for diagnostic in self.diagnostics],
        }


def _read_mass(
    document: Mapping[str, Any],
    field_name: str,
    mass_unit: str,
    diagnostics: list[Diagnostic],
) -> float | None:
    """Read one mass field and normalise it to kilograms.

    Args:
        document: The input document.
        field_name: Which mass to read.
        mass_unit: Unit declared for all masses in this document.
        diagnostics: Accumulator for findings.

    Returns:
        The mass in kilograms, or ``None`` if it could not be read.
    """
    if field_name not in document:
        diagnostics.append(
            Diagnostic(
                code="WC_FIELD_MISSING",
                severity=Severity.ERROR,
                message="required mass is missing from the input document",
                field=field_name,
            )
        )
        return None

    raw = document[field_name]
    if isinstance(raw, bool) or not isinstance(raw, (int, float)):
        diagnostics.append(
            Diagnostic(
                code="WC_VALUE_NOT_NUMERIC",
                severity=Severity.ERROR,
                message=f"expected a number, received {type(raw).__name__}",
                field=field_name,
            )
        )
        return None

    try:
        number = float(raw)
    except OverflowError:
        # A JSON integer literal has no size limit, but a double does. The value
        # is refused rather than clamped, so the recorded number is never a
        # silently altered one.
        diagnostics.append(
            Diagnostic(
                code="WC_VALUE_NOT_REPRESENTABLE",
                severity=Severity.ERROR,
                message=(
                    "the value is outside the range of a double precision number "
                    "(its magnitude exceeds about 1.8e308); record it in a larger "
                    "mass unit"
                ),
                field=field_name,
            )
        )
        return None
    if not math.isfinite(number):
        diagnostics.append(
            Diagnostic(
                code="WC_VALUE_NOT_FINITE",
                severity=Severity.ERROR,
                message=f"expected a finite number, received {number!r}",
                field=field_name,
            )
        )
        return None

    canonical = units.to_canonical_mass(mass_unit, number)
    if not math.isfinite(canonical):
        diagnostics.append(
            Diagnostic(
                code="WC_MASS_NOT_REPRESENTABLE",
                severity=Severity.ERROR,
                message=(
                    f"mass {number!r} {mass_unit} cannot be represented in "
                    f"{units.CANONICAL_MASS_UNIT}: it is outside the range of a double"
                ),
                field=field_name,
            )
        )
        return None
    return canonical


def _read_mass_unit(document: Mapping[str, Any], diagnostics: list[Diagnostic]) -> str | None:
    """Read and validate the declared mass unit.

    Args:
        document: The input document.
        diagnostics: Accumulator for findings.

    Returns:
        The declared unit, or ``None`` if it is missing or invalid.
    """
    if "mass_unit" not in document:
        diagnostics.append(
            Diagnostic(
                code="WC_MASS_UNIT_MISSING",
                severity=Severity.ERROR,
                message="'mass_unit' is required so that the unit of every mass is explicit",
                field="mass_unit",
            )
        )
        return None

    raw = document["mass_unit"]
    if not isinstance(raw, str):
        diagnostics.append(
            Diagnostic(
                code="WC_MASS_UNIT_NOT_STRING",
                severity=Severity.ERROR,
                message=f"expected a unit string, received {type(raw).__name__}",
                field="mass_unit",
            )
        )
        return None

    try:
        units.parse_mass_unit(raw)
    except units.UnitError as exc:
        diagnostics.append(
            Diagnostic(
                code="WC_MASS_UNIT_INVALID",
                severity=Severity.ERROR,
                message=str(exc),
                field="mass_unit",
            )
        )
        return None

    return raw


def _optional_text(document: Mapping[str, Any], field_name: str) -> str | None:
    """Read an optional free-text field.

    Args:
        document: The input document.
        field_name: Field to read.

    Returns:
        The text, or ``None`` when absent or not a string.
    """
    value = document.get(field_name)
    return value if isinstance(value, str) else None


def calculate(document: Mapping[str, Any]) -> CalculationOutcome:
    """Compute the water content of one specimen.

    This function never raises for problems in user data: every such problem
    is reported as an ``ERROR`` diagnostic and no result is produced.

    Args:
        document: Input document containing ``mass_unit`` and the three masses
            ``container_mass``, ``container_plus_moist_mass`` and
            ``container_plus_dry_mass``. Optional ``sample_id`` and ``notes``
            are echoed into the result.

    Returns:
        A :class:`CalculationOutcome` whose ``result`` is ``None`` if any error
        was found.

    Raises:
        TypeError: If ``document`` is not a mapping.
    """
    if not isinstance(document, Mapping):
        raise TypeError(f"document must be a mapping, got {type(document).__name__}")

    diagnostics: list[Diagnostic] = []
    steps: list[TraceStep] = []

    mass_unit = _read_mass_unit(document, diagnostics)
    masses: dict[str, float] = {}
    if mass_unit is not None:
        for field_name in _MASS_FIELDS:
            value = _read_mass(document, field_name, mass_unit, diagnostics)
            if value is not None:
                masses[field_name] = value

    def trace() -> CalculationTrace:
        return CalculationTrace(
            procedure_id=PROCEDURE_ID,
            procedure_version=PROCEDURE_VERSION,
            steps=tuple(steps),
        )

    for field_name in _MASS_FIELDS:
        if field_name in masses:
            steps.append(
                TraceStep(
                    step=len(steps) + 1,
                    label=field_name,
                    expression=f"recorded mass, converted to {units.CANONICAL_MASS_UNIT}",
                    value=masses[field_name],
                    unit=units.CANONICAL_MASS_UNIT,
                    source=f"{document[field_name]!r} {mass_unit}",
                )
            )

    if has_errors(tuple(diagnostics)):
        return CalculationOutcome(
            procedure_id=PROCEDURE_ID,
            procedure_version=PROCEDURE_VERSION,
            result=None,
            trace=trace(),
            diagnostics=tuple(diagnostics),
        )

    # The early return above guarantees no error was recorded, and a missing or
    # invalid unit always records one.
    assert mass_unit is not None

    container = masses["container_mass"]
    moist_total = masses["container_plus_moist_mass"]
    dry_total = masses["container_plus_dry_mass"]

    for field_name, value in masses.items():
        if value < 0.0:
            diagnostics.append(
                Diagnostic(
                    code="WC_NEGATIVE_MASS",
                    severity=Severity.ERROR,
                    message=f"mass must not be negative, received {value!r} kg",
                    field=field_name,
                )
            )

    mass_solids = dry_total - container
    mass_water = moist_total - dry_total

    if mass_solids <= 0.0:
        diagnostics.append(
            Diagnostic(
                code="WC_ZERO_OR_NEGATIVE_DRY_MASS",
                severity=Severity.ERROR,
                message=(
                    "the dry specimen mass must be greater than the container mass; "
                    f"container {container!r} kg, container plus dry specimen {dry_total!r} kg"
                ),
                field="container_plus_dry_mass",
            )
        )

    if mass_water < 0.0:
        diagnostics.append(
            Diagnostic(
                code="WC_NEGATIVE_WATER_MASS",
                severity=Severity.ERROR,
                message=(
                    "the moist specimen cannot be lighter than the dry specimen; "
                    f"container plus moist {moist_total!r} kg, "
                    f"container plus dry {dry_total!r} kg"
                ),
                field="container_plus_moist_mass",
            )
        )

    if has_errors(tuple(diagnostics)):
        return CalculationOutcome(
            procedure_id=PROCEDURE_ID,
            procedure_version=PROCEDURE_VERSION,
            result=None,
            trace=trace(),
            diagnostics=tuple(diagnostics),
        )

    steps.append(
        TraceStep(
            step=len(steps) + 1,
            label="mass_water",
            expression="m(container + moist) - m(container + dry)",
            value=mass_water,
            unit=units.CANONICAL_MASS_UNIT,
        )
    )
    steps.append(
        TraceStep(
            step=len(steps) + 1,
            label="mass_solids",
            expression="m(container + dry) - m(container)",
            value=mass_solids,
            unit=units.CANONICAL_MASS_UNIT,
        )
    )

    ratio = mass_water / mass_solids
    percent = 100.0 * ratio

    if not math.isfinite(ratio) or not math.isfinite(percent):
        diagnostics.append(
            Diagnostic(
                code="WC_RESULT_NOT_FINITE",
                severity=Severity.ERROR,
                message=(
                    "the computed water content is not a finite number: the ratio of water "
                    "mass to dry-solids mass overflows the range of a double "
                    f"(mass of water {mass_water!r} kg, mass of solids {mass_solids!r} kg)"
                ),
            )
        )
        return CalculationOutcome(
            procedure_id=PROCEDURE_ID,
            procedure_version=PROCEDURE_VERSION,
            result=None,
            trace=trace(),
            diagnostics=tuple(diagnostics),
        )

    steps.append(
        TraceStep(
            step=len(steps) + 1,
            label="water_content_ratio",
            expression="mass_water / mass_solids",
            value=ratio,
            unit="1",
        )
    )
    steps.append(
        TraceStep(
            step=len(steps) + 1,
            label="water_content_percent",
            expression="100 * mass_water / mass_solids",
            value=percent,
            unit="%",
        )
    )

    try:
        reported_percent = round_half_up(percent, REPORTED_DECIMALS)
    except RoundingError as exc:
        diagnostics.append(
            Diagnostic(
                code="WC_REPORTED_VALUE_NOT_REPRESENTABLE",
                severity=Severity.ERROR,
                message=f"the water content cannot be rounded for reporting: {exc}",
            )
        )
        return CalculationOutcome(
            procedure_id=PROCEDURE_ID,
            procedure_version=PROCEDURE_VERSION,
            result=None,
            trace=trace(),
            diagnostics=tuple(diagnostics),
        )

    # Comparison policy: the zero-water check tests the computed value for an
    # exact zero, because it is a statement about the recorded masses. The
    # high-water check is applied to the *reported* value, because the threshold
    # is only meaningful at the precision the value is published at: an input
    # that is nominally 100 % can compute to 100.00000000000004 % in binary
    # floating point, and a diagnostic reading "100.0% exceeds 100%" is not a
    # statement anyone can act on. A value that reports above 100.0 % is still
    # flagged, so the warning is not suppressed.
    if percent == 0.0:
        diagnostics.append(
            Diagnostic(
                code="WC_ZERO_WATER_CONTENT",
                severity=Severity.WARNING,
                message=(
                    "no mass loss was recorded between the moist and dry specimens; "
                    "confirm that the specimen was not already dry"
                ),
            )
        )
    if reported_percent > 100.0:
        diagnostics.append(
            Diagnostic(
                code="WC_HIGH_WATER_CONTENT",
                severity=Severity.WARNING,
                message=(
                    f"reported water content of {reported_percent:.1f}% exceeds 100%; "
                    "this occurs in organic, peaty and some fine-grained soils, but "
                    "confirm the recorded masses"
                ),
            )
        )

    if CONTRACT.clause_review_status is ClauseReviewStatus.NOT_REVIEWED:
        diagnostics.append(
            Diagnostic(
                code="WC_STANDARD_CLAUSES_NOT_REVIEWED",
                severity=Severity.NOTE,
                message=(
                    "the procedural requirements of the cited standard have not been "
                    "reviewed or implemented; only the gravimetric relation is applied"
                ),
            )
        )

    result = WaterContentResult(
        water_content_ratio=ratio,
        water_content_percent=percent,
        reported_percent=reported_percent,
        reported_decimals=REPORTED_DECIMALS,
        mass_water_kg=mass_water,
        mass_solids_kg=mass_solids,
        mass_container_kg=container,
        mass_moist_total_kg=moist_total,
        mass_dry_total_kg=dry_total,
        input_mass_unit=mass_unit,
        sample_id=_optional_text(document, "sample_id"),
        notes=_optional_text(document, "notes"),
    )

    return CalculationOutcome(
        procedure_id=PROCEDURE_ID,
        procedure_version=PROCEDURE_VERSION,
        result=result,
        trace=trace(),
        diagnostics=tuple(diagnostics),
    )
