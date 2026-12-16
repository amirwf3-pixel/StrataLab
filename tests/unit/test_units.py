"""Unit handling: compatible units convert, incompatible dimensions fail."""

from __future__ import annotations

import pytest

from stratalab.core import units


class TestMassConversion:
    """Gram and kilogram are compatible: they convert, they never fail."""

    def test_gram_to_kilogram(self) -> None:
        assert units.mass_to("g", 1000.0, "kg") == 1.0

    def test_kilogram_to_gram(self) -> None:
        assert units.mass_to("kg", 2.5, "g") == 2500.0

    def test_milligram_to_kilogram(self) -> None:
        assert units.mass_to("mg", 1_000_000.0, "kg") == 1.0

    def test_tonne_to_kilogram(self) -> None:
        assert units.mass_to("t", 1.0, "kg") == 1000.0

    def test_pound_is_a_mass(self) -> None:
        assert units.mass_to("lb", 1.0, "g") == pytest.approx(453.59237, rel=1e-9)

    def test_round_trip_is_exact(self) -> None:
        in_kilograms = units.mass_to("g", 12.345, "kg")
        assert units.mass_to("kg", in_kilograms, "g") == 12.345

    def test_laboratory_masses_convert_exactly(self) -> None:
        # 40 g and 115 g must land on exactly the same floats as 0.040 kg and 0.115 kg,
        # so that recording a specimen in grams or kilograms cannot change the result.
        assert units.to_canonical_mass("g", 40.0) == 0.040
        assert units.to_canonical_mass("g", 115.0) == 0.115

    def test_spelling_variants_of_the_same_unit_are_accepted(self) -> None:
        # pint accepts the singular and plural long forms of its symbols.
        assert units.mass_to("gram", 1.0, "kg") == pytest.approx(0.001, rel=1e-12)
        assert units.mass_to("grams", 1000.0, "kg") == pytest.approx(1.0, rel=1e-12)


class TestIncompatibleDimensions:
    """Incompatible physical dimensions must fail loudly."""

    @pytest.mark.parametrize("unit", ["m", "K", "s", "N", "Pa"])
    def test_non_mass_unit_is_rejected(self, unit: str) -> None:
        with pytest.raises(units.IncompatibleUnitError):
            units.parse_mass_unit(unit)

    def test_uppercase_g_is_gauss_not_gram(self) -> None:
        # Documented behaviour of the unit library: 'G' is the gauss, whose
        # dimensionality is not plain mass. Rejecting it is safer than guessing.
        with pytest.raises(units.IncompatibleUnitError):
            units.parse_mass_unit("G")

    def test_conversion_between_dimensions_is_rejected(self) -> None:
        with pytest.raises(units.IncompatibleUnitError):
            units.mass_to("g", 1.0, "m")

    def test_error_message_names_accepted_units(self) -> None:
        with pytest.raises(units.IncompatibleUnitError) as excinfo:
            units.parse_mass_unit("m")
        assert "kg" in str(excinfo.value)
        assert "case sensitive" in str(excinfo.value)


class TestInvalidUnitStrings:
    """Unknown or empty unit strings are input errors, not silent defaults."""

    @pytest.mark.parametrize("unit", ["zzz", "", "   ", "kilogramm"])
    def test_unknown_unit_raises(self, unit: str) -> None:
        with pytest.raises(units.UnknownUnitError):
            units.parse_mass_unit(unit)

    def test_non_string_unit_raises(self) -> None:
        with pytest.raises(units.UnknownUnitError):
            units.parse_mass_unit(3)  # type: ignore[arg-type]

    def test_whitespace_is_stripped(self) -> None:
        assert units.mass_to("  g  ", 1000.0, "kg") == 1.0


class TestInvalidValues:
    """Non-finite and non-numeric masses must raise, never propagate."""

    @pytest.mark.parametrize("value", [float("nan"), float("inf"), float("-inf")])
    def test_non_finite_value_raises(self, value: float) -> None:
        with pytest.raises(ValueError, match="finite"):
            units.mass_to("g", value, "kg")

    def test_bool_is_not_a_number(self) -> None:
        with pytest.raises(ValueError, match="must be a number"):
            units.mass_to("g", True, "kg")


class TestHelpers:
    """Small helpers used by the procedures."""

    @pytest.mark.parametrize("unit", ["g", "kg", "mg", "t", "lb", "oz"])
    def test_is_mass_unit_true(self, unit: str) -> None:
        assert units.is_mass_unit(unit) is True

    @pytest.mark.parametrize("unit", ["m", "zzz", ""])
    def test_is_mass_unit_false(self, unit: str) -> None:
        assert units.is_mass_unit(unit) is False

    def test_canonical_unit_is_the_kilogram(self) -> None:
        assert units.CANONICAL_MASS_UNIT == "kg"


class TestLengthConversion:
    """Openings are lengths: metres, millimetres, micrometres, centimetres and inches."""

    def test_inch_to_millimetre_is_exact(self) -> None:
        assert units.length_to("in", 1.0, "mm") == 25.4

    def test_micrometre_to_millimetre(self) -> None:
        assert units.length_to("um", 75.0, "mm") == 0.075

    def test_millimetre_to_centimetre(self) -> None:
        assert units.length_to("mm", 10.0, "cm") == 1.0

    def test_metre_to_millimetre(self) -> None:
        assert units.length_to("m", 0.075, "mm") == 75.0

    def test_laboratory_openings_convert_exactly(self) -> None:
        assert units.to_canonical_length("mm", 0.075) == 0.075
        assert units.to_canonical_length("um", 75.0) == 0.075
        assert units.to_canonical_length("in", 0.375) == pytest.approx(9.525, rel=1e-12)

    def test_canonical_unit_is_the_millimetre(self) -> None:
        assert units.CANONICAL_LENGTH_UNIT == "mm"
        assert "in" in units.SUPPORTED_LENGTH_UNITS

    def test_known_length_units_are_recognised(self) -> None:
        assert units.is_length_unit("mm") is True
        assert units.is_length_unit("in") is True
        assert units.is_length_unit("kg") is False

    def test_mass_is_not_a_length(self) -> None:
        assert units.is_length_unit("g") is False

    def test_a_length_unit_is_not_a_mass(self) -> None:
        assert units.is_mass_unit("mm") is False

    def test_incompatible_dimension_raises(self) -> None:
        with pytest.raises(units.UnitError):
            units.to_canonical_length("kg", 1.0)

    def test_unknown_unit_raises(self) -> None:
        with pytest.raises(units.UnitError):
            units.to_canonical_length("not-a-unit", 1.0)

    def test_a_non_string_unit_is_rejected(self) -> None:
        with pytest.raises(units.UnitError):
            units.parse_length_unit(5)  # type: ignore[arg-type]

    def test_an_empty_unit_is_rejected(self) -> None:
        with pytest.raises(units.UnitError):
            units.parse_length_unit("   ")

    def test_a_non_numeric_length_is_rejected(self) -> None:
        with pytest.raises(ValueError, match="must be a number"):
            units.length_to("mm", "75", "mm")  # type: ignore[arg-type]

    def test_a_non_finite_length_is_rejected(self) -> None:
        with pytest.raises(ValueError, match="must be finite"):
            units.length_to("mm", float("inf"), "mm")
