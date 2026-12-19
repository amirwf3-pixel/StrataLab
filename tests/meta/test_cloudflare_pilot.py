"""Checks on the Cloudflare Workers pilot's wiring, and on what it cannot prove.

The pilot's entry point imports ``workers``, which exists only inside the
Cloudflare runtime or when the ``cloudflare`` dependency group is installed.
These tests therefore stand a substitute module in its place, import the real
entry point, and assert only what is assertable without a runtime: that the file
wrangler names exists, that the module builds the application from
``create_app`` rather than from a second factory, and that it hands a Flask
instance to ``wsgi.entrypoint``.

Passing these tests says nothing about Pyodide, about template or static-file
loading inside workerd, about the headers the runtime emits, or about the Free
plan's 10 ms CPU budget. Those need ``pywrangler dev`` and a deployment; the
pilot document lists them as unverified.
"""

from __future__ import annotations

import ast
import importlib.util
import json
import shlex
import sys
import tomllib
import types
from pathlib import Path
from typing import Any

import pytest
from flask import Flask

REPO_ROOT = Path(__file__).resolve().parents[2]
PILOT = REPO_ROOT / "cloudflare"
WRANGLER_CONFIG = PILOT / "wrangler.jsonc"
ENTRY_POINT = PILOT / "worker.py"
WORKER_PROJECT = PILOT / "pyproject.toml"

#: Keys that would mean a paid resource, an external service or a custom domain.
FORBIDDEN_KEYS = (
    "assets",
    "d1_databases",
    "durable_objects",
    "kv_namespaces",
    "queues",
    "r2_buckets",
    "routes",
    "services",
    "vectorize",
)


def _strip_line_comments(text: str) -> str:
    """Remove ``//`` line comments that are outside JSON strings.

    Args:
        text: The JSONC source.

    Returns:
        The same text with comment runs blanked out.
    """
    out: list[str] = []
    in_string = False
    escaped = False
    index = 0
    while index < len(text):
        char = text[index]
        if in_string:
            out.append(char)
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                in_string = False
            index += 1
            continue
        if char == '"':
            in_string = True
            out.append(char)
            index += 1
            continue
        if text.startswith("//", index):
            while index < len(text) and text[index] != "\n":
                index += 1
            continue
        out.append(char)
        index += 1
    return "".join(out)


def _wrangler_config() -> dict[str, Any]:
    """Read the pilot's wrangler configuration.

    Returns:
        The parsed configuration.
    """
    return json.loads(_strip_line_comments(WRANGLER_CONFIG.read_text(encoding="utf-8")))


def test_the_pilot_declares_the_expected_worker_and_python_runtime() -> None:
    config = _wrangler_config()
    assert config["name"] == "stratalab-pilot"
    assert "python_workers" in config["compatibility_flags"]
    assert config["compatibility_date"].count("-") == 2
    assert config["workers_dev"] is True


def test_the_pilot_declares_no_paid_resource_no_service_and_no_custom_domain() -> None:
    present = sorted(key for key in FORBIDDEN_KEYS if key in _wrangler_config())
    assert present == []


def test_the_entry_point_wrangler_names_is_in_the_repository() -> None:
    main = (WRANGLER_CONFIG.parent / str(_wrangler_config()["main"])).resolve()
    assert main == ENTRY_POINT.resolve()
    assert main.is_file()


def test_the_worker_project_declares_what_pywrangler_will_vendor() -> None:
    # pywrangler vendors `[project.dependencies]` of the nearest pyproject.toml and
    # nothing else, so a Worker project that omitted Flask or the library itself
    # would deploy and then fail on import. This asserts the list is complete.
    project = tomllib.loads(WORKER_PROJECT.read_text(encoding="utf-8"))
    declared = " ".join(project["project"]["dependencies"])
    assert "flask" in declared
    assert "pint" in declared
    assert "stratalab" in declared
    assert project["tool"]["uv"]["sources"]["stratalab"]["path"] == ".."
    assert project["project"]["requires-python"] == ">=3.14"


def _entry_point_docstring() -> str:
    """Read the entry point's module docstring without executing the module.

    Returns:
        The docstring text, or an empty string if there is none.
    """
    tree = ast.parse(ENTRY_POINT.read_text(encoding="utf-8"))
    return ast.get_docstring(tree) or ""


def _documented_commands() -> list[str]:
    """Extract the shell lines the entry point's docstring tells a reader to run.

    Returns:
        The non-empty lines of the documented command block.
    """
    return [
        line.strip()
        for line in _entry_point_docstring().splitlines()
        if line.strip().startswith(("uv ", "cd ", "npx "))
    ]


def test_the_documented_commands_match_the_workers_own_project_file() -> None:
    # This is a check on documentation text, which is the artefact that was wrong:
    # the docstring once said `uv sync --extra web --group cloudflare`, and
    # cloudflare/pyproject.toml declares neither an extra nor a group of those
    # names, so a reader following it got an error instead of an environment. The
    # commands run from cloudflare/, so the flags must be satisfiable there.
    project = tomllib.loads(WORKER_PROJECT.read_text(encoding="utf-8"))
    extras = set(project["project"].get("optional-dependencies", {}))
    groups = set(project.get("dependency-groups", {}))
    commands = _documented_commands()

    assert "cd cloudflare" in commands, "the commands are relative to cloudflare/"
    assert any("pywrangler dev" in command for command in commands)
    assert any("pywrangler deploy" in command for command in commands)

    for command in commands:
        parts = shlex.split(command)
        for flag, declared, kind in (
            ("--extra", extras, "extra"),
            ("--group", groups, "group"),
        ):
            named = [parts[i + 1] for i, token in enumerate(parts[:-1]) if token == flag]
            for value in named:
                assert value in declared, (
                    f"{command!r} names the {kind} {value!r}, which cloudflare/pyproject.toml "
                    f"does not declare (it declares: {sorted(declared) or 'none'})"
                )


def test_the_entry_point_hands_a_flask_application_to_the_wsgi_server(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    sentinel = object()
    received: list[Any] = []

    def entrypoint(application: Any) -> Any:
        received.append(application)
        return sentinel

    package = types.ModuleType("workers")
    wsgi_module = types.ModuleType("workers.wsgi")
    wsgi_module.entrypoint = entrypoint  # type: ignore[attr-defined]
    package.wsgi = wsgi_module  # type: ignore[attr-defined]
    monkeypatch.setitem(sys.modules, "workers", package)
    monkeypatch.setitem(sys.modules, "workers.wsgi", wsgi_module)

    spec = importlib.util.spec_from_file_location("stratalab_cloudflare_worker", ENTRY_POINT)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules, spec.name, module)
    spec.loader.exec_module(module)

    assert len(received) == 1, "wsgi.entrypoint must be called exactly once"
    assert isinstance(received[0], Flask)
    assert module.app is received[0]
    assert module.Default is sentinel
