"""The procedure contract: mandatory self-description of every calculation.

Your engineering requirements state that every implemented test must
identify its applicable standard, edition, calculation method, input and
output units, assumptions and limitations. This module turns that
requirement into an interface: a procedure cannot be registered unless it
can describe itself completely, and a contract that cannot be completed
fails validation rather than being quietly omitted.

Three kinds of calculation basis are distinguished, because they carry
different burdens of evidence:

``NORMATIVE``
    The procedure implements a laboratory test method defined by a
    published standard. A standard reference is mandatory.
``ACADEMIC``
    The procedure implements a relation taken from the technical
    literature rather than from a test standard.
``DERIVED_RELATIONSHIP``
    The procedure implements a mathematical identity between physical
    quantities (for example weight-volume relations). No standard and no
    textbook is required, because the relation is algebraic.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import date
from enum import StrEnum
from typing import Any


class BasisType(StrEnum):
    """What kind of authority a procedure rests on."""

    NORMATIVE = "normative"
    ACADEMIC = "academic"
    DERIVED_RELATIONSHIP = "derived_relationship"


class ClauseReviewStatus(StrEnum):
    """Whether the clauses of the cited standard have actually been read."""

    NOT_REVIEWED = "not_reviewed"
    PARTIAL = "partially_reviewed"
    COMPLETE = "reviewed"


class VerificationStatus(StrEnum):
    """How far a procedure has been verified.

    ``NOT_REVIEWED``
        Implemented, but not independently checked.
    ``TECHNICALLY_CHECKED``
        Internally consistent: dimensionally correct, invariants tested.
    ``BENCHMARK_VERIFIED``
        Reproduces at least one independently computed reference case whose
        provenance is recorded in the repository.
    ``HUMAN_REVIEWED``
        A named human has reviewed the implementation and its evidence.
        Requires a :class:`HumanReview` record; it is never inferred.
    """

    NOT_REVIEWED = "NOT_REVIEWED"
    TECHNICALLY_CHECKED = "TECHNICALLY_CHECKED"
    BENCHMARK_VERIFIED = "BENCHMARK_VERIFIED"
    HUMAN_REVIEWED = "HUMAN_REVIEWED"


@dataclass(frozen=True)
class HumanReview:
    """Evidence of a human review. Never synthesised."""

    reviewer: str
    """Name of the person who performed the review."""

    reviewed_on: date
    """Date the review was completed."""

    artifact: str
    """Path to the review record in the repository."""


@dataclass(frozen=True)
class ProcedureContract:
    """Complete self-description of a calculation procedure."""

    procedure_id: str
    procedure_version: str
    title: str
    basis_type: BasisType
    calculation_method: str
    input_units: Mapping[str, str]
    output_units: Mapping[str, str]
    assumptions: tuple[str, ...] = field(default_factory=tuple)
    limitations: tuple[str, ...] = field(default_factory=tuple)
    deviations: tuple[str, ...] = field(default_factory=tuple)
    standards: tuple[str, ...] = field(default_factory=tuple)
    literature: tuple[str, ...] = field(default_factory=tuple)
    verification_status: VerificationStatus = VerificationStatus.NOT_REVIEWED
    verification_evidence: tuple[str, ...] = field(default_factory=tuple)
    clause_review_status: ClauseReviewStatus = ClauseReviewStatus.NOT_REVIEWED
    human_review: HumanReview | None = None

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-serialisable representation.

        Returns:
            Mapping describing the contract, including verification state.
        """
        payload: dict[str, Any] = {
            "procedure_id": self.procedure_id,
            "procedure_version": self.procedure_version,
            "title": self.title,
            "basis_type": self.basis_type.value,
            "calculation_method": self.calculation_method,
            "input_units": dict(self.input_units),
            "output_units": dict(self.output_units),
            "assumptions": list(self.assumptions),
            "limitations": list(self.limitations),
            "deviations": list(self.deviations),
            "standards": list(self.standards),
            "literature": list(self.literature),
            "verification": {
                "status": self.verification_status.value,
                "evidence": list(self.verification_evidence),
                "clause_review": self.clause_review_status.value,
                "human_review": (
                    None
                    if self.human_review is None
                    else {
                        "reviewer": self.human_review.reviewer,
                        "reviewed_on": self.human_review.reviewed_on.isoformat(),
                        "artifact": self.human_review.artifact,
                    }
                ),
            },
        }
        return payload


def contract_problems(contract: ProcedureContract) -> tuple[str, ...]:
    """List everything that prevents ``contract`` from being registrable.

    Args:
        contract: The contract to inspect.

    Returns:
        A tuple of human-readable problems; empty when the contract is complete.
    """
    problems: list[str] = []

    for name, value in (
        ("procedure_id", contract.procedure_id),
        ("procedure_version", contract.procedure_version),
        ("title", contract.title),
        ("calculation_method", contract.calculation_method),
    ):
        if not value or not value.strip():
            problems.append(f"{name} must be a non-empty string")

    if len(contract.calculation_method.strip()) < 20:
        problems.append("calculation_method must describe the method, not a label")

    if not contract.input_units:
        problems.append("input_units must declare the unit of every input")
    if not contract.output_units:
        problems.append("output_units must declare the unit of every output")

    if not contract.assumptions:
        problems.append("assumptions must be stated explicitly (it may be a single entry)")
    if not contract.limitations:
        problems.append("limitations must be stated explicitly (it may be a single entry)")

    if contract.basis_type is BasisType.NORMATIVE and not contract.standards:
        problems.append("a NORMATIVE procedure must cite at least one standard")
    if contract.basis_type is BasisType.ACADEMIC and not contract.literature:
        problems.append("an ACADEMIC procedure must cite at least one literature source")

    if contract.clause_review_status is ClauseReviewStatus.COMPLETE and not contract.standards:
        problems.append("clause review cannot be complete without a cited standard")

    if contract.verification_status is VerificationStatus.HUMAN_REVIEWED:
        problems.extend(_human_review_problems(contract))
    elif contract.human_review is not None:
        problems.append("a HumanReview record is present but the status does not reflect it")

    return tuple(problems)


def _human_review_problems(contract: ProcedureContract) -> list[str]:
    """Check that a claimed human review is actually evidenced.

    Args:
        contract: A contract whose status claims human review.

    Returns:
        The problems found; empty when the claim is properly evidenced.
    """
    problems: list[str] = []
    if contract.human_review is None:
        problems.append(
            "HUMAN_REVIEWED requires a HumanReview record naming the reviewer, the date "
            "and the review artifact; human review is never inferred"
        )
    if not contract.verification_evidence:
        problems.append("HUMAN_REVIEWED requires verification_evidence")
    return problems


def validate_contract(contract: ProcedureContract) -> None:
    """Raise if ``contract`` is not registrable.

    Args:
        contract: The contract to check.

    Raises:
        ValueError: If any problem is found; the message lists all of them.
    """
    problems = contract_problems(contract)
    if problems:
        joined = "; ".join(problems)
        raise ValueError(f"invalid contract for {contract.procedure_id!r}: {joined}")
