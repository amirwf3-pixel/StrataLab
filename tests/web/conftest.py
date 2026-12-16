"""Fixtures shared by the interface tests."""

from __future__ import annotations

from collections.abc import Callable, Iterator, Mapping
from typing import Any

import pytest
from flask import Flask
from flask.testing import FlaskClient

from stratalab.web.app import create_app


@pytest.fixture(name="client")
def fixture_client() -> Iterator[FlaskClient]:
    """Return a test client for a freshly built application.

    Yields:
        A client bound to a new application instance.
    """
    app: Flask = create_app()
    app.config.update(TESTING=True)
    with app.test_client() as client:
        yield client


def as_form(document: Mapping[str, Any]) -> dict[str, list[str]]:
    """Convert an engine input document into browser form fields.

    Args:
        document: A procedure input document.

    Returns:
        The form encoding of that document, with repeated keys for the sieve
        table.
    """
    data: dict[str, list[str]] = {}

    def push(name: str, value: object) -> None:
        data.setdefault(name, []).append(str(value))

    for key, value in document.items():
        if key == "sieves":
            for row in value:
                push("sieve", row.get("sieve", ""))
                push("opening", row["opening"])
                push("retained_mass", row["retained_mass"])
        elif isinstance(value, bool):
            continue
        elif isinstance(value, int | float | str):
            push(key, value)
    return data


@pytest.fixture(name="form_of")
def fixture_form_of() -> Callable[[Mapping[str, Any]], dict[str, list[str]]]:
    """Return the document-to-form encoder.

    Returns:
        A function converting an input document into form fields.
    """
    return as_form
