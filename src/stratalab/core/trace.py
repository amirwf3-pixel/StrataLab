"""Calculation trace: the auditable record of how a result was produced.

Every procedure emits a :class:`CalculationTrace` alongside its result. The
trace is not logging: it is a structured, ordered list of the intermediate
quantities and expressions from which the final number follows. A third
party must be able to recompute the reported value from the trace alone.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class TraceStep:
    """One intermediate quantity in a calculation."""

    step: int
    """1-based position in the calculation sequence."""

    label: str
    """Short machine-friendly name, for example ``"mass_water"``."""

    expression: str
    """The relation or operation that produced this value, as readable text."""

    value: float
    """The value, always in :attr:`unit`."""

    unit: str
    """Physical unit of :attr:`value`; ``"1"`` for pure ratios, ``"%"`` for percentages."""

    source: str | None = None
    """Where the value came from, when it was not computed (for example the recorded input)."""

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-serialisable representation.

        Returns:
            Mapping describing this step.
        """
        payload: dict[str, Any] = {
            "step": self.step,
            "label": self.label,
            "expression": self.expression,
            "value": self.value,
            "unit": self.unit,
        }
        if self.source is not None:
            payload["source"] = self.source
        return payload


@dataclass(frozen=True)
class CalculationTrace:
    """The complete, ordered trace of one procedure execution."""

    procedure_id: str
    """Identifier of the procedure that produced the trace."""

    procedure_version: str
    """Version of the procedure implementation."""

    steps: tuple[TraceStep, ...]
    """Ordered intermediate quantities."""

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-serialisable representation.

        Returns:
            Mapping with procedure identity and the ordered steps.
        """
        return {
            "procedure_id": self.procedure_id,
            "procedure_version": self.procedure_version,
            "steps": [step.to_dict() for step in self.steps],
        }
