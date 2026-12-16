"""Repository-level invariants.

These tests do not check arithmetic. They check that the project keeps the
promises it makes about itself: that the core is pure, that claims are not
overstated, and that every registered procedure is fully described.
"""

from __future__ import annotations

import ast
from pathlib import Path

import pytest

from stratalab.core.conformance import BANNED_STEMS
from stratalab.core.contract import BasisType, VerificationStatus, contract_problems
from stratalab.procedures import registered_procedures

REPO_ROOT = Path(__file__).resolve().parents[2]
SRC = REPO_ROOT / "src" / "stratalab"
REGISTRY_DATA = SRC / "core" / "references" / "data"

#: The only file permitted to contain claim vocabulary, because it defines the prohibition.
_CLAIM_VOCABULARY_OWNER = SRC / "core" / "conformance.py"

_DETERMINISM_FORBIDDEN = (".now(", ".today(", "time.time(", "random.", "uuid4", "os.urandom")


def _python_files() -> list[Path]:
    """List every Python module in the package.

    Returns:
        Sorted module paths.
    """
    return sorted(SRC.rglob("*.py"))


def _string_literals(path: Path) -> list[str]:
    """Extract every string constant from a module, including docstrings.

    Args:
        path: Module to inspect.

    Returns:
        All string constants in the file.
    """
    tree = ast.parse(path.read_text(encoding="utf-8"))
    return [
        node.value
        for node in ast.walk(tree)
        if isinstance(node, ast.Constant) and isinstance(node.value, str)
    ]


class TestClaimVocabulary:
    """The project must not use claim language it is not entitled to."""

    def test_source_contains_no_claim_vocabulary(self) -> None:
        offenders: list[str] = []
        for path in _python_files():
            if path == _CLAIM_VOCABULARY_OWNER:
                continue
            for literal in _string_literals(path):
                lowered = literal.lower()
                found = [stem for stem in BANNED_STEMS if stem in lowered]
                if found:
                    offenders.append(f"{path.relative_to(REPO_ROOT)}: {found} in {literal[:60]!r}")
        assert not offenders, "prohibited claim vocabulary found:\n" + "\n".join(offenders)

    def test_registry_data_contains_no_claim_vocabulary(self) -> None:
        offenders: list[str] = []
        for path in sorted(REGISTRY_DATA.glob("*.toml")):
            text = path.read_text(encoding="utf-8").lower()
            found = [stem for stem in BANNED_STEMS if stem in text]
            if found:
                offenders.append(f"{path.name}: {found}")
        assert not offenders, "prohibited claim vocabulary in registry data:\n" + "\n".join(
            offenders
        )


class TestDeterminism:
    """The core must not read the clock or use randomness."""

    def test_no_clock_or_randomness_in_sources(self) -> None:
        offenders: list[str] = []
        for path in _python_files():
            text = path.read_text(encoding="utf-8")
            for token in _DETERMINISM_FORBIDDEN:
                if token in text:
                    offenders.append(f"{path.relative_to(REPO_ROOT)}: {token}")
        assert not offenders, "non-deterministic constructs found:\n" + "\n".join(offenders)


class TestLayering:
    """Dependencies point inward, so the core stays reviewable in isolation."""

    def _imports(self, path: Path) -> set[str]:
        tree = ast.parse(path.read_text(encoding="utf-8"))
        modules: set[str] = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and node.module:
                modules.add(node.module)
            elif isinstance(node, ast.Import):
                modules.update(alias.name for alias in node.names)
        return modules

    def test_core_imports_only_core(self) -> None:
        for path in sorted((SRC / "core").rglob("*.py")):
            for module in self._imports(path):
                if module.startswith("stratalab") and not module.startswith("stratalab.core"):
                    pytest.fail(f"{path.relative_to(REPO_ROOT)} imports outward: {module}")

    def test_procedures_do_not_import_the_outer_layers(self) -> None:
        forbidden = ("stratalab.cli", "stratalab.serialization")
        for path in sorted((SRC / "procedures").rglob("*.py")):
            for module in self._imports(path):
                assert not module.startswith(forbidden), (
                    f"{path.relative_to(REPO_ROOT)} imports outer layer {module}"
                )

    def test_serialisation_does_not_import_a_concrete_procedure(self) -> None:
        for module in self._imports(SRC / "serialization.py"):
            assert "procedures" not in module, (
                f"serialisation imports the procedure layer: {module}"
            )

    def test_cli_does_not_import_a_concrete_procedure(self) -> None:
        for module in self._imports(SRC / "cli.py"):
            assert not module.startswith("stratalab.procedures."), (
                f"the CLI bypasses the registry by importing {module}"
            )


class TestRegistration:
    """Everything that is registered is fully described and honest."""

    def test_every_contract_is_complete(self) -> None:
        for name, (contract, _callable) in registered_procedures().items():
            assert contract_problems(contract) == (), f"{name} is incompletely described"

    def test_no_procedure_claims_human_review_without_a_record(self) -> None:
        for name, (contract, _callable) in registered_procedures().items():
            if contract.verification_status is VerificationStatus.HUMAN_REVIEWED:
                assert contract.human_review is not None, f"{name} claims human review"
                assert contract.human_review.reviewer, f"{name} names no reviewer"
                assert contract.human_review.artifact, f"{name} cites no review artifact"

    def test_non_derived_procedures_cite_a_source(self) -> None:
        for name, (contract, _callable) in registered_procedures().items():
            if contract.basis_type is BasisType.DERIVED_RELATIONSHIP:
                continue
            assert contract.standards or contract.literature, f"{name} cites nothing"


class TestPackaging:
    """The package ships the data it needs, and the marker for type checkers."""

    def test_registry_files_are_present(self) -> None:
        assert (REGISTRY_DATA / "standards.toml").is_file()
        assert (REGISTRY_DATA / "literature.toml").is_file()

    def test_py_typed_marker_is_present(self) -> None:
        assert (SRC / "py.typed").is_file()

    def test_license_and_disclaimer_exist(self) -> None:
        assert (REPO_ROOT / "LICENSE").is_file()
        assert (REPO_ROOT / "DISCLAIMER.md").is_file()

    def test_license_is_apache_two(self) -> None:
        text = (REPO_ROOT / "LICENSE").read_text(encoding="utf-8")
        assert "Apache License" in text
        assert "Version 2.0" in text

    def test_ci_workflow_exists(self) -> None:
        assert (REPO_ROOT / ".github" / "workflows" / "ci.yml").is_file()
