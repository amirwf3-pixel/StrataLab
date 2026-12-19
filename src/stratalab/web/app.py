"""HTTP routes for the StrataLab graphical interface.

The interface exists to make the engine's own documents easier to read, not to
wrap them in a second opinion. Each page collects the inputs of one registered
procedure, calls :func:`stratalab.web.engine.run`, and renders the resulting
output document: status, result, calculation basis, references, verification
statement, trace and diagnostics. The same document is offered for download.

The server is a development server for a single local operator. It has no
accounts, no database and no network services of its own, and it binds to the
loopback interface by default.
"""

from __future__ import annotations

import argparse
import importlib.metadata
import os
from dataclasses import dataclass
from typing import Any
from urllib.parse import urlsplit

from flask import Flask, Response, abort, render_template, request
from werkzeug.exceptions import HTTPException
from werkzeug.middleware.proxy_fix import ProxyFix

from stratalab.web import chart, engine, forms

#: Headers sent on every response. The policy is deliberately static: this
#: application serves no third-party content and makes no network requests, so
#: the browser can be told exactly what the pages use. ``style-src`` keeps
#: ``'unsafe-inline'`` because the passing-band plot carries its own ``<style>``
#: block; removing that block is the change that would allow the stricter value.
_SECURITY_HEADERS: dict[str, str] = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "no-referrer",
    "Permissions-Policy": "geolocation=(), camera=(), microphone=()",
    "Content-Security-Policy": (
        "default-src 'self'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'; "
        "img-src 'self' data:; object-src 'none'; script-src 'self'; "
        "style-src 'self' 'unsafe-inline'"
    ),
}

#: How long a public informational page may be cached. Calculation responses,
#: error responses and unmatched responses are never cached (see below).
_CACHEABLE_SECONDS = 300

#: Title and body of the styled error pages. They never echo the exception text,
#: a submitted value, a traceback or an internal path.
_ERROR_PAGES: dict[int, tuple[str, str]] = {
    400: (
        "Request not understood",
        "The submitted form could not be read. Go back, correct the highlighted values "
        "and submit again.",
    ),
    405: (
        "Method not allowed",
        "That address exists, but it does not accept this request method.",
    ),
    413: (
        "Submission too large",
        "The submitted form is larger than the 1 MiB limit this service accepts. Reduce the "
        "number of sieve rows or the length of a note and submit again.",
    ),
    403: (
        "Submission refused",
        "This form may only be submitted from the page that served it, so a request from another "
        "site was refused before any value was read.",
    ),
    429: (
        "Too many requests",
        "This client has sent more requests than the service accepts in a short period. "
        "Wait a moment and try again.",
    ),
    500: (
        "Calculation page unavailable",
        "The page could not be produced, so no result was produced and nothing was stored. "
        "Try again; if the problem persists, the same inputs can be calculated with the "
        "command line.",
    ),
}


def _format_number(value: Any) -> str:
    """Format a number for display without changing what it represents.

    Args:
        value: The value to format; only numbers reach this filter.

    Returns:
        The value to six significant digits. Integral values keep a decimal
        point so that a computed quantity is not read as a count.
    """
    if isinstance(value, bool):  # pragma: no cover - templates test for booleans first
        return "true" if value else "false"
    if isinstance(value, int):
        return str(value)
    text = f"{float(value):.6g}"
    if "e" in text or "E" in text or "." in text:
        return text
    return f"{text}.0"


@dataclass(frozen=True)
class Page:
    """A procedure page: how it is addressed, built and titled."""

    slug: str
    """URL segment, for example ``water-content``."""

    procedure_id: str
    """Canonical identifier in the procedure registry."""

    template: str
    """Template that renders the page."""

    nav_label: str
    """Short label used in the navigation bar."""

    summary: str
    """One-sentence description of what the procedure computes."""


PAGES: tuple[Page, ...] = (
    Page(
        slug="water-content",
        procedure_id="water_content",
        template="water_content.html",
        nav_label="Water content",
        summary=(
            "Gravimetric water content from the mass of water removed by drying, "
            "divided by the mass of dry soil solids."
        ),
    ),
    Page(
        slug="specific-gravity",
        procedure_id="specific_gravity",
        template="specific_gravity.html",
        nav_label="Specific gravity",
        summary=(
            "Specific gravity of soil solids from a pycnometer mass balance, "
            "reported at the test temperature and corrected to 20 degC."
        ),
    ),
    Page(
        slug="particle-size-distribution",
        procedure_id="particle_size_distribution",
        template="particle_size_distribution.html",
        nav_label="Particle size",
        summary=(
            "Sieve analysis reported as lower and upper passing bounds, because "
            "the mass that was not recovered has no known size distribution."
        ),
    ),
)

_PAGES_BY_SLUG = {page.slug: page for page in PAGES}


def _page_or_404(slug: str) -> Page:
    """Return the page registered under ``slug``.

    Args:
        slug: URL segment.

    Returns:
        The matching page.

    Raises:
        NotFound: If no page uses that slug.
    """
    page = _PAGES_BY_SLUG.get(slug)
    if page is None:
        abort(404)
    return page


def _submitted_pairs() -> list[tuple[str, str]]:
    """Return the submitted fields, preserving repeated keys.

    The download route accepts the same encoding as the page, so the result
    document is produced from the user's own inputs and not from a value
    embedded in the page.

    Returns:
        ``(name, value)`` pairs in submission order.
    """
    return [(key, value) for key, value in request.form.items(multi=True)]


def _render_page(
    page: Page,
    *,
    form_state: forms.FormState | None = None,
    run: engine.EngineRun | None = None,
    submitted: list[tuple[str, str]] | None = None,
    status: int = 200,
) -> tuple[str, int]:
    """Render a procedure page with its form and, when present, its result.

    Args:
        page: The page being rendered.
        form_state: Values and field errors to redisplay.
        run: The engine's output, when a calculation was performed.
        submitted: The raw submitted fields, so the result can be downloaded.
        status: HTTP status code.

    Returns:
        The rendered HTML and the status code.
    """
    contract = engine.contract_for(page.procedure_id)
    document = run.document if run is not None else None
    chart_svg = ""
    if run is not None and run.ok and page.procedure_id == "particle_size_distribution":
        chart_svg = chart.passing_band_svg(run.document["result"])

    html = render_template(
        page.template,
        page=page,
        pages=PAGES,
        current_slug=page.slug,
        contract=contract,
        state=form_state or forms.FormState(),
        run=run,
        document=document,
        chart_svg=chart_svg,
        submitted=submitted or [],
        mass_units=forms.MASS_UNITS,
        length_units=forms.LENGTH_UNITS,
        methods=forms.METHODS,
        default_method=forms.DEFAULT_METHOD,
    )
    return html, status


def _origin_parts(scheme: str, host: str) -> tuple[str, str, int | None]:
    """Reduce a scheme and host to the parts that identify an origin.

    Args:
        scheme: URL scheme.
        host: Host, optionally with a port.

    Returns:
        The lower-cased scheme, the lower-cased host name and the effective
        port, so that ``https://example.com`` and ``https://example.com:443``
        compare equal.
    """
    scheme = scheme.lower()
    parts = urlsplit(f"//{host}")
    port = parts.port
    if port is None:
        port = 443 if scheme == "https" else 80 if scheme == "http" else None
    return scheme, (parts.hostname or "").lower(), port


def _same_origin(origin: str, scheme: str, host: str) -> bool:
    """Report whether a browser-reported origin matches the served origin.

    Args:
        origin: Value of the ``Origin`` header.
        scheme: Scheme the application is serving.
        host: Host the application is serving.

    Returns:
        ``True`` when both describe the same scheme, host and effective port.
    """
    parts = urlsplit(origin)
    return _origin_parts(parts.scheme, parts.netloc) == _origin_parts(scheme, host)


def _package_version() -> str:
    """Return the version of the installed distribution.

    The page is built from the same artefact that is installed, so the version
    it shows is read from that artefact rather than typed into a template. A
    checkout that was never installed has no distribution to ask; the page then
    says so instead of inventing a number.

    Returns:
        The installed version, or a label for an uninstalled checkout.
    """
    try:
        return importlib.metadata.version("stratalab")
    except importlib.metadata.PackageNotFoundError:
        return "development checkout"


def create_app() -> Flask:
    """Build the Flask application.

    Returns:
        The configured application, ready to be served or tested.
    """
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = 1 << 20
    app.add_template_filter(_format_number, "num")
    # The version the pages show is the installed package's, never a literal in a
    # template: a copy edit cannot then disagree with what was built.
    app.jinja_env.globals["version"] = _package_version()

    # A hosted instance runs behind one reverse proxy that terminates TLS. The
    # middleware is opt-in: on a direct bind the forwarded headers must not be
    # trusted, because a client could then choose its own scheme and host. One
    # hop is assumed, so exactly one header of each kind is consumed.
    if os.environ.get("STRATALAB_BEHIND_PROXY") == "1":
        app.wsgi_app = ProxyFix(  # type: ignore[method-assign]
            app.wsgi_app, x_for=1, x_proto=1, x_host=1, x_port=1
        )

    @app.get("/")
    def index() -> str:
        """Render the start page.

        Returns:
            The rendered start page.
        """
        cards = [
            {"page": page, "contract": engine.contract_for(page.procedure_id)} for page in PAGES
        ]
        return render_template("index.html", pages=PAGES, cards=cards, current_slug="")

    @app.route("/<slug>", methods=["GET", "POST"])
    def procedure(slug: str) -> tuple[str, int]:
        """Render a procedure form and, on submission, its result.

        Args:
            slug: URL segment of the procedure page.

        Returns:
            The rendered page and its status code.
        """
        page = _page_or_404(slug)
        if request.method == "GET":
            return _render_page(page)

        try:
            document, _state = forms.build(page.procedure_id, request.form)
        except forms.FormError as error:
            return _render_page(page, form_state=error.state, status=400)

        run = engine.run(page.procedure_id, document)
        return _render_page(page, run=run, submitted=_submitted_pairs())

    @app.post("/<slug>/result.json")
    def result_json(slug: str) -> Response:
        """Return the complete machine-readable document of a calculation.

        Args:
            slug: URL segment of the procedure page.

        Returns:
            The engine's output document, byte for byte, when the engine
            produced a result.
        """
        page = _page_or_404(slug)
        try:
            document, _state = forms.build(page.procedure_id, request.form)
        except forms.FormError as error:
            return Response(
                response=f"the submitted values could not be read: {error}\n",
                status=400,
                mimetype="text/plain",
            )

        run = engine.run(page.procedure_id, document)
        if not run.ok:
            # The command line writes nothing when the engine rejects an input,
            # and neither does the interface: there is no result document to
            # hand out. The diagnostics stay on the page that requested it.
            return Response(
                response=(
                    "the procedure did not produce a result, so no result document "
                    f"is offered for this input; status: {run.status}\n"
                ),
                status=409,
                mimetype="text/plain",
            )

        return Response(
            response=run.json_text,
            status=200,
            mimetype="application/json",
            headers={
                "Content-Disposition": (f'attachment; filename="{page.procedure_id}-result.json"'),
                "Cache-Control": "no-store",
            },
        )

    def _error_page(code: int) -> str:
        """Render the styled page for an HTTP error code.

        Args:
            code: HTTP status code.

        Returns:
            The rendered page.
        """
        title, detail = _ERROR_PAGES.get(code, _ERROR_PAGES[500])
        return render_template("error.html", title=title, detail=detail, code=code)

    @app.errorhandler(HTTPException)
    def http_error(error: HTTPException) -> Any:
        """Render a styled page for a framework HTTP error.

        Args:
            error: The HTTP error being handled.

        Returns:
            The rendered page, its status code and, for 405, the ``Allow`` header
            the framework derived from the URL map.
        """
        code = error.code or 500
        if code == 404:
            html = render_template("not_found.html", pages=PAGES, current_slug="")
            return html, 404
        headers: dict[str, str] = {}
        if code == 405:
            allow = error.get_response().headers.get("Allow")
            if allow:
                headers["Allow"] = allow
        return _error_page(code), code, headers

    @app.errorhandler(Exception)
    def unhandled_error(error: Exception) -> Any:
        """Render the styled server-error page instead of a framework page.

        Args:
            error: The exception raised while handling the request.

        Returns:
            The rendered page and status 500.
        """
        app.logger.exception("unhandled error while serving %s", request.path)
        return _error_page(500), 500

    @app.before_request
    def refuse_cross_origin_submission() -> None:
        """Refuse a form submission that a browser reports as cross-origin.

        The application holds no session and stores nothing, so a forged request
        cannot change state anywhere. What it could do is make a visitor's
        browser compute on someone else's behalf; refusing it costs one header
        comparison. Requests without an ``Origin`` header (the command line, a
        test client) are not refused: only a browser that admits its origin is
        checked, and the check is same-origin against the host actually served.
        """
        if request.method != "POST":
            return
        origin = request.headers.get("Origin")
        if origin is None:
            return
        if origin.strip().lower() == "null":
            # Every response of this application carries ``Referrer-Policy:
            # no-referrer``, and Fetch replaces the origin of a request with
            # ``null`` when the referrer policy forbids a referrer. Chromium and
            # Firefox therefore submit a same-origin form with ``Origin: null``,
            # which this guard used to refuse: the interface could not compute at
            # all in a browser, while the CLI and the test client, which send no
            # Origin, were unaffected. The browser's own Fetch Metadata header is
            # what remains, and a browser sets it itself, so a page on another
            # origin cannot claim ``same-origin`` for it.
            if request.headers.get("Sec-Fetch-Site", "").strip().lower() == "same-origin":
                return
            abort(403)
        if not _same_origin(origin, request.scheme, request.host):
            abort(403)

    @app.after_request
    def response_policy(response: Response) -> Response:
        """Apply the security-header and cache/indexing policy to a response.

        Public informational pages are cacheable and indexable. Everything that
        carries submitted engineering data or an error is neither: a calculation
        response (``POST``), the JSON download, an automatic ``OPTIONS``, an
        error response and any unmatched response all carry
        ``Cache-Control: no-store`` and ``X-Robots-Tag: noindex``.

        Args:
            response: The response the view produced.

        Returns:
            The same response with the policy applied. A header the view set
            itself is never overwritten.
        """
        for name, value in _SECURITY_HEADERS.items():
            response.headers.setdefault(name, value)

        # HSTS is opt-in and only ever sent over TLS: announcing it on a plain
        # HTTP instance would lock a visitor's browser out of a local server.
        hsts = os.environ.get("STRATALAB_HSTS_SECONDS", "").strip()
        if hsts.isdigit() and request.is_secure:
            response.headers.setdefault(
                "Strict-Transport-Security", f"max-age={int(hsts)}; includeSubDomains"
            )

        private = (
            request.method not in {"GET", "HEAD"}
            or response.status_code >= 400
            or request.endpoint is None
        )
        if private:
            response.headers.setdefault("Cache-Control", "no-store")
            response.headers["X-Robots-Tag"] = "noindex"
        else:
            response.headers.setdefault("Cache-Control", f"public, max-age={_CACHEABLE_SECONDS}")
        return response

    return app


def main(argv: list[str] | None = None) -> int:
    """Run the interface on the loopback interface.

    Args:
        argv: Command-line arguments; defaults to ``sys.argv[1:]``.

    Returns:
        ``0`` after the server stops.
    """
    parser = argparse.ArgumentParser(
        prog="stratalab-web",
        description="Local web interface for the StrataLab calculation engine.",
    )
    parser.add_argument("--host", default="127.0.0.1", help="address to bind (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=8000, help="port to listen on (default: 8000)")
    arguments = parser.parse_args(argv)

    print(f"StrataLab interface listening on http://{arguments.host}:{arguments.port}")
    create_app().run(host=arguments.host, port=arguments.port, debug=False)
    return 0


__all__ = ["PAGES", "Page", "create_app", "main"]
