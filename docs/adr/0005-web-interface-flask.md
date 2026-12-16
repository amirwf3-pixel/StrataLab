# ADR 0005 — A local web interface, and the framework chosen for it

- **Status:** accepted (2026-12-16)
- **Applies to:** `stratalab.web` — the interface only. No procedure, no arithmetic, no output field
  changes. Procedure versions are untouched, and no released document changes.
- **Related:** ADR [0001](0001-unit-handling.md) (units), ADR [0002](0002-verification-states.md)
  (verification states), ADR [0004](0004-psd-sieve-analysis-method.md) (the passing band that the
  gradation page must draw)

## Context

Until this decision the project had one interface: `stratalab calc`, which reads an input document
and writes an output document. That interface is complete — it carries the result, the trace, the
diagnostics, the calculation basis and the references — but it is a file-in, file-out interface, and
reviewing a calculation means reading JSON.

The requirement is a first interface for people, delivered without weakening anything that makes the
current engine reviewable:

1. The interface must not compute. Every number it shows must come from the engine, and the document
   it offers for download must be the document the command line writes.
2. The engine must stay free of the interface. The core keeps no I/O, no clock, no randomness and no
   web framework, and its dependency set stays at one library.
3. The project's quality gates must stay as they are: `ruff`, `ruff format --check`, `mypy`, `pytest`
   with a coverage floor, an installed-command smoke test and a wheel build that asserts its data
   files.
4. The build must be maintainable by whoever maintains the engine: server-rendered pages with a form,
   a table and a plot, not a single-page application with its own toolchain.

Two properties of the output are easy to lose in a graphical presentation and must survive it. A
sieve analysis is reported as two passing bounds whose distance apart is the mass that was not
recovered, and the procedure withholds engineering finality. A chart that interpolates one curve
between the bounds, or a panel that shows a green "finalised" badge, would be a regression dressed as
a feature.

## Decision

**Flask 3 with server-rendered Jinja templates, HTML forms, one stylesheet, and one small
progressive-enhancement script. No JavaScript framework, no build step, no bundler.**

The interface is a new package, `src/stratalab/web/`, with a deliberate shape:

- `engine.py` is the only bridge. It looks the procedure up in `registered_procedures()`, calls it,
  and passes the result to `build_output` and `dump_document` — the same three calls `cli._command_calc`
  makes. Nothing else in the package may import a procedure module, and a test enforces it.
- `forms.py` converts submitted text into the input document: numbers stay numbers, selectors are
  checked against the units the engine supports, and an unparsable value is a form error. It
  deliberately does not decide whether a record is physically sensible; missing or impossible inputs
  reach the engine and are answered by its diagnostics.
- `chart.py` draws the two passing bounds it is given. The band's width at every opening is the
  unrecovered percentage; the module fits nothing, averages nothing and emits no single curve.
- `app.py` holds the routes, the page table and the launcher. The download route re-runs the
  procedure on the submitted form and returns `dump_document`'s text, so the file is byte-identical
  to `stratalab calc` for the same input; a test asserts that by calling the CLI and comparing bytes.

Packaging follows from the layering: the web framework is an **optional extra** (`web`), the `dev`
extra includes it so the tests and CI run, the console script is `stratalab-web`, and the templates
and static assets are declared as package data so an installed wheel serves them. The launcher binds
`127.0.0.1` unless told otherwise, and the README states that the server is a single-operator
development server with no accounts, no database, no history and no telemetry.

## Why Flask, on this repository's evidence

- **It is the smallest thing that does the job.** The pages need routing, a form POST, template
  rendering with contextual escaping, and static file serving. Flask provides exactly those, in one
  dependency with two small companions (`werkzeug`, `jinja2`), and nothing else.
- **It adds no build toolchain.** No Node, no bundler, no lockfile of transitive front-end packages
  in CI. `pip install -e ".[dev]"` remains the whole setup, which is what CI already does.
- **It keeps the interface auditable.** Templates are text: a reviewer can read the page a calculation
  produces and see that no formula appears in it. The one script is 90 lines and computes nothing.
- **It fits the existing tests and gates.** `pytest` drives the real application through its test
  client, so the interface tests are ordinary tests in the existing suite and count toward the same
  coverage floor — currently 100 % of the package, interface included.
- **It keeps the core independent.** Because the extra is optional, `pint` remains the engine's only
  runtime dependency, and the pure-core rule of ADR 0001 and the meta tests is untouched.

Alternatives considered and rejected:

- **Streamlit or Gradio.** Fast to start, but they own layout, state and reruns, produce pages whose
  structure cannot be reviewed as text, make explicit unit selectors and severity-coded diagnostics
  awkward, and pull in large dependency trees for a four-page tool. The result documents must be the
  product, not a widget rendering of them.
- **FastAPI plus a JavaScript front end.** Two languages, a build step, a copy of the API contract on
  the client, and a rendering layer that the repository's Python-only quality gates do not cover.
- **`http.server` with hand-written HTML.** Removing the dependency also removes contextual escaping,
  form parsing and static-file handling, all of which would then be this project's code to get right
  and to keep right. The saving is one optional dependency; the cost is a hand-rolled web framework.
- **A desktop toolkit (Tkinter).** No browser, poor tables, no download of a document from a page,
  and no way to read the rendered interface as text in review.

## Consequences

- The wheel grows by templates, one stylesheet and one script, all asserted in CI.
- The optional extra adds a dependency surface the engine does not carry; installing the package
  without `[web]` leaves the CLI and the core exactly as they were.
- The interface cannot become a second source of engineering rules without deleting a test: the
  layering test forbids concrete procedure imports, the charts are functions of the engine's bounds,
  and the download equality test compares bytes with the command line.
- The development server is not a deployment story, and the README says so. Serving this interface
  beyond one local operator would be a separate decision with its own ADR.
- If a future procedure is registered without a page, `tests/web/test_web_pages.py` fails, so the
  interface cannot silently fall behind the registry.
