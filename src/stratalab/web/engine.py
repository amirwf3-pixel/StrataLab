"""The one bridge between the interface and the calculation engine.

The interface performs no engineering arithmetic of its own. A page builds the
same input document the command line accepts, hands it to the procedure that is
registered for it, and renders the document that
:func:`stratalab.serialization.build_output` assembles. That function is the
same one the CLI calls, so a result shown in a browser and a result written by
``stratalab calc`` are the same bytes for the same input.

Nothing here may compute, adjust, round or complete a value: the UI layer is
allowed to move data between an HTML form and the engine, and nothing else.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from stratalab.core.contract import ProcedureContract
from stratalab.procedures import registered_procedures
from stratalab.serialization import build_output, dump_document


@dataclass(frozen=True)
class EngineRun:
    """The result of one procedure execution, as the engine reports it."""

    procedure_id: str
    """Identifier of the procedure that ran."""

    status: str
    """``"ok"`` when a result was produced, otherwise ``"rejected"``."""

    document: dict[str, Any]
    """The complete output document, exactly as it would be written to JSON."""

    json_text: str
    """The deterministic serialisation of :attr:`document`."""

    @property
    def ok(self) -> bool:
        """Whether the engine produced a result.

        Returns:
            ``True`` when the document's status is ``"ok"``.
        """
        return self.status == "ok"


def contract_for(procedure_id: str) -> ProcedureContract:
    """Return the contract of ``procedure_id``.

    Args:
        procedure_id: Canonical procedure identifier.

    Returns:
        The procedure's contract.

    Raises:
        KeyError: If no procedure is registered under that identifier.
    """
    return registered_procedures()[procedure_id][0]


def run(procedure_id: str, document: Mapping[str, Any]) -> EngineRun:
    """Run a registered procedure on ``document`` and assemble its output.

    Args:
        procedure_id: Canonical procedure identifier.
        document: The input document, as the command line would read it.

    Returns:
        The engine's output document together with its deterministic JSON text.

    Raises:
        KeyError: If no procedure is registered under ``procedure_id``.
    """
    procedures = registered_procedures()
    if procedure_id not in procedures:
        raise KeyError(procedure_id)

    contract, calculate = procedures[procedure_id]
    # Identical to stratalab.cli._command_calc from this point on: the procedure
    # decides the values, build_output decides whether the document may claim a
    # result, and dump_document writes it deterministically.
    outcome = calculate(document)
    payload = build_output(document, outcome, contract)
    return EngineRun(
        procedure_id=procedure_id,
        status=str(payload["status"]),
        document=payload,
        json_text=dump_document(payload),
    )
