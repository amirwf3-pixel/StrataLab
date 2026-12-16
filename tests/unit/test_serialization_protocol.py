"""The serialiser must work with any outcome satisfying the procedure protocol.

This module deliberately does **not** import the water-content procedure or
its concrete result class. If the serialiser ever regains a dependency on a
specific procedure, these tests fail.
"""

from __future__ import annotations

import ast
from pathlib import Path
from typing import Any

import stratalab.serialization as serialization
from stratalab.core.contract import BasisType, ProcedureContract
from stratalab.serialization import SCHEMA_VERSION, build_output, dump_document


class FakeResult:
    """A result object that is not a water-content result."""

    def to_dict(self) -> dict[str, Any]:
        """Return a minimal result document.

        Returns:
            A mapping with one field, unlike any real procedure's result.
        """
        return {"reported": 12.5}


class FakeTrace:
    """A trace object that is not a water-content trace."""

    def to_dict(self) -> dict[str, Any]:
        """Return an empty trace document.

        Returns:
            A mapping with no steps.
        """
        return {"steps": []}


class FakeOutcome:
    """A procedure outcome that satisfies the protocol by structure alone."""

    procedure_id = "fake_procedure"
    procedure_version = "0.0.0"
    trace = FakeTrace()
    diagnostics: tuple[Any, ...] = ()

    def __init__(self, result: FakeResult | None) -> None:
        self._result = result

    @property
    def ok(self) -> bool:
        """Whether this outcome carries a result.

        Returns:
            ``True`` when a result is present.
        """
        return self._result is not None

    @property
    def result(self) -> FakeResult | None:
        """The result, or ``None``.

        Returns:
            The fake result.
        """
        return self._result


_CONTRACT = ProcedureContract(
    procedure_id="fake_procedure",
    procedure_version="0.0.0",
    title="A procedure that exists only in tests",
    basis_type=BasisType.DERIVED_RELATIONSHIP,
    calculation_method="An algebraic relation used solely to exercise the serialiser.",
    input_units={"x": "1"},
    output_units={"y": "1"},
    assumptions=("Assumed only in tests.",),
    limitations=("Exists only in tests.",),
)


class TestSerializerAcceptsAnyCompatibleOutcome:
    """No concrete procedure type is required."""

    def test_serialises_a_successful_outcome(self) -> None:
        payload = build_output({"x": 1}, FakeOutcome(FakeResult()), _CONTRACT)
        assert payload["schema_version"] == SCHEMA_VERSION
        assert payload["status"] == "ok"
        assert payload["result"] == {"reported": 12.5}
        assert payload["trace"] == {"steps": []}
        assert payload["diagnostics"] == []

    def test_serialises_a_rejected_outcome(self) -> None:
        payload = build_output({"x": 1}, FakeOutcome(None), _CONTRACT)
        assert payload["status"] == "rejected"
        assert payload["result"] is None

    def test_references_are_empty_for_a_derived_relationship(self) -> None:
        payload = build_output({"x": 1}, FakeOutcome(FakeResult()), _CONTRACT)
        assert payload["references"] == []

    def test_output_is_deterministic(self) -> None:
        payload = build_output({"x": 1}, FakeOutcome(FakeResult()), _CONTRACT)
        assert len({dump_document(payload) for _ in range(20)}) == 1


class TestNoConcreteProcedureDependency:
    """The module must not import a procedure implementation."""

    def test_source_does_not_reference_the_water_content_module(self) -> None:
        source = Path(serialization.__file__).read_text(encoding="utf-8")
        tree = ast.parse(source)
        imported: set[str] = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and node.module:
                imported.add(node.module)
            elif isinstance(node, ast.Import):
                imported.update(alias.name for alias in node.names)

        offenders = sorted(name for name in imported if "water_content" in name)
        assert not offenders, f"serialisation imports a concrete procedure: {offenders}"

    def test_source_does_not_reference_the_water_content_result_class(self) -> None:
        source = Path(serialization.__file__).read_text(encoding="utf-8")
        assert "WaterContentResult" not in source
        assert "CalculationOutcome" not in source
