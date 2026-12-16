"""Water-content procedure: results, refusals, diagnostics and determinism."""

from __future__ import annotations

from typing import Any

import pytest

from stratalab.core import units
from stratalab.core.diagnostics import Severity
from stratalab.procedures.water_content import (
    CONTRACT,
    PROCEDURE_ID,
    PROCEDURE_VERSION,
    calculate,
)
from stratalab.serialization import build_output, dump_document


def _codes(outcome: Any) -> list[str]:
    return [diagnostic.code for diagnostic in outcome.diagnostics]


class TestSuccessfulCalculation:
    """Normal cases produce the expected value and a complete trace."""

    def test_exact_case_in_grams(self, load_fixture: Any) -> None:
        outcome = calculate(load_fixture("wc_g_basic.json"))
        assert outcome.ok
        assert outcome.result is not None
        assert outcome.result.water_content_percent == pytest.approx(25.0, rel=1e-12)
        assert outcome.result.reported_percent == 25.0

    def test_masses_are_reported_in_kilograms(self, load_fixture: Any) -> None:
        outcome = calculate(load_fixture("wc_g_basic.json"))
        assert outcome.result is not None
        assert outcome.result.mass_water_kg == pytest.approx(0.015, rel=1e-12)
        assert outcome.result.mass_solids_kg == pytest.approx(0.060, rel=1e-12)
        assert outcome.result.input_mass_unit == "g"

    def test_kilogram_input_gives_the_same_result(self, load_fixture: Any) -> None:
        grams = calculate(load_fixture("wc_g_basic.json"))
        kilograms = calculate(load_fixture("wc_kg_equivalent.json"))
        assert grams.result is not None
        assert kilograms.result is not None
        assert kilograms.result.water_content_percent == pytest.approx(
            grams.result.water_content_percent, rel=1e-12
        )

    def test_metadata_is_echoed(self, load_fixture: Any) -> None:
        outcome = calculate(load_fixture("wc_g_basic.json"))
        assert outcome.result is not None
        assert outcome.result.sample_id == "BH-01/S1"
        assert outcome.result.notes is not None

    def test_trace_records_every_step_in_order(self, load_fixture: Any) -> None:
        outcome = calculate(load_fixture("wc_g_basic.json"))
        labels = [step.label for step in outcome.trace.steps]
        assert labels == [
            "container_mass",
            "container_plus_moist_mass",
            "container_plus_dry_mass",
            "mass_water",
            "mass_solids",
            "water_content_ratio",
            "water_content_percent",
        ]
        assert [step.step for step in outcome.trace.steps] == list(range(1, 8))

    def test_trace_is_self_consistent(self, load_fixture: Any) -> None:
        outcome = calculate(load_fixture("wc_g_basic.json"))
        steps = {step.label: step for step in outcome.trace.steps}
        assert steps["mass_water"].value == pytest.approx(
            steps["container_plus_moist_mass"].value - steps["container_plus_dry_mass"].value,
            rel=1e-12,
        )
        assert steps["water_content_percent"].value == pytest.approx(
            100.0 * steps["mass_water"].value / steps["mass_solids"].value, rel=1e-12
        )

    def test_recorded_input_is_preserved_in_the_trace(self, load_fixture: Any) -> None:
        outcome = calculate(load_fixture("wc_g_basic.json"))
        first = outcome.trace.steps[0]
        assert first.source == "40.0 g"
        assert first.unit == "kg"

    def test_check_about_clause_review_is_always_present(self, load_fixture: Any) -> None:
        outcome = calculate(load_fixture("wc_g_basic.json"))
        assert "WC_STANDARD_CLAUSES_NOT_REVIEWED" in _codes(outcome)


class TestRefusals:
    """Impossible or undefined inputs produce no result at all."""

    def test_zero_dry_mass_is_refused(self, load_fixture: Any) -> None:
        outcome = calculate(load_fixture("wc_rejected_zero_solids.json"))
        assert not outcome.ok
        assert outcome.result is None
        assert "WC_ZERO_OR_NEGATIVE_DRY_MASS" in _codes(outcome)

    def test_negative_water_mass_is_refused(self, load_fixture: Any) -> None:
        outcome = calculate(load_fixture("wc_rejected_negative_water.json"))
        assert not outcome.ok
        assert "WC_NEGATIVE_WATER_MASS" in _codes(outcome)

    def test_negative_mass_is_refused(self) -> None:
        outcome = calculate(
            {
                "mass_unit": "g",
                "container_mass": -1.0,
                "container_plus_moist_mass": 115.0,
                "container_plus_dry_mass": 100.0,
            }
        )
        assert not outcome.ok
        assert "WC_NEGATIVE_MASS" in _codes(outcome)

    def test_missing_field_names_the_field(self) -> None:
        outcome = calculate({"mass_unit": "g", "container_mass": 40.0})
        assert not outcome.ok
        missing = [d for d in outcome.diagnostics if d.code == "WC_FIELD_MISSING"]
        assert {d.field for d in missing} == {
            "container_plus_moist_mass",
            "container_plus_dry_mass",
        }

    def test_non_numeric_value_is_refused(self) -> None:
        outcome = calculate(
            {
                "mass_unit": "g",
                "container_mass": "forty",
                "container_plus_moist_mass": 115.0,
                "container_plus_dry_mass": 100.0,
            }
        )
        assert not outcome.ok
        assert "WC_VALUE_NOT_NUMERIC" in _codes(outcome)

    def test_boolean_is_not_a_number(self) -> None:
        outcome = calculate(
            {
                "mass_unit": "g",
                "container_mass": True,
                "container_plus_moist_mass": 115.0,
                "container_plus_dry_mass": 100.0,
            }
        )
        assert not outcome.ok
        assert "WC_VALUE_NOT_NUMERIC" in _codes(outcome)

    def test_non_finite_value_is_refused(self) -> None:
        outcome = calculate(
            {
                "mass_unit": "g",
                "container_mass": 40.0,
                "container_plus_moist_mass": float("nan"),
                "container_plus_dry_mass": 100.0,
            }
        )
        assert not outcome.ok
        assert "WC_VALUE_NOT_FINITE" in _codes(outcome)

    def test_missing_mass_unit_is_refused(self) -> None:
        outcome = calculate(
            {
                "container_mass": 40.0,
                "container_plus_moist_mass": 115.0,
                "container_plus_dry_mass": 100.0,
            }
        )
        assert not outcome.ok
        assert "WC_MASS_UNIT_MISSING" in _codes(outcome)

    def test_incompatible_mass_unit_is_refused(self) -> None:
        outcome = calculate(
            {
                "mass_unit": "m",
                "container_mass": 40.0,
                "container_plus_moist_mass": 115.0,
                "container_plus_dry_mass": 100.0,
            }
        )
        assert not outcome.ok
        assert "WC_MASS_UNIT_INVALID" in _codes(outcome)

    def test_unknown_mass_unit_is_refused(self) -> None:
        outcome = calculate(
            {
                "mass_unit": "kilogramm",
                "container_mass": 40.0,
                "container_plus_moist_mass": 115.0,
                "container_plus_dry_mass": 100.0,
            }
        )
        assert not outcome.ok
        assert "WC_MASS_UNIT_INVALID" in _codes(outcome)

    def test_non_mapping_document_raises(self) -> None:
        with pytest.raises(TypeError):
            calculate(["not", "a", "mapping"])  # type: ignore[arg-type]


class TestWarnings:
    """Physically possible but unusual results are flagged, not blocked."""

    def test_zero_water_content_warns_but_succeeds(self) -> None:
        outcome = calculate(
            {
                "mass_unit": "g",
                "container_mass": 40.0,
                "container_plus_moist_mass": 100.0,
                "container_plus_dry_mass": 100.0,
            }
        )
        assert outcome.ok
        assert "WC_ZERO_WATER_CONTENT" in _codes(outcome)

    def test_high_water_content_warns_but_succeeds(self) -> None:
        outcome = calculate(
            {
                "mass_unit": "g",
                "container_mass": 10.0,
                "container_plus_moist_mass": 110.0,
                "container_plus_dry_mass": 30.0,
            }
        )
        assert outcome.ok
        assert "WC_HIGH_WATER_CONTENT" in _codes(outcome)
        assert outcome.result is not None
        assert outcome.result.reported_percent == 400.0

    def test_warnings_do_not_block_the_result(self) -> None:
        outcome = calculate(
            {
                "mass_unit": "g",
                "container_mass": 10.0,
                "container_plus_moist_mass": 110.0,
                "container_plus_dry_mass": 30.0,
            }
        )
        severities = {diagnostic.severity for diagnostic in outcome.diagnostics}
        assert Severity.WARNING in severities
        assert Severity.ERROR not in severities


class TestDeterminism:
    """The same input must always produce byte-identical output."""

    def test_one_hundred_runs_are_identical(self, load_fixture: Any) -> None:
        document = load_fixture("wc_g_basic.json")
        rendered = {
            dump_document(build_output(document, calculate(document), CONTRACT)) for _ in range(100)
        }
        assert len(rendered) == 1

    def test_procedure_identity_is_stable(self, load_fixture: Any) -> None:
        outcome = calculate(load_fixture("wc_g_basic.json"))
        assert outcome.procedure_id == PROCEDURE_ID
        assert outcome.procedure_version == PROCEDURE_VERSION
        assert outcome.trace.procedure_id == PROCEDURE_ID


class TestOutcomeSerialisation:
    """The outcome document is well formed in both success and refusal."""

    def test_success_document(self, load_fixture: Any) -> None:
        document = load_fixture("wc_g_basic.json")
        payload = build_output(document, calculate(document), CONTRACT)
        assert payload["status"] == "ok"
        assert payload["result"]["reported_percent"] == 25.0
        assert payload["conformance_note"]
        assert payload["references"]

    def test_refusal_document_carries_no_result(self, load_fixture: Any) -> None:
        document = load_fixture("wc_rejected_zero_solids.json")
        payload = build_output(document, calculate(document), CONTRACT)
        assert payload["status"] == "rejected"
        assert payload["result"] is None
        assert payload["diagnostics"]


class TestOutcomeDocument:
    """The outcome can serialise itself in both states."""

    def test_success_outcome_document(self, load_fixture: Any) -> None:
        payload = calculate(load_fixture("wc_g_basic.json")).to_dict()
        assert payload["status"] == "ok"
        assert payload["result"] is not None
        assert payload["trace"]["steps"]

    def test_rejected_outcome_document(self, load_fixture: Any) -> None:
        payload = calculate(load_fixture("wc_rejected_zero_solids.json")).to_dict()
        assert payload["status"] == "rejected"
        assert payload["result"] is None


class TestInputEdgeCases:
    """Remaining input-shape cases are handled explicitly."""

    def test_non_string_mass_unit_is_refused(self) -> None:
        outcome = calculate(
            {
                "mass_unit": 3,
                "container_mass": 40.0,
                "container_plus_moist_mass": 115.0,
                "container_plus_dry_mass": 100.0,
            }
        )
        assert not outcome.ok
        assert "WC_MASS_UNIT_NOT_STRING" in _codes(outcome)

    def test_non_string_metadata_is_ignored_not_coerced(self) -> None:
        outcome = calculate(
            {
                "mass_unit": "g",
                "container_mass": 40.0,
                "container_plus_moist_mass": 115.0,
                "container_plus_dry_mass": 100.0,
                "sample_id": 5,
                "notes": ["not", "text"],
            }
        )
        assert outcome.ok
        assert outcome.result is not None
        assert outcome.result.sample_id is None
        assert outcome.result.notes is None


class TestDiagnosticsFollowTheContract:
    """The 'clauses not reviewed' note is derived from the contract, not hard-coded."""

    def test_note_disappears_when_clauses_have_been_reviewed(
        self, monkeypatch: pytest.MonkeyPatch, load_fixture: Any
    ) -> None:
        from dataclasses import replace

        import stratalab.procedures.water_content as module

        reviewed = replace(
            module.CONTRACT,
            clause_review_status=module.ClauseReviewStatus.COMPLETE,
        )
        monkeypatch.setattr(module, "CONTRACT", reviewed)
        outcome = module.calculate(load_fixture("wc_g_basic.json"))
        assert outcome.ok
        assert "WC_STANDARD_CLAUSES_NOT_REVIEWED" not in _codes(outcome)


class TestNumericalRobustness:
    """The documented no-raise contract holds for extreme magnitudes.

    Regression tests for the two failures found in the independent review of
    V1.0: an overflow to infinity escaping as ``ValueError``, and a large but
    finite value escaping as ``decimal.InvalidOperation``.
    """

    def test_overflow_to_infinity_is_refused_not_raised(self) -> None:
        outcome = calculate(
            {
                "mass_unit": "g",
                "container_mass": 0.0,
                "container_plus_moist_mass": 1e300,
                "container_plus_dry_mass": 1e-300,
            }
        )
        assert outcome.ok is False
        assert outcome.result is None
        assert "WC_RESULT_NOT_FINITE" in _codes(outcome)

    def test_huge_but_finite_result_is_computed_not_rejected(self) -> None:
        # ~1e30 %: no arbitrary physical upper limit is imposed, and the value
        # must survive rounding rather than crashing the decimal context.
        outcome = calculate(
            {
                "mass_unit": "g",
                "container_mass": 0.0,
                "container_plus_moist_mass": 1.0,
                "container_plus_dry_mass": 1e-28,
            }
        )
        assert outcome.ok is True
        assert outcome.result is not None
        assert outcome.result.water_content_percent == pytest.approx(1e30, rel=1e-12)
        assert outcome.result.reported_percent == pytest.approx(1e30, rel=1e-12)

    def test_high_but_ordinary_values_are_preserved(self) -> None:
        outcome = calculate(
            {
                "mass_unit": "g",
                "container_mass": 10.0,
                "container_plus_moist_mass": 110.0,
                "container_plus_dry_mass": 30.0,
            }
        )
        assert outcome.ok is True
        assert outcome.result is not None
        assert outcome.result.reported_percent == 400.0

    def test_mass_that_overflows_the_canonical_unit_is_refused(self) -> None:
        outcome = calculate(
            {
                "mass_unit": "t",
                "container_mass": 0.0,
                "container_plus_moist_mass": 1e308,
                "container_plus_dry_mass": 1e308,
            }
        )
        assert outcome.ok is False
        assert outcome.result is None
        assert "WC_MASS_NOT_REPRESENTABLE" in _codes(outcome)

    def test_rounding_failure_is_reported_as_a_diagnostic(
        self, monkeypatch: pytest.MonkeyPatch, load_fixture: Any
    ) -> None:
        import stratalab.procedures.water_content as module

        def refuse(value: float, decimals: int) -> float:
            raise module.RoundingError("simulated failure")

        monkeypatch.setattr(module, "round_half_up", refuse)
        outcome = calculate(load_fixture("wc_g_basic.json"))
        assert outcome.ok is False
        assert outcome.result is None
        assert "WC_REPORTED_VALUE_NOT_REPRESENTABLE" in _codes(outcome)


class TestDiagnosticBoundaries:
    """Each diagnostic fires inside its range and stays silent outside it."""

    @staticmethod
    def _outcome(container: float, moist: float, dry: float) -> Any:
        return calculate(
            {
                "mass_unit": "g",
                "container_mass": container,
                "container_plus_moist_mass": moist,
                "container_plus_dry_mass": dry,
            }
        )

    def test_normal_value_does_not_emit_the_high_water_warning(self) -> None:
        outcome = self._outcome(10.0, 45.0, 30.0)  # 75 %
        assert outcome.ok
        assert outcome.result is not None
        assert outcome.result.reported_percent == pytest.approx(75.0, rel=1e-12)
        assert "WC_HIGH_WATER_CONTENT" not in _codes(outcome)

    def test_clean_calculation_emits_no_warning_severity(self, load_fixture: Any) -> None:
        outcome = calculate(load_fixture("wc_g_basic.json"))  # 25 %
        severities = {diagnostic.severity for diagnostic in outcome.diagnostics}
        assert Severity.WARNING not in severities
        assert Severity.ERROR not in severities

    def test_high_water_warning_still_fires_above_the_threshold(self) -> None:
        outcome = self._outcome(10.0, 50.2, 30.0)  # 101 %
        assert outcome.ok
        assert outcome.result is not None
        assert outcome.result.water_content_percent > 100.0
        assert "WC_HIGH_WATER_CONTENT" in _codes(outcome)

    def test_zero_water_diagnostic_is_retained(self) -> None:
        outcome = self._outcome(40.0, 100.0, 100.0)  # no mass loss
        assert outcome.ok
        assert "WC_ZERO_WATER_CONTENT" in _codes(outcome)

    def test_wet_but_normal_values_emit_neither_water_warning(self) -> None:
        outcome = self._outcome(10.0, 45.0, 30.0)  # 75 %
        codes = _codes(outcome)
        assert "WC_ZERO_WATER_CONTENT" not in codes
        assert "WC_HIGH_WATER_CONTENT" not in codes


class TestInputUnitMetadata:
    """The contract identifies declared units, and does not present a dimension as a unit."""

    def test_no_input_unit_is_a_bare_dimension(self) -> None:
        dimensions = {
            "mass",
            "length",
            "time",
            "temperature",
            "current",
            "amount",
            "dimensionless",
        }
        for field, declared in CONTRACT.input_units.items():
            assert declared.strip().lower() not in dimensions, (
                f"{field} declares the dimension {declared!r} where a unit is required"
            )

    def test_mass_fields_name_the_declared_unit(self) -> None:
        for field in (
            "container_mass",
            "container_plus_moist_mass",
            "container_plus_dry_mass",
        ):
            assert CONTRACT.input_units[field] == "<mass_unit>"

    def test_selector_lists_every_supported_mass_unit(self) -> None:
        selector = CONTRACT.input_units["mass_unit"]
        for unit in units.SUPPORTED_MASS_UNITS:
            assert unit in selector

    def test_output_units_are_symbols(self) -> None:
        assert CONTRACT.output_units["water_content_percent"] == "%"
        assert CONTRACT.output_units["water_content_ratio"] == "1"
        assert CONTRACT.output_units["mass_water"] == "kg"


class TestOversizedIntegerInput:
    """A JSON integer has no size limit; a double does (V1).

    A mass written as an integer literal beyond the IEEE-754 range must be
    refused through the ordinary diagnostic mechanism. It must not raise, and
    it must not be clamped to a representable value.
    """

    @staticmethod
    def _document(mass: int) -> dict[str, Any]:
        return {
            "mass_unit": "g",
            "container_mass": 0,
            "container_plus_moist_mass": mass,
            "container_plus_dry_mass": 30,
        }

    def test_integer_beyond_the_double_range_is_refused(self) -> None:
        outcome = calculate(self._document(10**400))
        assert outcome.ok is False
        assert outcome.result is None
        assert "WC_VALUE_NOT_REPRESENTABLE" in _codes(outcome)

    def test_negative_integer_beyond_the_double_range_is_refused(self) -> None:
        outcome = calculate(self._document(-(10**400)))
        assert outcome.ok is False
        assert outcome.result is None
        assert "WC_VALUE_NOT_REPRESENTABLE" in _codes(outcome)

    def test_every_mass_field_is_checked(self) -> None:
        for field in ("container_mass", "container_plus_moist_mass", "container_plus_dry_mass"):
            document = {
                "mass_unit": "g",
                "container_mass": 10,
                "container_plus_moist_mass": 45,
                "container_plus_dry_mass": 30,
            }
            document[field] = 10**400
            outcome = calculate(document)
            assert outcome.result is None, field
            reported = [
                d.field for d in outcome.diagnostics if d.code == "WC_VALUE_NOT_REPRESENTABLE"
            ]
            assert field in reported

    def test_the_diagnostic_is_an_error_with_no_result(self) -> None:
        outcome = calculate(self._document(10**400))
        error = next(d for d in outcome.diagnostics if d.code == "WC_VALUE_NOT_REPRESENTABLE")
        assert error.severity is Severity.ERROR
        assert "1.8e308" in error.message

    def test_the_value_is_never_silently_clamped(self) -> None:
        # Refusal means no result, and the refused field leaves no trace step, so
        # nothing can be mistaken for a clamped copy of the input.
        outcome = calculate(self._document(10**400))
        assert outcome.result is None
        labels = [step["label"] for step in outcome.trace.to_dict()["steps"]]
        assert "container_plus_moist_mass" not in labels

    def test_large_representable_integers_still_compute(self) -> None:
        outcome = calculate(
            {
                "mass_unit": "g",
                "container_mass": 0,
                "container_plus_moist_mass": 10**20,
                "container_plus_dry_mass": 10**19,
            }
        )
        assert outcome.ok
        assert outcome.result is not None
        assert outcome.result.reported_percent == pytest.approx(900.0, rel=1e-12)

    def test_integers_and_the_equivalent_floats_agree(self) -> None:
        integers = calculate(
            {
                "mass_unit": "g",
                "container_mass": 10,
                "container_plus_moist_mass": 45,
                "container_plus_dry_mass": 30,
            }
        )
        floats = calculate(
            {
                "mass_unit": "g",
                "container_mass": 10.0,
                "container_plus_moist_mass": 45.0,
                "container_plus_dry_mass": 30.0,
            }
        )
        assert integers.ok
        assert floats.ok
        assert integers.result is not None
        assert floats.result is not None
        assert integers.result.to_dict() == floats.result.to_dict()


class TestHighWaterThresholdPolicy:
    """The 100 % threshold is applied to the *reported* value (V3).

    The comparison and the number printed in the message are the same number, so
    a diagnostic can never read "100.0% exceeds 100%". A value that is genuinely
    above the threshold once reported is still flagged.
    """

    @staticmethod
    def _outcome(container_plus_moist_mass: float) -> Any:
        return calculate(
            {
                "mass_unit": "g",
                "container_mass": 10.0,
                "container_plus_moist_mass": container_plus_moist_mass,
                "container_plus_dry_mass": 30.0,
            }
        )

    def test_immediately_below_the_threshold_is_silent(self) -> None:
        outcome = self._outcome(49.98)  # 99.9 %
        assert outcome.result is not None
        assert outcome.result.reported_percent == pytest.approx(99.9, rel=1e-12)
        assert "WC_HIGH_WATER_CONTENT" not in _codes(outcome)

    def test_nominal_one_hundred_percent_is_silent(self) -> None:
        outcome = self._outcome(50.0)  # exactly 100 % on paper
        assert outcome.result is not None
        # The binary artefact is still visible in the full-precision value...
        assert outcome.result.water_content_percent > 100.0
        # ...but the reported value is 100.0, so there is nothing to warn about.
        assert outcome.result.reported_percent == 100.0
        assert "WC_HIGH_WATER_CONTENT" not in _codes(outcome)

    def test_a_value_that_rounds_down_to_one_hundred_is_silent(self) -> None:
        outcome = self._outcome(50.006)  # 100.03 % -> reports 100.0
        assert outcome.result is not None
        assert outcome.result.reported_percent == 100.0
        assert "WC_HIGH_WATER_CONTENT" not in _codes(outcome)

    def test_a_value_that_rounds_up_above_one_hundred_warns(self) -> None:
        outcome = self._outcome(50.012)  # 100.06 % -> reports 100.1
        assert outcome.result is not None
        assert outcome.result.reported_percent == 100.1
        assert "WC_HIGH_WATER_CONTENT" in _codes(outcome)

    def test_immediately_above_the_threshold_warns(self) -> None:
        outcome = self._outcome(50.02)  # 100.1 %
        assert outcome.result is not None
        assert outcome.result.reported_percent == 100.1
        assert "WC_HIGH_WATER_CONTENT" in _codes(outcome)

    def test_the_message_quotes_the_reported_value(self) -> None:
        outcome = self._outcome(50.02)
        message = next(d.message for d in outcome.diagnostics if d.code == "WC_HIGH_WATER_CONTENT")
        assert "100.1%" in message
        assert "exceeds 100%" in message

    def test_a_clearly_wet_specimen_still_warns(self) -> None:
        outcome = self._outcome(90.0)  # 300 %
        assert outcome.result is not None
        assert outcome.result.reported_percent == pytest.approx(300.0, rel=1e-12)
        assert "WC_HIGH_WATER_CONTENT" in _codes(outcome)
