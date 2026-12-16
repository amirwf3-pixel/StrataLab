"""Independently computed reference cases.

Each case carries the arithmetic that produced the expected value, so that a
reviewer can confirm it with a pencil. A case without a recorded derivation
is not admitted: see :func:`test_every_case_documents_its_arithmetic`.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from stratalab.procedures.water_content import calculate

_BENCHMARKS = Path(__file__).resolve().parents[1] / "fixtures" / "benchmarks_water_content.json"
_DOCUMENT: dict[str, Any] = json.loads(_BENCHMARKS.read_text(encoding="utf-8"))
_CASES: list[dict[str, Any]] = _DOCUMENT["cases"]


@pytest.mark.benchmark
@pytest.mark.parametrize("case", _CASES, ids=[case["id"] for case in _CASES])
def test_reference_case(case: dict[str, Any]) -> None:
    """The computed percentage reproduces the independent calculation."""
    outcome = calculate(case["document"])
    assert outcome.ok, outcome.diagnostics
    assert outcome.result is not None
    assert outcome.result.water_content_percent == pytest.approx(
        case["expected_percent"], rel=1e-12
    )
    assert outcome.result.reported_percent == case["expected_reported"]


@pytest.mark.provenance
def test_every_case_documents_its_arithmetic() -> None:
    """No reference case may be admitted without a recorded derivation."""
    for case in _CASES:
        assert case.get("arithmetic"), f"{case['id']} has no recorded arithmetic"
        assert case.get("description"), f"{case['id']} has no description"


@pytest.mark.provenance
def test_provenance_is_complete_and_honest() -> None:
    """The provenance record exists and does not overstate what was done."""
    provenance = _DOCUMENT["provenance"]
    for key in ("description", "method", "relation", "computed_on", "computed_by"):
        assert provenance.get(key), f"provenance is missing {key}"
    # The author of the implementation is not an independent human reviewer.
    assert provenance["human_confirmation"] == "PENDING"
    assert "not a human review" in provenance["computed_by"]


@pytest.mark.provenance
def test_benchmarks_are_internally_consistent() -> None:
    """The kilogram variant must reproduce the gram variant of the same specimen."""
    by_id = {case["id"]: case for case in _CASES}
    grams = calculate(by_id["WC-B1"]["document"])
    kilograms = calculate(by_id["WC-B3"]["document"])
    assert grams.result is not None
    assert kilograms.result is not None
    assert kilograms.result.water_content_percent == pytest.approx(
        grams.result.water_content_percent, rel=1e-12
    )
