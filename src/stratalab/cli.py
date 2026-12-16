"""Command-line interface.

Usage::

    stratalab calc water-content case.json
    stratalab calc water-content case.json --output result.json
    stratalab procedures

Exit codes
----------
``0``
    A result was produced.
``1``
    The input was understood but rejected: one or more ``ERROR`` diagnostics.
    No result is written, ever.
``2``
    The input could not be read or the command was not understood.
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Iterable, Mapping, Sequence
from pathlib import Path
from typing import Any

from stratalab.core.conformance import conformance_note
from stratalab.procedures import registered_procedures
from stratalab.serialization import build_output, dump_document, load_document

EXIT_OK = 0
EXIT_REJECTED = 1
EXIT_USAGE = 2


def _normalise_procedure_id(raw: str) -> str:
    """Accept ``water-content`` and ``water_content`` interchangeably.

    Args:
        raw: Identifier as typed by the user.

    Returns:
        The canonical identifier.
    """
    return raw.strip().lower().replace("-", "_")


def _print_diagnostics(diagnostics: Iterable[Mapping[str, Any]], stream: Any) -> None:
    """Write the document's diagnostics to ``stream``.

    Report what the document itself records, so that the message a user sees and
    the message a reviewer reads in the file cannot diverge.

    Args:
        diagnostics: The document's ``diagnostics`` entries, in order.
        stream: Text stream, usually ``sys.stderr``.
    """
    for diagnostic in diagnostics:
        field = diagnostic["field"]
        location = f" ({field})" if field else ""
        print(
            f"[{str(diagnostic['severity']).upper()}] {diagnostic['code']}{location}: "
            f"{diagnostic['message']}",
            file=stream,
        )


def _command_calc(args: argparse.Namespace) -> int:
    """Run the ``calc`` command.

    Args:
        args: Parsed command-line arguments.

    Returns:
        The process exit code.
    """
    procedure_id = _normalise_procedure_id(args.procedure)
    procedures = registered_procedures()
    if procedure_id not in procedures:
        known = ", ".join(sorted(procedures))
        print(f"error: unknown procedure {args.procedure!r} (known: {known})", file=sys.stderr)
        return EXIT_USAGE

    contract, calculate = procedures[procedure_id]

    try:
        document = load_document(Path(args.input))
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return EXIT_USAGE

    outcome = calculate(document)
    # Assembling the document is pure: it sanitises every value that will be
    # written and decides whether the document may claim success at all.
    payload = build_output(document, outcome, contract)

    # Reported before serialising, so that no serialisation problem can hide
    # what the calculation found.
    _print_diagnostics(payload["diagnostics"], sys.stderr)

    # The document decides, not the procedure: a result the serialiser had to
    # withhold is a rejection even if the procedure reported success.
    if payload["status"] != "ok":
        print(
            "error: the calculation was rejected; no result was produced",
            file=sys.stderr,
        )
        return EXIT_REJECTED

    rendered = dump_document(payload)

    if args.output:
        Path(args.output).write_text(rendered, encoding="utf-8")
        print(args.output)
    else:
        sys.stdout.write(rendered)
    return EXIT_OK


def _command_procedures(_args: argparse.Namespace) -> int:
    """Run the ``procedures`` command.

    Args:
        _args: Parsed command-line arguments (unused).

    Returns:
        The process exit code.
    """
    procedures = registered_procedures()
    width = max(len(name) for name in procedures) if procedures else 10
    for name, (contract, _callable) in sorted(procedures.items()):
        verification = contract.verification_status.value
        clause = contract.clause_review_status.value
        print(f"{name:<{width}}  v{contract.procedure_version}  {verification}  clauses:{clause}")
        print(f"{'':<{width}}  {contract.title}")
        print(f"{'':<{width}}  {conformance_note(contract)}")
        print()
    return EXIT_OK


def _build_parser() -> argparse.ArgumentParser:
    """Construct the argument parser.

    Returns:
        The configured parser.
    """
    parser = argparse.ArgumentParser(
        prog="stratalab",
        description=(
            "StrataLab - deterministic, auditable geotechnical laboratory calculations. "
            "Results are calculation aids and carry no official status."
        ),
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    calc = subparsers.add_parser("calc", help="run a calculation procedure")
    calc.add_argument("procedure", help="procedure identifier, for example water-content")
    calc.add_argument("input", help="path to the JSON input document")
    calc.add_argument(
        "-o",
        "--output",
        help="write the full result document to this path instead of standard output",
    )
    calc.set_defaults(handler=_command_calc)

    procedures = subparsers.add_parser("procedures", help="list registered procedures")
    procedures.set_defaults(handler=_command_procedures)

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Entry point for the ``stratalab`` command.

    Args:
        argv: Argument list; defaults to ``sys.argv[1:]``.

    Returns:
        The process exit code.
    """
    parser = _build_parser()
    args = parser.parse_args(argv)
    handler = args.handler
    code: int = handler(args)
    return code


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
