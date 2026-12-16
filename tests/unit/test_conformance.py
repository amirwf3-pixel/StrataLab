"""Conformance language: no claim StrataLab is not entitled to make."""

from __future__ import annotations

from dataclasses import replace

import pytest

from stratalab.core.conformance import BANNED_STEMS, conformance_note, find_banned_stems
from stratalab.core.contract import VerificationStatus
from stratalab.procedures.water_content import CONTRACT


class TestGeneratedStatement:
    """The statement is generated from the contract and makes no claim."""

    def test_contains_no_prohibited_vocabulary(self) -> None:
        assert find_banned_stems(conformance_note(CONTRACT)) == ()

    def test_states_the_verification_status(self) -> None:
        note = conformance_note(CONTRACT)
        assert "BENCHMARK_VERIFIED" in note

    def test_states_that_clauses_were_not_reviewed(self) -> None:
        note = conformance_note(CONTRACT)
        assert "have not been reviewed" in note

    def test_states_that_no_human_review_was_performed(self) -> None:
        assert "Human review: not performed." in conformance_note(CONTRACT)

    def test_disclaims_conformance_and_endorsement(self) -> None:
        note = conformance_note(CONTRACT)
        assert "does not establish conformance" in note
        assert "no third-party endorsement" in note

    def test_names_the_cited_standard(self) -> None:
        assert "astm-d2216-19" in conformance_note(CONTRACT)

    def test_handles_a_contract_without_standards(self) -> None:
        note = conformance_note(replace(CONTRACT, standards=()))
        assert "No test standard is cited" in note

    def test_reflects_partial_clause_review(self) -> None:
        note = conformance_note(
            replace(CONTRACT, clause_review_status=CONTRACT.clause_review_status.PARTIAL)
        )
        assert "only part of that standard" in note

    def test_reflects_a_completed_human_review(self) -> None:
        from datetime import date

        from stratalab.core.contract import HumanReview

        reviewed = replace(
            CONTRACT,
            verification_status=VerificationStatus.HUMAN_REVIEWED,
            human_review=HumanReview(
                reviewer="A. Reviewer",
                reviewed_on=date(2026, 12, 16),
                artifact="docs/verification/x.md",
            ),
        )
        assert "Human review: performed." in conformance_note(reviewed)


class TestBannedVocabulary:
    """Detection of claim vocabulary works as specified."""

    @pytest.mark.parametrize("stem", BANNED_STEMS)
    def test_each_stem_is_detected(self, stem: str) -> None:
        assert stem in find_banned_stems(f"This is {stem}ing text.")

    def test_clean_text_is_not_flagged(self) -> None:
        assert find_banned_stems("This output is a calculation aid.") == ()


class TestSelfProtection:
    """The generator refuses to emit prohibited vocabulary."""

    def test_generator_raises_if_a_standard_id_carries_banned_vocabulary(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        import stratalab.core.conformance as module

        monkeypatch.setattr(module, "find_banned_stems", lambda text: ("complian",))
        with pytest.raises(RuntimeError, match="prohibited claim vocabulary"):
            conformance_note(CONTRACT)


def test_completed_clause_review_is_reflected() -> None:
    """A fully reviewed contract produces different, accurate wording."""
    from stratalab.core.contract import ClauseReviewStatus

    reviewed = replace(CONTRACT, clause_review_status=ClauseReviewStatus.COMPLETE)
    assert "the reviewed clauses are recorded" in conformance_note(reviewed)
