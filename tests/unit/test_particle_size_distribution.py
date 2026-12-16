"""Unit tests for the sieve-based particle size distribution procedure."""

from __future__ import annotations

import itertools
import json
import math
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest

from stratalab.cli import EXIT_OK, EXIT_REJECTED, main
from stratalab.procedures import registered_procedures
from stratalab.procedures.particle_size_distribution import (
    _UNDETERMINED_REASONS,
    ACCEPTANCE_CRITERION_STATEMENT,
    BLOCKER_CRITERION_UNRESOLVED,
    BLOCKER_OUTSIDE_CRITERION,
    CLASSIFICATION_COMPLETE,
    CLASSIFICATION_OUTSIDE,
    CLASSIFICATION_WITHIN,
    COMPLETE_RECOVERY_RELATIVE_TOLERANCE,
    FINALITY_GRANTED,
    FINALITY_PREREQUISITES,
    FINALITY_WITHHELD,
    PERCENT_EQUALITY_TOLERANCE,
    PROCEDURE_ID,
    RECOVERY_CRITERION_PERCENT,
    REPORTED_COEFFICIENT_DECIMALS,
    REPORTED_PERCENT_DECIMALS,
    AcceptanceCriterion,
    ParticleSizeDistributionResult,
    _undefined_curves,
    calculate,
    classify_mass_balance,
    coefficient_indicators,
    curve_violations,
    derive_finality,
    relative_difference_percent,
    size_on_curve,
)

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"
SRC = Path(__file__).resolve().parents[2] / "src"

OPENINGS = [19.0, 9.5, 4.75, 2.36, 1.18, 0.6, 0.425, 0.3, 0.15, 0.075]
E1_RETAINED = [0.0, 60.0, 130.0, 240.0, 160.0, 130.0, 60.0, 50.0, 40.0, 30.0]


def _load(name: str) -> dict[str, Any]:
    """Load a JSON fixture by file name."""
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


def _document(
    retained: list[float],
    pan: float = 100.0,
    *,
    total: float = 1000.0,
    openings: list[float] | None = None,
    mass_unit: str = "g",
    opening_unit: str = "mm",
) -> dict[str, Any]:
    """Build a small, valid input document."""
    used_openings = OPENINGS if openings is None else openings
    return {
        "mass_unit": mass_unit,
        "opening_unit": opening_unit,
        "total_dry_mass": total,
        "pan_mass": pan,
        "sieves": [
            {"opening": opening, "retained_mass": mass}
            for opening, mass in zip(used_openings, retained, strict=True)
        ],
    }


def _codes(outcome: Any) -> list[str]:
    """Return the diagnostic codes of an outcome."""
    return [diagnostic.code for diagnostic in outcome.diagnostics]


def _only(outcome: Any) -> ParticleSizeDistributionResult:
    """Assert the outcome produced a result and return it."""
    assert outcome.ok, _codes(outcome)
    assert outcome.result is not None
    return outcome.result


class TestRegistration:
    """The procedure is registered and fully described."""

    def test_registered_under_its_identifier(self) -> None:
        assert PROCEDURE_ID in registered_procedures()

    def test_contract_metadata_is_honest(self) -> None:
        contract, _calculate = registered_procedures()[PROCEDURE_ID]
        assert contract.procedure_version == "1.0.0"
        assert contract.standards == ("astm-d6913-17-2025",)
        assert contract.literature == ("das-principles-7e-ch2-gradation",)
        assert contract.clause_review_status.value == "not_reviewed"
        assert contract.verification_status.value == "BENCHMARK_VERIFIED"
        assert contract.human_review is None

    def test_cli_lists_the_procedure(self, capsys: pytest.CaptureFixture[str]) -> None:
        assert main(["procedures"]) == EXIT_OK
        assert PROCEDURE_ID in capsys.readouterr().out


class TestInputValidation:
    """Every malformed input is reported, never raised, and never yields a result."""

    def test_non_mapping_document_raises_type_error(self) -> None:
        with pytest.raises(TypeError):
            calculate([])  # type: ignore[arg-type]

    def test_missing_mass_unit(self) -> None:
        document = _load("psd_e1_complete.json")
        del document["mass_unit"]
        outcome = calculate(document)
        assert not outcome.ok
        assert _codes(outcome) == ["PSD_FIELD_MISSING"]

    def test_mass_unit_wrong_type(self) -> None:
        document = _load("psd_e1_complete.json")
        document["mass_unit"] = 3
        outcome = calculate(document)
        assert not outcome.ok
        assert _codes(outcome) == ["PSD_FIELD_TYPE_INVALID"]

    def test_unknown_mass_unit(self) -> None:
        document = _load("psd_e1_complete.json")
        document["mass_unit"] = "furlong"
        outcome = calculate(document)
        assert not outcome.ok
        assert _codes(outcome) == ["PSD_UNKNOWN_MASS_UNIT"]

    def test_mass_unit_of_the_wrong_dimension(self) -> None:
        document = _load("psd_e1_complete.json")
        document["mass_unit"] = "mm"
        outcome = calculate(document)
        assert _codes(outcome) == ["PSD_UNKNOWN_MASS_UNIT"]

    def test_opening_unit_defaults_to_millimetres(self) -> None:
        document = _load("psd_e1_complete.json")
        del document["opening_unit"]
        result = _only(calculate(document))
        assert result.input_opening_unit == "mm"
        assert result.curve[0].opening_mm == 19.0

    def test_opening_unit_wrong_type(self) -> None:
        document = _load("psd_e1_complete.json")
        document["opening_unit"] = None
        outcome = calculate(document)
        assert _codes(outcome) == ["PSD_FIELD_TYPE_INVALID"]

    def test_unknown_opening_unit(self) -> None:
        document = _load("psd_e1_complete.json")
        document["opening_unit"] = "g"
        outcome = calculate(document)
        assert _codes(outcome) == ["PSD_UNKNOWN_OPENING_UNIT"]

    @pytest.mark.parametrize("field", ["total_dry_mass", "pan_mass"])
    def test_missing_mass_fields(self, field: str) -> None:
        document = _load("psd_e1_complete.json")
        del document[field]
        outcome = calculate(document)
        assert not outcome.ok
        assert _codes(outcome) == ["PSD_FIELD_MISSING"]
        assert outcome.diagnostics[0].field == field

    @pytest.mark.parametrize("value", ["1000", True, None, [1.0]])
    def test_non_numeric_mass_fields(self, value: Any) -> None:
        document = _load("psd_e1_complete.json")
        document["pan_mass"] = value
        outcome = calculate(document)
        assert _codes(outcome) == ["PSD_FIELD_TYPE_INVALID"]

    @pytest.mark.parametrize("value", [float("nan"), float("inf"), float("-inf")])
    def test_non_finite_mass_fields(self, value: float) -> None:
        document = _load("psd_e1_complete.json")
        document["total_dry_mass"] = value
        outcome = calculate(document)
        assert _codes(outcome) == ["PSD_VALUE_NOT_FINITE"]

    def test_unrepresentable_integer_is_refused(self) -> None:
        document = _load("psd_e1_complete.json")
        document["total_dry_mass"] = 10**400
        outcome = calculate(document)
        assert _codes(outcome) == ["PSD_VALUE_NOT_FINITE"]
        assert "1.8e308" in outcome.diagnostics[0].message

    def test_missing_sieves(self) -> None:
        document = _load("psd_e1_complete.json")
        del document["sieves"]
        outcome = calculate(document)
        assert _codes(outcome) == ["PSD_FIELD_MISSING"]

    def test_sieves_wrong_type(self) -> None:
        document = _load("psd_e1_complete.json")
        document["sieves"] = {"opening": 1.0}
        outcome = calculate(document)
        assert _codes(outcome) == ["PSD_FIELD_TYPE_INVALID"]

    def test_empty_sieve_list(self) -> None:
        document = _load("psd_e1_complete.json")
        document["sieves"] = []
        outcome = calculate(document)
        assert _codes(outcome) == ["PSD_NO_SIEVE_ENTRIES"]

    def test_sieve_entry_not_an_object(self) -> None:
        document = _load("psd_e1_complete.json")
        document["sieves"][3] = 2.36
        outcome = calculate(document)
        assert _codes(outcome) == ["PSD_SIEVE_ENTRY_INVALID"]
        assert outcome.diagnostics[0].field == "sieves[3]"

    @pytest.mark.parametrize("missing", ["opening", "retained_mass"])
    def test_sieve_entry_lacks_a_required_key(self, missing: str) -> None:
        document = _load("psd_e1_complete.json")
        del document["sieves"][2][missing]
        outcome = calculate(document)
        assert _codes(outcome) == ["PSD_SIEVE_ENTRY_INVALID"]

    @pytest.mark.parametrize("key", ["opening", "retained_mass"])
    def test_sieve_entry_value_wrong_type(self, key: str) -> None:
        document = _load("psd_e1_complete.json")
        document["sieves"][1][key] = "60"
        outcome = calculate(document)
        assert _codes(outcome) == ["PSD_FIELD_TYPE_INVALID"]
        assert outcome.diagnostics[0].field == f"sieves[1].{key}"

    @pytest.mark.parametrize("key", ["opening", "retained_mass"])
    def test_sieve_entry_value_not_finite(self, key: str) -> None:
        document = _load("psd_e1_complete.json")
        document["sieves"][1][key] = float("nan")
        outcome = calculate(document)
        assert _codes(outcome) == ["PSD_VALUE_NOT_FINITE"]

    @pytest.mark.parametrize("key", ["opening", "retained_mass"])
    def test_sieve_entry_value_unrepresentable(self, key: str) -> None:
        document = _load("psd_e1_complete.json")
        document["sieves"][1][key] = 10**400
        outcome = calculate(document)
        assert _codes(outcome) == ["PSD_VALUE_NOT_FINITE"]

    @pytest.mark.parametrize("opening", [0.0, -4.75])
    def test_opening_must_be_positive(self, opening: float) -> None:
        document = _load("psd_e1_complete.json")
        document["sieves"][0]["opening"] = opening
        outcome = calculate(document)
        assert _codes(outcome) == ["PSD_OPENING_NOT_POSITIVE"]

    def test_negative_retained_mass(self) -> None:
        document = _load("psd_e1_complete.json")
        document["sieves"][2]["retained_mass"] = -1.0
        outcome = calculate(document)
        assert _codes(outcome) == ["PSD_NEGATIVE_MASS"]
        assert outcome.diagnostics[0].field == "sieves[2].retained_mass"

    def test_duplicate_openings_are_refused(self) -> None:
        document = _load("psd_e1_complete.json")
        document["sieves"][3]["opening"] = 4.75
        outcome = calculate(document)
        assert _codes(outcome) == ["PSD_DUPLICATE_OPENING"]
        assert "sieves[2]" in outcome.diagnostics[0].message

    def test_openings_are_converted_from_micrometres(self) -> None:
        document = _load("psd_e1_complete.json")
        document["sieves"].append({"opening": 75000.0, "retained_mass": 0.0})
        document["opening_unit"] = "um"
        result = _only(calculate(document))
        # 75000 um is 75 mm and 19000 um is 19 mm: every opening is converted and the
        # curve is reported in descending millimetres.
        assert result.input_opening_unit == "um"
        assert [row.opening_mm for row in result.curve][:2] == [75.0, pytest.approx(0.019)]
        assert result.curve[-1].opening_mm == pytest.approx(0.075 / 1000.0)
        assert "PSD_SIEVE_ORDER_NORMALISED" in _codes(calculate(document))

    @pytest.mark.parametrize("total", [0.0, -1000.0])
    def test_total_mass_must_be_positive(self, total: float) -> None:
        document = _load("psd_e1_complete.json")
        document["total_dry_mass"] = total
        outcome = calculate(document)
        assert not outcome.ok
        assert "PSD_TOTAL_MASS_NOT_POSITIVE" in _codes(outcome)
        # A non-positive basis also makes every recorded fraction exceed it.
        assert "PSD_COMPONENT_MASS_EXCEEDS_TOTAL" in _codes(outcome)

    def test_negative_pan_mass(self) -> None:
        document = _load("psd_e1_complete.json")
        document["pan_mass"] = -1.0
        outcome = calculate(document)
        assert _codes(outcome) == ["PSD_NEGATIVE_MASS"]
        assert outcome.diagnostics[0].field == "pan_mass"

    def test_retained_mass_exceeding_the_basis(self) -> None:
        document = _load("psd_e1_complete.json")
        document["sieves"][4]["retained_mass"] = 1100.0
        outcome = calculate(document)
        assert _codes(outcome) == ["PSD_COMPONENT_MASS_EXCEEDS_TOTAL"]

    def test_pan_mass_exceeding_the_basis(self) -> None:
        document = _load("psd_e1_complete.json")
        document["pan_mass"] = 1200.0
        outcome = calculate(document)
        assert _codes(outcome) == ["PSD_COMPONENT_MASS_EXCEEDS_TOTAL"]
        assert outcome.diagnostics[0].field == "pan_mass"

    def test_over_recovery_is_refused(self) -> None:
        outcome = calculate(_load("psd_rejected_over_recovery.json"))
        assert not outcome.ok
        assert _codes(outcome) == ["PSD_RECOVERED_MASS_EXCEEDS_TOTAL"]
        assert outcome.trace.steps == ()
        assert outcome.to_dict()["status"] == "rejected"

    def test_label_is_generated_when_absent_or_blank(self) -> None:
        document = _load("psd_e1_complete.json")
        del document["sieves"][1]["sieve"]
        document["sieves"][2]["sieve"] = "   "
        result = _only(calculate(document))
        assert result.curve[1].label_source == "generated"
        assert result.curve[1].sieve == "9.5 mm"
        assert result.curve[2].label_source == "generated"
        assert result.curve[3].label_source == "recorded"

    def test_sample_id_and_notes_are_echoed_only_when_text(self) -> None:
        document = _load("psd_e1_complete.json")
        document["sample_id"] = 42
        del document["notes"]
        result = _only(calculate(document))
        assert result.sample_id is None
        assert result.notes is None


class TestMassBalance:
    """The balance, the two bounds and the classification."""

    def test_complete_recovery_collapses_the_band(self) -> None:
        result = _only(calculate(_load("psd_e1_complete.json")))
        balance = result.mass_balance
        assert balance.classification == CLASSIFICATION_COMPLETE
        assert balance.unrecovered_mass_kg == 0.0
        assert balance.unrecovered_percent == 0.0
        assert balance.recovery_percent == pytest.approx(100.0, rel=1e-12)
        assert balance.pan_percent == pytest.approx(10.0, rel=1e-12)
        for row in result.curve:
            assert row.percent_passing_lower_bound == row.percent_passing_upper_bound

    @pytest.mark.parametrize(
        ("fixture", "classification"),
        [
            ("psd_case_b_small_loss.json", CLASSIFICATION_WITHIN),
            ("psd_case_c_significant_loss.json", CLASSIFICATION_OUTSIDE),
            ("psd_case_d_material_loss.json", CLASSIFICATION_OUTSIDE),
            ("psd_case_e_coarse_set.json", CLASSIFICATION_OUTSIDE),
        ],
    )
    def test_classification_of_the_synthetic_cases(self, fixture: str, classification: str) -> None:
        result = _only(calculate(_load(fixture)))
        assert result.mass_balance.classification == classification

    @pytest.mark.parametrize(
        ("fixture", "unrecovered_percent"),
        [
            ("psd_case_b_small_loss.json", 0.5),
            ("psd_case_c_significant_loss.json", 5.0),
            ("psd_case_d_material_loss.json", 10.0),
            ("psd_case_e_coarse_set.json", 12.0),
        ],
    )
    def test_band_width_is_the_unrecovered_percentage_everywhere(
        self, fixture: str, unrecovered_percent: float
    ) -> None:
        result = _only(calculate(_load(fixture)))
        for row in result.curve:
            width = row.percent_passing_upper_bound - row.percent_passing_lower_bound
            assert width == pytest.approx(unrecovered_percent, abs=1e-9)
        assert result.mass_balance.unrecovered_percent == pytest.approx(unrecovered_percent)

    def test_unrecovered_mass_is_never_assigned_to_a_fraction(self) -> None:
        result = _only(calculate(_load("psd_case_c_significant_loss.json")))
        # Percentages are on the recorded basis, not on the recovered mass: the sum of
        # retained percentages plus the pan plus the loss is 100, and no fraction absorbs
        # the loss.
        retained = sum(row.percent_retained for row in result.curve)
        assert retained + result.mass_balance.pan_percent == pytest.approx(
            100.0 - result.mass_balance.unrecovered_percent, abs=1e-9
        )
        assert result.curve[-1].percent_passing_lower_bound == pytest.approx(
            result.mass_balance.pan_percent, abs=1e-9
        )
        assert result.curve[-1].percent_passing_upper_bound == pytest.approx(
            result.mass_balance.pan_percent + result.mass_balance.unrecovered_percent, abs=1e-9
        )

    def test_floating_point_noise_is_treated_as_a_complete_recovery(self) -> None:
        document = _document(E1_RETAINED, pan=99.99999999999999)
        result = _only(calculate(document))
        assert result.mass_balance.classification == CLASSIFICATION_COMPLETE
        assert result.mass_balance.unrecovered_mass_kg == 0.0

    def test_over_recovery_beyond_the_tolerance_is_refused(self) -> None:
        document = _document(E1_RETAINED, pan=100.5)
        outcome = calculate(document)
        assert not outcome.ok
        assert "PSD_RECOVERED_MASS_EXCEEDS_TOTAL" in _codes(outcome)

    @pytest.mark.parametrize(
        ("unrecovered_percent", "classification"),
        [
            (0.0, CLASSIFICATION_COMPLETE),
            (0.5, CLASSIFICATION_WITHIN),
            (1.0, CLASSIFICATION_WITHIN),
            (1.001, CLASSIFICATION_OUTSIDE),
            (100.0, CLASSIFICATION_OUTSIDE),
        ],
    )
    def test_classification_boundaries(
        self, unrecovered_percent: float, classification: str
    ) -> None:
        assert classify_mass_balance(unrecovered_percent * 10.0, 1000.0) == classification

    def test_the_criterion_is_inclusive_at_its_value(self) -> None:
        # Exactly 10 g of a 1000 g basis is exactly 1.0 %, which is within the criterion.
        assert classify_mass_balance(10.0, 1000.0) == CLASSIFICATION_WITHIN

    def test_complete_tolerance_is_numerical_and_not_engineering(self) -> None:
        assert COMPLETE_RECOVERY_RELATIVE_TOLERANCE == 1e-12
        # 2e-12 of a 1.0 kg basis is outside the numerical tolerance, so it is measured
        # against the criterion rather than called complete; at this size it is still
        # within the 1.0 % criterion, which is a different question.
        assert classify_mass_balance(2e-12, 1.0) == CLASSIFICATION_WITHIN
        assert classify_mass_balance(1e-13, 1.0) == CLASSIFICATION_COMPLETE


class TestCurveViolations:
    """The defensive bound and monotonicity checks can be exercised directly."""

    def test_a_sound_curve_has_no_violations(self) -> None:
        assert curve_violations([10.0, 20.0], [80.0, 70.0], [90.0, 80.0]) == ()

    def test_decreasing_cumulative_retained_is_reported(self) -> None:
        violations = curve_violations([10.0, 5.0], [80.0, 85.0], [90.0, 95.0])
        assert violations[0][0] == "PSD_CURVE_NOT_MONOTONIC"
        assert "positions 1 and 2" in violations[0][1]

    def test_passing_outside_the_unit_interval_is_reported(self) -> None:
        violations = curve_violations([10.0], [-1.0], [90.0])
        assert violations[0][0] == "PSD_PASSING_OUT_OF_BOUNDS"

    def test_upper_bound_above_one_hundred_is_reported(self) -> None:
        violations = curve_violations([0.0], [50.0], [101.0])
        assert violations[0][0] == "PSD_PASSING_OUT_OF_BOUNDS"

    def test_inverted_pair_is_reported(self) -> None:
        violations = curve_violations([0.0], [60.0], [50.0])
        assert violations[0][0] == "PSD_PASSING_OUT_OF_BOUNDS"


class TestInterpolation:
    """The boundary rules of the specification, in their documented order."""

    def test_exact_recorded_point_is_returned_unchanged(self) -> None:
        curve = [(4.75, 81.0), (2.36, 57.0)]
        reading = size_on_curve(81.0, curve)
        assert reading.value_mm == 4.75
        assert reading.reason == "recorded_point"

    def test_the_last_point_is_scanned(self) -> None:
        curve = [(0.15, 13.0), (0.075, 10.0)]
        reading = size_on_curve(10.0, curve)
        assert reading.value_mm == 0.075
        assert reading.reason == "recorded_point"

    def test_interpolated_reading_is_log_linear(self) -> None:
        curve = [(4.75, 81.0), (2.36, 57.0)]
        reading = size_on_curve(60.0, curve)
        assert reading.value_mm is not None
        assert reading.value_mm == pytest.approx(2.5756372878280227, rel=1e-12)
        # The linear-in-diameter variant differs by more than 3 %, which is why the
        # log-linear convention is used.
        linear = 4.75 + (60.0 - 81.0) / (57.0 - 81.0) * (2.36 - 4.75)
        assert abs(linear - reading.value_mm) / reading.value_mm > 0.03

    def test_plateau_is_not_resolved(self) -> None:
        curve = [(0.3, 18.0), (0.15, 18.0), (0.075, 18.0)]
        reading = size_on_curve(18.0, curve)
        assert reading.value_mm is None
        assert reading.reason == "plateau"

    def test_outside_the_recorded_range_is_not_extrapolated(self) -> None:
        curve = [(19.0, 100.0), (9.5, 94.0)]
        reading = size_on_curve(10.0, curve)
        assert reading.value_mm is None
        assert reading.reason == "outside_range"

    def test_a_single_point_curve_cannot_determine_a_size(self) -> None:
        reading = size_on_curve(10.0, [(4.75, 50.0)])
        assert reading.value_mm is None
        assert reading.reason == "too_few_points"

    def test_target_within_the_equality_tolerance_is_a_recorded_point(self) -> None:
        curve = [(4.75, 81.0), (2.36, 57.0)]
        reading = size_on_curve(81.0 + 0.5 * PERCENT_EQUALITY_TOLERANCE, curve)
        assert reading.value_mm == 4.75
        assert reading.reason == "recorded_point"

    def test_the_reverse_mapping_is_applied(self) -> None:
        result = _only(calculate(_load("psd_case_b_small_loss.json")))
        # The upper passing bound reports more passing, so it reaches a target at a
        # smaller diameter: it gives the LOWER size bound.
        upper_curve = [(row.opening_mm, row.percent_passing_upper_bound) for row in result.curve]
        lower_curve = [(row.opening_mm, row.percent_passing_lower_bound) for row in result.curve]
        from_upper = size_on_curve(10.0, upper_curve)
        from_lower = size_on_curve(10.0, lower_curve)
        assert from_upper.value_mm == pytest.approx(result.size_bounds.d10_lower_bound)
        assert from_lower.value_mm == pytest.approx(result.size_bounds.d10_upper_bound)
        assert result.size_bounds.d10_lower_bound < result.size_bounds.d10_upper_bound

    def test_case_e_leaves_one_end_of_two_sizes_undefined(self) -> None:
        result = _only(calculate(_load("psd_case_e_coarse_set.json")))
        bounds = result.size_bounds
        assert bounds.d10_lower_bound is None
        assert bounds.d10_upper_bound == pytest.approx(0.075)
        assert bounds.d30_lower_bound == pytest.approx(0.8414273587185052, rel=1e-9)
        assert bounds.d30_upper_bound == pytest.approx(3.6540585940492103, rel=1e-9)
        assert bounds.d60_lower_bound == pytest.approx(11.969249974001293, rel=1e-9)
        assert bounds.d60_upper_bound is None

    def test_undefined_ends_are_reported_once_per_target(self) -> None:
        outcome = calculate(_load("psd_case_e_coarse_set.json"))
        codes = _codes(outcome)
        assert "PSD_D10_NOT_DETERMINABLE" in codes
        assert "PSD_D60_NOT_DETERMINABLE" in codes
        assert "PSD_D30_NOT_DETERMINABLE" not in codes
        assert "PSD_CU_NOT_DETERMINABLE" in codes
        assert "PSD_CC_NOT_DETERMINABLE" in codes
        d10 = next(d for d in outcome.diagnostics if d.code == "PSD_D10_NOT_DETERMINABLE")
        assert d10.field == "characteristic_size_bounds_mm.d10.lower_bound"

    def test_one_undefined_end_names_that_end(self) -> None:
        # The two finest sieves retain nothing and the pan is empty, so the curve ends at
        # 100 % passing: a target of 10 % is far below the recorded range on both curves.
        retained = [0.0, 60.0, 130.0, 240.0, 160.0, 130.0, 60.0, 50.0, 0.0, 0.0]
        outcome = calculate(_document(retained, pan=170.0))
        assert outcome.ok
        codes = _codes(outcome)
        assert "PSD_D10_NOT_DETERMINABLE" in codes

    def test_a_plateau_at_the_target_is_reported_and_not_resolved(self) -> None:
        outcome = calculate(_load("psd_plateau_finest.json"))
        assert outcome.ok
        assert "PSD_CURVE_PLATEAU" in _codes(outcome)
        result = _only(outcome)
        # The two finest sieves both report 10.0 % passing, which is exactly the D10
        # target: the diameter is not unique, so neither end is invented.
        assert result.curve[-1].percent_passing_upper_bound == 10.0
        assert result.curve[-2].percent_passing_upper_bound == 10.0
        assert result.size_bounds.d10_lower_bound is None
        assert result.size_bounds.d10_upper_bound is None
        assert result.size_bounds.d30_lower_bound is not None
        plateau = next(d for d in outcome.diagnostics if d.code == "PSD_D10_NOT_DETERMINABLE")
        assert "plateau" in plateau.message
        assert outcome.result is not None
        assert outcome.result.coefficient_indicators.cu_from_upper_passing_bound is None


class TestCoefficientIndicators:
    """Cu and Cc are per-curve indicators, never intervals."""

    def test_indicators_are_reported_for_each_curve(self) -> None:
        result = _only(calculate(_load("psd_e1_complete.json")))
        indicators = result.coefficient_indicators
        assert indicators.cu_from_upper_passing_bound == pytest.approx(34.34183050437364)
        assert indicators.cc_from_upper_passing_bound == pytest.approx(2.2947492046848006)
        assert indicators.cu_from_lower_passing_bound == pytest.approx(34.34183050437364)
        assert indicators.cc_from_lower_passing_bound == pytest.approx(2.2947492046848006)

    def test_the_two_curves_differ_when_mass_is_missing(self) -> None:
        result = _only(calculate(_load("psd_case_d_material_loss.json")))
        indicators = result.coefficient_indicators
        assert indicators.cu_from_upper_passing_bound == pytest.approx(34.34183050437364)
        assert indicators.cu_from_lower_passing_bound == pytest.approx(9.323490085243767)
        assert indicators.cu_from_lower_passing_bound != indicators.cu_from_upper_passing_bound

    def test_both_indicators_are_null_when_a_size_is_missing(self) -> None:
        result = _only(calculate(_load("psd_case_e_coarse_set.json")))
        indicators = result.coefficient_indicators
        assert indicators.cu_from_upper_passing_bound is None
        assert indicators.cc_from_upper_passing_bound is None
        assert indicators.cu_from_lower_passing_bound is None
        assert indicators.cc_from_lower_passing_bound is None
        assert indicators.to_dict() == {
            "from_upper_passing_bound": {
                "cu": None,
                "cc": None,
                "cu_reported": None,
                "cc_reported": None,
            },
            "from_lower_passing_bound": {
                "cu": None,
                "cc": None,
                "cu_reported": None,
                "cc_reported": None,
            },
        }

    def test_a_single_missing_size_nulls_both_indicators(self) -> None:
        result = _only(calculate(_load("psd_plateau_finest.json")))
        indicators = result.coefficient_indicators
        assert indicators.cu_from_upper_passing_bound is None
        assert indicators.cc_from_upper_passing_bound is None

    def test_a_missing_size_nulls_only_the_indicators_that_need_it(self) -> None:
        assert coefficient_indicators(None, 1.0, 2.0) == (None, None)
        # Cc needs D30; Cu does not.
        assert coefficient_indicators(1.0, None, 2.0) == (2.0, None)
        assert coefficient_indicators(1.0, 2.0, None) == (None, None)

    def test_reported_indicators_are_rounded_to_two_places(self) -> None:
        result = _only(calculate(_load("psd_e1_complete.json")))
        published = result.coefficient_indicators.to_dict()
        assert published["from_upper_passing_bound"]["cu_reported"] == 34.34
        assert published["from_upper_passing_bound"]["cc_reported"] == 2.29
        assert published["from_lower_passing_bound"]["cu_reported"] == 34.34
        assert published["from_lower_passing_bound"]["cc_reported"] == 2.29

    def test_the_rounded_figure_is_never_used_in_a_calculation(self) -> None:
        result = _only(calculate(_load("psd_case_b_small_loss.json")))
        indicators = result.coefficient_indicators
        assert indicators.cu_from_lower_passing_bound == pytest.approx(31.04420609415125)
        published = indicators.to_dict()["from_lower_passing_bound"]
        assert published["cu_reported"] == pytest.approx(31.04)
        assert published["cu"] != published["cu_reported"]

    def test_indicators_are_computed_when_all_sizes_exist(self) -> None:
        cu, cc = coefficient_indicators(0.075, 0.6657951046192743, 2.5756372878280227)
        assert cu is not None
        assert cc is not None
        assert cu == pytest.approx(2.5756372878280227 / 0.075)
        assert cc == pytest.approx(0.6657951046192743**2 / (0.075 * 2.5756372878280227))


class TestRelativeDifference:
    """The sensitivity figure is a relative difference and is null when undefined."""

    def test_relative_to_the_lower_bound(self) -> None:
        assert relative_difference_percent(1.0, 1.5) == pytest.approx(50.0)
        # The reference is the lower size bound, as the specification defines it.
        assert relative_difference_percent(1.5, 1.0) == pytest.approx(100.0 * 0.5 / 1.5)

    def test_equal_values_give_zero(self) -> None:
        assert relative_difference_percent(2.5, 2.5) == 0.0

    def test_a_missing_end_makes_it_null(self) -> None:
        assert relative_difference_percent(None, 1.0) is None
        assert relative_difference_percent(1.0, None) is None

    def test_a_non_finite_ratio_is_not_reported(self) -> None:
        assert relative_difference_percent(5e-324, 1e308) is None


class TestFinality:
    """Finality is withheld in this version, and withholding is never a rejection."""

    def test_every_prerequisite_is_false(self) -> None:
        result = _only(calculate(_load("psd_e1_complete.json")))
        finality = result.engineering_finality
        assert finality.state == FINALITY_WITHHELD
        assert finality.prerequisites == dict.fromkeys(FINALITY_PREREQUISITES, False)
        assert finality.blockers == FINALITY_PREREQUISITES

    @pytest.mark.parametrize(
        ("fixture", "expected_blockers"),
        [
            ("psd_e1_complete.json", tuple(FINALITY_PREREQUISITES)),
            (
                "psd_case_b_small_loss.json",
                (*FINALITY_PREREQUISITES, BLOCKER_CRITERION_UNRESOLVED),
            ),
            (
                "psd_case_c_significant_loss.json",
                (*FINALITY_PREREQUISITES, BLOCKER_OUTSIDE_CRITERION, BLOCKER_CRITERION_UNRESOLVED),
            ),
            (
                "psd_case_d_material_loss.json",
                (*FINALITY_PREREQUISITES, BLOCKER_OUTSIDE_CRITERION, BLOCKER_CRITERION_UNRESOLVED),
            ),
            (
                "psd_case_e_coarse_set.json",
                (*FINALITY_PREREQUISITES, BLOCKER_OUTSIDE_CRITERION, BLOCKER_CRITERION_UNRESOLVED),
            ),
        ],
    )
    def test_blocker_lists_are_exact(
        self, fixture: str, expected_blockers: tuple[str, ...]
    ) -> None:
        result = _only(calculate(_load(fixture)))
        assert result.engineering_finality.blockers == expected_blockers
        assert result.engineering_finality.state == FINALITY_WITHHELD

    def test_withholding_never_rejects_a_valid_calculation(self) -> None:
        outcome = calculate(_load("psd_case_d_material_loss.json"))
        assert outcome.ok
        assert not any(d.severity.value == "error" for d in outcome.diagnostics)
        assert outcome.to_dict()["status"] == "ok"
        note = next(d for d in outcome.diagnostics if d.code == "PSD_FINALITY_WITHHELD")
        assert note.severity.value == "note"
        assert "standard_and_edition_verified" in note.message

    def test_complete_recovery_does_not_grant_finality(self) -> None:
        result = _only(calculate(_load("psd_e1_complete.json")))
        assert result.mass_balance.classification == CLASSIFICATION_COMPLETE
        assert result.engineering_finality.state == FINALITY_WITHHELD
        assert result.engineering_finality.blockers

    def test_the_acceptance_criterion_is_a_project_policy_and_unresolved(self) -> None:
        result = _only(calculate(_load("psd_e1_complete.json")))
        criterion = result.acceptance_criterion
        assert criterion.percent == RECOVERY_CRITERION_PERCENT == 1.0
        assert criterion.to_dict() == {
            "percent": 1.0,
            "provenance": "project_policy",
            "status": "unresolved",
            "adopted_by": None,
            "adopted_on": None,
            "statement": ACCEPTANCE_CRITERION_STATEMENT,
        }

    def test_finality_is_withheld_even_for_an_empty_prerequisite_set(self) -> None:
        # No blockers is the definition of granted, so a fully satisfied set can only be
        # granted when nothing is outstanding; the shipped prerequisites never satisfy it.
        state, blockers = derive_finality(
            CLASSIFICATION_COMPLETE, "adopted", dict.fromkeys(FINALITY_PREREQUISITES, False)
        )
        assert state == FINALITY_WITHHELD
        assert blockers == FINALITY_PREREQUISITES

    def test_a_hypothetical_future_row_with_everything_satisfied_is_granted(self) -> None:
        state, blockers = derive_finality(
            CLASSIFICATION_COMPLETE, "adopted", dict.fromkeys(FINALITY_PREREQUISITES, True)
        )
        assert state == FINALITY_GRANTED
        assert blockers == ()

    def test_a_satisfied_row_outside_the_criterion_stays_withheld(self) -> None:
        state, blockers = derive_finality(
            CLASSIFICATION_OUTSIDE, "adopted", dict.fromkeys(FINALITY_PREREQUISITES, True)
        )
        assert state == FINALITY_WITHHELD
        assert blockers == (BLOCKER_OUTSIDE_CRITERION,)

    def test_an_unresolved_criterion_blocks_a_partial_recovery(self) -> None:
        state, blockers = derive_finality(
            CLASSIFICATION_WITHIN, "unresolved", dict.fromkeys(FINALITY_PREREQUISITES, True)
        )
        assert state == FINALITY_WITHHELD
        assert blockers == (BLOCKER_CRITERION_UNRESOLVED,)

    def test_a_complete_recovery_does_not_depend_on_the_criterion(self) -> None:
        # Nothing is missing, so the value of the criterion cannot change the outcome:
        # an unresolved criterion is not a blocker there.
        state, blockers = derive_finality(
            CLASSIFICATION_COMPLETE, "unresolved", dict.fromkeys(FINALITY_PREREQUISITES, True)
        )
        assert state == FINALITY_GRANTED
        assert blockers == ()

    def test_granted_iff_no_blockers(self) -> None:
        for classification in (
            CLASSIFICATION_COMPLETE,
            CLASSIFICATION_WITHIN,
            CLASSIFICATION_OUTSIDE,
        ):
            for criterion in ("unresolved", "adopted"):
                for satisfied in (False, True):
                    prerequisites = dict.fromkeys(FINALITY_PREREQUISITES, satisfied)
                    state, blockers = derive_finality(classification, criterion, prerequisites)
                    assert (state == FINALITY_GRANTED) == (blockers == ())


class TestResultSchema:
    """The result document carries every promised field and no verdict beyond finality."""

    def test_result_keys(self) -> None:
        result = _only(calculate(_load("psd_case_b_small_loss.json")))
        assert set(result.to_dict()) == {
            "input_units",
            "mass_balance",
            "acceptance_criterion",
            "engineering_finality",
            "curve",
            "curve_extent",
            "characteristic_size_bounds_mm",
            "coefficient_indicators",
            "max_relative_difference_percent",
            "reporting",
            "calculation_notes",
            "sample_id",
            "notes",
        }

    def test_no_key_claims_finality_except_the_finality_block(self) -> None:
        payload = _only(calculate(_load("psd_case_b_small_loss.json"))).to_dict()
        for key in payload:
            if key != "engineering_finality":
                assert "final" not in key
        assert set(payload["engineering_finality"]) == {
            "state",
            "scope",
            "prerequisites",
            "blockers",
        }

    def test_outcome_document_is_deterministic_and_json_round_trips(self) -> None:
        first = calculate(_load("psd_case_e_coarse_set.json")).to_dict()
        second = calculate(_load("psd_case_e_coarse_set.json")).to_dict()
        assert first == second
        rendered = json.dumps(first, allow_nan=False, sort_keys=True)
        assert json.loads(rendered) == first

    def test_null_ends_survive_serialisation_as_null(self) -> None:
        payload = calculate(_load("psd_case_e_coarse_set.json")).to_dict()
        assert payload["result"]["characteristic_size_bounds_mm"]["d10"]["lower_bound"] is None
        assert payload["result"]["coefficient_indicators"]["from_upper_passing_bound"]["cu"] is None

    def test_reported_percentages_use_one_decimal_place(self) -> None:
        result = _only(calculate(_load("psd_case_c_significant_loss.json")))
        for row in result.curve:
            for value in (
                row.percent_passing_lower_bound_reported,
                row.percent_passing_upper_bound_reported,
            ):
                assert value == round(value, REPORTED_PERCENT_DECIMALS)
        assert result.to_dict()["reporting"] == {
            "percent_decimals": REPORTED_PERCENT_DECIMALS,
            "coefficient_decimals": REPORTED_COEFFICIENT_DECIMALS,
        }

    def test_trace_records_four_steps_per_sieve_and_five_summary_steps(self) -> None:
        outcome = calculate(_load("psd_e1_complete.json"))
        labels = [step.label for step in outcome.trace.steps]
        assert labels[:3] == ["total_dry_mass", "sieve_retained_total", "pan_mass"]
        for position in range(1, 11):
            assert f"sieve_{position}_percent_retained" in labels
            assert f"sieve_{position}_cumulative_percent_retained" in labels
            assert f"sieve_{position}_percent_passing_lower_bound" in labels
            assert f"sieve_{position}_percent_passing_upper_bound" in labels
        assert labels[3 + 40 : 3 + 45] == [
            "recovered_mass",
            "unrecovered_mass",
            "recovery_percent",
            "unrecovered_percent",
            "pan_percent",
        ]
        assert labels[-11] == "max_relative_difference_percent"
        assert len(outcome.trace.steps) == 3 + 4 * 10 + 5 + 1 + 6 + 4

    def test_trace_steps_are_numbered_from_one_in_order(self) -> None:
        outcome = calculate(_load("psd_case_c_significant_loss.json"))
        assert [step.step for step in outcome.trace.steps] == list(
            range(1, len(outcome.trace.steps) + 1)
        )

    def test_the_trace_reproduces_every_published_percentage(self) -> None:
        outcome = calculate(_load("psd_case_b_small_loss.json"))
        assert outcome.result is not None
        by_label = {step.label: step.value for step in outcome.trace.steps}
        for row in outcome.result.curve:
            prefix = f"sieve_{row.position}"
            assert by_label[f"{prefix}_percent_retained"] == pytest.approx(row.percent_retained)
            assert by_label[f"{prefix}_percent_passing_lower_bound"] == pytest.approx(
                row.percent_passing_lower_bound
            )
            assert by_label[f"{prefix}_percent_passing_upper_bound"] == pytest.approx(
                row.percent_passing_upper_bound
            )

    def test_units_are_declared_per_field(self) -> None:
        result = _only(calculate(_load("psd_e1_complete.json")))
        assert result.input_mass_unit == "g"
        assert result.input_opening_unit == "mm"
        assert result.to_dict()["input_units"] == {"mass_unit": "g", "opening_unit": "mm"}
        assert result.to_dict()["calculation_notes"]

    def test_a_single_sieve_is_reported_with_sparse_and_undefined_sizes(self) -> None:
        document = _document([100.0], pan=900.0, openings=[4.75])
        outcome = calculate(document)
        assert outcome.ok
        codes = _codes(outcome)
        assert "PSD_SPARSE_CURVE" in codes
        assert "PSD_D10_NOT_DETERMINABLE" in codes
        result = _only(outcome)
        assert result.size_bounds.d10_lower_bound is None
        d10 = next(d for d in outcome.diagnostics if d.code == "PSD_D10_NOT_DETERMINABLE")
        assert "fewer than two recorded points" in d10.message


class TestUnitHandling:
    """Units are converted, not assumed, and conversion does not change the physics."""

    def test_kilograms_reproduce_the_gram_case(self) -> None:
        grams = _only(calculate(_load("psd_e1_complete.json")))
        kilograms = _only(calculate(_load("psd_e1_kilogram_equivalent.json")))
        assert grams.mass_balance.classification == kilograms.mass_balance.classification
        assert grams.mass_balance.total_dry_mass_kg == pytest.approx(
            kilograms.mass_balance.total_dry_mass_kg
        )
        for name in ("d10", "d30", "d60"):
            assert getattr(grams.size_bounds, f"{name}_lower_bound") == pytest.approx(
                getattr(kilograms.size_bounds, f"{name}_lower_bound"), rel=1e-12
            )
        assert kilograms.input_mass_unit == "kg"

    def test_inch_openings_are_converted_exactly(self) -> None:
        result = _only(calculate(_load("psd_inch_openings.json")))
        assert result.input_opening_unit == "in"
        assert [row.opening_mm for row in result.curve] == [
            pytest.approx(25.4),
            pytest.approx(19.05),
            pytest.approx(9.525),
            pytest.approx(4.7498),
        ]

    def test_a_mass_unit_of_the_wrong_dimension_for_openings_is_refused(self) -> None:
        document = _load("psd_e1_complete.json")
        document["opening_unit"] = "g"
        outcome = calculate(document)
        assert _codes(outcome) == ["PSD_UNKNOWN_OPENING_UNIT"]


class TestUndeterminedMessages:
    """The reason a size is missing is named precisely."""

    def test_both_curves_missing(self) -> None:
        message = _undefined_curves(None, None, "D10 or D60")
        assert message.startswith("either passing bound")
        assert "D10 or D60" in message

    def test_upper_curve_missing(self) -> None:
        message = _undefined_curves(None, 2.0, "D10")
        assert message.startswith("the upper passing bound")

    def test_lower_curve_missing(self) -> None:
        message = _undefined_curves(2.0, None, "D60")
        assert message.startswith("the lower passing bound")

    def test_every_undetermined_reason_is_explained(self) -> None:
        for reason in ("too_few_points", "plateau", "outside_range"):
            assert _UNDETERMINED_REASONS[reason]

    def test_a_curve_outside_the_recorded_range_says_so(self) -> None:
        outcome = calculate(_load("psd_case_e_coarse_set.json"))
        d60 = next(d for d in outcome.diagnostics if d.code == "PSD_D60_NOT_DETERMINABLE")
        assert "outside the recorded range" in d60.message
        assert "plateau" not in d60.message


class TestIndependentArithmetic:
    """The published values are checked against arithmetic done here, not reused."""

    def test_percentages_follow_from_the_recorded_masses(self) -> None:
        document = _load("psd_case_c_significant_loss.json")
        result = _only(calculate(document))
        total = document["total_dry_mass"]
        recovered = sum(entry["retained_mass"] for entry in document["sieves"])
        recovered += document["pan_mass"]
        unrecovered_percent = 100.0 * (total - recovered) / total
        cumulative = 0.0
        for entry, row in zip(document["sieves"], result.curve, strict=True):
            cumulative += 100.0 * entry["retained_mass"] / total
            assert row.cumulative_percent_retained == pytest.approx(cumulative, abs=1e-12)
            assert row.percent_passing_upper_bound == pytest.approx(100.0 - cumulative, abs=1e-12)
            assert row.percent_passing_lower_bound == pytest.approx(
                100.0 - cumulative - unrecovered_percent, abs=1e-12
            )

    def test_interpolation_agrees_with_a_bisection_on_the_same_curve(self) -> None:
        document = _load("psd_e1_complete.json")
        result = _only(calculate(document))
        total = document["total_dry_mass"]
        points: list[tuple[float, float]] = []
        cumulative = 0.0
        for entry in document["sieves"]:
            cumulative += 100.0 * entry["retained_mass"] / total
            points.append((entry["opening"], 100.0 - cumulative))

        def passing_at(diameter: float) -> float:
            for (coarse, p_coarse), (fine, p_fine) in itertools.pairwise(points):
                if fine <= diameter <= coarse:
                    weight = (math.log10(diameter) - math.log10(coarse)) / (
                        math.log10(fine) - math.log10(coarse)
                    )
                    return p_coarse + weight * (p_fine - p_coarse)
            raise AssertionError("diameter outside the curve")

        for name, target in (("d30", 30.0), ("d60", 60.0)):
            # Bisection on the monotone log-linear curve, independent of the module.
            low, high = 0.075, 19.0
            for _ in range(200):
                middle = math.sqrt(low * high)
                if passing_at(middle) > target:
                    high = middle
                else:
                    low = middle
            bisected = math.sqrt(low * high)
            published = getattr(result.size_bounds, f"{name}_lower_bound")
            assert published is not None
            assert published == pytest.approx(bisected, rel=1e-9)

    def test_indicators_follow_from_the_published_sizes(self) -> None:
        result = _only(calculate(_load("psd_case_b_small_loss.json")))
        bounds = result.size_bounds
        indicators = result.coefficient_indicators
        assert bounds.d10_upper_bound is not None
        assert bounds.d30_upper_bound is not None
        assert bounds.d60_upper_bound is not None
        assert indicators.cu_from_lower_passing_bound == pytest.approx(
            bounds.d60_upper_bound / bounds.d10_upper_bound
        )
        assert indicators.cc_from_lower_passing_bound == pytest.approx(
            bounds.d30_upper_bound**2 / (bounds.d10_upper_bound * bounds.d60_upper_bound)
        )


class TestCliIntegration:
    """The registered procedure runs through the generic command line."""

    def test_calc_writes_a_document_with_null_ends(
        self, capsys: pytest.CaptureFixture[str]
    ) -> None:
        code = main(
            ["calc", "particle-size-distribution", str(FIXTURES / "psd_case_e_coarse_set.json")]
        )
        captured = capsys.readouterr()
        assert code == EXIT_OK
        payload = json.loads(captured.out)
        assert payload["status"] == "ok"
        assert payload["procedure"]["id"] == PROCEDURE_ID
        assert payload["result"]["engineering_finality"]["state"] == "withheld"
        assert payload["result"]["characteristic_size_bounds_mm"]["d10"]["lower_bound"] is None
        assert "null" in captured.out
        assert "PSD_FINALITY_WITHHELD" in captured.err
        codes = [entry["code"] for entry in payload["diagnostics"]]
        assert "PSD_FINALITY_WITHHELD" in codes

    def test_calc_accepts_the_dashed_identifier(self, capsys: pytest.CaptureFixture[str]) -> None:
        code = main(["calc", "particle-size-distribution", str(FIXTURES / "psd_e1_complete.json")])
        capsys.readouterr()
        assert code == EXIT_OK

    def test_calc_refuses_over_recovery(self, capsys: pytest.CaptureFixture[str]) -> None:
        code = main(
            [
                "calc",
                "particle-size-distribution",
                str(FIXTURES / "psd_rejected_over_recovery.json"),
            ]
        )
        captured = capsys.readouterr()
        assert code == EXIT_REJECTED
        assert captured.out == ""
        assert "PSD_RECOVERED_MASS_EXCEEDS_TOTAL" in captured.err

    def test_output_file_matches_standard_output(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        target = tmp_path / "out.json"
        fixture = str(FIXTURES / "psd_case_b_small_loss.json")
        assert main(["calc", "particle-size-distribution", fixture, "-o", str(target)]) == EXIT_OK
        capsys.readouterr()
        written = target.read_text(encoding="utf-8")
        assert main(["calc", "particle-size-distribution", fixture]) == EXIT_OK
        printed = capsys.readouterr().out
        assert written == printed
        assert json.loads(written)["status"] == "ok"

    def test_serialised_document_is_byte_identical_across_processes(self, tmp_path: Path) -> None:
        fixture = FIXTURES / "psd_case_d_material_loss.json"
        script = (
            "import sys;"
            "from stratalab.cli import main;"
            f"sys.exit(main(['calc', 'particle-size-distribution', {str(fixture)!r}]))"
        )
        outputs = []
        for seed in ("0", "1"):
            completed = subprocess.run(
                [sys.executable, "-c", script],
                capture_output=True,
                text=True,
                check=True,
                env={"PYTHONHASHSEED": seed, "PYTHONPATH": str(SRC), "PATH": "/usr/bin:/bin"},
                cwd=tmp_path,
            )
            outputs.append(completed.stdout)
        assert outputs[0] == outputs[1]
        assert json.loads(outputs[0])["result"]["mass_balance"]["classification"] == (
            "outside_declared_criterion"
        )


class TestDefensiveWiring:
    """The guards that valid data cannot reach are still wired correctly."""

    def test_a_curve_that_breaks_its_invariants_is_refused(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        import stratalab.procedures.particle_size_distribution as module

        def broken(*_args: Any, **_kwargs: Any) -> tuple[tuple[str, str], ...]:
            return (("PSD_CURVE_NOT_MONOTONIC", "position 2 records less than position 1"),)

        monkeypatch.setattr(module, "curve_violations", broken)
        outcome = calculate(_load("psd_e1_complete.json"))
        assert not outcome.ok
        assert outcome.result is None
        assert _codes(outcome) == ["PSD_CURVE_NOT_MONOTONIC"]
        assert outcome.diagnostics[0].severity.value == "error"
        # The trace stops at the curve: no summary step is recorded for a refusal.
        assert [step.label for step in outcome.trace.steps][-1] == (
            "sieve_10_percent_passing_upper_bound"
        )

    def test_the_withheld_note_is_emitted_only_when_withheld(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        import stratalab.procedures.particle_size_distribution as module

        monkeypatch.setattr(module, "derive_finality", lambda *_args: (FINALITY_GRANTED, ()))
        outcome = calculate(_load("psd_e1_complete.json"))
        assert outcome.ok
        assert "PSD_FINALITY_WITHHELD" not in _codes(outcome)
        assert outcome.result is not None
        assert outcome.result.engineering_finality.state == FINALITY_GRANTED


class TestDiagnosticVocabulary:
    """The diagnostic codes are the documented vocabulary, and nothing else."""

    _LITERAL = frozenset(
        {
            "PSD_CC_NOT_DETERMINABLE",
            "PSD_COMPONENT_MASS_EXCEEDS_TOTAL",
            "PSD_CURVE_NOT_MONOTONIC",
            "PSD_CURVE_PLATEAU",
            "PSD_CU_NOT_DETERMINABLE",
            "PSD_DUPLICATE_OPENING",
            "PSD_FIELD_MISSING",
            "PSD_FIELD_TYPE_INVALID",
            "PSD_FINALITY_WITHHELD",
            "PSD_FINEST_SIEVE_NOT_NO_200",
            "PSD_GRADATION_SENSITIVE_TO_MASS_LOSS",
            "PSD_MASS_BALANCE_COMPLETE",
            "PSD_NEGATIVE_MASS",
            "PSD_NO_SIEVE_ENTRIES",
            "PSD_OPENING_NOT_POSITIVE",
            "PSD_OPENING_OUTSIDE_STANDARD_SCOPE",
            "PSD_OUTSIDE_DECLARED_CRITERION",
            "PSD_PASSING_OUT_OF_BOUNDS",
            "PSD_RECOVERED_MASS_EXCEEDS_TOTAL",
            "PSD_SIEVE_ENTRY_INVALID",
            "PSD_SIEVE_ORDER_NORMALISED",
            "PSD_SPARSE_CURVE",
            "PSD_STANDARD_CLAUSES_NOT_REVIEWED",
            "PSD_TOTAL_MASS_NOT_POSITIVE",
            "PSD_UNKNOWN_MASS_UNIT",
            "PSD_UNKNOWN_OPENING_UNIT",
            "PSD_VALUE_NOT_FINITE",
            "PSD_ZERO_RETAINED_MASS",
        }
    )

    #: Constructed from the target name, so they are not plain literals in the source.
    _DYNAMIC = frozenset(
        {
            "PSD_D10_NOT_DETERMINABLE",
            "PSD_D30_NOT_DETERMINABLE",
            "PSD_D60_NOT_DETERMINABLE",
        }
    )

    def test_the_emitted_vocabulary_is_stable(self) -> None:
        import re

        import stratalab.procedures.particle_size_distribution as module

        source = Path(module.__file__).read_text(encoding="utf-8")
        emitted = frozenset(re.findall(r'"(PSD_[A-Z0-9_]+)"', source))
        assert emitted == self._LITERAL

    def test_the_vocabulary_matches_the_specification_table(self) -> None:
        import re

        spec = (
            FIXTURES.parents[1] / "docs/specifications/particle_size_distribution.md"
        ).read_text(encoding="utf-8")
        rows = dict(
            re.findall(
                r"^\| `(PSD_[A-Z0-9_]+)` \| \*{0,2}(ERROR|WARNING|NOTE)\*{0,2}",
                spec,
                re.MULTILINE,
            )
        )
        assert len(rows) == 31
        assert set(rows) == self._LITERAL | self._DYNAMIC
        severities = list(rows.values())
        assert severities.count("ERROR") == 15
        assert severities.count("WARNING") + severities.count("NOTE") == 16

    def test_every_code_carries_its_prefix(self) -> None:
        assert all(code.startswith("PSD_") for code in self._LITERAL | self._DYNAMIC)

    def test_the_three_target_codes_are_emitted(self) -> None:
        outcome = calculate(_load("psd_case_e_coarse_set.json"))
        codes = set(_codes(outcome))
        assert self._DYNAMIC & codes == {"PSD_D10_NOT_DETERMINABLE", "PSD_D60_NOT_DETERMINABLE"}


class TestPublishedContractShape:
    """The prohibitions of the specification's schema section are enforced here."""

    @staticmethod
    def _walk_keys(value: Any) -> list[str]:
        """Collect every mapping key in a nested document."""
        keys: list[str] = []
        if isinstance(value, dict):
            for key, item in value.items():
                keys.append(key)
                keys.extend(TestPublishedContractShape._walk_keys(item))
        elif isinstance(value, list):
            for item in value:
                keys.extend(TestPublishedContractShape._walk_keys(item))
        return keys

    def test_there_is_no_single_passing_field(self) -> None:
        payload = _only(calculate(_load("psd_case_b_small_loss.json"))).to_dict()
        assert "percent_passing" not in self._walk_keys(payload)
        for row in payload["curve"]:
            assert "percent_passing" not in row
            assert "percent_passing_lower_bound" in row
            assert "percent_passing_upper_bound" in row

    def test_nothing_is_called_measured_or_as_fines(self) -> None:
        payload = _only(calculate(_load("psd_case_b_small_loss.json"))).to_dict()
        keys = self._walk_keys(payload)
        assert not [key for key in keys if "measured" in key]
        assert not [key for key in keys if "as_fines" in key]

    def test_finality_appears_only_in_its_own_block(self) -> None:
        payload = _only(calculate(_load("psd_case_b_small_loss.json"))).to_dict()
        outside = {
            key
            for key in self._walk_keys(
                {name: value for name, value in payload.items() if name != "engineering_finality"}
            )
            if "final" in key
        }
        assert outside == set()
        assert payload["engineering_finality"]["state"] == "withheld"

    def test_the_criterion_cannot_be_split_from_its_provenance(self) -> None:
        import dataclasses

        fields = [field.name for field in dataclasses.fields(AcceptanceCriterion)]
        # Only the number is stored: the provenance, the status and the adoption fields
        # are produced together by ``to_dict``, so no document can carry one without
        # the others.
        assert fields == ["percent"]

    def test_every_fixture_declares_that_it_is_constructed(self) -> None:
        benchmark = json.loads(
            (FIXTURES / "benchmarks_particle_size_distribution.json").read_text(encoding="utf-8")
        )
        assert benchmark["provenance"]["human_confirmation"] == "PENDING"
        assert "construct" in benchmark["provenance"]["method"].lower()
        for case in benchmark["cases"]:
            assert "experimental" not in case["description"].lower()


class TestAcceptanceFixtures:
    """One test per reference case of the specification's fixture table beyond A-E."""

    def test_psd_b6_kilograms_are_the_same_specimen(self) -> None:
        grams = _only(calculate(_load("psd_e1_complete.json"))).to_dict()
        kilograms = _only(calculate(_load("psd_e1_kilogram_equivalent.json"))).to_dict()
        assert kilograms["input_units"]["mass_unit"] == "kg"
        assert kilograms["curve"] == grams["curve"]
        assert kilograms["characteristic_size_bounds_mm"] == grams["characteristic_size_bounds_mm"]
        assert kilograms["coefficient_indicators"] == grams["coefficient_indicators"]

    def test_psd_b7_inches_are_the_same_specimen(self) -> None:
        millimetres = _only(calculate(_load("psd_e1_complete.json"))).to_dict()
        inches = _only(calculate(_load("psd_e1_inch_equivalent.json"))).to_dict()
        assert inches["input_units"]["opening_unit"] == "in"
        for converted, original in zip(inches["curve"], millimetres["curve"], strict=True):
            assert converted["opening_mm"] == pytest.approx(original["opening_mm"], rel=1e-12)
            assert converted["percent_passing_upper_bound"] == pytest.approx(
                original["percent_passing_upper_bound"], rel=1e-12
            )
        for name in ("d10", "d30", "d60"):
            for end in ("lower_bound", "upper_bound"):
                assert inches["characteristic_size_bounds_mm"][name][end] == pytest.approx(
                    millimetres["characteristic_size_bounds_mm"][name][end], rel=1e-12
                )

    def test_psd_b9_the_criterion_boundary_is_not_a_finality_test(self) -> None:
        for pan in (90.0, 89.99):
            outcome = calculate(_document(E1_RETAINED, pan=pan))
            result = _only(outcome)
            classification = CLASSIFICATION_WITHIN if pan == 90.0 else CLASSIFICATION_OUTSIDE
            assert result.mass_balance.classification == classification
            assert result.engineering_finality.state == FINALITY_WITHHELD

    def test_psd_b11_a_coarse_specimen_leaves_d10_undefined(self) -> None:
        retained = [0.0, 50.0, 50.0, 50.0, 50.0, 50.0, 50.0, 50.0, 50.0, 50.0]
        outcome = calculate(_document(retained, pan=550.0))
        result = _only(outcome)
        assert result.mass_balance.classification == CLASSIFICATION_COMPLETE
        assert result.size_bounds.d10_lower_bound is None
        assert result.size_bounds.d10_upper_bound is None
        assert result.coefficient_indicators.cu_from_upper_passing_bound is None
        assert "PSD_D10_NOT_DETERMINABLE" in _codes(outcome)
        assert "PSD_CU_NOT_DETERMINABLE" in _codes(outcome)

    def test_psd_b12_a_finest_sieve_that_is_not_the_no_200_is_reported(self) -> None:
        outcome = calculate(_load("psd_inch_openings.json"))
        result = _only(outcome)
        assert "PSD_FINEST_SIEVE_NOT_NO_200" in _codes(outcome)
        assert result.curve_extent.finest_opening_mm == pytest.approx(4.7498)
        assert result.curve_extent.finest_passing_upper_bound == 20.0

    def test_psd_b13_finality_is_withheld_across_the_whole_matrix(self) -> None:
        fixtures = [
            "psd_e1_complete.json",
            "psd_case_b_small_loss.json",
            "psd_case_c_significant_loss.json",
            "psd_case_d_material_loss.json",
            "psd_case_e_coarse_set.json",
            "psd_e1_kilogram_equivalent.json",
            "psd_e1_inch_equivalent.json",
            "psd_inch_openings.json",
            "psd_plateau_finest.json",
        ]
        for name in fixtures:
            outcome = calculate(_load(name))
            assert outcome.ok, name
            assert outcome.result is not None
            finality = outcome.result.engineering_finality
            assert finality.state == FINALITY_WITHHELD, name
            assert _codes(outcome).count("PSD_FINALITY_WITHHELD") == 1, name
            expected = list(FINALITY_PREREQUISITES)
            classification = outcome.result.mass_balance.classification
            if classification == CLASSIFICATION_OUTSIDE:
                expected.append(BLOCKER_OUTSIDE_CRITERION)
            if classification != CLASSIFICATION_COMPLETE:
                expected.append(BLOCKER_CRITERION_UNRESOLVED)
            assert list(finality.blockers) == expected, name
