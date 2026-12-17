"""Tests of the hosted entry points: ``wsgi.py`` and ``gunicorn.conf.py``.

These two files are not part of the installed package, so no unit test touches
them by default and a typo in them would only surface on the host. They are
loaded here by path, exactly as a WSGI server loads them, and only their
contract is asserted: the module exports a Flask application, and every
Gunicorn setting is a value of the type Gunicorn expects.
"""

from __future__ import annotations

import importlib.util
import os
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest
from flask import Flask

from stratalab.web.app import PAGES

ROOT = Path(__file__).resolve().parents[2]


def load_by_path(name: str, filename: str) -> ModuleType:
    """Load a top-level module from the repository root.

    Args:
        name: Module name to register.
        filename: File name in the repository root.

    Returns:
        The loaded module.
    """
    spec = importlib.util.spec_from_file_location(name, ROOT / filename)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_wsgi_module_exports_the_application() -> None:
    """A WSGI server can serve ``wsgi:application`` and gets this site."""
    wsgi = load_by_path("stratalab_wsgi_under_test", "wsgi.py")
    application = wsgi.application
    assert isinstance(application, Flask)
    assert wsgi.app is application

    assert "/" in {rule.rule for rule in application.url_map.iter_rules()}
    served = application.test_client()
    assert served.get("/").status_code == 200
    for page in PAGES:
        assert served.get(f"/{page.slug}").status_code == 200


@pytest.mark.parametrize(
    ("name", "kind"),
    [
        ("bind", str),
        ("worker_class", str),
        ("forwarded_allow_ips", str),
        ("accesslog", str),
        ("errorlog", str),
        ("workers", int),
        ("threads", int),
        ("timeout", int),
        ("max_requests", int),
        ("keepalive", int),
        ("secure_scheme_headers", dict),
    ],
)
def test_gunicorn_settings_have_the_expected_types(name: str, kind: type) -> None:
    """Every setting Gunicorn reads from the file has a usable value.

    Args:
        name: Setting name.
        kind: Expected type.
    """
    conf = load_by_path("stratalab_gunicorn_conf_under_test", "gunicorn.conf.py")
    value: Any = getattr(conf, name)
    assert isinstance(value, kind)


def test_gunicorn_bind_follows_the_injected_port(monkeypatch: pytest.MonkeyPatch) -> None:
    """A host that injects ``PORT`` gets a bind address on that port.

    Args:
        monkeypatch: Fixture used to set the environment.
    """
    monkeypatch.delenv("STRATALAB_BIND", raising=False)
    monkeypatch.setenv("PORT", "8080")
    conf = load_by_path("stratalab_gunicorn_conf_port_under_test", "gunicorn.conf.py")
    assert conf.bind == "0.0.0.0:8080"


def test_gunicorn_integer_reader_falls_back_on_bad_input() -> None:
    """An unparsable or non-positive integer keeps the default instead of crashing."""
    conf = load_by_path("stratalab_gunicorn_conf_int_under_test", "gunicorn.conf.py")
    os.environ["STRATALAB_TEST_INT"] = "not-a-number"
    try:
        assert conf._env_int("STRATALAB_TEST_INT", 7) == 7
        assert conf._env_int("STRATALAB_UNSET_INT", 7) == 7
        os.environ["STRATALAB_TEST_INT"] = "-3"
        assert conf._env_int("STRATALAB_TEST_INT", 7) == 7
        os.environ["STRATALAB_TEST_INT"] = "12"
        assert conf._env_int("STRATALAB_TEST_INT", 7) == 12
    finally:
        del os.environ["STRATALAB_TEST_INT"]
