"""Sieve-based particle size distribution of a soil specimen.

Scope
-----
This module reduces the masses recorded in a single-set sieve analysis to a
particle-size distribution. It implements a **reduction**, not a test method:
specimen mass, sieve-set selection, sieving duration, agitation, overloading
limits, balance accuracy, drying, replicates and the reporting rules of the
cited standard are outside what this module does, and nothing here checks that
a determination was performed in any particular way.

Mathematical model
------------------
With the dry specimen mass ``M`` as the basis, ``m_i`` the mass retained on
sieve ``i`` (ordered by descending opening), ``P_pan`` the pan mass and
``U = M - (sum(m_i) + P_pan)`` the mass that was not recovered::

    R_i  = 100 * m_i / M                     percent retained
    CR_i = sum_{j<=i} R_j                    cumulative percent retained
    P_i^lo = 100 - CR_i - 100*U/M            lower bound on percent passing
    P_i^up = 100 - CR_i                      upper bound on percent passing

The two passing values bracket the truth, because the size distribution of the
unrecovered mass is not measured. Their difference is exactly ``100*U/M`` at
every sieve; the upper end coincides with the conventional formula, which holds
only if all of that mass were finer than every sieve. Neither end is a measured
curve, and neither is reported as the result. No mass is assigned to any
fraction, no percentage is renormalised, and nothing is rescaled.

Characteristic sizes
--------------------
``D10``, ``D30`` and ``D60`` are read by linear interpolation in ``log10(d)``
against percentage passing, on **each** passing curve, then published with the
direction reversed: a curve reporting more passing reaches a target percentage
at a *smaller* diameter, so the upper passing bound produces the **lower** size
bound and the lower passing bound produces the **upper** size bound. An end
that the data do not determine is reported as ``null`` and never filled, and
nothing is extrapolated outside the recorded range. A target that falls on a
plateau of equal passing values is not resolved to a diameter, because every
diameter in that interval has the same passing value.

The coefficients of uniformity and curvature are computed **on each passing
curve** and reported as indicators. They are not interval bounds: a ratio of
two intervals is not the ratio of its ends.

Status model
------------
Three questions are answered separately, as recorded in
``docs/adr/0004-psd-sieve-analysis-method.md``:

* computational completeness -- the shared document ``status``;
* mass-balance acceptability -- ``mass_balance.classification``;
* engineering finality -- ``engineering_finality``.

Finality is *not* derived from the mass balance. It is derived from five
recorded verification prerequisites, none of which this release can claim:
the standard and edition verified, the procedural clauses reviewed, the
reporting-precision method verified, the calculation validated independently,
and an engineering review authorized. Every result of this release therefore
reports ``state: "withheld"`` with the unmet prerequisites as blockers, while
``status`` stays ``ok`` and the classification is unaffected. Withholding
finality is not a rejection.

The 1.0 percent recovery criterion is a **policy of this project**, unresolved
normatively and adopted by no one; it classifies a balance and confers nothing.

Diagnostics, trace and determinism
----------------------------------
Every departure from the expected is a structured diagnostic; the vocabulary is
pinned by a test. The trace records each intermediate quantity in order, so a
third party can recompute every reported number from the trace and the echoed
input. The module performs no I/O, reads no clock and uses no randomness.
"""

from __future__ import annotations

import itertools
import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any

from stratalab.core import units
from stratalab.core.contract import (
    BasisType,
    ClauseReviewStatus,
    ProcedureContract,
    VerificationStatus,
)
from stratalab.core.diagnostics import Diagnostic, Severity, has_errors
from stratalab.core.rounding import round_half_up
from stratalab.core.trace import CalculationTrace, TraceStep

PROCEDURE_ID = "particle_size_distribution"
PROCEDURE_VERSION = "1.0.0"

#: Recovery criterion used to classify a mass balance, in percent of the basis.
#:
#: A **policy of this project**, unresolved normatively (`Q3`) and adopted by no
#: one. It decides ``within_declared_criterion`` and nothing else; it never
#: grants finality and never rescales anything.
RECOVERY_CRITERION_PERCENT = 1.0

#: Relative tolerance within which a recorded recovery counts as complete.
#:
#: Numerical, not engineering: it recognises a set of masses whose sum equals
#: the basis to floating-point resolution. A picogram of slop on a kilogram
#: cannot hide a real loss.
COMPLETE_RECOVERY_RELATIVE_TOLERANCE = 1e-12

#: Disagreement between the two size bounds, in percent of the lower bound,
#: above which the gradation is flagged as sensitive to the mass loss.
#:
#: A reporting policy. It never changes a number, never blocks a result and
#: never affects finality.
GRADATION_SENSITIVITY_WARNING_PERCENT = 5.0

#: Decimal places used for the reported percentage-passing values.
REPORTED_PERCENT_DECIMALS = 1

#: Decimal places used for the reported coefficient indicators.
REPORTED_COEFFICIENT_DECIMALS = 2

#: Coarsest and finest openings covered by the cited standard's published scope.
OPENING_SCOPE_MIN_MM = 0.075
OPENING_SCOPE_MAX_MM = 75.0

#: Fewer distinct openings than this is reported as a sparse curve.
SPARSE_CURVE_MIN_OPENINGS = 4

#: Tolerance used when testing a percentage for equality, in percentage points.
#:
#: Numerical, not engineering: six orders of magnitude below the recording
#: precision. It serves both the "on a recorded point" test and the plateau test.
PERCENT_EQUALITY_TOLERANCE = 1e-9

#: The finest opening of the standard sieve series the specification cites.
FINEST_STANDARD_OPENING_MM = 0.075

#: Relative tolerance used when testing two openings for equality.
_OPENING_RELATIVE_TOLERANCE = 1e-9

CLASSIFICATION_COMPLETE = "complete"
CLASSIFICATION_WITHIN = "within_declared_criterion"
CLASSIFICATION_OUTSIDE = "outside_declared_criterion"

CRITERION_PROVENANCE_PROJECT_POLICY = "project_policy"
CRITERION_STATUS_UNRESOLVED = "unresolved"
CRITERION_STATUS_ADOPTED = "adopted"

FINALITY_GRANTED = "granted"
FINALITY_WITHHELD = "withheld"
FINALITY_SCOPE = "result_usability"

#: The verification prerequisites of engineering finality, in the order in which
#: they are reported and in which they appear in ``blockers``.
FINALITY_PREREQUISITES: tuple[str, ...] = (
    "standard_and_edition_verified",
    "procedural_clauses_reviewed",
    "reporting_precision_method_verified",
    "independent_calculation_validated",
    "engineering_review_authorized",
)

#: Blocker recorded when the mass balance falls outside the declared criterion.
BLOCKER_OUTSIDE_CRITERION = CLASSIFICATION_OUTSIDE

#: Blocker recorded when the criterion in force has not been adopted.
BLOCKER_CRITERION_UNRESOLVED = "acceptance_criterion_unresolved"

#: Human-readable statement of what the 1.0 percent criterion is.
ACCEPTANCE_CRITERION_STATEMENT = (
    "no clause of the cited standard has been read by this project, so whether it "
    "prescribes a mass-recovery criterion, and what value, is not known here. 1.0 % is a "
    "policy of this project, adopted by no one, and it confers no finality."
)

#: Characteristic sizes, with the percentage passing at which each is read.
CHARACTERISTIC_TARGETS: tuple[tuple[str, float], ...] = (
    ("d10", 10.0),
    ("d30", 30.0),
    ("d60", 60.0),
)

_FIELD_MASS_UNIT = "mass_unit"
_FIELD_OPENING_UNIT = "opening_unit"
_FIELD_TOTAL_MASS = "total_dry_mass"
_FIELD_PAN_MASS = "pan_mass"
_FIELD_SIEVES = "sieves"
_FIELD_OPENING = "opening"
_FIELD_RETAINED = "retained_mass"
_FIELD_LABEL = "sieve"

_DEFAULT_OPENING_UNIT = "mm"

_MISSING = object()

#: Explanations carried in the result so that the curve is never read as more
#: than it is.
_CALCULATION_NOTES: tuple[str, ...] = (
    "percentages are of the recorded total dry mass placed on the top sieve",
    "the unrecovered mass is not assigned to any fraction; the two passing bounds "
    "bracket the truth and their difference is the unrecovered percentage",
    "characteristic sizes are bounds read from the two passing bounds, not "
    "independently measured particle sizes",
    "the coefficient indicators are computed on each passing bound, not as an interval",
)

CONTRACT = ProcedureContract(
    procedure_id=PROCEDURE_ID,
    procedure_version=PROCEDURE_VERSION,
    title="Particle size distribution (sieve analysis)",
    basis_type=BasisType.NORMATIVE,
    calculation_method=(
        "The recorded dry masses of a single-set sieve analysis are reduced to percentage "
        "retained, cumulative percentage retained and the two bounds on percentage passing, "
        "all on the recorded total dry specimen mass; characteristic sizes are read from each "
        "passing bound by linear interpolation in log10(opening) against percentage passing, "
        "without extrapolation."
    ),
    input_units={
        "mass_unit": f"unit selector - one of: {', '.join(units.SUPPORTED_MASS_UNITS)}",
        "opening_unit": (
            f"unit selector, default {_DEFAULT_OPENING_UNIT} - one of: "
            f"{', '.join(units.SUPPORTED_LENGTH_UNITS)}"
        ),
        "total_dry_mass": "<mass_unit>",
        "pan_mass": "<mass_unit>",
        "sieves[].opening": "<opening_unit>",
        "sieves[].retained_mass": "<mass_unit>",
    },
    output_units={
        "percent_retained": "%",
        "cumulative_percent_retained": "%",
        "percent_passing_lower_bound": "%",
        "percent_passing_upper_bound": "%",
        "unrecovered_percent": "%",
        "opening_mm": "mm",
        "characteristic_size_bounds_mm": "mm",
        "cu": "1",
        "cc": "1",
        "masses": "kg",
    },
    standards=("astm-d6913-17-2025",),
    literature=("das-principles-7e-ch2-gradation",),
    assumptions=(
        "The basis of every percentage is the dry mass placed on the top sieve, supplied "
        "by the user and recorded in the result.",
        "Every recorded mass belongs to the same specimen and was determined dry, or was "
        "corrected to a dry basis before it was recorded.",
        "The opening of each sieve is nominal and correct; the label is provenance only and "
        "never affects the arithmetic.",
        "The pan holds the material passing the finest recorded opening.",
        "The mass that was not recovered has an unknown size distribution, so the result "
        "reports the two extreme assignments rather than choosing one.",
        "Percentage passing varies linearly with log10(opening) between adjacent recorded "
        "sieves, which is the convention of the semi-log gradation plot.",
        "A recorded zero retained mass is a real reading, meaning that no particles in that "
        "interval were retained.",
        "The five verification prerequisites of engineering finality are recorded, not "
        "inferred; in this release none of them is satisfied.",
    ),
    limitations=(
        "Only the reduction of recorded masses is implemented. Sieve-set selection, specimen "
        "mass, sieving duration, agitation, overloading and balance accuracy are not "
        "implemented, performed or checked.",
        "Composite (split) sieving, washing and hydrometer analysis are excluded.",
        "No unmeasured mass is assigned to any fraction, so an incomplete recovery yields a "
        "bound pair rather than a single curve.",
        "No result of this release is final: a complete or acceptable recovery does not "
        "verify the standard, its procedural clauses, the reporting precision, the arithmetic "
        "or an engineering authorization, and each of the five is an outstanding prerequisite.",
        "No uncertainty is propagated beyond the separation between the two passing bounds.",
        "Percentages depend on the recorded total dry mass; a mis-recorded basis shifts every "
        "value in the same direction.",
        "The size bounds inherit the log-linear interpolation convention and are exact only "
        "at the recorded openings.",
        "The coefficients are indicators computed per curve, not interval bounds.",
        "No particle-size distribution is combined with Atterberg limits, and no soil "
        "classification is performed.",
    ),
    deviations=(
        "The standard's recording-precision selection is not implemented; percentages are "
        "reported to one decimal place as a policy of this project.",
        "The recovery criterion of 1.0 percent is this project's policy rather than a cited "
        "requirement, and it is recorded as unresolved.",
        "The conventional single-curve result is reported as one bound of a pair rather than "
        "as the result.",
        "Finality is withheld for every result rather than granted by a policy value or by a "
        "closed mass balance.",
    ),
    verification_status=VerificationStatus.BENCHMARK_VERIFIED,
    verification_evidence=(
        "tests/benchmark/test_particle_size_distribution_benchmarks.py",
        "docs/verification/particle_size_distribution.md",
    ),
    clause_review_status=ClauseReviewStatus.NOT_REVIEWED,
    human_review=None,
)


@dataclass(frozen=True)
class SieveRow:
    """One recorded sieve in the result curve."""

    position: int
    """1-based position in the canonical (descending opening) order."""

    sieve: str
    """The recorded label, or a generated one when none was supplied."""

    label_source: str
    """``"recorded"`` or ``"generated"``."""

    opening_mm: float
    """Nominal opening, in millimetres."""

    retained_mass_kg: float
    """Mass retained on this sieve, in kilograms."""

    percent_retained: float
    cumulative_percent_retained: float
    percent_passing_lower_bound: float
    percent_passing_upper_bound: float
    percent_passing_lower_bound_reported: float
    percent_passing_upper_bound_reported: float

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-serialisable representation.

        Returns:
            Mapping describing this row of the curve.
        """
        return {
            "position": self.position,
            "sieve": self.sieve,
            "label_source": self.label_source,
            "opening_mm": self.opening_mm,
            "retained_mass_kg": self.retained_mass_kg,
            "percent_retained": self.percent_retained,
            "cumulative_percent_retained": self.cumulative_percent_retained,
            "percent_passing_lower_bound": self.percent_passing_lower_bound,
            "percent_passing_lower_bound_reported": self.percent_passing_lower_bound_reported,
            "percent_passing_upper_bound": self.percent_passing_upper_bound,
            "percent_passing_upper_bound_reported": self.percent_passing_upper_bound_reported,
        }


@dataclass(frozen=True)
class MassBalance:
    """The four recorded masses, the derived ones, and the classification."""

    total_dry_mass_kg: float
    sieve_retained_total_kg: float
    pan_mass_kg: float
    recovered_mass_kg: float
    unrecovered_mass_kg: float
    recovery_percent: float
    unrecovered_percent: float
    pan_percent: float
    classification: str

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-serialisable representation.

        Returns:
            Mapping with every mass, percentage and the classification.
        """
        return {
            "total_dry_mass_kg": self.total_dry_mass_kg,
            "sieve_retained_total_kg": self.sieve_retained_total_kg,
            "pan_mass_kg": self.pan_mass_kg,
            "recovered_mass_kg": self.recovered_mass_kg,
            "unrecovered_mass_kg": self.unrecovered_mass_kg,
            "recovery_percent": self.recovery_percent,
            "unrecovered_percent": self.unrecovered_percent,
            "pan_percent": self.pan_percent,
            "classification": self.classification,
        }


@dataclass(frozen=True)
class AcceptanceCriterion:
    """The recovery criterion in force, with its provenance and adoption state."""

    percent: float
    """The criterion value, in percent of the basis."""

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-serialisable representation.

        Returns:
            Mapping with the value, its provenance, its status and its statement.
        """
        return {
            "percent": self.percent,
            "provenance": CRITERION_PROVENANCE_PROJECT_POLICY,
            "status": CRITERION_STATUS_UNRESOLVED,
            "adopted_by": None,
            "adopted_on": None,
            "statement": ACCEPTANCE_CRITERION_STATEMENT,
        }


@dataclass(frozen=True)
class EngineeringFinality:
    """Whether the determination may be presented as finalized, and why not."""

    state: str
    prerequisites: Mapping[str, bool]
    blockers: tuple[str, ...]

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-serialisable representation.

        Returns:
            Mapping with the state, scope, prerequisites and blockers.
        """
        return {
            "state": self.state,
            "scope": FINALITY_SCOPE,
            "prerequisites": dict(self.prerequisites),
            "blockers": list(self.blockers),
        }


@dataclass(frozen=True)
class CurveExtent:
    """The recorded extent of the curve."""

    sieve_count: int
    coarsest_opening_mm: float
    finest_opening_mm: float
    finest_passing_lower_bound: float
    finest_passing_upper_bound: float
    order_normalised: bool

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-serialisable representation.

        Returns:
            Mapping describing the extent of the recorded curve.
        """
        return {
            "sieve_count": self.sieve_count,
            "coarsest_opening_mm": self.coarsest_opening_mm,
            "finest_opening_mm": self.finest_opening_mm,
            "finest_passing_lower_bound": self.finest_passing_lower_bound,
            "finest_passing_upper_bound": self.finest_passing_upper_bound,
            "order_normalised": self.order_normalised,
        }


@dataclass(frozen=True)
class CharacteristicSizeBounds:
    """The two size bounds for each characteristic size, in millimetres."""

    d10_lower_bound: float | None
    d10_upper_bound: float | None
    d30_lower_bound: float | None
    d30_upper_bound: float | None
    d60_lower_bound: float | None
    d60_upper_bound: float | None

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-serialisable representation.

        Returns:
            Mapping with the interpolation convention and the three bound pairs.
        """
        return {
            "interpolation": "log_linear",
            "d10": {"lower_bound": self.d10_lower_bound, "upper_bound": self.d10_upper_bound},
            "d30": {"lower_bound": self.d30_lower_bound, "upper_bound": self.d30_upper_bound},
            "d60": {"lower_bound": self.d60_lower_bound, "upper_bound": self.d60_upper_bound},
        }


@dataclass(frozen=True)
class CoefficientIndicators:
    """``Cu`` and ``Cc`` computed on each passing bound, as indicators."""

    cu_from_upper_passing_bound: float | None
    cc_from_upper_passing_bound: float | None
    cu_from_lower_passing_bound: float | None
    cc_from_lower_passing_bound: float | None

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-serialisable representation.

        Each value is published with the rounded figure a report would show, so that
        the rounding is visible in the document rather than left to the reader. The
        rounded figure is never used in any later calculation.

        Returns:
            Mapping with one indicator pair per passing bound, rounded and unrounded.
        """
        return {
            "from_upper_passing_bound": _indicator_block(
                self.cu_from_upper_passing_bound, self.cc_from_upper_passing_bound
            ),
            "from_lower_passing_bound": _indicator_block(
                self.cu_from_lower_passing_bound, self.cc_from_lower_passing_bound
            ),
        }


@dataclass(frozen=True)
class ParticleSizeDistributionResult:
    """Outcome of a particle-size-distribution calculation."""

    mass_balance: MassBalance
    acceptance_criterion: AcceptanceCriterion
    engineering_finality: EngineeringFinality
    curve: tuple[SieveRow, ...]
    curve_extent: CurveExtent
    size_bounds: CharacteristicSizeBounds
    coefficient_indicators: CoefficientIndicators
    max_relative_difference_percent: float | None
    input_mass_unit: str
    input_opening_unit: str
    sample_id: str | None = None
    notes: str | None = None
    calculation_notes: tuple[str, ...] = field(default=_CALCULATION_NOTES)

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-serialisable representation.

        Returns:
            Mapping matching the result schema of the specification.
        """
        return {
            "sample_id": self.sample_id,
            "notes": self.notes,
            "input_units": {
                "mass_unit": self.input_mass_unit,
                "opening_unit": self.input_opening_unit,
            },
            "mass_balance": self.mass_balance.to_dict(),
            "acceptance_criterion": self.acceptance_criterion.to_dict(),
            "engineering_finality": self.engineering_finality.to_dict(),
            "curve": [row.to_dict() for row in self.curve],
            "curve_extent": self.curve_extent.to_dict(),
            "characteristic_size_bounds_mm": self.size_bounds.to_dict(),
            "coefficient_indicators": self.coefficient_indicators.to_dict(),
            "max_relative_difference_percent": self.max_relative_difference_percent,
            "reporting": {
                "percent_decimals": REPORTED_PERCENT_DECIMALS,
                "coefficient_decimals": REPORTED_COEFFICIENT_DECIMALS,
            },
            "calculation_notes": list(self.calculation_notes),
        }


@dataclass(frozen=True)
class CalculationOutcome:
    """A calculation attempt: either a result or the reasons there is none."""

    procedure_id: str
    procedure_version: str
    result: ParticleSizeDistributionResult | None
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


@dataclass(frozen=True)
class _SieveEntry:
    """One validated sieve entry, normalised to kilograms and millimetres."""

    input_index: int
    opening_mm: float
    retained_mass_kg: float
    label: str
    label_source: str


@dataclass(frozen=True)
class _SizeReading:
    """One characteristic size read from one passing curve."""

    value_mm: float | None
    reason: str | None
    """``None`` when a value was read, otherwise why it was not."""


def _reported_percent(value: float) -> float:
    """Round a percentage for reporting.

    Rounding can produce ``-0.0`` when a bound is a hair below zero because of
    floating-point accumulation. The reported value is normalised to ``0.0`` so that
    no reader sees a negative zero; the unreported value is left exactly as computed.

    Args:
        value: The computed percentage.

    Returns:
        The percentage rounded to :data:`REPORTED_PERCENT_DECIMALS` places.
    """
    rounded = round_half_up(value, REPORTED_PERCENT_DECIMALS)
    return 0.0 if rounded == 0.0 else rounded


def classify_mass_balance(unrecovered_mass_kg: float, total_mass_kg: float) -> str:
    """Classify a mass balance against the project's declared criterion.

    Args:
        unrecovered_mass_kg: Mass that was not recovered, in kilograms; never negative.
        total_mass_kg: The recorded basis, in kilograms; strictly positive.

    Returns:
        ``"complete"``, ``"within_declared_criterion"`` or ``"outside_declared_criterion"``.
    """
    if abs(unrecovered_mass_kg) <= COMPLETE_RECOVERY_RELATIVE_TOLERANCE * total_mass_kg:
        return CLASSIFICATION_COMPLETE
    unrecovered_percent = 100.0 * unrecovered_mass_kg / total_mass_kg
    if unrecovered_percent <= RECOVERY_CRITERION_PERCENT:
        return CLASSIFICATION_WITHIN
    return CLASSIFICATION_OUTSIDE


def derive_finality(
    classification: str,
    criterion_status: str,
    prerequisites: Mapping[str, bool],
) -> tuple[str, tuple[str, ...]]:
    """Derive the engineering-finality state and its blockers.

    The state is granted only when every verification prerequisite is recorded as
    satisfied, the mass balance is not outside the declared criterion, and either
    nothing is missing or the criterion in force has been adopted. Blockers are
    exactly the unsatisfied prerequisites followed by the applicable
    mass-balance blockers, in a fixed order.

    Args:
        classification: The mass-balance classification.
        criterion_status: ``"unresolved"`` or ``"adopted"``.
        prerequisites: One boolean per entry of :data:`FINALITY_PREREQUISITES`.

    Returns:
        A two-tuple of the state and the ordered blocker keys.
    """
    unmet = tuple(key for key in FINALITY_PREREQUISITES if not prerequisites[key])
    blockers = list(unmet)
    if classification == CLASSIFICATION_OUTSIDE:
        blockers.append(BLOCKER_OUTSIDE_CRITERION)
    if (
        criterion_status == CRITERION_STATUS_UNRESOLVED
        and classification != CLASSIFICATION_COMPLETE
    ):
        blockers.append(BLOCKER_CRITERION_UNRESOLVED)

    granted = (
        not unmet
        and classification != CLASSIFICATION_OUTSIDE
        and (
            classification == CLASSIFICATION_COMPLETE
            or criterion_status == CRITERION_STATUS_ADOPTED
        )
    )
    return (FINALITY_GRANTED if granted else FINALITY_WITHHELD), tuple(blockers)


def size_on_curve(target_percent: float, curve: Sequence[tuple[float, float]]) -> _SizeReading:
    """Read the diameter at which ``curve`` reaches ``target_percent``.

    The boundary rules are applied in order: a plateau of equal passing values is
    never resolved, a single recorded point is returned exactly, a target strictly
    between two adjacent points is interpolated linearly in ``log10(d)``, and
    anything outside the recorded range is left undetermined. Nothing is
    extrapolated.

    Args:
        target_percent: Percentage passing to read, for example ``10.0``.
        curve: ``(opening_mm, percent_passing)`` pairs ordered by descending opening.

    Returns:
        The reading, whose ``value_mm`` is ``None`` when the diameter is not
        determined and whose ``reason`` says why.
    """
    if len(curve) < 2:
        return _SizeReading(None, "too_few_points")

    matches = [
        opening
        for opening, passing in curve
        if abs(passing - target_percent) <= PERCENT_EQUALITY_TOLERANCE
    ]
    if len(matches) >= 2:
        return _SizeReading(None, "plateau")
    if len(matches) == 1:
        return _SizeReading(matches[0], "recorded_point")

    for (coarse, passing_coarse), (fine, passing_fine) in itertools.pairwise(curve):
        if passing_coarse > target_percent > passing_fine:
            fraction = (target_percent - passing_coarse) / (passing_fine - passing_coarse)
            interpolated = 10.0 ** (
                math.log10(coarse) + fraction * (math.log10(fine) - math.log10(coarse))
            )
            return _SizeReading(interpolated, None)
    return _SizeReading(None, "outside_range")


def curve_violations(
    cumulative_percent_retained: Sequence[float],
    lower: Sequence[float],
    upper: Sequence[float],
) -> tuple[tuple[str, str], ...]:
    """Find bound or monotonicity violations in a computed curve.

    This is a defensive check: with non-negative retained masses and a recovery
    that does not exceed the basis, the identities of the specification make both
    violations impossible. It is a separate function so that it can be exercised
    directly, rather than being an unreachable branch inside the calculation.

    Args:
        cumulative_percent_retained: Cumulative percentage retained, in curve order.
        lower: Lower percentage-passing bound, in curve order.
        upper: Upper percentage-passing bound, in curve order.

    Returns:
        ``(code, message)`` pairs; empty when the curve is sound.
    """
    violations: list[tuple[str, str]] = []
    for index in range(1, len(cumulative_percent_retained)):
        if cumulative_percent_retained[index] < cumulative_percent_retained[index - 1]:
            violations.append(
                (
                    "PSD_CURVE_NOT_MONOTONIC",
                    "cumulative percentage retained decreases between positions "
                    f"{index} and {index + 1}, so percentage passing would increase with "
                    "opening; the recorded masses are inconsistent",
                )
            )
            break
    for index, (low, high) in enumerate(zip(lower, upper, strict=True)):
        if (
            low < -PERCENT_EQUALITY_TOLERANCE
            or high > 100.0 + PERCENT_EQUALITY_TOLERANCE
            or low > high + PERCENT_EQUALITY_TOLERANCE
        ):
            violations.append(
                (
                    "PSD_PASSING_OUT_OF_BOUNDS",
                    f"position {index + 1}: lower bound {low!r} % and upper bound {high!r} % "
                    "are not a valid pair inside [0, 100]",
                )
            )
            break
    return tuple(violations)


def coefficient_indicators(
    d10: float | None, d30: float | None, d60: float | None
) -> tuple[float | None, float | None]:
    """Compute ``Cu`` and ``Cc`` on one passing curve.

    Args:
        d10: The diameter at 10 percent passing on this curve, in millimetres.
        d30: The diameter at 30 percent passing on this curve, in millimetres.
        d60: The diameter at 60 percent passing on this curve, in millimetres.

    Returns:
        ``(cu, cc)``; each is ``None`` when the sizes it needs are unavailable.
    """
    cu = None if d10 is None or d60 is None else d60 / d10
    cc = None if d10 is None or d30 is None or d60 is None else d30 * d30 / (d10 * d60)
    return cu, cc


def _indicator_block(cu: float | None, cc: float | None) -> dict[str, float | None]:
    """Publish one indicator pair with its rounded figures.

    Args:
        cu: The coefficient of uniformity on one curve, or ``None``.
        cc: The coefficient of curvature on one curve, or ``None``.

    Returns:
        Mapping with ``cu``, ``cc`` and their rounded counterparts.
    """

    def rounded(value: float | None) -> float | None:
        if value is None:
            return None
        return round_half_up(value, REPORTED_COEFFICIENT_DECIMALS)

    return {"cu": cu, "cc": cc, "cu_reported": rounded(cu), "cc_reported": rounded(cc)}


def relative_difference_percent(lower: float | None, upper: float | None) -> float | None:
    """Return the disagreement between two size bounds, as a percentage.

    Args:
        lower: The lower size bound, in millimetres, or ``None``.
        upper: The upper size bound, in millimetres, or ``None``.

    Returns:
        ``100 * |upper - lower| / lower``, or ``None`` when either bound is absent
        or the result is not a finite number.
    """
    if lower is None or upper is None:
        return None
    value = 100.0 * abs(upper - lower) / lower
    return value if math.isfinite(value) else None


def _read_mass_unit(document: Mapping[str, Any], diagnostics: list[Diagnostic]) -> str | None:
    """Read and validate the ``mass_unit`` selector.

    Args:
        document: The input document.
        diagnostics: Accumulator for findings.

    Returns:
        The unit string, or ``None`` when it could not be read.
    """
    return _read_unit(document, _FIELD_MASS_UNIT, diagnostics, kind="mass")


def _read_opening_unit(document: Mapping[str, Any], diagnostics: list[Diagnostic]) -> str | None:
    """Read and validate the ``opening_unit`` selector, defaulting to millimetres.

    Args:
        document: The input document.
        diagnostics: Accumulator for findings.

    Returns:
        The unit string, or ``None`` when it could not be read.
    """
    if _FIELD_OPENING_UNIT not in document:
        return _DEFAULT_OPENING_UNIT
    return _read_unit(document, _FIELD_OPENING_UNIT, diagnostics, kind="length")


def _read_unit(
    document: Mapping[str, Any],
    field_name: str,
    diagnostics: list[Diagnostic],
    *,
    kind: str,
) -> str | None:
    """Read and validate one unit selector.

    Args:
        document: The input document.
        field_name: Which selector to read.
        diagnostics: Accumulator for findings.
        kind: ``"mass"`` or ``"length"``; selects the parser and the diagnostic code.

    Returns:
        The unit string, or ``None`` when it could not be read.
    """
    if field_name not in document:
        diagnostics.append(
            Diagnostic(
                code="PSD_FIELD_MISSING",
                severity=Severity.ERROR,
                message="required unit selector is missing from the input document",
                field=field_name,
            )
        )
        return None

    raw = document[field_name]
    if not isinstance(raw, str):
        diagnostics.append(
            Diagnostic(
                code="PSD_FIELD_TYPE_INVALID",
                severity=Severity.ERROR,
                message=f"expected a unit string, received {type(raw).__name__}",
                field=field_name,
            )
        )
        return None

    invalid_code = "PSD_UNKNOWN_MASS_UNIT" if kind == "mass" else "PSD_UNKNOWN_OPENING_UNIT"
    try:
        if kind == "mass":
            units.parse_mass_unit(raw)
        else:
            units.parse_length_unit(raw)
    except units.UnitError as exc:
        diagnostics.append(
            Diagnostic(
                code=invalid_code,
                severity=Severity.ERROR,
                message=str(exc),
                field=field_name,
            )
        )
        return None
    return raw


def _read_number(
    document: Mapping[str, Any], field_name: str, diagnostics: list[Diagnostic]
) -> float | None:
    """Read one numeric field as a finite float.

    Args:
        document: The input document.
        field_name: Which field to read.
        diagnostics: Accumulator for findings.

    Returns:
        The value, or ``None`` when it could not be read.
    """
    if field_name not in document:
        diagnostics.append(
            Diagnostic(
                code="PSD_FIELD_MISSING",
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
                code="PSD_FIELD_TYPE_INVALID",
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
        # is refused rather than clamped: for this procedure it is not a usable
        # finite number.
        diagnostics.append(
            Diagnostic(
                code="PSD_VALUE_NOT_FINITE",
                severity=Severity.ERROR,
                message=(
                    "the value is outside the range of a double precision number (its "
                    "magnitude exceeds about 1.8e308) and cannot be used as a finite value"
                ),
                field=field_name,
            )
        )
        return None

    if not math.isfinite(number):
        diagnostics.append(
            Diagnostic(
                code="PSD_VALUE_NOT_FINITE",
                severity=Severity.ERROR,
                message=f"expected a finite number, received {number!r}",
                field=field_name,
            )
        )
        return None
    return number


def _entry_number(
    entry: Mapping[str, Any],
    key: str,
    field_path: str,
    diagnostics: list[Diagnostic],
) -> float | None:
    """Read one numeric field of a sieve entry.

    Args:
        entry: The sieve entry mapping.
        key: Which key to read.
        field_path: Dotted path used in diagnostics.
        diagnostics: Accumulator for findings.

    Returns:
        The value, or ``None`` when it could not be read.
    """
    raw = entry[key]
    if isinstance(raw, bool) or not isinstance(raw, (int, float)):
        diagnostics.append(
            Diagnostic(
                code="PSD_FIELD_TYPE_INVALID",
                severity=Severity.ERROR,
                message=f"expected a number, received {type(raw).__name__}",
                field=field_path,
            )
        )
        return None
    try:
        number = float(raw)
    except OverflowError:
        diagnostics.append(
            Diagnostic(
                code="PSD_VALUE_NOT_FINITE",
                severity=Severity.ERROR,
                message=(
                    "the value is outside the range of a double precision number (its "
                    "magnitude exceeds about 1.8e308) and cannot be used as a finite value"
                ),
                field=field_path,
            )
        )
        return None
    if not math.isfinite(number):
        diagnostics.append(
            Diagnostic(
                code="PSD_VALUE_NOT_FINITE",
                severity=Severity.ERROR,
                message=f"expected a finite number, received {number!r}",
                field=field_path,
            )
        )
        return None
    return number


def _read_sieves(
    document: Mapping[str, Any],
    opening_unit: str,
    mass_unit: str,
    diagnostics: list[Diagnostic],
) -> tuple[_SieveEntry, ...] | None:
    """Read, validate and normalise the recorded sieve entries.

    Args:
        document: The input document.
        opening_unit: Unit declared for every opening.
        mass_unit: Unit declared for every mass.
        diagnostics: Accumulator for findings.

    Returns:
        The entries in the supplied order, or ``None`` when any entry is unusable.
    """
    if _FIELD_SIEVES not in document:
        diagnostics.append(
            Diagnostic(
                code="PSD_FIELD_MISSING",
                severity=Severity.ERROR,
                message="required array of sieve entries is missing from the input document",
                field=_FIELD_SIEVES,
            )
        )
        return None

    raw_entries = document[_FIELD_SIEVES]
    if not isinstance(raw_entries, list):
        diagnostics.append(
            Diagnostic(
                code="PSD_FIELD_TYPE_INVALID",
                severity=Severity.ERROR,
                message=(
                    f"expected an array of sieve entries, received {type(raw_entries).__name__}"
                ),
                field=_FIELD_SIEVES,
            )
        )
        return None

    if not raw_entries:
        diagnostics.append(
            Diagnostic(
                code="PSD_NO_SIEVE_ENTRIES",
                severity=Severity.ERROR,
                message="at least one sieve entry is required; the pan is recorded separately",
                field=_FIELD_SIEVES,
            )
        )
        return None

    entries: list[_SieveEntry] = []
    found_error = False
    for index, raw_entry in enumerate(raw_entries):
        if not isinstance(raw_entry, Mapping):
            diagnostics.append(
                Diagnostic(
                    code="PSD_SIEVE_ENTRY_INVALID",
                    severity=Severity.ERROR,
                    message=f"expected an object, received {type(raw_entry).__name__}",
                    field=f"sieves[{index}]",
                )
            )
            found_error = True
            continue
        if _FIELD_OPENING not in raw_entry or _FIELD_RETAINED not in raw_entry:
            diagnostics.append(
                Diagnostic(
                    code="PSD_SIEVE_ENTRY_INVALID",
                    severity=Severity.ERROR,
                    message="a sieve entry requires both 'opening' and 'retained_mass'",
                    field=f"sieves[{index}]",
                )
            )
            found_error = True
            continue

        opening = _entry_number(raw_entry, _FIELD_OPENING, f"sieves[{index}].opening", diagnostics)
        retained = _entry_number(
            raw_entry, _FIELD_RETAINED, f"sieves[{index}].retained_mass", diagnostics
        )
        if opening is None or retained is None:
            found_error = True
            continue
        if opening <= 0.0:
            diagnostics.append(
                Diagnostic(
                    code="PSD_OPENING_NOT_POSITIVE",
                    severity=Severity.ERROR,
                    message=(
                        "a sieve opening must be greater than zero: the logarithm of a "
                        f"non-positive opening does not exist, received {opening!r} {opening_unit}"
                    ),
                    field=f"sieves[{index}].opening",
                )
            )
            found_error = True
            continue
        if retained < 0.0:
            diagnostics.append(
                Diagnostic(
                    code="PSD_NEGATIVE_MASS",
                    severity=Severity.ERROR,
                    message=(
                        f"a retained mass must not be negative, received {retained!r} {mass_unit}"
                    ),
                    field=f"sieves[{index}].retained_mass",
                )
            )
            found_error = True
            continue

        opening_mm = units.to_canonical_length(opening_unit, opening)
        duplicates = [
            other_index
            for other_index, other in enumerate(entries)
            if math.isclose(other.opening_mm, opening_mm, rel_tol=_OPENING_RELATIVE_TOLERANCE)
        ]
        if duplicates:
            diagnostics.append(
                Diagnostic(
                    code="PSD_DUPLICATE_OPENING",
                    severity=Severity.ERROR,
                    message=(
                        f"opening {opening!r} {opening_unit} is the same as the opening of "
                        f"sieves[{duplicates[0]}]; combine the retained masses at source, "
                        "because merging them is a laboratory decision"
                    ),
                    field=f"sieves[{index}].opening",
                )
            )
            found_error = True
            continue

        label = raw_entry.get(_FIELD_LABEL)
        if isinstance(label, str) and label.strip():
            label_text = label
            label_source = "recorded"
        else:
            label_text = f"{opening:g} {opening_unit}"
            label_source = "generated"

        entries.append(
            _SieveEntry(
                input_index=index,
                opening_mm=opening_mm,
                retained_mass_kg=units.to_canonical_mass(mass_unit, retained),
                label=label_text,
                label_source=label_source,
            )
        )

    if found_error:
        return None
    return tuple(entries)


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


#: Explanations of why a characteristic size was left undetermined.
_UNDETERMINED_REASONS: dict[str, str] = {
    "too_few_points": "fewer than two recorded points, so no diameter can be read",
    "plateau": (
        "the target falls on a plateau of equal passing values, so the diameter is not unique"
    ),
    "outside_range": (
        "the target lies outside the recorded range of percentage passing, and nothing is "
        "extrapolated"
    ),
}


def _undefined_curves(upper: float | None, lower: float | None, sizes: str) -> str:
    """Name the passing curves on which an indicator is undefined.

    Args:
        upper: The indicator computed on the upper passing bound, or ``None``.
        lower: The indicator computed on the lower passing bound, or ``None``.
        sizes: Description of the sizes the indicator needs.

    Returns:
        Text naming the affected curves and the missing sizes.
    """
    if upper is None and lower is None:
        return f"either passing bound ({sizes} undefined)"
    if upper is None:
        return f"the upper passing bound ({sizes} undefined)"
    return f"the lower passing bound ({sizes} undefined)"


def _has_plateau(values: Sequence[float]) -> bool:
    """Report whether two adjacent values are equal within the equality tolerance.

    Args:
        values: Percentages in curve order.

    Returns:
        ``True`` when a plateau exists.
    """
    return any(
        abs(later - earlier) <= PERCENT_EQUALITY_TOLERANCE
        for earlier, later in itertools.pairwise(values)
    )


def calculate(document: Mapping[str, Any]) -> CalculationOutcome:
    """Reduce one sieve analysis to a particle-size distribution.

    This function never raises for problems in user data: every such problem is
    reported as an ``ERROR`` diagnostic and no result is produced.

    Args:
        document: Input document containing ``mass_unit``, optional
            ``opening_unit``, ``total_dry_mass``, ``pan_mass`` and a non-empty
            ``sieves`` array of ``{sieve?, opening, retained_mass}`` objects.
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

    def step(label: str, expression: str, value: float, unit: str) -> None:
        steps.append(
            TraceStep(
                step=len(steps) + 1,
                label=label,
                expression=expression,
                value=value,
                unit=unit,
            )
        )

    mass_unit = _read_mass_unit(document, diagnostics)
    opening_unit = _read_opening_unit(document, diagnostics)
    total_dry_mass = _read_number(document, _FIELD_TOTAL_MASS, diagnostics)
    pan_mass = _read_number(document, _FIELD_PAN_MASS, diagnostics)

    entries: tuple[_SieveEntry, ...] | None = None
    if mass_unit is not None and opening_unit is not None:
        entries = _read_sieves(document, opening_unit, mass_unit, diagnostics)

    if has_errors(tuple(diagnostics)):
        return refuse()

    # Every branch above records an error when it yields None.
    assert mass_unit is not None
    assert opening_unit is not None
    assert total_dry_mass is not None
    assert pan_mass is not None
    assert entries is not None

    total_kg = units.to_canonical_mass(mass_unit, total_dry_mass)
    pan_kg = units.to_canonical_mass(mass_unit, pan_mass)

    if total_kg <= 0.0:
        diagnostics.append(
            Diagnostic(
                code="PSD_TOTAL_MASS_NOT_POSITIVE",
                severity=Severity.ERROR,
                message=(
                    "the total dry mass must be greater than zero because it is the basis of "
                    f"every percentage, received {total_kg!r} kg"
                ),
                field=_FIELD_TOTAL_MASS,
            )
        )
    if pan_kg < 0.0:
        diagnostics.append(
            Diagnostic(
                code="PSD_NEGATIVE_MASS",
                severity=Severity.ERROR,
                message=f"the pan mass must not be negative, received {pan_kg!r} kg",
                field=_FIELD_PAN_MASS,
            )
        )
    for entry in entries:
        if entry.retained_mass_kg > total_kg:
            diagnostics.append(
                Diagnostic(
                    code="PSD_COMPONENT_MASS_EXCEEDS_TOTAL",
                    severity=Severity.ERROR,
                    message=(
                        f"the mass retained on sieves[{entry.input_index}] "
                        f"({entry.retained_mass_kg!r} kg) exceeds the recorded total dry mass "
                        f"({total_kg!r} kg)"
                    ),
                    field=f"sieves[{entry.input_index}].retained_mass",
                )
            )
    if pan_kg > total_kg:
        diagnostics.append(
            Diagnostic(
                code="PSD_COMPONENT_MASS_EXCEEDS_TOTAL",
                severity=Severity.ERROR,
                message=(
                    f"the pan mass ({pan_kg!r} kg) exceeds the recorded total dry mass "
                    f"({total_kg!r} kg)"
                ),
                field=_FIELD_PAN_MASS,
            )
        )

    if has_errors(tuple(diagnostics)):
        return refuse()

    ordered = sorted(entries, key=lambda item: item.opening_mm, reverse=True)
    order_normalised = [entry.opening_mm for entry in entries] != [
        entry.opening_mm for entry in ordered
    ]

    retained_total_kg = 0.0
    for entry in ordered:
        retained_total_kg += entry.retained_mass_kg

    recovered_kg = retained_total_kg + pan_kg
    raw_unrecovered_kg = total_kg - recovered_kg
    if abs(raw_unrecovered_kg) <= COMPLETE_RECOVERY_RELATIVE_TOLERANCE * total_kg:
        # A recorded set whose sum equals the basis to floating-point resolution
        # is a complete recovery; the residual is numerical noise, not mass.
        unrecovered_kg = 0.0
    else:
        unrecovered_kg = raw_unrecovered_kg

    if unrecovered_kg < 0.0:
        diagnostics.append(
            Diagnostic(
                code="PSD_RECOVERED_MASS_EXCEEDS_TOTAL",
                severity=Severity.ERROR,
                message=(
                    "the recovered mass exceeds the recorded total dry mass, so the basis is "
                    f"contradicted and the passing bounds would invert: recovered "
                    f"{recovered_kg!r} kg against {total_kg!r} kg"
                ),
                field=_FIELD_TOTAL_MASS,
            )
        )
        return refuse()

    unrecovered_percent = 100.0 * unrecovered_kg / total_kg
    pan_percent = 100.0 * pan_kg / total_kg
    recovery_percent = 100.0 * recovered_kg / total_kg

    step(
        _FIELD_TOTAL_MASS,
        "recorded total dry mass, converted to kg",
        total_kg,
        units.CANONICAL_MASS_UNIT,
    )
    step(
        "sieve_retained_total",
        "sum of the recorded retained masses",
        retained_total_kg,
        units.CANONICAL_MASS_UNIT,
    )
    step(
        _FIELD_PAN_MASS,
        "recorded pan mass, converted to kg",
        pan_kg,
        units.CANONICAL_MASS_UNIT,
    )

    rows: list[SieveRow] = []
    cumulative_percent_retained = 0.0
    lower_bounds: list[float] = []
    upper_bounds: list[float] = []
    cumulative_values: list[float] = []

    for position, entry in enumerate(ordered, start=1):
        percent_retained = 100.0 * entry.retained_mass_kg / total_kg
        cumulative_percent_retained += percent_retained
        lower = 100.0 - cumulative_percent_retained - unrecovered_percent
        upper = 100.0 - cumulative_percent_retained

        cumulative_values.append(cumulative_percent_retained)
        lower_bounds.append(lower)
        upper_bounds.append(upper)

        step(
            f"sieve_{position}_percent_retained",
            f"100 * retained_mass / {_FIELD_TOTAL_MASS}",
            percent_retained,
            "%",
        )
        step(
            f"sieve_{position}_cumulative_percent_retained",
            "sum of percent_retained down to this sieve",
            cumulative_percent_retained,
            "%",
        )
        step(
            f"sieve_{position}_percent_passing_lower_bound",
            "(total_dry_mass - cumulative_retained - unrecovered_mass) / total_dry_mass x 100",
            lower,
            "%",
        )
        step(
            f"sieve_{position}_percent_passing_upper_bound",
            "100 - cumulative_percent_retained",
            upper,
            "%",
        )

        rows.append(
            SieveRow(
                position=position,
                sieve=entry.label,
                label_source=entry.label_source,
                opening_mm=entry.opening_mm,
                retained_mass_kg=entry.retained_mass_kg,
                percent_retained=percent_retained,
                cumulative_percent_retained=cumulative_percent_retained,
                percent_passing_lower_bound=lower,
                percent_passing_upper_bound=upper,
                percent_passing_lower_bound_reported=_reported_percent(lower),
                percent_passing_upper_bound_reported=_reported_percent(upper),
            )
        )

    violations = curve_violations(cumulative_values, lower_bounds, upper_bounds)
    for code, message in violations:
        diagnostics.append(Diagnostic(code=code, severity=Severity.ERROR, message=message))
    if violations:
        return refuse()

    step(
        "recovered_mass",
        "sieve_retained_total + pan_mass",
        recovered_kg,
        units.CANONICAL_MASS_UNIT,
    )
    step(
        "unrecovered_mass",
        f"{_FIELD_TOTAL_MASS} - recovered_mass",
        unrecovered_kg,
        units.CANONICAL_MASS_UNIT,
    )
    step("recovery_percent", "100 * recovered_mass / total_dry_mass", recovery_percent, "%")
    step("unrecovered_percent", "100 * unrecovered_mass / total_dry_mass", unrecovered_percent, "%")
    step("pan_percent", "100 * pan_mass / total_dry_mass", pan_percent, "%")

    if order_normalised:
        diagnostics.append(
            Diagnostic(
                code="PSD_SIEVE_ORDER_NORMALISED",
                severity=Severity.NOTE,
                message=(
                    "the supplied sieve order was not descending by opening; the curve is "
                    "reported in descending opening and the recorded order is echoed unchanged"
                ),
                field=_FIELD_SIEVES,
            )
        )
    if len(ordered) < SPARSE_CURVE_MIN_OPENINGS:
        diagnostics.append(
            Diagnostic(
                code="PSD_SPARSE_CURVE",
                severity=Severity.WARNING,
                message=(
                    f"only {len(ordered)} distinct openings were recorded; fewer than "
                    f"{SPARSE_CURVE_MIN_OPENINGS} makes the curve sparse and the interpolated "
                    "sizes coarse"
                ),
                field=_FIELD_SIEVES,
            )
        )
    for entry in ordered:
        if not OPENING_SCOPE_MIN_MM <= entry.opening_mm <= OPENING_SCOPE_MAX_MM:
            diagnostics.append(
                Diagnostic(
                    code="PSD_OPENING_OUTSIDE_STANDARD_SCOPE",
                    severity=Severity.WARNING,
                    message=(
                        f"opening {entry.opening_mm!r} mm lies outside the "
                        f"{OPENING_SCOPE_MIN_MM:g} to {OPENING_SCOPE_MAX_MM:g} mm interval "
                        "covered by the cited standard's published scope; it is reported, "
                        "not refused"
                    ),
                    field=f"sieves[{entry.input_index}].opening",
                )
            )
    if not math.isclose(
        ordered[-1].opening_mm,
        FINEST_STANDARD_OPENING_MM,
        rel_tol=_OPENING_RELATIVE_TOLERANCE,
    ):
        diagnostics.append(
            Diagnostic(
                code="PSD_FINEST_SIEVE_NOT_NO_200",
                severity=Severity.NOTE,
                message=(
                    f"the finest recorded opening is {ordered[-1].opening_mm!r} mm rather than "
                    f"{FINEST_STANDARD_OPENING_MM:g} mm; the curve ends where the data end and "
                    "nothing is extrapolated below it"
                ),
                field=_FIELD_SIEVES,
            )
        )
    for entry in ordered:
        if entry.retained_mass_kg == 0.0:
            diagnostics.append(
                Diagnostic(
                    code="PSD_ZERO_RETAINED_MASS",
                    severity=Severity.NOTE,
                    message=(
                        f"no mass was retained on the sieve at {entry.opening_mm!r} mm; that is "
                        "a legitimate reading and it creates a plateau in the curve"
                    ),
                    field=f"sieves[{entry.input_index}].retained_mass",
                )
            )
    if _has_plateau(upper_bounds) or _has_plateau(lower_bounds):
        diagnostics.append(
            Diagnostic(
                code="PSD_CURVE_PLATEAU",
                severity=Severity.NOTE,
                message=(
                    "two adjacent openings report the same percentage passing, so the diameter "
                    "at that percentage is not unique and is not resolved"
                ),
            )
        )

    upper_curve = tuple((row.opening_mm, row.percent_passing_upper_bound) for row in rows)
    lower_curve = tuple((row.opening_mm, row.percent_passing_lower_bound) for row in rows)

    sizes_from_upper: dict[str, float | None] = {}
    sizes_from_lower: dict[str, float | None] = {}
    for name, target in CHARACTERISTIC_TARGETS:
        reading_from_upper = size_on_curve(target, upper_curve)
        reading_from_lower = size_on_curve(target, lower_curve)
        sizes_from_upper[name] = reading_from_upper.value_mm
        sizes_from_lower[name] = reading_from_lower.value_mm

        missing_ends = [
            end
            for end, reading in (
                ("lower_bound", reading_from_upper),
                ("upper_bound", reading_from_lower),
            )
            if reading.value_mm is None
        ]
        if missing_ends:
            field = f"characteristic_size_bounds_mm.{name}"
            if len(missing_ends) == 1:
                field = f"{field}.{missing_ends[0]}"
            diagnostics.append(
                Diagnostic(
                    code=f"PSD_{name.upper()}_NOT_DETERMINABLE",
                    severity=Severity.WARNING,
                    message=(
                        f"{name.upper()} is not determined on the "
                        + " and the ".join(missing_ends)
                        + ": "
                        + "; ".join(
                            _UNDETERMINED_REASONS[reading.reason or "outside_range"]
                            for reading in (reading_from_upper, reading_from_lower)
                            if reading.value_mm is None
                        )
                    ),
                    field=field,
                )
            )

    cu_from_upper, cc_from_upper = coefficient_indicators(
        sizes_from_upper["d10"], sizes_from_upper["d30"], sizes_from_upper["d60"]
    )
    cu_from_lower, cc_from_lower = coefficient_indicators(
        sizes_from_lower["d10"], sizes_from_lower["d30"], sizes_from_lower["d60"]
    )

    if cu_from_upper is None or cu_from_lower is None:
        diagnostics.append(
            Diagnostic(
                code="PSD_CU_NOT_DETERMINABLE",
                severity=Severity.WARNING,
                message=(
                    "Cu is not determined on "
                    + _undefined_curves(cu_from_upper, cu_from_lower, "D10 or D60")
                    + ", so the indicator is null there"
                ),
                field="coefficient_indicators",
            )
        )
    if cc_from_upper is None or cc_from_lower is None:
        diagnostics.append(
            Diagnostic(
                code="PSD_CC_NOT_DETERMINABLE",
                severity=Severity.WARNING,
                message=(
                    "Cc is not determined on "
                    + _undefined_curves(cc_from_upper, cc_from_lower, "D10, D30 or D60")
                    + ", so the indicator is null there"
                ),
                field="coefficient_indicators",
            )
        )

    differences = [
        value
        for value in (
            relative_difference_percent(sizes_from_upper[name], sizes_from_lower[name])
            for name, _target in CHARACTERISTIC_TARGETS
        )
        if value is not None
    ]
    max_relative_difference = max(differences) if differences else None
    if (
        max_relative_difference is not None
        and max_relative_difference > GRADATION_SENSITIVITY_WARNING_PERCENT
    ):
        diagnostics.append(
            Diagnostic(
                code="PSD_GRADATION_SENSITIVE_TO_MASS_LOSS",
                severity=Severity.WARNING,
                message=(
                    f"the two size bounds disagree by {max_relative_difference:.2f} %, above "
                    f"the {GRADATION_SENSITIVITY_WARNING_PERCENT:g} % reporting threshold; the "
                    "gradation is sensitive to the mass that was not recovered"
                ),
                field="max_relative_difference_percent",
            )
        )

    # The trace lists the derived sizes after the summary figure, as the
    # specification orders it.
    if max_relative_difference is not None:
        step(
            "max_relative_difference_percent",
            "largest relative difference between the two size bounds",
            max_relative_difference,
            "%",
        )
    for name, target in CHARACTERISTIC_TARGETS:
        lower_bound = sizes_from_upper[name]
        upper_bound = sizes_from_lower[name]
        if lower_bound is not None:
            step(
                f"{name}_lower_bound",
                "linear interpolation in log10(opening) on the upper passing bound "
                f"at {target:g} %",
                lower_bound,
                units.CANONICAL_LENGTH_UNIT,
            )
        if upper_bound is not None:
            step(
                f"{name}_upper_bound",
                "linear interpolation in log10(opening) on the lower passing bound "
                f"at {target:g} %",
                upper_bound,
                units.CANONICAL_LENGTH_UNIT,
            )
    if cu_from_upper is not None:
        step(
            "cu_from_upper_passing_bound",
            "d60 / d10 on the upper passing bound",
            cu_from_upper,
            "1",
        )
    if cu_from_lower is not None:
        step(
            "cu_from_lower_passing_bound",
            "d60 / d10 on the lower passing bound",
            cu_from_lower,
            "1",
        )
    if cc_from_upper is not None:
        step(
            "cc_from_upper_passing_bound",
            "d30^2 / (d10 * d60) on the upper passing bound",
            cc_from_upper,
            "1",
        )
    if cc_from_lower is not None:
        step(
            "cc_from_lower_passing_bound",
            "d30^2 / (d10 * d60) on the lower passing bound",
            cc_from_lower,
            "1",
        )

    classification = classify_mass_balance(unrecovered_kg, total_kg)
    if classification == CLASSIFICATION_COMPLETE:
        diagnostics.append(
            Diagnostic(
                code="PSD_MASS_BALANCE_COMPLETE",
                severity=Severity.NOTE,
                message=(
                    "the recovered mass equals the recorded total dry mass within floating "
                    "point resolution, so the two passing bounds coincide"
                ),
                field="mass_balance.classification",
            )
        )
    elif classification == CLASSIFICATION_OUTSIDE:
        diagnostics.append(
            Diagnostic(
                code="PSD_OUTSIDE_DECLARED_CRITERION",
                severity=Severity.WARNING,
                message=(
                    f"{unrecovered_percent:.2f} % of the recorded total dry mass was not "
                    f"recovered, above the {RECOVERY_CRITERION_PERCENT:g} % criterion this "
                    "project applies to its own reporting; the result is produced with both "
                    "bounds"
                ),
                field="mass_balance.classification",
            )
        )

    prerequisites = {key: False for key in FINALITY_PREREQUISITES}
    finality_state, blockers = derive_finality(
        classification, CRITERION_STATUS_UNRESOLVED, prerequisites
    )
    if finality_state == FINALITY_WITHHELD:
        diagnostics.append(
            Diagnostic(
                code="PSD_FINALITY_WITHHELD",
                severity=Severity.NOTE,
                message=(
                    "engineering finality is withheld; outstanding: "
                    + ", ".join(blockers)
                    + ". The calculation is complete and is reported in full"
                ),
                field="engineering_finality.state",
            )
        )

    diagnostics.append(
        Diagnostic(
            code="PSD_STANDARD_CLAUSES_NOT_REVIEWED",
            severity=Severity.NOTE,
            message=(
                "the procedural requirements of the cited standard have not been reviewed or "
                "implemented; only the reduction of recorded masses is performed"
            ),
        )
    )

    result = ParticleSizeDistributionResult(
        mass_balance=MassBalance(
            total_dry_mass_kg=total_kg,
            sieve_retained_total_kg=retained_total_kg,
            pan_mass_kg=pan_kg,
            recovered_mass_kg=recovered_kg,
            unrecovered_mass_kg=unrecovered_kg,
            recovery_percent=recovery_percent,
            unrecovered_percent=unrecovered_percent,
            pan_percent=pan_percent,
            classification=classification,
        ),
        acceptance_criterion=AcceptanceCriterion(percent=RECOVERY_CRITERION_PERCENT),
        engineering_finality=EngineeringFinality(
            state=finality_state,
            prerequisites=prerequisites,
            blockers=blockers,
        ),
        curve=tuple(rows),
        curve_extent=CurveExtent(
            sieve_count=len(rows),
            coarsest_opening_mm=rows[0].opening_mm,
            finest_opening_mm=rows[-1].opening_mm,
            finest_passing_lower_bound=rows[-1].percent_passing_lower_bound,
            finest_passing_upper_bound=rows[-1].percent_passing_upper_bound,
            order_normalised=order_normalised,
        ),
        size_bounds=CharacteristicSizeBounds(
            d10_lower_bound=sizes_from_upper["d10"],
            d10_upper_bound=sizes_from_lower["d10"],
            d30_lower_bound=sizes_from_upper["d30"],
            d30_upper_bound=sizes_from_lower["d30"],
            d60_lower_bound=sizes_from_upper["d60"],
            d60_upper_bound=sizes_from_lower["d60"],
        ),
        coefficient_indicators=CoefficientIndicators(
            cu_from_upper_passing_bound=cu_from_upper,
            cc_from_upper_passing_bound=cc_from_upper,
            cu_from_lower_passing_bound=cu_from_lower,
            cc_from_lower_passing_bound=cc_from_lower,
        ),
        max_relative_difference_percent=max_relative_difference,
        input_mass_unit=mass_unit,
        input_opening_unit=opening_unit,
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
