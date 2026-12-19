"""Tests of the response policy: security headers, caching, indexing, errors.

The policy is one ``after_request`` hook and one set of error handlers, so these
tests exercise it through real requests rather than calling the helpers: a
header that is only set on the happy path, or a handler that Flask's default
error page shadows, would pass a unit test and fail a launch.

The rules under test:

* every response carries the content-type, framing, referrer, permissions and
  content-security headers;
* a public informational page may be cached and indexed;
* anything that carries submitted data or an error is neither cached nor
  indexed;
* a framework error is rendered as a page of this site, without the exception
  text, and a 405 keeps the ``Allow`` header the URL map derived.
"""

from __future__ import annotations

import importlib.metadata
from typing import Any

import pytest
from flask import Flask
from flask.testing import FlaskClient

from stratalab.web import app as app_module
from stratalab.web.app import PAGES, create_app

WATER_CONTENT_FORM = {
    "mass_unit": "g",
    "container_mass": "40",
    "container_plus_moist_mass": "115",
    "container_plus_dry_mass": "100",
}

INFORMATIONAL_PATHS = ["/", *[f"/{page.slug}" for page in PAGES]]


def assert_security_headers(response: Any) -> None:
    """Assert the headers that must be on every response.

    Args:
        response: The response to inspect.
    """
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["X-Frame-Options"] == "DENY"
    assert response.headers["Referrer-Policy"] == "no-referrer"
    assert "geolocation=()" in response.headers["Permissions-Policy"]
    policy = response.headers["Content-Security-Policy"]
    assert "default-src 'self'" in policy
    assert "script-src 'self'" in policy
    assert "frame-ancestors 'none'" in policy
    assert "form-action 'self'" in policy


@pytest.mark.parametrize("path", INFORMATIONAL_PATHS)
def test_informational_pages_are_cacheable_and_indexable(client: FlaskClient, path: str) -> None:
    """The start page and the procedure pages may be cached and indexed.

    Args:
        client: Test client of the interface.
        path: Path under test.
    """
    response = client.get(path)
    assert response.status_code == 200
    assert_security_headers(response)
    assert response.headers["Cache-Control"].startswith("public")
    assert "X-Robots-Tag" not in response.headers


def test_calculation_response_is_neither_cached_nor_indexed(client: FlaskClient) -> None:
    """A response that carries a result is not stored by a cache or a crawler.

    Args:
        client: Test client of the interface.
    """
    response = client.post("/water-content", data=WATER_CONTENT_FORM)
    assert response.status_code == 200
    assert_security_headers(response)
    assert response.headers["Cache-Control"] == "no-store"
    assert response.headers["X-Robots-Tag"] == "noindex"


def test_json_download_is_neither_cached_nor_indexed(client: FlaskClient) -> None:
    """The result document keeps its no-store rule and is also not indexed.

    Args:
        client: Test client of the interface.
    """
    response = client.post("/water-content/result.json", data=WATER_CONTENT_FORM)
    assert response.status_code == 200
    assert response.headers["Content-Type"].startswith("application/json")
    assert "attachment" in response.headers["Content-Disposition"]
    assert response.headers["Cache-Control"] == "no-store"
    assert response.headers["X-Robots-Tag"] == "noindex"


@pytest.mark.parametrize(
    ("method", "path", "data", "expected"),
    [
        ("GET", "/no-such-page", None, 404),
        ("PUT", "/water-content", None, 405),
        ("OPTIONS", "/water-content", None, 200),
        ("POST", "/water-content", {"container_mass": "not-a-number"}, 400),
    ],
)
def test_error_and_automatic_responses_are_not_cached_or_indexed(
    client: FlaskClient,
    method: str,
    path: str,
    data: dict[str, str] | None,
    expected: int,
) -> None:
    """Error and automatic responses carry the restrictive half of the policy.

    Args:
        client: Test client of the interface.
        method: HTTP method.
        path: Path under test.
        data: Form data, when the method submits a body.
        expected: Expected status code.
    """
    response = client.open(path, method=method, data=data)
    assert response.status_code == expected
    assert_security_headers(response)
    assert response.headers["Cache-Control"] == "no-store"
    assert response.headers["X-Robots-Tag"] == "noindex"


def test_framework_errors_render_the_site_without_exception_detail(
    client: FlaskClient,
) -> None:
    """A 404, 405 and 413 render a page of this site, not a framework page.

    Args:
        client: Test client of the interface.
    """
    not_found = client.get("/no-such-page")
    method_not_allowed = client.put("/water-content")
    too_large = client.post("/water-content", data={"note": "x" * 2_000_000})

    for response in (not_found, method_not_allowed, too_large):
        body = response.get_data(as_text=True)
        assert response.status_code in {404, 405, 413}
        assert body.lstrip().lower().startswith("<!doctype html>")
        assert "StrataLab" in body
        for leaked in ("Werkzeug", "Traceback", "Request Entity Too Large", "EntityTooLarge"):
            assert leaked not in body

    assert "Submission too large" in too_large.get_data(as_text=True)
    assert "POST" in method_not_allowed.headers["Allow"]
    assert "no-store" in too_large.headers["Cache-Control"]


def test_unexpected_error_is_a_generic_page_and_debug_is_off() -> None:
    """An unhandled exception becomes a 500 page that reveals nothing about it.

    The exception is raised by a route added to an application built by the
    factory, with the production exception handling (no propagation) in place.
    """
    app: Flask = create_app()
    assert app.debug is False
    assert app.config["SECRET_KEY"] is None

    def explode() -> str:
        raise RuntimeError("internal detail that must not reach the page")

    app.add_url_rule("/explode", "explode", explode)
    app.config.update(TESTING=True, PROPAGATE_EXCEPTIONS=False)
    response = app.test_client().get("/explode")

    body = response.get_data(as_text=True)
    assert response.status_code == 500
    assert "Calculation page unavailable" in body
    assert "RuntimeError" not in body
    assert "internal detail" not in body
    assert "Traceback" not in body
    assert response.headers["Cache-Control"] == "no-store"


def test_json_download_failures_are_plain_text_and_not_cached(client: FlaskClient) -> None:
    """A rejected input on the download route returns text, not a page.

    Args:
        client: Test client of the interface.
    """
    response = client.post("/water-content/result.json", data={"container_mass": "not-a-number"})
    assert response.status_code == 400
    assert response.headers["Content-Type"].startswith("text/plain")
    assert response.headers["Cache-Control"] == "no-store"
    assert "<html" not in response.get_data(as_text=True)


def test_pages_do_not_claim_a_loopback_only_server(client: FlaskClient) -> None:
    """The shared footer must not tell a remote visitor that the server is local.

    Args:
        client: Test client of the interface.
    """
    body = client.get("/").get_data(as_text=True)
    assert "loopback interface only" not in body
    assert "no telemetry" in body


def test_forwarded_headers_are_trusted_only_when_declared(monkeypatch: pytest.MonkeyPatch) -> None:
    """Proxy headers are ignored unless the deployment says it is behind a proxy.

    Args:
        monkeypatch: Fixture used to set and clear the deployment variable.
    """
    forwarded = {"X-Forwarded-Proto": "https", "X-Forwarded-Host": "stratalab.example"}
    probe = {"url": ""}

    def echo_url() -> str:
        from flask import request

        probe["url"] = request.url
        return "ok"

    monkeypatch.delenv("STRATALAB_BEHIND_PROXY", raising=False)
    direct: Flask = create_app()
    direct.add_url_rule("/probe", "probe", echo_url)
    direct.test_client().get("/probe", headers=forwarded)
    assert probe["url"].startswith("http://localhost/probe")

    monkeypatch.setenv("STRATALAB_BEHIND_PROXY", "1")
    hosted: Flask = create_app()
    hosted.add_url_rule("/probe", "probe", echo_url)
    hosted.test_client().get("/probe", headers=forwarded)
    assert probe["url"].startswith("https://stratalab.example/probe")


def test_hsts_is_sent_only_over_tls_and_only_when_configured(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """HSTS is opt-in and never announced over plain HTTP.

    Args:
        monkeypatch: Fixture used to set and clear the deployment variable.
    """
    monkeypatch.delenv("STRATALAB_HSTS_SECONDS", raising=False)
    plain = create_app()
    unconfigured = plain.test_client().get("/", headers={"X-Forwarded-Proto": "https"})
    assert "Strict-Transport-Security" not in unconfigured.headers

    monkeypatch.setenv("STRATALAB_HSTS_SECONDS", "31536000")
    monkeypatch.setenv("STRATALAB_BEHIND_PROXY", "1")
    hosted: Flask = create_app()
    over_tls = hosted.test_client().get("/", headers={"X-Forwarded-Proto": "https"})
    assert over_tls.headers["Strict-Transport-Security"] == "max-age=31536000; includeSubDomains"
    over_http = hosted.test_client().get("/")
    assert "Strict-Transport-Security" not in over_http.headers

    monkeypatch.setenv("STRATALAB_HSTS_SECONDS", "not-a-number")
    invalid: Flask = create_app()
    response = invalid.test_client().get("/", headers={"X-Forwarded-Proto": "https"})
    assert "Strict-Transport-Security" not in response.headers


def test_start_page_states_the_installed_package_version(client: FlaskClient) -> None:
    """The version on the page is the installed distribution's, not a template literal.

    Args:
        client: Test client of the interface.
    """
    body = client.get("/").get_data(as_text=True)
    try:
        expected = importlib.metadata.version("stratalab")
    except importlib.metadata.PackageNotFoundError:
        expected = "development checkout"
    assert f"engine {expected}" in body
    assert "Version 1" not in body


def test_version_falls_back_when_no_distribution_is_installed(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """An uninstalled checkout says so rather than inventing a version number.

    Args:
        monkeypatch: Fixture used to make the metadata lookup fail.
    """

    def missing(_name: str) -> str:
        raise importlib.metadata.PackageNotFoundError(_name)

    monkeypatch.setattr(app_module.importlib.metadata, "version", missing)
    body = create_app().test_client().get("/").get_data(as_text=True)
    assert "engine development checkout" in body


def test_a_browser_submission_with_a_null_origin_is_accepted(client: FlaskClient) -> None:
    """A same-origin submission a browser marks with ``Origin: null`` is served.

    Every response carries ``Referrer-Policy: no-referrer``, and Fetch replaces a
    request's origin with ``null`` when the referrer policy forbids a referrer.
    Chromium and Firefox consequently post this application's own forms with
    ``Origin: null``; before this test existed, that submission was refused with
    403 and no calculation could be run in a browser at all.

    Args:
        client: Test client of the interface.
    """
    accepted = client.post(
        "/water-content",
        data=WATER_CONTENT_FORM,
        headers={"Origin": "null", "Sec-Fetch-Site": "same-origin"},
    )
    assert accepted.status_code == 200
    assert "Water content" in accepted.get_data(as_text=True)
    assert accepted.headers["Referrer-Policy"] == "no-referrer"


def test_a_null_origin_is_refused_without_same_origin_metadata(client: FlaskClient) -> None:
    """``Origin: null`` is not a pass by itself: the browser must say same-origin.

    Args:
        client: Test client of the interface.
    """
    cross_site = client.post(
        "/water-content",
        data=WATER_CONTENT_FORM,
        headers={"Origin": "null", "Sec-Fetch-Site": "cross-site"},
    )
    assert cross_site.status_code == 403

    bare = client.post("/water-content", data=WATER_CONTENT_FORM, headers={"Origin": "null"})
    assert bare.status_code == 403

    same_site = client.post(
        "/water-content",
        data=WATER_CONTENT_FORM,
        headers={"Origin": "null", "Sec-Fetch-Site": "same-site"},
    )
    assert same_site.status_code == 403


def test_cross_origin_submission_is_refused(client: FlaskClient) -> None:
    """A POST a browser marks as cross-origin is refused before it is read.

    Args:
        client: Test client of the interface.
    """
    refused = client.post(
        "/water-content",
        data=WATER_CONTENT_FORM,
        headers={"Origin": "https://attacker.example"},
    )
    assert refused.status_code == 403
    body = refused.get_data(as_text=True)
    assert "Submission refused" in body
    assert refused.headers["Cache-Control"] == "no-store"

    same_origin = client.post(
        "/water-content",
        data=WATER_CONTENT_FORM,
        headers={"Origin": "http://localhost"},
    )
    assert same_origin.status_code == 200

    no_origin = client.post("/water-content", data=WATER_CONTENT_FORM)
    assert no_origin.status_code == 200


def test_origin_comparison_ignores_a_default_port(client: FlaskClient) -> None:
    """A same-origin submission written with an explicit default port is accepted.

    Args:
        client: Test client of the interface.
    """
    accepted = client.post(
        "/water-content",
        data=WATER_CONTENT_FORM,
        headers={"Origin": "http://localhost:80"},
    )
    assert accepted.status_code == 200

    other_port = client.post(
        "/water-content",
        data=WATER_CONTENT_FORM,
        headers={"Origin": "http://localhost:8080"},
    )
    assert other_port.status_code == 403
