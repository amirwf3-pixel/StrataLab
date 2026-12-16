"""Deterministic JSON input and output.

Two properties matter here:

* **Determinism.** Output is written with sorted keys, a fixed indent and a
  trailing newline, and a non-finite number never reaches the output. The same
  inputs therefore always produce byte-identical output that any JSON parser
  will accept.
* **Completeness.** An output document carries not only the number but also
  the calculation basis, the citations, the verification state, the
  generated conformance statement and the full trace.

Non-finite values
-----------------
JSON has no representation for ``NaN`` or ``Infinity``, so the output document
follows one explicit policy: a non-finite number is *never* written. When the
echoed input carries one, the echo records ``null`` in its place and the
substitution is reported in the document's ``diagnostics`` array under the NOTE
code ``INPUT_VALUE_NOT_REPRESENTABLE``, naming the field. Nothing is guessed and
nothing is clamped.

Whether such a value is fatal is a property of the *field*, not of the
serialiser. A calculation field holding a non-finite number is refused by the
procedure, which returns an `ERROR` and no result, so the document is rejected.
A non-finite number in metadata the procedure never reads cannot invalidate a
sound calculation, so the result stands and the substitution is recorded. In
neither case may serialisation fail, because a serialisation error would hide
the diagnostics that explain what happened.

The policy differs between the two directions, and deliberately so:

* **Input** (supplied by the user) is echoed as ``null`` and reported as a
  ``NOTE``. Whether it is fatal is decided by the procedure, as above.
* **Output** (``result`` and ``trace``, supplied by the procedure) is echoed as
  ``null`` and reported as an ``ERROR``, and the whole document is downgraded to
  ``status: "rejected"`` with ``result: null``. A calculated number that cannot
  be written is not an engineering value, so it is not presented as one — not
  even alongside a warning. The sanitised trace is kept, because a trace records
  what happened rather than asserting a result.

Because this is enforced while the document is assembled, a procedure cannot
bypass it by returning a non-finite number: the document is downgraded whatever
the procedure claims. The serialiser is never relaxed: ``dump_document`` still
refuses a non-finite payload, and is the last line of defence rather than the
first.
"""

from __future__ import annotations

import json
import math
from collections.abc import Mapping
from pathlib import Path
from typing import Any, cast

from stratalab.core.conformance import conformance_note
from stratalab.core.contract import ProcedureContract
from stratalab.core.diagnostics import Diagnostic, Severity
from stratalab.core.procedure import ProcedureOutcome
from stratalab.core.references.registry import registry

SCHEMA_VERSION = "1.0"


def load_document(path: Path) -> Mapping[str, Any]:
    """Load an input document from JSON.

    Args:
        path: Path to a JSON file containing a single object.

    Returns:
        The parsed document.

    Raises:
        FileNotFoundError: If the file does not exist.
        ValueError: If the file is not valid JSON or not a JSON object.
    """
    text = path.read_text(encoding="utf-8")
    try:
        parsed: Any = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ValueError(f"{path}: not valid JSON ({exc.msg} at line {exc.lineno})") from exc

    if not isinstance(parsed, dict):
        raise ValueError(f"{path}: the top level of the document must be a JSON object")
    return parsed


def dump_document(payload: Mapping[str, Any]) -> str:
    """Serialise ``payload`` deterministically.

    Args:
        payload: A JSON-compatible mapping.

    Returns:
        The serialised document, ending with a newline.
    """
    return (
        json.dumps(
            payload,
            indent=2,
            sort_keys=True,
            ensure_ascii=False,
            allow_nan=False,
        )
        + "\n"
    )


def _references(contract: ProcedureContract) -> list[dict[str, Any]]:
    """Resolve the contract's citations against the registries.

    Args:
        contract: Contract whose references should be resolved.

    Returns:
        A list of reference records; standards first, then literature.
    """
    store = registry()
    resolved: list[dict[str, Any]] = []
    for standard_id in contract.standards:
        resolved.append(store.standard(standard_id).to_dict())
    for literature_id in contract.literature:
        resolved.append(store.source(literature_id).to_dict())
    return resolved


#: Code reported when a user-supplied value cannot be written.
INPUT_NOT_REPRESENTABLE = "INPUT_VALUE_NOT_REPRESENTABLE"

#: Code reported when a procedure-supplied value cannot be written.
OUTPUT_NOT_REPRESENTABLE = "RESULT_VALUE_NOT_REPRESENTABLE"


def _sanitise(
    value: Any,
    path: str,
    notes: list[Diagnostic],
    *,
    code: str,
    severity: Severity,
    explanation: str,
) -> Any:
    """Return a JSON-safe copy of ``value``, recording every substitution.

    Args:
        value: Any value destined for the output document.
        path: Dotted path of this value inside the document, for the diagnostic.
        notes: Accumulator for one finding per substituted value.
        code: Diagnostic code to report a substitution under.
        severity: Severity of that finding.
        explanation: Clause appended to the finding's message.

    Returns:
        The same structure with non-finite floats replaced by ``None``. The
        argument itself is never modified.
    """
    if isinstance(value, float) and not math.isfinite(value):
        notes.append(
            Diagnostic(
                code=code,
                severity=severity,
                message=f"{value!r} cannot be represented in JSON; {explanation}",
                field=path or None,
            )
        )
        return None
    if isinstance(value, Mapping):
        return {
            str(key): _sanitise(
                item,
                f"{path}.{key}" if path else str(key),
                notes,
                code=code,
                severity=severity,
                explanation=explanation,
            )
            for key, item in value.items()
        }
    if isinstance(value, (list, tuple)):
        return [
            _sanitise(
                item,
                f"{path}[{index}]",
                notes,
                code=code,
                severity=severity,
                explanation=explanation,
            )
            for index, item in enumerate(value)
        ]
    return value


def sanitise_input(
    document: Mapping[str, Any],
) -> tuple[dict[str, Any], tuple[Diagnostic, ...]]:
    """Return a JSON-safe echo of ``document`` and the notes describing it.

    Args:
        document: The document as parsed from the user's input.

    Returns:
        A two-tuple of the JSON-safe document and one note per value that could
        not be represented.
    """
    notes: list[Diagnostic] = []
    safe = cast(
        dict[str, Any],
        _sanitise(
            document,
            "",
            notes,
            code=INPUT_NOT_REPRESENTABLE,
            severity=Severity.NOTE,
            explanation="the echoed input records it as null",
        ),
    )
    return safe, tuple(notes)


def sanitise_output(value: Any, path: str) -> tuple[Any, tuple[Diagnostic, ...]]:
    """Return a JSON-safe copy of a procedure-supplied value.

    A non-finite number here is a defect in the calculation, not a data-entry
    problem, so it is reported as an `ERROR` and the caller must treat the
    document as rejected.

    Args:
        value: A mapping produced by ``result.to_dict()`` or ``trace.to_dict()``.
        path: Path of this value in the document, for example ``"result"``.

    Returns:
        A two-tuple of the JSON-safe copy and one finding per substitution.
    """
    notes: list[Diagnostic] = []
    safe = _sanitise(
        value,
        path,
        notes,
        code=OUTPUT_NOT_REPRESENTABLE,
        severity=Severity.ERROR,
        explanation="the result is withheld",
    )
    return safe, tuple(notes)


def build_output(
    input_document: Mapping[str, Any],
    outcome: ProcedureOutcome,
    contract: ProcedureContract,
) -> dict[str, Any]:
    """Assemble the full output document for a calculation.

    Args:
        input_document: The document that was submitted.
        outcome: The calculation outcome.
        contract: The contract of the procedure that ran.

    Returns:
        A JSON-compatible mapping describing everything that happened.
    """
    safe_input, input_notes = sanitise_input(input_document)

    safe_result: Any = None
    result_notes: tuple[Diagnostic, ...] = ()
    if outcome.result is not None:
        safe_result, result_notes = sanitise_output(outcome.result.to_dict(), "result")

    safe_trace, trace_notes = sanitise_output(outcome.trace.to_dict(), "trace")

    # A non-finite number in a calculated value means the calculation cannot be
    # written down faithfully, so the document may not claim to have succeeded.
    output_notes = (*result_notes, *trace_notes)
    sound = outcome.ok and not output_notes

    return {
        "schema_version": SCHEMA_VERSION,
        "procedure": {
            "id": contract.procedure_id,
            "version": contract.procedure_version,
            "title": contract.title,
            "basis_type": contract.basis_type.value,
        },
        "status": "ok" if sound else "rejected",
        "input": safe_input,
        "result": safe_result if sound else None,
        "calculation_basis": {
            "method": contract.calculation_method,
            "input_units": dict(contract.input_units),
            "output_units": dict(contract.output_units),
            "assumptions": list(contract.assumptions),
            "limitations": list(contract.limitations),
            "deviations": list(contract.deviations),
        },
        "references": _references(contract),
        "verification": contract.to_dict()["verification"],
        "conformance_note": conformance_note(contract),
        "trace": safe_trace,
        "diagnostics": [
            diagnostic.to_dict()
            for diagnostic in (*outcome.diagnostics, *output_notes, *input_notes)
        ],
    }
