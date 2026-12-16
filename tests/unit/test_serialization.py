"""Deterministic JSON input and output."""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any, ClassVar

import pytest

from stratalab.core.diagnostics import Diagnostic, Severity
from stratalab.procedures.water_content import CONTRACT, calculate
from stratalab.serialization import build_output, dump_document, load_document, sanitise_input


class TestDumping:
    """Output is deterministic and refuses non-portable values."""

    def test_keys_are_sorted(self) -> None:
        rendered = dump_document({"b": 1, "a": 2})
        assert rendered.index('"a"') < rendered.index('"b"')

    def test_ends_with_newline(self) -> None:
        assert dump_document({"a": 1}).endswith("\n")

    def test_repeated_dumps_are_identical(self) -> None:
        payload = {"z": [1, 2, 3], "a": {"nested": True}}
        assert len({dump_document(payload) for _ in range(50)}) == 1

    def test_non_finite_values_are_refused(self) -> None:
        with pytest.raises(ValueError, match="Out of range float values"):
            dump_document({"value": float("nan")})

    def test_output_is_valid_json(self) -> None:
        assert json.loads(dump_document({"a": [1, {"b": 2}]})) == {"a": [1, {"b": 2}]}


class TestLoading:
    """Input loading distinguishes missing, malformed and unusable documents."""

    def test_loads_an_object(self, tmp_path: Path) -> None:
        path = tmp_path / "in.json"
        path.write_text('{"a": 1}', encoding="utf-8")
        assert load_document(path) == {"a": 1}

    def test_missing_file_raises(self, tmp_path: Path) -> None:
        with pytest.raises(FileNotFoundError):
            load_document(tmp_path / "absent.json")

    def test_malformed_json_raises(self, tmp_path: Path) -> None:
        path = tmp_path / "bad.json"
        path.write_text("{not json", encoding="utf-8")
        with pytest.raises(ValueError, match="not valid JSON"):
            load_document(path)

    def test_non_object_raises(self, tmp_path: Path) -> None:
        path = tmp_path / "list.json"
        path.write_text("[1, 2, 3]", encoding="utf-8")
        with pytest.raises(ValueError, match="must be a JSON object"):
            load_document(path)


class TestBuildOutput:
    """The assembled document carries everything a reviewer needs."""

    def test_structure(self, load_fixture: Any) -> None:
        document = load_fixture("wc_g_basic.json")
        payload = build_output(document, calculate(document), CONTRACT)
        for key in (
            "schema_version",
            "procedure",
            "status",
            "input",
            "result",
            "calculation_basis",
            "references",
            "verification",
            "conformance_note",
            "trace",
            "diagnostics",
        ):
            assert key in payload

    def test_echoes_the_original_input(self, load_fixture: Any) -> None:
        document = load_fixture("wc_g_basic.json")
        payload = build_output(document, calculate(document), CONTRACT)
        assert payload["input"] == document

    def test_references_resolve_to_full_records(self, load_fixture: Any) -> None:
        document = load_fixture("wc_g_basic.json")
        payload = build_output(document, calculate(document), CONTRACT)
        kinds = {reference["kind"] for reference in payload["references"]}
        assert kinds == {"standard", "literature"}

    def test_limitations_reach_the_output(self, load_fixture: Any) -> None:
        document = load_fixture("wc_g_basic.json")
        payload = build_output(document, calculate(document), CONTRACT)
        assert payload["calculation_basis"]["limitations"]
        assert payload["calculation_basis"]["deviations"]


class TestNonFiniteInputPolicy:
    """Non-finite values never reach the JSON document (V2).

    The policy: the echo records ``null`` and the substitution is reported as a
    NOTE naming the field. A non-finite calculation field is refused by the
    procedure, so the document is rejected; a non-finite metadata field does not
    invalidate a sound calculation.
    """

    _BASE: ClassVar[dict[str, Any]] = {
        "mass_unit": "g",
        "container_mass": 10.0,
        "container_plus_moist_mass": 45.0,
        "container_plus_dry_mass": 30.0,
    }

    @classmethod
    def _payload(cls, **extra: Any) -> dict[str, Any]:
        document = {**cls._BASE, **extra}
        return build_output(document, calculate(document), CONTRACT)

    @staticmethod
    def _notes(payload: dict[str, Any]) -> list[dict[str, Any]]:
        return [d for d in payload["diagnostics"] if d["code"] == "INPUT_VALUE_NOT_REPRESENTABLE"]

    @pytest.mark.parametrize("value", [float("nan"), float("inf"), float("-inf")])
    def test_non_finite_metadata_is_echoed_as_null(self, value: float) -> None:
        payload = self._payload(notes=value)
        assert payload["status"] == "ok"
        assert payload["input"]["notes"] is None
        assert payload["result"] is not None
        assert payload["result"]["reported_percent"] == 75.0

    @pytest.mark.parametrize("value", [float("nan"), float("inf"), float("-inf")])
    def test_the_document_is_always_serialisable(self, value: float) -> None:
        rendered = dump_document(self._payload(notes=value))
        assert "NaN" not in rendered
        assert "Infinity" not in rendered
        assert json.loads(rendered)["input"]["notes"] is None

    def test_each_substitution_is_reported_with_its_field(self) -> None:
        payload = self._payload(notes=float("nan"))
        notes = self._notes(payload)
        assert len(notes) == 1
        assert notes[0]["field"] == "notes"
        assert notes[0]["severity"] == "note"
        assert "null" in notes[0]["message"]

    def test_several_substitutions_are_reported_separately(self) -> None:
        payload = self._payload(sample_id=float("inf"), notes=float("nan"))
        fields = sorted(note["field"] for note in self._notes(payload))
        assert fields == ["notes", "sample_id"]

    def test_nested_values_are_sanitised(self) -> None:
        payload = self._payload(meta={"readings": [1.0, float("inf")], "label": "x"})
        assert payload["input"]["meta"] == {"readings": [1.0, None], "label": "x"}
        assert self._notes(payload)[0]["field"] == "meta.readings[1]"

    def test_finite_documents_are_echoed_unchanged(self) -> None:
        payload = self._payload(sample_id="BH-01", notes="reference case")
        assert payload["input"] == {**self._BASE, "sample_id": "BH-01", "notes": "reference case"}
        assert self._notes(payload) == []

    def test_a_non_finite_calculation_field_still_rejects(self) -> None:
        document = {**self._BASE, "container_plus_moist_mass": float("nan")}
        payload = build_output(document, calculate(document), CONTRACT)
        assert payload["status"] == "rejected"
        assert payload["result"] is None
        codes = {d["code"] for d in payload["diagnostics"]}
        assert "WC_VALUE_NOT_FINITE" in codes

    def test_the_schema_is_unchanged(self) -> None:
        payload = self._payload(notes=float("nan"))
        assert set(payload) == {
            "schema_version",
            "procedure",
            "status",
            "input",
            "result",
            "calculation_basis",
            "references",
            "verification",
            "conformance_note",
            "trace",
            "diagnostics",
        }
        assert payload["schema_version"] == "1.0"

    def test_the_serialiser_itself_is_not_relaxed(self) -> None:
        # Sanitising is the policy; dumping a non-finite payload still fails.
        with pytest.raises(ValueError, match="Out of range float values"):
            dump_document({"value": float("nan")})

    def test_sanitise_input_leaves_the_original_untouched(self) -> None:
        document = {"a": float("nan"), "b": 1}
        safe, notes = sanitise_input(document)
        assert safe == {"a": None, "b": 1}
        assert document["a"] != document["a"]  # still NaN, unchanged
        assert len(notes) == 1


class _Payload:
    """A stand-in for a result or trace, returning the mapping it was given."""

    def __init__(self, payload: dict[str, Any]) -> None:
        self._payload = payload

    def to_dict(self) -> dict[str, Any]:
        """Return the payload unchanged.

        Returns:
            The mapping supplied at construction.
        """
        return self._payload


_EMPTY_TRACE = _Payload({"procedure_id": "synthetic", "procedure_version": "0.0.0", "steps": []})


class _SyntheticOutcome:
    """An outcome for a hypothetical future procedure.

    No procedure module is imported: this exercises the serialiser, not a
    calculation.
    """

    procedure_id = "synthetic"
    procedure_version = "0.0.0"

    def __init__(
        self,
        result: _Payload | None,
        trace: _Payload | None = None,
        diagnostics: tuple[Diagnostic, ...] = (),
    ) -> None:
        self.result = result
        self.trace = trace if trace is not None else _EMPTY_TRACE
        self.diagnostics = diagnostics

    @property
    def ok(self) -> bool:
        """Whether a result is present.

        Returns:
            ``True`` when a result was supplied.
        """
        return self.result is not None


_INPUT: dict[str, Any] = {
    "mass_unit": "g",
    "container_mass": 10.0,
    "container_plus_moist_mass": 45.0,
    "container_plus_dry_mass": 30.0,
}

_OUTPUT_CODE = "RESULT_VALUE_NOT_REPRESENTABLE"


def _strict_parse(text: str) -> Any:
    """Parse JSON, refusing the non-standard NaN/Infinity literals.

    Args:
        text: Serialised document.

    Returns:
        The parsed document.

    Raises:
        ValueError: If a non-standard constant appears.
    """

    def refuse(constant: str) -> Any:
        raise ValueError(f"non-standard JSON constant: {constant}")

    return json.loads(text, parse_constant=refuse)


class TestNonFiniteOutputPolicy:
    """A non-finite calculated value is withheld, never presented as a result (F2).

    The policy: a value supplied by the procedure (result or trace) that cannot
    be written is replaced by ``null``, reported as an ``ERROR`` naming its path
    and category, and the document is downgraded to ``rejected`` with no result.
    """

    @staticmethod
    def _payload(
        result: dict[str, Any] | None,
        trace: _Payload | None = None,
    ) -> dict[str, Any]:
        return build_output(
            _INPUT, _SyntheticOutcome(None if result is None else _Payload(result), trace), CONTRACT
        )

    @staticmethod
    def _findings(payload: dict[str, Any]) -> list[dict[str, Any]]:
        return [d for d in payload["diagnostics"] if d["code"] == _OUTPUT_CODE]

    @pytest.mark.parametrize(
        ("value", "category"),
        [(float("nan"), "nan"), (float("inf"), "inf"), (float("-inf"), "-inf")],
    )
    def test_scalar_result_is_withheld(self, value: float, category: str) -> None:
        payload = self._payload({"reported_percent": value})
        assert payload["status"] == "rejected"
        assert payload["result"] is None
        findings = self._findings(payload)
        assert len(findings) == 1
        assert findings[0]["severity"] == "error"
        assert findings[0]["field"] == "result.reported_percent"
        assert category in findings[0]["message"]
        assert "withheld" in findings[0]["message"]

    def test_nested_result_path_is_reported(self) -> None:
        payload = self._payload({"masses": {"water": [1.0, float("inf")]}})
        assert payload["status"] == "rejected"
        assert payload["result"] is None
        assert self._findings(payload)[0]["field"] == "result.masses.water[1]"

    def test_trace_value_is_reported(self) -> None:
        trace = _Payload(
            {
                "procedure_id": "synthetic",
                "procedure_version": "0.0.0",
                "steps": [
                    {
                        "step": 1,
                        "label": "m",
                        "expression": "e",
                        "value": float("nan"),
                        "unit": "kg",
                    }
                ],
            }
        )
        payload = self._payload({"reported_percent": 75.0}, trace)
        assert payload["status"] == "rejected"
        assert payload["result"] is None
        assert self._findings(payload)[0]["field"] == "trace.steps[0].value"
        assert payload["trace"]["steps"][0]["value"] is None

    def test_nested_trace_metadata_is_reported(self) -> None:
        trace = _Payload(
            {
                "procedure_id": "synthetic",
                "procedure_version": "0.0.0",
                "steps": [
                    {
                        "step": 1,
                        "label": "m",
                        "expression": "e",
                        "value": 1.0,
                        "unit": "kg",
                        "source": {"raw": float("-inf")},
                    }
                ],
            }
        )
        payload = self._payload({"reported_percent": 75.0}, trace)
        assert self._findings(payload)[0]["field"] == "trace.steps[0].source.raw"

    def test_one_finding_per_value(self) -> None:
        payload = self._payload({"a": float("nan"), "b": {"c": float("-inf")}})
        fields = sorted(finding["field"] for finding in self._findings(payload))
        assert fields == ["result.a", "result.b.c"]

    def test_document_is_always_valid_json(self) -> None:
        trace = _Payload({"steps": [{"value": float("inf")}]})
        for result in ({"x": float("nan")}, {"x": float("inf")}, {"x": float("-inf")}):
            rendered = dump_document(self._payload(result, trace))
            parsed = _strict_parse(rendered)
            assert parsed["status"] == "rejected"
            assert "NaN" not in rendered
            assert "Infinity" not in rendered

    def test_caller_objects_are_not_mutated(self) -> None:
        result = {"a": float("nan"), "b": [1.0, float("inf")]}
        trace_payload = {"steps": [{"value": float("-inf")}]}
        before = repr(result) + repr(trace_payload)
        self._payload(result, _Payload(trace_payload))
        assert repr(result) + repr(trace_payload) == before
        assert math.isnan(result["a"])
        assert math.isinf(trace_payload["steps"][0]["value"])

    def test_finite_values_are_preserved(self) -> None:
        result = {"reported_percent": 75.0, "masses": [0.02, 0.03], "label": "x"}
        payload = self._payload(result, _Payload({"steps": [{"value": 0.02}]}))
        assert payload["status"] == "ok"
        assert payload["result"] == result
        assert payload["trace"] == {"steps": [{"value": 0.02}]}
        assert self._findings(payload) == []

    def test_repeated_assembly_is_identical(self) -> None:
        outcome = _SyntheticOutcome(
            _Payload({"a": float("nan")}), _Payload({"steps": [{"value": float("inf")}]})
        )
        documents = {dump_document(build_output(_INPUT, outcome, CONTRACT)) for _ in range(20)}
        assert len(documents) == 1
        assert len(self._findings(json.loads(documents.pop()))) == 2

    def test_schema_is_unchanged_when_the_serialiser_rejects(self) -> None:
        payload = self._payload({"x": float("nan")})
        assert set(payload) == {
            "schema_version",
            "procedure",
            "status",
            "input",
            "result",
            "calculation_basis",
            "references",
            "verification",
            "conformance_note",
            "trace",
            "diagnostics",
        }

    def test_ordering_puts_procedure_then_output_then_input(self) -> None:
        outcome = _SyntheticOutcome(
            _Payload({"x": float("nan")}),
            diagnostics=(
                Diagnostic(code="SYNTHETIC_NOTE", severity=Severity.NOTE, message="first"),
            ),
        )
        payload = build_output({**_INPUT, "notes": float("inf")}, outcome, CONTRACT)
        assert [d["code"] for d in payload["diagnostics"]] == [
            "SYNTHETIC_NOTE",
            _OUTPUT_CODE,
            "INPUT_VALUE_NOT_REPRESENTABLE",
        ]
