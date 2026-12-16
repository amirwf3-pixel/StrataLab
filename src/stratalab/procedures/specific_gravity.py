"""Specific gravity of soil solids, determined by water pycnometer.

Scope
-----
This module computes the specific gravity of the *solid particles* of a soil
specimen, ``Gs``, from masses recorded in a pycnometer determination and the
temperature at which they were recorded. It implements a **calculation**. It
does not implement a test method: removing entrained air, equilibrating the
contents to a temperature, filling the pycnometer to the mark, balance
accuracy, replicate determinations and acceptance criteria are all outside what
this module does, and nothing here checks that a determination was performed in
any particular way.

Two calculation routes are supported, selected by the required ``method``
field:

``oven_dry``
    The specimen was dried before it went into the pycnometer, so the mass of
    solids is recorded directly, as ``dry_soil_mass``.

``moist``
    The specimen went into the pycnometer at its natural water content. The
    mass of solids follows from the recorded ``moist_soil_mass`` and the water
    content of a companion specimen, ``water_content_percent``, as
    ``m_s = m_moist / (1 + w/100)``.

Mathematical model
------------------
With the pycnometer filled to the same mark in both weighings, the volume of
the solid particles is the volume of water they displace:

    V_s * rho_w(T) = m_s + m_pw - m_psw

so the specific gravity at the recorded temperature is

    Gs(T) = m_s / (m_s + m_pw - m_psw)

where ``m_s`` is the mass of dry soil solids, ``m_pw`` the mass of the
pycnometer filled with water at ``T``, ``m_psw`` the mass of the pycnometer
holding the soil and water at ``T``, and ``rho_w(T)`` the density of water at
``T``. This is a derived relationship: it follows from the definition
``Gs = rho_s / rho_w`` and the conservation of volume, and rests on no clause
of any standard.

The specimen's own water cancels out of that balance, because it displaces an
equal mass of the water that would otherwise have filled the pycnometer:

    m_psw = m_s + m_pw - V_s * rho_w(T)

which is why both routes share one equation.

The correction to the reference temperature of 20 degrees Celsius is

    Gs(20) = K * Gs(T),    K = rho_w(T) / rho_w(20)

with ``K > 1`` below 20 degrees Celsius and ``K < 1`` above it. The direction
follows from the mass balance: the determination fixes the volume of the solids
and their mass, hence their density, so a determination made in colder, denser
water under-reports the ratio and the correction scales that value up.

Water density
-------------
``rho_w(T)`` is computed from the internationally recommended table of Tanaka
et al. (2001) over 0 to 40 degrees Celsius, never assumed to be 1000 kg/m3 and
never interpolated from a table:

    rho_w(t) = a5 * (1 - (t + a1)**2 * (t + a2) / (a3 * (t + a4)))
    a1 = -3.983035, a2 = 301.797, a3 = 522528.9, a4 = 69.34881, a5 = 999.974950

It returns 998.207 kg/m3 at 20 degrees Celsius and 999.975 kg/m3 at 4 degrees
Celsius. The relation is used over its fitted interval and nowhere else: a
recorded temperature outside 0 to 40 degrees Celsius is refused rather than
extrapolated, because outside its range the polynomial still returns smooth,
plausible numbers that no measurement supports.

Reporting
---------
``Gs`` is reported to the nearest 0.01. That is a presentation policy of this
project, chosen because 0.01 is the precision at which specific gravity is
conventionally tabulated; it is not derived from a reviewed clause of the
cited standard, nor from the ASTM practice on significant digits and rounding,
whose text has not been consulted. The unrounded values remain in the result
and in the trace.

The band 2.60 to 2.90 covers most soil solids. A reported value outside it is
flagged as a ``WARNING`` and is still reported: unusual is not the same as
impossible, and heavy minerals, iron-rich soils and some organic soils
legitimately fall outside the band.

Diagnostics
-----------
Findings are classified as input error, mathematical impossibility, method
applicability, unusual-but-valid or informational. Every code, its severity and
the condition that raises it are listed in
``docs/verification/specific_gravity.md``, and the vocabulary is asserted by a
test so that it cannot drift away from that table. Nothing is silently clamped,
corrected or substituted: a value that cannot be used produces an ERROR and no
result.

Provenance
----------
The standard cited in the contract is ASTM D854-23, at the designation supplied
for it. Its text was not available to this implementation, no clause of it has
been read, and its clause review status is ``not_reviewed``.

The academic reference is Das, *Principles of Geotechnical Engineering*, seventh
edition, at the mapping the project owner verified from their local copy on
2026-12-16: chapter 2, *Origin of Soil and Grain Size*, section 2.4, *Specific
Gravity*, with table 2.4, *Specific Gravity of Common Minerals*, which lists
quartz at 2.65. That table is also where the 2.60 to 2.90 band used by the
warning comes from. The printed page number is not recorded, because it has not
been confirmed from the PDF, and the book itself was not opened by this
implementation.

The water-density relation was not checked against its source either; it was
validated against an independent published fit and against accepted values, as
recorded in ``docs/verification/specific_gravity.md``. The method selection, the
equations and their justification are recorded in
``docs/adr/0003-specific-gravity-method.md``.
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

PROCEDURE_ID = "specific_gravity"
PROCEDURE_VERSION = "1.0.0"

#: Number of decimal places used for the reported value.
#:
#: A presentation policy of this project, not a clause: 0.01 is the precision at
#: which specific gravity is conventionally tabulated. The unrounded values are
#: kept in the result and in the trace.
REPORTED_DECIMALS = 2

#: Calculation route in which the specimen was dried before weighing.
METHOD_OVEN_DRY = "oven_dry"

#: Calculation route in which the specimen was weighed at its natural water content.
METHOD_MOIST = "moist"

#: Accepted values of the ``method`` field, in documentation order.
SUPPORTED_METHODS = (METHOD_OVEN_DRY, METHOD_MOIST)

#: Temperature to which the determination is corrected, in degrees Celsius.
REFERENCE_TEMPERATURE_CELSIUS = 20.0

#: Lowest recorded temperature the water-density relation is used at.
MIN_TEMPERATURE_CELSIUS = 0.0

#: Highest recorded temperature the water-density relation is used at.
MAX_TEMPERATURE_CELSIUS = 40.0

#: Lower end of the range typical of most soil solids; a reporting flag, not a limit.
TYPICAL_MIN_SPECIFIC_GRAVITY = 2.6

#: Upper end of the range typical of most soil solids; a reporting flag, not a limit.
TYPICAL_MAX_SPECIFIC_GRAVITY = 2.9

_FIELD_METHOD = "method"
_FIELD_MASS_UNIT = "mass_unit"
_FIELD_TEMPERATURE = "test_temperature_celsius"
_FIELD_DRY_SOIL = "dry_soil_mass"
_FIELD_MOIST_SOIL = "moist_soil_mass"
_FIELD_WATER_CONTENT = "water_content_percent"
_FIELD_PYCNOMETER_WATER = "pycnometer_water_mass"
_FIELD_PYCNOMETER_SOIL_WATER = "pycnometer_soil_water_mass"

#: Mass fields read for each route, in trace order.
_MASS_FIELDS_BY_METHOD: dict[str, tuple[str, ...]] = {
    METHOD_OVEN_DRY: (_FIELD_DRY_SOIL, _FIELD_PYCNOMETER_WATER, _FIELD_PYCNOMETER_SOIL_WATER),
    METHOD_MOIST: (_FIELD_MOIST_SOIL, _FIELD_PYCNOMETER_WATER, _FIELD_PYCNOMETER_SOIL_WATER),
}

#: Mass and content fields that belong to the *other* route, flagged when present.
_UNUSED_FIELDS_BY_METHOD: dict[str, tuple[str, ...]] = {
    METHOD_OVEN_DRY: (_FIELD_MOIST_SOIL, _FIELD_WATER_CONTENT),
    METHOD_MOIST: (_FIELD_DRY_SOIL,),
}

#: Coefficients of the Tanaka et al. (2001) water-density relation, in the order
#: ``a1`` to ``a5`` used by :func:`water_density_kg_m3`.
_TANAKA_COEFFICIENTS = (-3.983035, 301.797, 522528.9, 69.34881, 999.974950)


def water_density_kg_m3(temperature_celsius: float) -> float:
    """Return the density of air-free water at one atmosphere.

    The relation is the closed form of the recommended table of Tanaka et al.
    (2001), valid over 0 to 40 degrees Celsius. It is evaluated exactly as
    published; no interpolation, table lookup or rounding is applied here.

    Args:
        temperature_celsius: Water temperature in degrees Celsius. Callers are
            responsible for keeping this within the fitted interval; the
            procedure refuses a recorded temperature outside 0 to 40 degrees
            Celsius before calling, rather than extrapolating.

    Returns:
        Density in kilograms per cubic metre.
    """
    a1, a2, a3, a4, a5 = _TANAKA_COEFFICIENTS
    return a5 * (
        1.0
        - (temperature_celsius + a1) ** 2
        * (temperature_celsius + a2)
        / (a3 * (temperature_celsius + a4))
    )


#: Density of water at the reference temperature, from the same relation.
#:
#: Computed rather than written down, so that the correction factor is exactly
#: one at the reference temperature and cannot drift away from the relation.
WATER_DENSITY_AT_REFERENCE_KG_M3 = water_density_kg_m3(REFERENCE_TEMPERATURE_CELSIUS)


CONTRACT = ProcedureContract(
    procedure_id=PROCEDURE_ID,
    procedure_version=PROCEDURE_VERSION,
    title="Specific gravity of soil solids by water pycnometer",
    basis_type=BasisType.NORMATIVE,
    calculation_method=(
        "Specific gravity of the soil solids is taken from the pycnometer mass balance "
        "Gs(T) = m_s / (m_s + m_pw - m_psw), with the dry mass of solids recorded directly "
        "(oven_dry) or derived from the moist mass and water content (moist), and corrected "
        "to 20 degC as Gs(20) = Gs(T) * rho_w(T) / rho_w(20)."
    ),
    input_units={
        _FIELD_METHOD: f"calculation route - one of: {', '.join(SUPPORTED_METHODS)}",
        _FIELD_MASS_UNIT: f"unit selector - one of: {', '.join(units.SUPPORTED_MASS_UNITS)}",
        _FIELD_TEMPERATURE: "degC - temperature of the pycnometer contents, 0 to 40",
        _FIELD_DRY_SOIL: "<mass_unit> - oven_dry route only",
        _FIELD_MOIST_SOIL: "<mass_unit> - moist route only",
        _FIELD_WATER_CONTENT: "% - moist route only",
        _FIELD_PYCNOMETER_WATER: "<mass_unit>",
        _FIELD_PYCNOMETER_SOIL_WATER: "<mass_unit>",
    },
    output_units={
        "specific_gravity_at_test_temperature": "1",
        "specific_gravity_20c": "1",
        "reported_specific_gravity": "1",
        "temperature_correction_factor": "1",
        "water_density_kg_m3": "kg/m**3",
        "displaced_water_mass": "kg",
        "dry_soil_mass": "kg",
    },
    standards=("astm-d854-23",),
    literature=("das-principles-7e-ch2",),
    assumptions=(
        "Both weighings are made with the same pycnometer filled to the same mark, at the "
        "recorded temperature, so that the displaced volume is the volume of the solid "
        "particles.",
        "Entrained air has been removed from the pycnometer contents before the second "
        "weighing; this module neither performs nor checks that step.",
        "The recorded temperature applies to the water and the solids alike, after thermal "
        "equilibration.",
        "The solid particles are unaffected by the water: no dissolution, hydration or "
        "swelling takes place during the determination.",
        "For the moist route, the supplied water content belongs to the same soil and is "
        "representative of the specimen, and the moisture present in the specimen cancels "
        "from the mass balance.",
        "Water density is taken from a published relation for air-free water at one "
        "atmosphere, not from the value 1000 kg/m3.",
    ),
    limitations=(
        "Only the calculation is implemented. The procedural requirements of the cited "
        "standard - removing entrained air, temperature equilibration, filling to the mark, "
        "balance accuracy, replicate determinations, the standard's own temperature "
        "correction and its reporting rules - are not implemented, performed or checked.",
        "Support for a calculation route means the arithmetic for it is defined and tested; "
        "it is not a statement that the determination was carried out as any standard "
        "directs.",
        "The water-density relation is used over 0 to 40 degC only. A recorded temperature "
        "outside that interval is refused, never extrapolated.",
        "The relation describes air-free water at one atmosphere. Dissolved salts raise the "
        "density of the pore water and bias the result; no correction for salinity is "
        "implemented.",
        "No propagation of balance resolution, temperature uncertainty or reading error is "
        "performed, and no replicate averaging or acceptance criterion is applied.",
        "The band 2.60 to 2.90 is the interval covering most of the minerals listed in table "
        "2.4 of the cited textbook. It is a reference interval for a warning, not a property of "
        "the quantity: a value outside it is reported with a warning and is never refused.",
        "Reporting to 0.01 is a presentation policy of this project. It is not derived from "
        "a reviewed clause of the cited standard, nor from the ASTM practice on significant "
        "digits and rounding, whose text has not been consulted.",
        "The result is a laboratory index value for the solid particles. It carries no "
        "design meaning on its own and must not be used directly in a design calculation "
        "without engineering review.",
    ),
    deviations=(
        "The procedural requirements of the cited standard are not implemented: only the "
        "calculation is performed, on masses supplied by the user.",
        "The standard's own temperature-correction table is not used. A published "
        "water-density relation is used instead, and the two may differ in their last "
        "figures.",
        "Reporting precision is a policy of this project rather than a rule taken from a "
        "reviewed clause.",
    ),
    verification_status=VerificationStatus.BENCHMARK_VERIFIED,
    verification_evidence=(
        "tests/benchmark/test_specific_gravity_benchmarks.py",
        "docs/verification/specific_gravity.md",
    ),
    clause_review_status=ClauseReviewStatus.NOT_REVIEWED,
    human_review=None,
)


@dataclass(frozen=True)
class SpecificGravityResult:
    """Outcome of a specific-gravity calculation."""

    method: str
    """The calculation route that was used, as recorded in the input document."""

    specific_gravity_at_test_temperature: float
    """``Gs`` at the recorded temperature; dimensionless."""

    specific_gravity_20c: float
    """``Gs`` corrected to 20 degrees Celsius, at full double precision."""

    reported_specific_gravity: float
    """``Gs`` at 20 degrees Celsius, rounded for reporting."""

    reported_decimals: int
    """Number of decimal places used by :attr:`reported_specific_gravity`."""

    temperature_correction_factor: float
    """``rho_w(T) / rho_w(20)``, the factor applied to the uncorrected value."""

    test_temperature_celsius: float
    """The recorded temperature of the pycnometer contents."""

    water_density_kg_m3: float
    """Density of water at the recorded temperature."""

    water_density_at_20c_kg_m3: float
    """Density of water at the reference temperature, from the same relation."""

    mass_dry_soil_kg: float
    """Mass of dry soil solids used in the mass balance."""

    mass_pycnometer_water_kg: float
    mass_pycnometer_soil_water_kg: float
    mass_displaced_water_kg: float

    input_mass_unit: str
    """The mass unit declared by the user; recorded so that the report can echo it."""

    mass_moist_soil_kg: float | None = None
    """Mass of the moist specimen, for the ``moist`` route only."""

    water_content_percent: float | None = None
    """Water content used to derive the dry mass, for the ``moist`` route only."""

    sample_id: str | None = None
    notes: str | None = None

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-serialisable representation.

        Returns:
            Mapping with the reported value, its precision, the correction and the
            normalised masses.
        """
        return {
            "method": self.method,
            "specific_gravity_at_test_temperature": self.specific_gravity_at_test_temperature,
            "specific_gravity_20c": self.specific_gravity_20c,
            "reported_specific_gravity": self.reported_specific_gravity,
            "reported_decimals": self.reported_decimals,
            "test_temperature_celsius": self.test_temperature_celsius,
            "temperature_correction_factor": self.temperature_correction_factor,
            "water_density_kg_m3": self.water_density_kg_m3,
            "water_density_at_20c_kg_m3": self.water_density_at_20c_kg_m3,
            "input_mass_unit": self.input_mass_unit,
            "masses_kg": {
                "dry_soil": self.mass_dry_soil_kg,
                "moist_soil": self.mass_moist_soil_kg,
                "pycnometer_water": self.mass_pycnometer_water_kg,
                "pycnometer_soil_water": self.mass_pycnometer_soil_water_kg,
                "displaced_water": self.mass_displaced_water_kg,
            },
            "water_content_percent": self.water_content_percent,
            "sample_id": self.sample_id,
            "notes": self.notes,
        }


@dataclass(frozen=True)
class CalculationOutcome:
    """A calculation attempt: either a result or the reasons there is none."""

    procedure_id: str
    procedure_version: str
    result: SpecificGravityResult | None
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


def _read_method(document: Mapping[str, Any], diagnostics: list[Diagnostic]) -> str | None:
    """Read and validate the calculation route.

    Args:
        document: The input document.
        diagnostics: Accumulator for findings.

    Returns:
        The accepted route, or ``None`` if it is missing, not a string, or not
        one of :data:`SUPPORTED_METHODS`.
    """
    if _FIELD_METHOD not in document:
        diagnostics.append(
            Diagnostic(
                code="SG_METHOD_MISSING",
                severity=Severity.ERROR,
                message=(
                    "'method' is required so that the route which produced the masses is "
                    f"explicit; accepted values are {', '.join(SUPPORTED_METHODS)}"
                ),
                field=_FIELD_METHOD,
            )
        )
        return None

    raw = document[_FIELD_METHOD]
    if not isinstance(raw, str):
        diagnostics.append(
            Diagnostic(
                code="SG_METHOD_NOT_STRING",
                severity=Severity.ERROR,
                message=(
                    f"expected a method name, received {type(raw).__name__}; accepted values "
                    f"are {', '.join(SUPPORTED_METHODS)}"
                ),
                field=_FIELD_METHOD,
            )
        )
        return None

    if raw not in SUPPORTED_METHODS:
        diagnostics.append(
            Diagnostic(
                code="SG_METHOD_UNSUPPORTED",
                severity=Severity.ERROR,
                message=(
                    f"unknown method {raw!r}; this procedure implements only "
                    f"{', '.join(SUPPORTED_METHODS)}. No other route is mapped onto these, "
                    "and no other route is implemented"
                ),
                field=_FIELD_METHOD,
            )
        )
        return None

    return raw


def _read_mass_unit(document: Mapping[str, Any], diagnostics: list[Diagnostic]) -> str | None:
    """Read and validate the declared mass unit.

    Args:
        document: The input document.
        diagnostics: Accumulator for findings.

    Returns:
        The declared unit, or ``None`` if it is missing or invalid.
    """
    if _FIELD_MASS_UNIT not in document:
        diagnostics.append(
            Diagnostic(
                code="SG_MASS_UNIT_MISSING",
                severity=Severity.ERROR,
                message="'mass_unit' is required so that the unit of every mass is explicit",
                field=_FIELD_MASS_UNIT,
            )
        )
        return None

    raw = document[_FIELD_MASS_UNIT]
    if not isinstance(raw, str):
        diagnostics.append(
            Diagnostic(
                code="SG_MASS_UNIT_NOT_STRING",
                severity=Severity.ERROR,
                message=f"expected a unit string, received {type(raw).__name__}",
                field=_FIELD_MASS_UNIT,
            )
        )
        return None

    try:
        units.parse_mass_unit(raw)
    except units.UnitError as exc:
        diagnostics.append(
            Diagnostic(
                code="SG_MASS_UNIT_INVALID",
                severity=Severity.ERROR,
                message=str(exc),
                field=_FIELD_MASS_UNIT,
            )
        )
        return None

    return raw


def _read_number(
    document: Mapping[str, Any],
    field_name: str,
    diagnostics: list[Diagnostic],
) -> float | None:
    """Read one numeric field without converting it.

    Args:
        document: The input document.
        field_name: Which field to read.
        diagnostics: Accumulator for findings.

    Returns:
        The value as a finite float, or ``None`` if it could not be read.
    """
    if field_name not in document:
        diagnostics.append(
            Diagnostic(
                code="SG_FIELD_MISSING",
                severity=Severity.ERROR,
                message="required value is missing from the input document",
                field=field_name,
            )
        )
        return None

    raw = document[field_name]
    if isinstance(raw, bool) or not isinstance(raw, (int, float)):
        diagnostics.append(
            Diagnostic(
                code="SG_VALUE_NOT_NUMERIC",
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
                code="SG_VALUE_NOT_REPRESENTABLE",
                severity=Severity.ERROR,
                message=(
                    "the value is outside the range of a double precision number "
                    "(its magnitude exceeds about 1.8e308); record it in a larger unit"
                ),
                field=field_name,
            )
        )
        return None

    if not math.isfinite(number):
        diagnostics.append(
            Diagnostic(
                code="SG_VALUE_NOT_FINITE",
                severity=Severity.ERROR,
                message=f"expected a finite number, received {number!r}",
                field=field_name,
            )
        )
        return None

    return number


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
        The mass in kilograms, or ``None`` if it could not be read or did not
        survive conversion.
    """
    number = _read_number(document, field_name, diagnostics)
    if number is None:
        return None

    canonical = units.to_canonical_mass(mass_unit, number)
    if not math.isfinite(canonical):
        diagnostics.append(
            Diagnostic(
                code="SG_MASS_NOT_REPRESENTABLE",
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
    """Compute the specific gravity of the solids of one specimen.

    This function never raises for problems in user data: every such problem is
    reported as an ``ERROR`` diagnostic and no result is produced.

    Args:
        document: Input document containing ``method``, ``mass_unit``,
            ``test_temperature_celsius`` and the masses required by that route:
            ``dry_soil_mass`` for ``oven_dry``; ``moist_soil_mass`` and
            ``water_content_percent`` for ``moist``; and, for both,
            ``pycnometer_water_mass`` and ``pycnometer_soil_water_mass``.
            Optional ``sample_id`` and ``notes`` are echoed into the result.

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

    def trace() -> CalculationTrace:
        return CalculationTrace(
            procedure_id=PROCEDURE_ID,
            procedure_version=PROCEDURE_VERSION,
            steps=tuple(steps),
        )

    def refuse() -> CalculationOutcome:
        return CalculationOutcome(
            procedure_id=PROCEDURE_ID,
            procedure_version=PROCEDURE_VERSION,
            result=None,
            trace=trace(),
            diagnostics=tuple(diagnostics),
        )

    def note_step(
        label: str,
        expression: str,
        value: float,
        unit: str,
        source: str | None = None,
    ) -> None:
        steps.append(
            TraceStep(
                step=len(steps) + 1,
                label=label,
                expression=expression,
                value=value,
                unit=unit,
                source=source,
            )
        )

    method = _read_method(document, diagnostics)
    mass_unit = _read_mass_unit(document, diagnostics)

    masses: dict[str, float] = {}
    if method is not None and mass_unit is not None:
        for field_name in _MASS_FIELDS_BY_METHOD[method]:
            value = _read_mass(document, field_name, mass_unit, diagnostics)
            if value is not None:
                masses[field_name] = value
                note_step(
                    field_name,
                    f"recorded mass, converted to {units.CANONICAL_MASS_UNIT}",
                    value,
                    units.CANONICAL_MASS_UNIT,
                    source=f"{document[field_name]!r} {mass_unit}",
                )

    temperature = _read_number(document, _FIELD_TEMPERATURE, diagnostics)
    if temperature is not None:
        if not MIN_TEMPERATURE_CELSIUS <= temperature <= MAX_TEMPERATURE_CELSIUS:
            diagnostics.append(
                Diagnostic(
                    code="SG_TEMPERATURE_OUT_OF_RANGE",
                    severity=Severity.ERROR,
                    message=(
                        f"the recorded temperature {temperature!r} degC is outside the "
                        f"interval {MIN_TEMPERATURE_CELSIUS:g} to "
                        f"{MAX_TEMPERATURE_CELSIUS:g} degC over which the density of water "
                        "is known to this procedure; the value is refused rather than "
                        "extrapolated"
                    ),
                    field=_FIELD_TEMPERATURE,
                )
            )
        else:
            note_step(
                _FIELD_TEMPERATURE,
                "recorded temperature of the pycnometer contents",
                temperature,
                "degC",
            )

    water_content: float | None = None
    if method == METHOD_MOIST:
        water_content = _read_number(document, _FIELD_WATER_CONTENT, diagnostics)
        if water_content is not None:
            if water_content < 0.0:
                diagnostics.append(
                    Diagnostic(
                        code="SG_WATER_CONTENT_NEGATIVE",
                        severity=Severity.ERROR,
                        message=(
                            "the water content used to derive the dry mass must not be "
                            f"negative: a moist specimen contains at least its solids, "
                            f"received {water_content!r} %"
                        ),
                        field=_FIELD_WATER_CONTENT,
                    )
                )
            else:
                note_step(
                    _FIELD_WATER_CONTENT,
                    "recorded water content of a companion specimen",
                    water_content,
                    "%",
                )

    if method is not None:
        for field_name in _UNUSED_FIELDS_BY_METHOD[method]:
            if field_name in document:
                diagnostics.append(
                    Diagnostic(
                        code="SG_FIELD_NOT_USED_BY_METHOD",
                        severity=Severity.WARNING,
                        message=(
                            f"{field_name!r} is recorded but is not used by the "
                            f"{method!r} route; the dry mass of solids is "
                            + (
                                "taken from 'dry_soil_mass'"
                                if method == METHOD_OVEN_DRY
                                else "derived from 'moist_soil_mass' and 'water_content_percent'"
                            )
                        ),
                        field=field_name,
                    )
                )

    if has_errors(tuple(diagnostics)):
        return refuse()

    # The error gates above guarantee every value used below was read
    # successfully: a missing or malformed value always records an ERROR.
    assert method is not None
    assert mass_unit is not None
    assert temperature is not None

    for field_name, value in masses.items():
        if value < 0.0:
            diagnostics.append(
                Diagnostic(
                    code="SG_NEGATIVE_MASS",
                    severity=Severity.ERROR,
                    message=f"mass must not be negative, received {value!r} kg",
                    field=field_name,
                )
            )
        elif value == 0.0:
            diagnostics.append(
                Diagnostic(
                    code="SG_ZERO_MASS",
                    severity=Severity.ERROR,
                    message=(
                        "a recorded mass is exactly zero; a pycnometer, a water-filled "
                        "pycnometer and a soil specimen all have a positive mass, so this "
                        "reading is not a measurement"
                    ),
                    field=field_name,
                )
            )

    if has_errors(tuple(diagnostics)):
        return refuse()

    mass_pycnometer_water = masses[_FIELD_PYCNOMETER_WATER]
    mass_pycnometer_soil_water = masses[_FIELD_PYCNOMETER_SOIL_WATER]

    if method == METHOD_MOIST:
        assert water_content is not None
        moist_soil_mass = masses[_FIELD_MOIST_SOIL]
        mass_dry_soil = moist_soil_mass / (1.0 + water_content / 100.0)
        mass_moist_soil: float | None = moist_soil_mass
        note_step(
            _FIELD_DRY_SOIL,
            "m(moist specimen) / (1 + w/100)",
            mass_dry_soil,
            units.CANONICAL_MASS_UNIT,
        )
    else:
        mass_moist_soil = None
        mass_dry_soil = masses[_FIELD_DRY_SOIL]

    water_density = water_density_kg_m3(temperature)
    note_step(
        "water_density_at_test_temperature",
        "Tanaka et al. (2001) recommended water-density relation, evaluated at T",
        water_density,
        "kg/m**3",
    )
    note_step(
        "water_density_at_20c",
        "the same relation evaluated at the reference temperature",
        WATER_DENSITY_AT_REFERENCE_KG_M3,
        "kg/m**3",
    )

    displaced_water = mass_dry_soil + mass_pycnometer_water - mass_pycnometer_soil_water

    if not math.isfinite(displaced_water):
        diagnostics.append(
            Diagnostic(
                code="SG_DISPLACED_WATER_NOT_FINITE",
                severity=Severity.ERROR,
                message=(
                    "the mass of displaced water is not a finite number: the sum of the "
                    "recorded masses overflows the range of a double"
                ),
            )
        )
        return refuse()

    if displaced_water <= 0.0:
        diagnostics.append(
            Diagnostic(
                code="SG_DISPLACED_WATER_NOT_POSITIVE",
                severity=Severity.ERROR,
                message=(
                    "the soil must displace a positive mass of water, but "
                    f"m(dry soil) + m(pycnometer + water) - m(pycnometer + soil + water) "
                    f"is {displaced_water!r} kg; the recorded masses are physically "
                    "inconsistent"
                ),
            )
        )
        return refuse()

    note_step(
        "displaced_water_mass",
        "m(dry soil) + m(pycnometer + water) - m(pycnometer + soil + water)",
        displaced_water,
        units.CANONICAL_MASS_UNIT,
    )

    gravity_at_temperature = mass_dry_soil / displaced_water
    note_step(
        "specific_gravity_at_test_temperature",
        "m(dry soil) / m(displaced water)",
        gravity_at_temperature,
        "1",
    )

    correction = water_density / WATER_DENSITY_AT_REFERENCE_KG_M3
    note_step(
        "temperature_correction_factor",
        "rho_w(T) / rho_w(20 degC)",
        correction,
        "1",
    )

    gravity_20c = correction * gravity_at_temperature
    note_step(
        "specific_gravity_20c",
        "temperature_correction_factor * specific_gravity_at_test_temperature",
        gravity_20c,
        "1",
    )

    try:
        reported = round_half_up(gravity_20c, REPORTED_DECIMALS)
    except RoundingError as exc:
        diagnostics.append(
            Diagnostic(
                code="SG_REPORTED_VALUE_NOT_REPRESENTABLE",
                severity=Severity.ERROR,
                message=f"the specific gravity cannot be rounded for reporting: {exc}",
            )
        )
        return refuse()

    note_step(
        "reported_specific_gravity",
        f"specific_gravity_20c rounded to {REPORTED_DECIMALS} decimal places",
        reported,
        "1",
    )

    # The flag is applied to the *reported* value, so that the diagnostic and the
    # published number cannot disagree at the boundary: an input that computes to
    # 2.6000000000000005 reports as 2.60, and a message reading "2.60 is outside
    # 2.60 to 2.90" would not be a statement anyone can act on. A value that
    # reports outside the band is still flagged, so the warning is not suppressed.
    if reported < TYPICAL_MIN_SPECIFIC_GRAVITY or reported > TYPICAL_MAX_SPECIFIC_GRAVITY:
        diagnostics.append(
            Diagnostic(
                code="SG_OUTSIDE_TYPICAL_RANGE",
                severity=Severity.WARNING,
                message=(
                    f"reported specific gravity {reported:.{REPORTED_DECIMALS}f} lies outside "
                    f"{TYPICAL_MIN_SPECIFIC_GRAVITY:.2f} to "
                    f"{TYPICAL_MAX_SPECIFIC_GRAVITY:.2f}, which covers most soil solids. "
                    "This is not a limit: heavy minerals, iron-rich soils and some organic "
                    "soils fall outside it. Confirm the recorded masses and the method."
                ),
            )
        )

    if CONTRACT.clause_review_status is ClauseReviewStatus.NOT_REVIEWED:
        diagnostics.append(
            Diagnostic(
                code="SG_STANDARD_CLAUSES_NOT_REVIEWED",
                severity=Severity.NOTE,
                message=(
                    "the procedural requirements of the cited standard have not been "
                    "reviewed or implemented; only the mass-balance calculation and the "
                    "temperature correction described in the contract are applied"
                ),
            )
        )

    result = SpecificGravityResult(
        method=method,
        specific_gravity_at_test_temperature=gravity_at_temperature,
        specific_gravity_20c=gravity_20c,
        reported_specific_gravity=reported,
        reported_decimals=REPORTED_DECIMALS,
        temperature_correction_factor=correction,
        test_temperature_celsius=temperature,
        water_density_kg_m3=water_density,
        water_density_at_20c_kg_m3=WATER_DENSITY_AT_REFERENCE_KG_M3,
        mass_dry_soil_kg=mass_dry_soil,
        mass_pycnometer_water_kg=mass_pycnometer_water,
        mass_pycnometer_soil_water_kg=mass_pycnometer_soil_water,
        mass_displaced_water_kg=displaced_water,
        input_mass_unit=mass_unit,
        mass_moist_soil_kg=mass_moist_soil,
        water_content_percent=water_content,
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
