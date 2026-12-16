"""Shared test helpers."""

from __future__ import annotations

import json
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

FIXTURES_DIR = Path(__file__).parent / "fixtures"


@pytest.fixture(name="load_fixture")
def fixture_load_fixture() -> Callable[[str], Any]:
    """Return a loader for JSON fixtures.

    Returns:
        A function taking a filename and returning the parsed JSON content.
    """

    def _load(name: str) -> Any:
        return json.loads((FIXTURES_DIR / name).read_text(encoding="utf-8"))

    return _load


@pytest.fixture(name="fixture_dir")
def fixture_fixture_dir() -> Path:
    """Return the path to the JSON fixtures directory.

    Returns:
        The fixtures directory.
    """
    return FIXTURES_DIR
