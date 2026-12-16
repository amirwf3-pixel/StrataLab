"""Conformance language and the generated conformance statement.

StrataLab must never describe its output as complying with, or being
approved under, any standard or scheme. Such a claim would require
accreditation and control procedures that this project does not have.

Rather than relying on contributors to remember that, the prohibition is
encoded as data (:data:`BANNED_STEMS`) and enforced by the test suite,
which scans every contract and every generated statement.

The statement below is *generated*, never hand-written, so that it cannot
drift away from the actual verification state of a procedure.
"""

from __future__ import annotations

import re

from stratalab.core.contract import ClauseReviewStatus, ProcedureContract

#: Word-stems that must never appear in a generated statement or in a
#: contract field. They are the vocabulary of claims StrataLab may not make.
BANNED_STEMS: tuple[str, ...] = ("complian", "certif", "accredit", "approv")


def find_banned_stems(text: str) -> tuple[str, ...]:
    """Find prohibited claim vocabulary in ``text``.

    Args:
        text: Text to inspect, matched case-insensitively.

    Returns:
        The stems found, in the order they are defined.
    """
    lowered = text.lower()
    return tuple(stem for stem in BANNED_STEMS if stem in lowered)


def _strip(text: str) -> str:
    """Collapse whitespace so templates remain readable in source.

    Args:
        text: Text to normalise.

    Returns:
        The text with runs of whitespace collapsed to single spaces.
    """
    return re.sub(r"\s+", " ", text).strip()


def conformance_note(contract: ProcedureContract) -> str:
    """Compose the conformance statement for ``contract``.

    Args:
        contract: The contract whose state determines the wording.

    Returns:
        A single-paragraph statement containing no prohibited claim vocabulary.

    Raises:
        RuntimeError: If the composed text would contain prohibited vocabulary,
            which indicates a defect in this module rather than in the caller.
    """
    if contract.clause_review_status is ClauseReviewStatus.NOT_REVIEWED:
        clause_text = "the relevant clauses of that standard have not been reviewed"
    elif contract.clause_review_status is ClauseReviewStatus.PARTIAL:
        clause_text = "only part of that standard has been reviewed"
    else:
        clause_text = "the reviewed clauses are recorded in the verification evidence"

    standards_text = (
        f"The method follows the calculation approach of {', '.join(contract.standards)}; "
        f"{clause_text}, so no procedural status is established."
        if contract.standards
        else "No test standard is cited for this procedure."
    )

    human_text = (
        "Human review: performed."
        if contract.human_review is not None
        else "Human review: not performed."
    )

    note = _strip(
        "This output is a calculation aid produced by StrataLab. "
        f"Calculation basis: {contract.calculation_method} "
        f"{standards_text} "
        f"Verification status: {contract.verification_status.value}. "
        f"{human_text} "
        "It does not establish conformance with any published standard and carries "
        "no third-party endorsement or official status. "
        "Responsibility for engineering use of the result rests with the user."
    )

    if find_banned_stems(note):
        raise RuntimeError(
            "generated conformance statement contains prohibited claim vocabulary: "
            f"{find_banned_stems(note)}"
        )
    return note
