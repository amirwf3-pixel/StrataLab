"""Translate submitted HTML forms into engine input documents.

This module is the only place where the interface talks to the browser's form
encoding. It converts text to the JSON types the procedures expect — numbers stay
numbers, selectors are checked against the units the engine supports — and it
reports an unparsable value as a form error rather than guessing what the user
meant.

It deliberately does *not* decide whether a document is physically sensible.
Missing, impossible or unusual inputs are passed to the engine unchanged, so the
engine's own diagnostics reach the user: the interface must not become a second,
weaker source of engineering rules.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any

from stratalab.core import units

#: Mass units accepted by the engine, offered in the forms.
MASS_UNITS: tuple[str, ...] = units.SUPPORTED_MASS_UNITS

#: Length units accepted for sieve openings.
LENGTH_UNITS: tuple[str, ...] = units.SUPPORTED_LENGTH_UNITS

#: Calculation routes accepted by the specific gravity procedure.
#: The procedure's contract declares the same two routes in its input
#: description; the interface offers them because the engine accepts them, and
#: sends the chosen one straight through.
METHODS: tuple[str, ...] = ("oven_dry", "moist")

#: Default selector values, used when a form is first displayed.
DEFAULT_MASS_UNIT = "g"
DEFAULT_OPENING_UNIT = "mm"
DEFAULT_METHOD = "oven_dry"


@dataclass(frozen=True)
class FormState:
    """What the page needs in order to be redisplayed faithfully."""

    values: Mapping[str, str] = field(default_factory=dict)
    """Raw submitted text, keyed by input name."""

    sieve_rows: Sequence[Mapping[str, str]] = ()
    """Submitted sieve rows, so that a rejected gradation keeps its rows."""

    errors: Mapping[str, str] = field(default_factory=dict)
    """Field name to message, for the inputs the browser could not parse."""

    @property
    def has_errors(self) -> bool:
        """Whether any field failed to parse.

        Returns:
            ``True`` when at least one input needs correcting before submission.
        """
        return bool(self.errors)

    @property
    def selected_mass_unit(self) -> str:
        """Return the mass unit the form is actually showing.

        A submitted unit the engine does not offer is replaced by the default,
        which is what the selector falls back to, so the label beside a mass and
        the selector cannot disagree with each other or with the unit a
        resubmission would send.

        Returns:
            The submitted unit when it is one the engine offers, otherwise the
            default mass unit.
        """
        value = self.values.get("mass_unit", "")
        return value if value in MASS_UNITS else DEFAULT_MASS_UNIT

    @property
    def selected_opening_unit(self) -> str:
        """Return the sieve-opening unit the form is actually showing.

        Returns:
            The submitted unit when it is one the engine offers, otherwise the
            default opening unit.
        """
        value = self.values.get("opening_unit", "")
        return value if value in LENGTH_UNITS else DEFAULT_OPENING_UNIT


class FormError(Exception):
    """Raised when a submission cannot be turned into a document at all."""

    def __init__(self, state: FormState) -> None:
        """Store the state to redisplay.

        Args:
            state: The submitted values together with the field errors.
        """
        super().__init__("; ".join(f"{name}: {message}" for name, message in state.errors.items()))
        self.state = state


class _Reader:
    """Collect submitted text, parse numbers, and remember what was entered."""

    def __init__(self, form: Mapping[str, Any]) -> None:
        """Record the submitted form.

        Args:
            form: The request's form mapping, supporting repeated keys.
        """
        self._form = form
        self.values: dict[str, str] = {}
        self.errors: dict[str, str] = {}

    def text(self, name: str, default: str = "") -> str:
        """Return a submitted text value, stripped.

        Args:
            name: Input name.
            default: Value returned when the input is absent.

        Returns:
            The stripped value.
        """
        raw = self._form.get(name)
        value = default if raw is None else str(raw).strip()
        self.values[name] = value
        return value

    def number(self, name: str, label: str) -> float | None:
        """Return a submitted number, or record why it is not one.

        An empty input is not an error here: the value is simply left out of the
        document, and the engine reports the missing input in its own terms.

        Args:
            name: Input name.
            label: Human-readable field description for the message.

        Returns:
            The parsed value, or ``None`` when the input is absent or unusable.
        """
        raw = self.text(name)
        if not raw:
            return None
        try:
            return float(raw)
        except ValueError:
            self.errors[name] = f"{label} must be a number, for example 42.5"
            return None

    def choice(self, name: str, allowed: Sequence[str], label: str) -> str:
        """Return a submitted selector value, defaulting to the first option.

        Args:
            name: Input name.
            allowed: The accepted values, first one being the default.
            label: Human-readable field description for the message.

        Returns:
            One of ``allowed``.
        """
        raw = self.text(name, allowed[0])
        if raw not in allowed:
            self.errors[name] = f"{label} must be one of: {', '.join(allowed)}"
            return allowed[0]
        return raw

    def optional_text(self, name: str) -> str:
        """Return an optional free-text value.

        Args:
            name: Input name.

        Returns:
            The stripped value, possibly empty.
        """
        return self.text(name)

    def repeated(self, name: str) -> list[str]:
        """Return every submitted value of a repeated input.

        Args:
            name: Input name.

        Returns:
            The stripped values, in submission order.
        """
        getlist = getattr(self._form, "getlist", None)
        if getlist is None:  # pragma: no cover - the application always submits a form
            raw = self._form.get(name)
            return [] if raw is None else [str(raw).strip()]
        return [str(value).strip() for value in getlist(name)]

    def sieve_rows(self) -> list[dict[str, str]]:
        """Return the submitted sieve rows.

        Rows in which every cell is blank are ignored, so the table can carry
        spare empty rows without affecting the document.

        Returns:
            One mapping per submitted row, with its raw text.
        """
        labels = self.repeated("sieve")
        openings = self.repeated("opening")
        masses = self.repeated("retained_mass")
        rows: list[dict[str, str]] = []
        for index in range(max(len(labels), len(openings), len(masses))):
            row = {
                "sieve": labels[index] if index < len(labels) else "",
                "opening": openings[index] if index < len(openings) else "",
                "retained_mass": masses[index] if index < len(masses) else "",
            }
            if any(row.values()):
                rows.append(row)
        return rows


def water_content(form: Mapping[str, Any]) -> tuple[dict[str, Any], FormState]:
    """Build a water content input document from a submitted form.

    Args:
        form: The submitted form.

    Returns:
        The input document and the state needed to redisplay the form.

    Raises:
        FormError: If a numeric input cannot be parsed.
    """
    reader = _Reader(form)
    document: dict[str, Any] = {
        "mass_unit": reader.choice("mass_unit", MASS_UNITS, "Mass unit"),
    }
    for name, label in (
        ("container_mass", "Container mass"),
        ("container_plus_moist_mass", "Container plus moist specimen mass"),
        ("container_plus_dry_mass", "Container plus oven-dry specimen mass"),
    ):
        value = reader.number(name, label)
        if value is not None:
            document[name] = value

    sample_id = reader.optional_text("sample_id")
    if sample_id:
        document["sample_id"] = sample_id

    state = FormState(values=dict(reader.values), errors=dict(reader.errors))
    if state.has_errors:
        raise FormError(state)
    return document, state


def specific_gravity_document(form: Mapping[str, Any]) -> tuple[dict[str, Any], FormState]:
    """Build a specific gravity input document from a submitted form.

    Both routes' masses are passed through when they are filled, so that a value
    entered on the wrong route reaches the engine and is reported by it.

    Args:
        form: The submitted form.

    Returns:
        The input document and the state needed to redisplay the form.

    Raises:
        FormError: If a numeric input cannot be parsed.
    """
    reader = _Reader(form)
    document: dict[str, Any] = {
        "method": reader.choice("method", METHODS, "Calculation route"),
        "mass_unit": reader.choice("mass_unit", MASS_UNITS, "Mass unit"),
    }
    for name, label in (
        ("test_temperature_celsius", "Test temperature"),
        ("pycnometer_water_mass", "Pycnometer plus water mass"),
        ("pycnometer_soil_water_mass", "Pycnometer plus soil plus water mass"),
        ("dry_soil_mass", "Oven-dry soil mass"),
        ("moist_soil_mass", "Moist soil mass"),
        ("water_content_percent", "Water content of the moist specimen"),
    ):
        value = reader.number(name, label)
        if value is not None:
            document[name] = value

    sample_id = reader.optional_text("sample_id")
    if sample_id:
        document["sample_id"] = sample_id

    state = FormState(values=dict(reader.values), errors=dict(reader.errors))
    if state.has_errors:
        raise FormError(state)
    return document, state


def particle_size_distribution(form: Mapping[str, Any]) -> tuple[dict[str, Any], FormState]:
    """Build a sieve analysis input document from a submitted form.

    Args:
        form: The submitted form.

    Returns:
        The input document and the state needed to redisplay the form.

    Raises:
        FormError: If a numeric input, including a sieve cell, cannot be parsed.
    """
    reader = _Reader(form)
    document: dict[str, Any] = {
        "mass_unit": reader.choice("mass_unit", MASS_UNITS, "Mass unit"),
        "opening_unit": reader.choice("opening_unit", LENGTH_UNITS, "Opening unit"),
    }
    for name, label in (
        ("total_dry_mass", "Total dry mass"),
        ("pan_mass", "Pan mass"),
    ):
        value = reader.number(name, label)
        if value is not None:
            document[name] = value

    rows = reader.sieve_rows()
    sieves: list[dict[str, Any]] = []
    for index, row in enumerate(rows, start=1):
        entry: dict[str, Any] = {}
        if row["sieve"]:
            entry["sieve"] = row["sieve"]
        for key, label in (("opening", "Opening"), ("retained_mass", "Retained mass")):
            raw = row[key]
            if not raw:
                continue
            try:
                entry[key] = float(raw)
            except ValueError:
                reader.errors[f"sieve_row_{index}_{key}"] = (
                    f"Sieve row {index}: {label.lower()} must be a number, for example 4.75"
                )
        sieves.append(entry)
    if sieves:
        document["sieves"] = sieves

    sample_id = reader.optional_text("sample_id")
    if sample_id:
        document["sample_id"] = sample_id

    state = FormState(
        values=dict(reader.values),
        sieve_rows=tuple(rows),
        errors=dict(reader.errors),
    )
    if state.has_errors:
        raise FormError(state)
    return document, state


#: Procedure identifier to the function that builds its input document.
BUILDERS = {
    "water_content": water_content,
    "specific_gravity": specific_gravity_document,
    "particle_size_distribution": particle_size_distribution,
}


def build(procedure_id: str, form: Mapping[str, Any]) -> tuple[dict[str, Any], FormState]:
    """Build the input document for ``procedure_id``.

    Args:
        procedure_id: Canonical procedure identifier.
        form: The submitted form.

    Returns:
        The input document and the form state.

    Raises:
        KeyError: If the procedure has no form builder.
        FormError: If a numeric input cannot be parsed.
    """
    return BUILDERS[procedure_id](form)


__all__ = [
    "BUILDERS",
    "DEFAULT_MASS_UNIT",
    "DEFAULT_METHOD",
    "DEFAULT_OPENING_UNIT",
    "LENGTH_UNITS",
    "MASS_UNITS",
    "METHODS",
    "FormError",
    "FormState",
    "build",
    "particle_size_distribution",
    "specific_gravity_document",
    "water_content",
]
