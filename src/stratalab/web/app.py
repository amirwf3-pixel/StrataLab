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
from dataclasses import dataclass
from typing import Any

from flask import Flask, Response, abort, render_template, request

from stratalab.web import chart, engine, forms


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
        default_mass_unit=forms.DEFAULT_MASS_UNIT,
        default_opening_unit=forms.DEFAULT_OPENING_UNIT,
        default_method=forms.DEFAULT_METHOD,
    )
    return html, status


def create_app() -> Flask:
    """Build the Flask application.

    Returns:
        The configured application, ready to be served or tested.
    """
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = 1 << 20
    app.add_template_filter(_format_number, "num")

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
                    f"exists for this input; status: {run.status}\n"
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

    @app.errorhandler(404)
    def not_found(_error: Exception) -> tuple[str, int]:
        """Render the not-found page.

        Args:
            _error: The HTTP error being handled.

        Returns:
            The rendered page and its status code.
        """
        return render_template("not_found.html", pages=PAGES, current_slug=""), 404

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
