"""Protocols shared by procedures, serialisation and the command-line interface.

A procedure is anything that carries a :class:`~stratalab.core.contract.ProcedureContract`
and exposes a callable taking an input document and returning an outcome that
satisfies :class:`ProcedureOutcome`.

These protocols are deliberately minimal. They exist so that the generic
layers — serialisation and the CLI — can work against *any* procedure without
importing a concrete one, and so that the registry's callable is typed rather
than an opaque ``object``.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from typing import Any, Protocol

from stratalab.core.diagnostics import Diagnostic


class Serialisable(Protocol):
    """Something that can render itself into a JSON-compatible mapping."""

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-compatible representation of this object.

        Returns:
            A mapping that ``json.dumps`` accepts.
        """
        ...  # pragma: no cover - protocol stub, never executed


class ProcedureOutcome(Protocol):
    """The result of running one procedure against one input document.

    Every registered procedure returns an object satisfying this protocol,
    whether or not it produced a numeric result.
    """

    @property
    def procedure_id(self) -> str:
        """Identifier of the procedure that produced this outcome."""
        ...  # pragma: no cover - protocol stub, never executed

    @property
    def procedure_version(self) -> str:
        """Version of the procedure implementation that produced this outcome."""
        ...  # pragma: no cover - protocol stub, never executed

    @property
    def ok(self) -> bool:
        """Whether a result was produced.

        Returns:
            ``True`` only when :attr:`result` is present.
        """
        ...  # pragma: no cover - protocol stub, never executed

    @property
    def result(self) -> Serialisable | None:
        """The procedure-specific result, or ``None`` if the input was refused."""
        ...  # pragma: no cover - protocol stub, never executed

    @property
    def trace(self) -> Serialisable:
        """The calculation trace, always present, even for refused input."""
        ...  # pragma: no cover - protocol stub, never executed

    @property
    def diagnostics(self) -> Sequence[Diagnostic]:
        """Findings recorded while evaluating the input."""
        ...  # pragma: no cover - protocol stub, never executed


#: The signature every registered procedure must provide.
CalculationFn = Callable[[Mapping[str, Any]], ProcedureOutcome]
