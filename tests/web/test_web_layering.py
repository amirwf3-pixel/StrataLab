"""Invariants of the interface layer.

The graphical interface is allowed to move data between a browser and the
engine. It is not allowed to reach around the engine: no concrete procedure
imports, no command-line imports, and no second copy of the units or the
calculation routes the engine supports.
"""

from __future__ import annotations

import ast
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

from stratalab.core import units
from stratalab.procedures import registered_procedures
from stratalab.serialization import build_output, dump_document
from stratalab.web import engine, forms
from stratalab.web.app import PAGES

WEB_PACKAGE = Path(__file__).resolve().parents[2] / "src" / "stratalab" / "web"

ALLOWED_PREFIXES = (
    "flask",
    "werkzeug",
    "stratalab.core",
    "stratalab.serialization",
    "stratalab.web",
)

STDLIB = frozenset(sys.stdlib_module_names)


def imported_modules(path: Path) -> set[str]:
    """Return the modules a source file imports.

    Args:
        path: The file to read.

    Returns:
        Dotted module names, including relative imports resolved to absolute
        names.
    """
    tree = ast.parse(path.read_text(encoding="utf-8"))
    modules: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            modules.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            modules.add(node.module)
    return modules


def web_sources() -> list[Path]:
    """Return the interface's Python sources.

    Returns:
        All modules in the interface package.
    """
    return sorted(WEB_PACKAGE.rglob("*.py"))


def test_web_modules_import_only_the_engine_layers() -> None:
    """The interface imports the registry, the output builder and itself."""
    offenders: dict[str, set[str]] = {}
    for path in web_sources():
        for module in imported_modules(path):
            allowed = (
                module.split(".")[0] in STDLIB
                or module == "stratalab.procedures"
                or module.startswith(ALLOWED_PREFIXES)
            )
            if not allowed:
                offenders.setdefault(path.name, set()).add(module)

    assert not offenders, f"the interface imports outside its layers: {offenders}"


def test_web_layer_never_imports_a_concrete_procedure() -> None:
    """Procedures are reached through the registry, never imported directly."""
    for path in web_sources():
        for module in imported_modules(path):
            assert not module.startswith("stratalab.procedures."), (
                f"{path.name} bypasses the registry by importing {module}"
            )


def test_web_layer_never_imports_the_command_line() -> None:
    """The interface does not depend on the CLI module."""
    for path in web_sources():
        assert "stratalab.cli" not in imported_modules(path)


def test_unit_choices_are_the_engine_units() -> None:
    """The selectors offer exactly the units the engine accepts."""
    assert forms.MASS_UNITS == units.SUPPORTED_MASS_UNITS
    assert forms.LENGTH_UNITS == units.SUPPORTED_LENGTH_UNITS
    assert forms.DEFAULT_MASS_UNIT in forms.MASS_UNITS
    assert forms.DEFAULT_OPENING_UNIT in forms.LENGTH_UNITS


def test_calculation_routes_are_the_routes_the_contract_declares() -> None:
    """The method selector matches the routes named in the contract."""
    contract = registered_procedures()["specific_gravity"][0]
    description = contract.input_units["method"]
    declared = tuple(part.strip() for part in description.split("one of:", 1)[1].split(","))

    assert declared == forms.METHODS
    assert forms.DEFAULT_METHOD in forms.METHODS


def test_every_page_belongs_to_a_registered_procedure() -> None:
    """Pages and the registry cannot drift apart silently."""
    registered = set(registered_procedures())
    page_procedures = {page.procedure_id for page in PAGES}

    assert page_procedures == registered
    assert len({page.slug for page in PAGES}) == len(PAGES)


def test_the_bridge_returns_the_engine_document(
    load_fixture: Callable[[str], Any],
) -> None:
    """What the interface displays is the output builder's document, not a copy."""
    document = load_fixture("wc_g_basic.json")
    contract, calculate = registered_procedures()["water_content"]

    run = engine.run("water_content", document)

    assert run.document == build_output(document, calculate(document), contract)
    assert run.json_text == dump_document(run.document)
    assert run.status == "ok"
    assert run.ok


def test_the_bridge_refuses_an_unregistered_procedure(load_fixture: Callable[[str], Any]) -> None:
    """There is no path to a calculation that is not registered."""
    with pytest.raises(KeyError):
        engine.run("hydrometer", {})
    with pytest.raises(KeyError):
        engine.contract_for("hydrometer")


def test_the_bridge_reports_the_withheld_status_it_is_given() -> None:
    """A rejected run is a rejection, and its document carries no result."""
    document = {
        "mass_unit": "g",
        "container_mass": -5.0,
        "container_plus_moist_mass": 115.0,
        "container_plus_dry_mass": 100.0,
    }

    run = engine.run("water_content", document)

    assert run.status == "rejected"
    assert not run.ok
    assert run.document["result"] is None
    assert run.document["diagnostics"]
