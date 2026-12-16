"""Procedure contracts: mandatory self-description and verification honesty."""

from __future__ import annotations

from dataclasses import replace
from datetime import date

import pytest

from stratalab.core.contract import (
    BasisType,
    ClauseReviewStatus,
    HumanReview,
    VerificationStatus,
    contract_problems,
    validate_contract,
)
from stratalab.procedures import registered_procedures
from stratalab.procedures.water_content import CONTRACT


class TestWaterContentContract:
    """The shipped contract must be complete and tell the truth."""

    def test_contract_is_complete(self) -> None:
        assert contract_problems(CONTRACT) == ()

    def test_basis_is_normative_with_a_cited_standard(self) -> None:
        assert CONTRACT.basis_type is BasisType.NORMATIVE
        assert CONTRACT.standards == ("astm-d2216-19",)

    def test_it_is_not_claimed_that_clauses_were_reviewed(self) -> None:
        assert CONTRACT.clause_review_status is ClauseReviewStatus.NOT_REVIEWED

    def test_it_is_not_claimed_that_a_human_reviewed_it(self) -> None:
        assert CONTRACT.verification_status is not VerificationStatus.HUMAN_REVIEWED
        assert CONTRACT.human_review is None

    def test_every_input_and_output_declares_a_unit(self) -> None:
        assert set(CONTRACT.input_units) == {
            "container_mass",
            "container_plus_moist_mass",
            "container_plus_dry_mass",
            "mass_unit",
        }
        assert CONTRACT.output_units["water_content_percent"] == "%"

    def test_assumptions_limitations_and_deviations_are_stated(self) -> None:
        assert CONTRACT.assumptions
        assert CONTRACT.limitations
        assert CONTRACT.deviations

    def test_serialisation_exposes_verification_state(self) -> None:
        payload = CONTRACT.to_dict()
        assert payload["verification"]["status"] == "BENCHMARK_VERIFIED"
        assert payload["verification"]["clause_review"] == "not_reviewed"
        assert payload["verification"]["human_review"] is None


class TestRegistry:
    """Registration is gated on contract completeness."""

    def test_water_content_is_registered(self) -> None:
        assert "water_content" in registered_procedures()

    def test_every_registered_contract_is_valid(self) -> None:
        for name, (contract, _callable) in registered_procedures().items():
            assert contract_problems(contract) == (), f"{name} has an incomplete contract"


class TestContractValidation:
    """Incomplete or dishonest contracts are rejected."""

    def test_missing_assumptions_is_rejected(self) -> None:
        broken = replace(CONTRACT, assumptions=())
        assert any("assumptions" in problem for problem in contract_problems(broken))

    def test_missing_limitations_is_rejected(self) -> None:
        broken = replace(CONTRACT, limitations=())
        assert any("limitations" in problem for problem in contract_problems(broken))

    def test_normative_without_a_standard_is_rejected(self) -> None:
        broken = replace(CONTRACT, standards=())
        assert any("NORMATIVE" in problem for problem in contract_problems(broken))

    def test_academic_without_literature_is_rejected(self) -> None:
        broken = replace(CONTRACT, basis_type=BasisType.ACADEMIC, literature=())
        assert any("ACADEMIC" in problem for problem in contract_problems(broken))

    def test_derived_relationship_needs_no_standard(self) -> None:
        derived = replace(
            CONTRACT,
            basis_type=BasisType.DERIVED_RELATIONSHIP,
            standards=(),
            literature=(),
        )
        assert contract_problems(derived) == ()

    def test_human_reviewed_without_evidence_is_rejected(self) -> None:
        broken = replace(CONTRACT, verification_status=VerificationStatus.HUMAN_REVIEWED)
        problems = contract_problems(broken)
        assert any("HumanReview" in problem for problem in problems)

    def test_human_review_record_without_matching_status_is_rejected(self) -> None:
        inconsistent = replace(
            CONTRACT,
            human_review=HumanReview(
                reviewer="A. Reviewer",
                reviewed_on=date(2026, 12, 16),
                artifact="docs/verification/water_content.md",
            ),
        )
        problems = contract_problems(inconsistent)
        assert any("does not reflect" in problem for problem in problems)

    def test_complete_human_review_record_is_accepted(self) -> None:
        reviewed = replace(
            CONTRACT,
            verification_status=VerificationStatus.HUMAN_REVIEWED,
            human_review=HumanReview(
                reviewer="A. Reviewer",
                reviewed_on=date(2026, 12, 16),
                artifact="docs/verification/water_content.md",
            ),
        )
        assert contract_problems(reviewed) == ()

    def test_blank_method_is_rejected(self) -> None:
        broken = replace(CONTRACT, calculation_method="short")
        assert contract_problems(broken) != ()

    def test_validate_contract_raises_and_lists_problems(self) -> None:
        broken = replace(CONTRACT, assumptions=(), limitations=())
        with pytest.raises(ValueError, match="invalid contract"):
            validate_contract(broken)


def test_contract_is_immutable() -> None:
    """A contract cannot be mutated after registration."""
    with pytest.raises(Exception, match="cannot assign"):
        CONTRACT.title = "something else"  # type: ignore[misc]


class TestFurtherValidation:
    """The remaining completeness rules are enforced, not decorative."""

    def test_empty_title_is_rejected(self) -> None:
        assert any("title" in p for p in contract_problems(replace(CONTRACT, title="  ")))

    def test_empty_input_units_is_rejected(self) -> None:
        broken = replace(CONTRACT, input_units={})
        assert any("input_units" in p for p in contract_problems(broken))

    def test_empty_output_units_is_rejected(self) -> None:
        broken = replace(CONTRACT, output_units={})
        assert any("output_units" in p for p in contract_problems(broken))

    def test_complete_clause_review_without_a_standard_is_rejected(self) -> None:
        broken = replace(
            CONTRACT,
            standards=(),
            clause_review_status=ClauseReviewStatus.COMPLETE,
        )
        assert any("clause review" in p for p in contract_problems(broken))

    def test_human_review_without_evidence_is_rejected(self) -> None:
        from datetime import date

        broken = replace(
            CONTRACT,
            verification_status=VerificationStatus.HUMAN_REVIEWED,
            verification_evidence=(),
            human_review=HumanReview(
                reviewer="A. Reviewer",
                reviewed_on=date(2026, 12, 16),
                artifact="docs/verification/x.md",
            ),
        )
        assert any("verification_evidence" in p for p in contract_problems(broken))
