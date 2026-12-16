"""Specific-gravity procedure: model, refusals, diagnostics and determinism.

The scientific choices behind the tests are recorded in
``docs/adr/0003-specific-gravity-method.md``; the reference cases and their
provenance in ``docs/verification/specific_gravity.md``.
"""

from __future__ import annotations

import dataclasses
import itertools
import json
import math
import re
from pathlib import Path
from typing import Any

import pytest

from stratalab.core import units
from stratalab.core.contract import ClauseReviewStatus
from stratalab.core.diagnostics import Severity
from stratalab.core.references.registry import registry
from stratalab.core.rounding import round_half_up
from stratalab.procedures import specific_gravity as module
from stratalab.procedures.specific_gravity import (
    CONTRACT,
    METHOD_MOIST,
    METHOD_OVEN_DRY,
    PROCEDURE_ID,
    PROCEDURE_VERSION,
    REPORTED_DECIMALS,
    SUPPORTED_METHODS,
    TYPICAL_MAX_SPECIFIC_GRAVITY,
    TYPICAL_MIN_SPECIFIC_GRAVITY,
    WATER_DENSITY_AT_REFERENCE_KG_M3,
    calculate,
    water_density_kg_m3,
)
from stratalab.serialization import build_output, dump_document

_OVEN_DRY: dict[str, Any] = {
    "method": METHOD_OVEN_DRY,
    "mass_unit": "g",
    "dry_soil_mass": 25.0,
    "pycnometer_water_mass": 650.0,
    "pycnometer_soil_water_mass": 665.625,
    "test_temperature_celsius": 20.0,
}

_MOIST: dict[str, Any] = {
    "method": METHOD_MOIST,
    "mass_unit": "g",
    "moist_soil_mass": 31.25,
    "water_content_percent": 25.0,
    "pycnometer_water_mass": 650.0,
    "pycnometer_soil_water_mass": 665.625,
    "test_temperature_celsius": 20.0,
}


def _codes(outcome: Any) -> list[str]:
    return [diagnostic.code for diagnostic in outcome.diagnostics]


def _without(document: dict[str, Any], *fields: str) -> dict[str, Any]:
    return {key: value for key, value in document.items() if key not in fields}


def _kell_water_density(temperature_celsius: float) -> float:
    """Density of water from the Kell (1975) relation, an independent fit.

    Used only as an independent cross-check of the density relation that the
    procedure uses. The two are different published functional forms fitted to
    different data, so agreement is evidence and not a tautology.
    """
    t = temperature_celsius
    numerator = (
        999.83952
        + 16.945176 * t
        - 7.9870401e-3 * t**2
        - 46.170461e-6 * t**3
        + 105.56302e-9 * t**4
        - 280.54253e-12 * t**5
    )
    return numerator / (1.0 + 16.879850e-3 * t)


class TestWaterDensity:
    """The water-density relation is smooth, in range, and reproduces known values."""

    def test_density_at_the_reference_temperature(self) -> None:
        assert water_density_kg_m3(20.0) == WATER_DENSITY_AT_REFERENCE_KG_M3
        assert water_density_kg_m3(20.0) == pytest.approx(998.207, abs=0.001)

    def test_density_near_its_maximum(self) -> None:
        assert water_density_kg_m3(4.0) == pytest.approx(999.975, abs=0.01)

    @pytest.mark.parametrize("temperature", [0.0, 4.0, 10.0, 15.0, 20.0, 25.0, 30.0, 40.0])
    def test_agrees_with_an_independent_published_relation(self, temperature: float) -> None:
        assert water_density_kg_m3(temperature) == pytest.approx(
            _kell_water_density(temperature), rel=5e-6
        )

    def test_decreases_from_the_maximum_to_the_top_of_the_range(self) -> None:
        densities = [water_density_kg_m3(float(t)) for t in range(4, 41)]
        assert all(later < earlier for earlier, later in itertools.pairwise(densities))

    def test_the_relation_is_not_the_constant_one_thousand(self) -> None:
        # 1000 kg/m3 would be wrong by about 0.18 %, which is larger than the
        # reporting precision of the result.
        assert water_density_kg_m3(20.0) < 999.0
        assert water_density_kg_m3(40.0) < 993.0


class TestModel:
    """The mass balance, the derived dry mass, and the temperature correction."""

    def test_exact_quartz_case(self, load_fixture: Any) -> None:
        outcome = calculate(load_fixture("sg_oven_dry_g.json"))
        assert outcome.ok
        assert outcome.result is not None
        assert outcome.result.specific_gravity_at_test_temperature == pytest.approx(
            8.0 / 3.0, rel=1e-12
        )
        assert outcome.result.reported_specific_gravity == 2.67

    def test_masses_are_reported_in_kilograms(self, load_fixture: Any) -> None:
        outcome = calculate(load_fixture("sg_oven_dry_g.json"))
        assert outcome.result is not None
        assert outcome.result.mass_dry_soil_kg == pytest.approx(0.025, rel=1e-12)
        assert outcome.result.mass_pycnometer_water_kg == pytest.approx(0.650, rel=1e-12)
        assert outcome.result.mass_displaced_water_kg == pytest.approx(0.009375, rel=1e-12)
        assert outcome.result.input_mass_unit == "g"

    def test_moist_route_derives_the_dry_mass(self, load_fixture: Any) -> None:
        outcome = calculate(load_fixture("sg_moist_g.json"))
        assert outcome.result is not None
        assert outcome.result.method == METHOD_MOIST
        assert outcome.result.mass_dry_soil_kg == pytest.approx(0.025, rel=1e-15)
        assert outcome.result.mass_moist_soil_kg == pytest.approx(0.03125, rel=1e-15)
        assert outcome.result.water_content_percent == 25.0

    def test_oven_dry_route_leaves_the_moist_fields_empty(self, load_fixture: Any) -> None:
        outcome = calculate(load_fixture("sg_oven_dry_g.json"))
        assert outcome.result is not None
        assert outcome.result.method == METHOD_OVEN_DRY
        assert outcome.result.mass_moist_soil_kg is None
        assert outcome.result.water_content_percent is None

    def test_both_routes_agree_for_the_same_solids(self, load_fixture: Any) -> None:
        """The specimen's own water cancels from the mass balance."""
        dry = calculate(load_fixture("sg_oven_dry_g.json"))
        moist = calculate(load_fixture("sg_moist_g.json"))
        assert dry.result is not None
        assert moist.result is not None
        assert moist.result.mass_displaced_water_kg == pytest.approx(
            dry.result.mass_displaced_water_kg, rel=1e-15
        )
        assert moist.result.specific_gravity_20c == pytest.approx(
            dry.result.specific_gravity_20c, rel=1e-12
        )
        assert moist.result.reported_specific_gravity == dry.result.reported_specific_gravity

    def test_kilogram_input_gives_the_same_result(self, load_fixture: Any) -> None:
        grams = calculate(load_fixture("sg_oven_dry_g.json"))
        kilograms = calculate(
            {
                **load_fixture("sg_oven_dry_g.json"),
                "mass_unit": "kg",
                "dry_soil_mass": 0.025,
                "pycnometer_water_mass": 0.65,
                "pycnometer_soil_water_mass": 0.665625,
            }
        )
        assert grams.result is not None
        assert kilograms.result is not None
        assert kilograms.result.specific_gravity_20c == pytest.approx(
            grams.result.specific_gravity_20c, rel=1e-12
        )
        assert kilograms.result.reported_specific_gravity == grams.result.reported_specific_gravity

    def test_result_reproduces_the_definition_of_specific_gravity(self) -> None:
        """Gs(20) must equal rho_solids / rho_water(20), computed from volumes."""
        outcome = calculate(_OVEN_DRY)
        assert outcome.result is not None
        displaced_volume_m3 = outcome.result.mass_displaced_water_kg / (
            outcome.result.water_density_kg_m3
        )
        solids_density = outcome.result.mass_dry_soil_kg / displaced_volume_m3
        assert outcome.result.specific_gravity_20c == pytest.approx(
            solids_density / WATER_DENSITY_AT_REFERENCE_KG_M3, rel=1e-12
        )

    def test_correction_factor_is_exactly_one_at_the_reference_temperature(self) -> None:
        outcome = calculate(_OVEN_DRY)
        assert outcome.result is not None
        assert outcome.result.temperature_correction_factor == 1.0
        assert outcome.result.specific_gravity_20c == (
            outcome.result.specific_gravity_at_test_temperature
        )

    def test_correction_is_upward_below_the_reference_temperature(self) -> None:
        outcome = calculate({**_OVEN_DRY, "test_temperature_celsius": 15.0})
        assert outcome.result is not None
        assert outcome.result.temperature_correction_factor > 1.0
        assert outcome.result.specific_gravity_20c > (
            outcome.result.specific_gravity_at_test_temperature
        )

    def test_correction_is_downward_above_the_reference_temperature(self) -> None:
        outcome = calculate({**_OVEN_DRY, "test_temperature_celsius": 25.0})
        assert outcome.result is not None
        assert outcome.result.temperature_correction_factor < 1.0
        assert outcome.result.specific_gravity_20c < (
            outcome.result.specific_gravity_at_test_temperature
        )

    def test_correction_is_not_inverted(self) -> None:
        """A 15 degC determination must not be scaled down, nor a 25 degC one up."""
        cold = calculate({**_OVEN_DRY, "test_temperature_celsius": 15.0})
        warm = calculate({**_OVEN_DRY, "test_temperature_celsius": 25.0})
        assert cold.result is not None
        assert warm.result is not None
        assert cold.result.specific_gravity_20c > cold.result.specific_gravity_at_test_temperature
        assert warm.result.specific_gravity_20c < warm.result.specific_gravity_at_test_temperature

    def test_corrected_value_matches_its_closed_form(self) -> None:
        temperature = 31.0
        outcome = calculate({**_OVEN_DRY, "test_temperature_celsius": temperature})
        assert outcome.result is not None
        expected = (
            outcome.result.mass_dry_soil_kg
            * water_density_kg_m3(temperature)
            / (outcome.result.mass_displaced_water_kg * WATER_DENSITY_AT_REFERENCE_KG_M3)
        )
        assert outcome.result.specific_gravity_20c == pytest.approx(expected, rel=1e-12)

    def test_metadata_is_echoed(self, load_fixture: Any) -> None:
        outcome = calculate(load_fixture("sg_oven_dry_g.json"))
        assert outcome.result is not None
        assert outcome.result.sample_id == "BH-01/S1"
        assert outcome.result.notes is not None
        assert "pycnometer" in outcome.result.notes

    def test_reported_precision_is_not_borrowed_from_water_content(self) -> None:
        from stratalab.procedures import water_content

        assert REPORTED_DECIMALS == 2
        assert water_content.REPORTED_DECIMALS == 1
        assert REPORTED_DECIMALS != water_content.REPORTED_DECIMALS


class TestRoundings:
    """Rounding is applied once, to the reported value only."""

    def test_reported_value_is_the_rounded_corrected_value(self, load_fixture: Any) -> None:
        outcome = calculate(load_fixture("sg_oven_dry_g.json"))
        assert outcome.result is not None
        assert outcome.result.reported_decimals == REPORTED_DECIMALS
        assert outcome.result.reported_specific_gravity == round_half_up(
            outcome.result.specific_gravity_20c, REPORTED_DECIMALS
        )

    def test_full_precision_is_retained_alongside_the_reported_value(self) -> None:
        outcome = calculate(_OVEN_DRY)
        assert outcome.result is not None
        assert outcome.result.specific_gravity_20c != outcome.result.reported_specific_gravity
        assert outcome.result.specific_gravity_20c == pytest.approx(8.0 / 3.0, rel=1e-12)

    def test_a_tie_at_the_third_decimal_rounds_away_from_zero(self) -> None:
        """Gs = 2.665 exactly, in binary-exact kilogram masses, reports as 2.67."""
        outcome = calculate(
            {
                "method": METHOD_OVEN_DRY,
                "mass_unit": "kg",
                "dry_soil_mass": 0.66625,
                "pycnometer_water_mass": 1.0,
                "pycnometer_soil_water_mass": 1.41625,
                "test_temperature_celsius": 20.0,
            }
        )
        assert outcome.result is not None
        assert outcome.result.mass_displaced_water_kg == 0.25
        assert outcome.result.specific_gravity_20c == 2.665
        assert outcome.result.reported_specific_gravity == 2.67

    def test_rounding_failure_is_reported_as_a_diagnostic(
        self, monkeypatch: pytest.MonkeyPatch, load_fixture: Any
    ) -> None:
        def refuse(value: float, decimals: int) -> float:
            raise module.RoundingError("simulated failure")

        monkeypatch.setattr(module, "round_half_up", refuse)
        outcome = calculate(load_fixture("sg_oven_dry_g.json"))
        assert not outcome.ok
        assert outcome.result is None
        assert _codes(outcome) == ["SG_REPORTED_VALUE_NOT_REPRESENTABLE"]


class TestTrace:
    """The trace must let a third party recompute the reported value."""

    def test_trace_records_every_step_in_order(self, load_fixture: Any) -> None:
        outcome = calculate(load_fixture("sg_oven_dry_g.json"))
        labels = [step.label for step in outcome.trace.steps]
        assert labels == [
            "dry_soil_mass",
            "pycnometer_water_mass",
            "pycnometer_soil_water_mass",
            "test_temperature_celsius",
            "water_density_at_test_temperature",
            "water_density_at_20c",
            "displaced_water_mass",
            "specific_gravity_at_test_temperature",
            "temperature_correction_factor",
            "specific_gravity_20c",
            "reported_specific_gravity",
        ]

    def test_trace_steps_are_numbered_from_one_without_gaps(self, load_fixture: Any) -> None:
        outcome = calculate(load_fixture("sg_moist_g.json"))
        numbers = [step.step for step in outcome.trace.steps]
        assert numbers == list(range(1, len(numbers) + 1))

    def test_moist_trace_records_the_derived_dry_mass(self, load_fixture: Any) -> None:
        outcome = calculate(load_fixture("sg_moist_g.json"))
        by_label = {step.label: step for step in outcome.trace.steps}
        assert "moist_soil_mass" in by_label
        assert by_label["water_content_percent"].unit == "%"
        assert by_label["dry_soil_mass"].expression == "m(moist specimen) / (1 + w/100)"
        assert by_label["dry_soil_mass"].value == pytest.approx(0.025, rel=1e-15)

    def test_trace_is_recomputable(self, load_fixture: Any) -> None:
        outcome = calculate(load_fixture("sg_oven_dry_g.json"))
        assert outcome.result is not None
        by_label = {step.label: step.value for step in outcome.trace.steps}
        recomputed_displaced = (
            by_label["dry_soil_mass"]
            + by_label["pycnometer_water_mass"]
            - by_label["pycnometer_soil_water_mass"]
        )
        assert recomputed_displaced == by_label["displaced_water_mass"]
        recomputed = (
            by_label["dry_soil_mass"]
            / recomputed_displaced
            * by_label["temperature_correction_factor"]
        )
        assert recomputed == pytest.approx(outcome.result.specific_gravity_20c, rel=1e-12)
        assert by_label["reported_specific_gravity"] == outcome.result.reported_specific_gravity

    def test_trace_records_the_water_density_at_both_temperatures(self) -> None:
        outcome = calculate({**_OVEN_DRY, "test_temperature_celsius": 25.0})
        assert outcome.result is not None
        by_label = {step.label: step.value for step in outcome.trace.steps}
        assert by_label["water_density_at_test_temperature"] == pytest.approx(997.047, abs=0.01)
        assert by_label["water_density_at_20c"] == WATER_DENSITY_AT_REFERENCE_KG_M3
        assert by_label["temperature_correction_factor"] == pytest.approx(
            by_label["water_density_at_test_temperature"] / by_label["water_density_at_20c"],
            rel=1e-15,
        )

    def test_recorded_input_is_preserved_in_the_trace(self, load_fixture: Any) -> None:
        document = load_fixture("sg_oven_dry_g.json")
        outcome = calculate(document)
        first = outcome.trace.steps[0]
        assert first.source == f"{document['dry_soil_mass']!r} g"

    def test_computed_steps_carry_no_source(self, load_fixture: Any) -> None:
        outcome = calculate(load_fixture("sg_oven_dry_g.json"))
        by_label = {step.label: step for step in outcome.trace.steps}
        assert by_label["specific_gravity_20c"].source is None

    def test_rejected_document_keeps_the_trace_but_no_result(self) -> None:
        outcome = calculate({**_OVEN_DRY, "pycnometer_soil_water_mass": 690.0})
        assert not outcome.ok
        assert outcome.trace.steps
        assert outcome.trace.procedure_id == PROCEDURE_ID
        assert outcome.trace.procedure_version == PROCEDURE_VERSION


class TestRefusals:
    """Every refusal is an ERROR with a stable code and no result."""

    def test_missing_method_is_refused(self) -> None:
        outcome = calculate(_without(_OVEN_DRY, "method"))
        assert not outcome.ok
        assert "SG_METHOD_MISSING" in _codes(outcome)

    def test_non_string_method_is_refused(self) -> None:
        outcome = calculate({**_OVEN_DRY, "method": 1})
        assert not outcome.ok
        assert _codes(outcome) == ["SG_METHOD_NOT_STRING"]

    def test_unknown_method_is_refused_and_lists_the_supported_routes(self) -> None:
        outcome = calculate({**_OVEN_DRY, "method": "d854-method-a"})
        assert not outcome.ok
        assert _codes(outcome) == ["SG_METHOD_UNSUPPORTED"]
        message = outcome.diagnostics[0].message
        assert METHOD_OVEN_DRY in message
        assert METHOD_MOIST in message

    def test_missing_mass_unit_is_refused(self) -> None:
        outcome = calculate(_without(_OVEN_DRY, "mass_unit"))
        assert not outcome.ok
        assert "SG_MASS_UNIT_MISSING" in _codes(outcome)

    def test_non_string_mass_unit_is_refused(self) -> None:
        outcome = calculate({**_OVEN_DRY, "mass_unit": 1})
        assert not outcome.ok
        assert "SG_MASS_UNIT_NOT_STRING" in _codes(outcome)

    @pytest.mark.parametrize("bad_unit", ["m", "K", "G", "banana", "kg m", ""])
    def test_incompatible_or_unknown_mass_unit_is_refused(self, bad_unit: str) -> None:
        outcome = calculate({**_OVEN_DRY, "mass_unit": bad_unit})
        assert not outcome.ok
        assert "SG_MASS_UNIT_INVALID" in _codes(outcome)

    def test_a_same_dimension_alias_is_converted_not_refused(self) -> None:
        """A mass measured in 'gram' is the same dimension as 'g': convert it."""
        in_grams = calculate(_OVEN_DRY)
        spelled_out = calculate({**_OVEN_DRY, "mass_unit": "gram"})
        assert spelled_out.ok
        assert spelled_out.result is not None
        assert in_grams.result is not None
        assert spelled_out.result.specific_gravity_20c == pytest.approx(
            in_grams.result.specific_gravity_20c, rel=1e-15
        )

    @pytest.mark.parametrize(
        "field",
        [
            "dry_soil_mass",
            "pycnometer_water_mass",
            "pycnometer_soil_water_mass",
            "test_temperature_celsius",
        ],
    )
    def test_missing_field_is_refused_and_named(self, field: str) -> None:
        outcome = calculate(_without(_OVEN_DRY, field))
        assert not outcome.ok
        missing = [d for d in outcome.diagnostics if d.code == "SG_FIELD_MISSING"]
        assert [d.field for d in missing] == [field]

    def test_missing_water_content_is_refused_for_the_moist_route(self) -> None:
        outcome = calculate(_without(_MOIST, "water_content_percent"))
        assert not outcome.ok
        missing = [d for d in outcome.diagnostics if d.code == "SG_FIELD_MISSING"]
        assert [d.field for d in missing] == ["water_content_percent"]

    def test_missing_moist_mass_is_refused_for_the_moist_route(self) -> None:
        outcome = calculate(_without(_MOIST, "moist_soil_mass"))
        assert not outcome.ok
        missing = [d for d in outcome.diagnostics if d.code == "SG_FIELD_MISSING"]
        assert [d.field for d in missing] == ["moist_soil_mass"]

    @pytest.mark.parametrize("bad_value", ["25.0", None, [25.0], {"value": 25.0}])
    def test_non_numeric_value_is_refused(self, bad_value: Any) -> None:
        outcome = calculate({**_OVEN_DRY, "dry_soil_mass": bad_value})
        assert not outcome.ok
        assert "SG_VALUE_NOT_NUMERIC" in _codes(outcome)

    def test_boolean_is_not_a_number(self) -> None:
        outcome = calculate({**_OVEN_DRY, "dry_soil_mass": True})
        assert not outcome.ok
        assert _codes(outcome) == ["SG_VALUE_NOT_NUMERIC"]

    @pytest.mark.parametrize("bad_value", [math.nan, math.inf, -math.inf])
    def test_non_finite_value_is_refused(self, bad_value: float) -> None:
        outcome = calculate({**_OVEN_DRY, "pycnometer_water_mass": bad_value})
        assert not outcome.ok
        assert "SG_VALUE_NOT_FINITE" in _codes(outcome)

    @pytest.mark.parametrize("bad_value", [math.nan, math.inf])
    def test_non_finite_temperature_is_refused(self, bad_value: float) -> None:
        outcome = calculate({**_OVEN_DRY, "test_temperature_celsius": bad_value})
        assert not outcome.ok
        assert "SG_VALUE_NOT_FINITE" in _codes(outcome)

    def test_integer_beyond_the_double_range_is_refused(self) -> None:
        outcome = calculate({**_OVEN_DRY, "dry_soil_mass": 10**400})
        assert not outcome.ok
        assert _codes(outcome) == ["SG_VALUE_NOT_REPRESENTABLE"]

    def test_mass_that_overflows_on_conversion_is_refused(self) -> None:
        outcome = calculate({**_OVEN_DRY, "mass_unit": "t", "dry_soil_mass": 1e306})
        assert not outcome.ok
        assert _codes(outcome) == ["SG_MASS_NOT_REPRESENTABLE"]

    def test_negative_mass_is_refused(self) -> None:
        outcome = calculate({**_OVEN_DRY, "dry_soil_mass": -25.0})
        assert not outcome.ok
        assert _codes(outcome) == ["SG_NEGATIVE_MASS"]

    def test_zero_mass_is_refused(self) -> None:
        outcome = calculate({**_OVEN_DRY, "pycnometer_water_mass": 0.0})
        assert not outcome.ok
        assert _codes(outcome) == ["SG_ZERO_MASS"]

    def test_negative_water_content_is_refused(self) -> None:
        outcome = calculate({**_MOIST, "water_content_percent": -5.0})
        assert not outcome.ok
        assert _codes(outcome) == ["SG_WATER_CONTENT_NEGATIVE"]

    @pytest.mark.parametrize("temperature", [-0.1, 40.1, -273.15, 100.0])
    def test_temperature_outside_the_supported_interval_is_refused(
        self, temperature: float
    ) -> None:
        outcome = calculate({**_OVEN_DRY, "test_temperature_celsius": temperature})
        assert not outcome.ok
        assert _codes(outcome) == ["SG_TEMPERATURE_OUT_OF_RANGE"]
        message = outcome.diagnostics[0].message
        assert "extrapolated" in message

    @pytest.mark.parametrize("temperature", [0.0, 40.0])
    def test_temperature_interval_bounds_are_supported(self, temperature: float) -> None:
        outcome = calculate({**_OVEN_DRY, "test_temperature_celsius": temperature})
        assert outcome.ok
        assert outcome.result is not None

    def test_physically_impossible_masses_are_refused(self, load_fixture: Any) -> None:
        outcome = calculate(load_fixture("sg_rejected_impossible.json"))
        assert not outcome.ok
        assert outcome.result is None
        assert _codes(outcome) == ["SG_DISPLACED_WATER_NOT_POSITIVE"]

    def test_equal_pycnometer_masses_are_refused(self) -> None:
        """No water displaced means no volume of solids: impossible."""
        outcome = calculate({**_OVEN_DRY, "pycnometer_soil_water_mass": 675.0})
        assert not outcome.ok
        assert _codes(outcome) == ["SG_DISPLACED_WATER_NOT_POSITIVE"]

    def test_overflow_of_the_mass_balance_is_refused_not_raised(self) -> None:
        outcome = calculate(
            {
                "method": METHOD_OVEN_DRY,
                "mass_unit": "t",
                "dry_soil_mass": 1e305,
                "pycnometer_water_mass": 1e305,
                "pycnometer_soil_water_mass": 1e305,
                "test_temperature_celsius": 20.0,
            }
        )
        assert not outcome.ok
        assert _codes(outcome) == ["SG_DISPLACED_WATER_NOT_FINITE"]

    def test_a_refused_balance_leaves_no_non_finite_value_anywhere(self) -> None:
        document = {
            "method": METHOD_OVEN_DRY,
            "mass_unit": "t",
            "dry_soil_mass": 1e305,
            "pycnometer_water_mass": 1e305,
            "pycnometer_soil_water_mass": 1e305,
            "test_temperature_celsius": 20.0,
        }
        outcome = calculate(document)
        assert all(math.isfinite(step.value) for step in outcome.trace.steps)
        rendered = dump_document(build_output(document, outcome, CONTRACT))
        assert "Infinity" not in rendered
        assert "NaN" not in rendered
        assert json.loads(rendered)["status"] == "rejected"

    def test_non_mapping_document_raises(self) -> None:
        with pytest.raises(TypeError):
            calculate([1, 2, 3])  # type: ignore[arg-type]

    def test_a_refusal_never_carries_a_result(self) -> None:
        for document in (
            _without(_OVEN_DRY, "method"),
            {**_OVEN_DRY, "mass_unit": "m"},
            {**_OVEN_DRY, "dry_soil_mass": math.nan},
            {**_OVEN_DRY, "pycnometer_soil_water_mass": 690.0},
        ):
            outcome = calculate(document)
            assert outcome.result is None
            assert outcome.to_dict()["status"] == "rejected"


class TestDiagnosticsFollowTheContract:
    """The note about clause review is generated from the contract, not hard-coded."""

    def test_note_is_present_while_the_clauses_are_unreviewed(self, load_fixture: Any) -> None:
        outcome = calculate(load_fixture("sg_oven_dry_g.json"))
        assert "SG_STANDARD_CLAUSES_NOT_REVIEWED" in _codes(outcome)

    def test_note_disappears_once_the_clauses_have_been_reviewed(
        self, monkeypatch: pytest.MonkeyPatch, load_fixture: Any
    ) -> None:
        reviewed = dataclasses.replace(CONTRACT, clause_review_status=ClauseReviewStatus.COMPLETE)
        monkeypatch.setattr(module, "CONTRACT", reviewed)
        outcome = module.calculate(load_fixture("sg_oven_dry_g.json"))
        assert "SG_STANDARD_CLAUSES_NOT_REVIEWED" not in _codes(outcome)


class TestWarnings:
    """Unusual but possible inputs produce a result and a warning."""

    def test_value_above_the_typical_band_warns(self, load_fixture: Any) -> None:
        outcome = calculate(load_fixture("sg_outside_range.json"))
        assert outcome.ok
        assert outcome.result is not None
        assert outcome.result.reported_specific_gravity == 3.75
        assert "SG_OUTSIDE_TYPICAL_RANGE" in _codes(outcome)

    def test_value_below_the_typical_band_warns(self) -> None:
        outcome = calculate({**_OVEN_DRY, "pycnometer_soil_water_mass": 665.0})
        assert outcome.ok
        assert outcome.result is not None
        assert outcome.result.reported_specific_gravity == 2.5
        assert "SG_OUTSIDE_TYPICAL_RANGE" in _codes(outcome)

    def test_a_typical_value_is_silent(self, load_fixture: Any) -> None:
        outcome = calculate(load_fixture("sg_oven_dry_g.json"))
        assert "SG_OUTSIDE_TYPICAL_RANGE" not in _codes(outcome)
        assert all(d.severity is not Severity.WARNING for d in outcome.diagnostics)

    def test_warnings_do_not_block_the_result(self, load_fixture: Any) -> None:
        outcome = calculate(load_fixture("sg_outside_range.json"))
        severities = {diagnostic.severity for diagnostic in outcome.diagnostics}
        assert Severity.WARNING in severities
        assert Severity.ERROR not in severities

    def test_warning_message_quotes_the_reported_value(self, load_fixture: Any) -> None:
        outcome = calculate(load_fixture("sg_outside_range.json"))
        warning = next(d for d in outcome.diagnostics if d.code == "SG_OUTSIDE_TYPICAL_RANGE")
        assert "3.75" in warning.message

    def test_oven_dry_route_flags_a_recorded_moist_mass(self) -> None:
        outcome = calculate({**_OVEN_DRY, "moist_soil_mass": 31.25})
        assert outcome.ok
        flagged = [d for d in outcome.diagnostics if d.code == "SG_FIELD_NOT_USED_BY_METHOD"]
        assert [d.field for d in flagged] == ["moist_soil_mass"]
        assert "dry_soil_mass" in flagged[0].message
        assert outcome.result is not None
        assert outcome.result.mass_moist_soil_kg is None

    def test_oven_dry_route_flags_a_recorded_water_content(self) -> None:
        outcome = calculate({**_OVEN_DRY, "water_content_percent": 25.0})
        assert outcome.ok
        assert "SG_FIELD_NOT_USED_BY_METHOD" in _codes(outcome)

    def test_moist_route_flags_a_recorded_dry_mass(self) -> None:
        outcome = calculate({**_MOIST, "dry_soil_mass": 25.0})
        assert outcome.ok
        flagged = [d for d in outcome.diagnostics if d.code == "SG_FIELD_NOT_USED_BY_METHOD"]
        assert [d.field for d in flagged] == ["dry_soil_mass"]
        assert "moist_soil_mass" in flagged[0].message

    def test_the_flagged_field_does_not_change_the_result(self) -> None:
        plain = calculate(_OVEN_DRY)
        flagged = calculate({**_OVEN_DRY, "moist_soil_mass": 31.25})
        assert plain.result is not None
        assert flagged.result is not None
        assert flagged.result.specific_gravity_20c == plain.result.specific_gravity_20c


class TestTypicalBandIsNotALimit:
    """The published band is a flag, never an acceptance limit."""

    def test_just_inside_the_lower_bound_is_silent(self) -> None:
        outcome = calculate(
            {**_OVEN_DRY, "dry_soil_mass": 26.0, "pycnometer_soil_water_mass": 666.0}
        )
        assert outcome.result is not None
        assert outcome.result.reported_specific_gravity == pytest.approx(
            TYPICAL_MIN_SPECIFIC_GRAVITY, abs=1e-9
        )
        assert "SG_OUTSIDE_TYPICAL_RANGE" not in _codes(outcome)

    def test_just_inside_the_upper_bound_is_silent(self) -> None:
        outcome = calculate(
            {**_OVEN_DRY, "dry_soil_mass": 29.0, "pycnometer_soil_water_mass": 669.0}
        )
        assert outcome.result is not None
        assert outcome.result.reported_specific_gravity == pytest.approx(
            TYPICAL_MAX_SPECIFIC_GRAVITY, abs=1e-9
        )
        assert "SG_OUTSIDE_TYPICAL_RANGE" not in _codes(outcome)

    @pytest.mark.parametrize(
        ("dry_mass", "pycnometer_soil_water_mass", "expected"),
        [(25.9, 665.9, 2.59), (29.1, 669.1, 2.91)],
    )
    def test_just_outside_the_band_warns_and_still_computes(
        self, dry_mass: float, pycnometer_soil_water_mass: float, expected: float
    ) -> None:
        outcome = calculate(
            {
                **_OVEN_DRY,
                "dry_soil_mass": dry_mass,
                "pycnometer_soil_water_mass": pycnometer_soil_water_mass,
            }
        )
        assert outcome.ok
        assert outcome.result is not None
        assert outcome.result.reported_specific_gravity == pytest.approx(expected, abs=1e-9)
        assert "SG_OUTSIDE_TYPICAL_RANGE" in _codes(outcome)

    def test_an_absurdly_dense_solid_is_still_reported(self) -> None:
        """A tiny displaced mass is low precision, not an error."""
        outcome = calculate({**_OVEN_DRY, "pycnometer_soil_water_mass": 674.0})
        assert outcome.ok
        assert outcome.result is not None
        assert outcome.result.reported_specific_gravity > 4.0
        assert "SG_OUTSIDE_TYPICAL_RANGE" in _codes(outcome)


class TestDeterminism:
    """The same input must always produce byte-identical output."""

    def test_one_hundred_runs_are_identical(self, load_fixture: Any) -> None:
        document = load_fixture("sg_oven_dry_g.json")
        rendered = {
            dump_document(build_output(document, calculate(document), CONTRACT)) for _ in range(100)
        }
        assert len(rendered) == 1

    def test_procedure_identity_is_stable(self, load_fixture: Any) -> None:
        outcome = calculate(load_fixture("sg_oven_dry_g.json"))
        assert outcome.procedure_id == PROCEDURE_ID
        assert outcome.procedure_version == PROCEDURE_VERSION
        assert outcome.trace.procedure_id == PROCEDURE_ID

    def test_metadata_does_not_change_the_number(self, load_fixture: Any) -> None:
        document = load_fixture("sg_oven_dry_g.json")
        bare = _without(document, "sample_id", "notes")
        assert (
            calculate(document).to_dict()["result"]["specific_gravity_20c"]
            == (calculate(bare).to_dict()["result"]["specific_gravity_20c"])
        )


class TestSerialisation:
    """The outcome document is well formed, in both states, and strict JSON."""

    def test_success_document(self, load_fixture: Any) -> None:
        document = load_fixture("sg_oven_dry_g.json")
        payload = build_output(document, calculate(document), CONTRACT)
        assert payload["status"] == "ok"
        assert payload["result"]["reported_specific_gravity"] == 2.67
        assert payload["result"]["method"] == METHOD_OVEN_DRY
        assert payload["conformance_note"]

    def test_refusal_document_carries_no_result(self, load_fixture: Any) -> None:
        document = load_fixture("sg_rejected_impossible.json")
        payload = build_output(document, calculate(document), CONTRACT)
        assert payload["status"] == "rejected"
        assert payload["result"] is None
        assert payload["diagnostics"]

    def test_outcome_can_serialise_itself(self, load_fixture: Any) -> None:
        payload = calculate(load_fixture("sg_moist_g.json")).to_dict()
        assert payload["status"] == "ok"
        assert payload["result"] is not None
        assert payload["trace"]["steps"]

    def test_documents_are_strict_json(self, load_fixture: Any) -> None:
        for fixture in (
            "sg_oven_dry_g.json",
            "sg_outside_range.json",
            "sg_rejected_impossible.json",
        ):
            document = load_fixture(fixture)
            rendered = dump_document(build_output(document, calculate(document), CONTRACT))
            assert "NaN" not in rendered
            assert "Infinity" not in rendered
            json.loads(rendered)

    def test_the_cited_standard_is_resolved_with_its_review_state(self, load_fixture: Any) -> None:
        document = load_fixture("sg_oven_dry_g.json")
        payload = build_output(document, calculate(document), CONTRACT)
        standard = next(r for r in payload["references"] if r["id"] == "astm-d854-23")
        assert standard["clause_review"] == "not_reviewed"
        assert standard["edition_status"] == "not_verified"
        assert payload["conformance_note"].startswith("This output is a calculation aid")

    def test_the_generated_statement_does_not_overclaim(self, load_fixture: Any) -> None:
        document = load_fixture("sg_oven_dry_g.json")
        payload = build_output(document, calculate(document), CONTRACT)
        note = payload["conformance_note"]
        assert "have not been reviewed" in note
        assert "Human review: not performed" in note
        assert "BENCHMARK_VERIFIED" in note


class TestContract:
    """The contract states the method, the precision and the limits honestly."""

    def test_identity(self) -> None:
        assert CONTRACT.procedure_id == PROCEDURE_ID == "specific_gravity"
        assert CONTRACT.procedure_version == PROCEDURE_VERSION

    def test_both_routes_are_named_in_the_contract(self) -> None:
        assert set(SUPPORTED_METHODS) == {METHOD_OVEN_DRY, METHOD_MOIST}
        assert CONTRACT.input_units["method"].find(METHOD_OVEN_DRY) > 0
        assert CONTRACT.input_units["method"].find(METHOD_MOIST) > 0
        assert METHOD_MOIST in CONTRACT.calculation_method

    def test_specific_gravity_is_dimensionless_in_the_contract(self) -> None:
        for field in (
            "specific_gravity_at_test_temperature",
            "specific_gravity_20c",
            "reported_specific_gravity",
            "temperature_correction_factor",
        ):
            assert CONTRACT.output_units[field] == "1"
        assert CONTRACT.output_units["water_density_kg_m3"] == "kg/m**3"
        assert CONTRACT.output_units["displaced_water_mass"] == units.CANONICAL_MASS_UNIT

    def test_every_mass_field_names_the_declared_unit(self) -> None:
        for field in (
            "dry_soil_mass",
            "moist_soil_mass",
            "pycnometer_water_mass",
            "pycnometer_soil_water_mass",
        ):
            assert "<mass_unit>" in CONTRACT.input_units[field]

    def test_the_selector_lists_every_supported_mass_unit(self) -> None:
        declared = CONTRACT.input_units["mass_unit"]
        for unit in units.SUPPORTED_MASS_UNITS:
            assert unit in declared

    def test_temperature_is_an_explicit_input_in_degrees_celsius(self) -> None:
        assert "degC" in CONTRACT.input_units["test_temperature_celsius"]
        assert "test_temperature_celsius" in CONTRACT.input_units

    def test_limits_state_the_temperature_interval_and_the_routes(self) -> None:
        text = " ".join(CONTRACT.limitations)
        assert "0 to 40" in text
        assert "not a statement that the determination was carried out" in text
        assert "0.01" in text

    def test_academic_reference_is_the_chapter_two_mapping(self) -> None:
        """Specific gravity is chapter 2, section 2.4 - not the chapter-3 entry."""
        assert CONTRACT.literature == ("das-principles-7e-ch2",)
        assert "das-principles-7e-ch3" not in CONTRACT.literature
        source = registry().source("das-principles-7e-ch2")
        assert source.chapter == "2"
        assert source.chapter_topic is not None
        assert "section 2.4" in source.chapter_topic.lower()

    def test_the_cited_standard_is_still_unreviewed(self) -> None:
        """A textbook cross-reference must never upgrade the standard's status."""
        standard = registry().standard("astm-d854-23")
        assert standard.clause_review is ClauseReviewStatus.NOT_REVIEWED
        assert CONTRACT.clause_review_status is ClauseReviewStatus.NOT_REVIEWED
        assert CONTRACT.standards == ("astm-d854-23",)

    def test_verification_state_is_benchmarked_but_not_human_reviewed(self) -> None:
        assert CONTRACT.clause_review_status is ClauseReviewStatus.NOT_REVIEWED
        assert CONTRACT.human_review is None
        assert "tests/benchmark/test_specific_gravity_benchmarks.py" in (
            CONTRACT.verification_evidence
        )


class TestDiagnosticVocabulary:
    """The diagnostic codes are a stable, documented vocabulary."""

    #: The complete vocabulary, matching the table in
    #: ``docs/verification/specific_gravity.md``. A new code must be added here
    #: and documented, so that a consumer can rely on the existing ones.
    _DOCUMENTED = frozenset(
        {
            "SG_DISPLACED_WATER_NOT_FINITE",
            "SG_DISPLACED_WATER_NOT_POSITIVE",
            "SG_FIELD_MISSING",
            "SG_FIELD_NOT_USED_BY_METHOD",
            "SG_MASS_NOT_REPRESENTABLE",
            "SG_MASS_UNIT_INVALID",
            "SG_MASS_UNIT_MISSING",
            "SG_MASS_UNIT_NOT_STRING",
            "SG_METHOD_MISSING",
            "SG_METHOD_NOT_STRING",
            "SG_METHOD_UNSUPPORTED",
            "SG_NEGATIVE_MASS",
            "SG_OUTSIDE_TYPICAL_RANGE",
            "SG_REPORTED_VALUE_NOT_REPRESENTABLE",
            "SG_STANDARD_CLAUSES_NOT_REVIEWED",
            "SG_TEMPERATURE_OUT_OF_RANGE",
            "SG_VALUE_NOT_FINITE",
            "SG_VALUE_NOT_NUMERIC",
            "SG_VALUE_NOT_REPRESENTABLE",
            "SG_WATER_CONTENT_NEGATIVE",
            "SG_ZERO_MASS",
        }
    )

    def test_the_diagnostic_vocabulary_is_stable(self) -> None:
        source = Path(module.__file__).read_text(encoding="utf-8")
        emitted = frozenset(re.findall(r'code="(SG_[A-Z_]+)"', source))
        assert emitted == self._DOCUMENTED

    def test_every_code_carries_its_prefix(self) -> None:
        assert all(code.startswith("SG_") for code in self._DOCUMENTED)
