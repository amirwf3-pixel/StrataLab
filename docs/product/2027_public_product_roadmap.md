# StrataLab 2027 public product roadmap

**Status:** assessment and plan only. No implementation, no commitments, no dates.
**Prepared:** 2026-12-17, against commit `a59cec70026ec14c22c97f36f75a21753c98c306` (`main`).
**Dates:** every date in this document labels the event written beside it — a commit, an observation, a
review, a release, or the day the document itself was written — never the day a file happened to be
saved. Appendix A.10 records the pass that reconciled these dates with repository evidence.
**Revision 2:** corrected against an independent adversarial review (see Appendix A for the finding-by-finding
correction record).
**Scope:** turning the existing deterministic calculation engine and its local web interface into a
public web product, without weakening any property the engine already guarantees.

> **Readiness update, 2026-12-17, later than the drafting of this roadmap.** Three things this document
> records as open have since changed, and none of them silently:
>
> 1. **The reviewer gate is gone by the owner's direction.** The owner directed that the M6 review be
>    performed as an internal AI-assisted assessment by the project manager and the Arena agent, and that
>    no external human reviewer be sought. *"No independent reviewer is available"* (§0 finding 4) is
>    therefore no longer a blocker; the review itself still has to happen, and its record —
>    [`launch-readiness-and-go-no-go.md`](launch-readiness-and-go-no-go.md) — states plainly that it is
>    **incomplete** wherever its inputs do not exist. No human approval exists and none is claimed.
> 2. **The caching and header defects of §0 finding 5 are fixed.** Every response now carries the
>    security-header set; calculation responses, the JSON download, every error and every unmatched path
>    carry `Cache-Control: no-store` and `X-Robots-Tag: noindex`; public informational pages stay
>    cacheable and indexable. Tests: `tests/web/test_web_response_policy.py`.
> 3. **The interface now has a server entry point.** `wsgi.py`, `gunicorn.conf.py`, `Dockerfile` and
>    [`docs/operations/deployment.md`](../operations/deployment.md) exist, and CI builds and serves the
>    container. No deployment has been performed and **no public URL exists**.
> 4. **The contrast defects of §0 findings 2–3 and of AX1, AX2 and §9.2 are fixed.** The remediation
>    (`15dfeb0`) darkened four colour values and added `tests/web/test_contrast.py`. Measured current
>    values: control boundary `#758fa9` **3.36 : 1** on `#ffffff`, **3.27** on `#fbfcfd`, **3.15** on
>    `#f6f8fa`; chart axis `#7c8d9e` **3.41** on white, **3.32** on `#fbfcfd`; chart ticks `#7c91a9`
>    **3.24** on white, **3.15** on `#fbfcfd`; `--muted` `#627281` **4.95 / 4.82 / 4.65 : 1** on the same
>    three backgrounds. The ratios quoted further down this document are the **pre-fix audit values**,
>    kept as history and labelled where they appear. These figures measure declared colours by computed
>    test, not rendered pixels; they are not an audit and not a conformance result.
>
> This note records the change; it does not rewrite the roadmap's history. Where a later statement in
> this document describes today's state and disagrees with this note, this note and the assessment govern.

> This document is a plan, not evidence. It records what the repository contains as of the commit
> above, what external sources say, and what is being recommended. It is not a verification record,
> not an engineering review, and not a statement about any procedure's numerical correctness. No
> browser was opened, no screen reader was run, nothing was deployed, and nothing was measured in
> this revision.

---

## 1. Executive summary

**Verdict.** The hard part of this product already exists and is unusually well guarded: a pure,
deterministic calculation core with a contract, trace, diagnostics and verification state attached to
every result, plus a presentation layer that provably contains no engineering arithmetic. What does
not exist is everything that sits between a repository and a public service that strangers rely on:
an accessible and responsive interface, a deployment path, a public information architecture, legal
and editorial pages, an abuse story, response-caching discipline, and a public-facing account of what
the engine does **not** establish. The gap is in the shell, not in the mathematics — with two
exceptions that are editorial and organisational rather than technical.

**Six conclusions.**

1. **Keep Flask; do not migrate.** The architecture already enforces the property a rewrite would be
   undertaken to obtain — the interface cannot compute, because `src/stratalab/web/` may not import a
   concrete procedure and the tests check it. A single-page-application rewrite would add a build
   chain, a client state layer and a JavaScript dependency to a product whose entire value is that a
   result arrives from a server-side engine with a trace. Conditions that would reverse this decision
   are recorded in §13.5. `[R]`
2. **The cheapest high-value text defect is contrast.** The secondary text colour `--muted`
   (`#6b7c8c`) yields **4.30:1 on `#ffffff`**, **4.04:1 on `#f6f8fa`** and **4.18:1 on `#fbfcfd`**
   (`--surface-alt`), below the 4.5:1 minimum for normal-size text, and it is the colour of the
   explanatory text that carries the epistemic caveats — including `table.data th`, the column
   headings of every numeric table. `[V — computed from the declared hex values with the WCAG
   relative-luminance formula]` **Remediated 2026-12-17 (`15dfeb0`): `--muted` is now `#627281`, measuring
   4.95 / 4.82 / 4.65 : 1 on `#ffffff`, `#fbfcfd` and `#f6f8fa`.**
3. **The larger accessibility defect is non-text contrast, which no earlier draft addressed.** Input
   borders compute to **1.58:1** on white and the chart axis to **2.45:1**, against WCAG 2.2
   1.4.11's 3:1 requirement for interface components and meaningful graphics. This affects the
   primary control users touch. `[V — computed]` (§3.4, §5.1, §9.2) **Remediated 2026-12-17 (`15dfeb0`):
   the control boundary is now `#758fa9` (3.36 / 3.27 / 3.15 : 1 on white, `#fbfcfd`, `#f6f8fa`), the
   chart axis `#7c8d9e` (3.41 on white, 3.32 on `#fbfcfd`) and the tick marks `#7c91a9` (3.24 on white,
   3.15 on `#fbfcfd`).**
4. **Two launch blockers are not technical.** No independent reviewer is available (`D3`) and the
   edition status of two of three cited standards is `not_verified` in the registry. A public service
   must present both facts, not conceal them; the roadmap therefore treats "publish the withheld
   state truthfully" as a phase, not a disclaimer. `[V]`
5. **Response caching and CSP are two concrete defects the plan must fix, not mention.** The JSON
   download already sets `Cache-Control: no-store`, but the HTML result page does not (§3.3); and the
   chart emits an inline `<style>` element (`chart.py:324-325`) which a strict
   `default-src 'self'` policy blocks. Both are launch blockers with defined fixes. `[V]`
6. **The numerical-output protection was overstated in revision 1 and is now budgeted as work.** No
   golden-document or snapshot harness exists; protection today is benchmark numeric assertions plus
   top-level key-set assertions. A canonical-document snapshot harness is Phase 1 work with its own
   acceptance criteria and a permanent cross-phase gate. `[V]`

**Roadmap at a glance** (8 phases, no calendar commitments; see §11 for the full specification and
§11.10 for the dependency map):

| # | Phase | Blocking public launch? | Priority | Complexity |
| --- | --- | --- | --- | --- |
| 0 | Truth pass, route/IA contract and freeze preparation, claims register, ADR seeds, and the **legal and about content gate (D-1)** — **builds no route**, but cannot be accepted without an owner decision and a qualified adviser's review | **Yes** | P0 | Low in code; **externally gated** — the phase can finish three of five criteria alone, and the other two wait on D-1 |
| 1 | First route increment (§8.2 pairs scheduled for this phase, **including the four informational pages**), accessibility and responsive correctness, snapshot harness, browser tests | **Yes** | P0 | Medium–High — enlarged by the four informational pages; an **unestimated scope increase**, not a re-estimate |
| 2 | Deployment hardening, staging, headers/CSP, privacy caching, observability | **Yes** | P0 | Medium |
| 3 | Public information architecture (content pages) | **Yes** (minimum subset) | P0/P1 | Medium |
| 4 | Machine interface, input contract, schema governance | No | P1 | Medium |
| 5 | Verification depth, edition currency, procedure admission | No | P1 | High |
| 6 | Calculation record: 6a print CSS, 6b server-side PDF | No | P1/P2 | Medium/High |
| 7 | Accounts, persistence, commercial features | No — decision-gated | P2 | High |

---

## 2. Scope, method, evidence classes, verification methods, limitations

### 2.1 Method

The assessment had three inputs, and only three.

1. **Repository inspection** — read-only: file inventory, line counts, source and template inspection,
   CSS token extraction, CI workflow inspection, and arithmetic derived from values in the repository
   (line counts, contrast ratios).
2. **GitHub-accessible state** — branch, commit, workflow runs, tag and release state, as already
   established for commit `a59cec7`.
3. **Public web research** — vendor product pages and standards/accessibility/deployment documentation
   fetched during preparation. Sources are listed in §14.1 with the specific claim each supports.

### 2.2 Evidence classes

Every substantive claim carries one tag. The executive summary uses the same tags.

| Tag | Meaning | What it is not |
| --- | --- | --- |
| `[V]` | **Verified repository fact** — read directly from the repository or an authoritative source, or arithmetic derived solely from values in it. | Not a measurement in a browser, not a deployment result, not a test executed for this document. |
| `[E]` | **External research finding** — what a named external source says, cited in §14.1. | Not an endorsement, not a capability audit of a vendor. |
| `[R]` | **Product recommendation** — a judgement made here, with its reasoning, or a recorded decision. | Not a fact about the repository or the world. |
| `[U]` | **Unresolved item** — believed but not established, listed in §14.3 with the method and owner that would settle it. | Not to be relied on for a decision without that check. |

### 2.3 Verification methods

Every acceptance criterion in §11 names one of these methods. A criterion without a method is not a
criterion, and no method is claimed as executed anywhere in this document.

| ID | Method | Runs where | Evidence artefact |
| --- | --- | --- | --- |
| **M1** | Automated unit/integration test through the Flask test client | CI, Python 3.11–3.13 | pytest output, coverage report |
| **M2** | Automated static or derived check (AST walk, HTML/ARIA parse, contrast computation, grep-class assertion) | CI | pytest output |
| **M3** | Automated browser test (Playwright, headless Chromium plus one Firefox run), fixed viewports 360 / 768 / 1280 CSS px | CI job added in Phase 1 | Trace, screenshot, assertion log |
| **M4** | Manual assistive-technology pass (NVDA on Windows or VoiceOver on macOS), keyboard only, recorded | Operator's machine, recorded in `docs/verification/` | Dated note naming AT, browser and versions |
| **M5** | Deployment verification against staging or production (HTTP client assertions on headers, status codes and bodies) | Target environment | Runbook entry with command output |
| **M6** | Review of a document, claim or snapshot diff by a named person | Pull request | Review record |
| **M7** | Field measurement in production (aggregate, cookie-free) | Production | Recorded metric with date and sample basis |

**Rules that follow from these methods.** Source inspection is never accepted as proof of rendered
behaviour (M1/M2 cannot establish layout, focus movement, target size in CSS pixels, or chart
legibility). Screenshot comparison alone is never accepted as proof of accessibility. A manual pass
(M4) is evidence of *that pass*, on *that* AT/browser combination, at *that* date — not a general
statement of accessibility.

### 2.4 What this assessment did not do

- No browser was opened; no page was rendered, zoomed, resized, printed or scanned by an automated
  accessibility tool. Interface findings are read from template, CSS and JavaScript source, and
  contrast values are arithmetic. `[V]`
- No performance was measured. No Lighthouse, Core Web Vitals, or load result is reported anywhere in
  this document, and none should be inferred from it.
- No user, customer, or domain expert was interviewed, and no competitor product was used.
- No standard text was read and none is quoted; the constraint that governs this is in §5.5 and §14.
- No legal advice is given. Jurisdiction-specific obligations in §10.8 are flagged `[U]`.
- No vendor quotes were obtained; cost estimates are qualitative bands, not prices.

---

## 3. Phase A — repository and architecture audit

### 3.1 Shape of the repository

| Dimension | Value | Evidence |
| --- | --- | --- |
| Tracked files | 100 | `[V]` |
| `src/` lines | 6 500 across **24** Python modules: 18 engine/serialiser/CLI modules (5 310 lines) and **6 web modules** (1 190 lines) | `[V]` |
| `tests/` lines | ~7 074; 90 test functions before parametrisation | `[V]` |
| `docs/` lines | 3 330 across 11 files (`adr/`, `specifications/`, `standards/`, `verification/`) | `[V]` |
| Templates + static assets | 1 487 lines: 7 HTML templates (806), `app.css` (585), `app.js` (96) | `[V]` |
| Runtime dependencies | `pint` only; Flask is an optional `web` extra; Python ≥ 3.11; Apache-2.0 | `[V]` |
| Test-time dependencies | `pytest`, `pytest-cov`, `ruff`, `mypy`, `hypothesis`, `flask` (the `dev` extra). No browser automation, no HTTP client beyond Flask's test client | `[V]` |
| Coverage gate | `fail_under = 95`, branch coverage on, `source = ["stratalab"]` | `[V]` (`pyproject.toml` `[tool.coverage]`, lines 121-132) |
| Procedures | 3: `water_content` (ASTM D2216-19), `specific_gravity` (ASTM D854-23), `particle_size_distribution` (ASTM D6913/D6913M-17(2025)) | `[V]` |

### 3.2 Layer architecture, and why it matters for a public product

The layering is not documentation — it is test-enforced:

| Invariant | Enforced by | Consequence for the product |
| --- | --- | --- |
| `core/` imports only `core/` | `tests/meta/test_meta.py` import walk | The contract, diagnostics, trace and unit machinery cannot acquire a presentation dependency. `[V]` |
| `procedures/` may not import `cli` or `serialization` | same | A procedure stays a pure function of its input document. `[V]` |
| `serialization.py` may not import a concrete procedure | same | One serialiser serves CLI, web and any future API identically. `[V]` |
| `cli.py` may not bypass the registry | same | A public API endpoint inherits the same guarantee. `[V]` |
| `web/` may not import a concrete procedure | `tests/web/test_web_layering.py` | The interface cannot drift into re-implementing a formula. `[V]` |
| No wall-clock, randomness or UUIDs in source | `tests/meta/test_meta.py:80-90`, scanning **all 24 modules including `web/`** | Determinism is structural; the ban applies to any status or health code the roadmap adds. `[V]` |
| No quality-claim vocabulary in source or registry data | `tests/meta/test_meta.py` + `core/conformance.py` stems | The engine cannot describe itself as anything it has not established. `[V]` |
| Every registered contract is complete; no unrecorded human review | `tests/meta/test_meta.py` | A public procedure catalogue can be generated from the registry and cannot overstate. `[V]` |
| Coverage ≥ 95 % (branch) over `stratalab` | `pyproject.toml` + `pytest --cov` in CI | Every line of web, API and operational code added by this roadmap must arrive with tests. `[V]` |

**Assessment.** This is a presentation-layer-ready engine. The public product's job is to expose the
existing surface — `registered_procedures()`, `contract_for()`, `run()`, `build_output()` — and to add
nothing to the calculation path. `[R]`

### 3.3 The web interface as it stands

| Aspect | Current state | Evidence |
| --- | --- | --- |
| Framework | Flask 3.x, optional extra, `create_app()` factory | `[V]` |
| Routes | Application routes: `GET /`; `GET` and `POST` on `/<slug>`; `POST /<slug>/result.json`; one error handler (404). Plus the framework's own `GET /static/<path:filename>` mount, which serves `app.css` and `app.js` with `Cache-Control: no-cache` and an `ETag` — an asset route, not a page. No health, status, API-version, robots, sitemap, favicon or accessibility route | `[V]` (`web/app.py:189-281`; `url_map` inspection). The two values were observed on 2026-12-17 by requesting `/static/app.css` through the Flask **test client** against `create_app()` under Flask 3.1.3, and come from `send_file` with no `max_age`: the installed framework version's default, not a product guarantee that a future Flask keeps it. Phase 1 replaces the mount so the policy is controlled rather than inherited |
| Server | Werkzeug development server via `stratalab-web` / `python -m stratalab.web`, bound to loopback by default | `[V]` |
| Request limit | `MAX_CONTENT_LENGTH = 1 MiB`; no other limits; oversized bodies fall through to Werkzeug's default 413 page because no handler exists | `[V]` |
| Validation-failure status | Re-rendered form is returned with **HTTP 400** (`web/app.py:212-213`) | `[V]` |
| Sessions / CSRF | No session use, no CSRF token, no `SECRET_KEY` configured | `[V]` |
| Security headers | None set: no CSP, HSTS, `nosniff`, referrer or permissions policy; no `after_request` hook | `[V]` |
| Response caching | **Mixed.** The JSON download sets `Cache-Control: no-store` and `Content-Disposition: attachment` (`web/app.py:262-265`). The **HTML result page sets neither** (`_render_page` returns body and status only) | `[V]` |
| Rate limiting | None | `[V]` |
| Persistence | None: no database, no cookies, no history between requests | `[V]` |
| Templates | 7 Jinja templates, 806 lines, shared `base.html` + `_macros.html` | `[V]` |
| CSS | One 585-line stylesheet with `:root` tokens, **one** breakpoint (`max-width: 640px`), `prefers-reduced-motion` and a minimal `@media print` block | `[V]` |
| JavaScript | 96 lines, "progressive enhancement only"; adds/removes sieve rows, toggles a route hint; computes nothing | `[V]` |
| Chart | Server-rendered inline SVG, 760 × 380 viewBox, `role="img"` with an `aria-label`, CSS `width:100%; height:auto`, and an **inline `<style>` block** inside the SVG (`chart.py:324-331`) | `[V]` |
| Chart data alternative | The chart's `aria-label` describes the chart type, not its values; the same numbers are available in adjacent tables, which is what satisfies 1.1.1 today | `[V]` |
| Document download | `POST /<slug>/result.json` returns the engine's document, byte-identical to the CLI's | `[V]` |
| Head metadata | `lang`, `charset`, viewport, title, one stylesheet. No description, canonical, Open Graph, favicon or `theme-color` | `[V]` |
| Post-submit behaviour | Result is rendered on the POST response; no redirect, no focus move, no result anchor target, no `autocomplete` attributes | `[V]` |
| Footer copy | States the interface is local, "the server listens on the loopback interface only", no accounts, no database, no telemetry | `[V]` |
| README | Documents the interface as a local single-operator tool on the development server | `[V]` |

### 3.4 Accessibility and responsive findings read from source

Static findings. None has been confirmed in a browser; each names the verification method that would
confirm it (§11). Percentages in the WCAG column are AA criteria.

| # | Finding | WCAG | Class |
| --- | --- | --- | --- |
| AX1 | `--muted` (`#6b7c8c`) = **4.30:1** on `--surface`, **4.04:1** on `--bg`, **4.18:1** on `--surface-alt`. Used by `.hint` (0.78 rem), `.muted` (0.88 rem), `table.data td.source` (0.8 rem), **`table.data th` (0.76 rem)**, `.kv dt` (0.84 rem), footer (0.78 rem). **Fixed in `15dfeb0`:** `--muted` is `#627281` = 4.95 (surface) / 4.65 (bg) / 4.82 (surface-alt) : 1 | 1.4.3 | `[V]` computed |
| AX2 | **Non-text contrast failures at the audit** (see table below): input borders **1.58:1**, chart axis **2.45:1**, both below 3:1. **Fixed in `15dfeb0`:** boundary 3.36 / 3.27 / 3.15:1 (white / `#fbfcfd` / `#f6f8fa`), axis 3.41 / 3.32:1, ticks 3.24 / 3.15:1 (both white / `#fbfcfd`) | 1.4.11 | `[V]` computed |
| AX3 | Only one responsive breakpoint (640 px); no tablet layout between 641 px and 1120 px, where the `.cards`, `.grid` and `.split` grids reflow only by `auto-fit` | 1.4.10 | `[V]` |
| AX4 | No `prefers-color-scheme` support; single light theme. Not a defect, but it must be a deliberate decision | 1.4.3, 1.4.8 | `[V]` |
| AX5 | Focus styling exists for `input`/`select` only, and it sets `outline: none` with a 16 %-alpha ring plus a border-colour change (`app.css:241-245`); no `:focus-visible` treatment for links, buttons or row controls | 2.4.7 | `[V]` |
| AX6 | No skip link; the sticky header precedes `<main>` on every page. **Corrected in PR #10 (`d62d989`):** `base.html` opens with a skip link to `main#main`, which carries `tabindex="-1"`; the link is off-screen until it takes focus. Driven by a real browser since the `Browser (Playwright)` CI job added in PR #11 — see [`m3-browser-run-2026-12-19.md`](../verification/m3-browser-run-2026-12-19.md) | 2.4.1 | `[V]` |
| AX7 | `<thead>`/`<th>` exist, but no `<caption>` and no `scope` attributes. Five tables in total, **all five containing numeric columns**; the PSD tables are two-dimensional (sieve × metric). **Partly corrected in PR #10 (`d62d989`):** every `<th>` now carries `scope="col"`, asserted per table by the browser suite; `<caption>` is still absent | 1.3.1 | `[V]` |
| AX8 | Form errors: `aria-invalid` is set, and errors appear both in a `role="alert"` block and inline. But the inline error and hint spans sit **inside** the `<label>`, so they join the accessible name instead of being referenced with `aria-describedby`; there is no error summary with links and no focus move to the first error. **Partly corrected in PR #10 (`d62d989`):** the label now holds the field name and unit only, and the hint and the validation message follow the control as siblings referenced by `aria-describedby`; the summary with links and the focus move are still absent (`D-6`) | 3.3.1, 3.3.3, 1.3.1 | `[V]` |
| AX9 | Numeric inputs are `<input type="number" step="any" inputmode="decimal">` and the server parses with `float(raw)`, whose failure message is "must be a number, for example 42.5". A decimal-comma entry such as `1,5` is not a valid floating-point number, so a conforming browser **sanitises the value to the empty string**; the field then arrives blank and the engine reports a *missing* input rather than a format error — a worse failure mode than a visible rejection. Where the value arrives as text (paste, non-conforming client), the server rejects it with the format message | 3.3.1, 3.3.3 | `[V]` source + `[E]` HTML Standard; per-browser behaviour `[U]` (§14.3 U-4) |
| AX10 | The chart scales uniformly: labels are fixed at 12 px inside a 760 px viewBox, so at a 360 px rendering width the effective label size is **12 × 360 / 760 ≈ 5.7 px** | 1.4.4, 1.4.10 | `[V]` computed |
| AX11 | No touch-target rule; `.remove-row` has **no CSS rule at all** — it exists only in `app.js:55` — so the control renders at user-agent default with no minimum | 2.5.8 | `[V]` |
| AX12 | No `<noscript>` guidance. Without JavaScript the sieve table submits only the rows as rendered — permitted by design, but the user is not told | 1.3.1 (elsewhere) | `[V]` |
| AX13 | Print stylesheet hides chrome and shadows only; no `@page` rules, no page identity (engine, procedure, schema, hash) and no page numbers | — | `[V]` |
| AX14 | Sticky header at `z-index: 10` with no `scroll-margin`/`scroll-padding` anywhere in the stylesheet or templates, so anchor navigation and (future) error-summary links will place the target under the header | 2.4.11 | `[V]` structural |
| AX15 | After a successful POST the page is re-rendered from the top with no focus move, no completion announcement and no skip-to-result mechanism | 2.4.3, 3.3.1, 4.1.3 | `[V]` |

**AX2 detail — non-text contrast (WCAG 2.2 1.4.11, 3:1).**

| Element | Colour in use | Backgrounds it appears on | Computed ratio | Status |
| --- | --- | --- | --- | --- |
| Text/select border | `--line-strong` `#c4cfda` → `--control-line` `#758fa9` in `15dfeb0` | `#ffffff`, `#f6f8fa`, `#fbfcfd` | **1.58 / 1.48 / 1.54** → **3.36 / 3.15 / 3.27** | Was failing; **fixed in `15dfeb0`** |
| Chart axis stroke | `#9aa7b4` (`chart.py:327`) → `#7c8d9e` in `15dfeb0` | `#ffffff` (and `#fbfcfd`) | **2.45** → **3.41** (white), **3.32** (`#fbfcfd`) | Was failing; **fixed in `15dfeb0`** |
| Chart tick strokes | `#c7d0da` → `#7c91a9` in `15dfeb0` | `#ffffff` (and `#fbfcfd`) | 1.56 → **3.24** (white), **3.15** (`#fbfcfd`) | Was a judgement call; **now above 3:1 in any case** |
| Hairline panel borders | `--line` `#dde4ea` | `#ffffff` | 1.28 | Decorative separation, not a control boundary |
| Error border | `--err` `#a02c22` | `#ffffff` | 7.30 | Passes |
| Focus border | `--accent` `#1f4e79` | `#ffffff` | 8.66 | Passes |
| Band edge / upper bound | `#1f4e79` | `#ffffff` | 8.66 | Passes |

**Corrected token candidates (arithmetic, to be locked by the CI test in Phase 1):**

| Token | Candidate | Computed ratios | Use |
| --- | --- | --- | --- |
| `--muted` | `#5b6b7a` | 5.48 / 5.15 / 5.34 on the three surfaces | Secondary text, table headers |
| Input border | `#7d8b99` | 3.49 / 3.27 / 3.39 | Text, select and number field boundaries |
| Chart axis | `#7e8c9a` | 3.44 on white | Axis strokes only; grid lines remain decorative |

### 3.5 CI and operational findings

| # | Finding | Class |
| --- | --- | --- |
| C1 | CI is a single `quality` job matrixed over Python 3.11/3.12/3.13, 10 steps: checkout, setup, install, lint, format, types, tests with coverage, installed-CLI smoke, interface start-page smoke, wheel content check. No deploy, container, dependency-audit, accessibility, performance, browser or link-check step | `[V]` |
| C2 | The interface smoke test asserts only that `GET /` returns 200 and contains "Water content". It exercises no POST path, result page or error path (the pytest suite does cover 400/409/404 and the download headers) | `[V]` |
| C3 | `pyproject.toml` pins ranges but ships no lock file; builds are not reproducible across dependency-resolution dates | `[V]` |
| C4 | No container definition, process-manager unit, reverse-proxy configuration, health endpoint, structured logging configuration, or log-content policy | `[V]` |
| C5 | `.github/workflows/ci.yml` declares `permissions: contents: read`; any deploy job needs an explicit, scoped permission addition | `[V]` |
| C6 | No browser automation, screenshot or accessibility tooling in the test extra or CI | `[V]` |
| C7 | Error handling is one 404 handler; 400 (from `abort`/framework), 405, 413, 429 and 500 surface as Werkzeug defaults | `[V]` |

### 3.6 Numerical-output protection as it actually exists

| Layer | What is asserted | Location | What is **not** asserted |
| --- | --- | --- | --- |
| Benchmarks | Individual result fields against independently computed values, `pytest.approx` with a relative tolerance | `tests/benchmark/*.py:43-90` | The full document |
| Serialisation | The top-level key set and the presence of basis fields | `tests/unit/test_serialization.py:71-100` | Values, ordering, formatting |
| CLI | `schema_version` present in rendered output | `tests/unit/test_cli.py:609` | Byte-level stability |
| Web | Download equals CLI output for one submission | `tests/web/test_web_pages.py:248-260` | Byte-level stability across code changes |
| Documents on disk | **Nothing** — `git ls-files tests` contains no expected/output/golden/snapshot artefact | — | Any unintended change to a canonical document |

`[V]` for the whole table. **Consequence:** the roadmap cannot rely on "golden documents" as an existing
control. A canonical-document snapshot harness is Phase 1 work ("Snapshot harness design" in §11) and becomes a
standing gate for every later phase.

### 3.7 Documentation findings that constrain the public product

| # | Finding | Class |
| --- | --- | --- |
| D1 | `docs/` has four directories with distinct jobs — `adr/`, `specifications/`, `standards/`, `verification/`. There is no `docs/product/`, so this file creates it rather than filing a forward-looking plan under a directory with a different contract | `[V]` |
| D2 | `docs/standards/decisions.md` `D3`: no formal independent reviewer is available; the four verification states are implemented instead | `[V]` |
| D3 | `D7`: the 1.0 % mass-recovery figure is the project's own policy, recorded as `provenance: "project_policy"`, `status: "unresolved"`, and it confers no finality. Finality requires five recorded prerequisites including a named engineering authorisation; every PSD result reports `engineering_finality.state: "withheld"` | `[V]` |
| D4 | Standing rule 4: the standard text is copyrighted; designations and editions are cited, no clause text is reproduced | `[V]` |
| D5 | The standards registry **already** carries `edition_status`, `edition_status_source` and per-standard `notes` (`core/references/data/standards.toml:19-45`): `D2216-19` and `D854-23` are `not_verified`, `D6913/D6913M-17(2025)` is `verified_current` with the store listing recorded. No new field is required; the work is **rendering** this information publicly | `[V]` |
| D6 | `D4`: the academic reference's ISBN, year, publisher and page numbers are deliberately absent as `pending_fields`, and the test suite asserts they stay absent until verified | `[V]` |

### 3.8 Audit conclusion

The repository is in a state where **the engine can be published but the product cannot yet be
operated**. Five things are missing that no amount of code quality substitutes for: a public account
of what results do and do not establish (D2, D3, D5, D6); an interface that meets the baseline a public
audience and assistive technology require (§3.4); response-caching and content-security discipline
(§3.3); error, health and logging behaviour suitable for strangers (§3.5); and document-level output
regression protection (§3.6). `[R]`

---

## 4. Non-negotiable invariants and where the code keeps them

The product exists to preserve these. Any roadmap item that would weaken one is rejected in §13.5.

| Invariant | Current mechanism | What a public product must add | What it must never do |
| --- | --- | --- | --- |
| Deterministic calculations | Pure functions; forbidden-token scan across all 24 modules for clock/random/UUID | Publish `engine`, `procedure` and `schema` versions on every result and in every export; keep wall-clock values out of `src/` entirely | Introduce caching keyed on anything but the input document; introduce time-dependent output; compute uptime from the clock inside the package |
| Auditable, reproducible outputs | Trace steps, diagnostics, canonical serializer, `schema_version: "1.0"` | Document the schema publicly; publish worked examples generated from fixtures | Hand-edit an example; publish a screenshot of a result instead of the document |
| Document-level stability | Benchmarks (values) + key-set assertions only (§3.6) | A canonical snapshot harness with a reviewed update procedure, gating every phase | Accept a snapshot change without a recorded engineering reason |
| No language model in any calculation or decision | No such dependency exists anywhere | State the prohibition publicly as a design commitment | Use a model to interpret inputs, pre-fill fields or summarise caveats |
| Interface duplicates no formula | Import-layer tests | Extend the same test to every new endpoint, including the API | Add a "quick check" client-side calculation, however trivial |
| Input contract is explicit | Procedures read `document.get(...)`; unknown keys are ignored and inputs are unversioned | Input `schema_version` plus unknown-field rejection (Phase 4) | Let a caller's typo produce a plausible but unintended calculation |
| Standards, academic references, derived relationships distinguishable | `basis_type` on the contract; separate registries | Render `basis_type` on every procedure page and every export | Collapse the three into "method" |
| No unsupported conformance, official-status, laboratory-validation or engineering-authorisation claims | Claim-vocabulary scan; generated conformance note | Public pages generated from the contract, not written by hand | Market the service with vocabulary the engine is forbidden to use |
| Verification and finality restrictions explicit | `engineering_finality.state: "withheld"` with named blockers | First-class UI state, printed on the record, not a footnote | Soften "withheld" into "preliminary" or hide it behind a tooltip |
| Numerical behaviour preserved | See §3.6 — currently partial | Snapshot harness (Phase 1) plus end-to-end document tests through the public HTTP surface | Change rounding, units or defaults during a presentation change |
| No user engineering data retained | Stateless; no database, no cookies; JSON download sets `no-store` | `no-store` and `noindex` on **all** calculation result responses; no request bodies in logs | Persist inputs, or place them in a URL, cache, log or referrer |
| No unnecessary infrastructure | Optional `web` extra; stateless design | Keep launch architecture to one stateless service | Add a database "for later", accounts "because products have them", or a shared limiter store without a demonstrated need |

`[V]` for the mechanism column; `[R]` for the two right-hand columns.

---
## 5. Phase B — external research findings

### 5.1 Accessibility and inclusion (WCAG 2.2)

- WCAG 2.2 became a W3C Recommendation on 5 October 2023. It provides **nine additional success
  criteria** relative to 2.1, and it **removes 4.1.1 Parsing**, which is obsolete in 2.2. `[E]`
  (`w3.org/WAI/standards-guidelines/wcag/new-in-22/`)
- **2.5.8 Target Size (Minimum), AA** requires pointer targets of at least 24 × 24 CSS px, with five
  exceptions: spacing (a 24 px circle centred on the target does not intersect another target),
  equivalent control, inline links within a sentence, user-agent-controlled size, and essential
  presentation. Both dimensions count. `[E]` (`w3.org/WAI/WCAG22/Understanding/target-size-minimum.html`)
- **2.4.11 Focus Not Obscured (Minimum), AA** requires that a component receiving keyboard focus is
  not entirely hidden by author-created content. `[E]` (`w3.org/WAI/standards-guidelines/wcag/new-in-22/`)
  This binds the interface directly: the header is sticky at `z-index: 10` (§3.4 AX14).
- **1.4.3 Contrast (Minimum), AA** is 4.5:1 for normal text and 3:1 for large text (≥ 24 CSS px, or
  ≥ 18.66 px bold); computed ratios are compared unrounded, so 4.499:1 does not meet 4.5:1. `[E]`
  (`w3.org/WAI/WCAG22/Understanding/contrast-minimum.html`)
- **1.4.11 Non-text Contrast, AA** requires 3:1 for the visual information needed to identify user
  interface components and states, and for graphical objects required to understand content. This is
  the criterion the interface failed at the audit on control borders and the chart axis (§3.4 AX2);
  those are fixed in `15dfeb0`, and current values are in the reconciliation §2.5. `[E]`
  (`w3.org/WAI/WCAG22/Understanding/non-text-contrast.html`)
- **1.4.10 Reflow, AA** requires content to be presentable without loss of information or
  functionality, and **without scrolling in two dimensions** for vertically scrolling content at a
  width equivalent to 320 CSS px (1280 px at 400 %), except for parts of the content that require
  two-dimensional layout for usage or meaning. The exception is judged per case; a wide data table
  *may* qualify, and the practical mitigation is to keep the page itself scrolling in one direction
  while the table scrolls inside its own container. `[E]` (`w3.org/WAI/WCAG22/Understanding/reflow.html`)
- **1.4.4 Resize Text, AA** requires text to resize to 200 % without loss of content or function. `[E]`
- **Form error pattern with a defensible design rationale:** the GOV.UK Design System requires both an
  error summary at the top of the main content and an inline message at each field; the summary takes
  keyboard focus, lists every error as a link to its field, repeats the same wording, and prefixes the
  page title with "Error:" so assistive technology announces it immediately. It is shown even for a
  single error. `[E]` (`design-system.service.gov.uk/components/error-summary/`)
- **Completion feedback:** the same pattern family requires that a successful submission move focus to
  a confirmation or result message rather than leaving the user at the top of the page. This is
  recorded here as a design convention the interface currently lacks (AX15), not as a WCAG pass/fail
  statement. `[R]`

**Consequence for StrataLab.** The interface already does the harder half of form handling — errors
are specific, values are preserved, `aria-invalid` is set, and a `role="alert"` block summarises. It
lacks the summary-with-links, the focus moves, the title prefix, the `aria-describedby` wiring and the
`scroll-margin` that a sticky header requires. AX1 (text contrast), AX2 (non-text contrast), AX11
(target size) and AX15 (post-submit focus) are outright failures or omissions under the current code. `[R]`

### 5.2 Performance

- Google's current Core Web Vitals set is LCP (loading), INP (interactivity) and CLS (stability), with
  "good" thresholds of **≤ 2.5 s, ≤ 200 ms and ≤ 0.1**, assessed at the **75th percentile** of page
  loads, segmented by device. Field measurement is the only accurate measure; lab tools are not a
  substitute. `[E]` (`web.dev/articles/vitals`)
- The interface is structurally favourable to all three: no third-party requests, no webfonts, no
  client-side framework, one 585-line stylesheet, one 96-line deferred script, results delivered as
  server-rendered HTML. `[V]` The remaining CLS risk is the sticky header plus any late-loading inline
  SVG; LCP risk would come from whatever the public site adds. `[R]`
- Implication: a performance budget is enforceable only if the public site stays asset-free. The
  recommendation is a budget — total CSS + JS ≤ 60 KB uncompressed, no third-party requests, no
  webfont, no image above 100 KB — enforced as a test, not a target. `[R]`

### 5.3 Deployment

- Flask's official position: "Do not use the development server when deploying to production… it is
  not designed to be particularly secure, stable, or efficient." Deployment means a dedicated WSGI
  server, optionally behind a reverse proxy, and "Tell Flask it is Behind a Proxy" (`ProxyFix`) when a
  proxy terminates TLS or sets `X-Forwarded-*`. `[E]` (`flask.palletsprojects.com/en/stable/deploying/`)
- Consequence: `stratalab-web` as it stands is a development server with a loopback default and must
  not be the public entry point; the README's local-operator framing would become false the moment the
  service is exposed. `[R]`

### 5.4 Security posture

**Headers.** OWASP's Secure Headers Project recommends, among others: `Strict-Transport-Security`,
`X-Content-Type-Options: nosniff`, a `Content-Security-Policy` along the lines of
`default-src 'self'; form-action 'self'; base-uri 'self'; object-src 'none'; frame-ancestors 'none'; upgrade-insecure-requests`,
`Referrer-Policy`, and `Permissions-Policy`; it notes that `frame-ancestors` supersedes
`X-Frame-Options` when both are present. `[E]` (`secure-headers-project.owasp.org/response-headers/`,
`cheatsheetseries.owasp.org/cheatsheets/HTTP_Headers_Cheat_Sheet.html`)

**CSP and the existing chart.** The interface loads nothing cross-origin — one stylesheet, one script,
no images, no fonts `[V]` — so a strict `default-src 'self'` policy is *nearly* achievable today. It is
**not** achievable as the code stands: `src/stratalab/web/chart.py:324-331` emits an inline `<style>`
element inside the inline SVG, and a `<style>` element is governed by `style-src` (falling back to
`default-src`). A strict policy therefore blocks it and the chart silently loses its 12 px label font,
grid strokes and band styling. `[V]` code + `[E]` CSP semantics.

Three ways out, with the trade-off stated:

| Option | Effect | Assessment |
| --- | --- | --- |
| Emit SVG presentation attributes (`font-size="12" fill="#3b4652" stroke=…`) instead of the `<style>` block | CSP stays strict, no nonce or hash, no `unsafe-inline`; the styling is expressed on the elements it applies to | **Selected.** The SVG is server-generated, so this is a mechanical change with no runtime cost. `[R]` |
| Add `style-src 'self' 'unsafe-inline'` | Works immediately | Rejected: weakens the policy for the whole site to accommodate one generated artefact. `[R]` |
| CSP hash/nonce for the inline style | Keeps the policy strict | Rejected as disproportionate: a hash must be regenerated whenever the chart's CSS text changes, coupling a security header to chart styling. `[R]` |

**CSRF.** Flask has no form framework. OWASP's guidance for stateless software is to verify the request
origin via standard headers (Fetch Metadata `Sec-Fetch-Site`, with `Origin` as a fallback) or to use a
double-submit cookie; for stateful software, the synchroniser token pattern. `[E]`
(`cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html`)
Flask-WTF's `CSRFProtect` implements the token pattern: it stores a token in the session, validates it
on state-changing methods, and therefore requires a `SECRET_KEY` and a session cookie. `[E]`
(`flask-wtf.readthedocs.io/en/latest/api/`)

| Option | State introduced | Missing-header behaviour | Assessment |
| --- | --- | --- | --- |
| Fetch Metadata (`Sec-Fetch-Site: same-origin`) with `Origin` fallback | None | Requests without either header (older browsers, non-browser clients hitting the HTML route) must be treated as **deny by default** for form POSTs; the JSON API is not a browser surface and carries no ambient credentials | **Selected** for the HTML routes. `[R]` |
| Flask-WTF token | First cookie + `SECRET_KEY`, token lifecycle, `Back`-button edge cases | Explicit token check | Deferred: correct, but it introduces state and a storage/consent question for a service that currently has neither. Revisit if sessions or accounts ever appear (§13.3). `[R]` |
| Nothing (status quo) | None | — | Rejected: a public state-changing POST with no check. `[R]` |

**HSTS.** OWASP lists `max-age=63072000; includeSubDomains` as a recommended value, and its own page
warns that a misconfigured HSTS header can leave legitimate users unable to reach the site until the
`max-age` expires. `[E]` Rollout therefore has to be staged (§10.6), not copied at launch.

**Security headers must not be asserted as present today.** None are set by the application (§3.3).

### 5.5 Standards documents as copyrighted material

- ASTM's licence agreement for its products states that users may not "share, reproduce, or print the
  Product", may not "reproduce, distribute, transmit, modify, adapt, translate, store, or create
  derivative works", and may not include any portion of a product in other works without prior written
  permission; standards products are access-controlled and licensed, not sold. `[E]`
  (`astm.org/astm-license-agreement`)
- This independently corroborates standing rule 4 `[V]` and has a hard product consequence: public
  method pages may cite designations, editions and publicly documented physics, and may not reproduce
  clause text, tables, acceptance criteria or worked examples from any standard. `[R]`

### 5.6 Competitor and adjacent-product positioning

Read from vendors' own pages on 2026-12-16. These are marketing claims, not capability audits. `[E]`

| Product | Category | What its own pages emphasise | Relevance to StrataLab |
| --- | --- | --- | --- |
| **Calcs.com** (served from `clearcalcs.com` at the time of reading) | Structural calculation SaaS | 228 calculators, 14-day trial, account-gated app, review-oriented framing ("every formula… visible inside the calculation"), exportable printout, API for software vendors, customer logos and usage counters | Closest analogue for *positioning*: calculation as a reviewable artefact, not a black box. Its breadth is the opposite of a deliberate three-procedure scope. |
| **CalcTree** | Calculation management workspace | Model-assisted checking against your own templates, public template library, projects/parameters/collaboration, free sign-up | Demonstrates the pull toward accounts, libraries and collaboration — a direction to refuse until a verified need exists, because it drags in persistence and privacy obligations. |
| **Rocscience** | Geotechnical desktop suite | More than twenty products (slope stability, FEM, settlement, piles), one of which (`RSLog`) is explicitly web-based borehole data management | The geotechnical category's assumption is a suite. StrataLab should compete on auditability of a narrow slice, not breadth. |
| **Bentley (PLAXIS 3D)** | Geotechnical FEM, desktop | Product page listed a starting price of USD 11 675 on the date read (list price, region and currency-dependent, not verified beyond that page) | Shows the price band of high-end geotechnical analysis, and how far a lab-calculation tool is from it. Used as context only; no roadmap decision rests on it. |
| **Bentley gINT → OpenGround** | Geotechnical data management and reporting | gINT is described as being replaced by OpenGround and is in an expiring-support phase; its reported capabilities include geotechnical lab-test reports and calculations for 13 lab tests | Direct adjacency: the incumbent for lab-test reporting is in transition — an opportunity for a narrow, trustworthy lab-calculation service, and a warning that data-management breadth is a different, much larger product. |

**Positioning conclusion.** The unoccupied space is not "another calculator" and not "a data platform".
It is **a defensible calculation record for a small number of laboratory procedures**: the number, the
trace, the basis, the diagnostics, the verification state, and the exact document — exportable, citable
and reproducible. Competitors emphasise volume, collaboration or analysis; none of the pages read
emphasise the withheld state or the audit trail as the product itself. `[R]`

No third-party price roundup is used anywhere in this document; a secondary source of that kind was
removed in revision 2 because no decision depends on it.

### 5.7 Report generation technology

- WeasyPrint converts HTML/CSS to PDF in Python and implements CSS Paged Media: `@page` rules, page
  margin boxes, page counters (`counter(page)`, `counter(pages)`), running headers via `string-set`,
  and `break-*` control; it renders SVG as vectors. `[E]`
  (`doc.courtbouillon.org/weasyprint/stable/features.html`) The exact version must be pinned and its
  documentation re-read at implementation time; the feature set has been stable across recent releases,
  but the roadmap does not assume any specific version behaves identically.
- Reproducibility is **not** implied by that feature list. A PDF embeds document identifiers, metadata
  and font subsets; deterministic output therefore depends on pinned font files, identical rendering
  libraries in the deployment image, and metadata normalisation (§11, Phase 6b). `[R]`
- Consequence: the printed calculation record can reuse the existing template and print stylesheet
  rather than introducing a second document pipeline, but server-side PDF is a bounded engineering task
  with its own risks, not a formatting exercise. `[R]`

### 5.8 What the research did **not** establish

No source was found, and none is claimed, for: demand for a public lab-calculation service; willingness
to pay; how many practitioners would use a browser tool for routine index testing; whether the
withheld-finality framing helps or hurts adoption; the accessibility of any competitor; or which
browsers and assistive technologies the target audience actually uses. The last question directly
determines the browser matrix in §11 Phase 1 and is listed as Q7 in §6.

---

## 6. Phase B2 — research gaps and the research that must precede commitment

Cheap, bounded, and each with a decision it feeds and a stopping rule.

| # | Question | Method | Decision it feeds | Stopping rule |
| --- | --- | --- | --- | --- |
| Q1 | Do practitioners want a browser tool for index-property calculation at all, and what do they do today? | 8–12 structured interviews: laboratory technicians, geotechnical engineers, reviewers of third-party calculations | Whether Phase 3 is worth building beyond a single working page | Stop if fewer than 5 of 12 describe a recurring manual re-entry or re-check problem |
| Q2 | Does the withheld-finality state read as competence or as an incomplete product? | Moderated walkthrough of the current PSD result page with 5–8 engineers; ask them to state what the result means and when they would use it | Wording and hierarchy of the finality panel (§9.4) | Stop and redesign if more than one participant reads "withheld" as "the number is provisional but usable" |
| Q3 | Is decimal-comma entry a real barrier in the target market? | Scripted entry task in a German-locale browser across Chrome, Firefox and Safari; note acceptance and error text | Whether the form layer accepts comma decimals (AX9) and how it disambiguates grouping separators | Settle by test, not by argument |
| Q4 | What is actually ambiguous in the output document? | Read 10 real (anonymised) lab worksheets against the three input schemas; record fields that do not map | Input vocabulary for Phase 3/4 | Stop if the three schemas cover fewer than 8 of 10 worksheets |
| Q5 | Would anyone call an API? | 5 conversations with developers at geotechnical software vendors or consultancies | Whether Phase 4 ships publicly or stays internal | Ship publicly only if at least 2 have a concrete integration need |
| Q6 | Is the printed record usable as a review artefact? | Show a printed PSD result to 3 reviewers; ask what they would need to check it | Contents of Phase 6a, and whether Phase 6b (server PDF) is justified at all | If the print-CSS record suffices, do not build 6b |
| Q7 | Which browsers and assistive technologies does the audience actually use? | 10-question survey in the same interviews as Q1; check analytics only if they exist (none today) | Playwright browser/viewport matrix and the M4 manual AT combination | Default to the proportions in §11 Phase 1 if no answer is available |

**No claim in this document depends on Q1–Q7 having favourable answers.** Phases 0–2 are justified
without them, because they fix defects and prerequisites that exist regardless. `[R]`

---

## 7. Product definition, audience, and refusals

### 7.1 What the product is

**One sentence.** A public calculation service for a small set of geotechnical laboratory procedures,
in which every result arrives with its arithmetic trace, its basis, its diagnostics, its verification
state and a reproducible document. `[R]`

**What is being offered is the record, not the number.** The number is arithmetic; anyone can reproduce
it. The trace, the basis, the withheld finality and the byte-stable document are what the engine
uniquely produces and what a reviewer needs. `[R]`

### 7.2 Audiences, in priority order

| # | Audience | What they need | What breaks for them today |
| --- | --- | --- | --- |
| 1 | Laboratory technicians computing index properties | Fast, error-tolerant entry; unambiguous units; immediate validation; a document to attach to a job | No decimal-comma tolerance (AX9), small/undefined targets (AX11), no spreadsheet paste `[V]`/`[R]` |
| 2 | Engineers and reviewers checking someone else's calculation | The trace, the basis, the limitations, the version stamp; a printable artefact | Print stylesheet lacks version identity (AX13); no printable record beyond the browser's own print `[V]` |
| 3 | Educators and students | Transparent derivation, honest caveats, stable references | Procedure pages do not exist as public pages; the interface is loopback-only `[V]` |
| 4 | Developers and integrators | Stable JSON schema, versioned endpoints, a documented error model, strict input validation | No versioned API, no published schema, no input version, unknown keys silently ignored `[V]` |
| 5 | Auditors of the project itself | The verification record, the standard edition status, the list of what is not implemented | Exists in `docs/` but not on a public page `[V]` |

Audiences 1 and 2 dictate the interface. Audiences 3–5 are served by making existing repository
documents reachable, not by writing marketing copy. `[R]`

### 7.3 Explicit refusals

Recorded so that later enthusiasm cannot quietly reverse them. `[R]`

| Refusal | Reason |
| --- | --- |
| No geotechnical analysis or design (slope stability, bearing capacity, settlement, FEM, liquefaction) | Outside the engine's verified scope; the repository's rules for admitting a procedure would not be met by adding one quickly. |
| No soil classification or correlation engine | Classification is a standards-defined decision; those clauses have not been read (standing rules 1 and 4). |
| No language model anywhere in the input, calculation, interpretation or caveat path | It is a non-negotiable invariant (§4) and would make results non-reproducible. |
| No accounts at launch | Accounts add persistence, privacy obligations, password handling and support load for a service that is stateless by design. |
| No storage of submitted data | Not storing data is a security feature and a privacy position, not a missing feature. |
| No shareable result URLs, signed or otherwise | A result in a URL leaks engineering data into logs, history, referrers and chat previews, and would require signing, expiry and revocation design that nothing has justified. Refused explicitly in §8.6. |
| No "AI" vocabulary in any interface or marketing text | It would be false, and the claim-vocabulary rule exists to prevent this class of drift. |
| No dashboard, "projects", or collaboration | Adjacent products do this; nothing in the repository or in Q1–Q5 justifies the infrastructure. |
| No promise of byte-identical PDF output until the constraints in §11 Phase 6b are satisfied | A determinism claim that fails in practice is worse than a bounded one. |

---
## 8. Phase C — target information architecture

### 8.1 Principle

One page per procedure, which is simultaneously the method description, the calculator and the result.
Splitting a marketing page from a calculator forces the same numbers, limits and caveats to be written
twice, and the second copy always drifts. `[R]`

### 8.2 Route decision (proposed for freeze in Phase 0; implementation authorised from Phase 1)

**Status: `PROPOSED — AWAITING OWNER FREEZE`.** §8.2 is a proposal, not a contract, and it is not
frozen. The freeze is a Phase 0 exit action and it is the owner's act. The review that precedes a freeze
has been performed as an **internal, AI-assisted assessment** — the owner's direction of 2026-12-17 —
and is recorded in [`launch-readiness-and-go-no-go.md`](launch-readiness-and-go-no-go.md) §7; it is not
an independent human review, it is incomplete where its inputs (`D-1`, `D-7`) do not exist, and it
freezes nothing. Until the owner records the freeze, these routes are the design direction the owner
selected and remain open to change.

**Five separate things, deliberately kept apart.** Content preparation, legal review, product approval,
implementation authorisation and publication are different acts by different people, and no one of them
implies another.

| # | What it is | Where it happens | State |
| --- | --- | --- | --- |
| 1 | **Contract definition** — the route set, classes, methods, cache and indexing policy, and phases | This section, prepared in Phase 0 | Defined here; proposed, not frozen |
| 2 | **Content preparation, legal review and product approval** — operator facts, identification, terms, privacy and disclaimer text supplied after D-1 is answered, reviewed by a qualified adviser, and approved for publication by the Product Owner; recorded in [`legal-content-approval.md`](legal-content-approval.md) | §11 Phase 0 criteria 2–3; responsibilities in the decision record §8 | **Not supplied, not reviewed, not approved** — the record is a pending template |
| 3 | **Phase 0 exit criteria** — the in-repo work: truth pass, claims register, route table, Phase 1 URL freeze, applied to the preconditions D-1, D-2, D-4 and D-7, and the M6 review of this contract | §11 Phase 0 | **Not met**; Phase 0 is incomplete |
| 4 | **Implementation authorisation** — the first change that creates a route | §11 Phase 1, and only after Phase 0 is **accepted against all of its criteria**, not merely after the route table is frozen | **Not authorised** |
| 5 | **Publication** — the act that makes a route reachable by strangers | Phase 2, when the first public hostname resolves (§12.1) | **Not reached**; nothing is public |

**No route in this table is built by Phase 0, and none may be built before Phase 0 is accepted.** Phase 0
produces this contract, the claims register, the ADR stubs and the copy corrections; its only code edits
are corrections to text that already exists, in `README.md` and `templates/base.html`. Every route below
— `/about` and the three legal pages included — is implemented in the phase its Status cell names, and
Phase 1 is the earliest of those.

**Publication is stage 5, and it is not a consequence of implementation.** A route is *published* when it
becomes reachable on a public hostname, which is the Phase 2 deployment and release gate, not the merge
that created it: implementation authorises the existence of a route, never its exposure. For the four
informational pages the order is therefore fixed — content supplied and reviewed (Phase 0 criteria 2–3),
Product Owner approval recorded in `legal-content-approval.md`, Phase 0 accepted, pages implemented and
merged (Phase 1), and only then published when the Phase 2 hostname goes live. No page may be exposed to
strangers before Phase 0 is accepted, and none is exposed by implementation alone.

**The Phase 0 / Phase 1 re-split is a proposed planning amendment, not an accepted one.** It moved the
four informational pages out of a Phase 0 that never built routes and into Phase 1, enlarged Phase 1's
scope, and made Phase 0's exit depend on an owner decision. Appendix A.6 records why it was made; that
history is not confirmation. The amendment takes effect only when the Product Owner confirms it at the
same M6 review that freezes this contract, and until then this section describes a proposal.

Routes are fixed **before** accessibility work begins, so templates, tests and acceptance criteria are
written once against final URLs. Nothing is public yet, so this is the last moment the shape can change
without a compatibility surface. After Phase 2 deploys a public hostname every route below becomes a
compatibility contract. `[R]`

**Procedure identifiers.** Two identifiers exist and they are not interchangeable. `procedure_id`
(`water_content`) is the **engine-level** identifier: the key the procedures registry, the CLI and the
output document use (`serialization.py:280`). `slug` (`water-content`) is the **public web-layer**
identifier used in URLs. There is **no registry-level slug**, and this document does not add one: the
three slugs live today in the web layer's `PAGES` structure (`src/stratalab/web/app.py:49-98`), and
Phase 1 must make that mapping authoritative — one entry per registered procedure, no duplicate or
conflicting slug, every slug resolving to exactly one procedure, asserted by a test. A slug is a public
identifier: changing one is a breaking change under §8.2.5, not an internal rename. Phase 3's rule that
no registry schema change is required stands.

**Cache and indexing are defined per `(method, URL)` pair — never per URL and never merely per route
class.** `/procedures/<slug>` is one URL serving two different responses: a cacheable, indexable method
page on `GET`, and a non-cacheable, non-indexable calculation result on `POST`. An implementation that
applies policy per URL or per broad class would either cache engineering data or de-index the method
page, and both are defects.

**The policy key is `(endpoint, policy_method)`, and `policy_method` is not always the request method.**
The endpoint is what the URL map resolves; `policy_method` is the method the policy registry is consulted
with. The mapping is stated here once, because it is the part a literal implementation gets wrong:

| Request on a matched rule | `policy_method` | Entry consulted | Why |
| --- | --- | --- | --- |
| `GET` | `GET` | the endpoint's `GET` entry | the ordinary case |
| automatic `HEAD` | `GET` | the endpoint's `GET` entry | `HEAD` is a body-less `GET`: its status and headers must equal the `GET` response's, so it must consult the same entry |
| automatic `OPTIONS` | `OPTIONS` | the endpoint's **own `OPTIONS` entry** | `OPTIONS` describes the resource, not a representation; it has a separate registry entry and is **never** silently mapped to `GET` |
| `POST`, where the endpoint serves it | `POST` | the endpoint's `POST` entry | calculation responses are governed independently of the page |
| any other method | — | none: the request is unmatched | see the fallback below |

Endpoint identity and policy-method normalization are **separate concepts**. `HEAD` reaching the `GET`
endpoint is a routing fact; it does not make `(endpoint, HEAD)` equal `(endpoint, GET)`. The equality is
a policy rule — stated here, not inherited from the framework, and implemented by consulting the `GET`
entry for a `HEAD` request. `[V — Flask 3.1.3 test client, throwaway application, 2026-12-17]` A `HEAD`
and an automatic `OPTIONS` both arrive at the `GET` view's endpoint with `request.endpoint` set and
`request.method` of `"HEAD"` and `"OPTIONS"` respectively, so a literal
`(request.endpoint, request.method)` lookup finds no entry for either without the normalization above.
The behaviour belongs to the framework version, not to this repository.

**The `OPTIONS` entry is a policy-registry entry, not a route in this contract.** It exists so that an
automatic `OPTIONS` response has an explicit policy instead of an inherited one, and it adds no
`OPTIONS` row to §8.2.1: that table lists the methods that serve content, and `OPTIONS` is generated by
the framework. **Its value is fixed, not compared:** every endpoint's `OPTIONS` entry carries
`Cache-Control: no-store` and `X-Robots-Tag: noindex`, and the proposed V1 policy has no per-endpoint
exception — a `GET`-only endpoint's `OPTIONS` entry carries the same two values as a calculation
endpoint's. Letting an informational endpoint keep `public, max-age=300` on its `OPTIONS` entry was
rejected because it would make one method response's cache policy depend on a per-endpoint comparison of
directives that no document defines; a single flat value is decidable, checkable and one line per record.

**Every registered endpoint has an explicit `OPTIONS` entry, and none is inferred.** The registry is one
logical **endpoint-policy registry** in the application's policy layer: one record per endpoint, holding
that endpoint's `GET`, `POST` and `OPTIONS` entries. Every registered endpoint carries an explicit
`(endpoint, OPTIONS)` entry with the two values above — endpoints serving `GET` only, `POST` only or both
alike — and a matched automatic `OPTIONS` consults that entry and nothing else. The entry is never
derived from the `GET` entry, never inherited from it, never synthesized by a lookup fallback, and never
supplied by a default the endpoint's record does not contain; a shared constant that fills every record's
`OPTIONS` entry is compatible with this rule, a record that omits the entry and resolves it at request
time is not. Where the registry lives physically — one table, one mapping, one decorator, one
configuration object — and what data structure holds it are decisions for ADR 0006, and ADR 0006 is
**accepted before the registry is implemented**: the registry is a Phase 1 deliverable, so its shape is
settled in Phase 1 and not deferred to Phase 2, while the broader deployment-topology decisions the same
ADR carries stay Phase 2 gates (§11 Phase 1, §11.10, ADR 0006). The logical requirement stated here is
only that each endpoint's record *contains* the entry, and Phase 1 proves both halves separately: a
structural test that the entry exists in the registry's own records, and an HTTP test that the response
carries it (§11 Phase 1 criterion 12). No such registry exists in the repository today and nothing here claims it
does: the only cache header in the codebase is `no-store` on the JSON download
(`src/stratalab/web/app.py:262-265`).

**A canonical route row maps to one URL rule and one endpoint, and rows sharing a path share that
endpoint's record.** Rows differing only by method — `GET` and `POST /procedures/<slug>` — are two rows
for **one** endpoint, so the endpoint-policy registry holds one record for that path, containing a `GET`
entry, a `POST` entry and an `OPTIONS` entry, and `policy_method` selects which of the three is consulted.
The table and this paragraph are together sufficient to enumerate every endpoint's entries without
inventing an endpoint identifier: the endpoint is the URL rule the row's path resolves to, each row names
one method on that rule, and no row's entries are duplicated into a second endpoint's record.

**Endpoints differ in which entries they carry.** An endpoint serving `GET` only has a `GET` entry
(consulted by `GET` and by `HEAD`) and an `OPTIONS` entry. `/procedures/<slug>` serves `GET` and `POST`,
so it has a `GET`, a `POST` and an `OPTIONS` entry, and the three are independent: the page stays
`public, max-age=300` and indexable on its `GET` entry, while its `POST` entry and its `OPTIONS` entry
both carry `no-store` and `X-Robots-Tag: noindex`. A `POST`-only endpoint such as
`/procedures/<slug>/document.json` has a `POST` and an `OPTIONS` entry, both `no-store` and `noindex`, and
a `GET` to it matches no rule for that method, so it falls to the unmatched fallback below.

**Every response produced by a matched rule carries its entry's headers, not only the successes.** A
`400`, `404`, `409`, `413`, `429` or `500` raised inside a matched view carries the same `no-store` and
`X-Robots-Tag: noindex` as the successful response on a calculation endpoint — a validation error in a
shared browser is exactly where caching hurts. The current code does **not** satisfy any of this: only
the successful JSON download sets `no-store` (`src/stratalab/web/app.py:262-265`), while its `400` and
`409` bodies and every error page set no caching or indexing header at all. This is a Phase 1–2
requirement, not a description of today's behaviour.

**The unmatched fallback is defined by a condition, not by two status codes.** A response is
**unmatched** when no rule matched the endpoint: `request.endpoint` and `request.url_rule` are `None`.
The named examples are a `404` for a path no rule matches and a `405` for a path whose rules do not
accept the method, and they are not an exhaustive list — anything the application returns before
dispatch on such a path is unmatched too, and a `429` raised by a `before_request` limiter is the
realistic case. `[V — Flask 3.1.3 test client, throwaway application]` `PATCH` on a `GET`-only rule
returned `405` and `abort(429)` from a `before_request` on an unmatched path returned `429`; both
responses had `request.endpoint` and `request.url_rule` `None`. Framework behaviour, not this
repository's.

**Every unmatched response carries the fallback: `Cache-Control: no-store` and
`X-Robots-Tag: noindex`.** The fallback is fixed and does not pretend that an entry exists; it is
selected by the absence of a matched endpoint, so it must never be derived from `request.endpoint` or
`request.url_rule`, which are `None` on exactly these responses. The `Allow` set on a `405` is
re-derived from the URL map's valid methods for the requested path — by re-resolving the path against
the map, or from the handler's `valid_methods` — and never from `request.endpoint`. Which hook or
handler implements the fallback is an implementation decision for Phase 2 and an ADR 0006 decision;
neither is described as existing code.

A matched response and an unmatched response are governed by two different mechanisms: an
`after_request` hook can read an entry for the first and cannot for the second, which is why this
section states both rules rather than one.

#### 8.2.1 Canonical route contract

Status vocabulary: **Implemented** = exists in the codebase today; **Target — Phase N** = the design
direction the owner selected, not yet built; **Reserved** = the URL is allocated by a recorded amendment
but **no URL rule and no endpoint exists for it yet**, so a request to it is an unmatched `404` under the
§8.2 fallback until the amendment that implements it lands.
A row may qualify its status to separate what exists from what the contract still requires —
`Implemented · content Target — Phase 3` — and the qualifier never upgrades a route to built. Only
`GET /` is implemented; the static mount already serves `/static/<path>` but without this contract's
cache policy, so its policy is still a Phase 1 target. Nothing else in this table is built.

| Method · path | Class | Access | Cache-Control | Indexing | Status · phase | Purpose | Source of truth |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `GET /` | Informational | Public | `public, max-age=300` | Indexable | Implemented · content Target — Phase 3 | What the service does and does not establish; catalogue of three procedures; one worked example | Static template + registry + fixture |
| `GET /procedures` | Informational | Public, header link | `public, max-age=300` | Indexable | Target — Phase 3 | Title, basis type, version, verification state, edition status, one-line scope | Registry |
| `GET /procedures/<slug>` | Informational shell | Public | `public, max-age=300` | Indexable | Target — Phase 1 shell, Phase 3 content | Method, inputs with units, outputs, assumptions, limitations, deviations, cited standards with edition status, **what is not implemented**, verification state, then the form (anchors `#method`, `#calculate`, `#result`, `#basis`, `#trace`) | Contract + specification |
| `POST /procedures/<slug>` | Calculation | Public | `no-store` | `X-Robots-Tag: noindex` | Target — Phase 1 | The same page with the result rendered; state ledger and withheld-finality panel | Engine output document |
| `POST /procedures/<slug>/document.json` | Calculation | Public | `no-store`, `Content-Disposition: attachment` | `X-Robots-Tag: noindex` | Target — Phase 1 | The engine document, byte for byte | `serialization.build_output()` |
| `GET /verification` | Informational | Public, header link | `public, max-age=300` | Indexable | Target — Phase 3 | Verification state, blockers, what was and was not verified | `docs/verification/*` + registry |
| `GET /verification/<slug>` | Informational | Public, linked from `/verification` | `public, max-age=300` | Indexable | Target — Phase 3 | Per-procedure verification detail, rendered from the registry and the web-layer slug mapping — never by deriving a filename from `procedure_id` | `docs/verification/*` + registry + §8.2 slug mapping |
| `GET /documents` | Informational | Public, header link | `public, max-age=300` | Indexable | Target — Phase 3 | Output document contract: `schema_version`, every top-level key, diagnostic shape, one example | Serialiser + fixture |
| `GET /cli` | Informational | Public, footer link | `public, max-age=300` | Indexable | Target — Phase 3 | Install and run the command line; relation to the service | `README` |
| `GET /about` | Informational | Public, header link | `public, max-age=300` | Indexable | Target — Phase 1, blocked on D-1 | Governance links and a contact route. Operator identification and its placement are open under D-1 (decision record §2.7); no identity is recorded anywhere in this document | New text |
| `GET /legal/terms` | Informational | Public, footer link | `public, max-age=300` | Indexable | Target — Phase 1, blocked on D-1 | Terms of use; the text is supplied by D-1 and its legal review, never drafted by an implementation phase | New text + legal review |
| `GET /legal/privacy` | Informational | Public, footer link | `public, max-age=300` | Indexable | Target — Phase 1, blocked on D-1 | Privacy notice, including the log-content position of §10.7; the text is supplied by D-1 and its legal review | New text + legal review |
| `GET /legal/disclaimer` | Informational | Public, footer link | `public, max-age=300` | Indexable | Target — Phase 1 | Disclaimer, rendered from `DISCLAIMER.md` once that text is approved in Phase 0 | `DISCLAIMER.md` |
| `GET /accessibility` | Informational (reserved) | Public, never linked until published | `no-store` while it returns 404 — the unmatched fallback, because no rule exists; the Informational value once published | `X-Robots-Tag: noindex` while it returns 404 — the unmatched fallback; indexable once published | **Reserved — no URL rule; not implemented** | Accessibility statement. No rule and no endpoint exists for this path before its §8.2.5 amendment, so a request produces an **unmatched** `404` that takes the §8.2 fallback and is governed by no endpoint's entry. **No statement or claim may be published before D-7 is approved** | D-7 + a dated M4 pass |
| `GET /robots.txt` | Static | Public, root | `public, max-age=3600` | Not applicable | Target — Phase 3 | Crawler rules that name the sitemap at the D-2 origin and disallow nothing (§8.2.3). Served by an **explicit root route**, never by the static mount | Hand-written file + route |
| `GET /sitemap.xml` | Static | Public, root | `public, max-age=3600` | Not applicable | Target — Phase 3 | Static sitemap of eligible public informational URLs only, at the absolute D-2 origin (§8.2.3) | Hand-written file + route |
| `GET /static/<path>` | Static asset | Public | `public, max-age=300`; `public, max-age=31536000, immutable` only once filenames carry a content hash | Not a document; excluded from the sitemap | Implemented mount · policy Target — Phase 1 (print assets Phase 6a) | Stylesheet, progressive-enhancement script, print stylesheet, future assets | Files under `web/static/` |
| `GET /favicon.ico` | Static asset | Public, root | `public, max-age=86400` | Not a document | Target — Phase 1 | Site icon, served at the root by an explicit route so browsers do not receive the 404 page | One icon file |
| `GET /livez` | Operational | Public, never linked | `no-store` | `X-Robots-Tag: noindex` | Target — Phase 2 | Liveness: the process is up. Does not touch the engine | App |
| `GET /readyz` | Operational | Public, never linked | `no-store` | `X-Robots-Tag: noindex` | Target — Phase 2 | Readiness: the registry loads and one fixture executes through `engine.run`; 503 when either fails | App + fixture |
| `GET /status` | Operational | Public, never linked | `no-store` | `X-Robots-Tag: noindex` | Target — Phase 2 | Public release version, schema version and deployment commit identifier — and nothing else (§8.2.3) | Build metadata + environment |
| `POST /api/v1/calc/<slug>` | Machine | Public | `no-store` | `X-Robots-Tag: noindex` | Target — Phase 4 | JSON in, engine document out, same contract as the HTML path | Contracts + serialiser |
| `GET /api/v1/procedures` | Machine | Public | `public, max-age=300` | `X-Robots-Tag: noindex` | Target — Phase 4 | Catalogue as JSON | Registry |
| `GET /api/v1/schema/<slug>` | Machine | Public | `public, max-age=300` | `X-Robots-Tag: noindex` | Target — Phase 4 | Input schema for one procedure | Contracts |

**No route requires authentication.** Every row is anonymously reachable; the Access column records
reachability and linking, not authorisation, and `header link` / `footer link` / `never linked` refer to
the inventory in §8.2.4. Accounts are **deferred with a default of none** (E-2, §13.3), so no route
exists where a credential could apply.

**Method semantics, stated exactly.** Each row lists the method or methods that serve content; the
framework's own conventions then apply, and Phase 1 asserts them rather than assuming them.

| Request | Behaviour | Basis |
| --- | --- | --- |
| A method the row lists | Served as the row specifies | The contract |
| `HEAD` on a path whose row lists `GET` | Served as `GET` with no response body, same status and same headers; `Allow` includes `HEAD` | Framework default; asserted by test |
| `OPTIONS` on a canonical path | `200` with an `Allow` header whose **set** is `OPTIONS` plus the methods the path's rows serve, `HEAD` added where and only where the path serves `GET`: {`GET`, `HEAD`, `OPTIONS`} on a `GET`-only path, {`OPTIONS`, `POST`} on a `POST`-only path, {`GET`, `HEAD`, `OPTIONS`, `POST`} on a path serving both — order is never significant and the set is compared, never the string, and `HEAD` is **not** served on a `POST`-only path, where it is a `405` like any other unaccepted method; carries `Cache-Control: no-store` and `X-Robots-Tag: noindex` from the endpoint's explicit `OPTIONS` policy entry (§8.2), never the `GET` entry's values | Framework default plus a contract policy entry; asserted by test |
| Any other method | `405` with an `Allow` set naming the permitted methods, in any order; neither redirected nor cached; unmatched, so the §8.2 fallback applies rather than an endpoint's entry | The contract; asserted by test |

The three sets above are the whole of this contract's method inventory, and each follows the rule
rather than a remembered example: a path that served a third method would need its own statement here,
and no such path exists in §8.2.1 — the claim is bounded by this table and is not a claim about
configurations this contract does not define. Three concepts are distinguished and none is inferred
from another: the methods a **URL rule serves** (the rows of this table); the `OPTIONS` response the
**framework generates automatically** for a rule it serves (framework behaviour, version-dependent, and
not a route in this contract); and the **policy method** the registry is keyed on (`GET`, `POST`,
`OPTIONS` only). `GET` consults the `GET` entry, `HEAD` consults the `GET` entry, an automatic `OPTIONS`
consults the endpoint's own `OPTIONS` entry, and `POST` consults the `POST` entry.

`HEAD`, a matched automatic `OPTIONS`, `304` and the error responses raised **inside** a matched view
(`400`, `404`, `409`, `413`, `429`, `500`) are **matched**, and each is governed by an entry of the
`(endpoint, policy_method)` key described in §8.2: a `GET` consults the `GET` entry, an automatic `HEAD`
consults the same `GET` entry and must return exactly the `GET` response's headers, a matched `OPTIONS`
consults the endpoint's own `OPTIONS` entry — never the `GET` entry — and therefore carries `no-store`
and `X-Robots-Tag: noindex` even on an endpoint whose `GET` entry is cacheable, and a `POST` consults its
`POST` entry. Anything produced with no matched endpoint is **unmatched** and carries the §8.2 fallback: a
`404` for a path no rule matches, a `405` for a method the path does not accept, and any other response
returned before dispatch on such a path. A test that asserted one rule for both mechanisms would be
unimplementable, and a test that keyed the fallback on `request.endpoint` would never fire.

#### 8.2.2 Legacy URLs become permanent redirects

The three flat URLs that exist today are retired, not reused. They redirect permanently so a stale
bookmark, a browser history entry or the current `README` still reaches the right page with its method
intact.

| Legacy request (three known slugs) | Response | Canonical target |
| --- | --- | --- |
| `GET /<old-slug>`, `POST /<old-slug>` | `308 Permanent Redirect` | `GET`, `POST /procedures/<slug>` |
| `POST /<old-slug>/result.json` | `308 Permanent Redirect` | `POST /procedures/<slug>/document.json` |

- **Explicit per-slug routes, never a catch-all.** The set is three paths in two shapes, written out
  one rule at a time. A single-segment `/<anything>` rule was rejected because it would turn the
  service into an **open redirect** for any first segment a stranger chooses; send arbitrary paths to
  canonical URLs that do not exist, so a redirect lands on a 404; make the retired set unbounded and
  therefore untestable; and capture first segments that belong to future canonical routes. Rule
  precedence is not the argument — Werkzeug already ranks static rules above converter rules — an
  unbounded redirect surface is.
- **308, not 301**, because it preserves the method and the request body: a bookmarked form `POST` is
  re-submitted to the canonical URL instead of being downgraded to a `GET`.
- **Query strings are not carried.** The redirect targets the canonical path and discards any query
  string: no canonical route reads one, and forwarding arbitrary query strings adds
  parameter-poisoning surface for no benefit. This is a requirement with a regression test — the
  `Location` header for a legacy request carrying `?x=1` must not contain the query — not a statement
  about what a framework redirect does by default.
- **Legacy methods are defined individually.** `GET` and `POST` are redirected (`308`). `HEAD` on a
  legacy path is served as `GET` with no body and therefore returns the same `308` and `Location`.
  `OPTIONS` returns `200`, is not redirected, and carries an `Allow` header whose **set** is
  {`GET`, `HEAD`, `POST`, `OPTIONS`} — the methods the legacy rule accepts. **Its cache and indexing
  policy is its own.** A legacy path's URL rule exists, so its automatic `OPTIONS` is a **matched**
  response, not the §8.2 fallback, and it consults that legacy endpoint's own explicit `OPTIONS` entry:
  `Cache-Control: no-store` and `X-Robots-Tag: noindex`, as on every other endpoint. It does not inherit
  the legacy `GET` policy and must not carry `public, max-age=3600`, which governs the `308` redirect
  response only; the redirect's proposed policy is unchanged. Any other method returns
  `405` with that `Allow` set, and is neither redirected nor cached. All five cases are tests in the
  Phase 1 suite. The tests compare `Allow` **as a normalized set**, never as a literal string:
  neither Flask nor Werkzeug promises an ordering, so a string assertion would fail against a correct
  response and pass only by accident.
- **Redirect headers are controlled rather than left to heuristics.** The response sets
  `Cache-Control: public, max-age=3600`, so the permanence is deliberate and bounded, and it sets
  **no** `X-Robots-Tag`: a `308` is a canonicalisation signal that a crawler follows to the target, and
  `noindex` on a redirect is either ignored or misapplied. The value is a proposed default that ADR
  0006 adopts or changes (§8.2.3), and it is deliberately twelve times the destination's
  `public, max-age=300`: the target is a stable canonical path, while a method page may be re-rendered
  and corrected sooner, so the redirect describes the more durable of the two facts. The cost is that a
  slug change can leave a cached `308` pointing at a moved page for up to an hour, which is why the
  §8.2.5 amendment process moves a redirect and its canonical destination together in one reviewed
  change. Neither value is an adopted operational policy until ADR 0006 says so; both are the proposed
  defaults this contract argues for, and a slug change that moved only one of them would be a defect.
- **Introduced in Phase 1, in the same change as the canonical routes.** A redirect to a route that
  does not yet exist is a defect, and the redirect tests run in the same suite.
- The old URLs appear in `README.md` today, which Phase 0 rewrites (blocker B1), and in no other
  published document.

#### 8.2.3 Class obligations, caching and indexing

The class is a **label for a set of obligations**, not the key the implementation uses. The key is
`(endpoint, policy_method)` (§8.2), so `/procedures/<slug>` is governed three times — a `GET` entry
consulted by `GET` and by automatic `HEAD`, a `POST` entry, and an explicit `OPTIONS` entry — and a
central `after_request` rule, or a per-route decorator, must consult that key and not the path alone.

| Class | Obligation |
| --- | --- |
| Informational (`GET`) | Cacheable (`public, max-age=300`) and indexable, and correct without a calculation. |
| Informational shell (`GET /procedures/<slug>`) | Same obligations as Informational. The qualifier records that this one page also hosts the calculation form, so it is the only path that appears in both a `GET` and a `POST` pair. |
| Calculation (`POST`) | `no-store` and `noindex`; never cached by a browser, proxy or CDN, and never indexed. Carries the state ledger and the withheld-finality panel. |
| Operational (`GET`) | `no-store` and `noindex`; deterministic, no clock, no internals, never linked. |
| Static — root crawler files | Served by explicit root routes, because files inside Flask's static directory are served under `/static/` and are not root-served. Cached for an hour. |
| Static — assets | Cacheable. Five minutes until filenames carry a content hash; one year with `immutable` afterwards. Excluded from the sitemap. |
| Machine (`GET` catalogue, schema) | Conservatively cacheable (`public, max-age=300`) because their versioning and invalidation semantics support it, and `noindex` because they are not documents for search. |
| Machine (`POST` calculation) | `no-store` and `noindex`; inherits every calculation obligation and adds a version contract. |
| Automatic `OPTIONS` (every matched endpoint) | `no-store` and `X-Robots-Tag: noindex`, whatever the endpoint's class. The endpoint's explicit `OPTIONS` entry governs (§8.2) and is never the `GET` or the `POST` entry. Not a document: excluded from the sitemap, and no indexing state is claimed for a method response. |
| Redirects | `308` with an explicit `Cache-Control: public, max-age=3600` (§8.2.2); no `X-Robots-Tag`. Cacheability is intended — the legacy URLs are permanently retired — but it is set deliberately rather than left to client heuristics. |

The class sets the obligation; **the route row states the entry**. Where a row describes a different
policy for its current state, the row governs until the amendment that changes it: `/accessibility` is
`no-store` and `noindex` while it returns 404, and that response comes from the **unmatched fallback**
rather than from an entry, because the path has no URL rule and no endpoint before its §8.2.5 amendment
(§8.2.1). It acquires an endpoint — and therefore a `GET` entry and an `OPTIONS` entry — only in the
amendment that publishes the statement, after D-7 is approved and the M4 pass is recorded.

`GET /status` publishes exactly three fields: the public release version, the schema version and the
deployment commit identifier supplied by the platform. It never publishes environment variables,
secrets, host names, internal paths, uptime, a clock reading or infrastructure diagnostics. Procedure
versions are published on the procedure and catalogue pages rather than on `/status`.

**Every response produced by a matched rule carries its entry's headers** — `200`, `304`, `400`, `404`,
`409`, `413`, `429` and `500` alike, including the styled error pages of §10.3, and `HEAD` and a matched
automatic `OPTIONS` as well — an automatic `OPTIONS` therefore carries its own entry's `no-store` and
`X-Robots-Tag: noindex`, not the `GET` entry's values, even where the `GET` entry is `public, max-age=300`
and indexable. A header set applied only on the success path leaves a validation error
cacheable and indexable, which is the failure mode this section exists to prevent. A response with no
matched endpoint — a `405`, an unmatched `404`, or anything else returned before dispatch on such a path
— is not governed by an entry at all: it takes the §8.2 fallback (`no-store`, `noindex`, and, on a
`405`, an `Allow` set re-derived from the URL map). Because every such response is `no-store`, none can
outlive a routing change, and because each is `noindex`, none can be indexed while it is wrong.

**`robots.txt` and `sitemap.xml` are specified here, not in a footnote.**

- The **sitemap** contains only eligible public informational canonical URLs: `/`, `/procedures`,
  `/procedures/<slug>` for each procedure, `/verification`, `/verification/<slug>`, `/documents`,
  `/cli`, `/about`, the three `/legal/*` pages, and `/accessibility` once it is published. It uses the
  absolute canonical origin from D-2 and never a placeholder, a staging host, or a relative URL. It
  **excludes** the reserved route while it returns 404, every `noindex` route (calculation, machine and
  operational paths), the legacy redirects, `/static/*` and `/favicon.ico`. A sitemap that lists a
  404 or a redirect is a defect, not a cosmetic issue.
- The **`robots.txt`** file points at the sitemap using the same D-2 origin and **disallows nothing**.
  Operational and machine paths rely on `X-Robots-Tag: noindex`, and a `Disallow` on them would stop a
  crawler from ever fetching the response that carries the `noindex` — the two controls must not be
  combined in the way that cancels both. The one file therefore states the policy, names the sitemap,
  and leaves the paths to their headers.
- Parsing, `Disallow`-versus-`noindex` interaction and `Sitemap` placement are governed by Google Search
  Central's robots.txt documentation (§14.1).

**`/favicon.ico` keeps a fixed name, so it cannot be content-hashed** and cannot use the one-year
`immutable` policy. It is cached for a day (`public, max-age=86400`): long enough to be useful, short
enough that a corrected icon does not persist for a year, and the cost of a stale icon is cosmetic
rather than engineering. Pages reference the icon through `<link rel="icon">`, so a future icon that
must change immediately can be served from a content-hashed path under `/static/` with the long policy
while `/favicon.ico` remains the compatibility route for direct requests.

**These numeric values are proposed defaults, not decided header values.** The final header set, its
spelling and its values belong to **ADR 0006**, which is what must adopt or replace them, together with
the `(endpoint, policy_method)` keying described above. ADR 0006 remains `proposed — decision pending`.

#### 8.2.4 Navigation and link inventory

- **Header, four items plus wordmark:** wordmark → `/`; `Procedures` → `/procedures`; `Documents` →
  `/documents`; `Verification` → `/verification`; `About` → `/about`.
- **Footer:** `/cli`; `/legal/terms`; `/legal/privacy`; `/legal/disclaimer`; the disclaimer statement
  itself; and `/accessibility` only once it is published under §8.2.5.
- **Never linked:** `/livez`, `/readyz`, `/status`, `/api/v1/*` and the legacy redirects. They are
  reachable when known, which is why they carry no internals.
- **Every page links the disclaimer** — Phase 0 approves the text and records where the link appears
  (criterion 2, **not met: nothing is approved today**; the evidence is
  [`legal-content-approval.md`](legal-content-approval.md), which is a pending template), and the link
  then ships with the pages each phase implements. Approval of the words and the act of linking them
  are separate: the link does not make the text approved, and approval without an implemented page
  publishes nothing. The command-line page is a separate
  informational page reached from the footer, not a fifth header item — the header stays at the four
  entries §8.4 fixes.

#### 8.2.5 Amendment process

No route may be added, removed, renamed, re-classified or have its cache or indexing policy changed
without all six steps, in one reviewed change:

1. a recorded rationale in the Phase 0 decision record;
2. an impact review — compatibility and redirects, caching and indexing, navigation, legal gates, phase;
3. the product owner's decision recorded;
4. the ADR or decision record updated in the same change;
5. tests in the same change — the route inventory, the redirects, and the cache and indexing headers
   per `(method, URL)` pair;
6. versioned change evidence — a `CHANGELOG.md` entry, and a claims-register update if any public
   claim changes.

`/accessibility` is the first route reserved under this process. Allocating it now makes its later
addition a scheduled amendment rather than an unrecorded URL. **Reserving it creates no rule:** until the
amendment lands there is no URL rule and no endpoint for the path, so a request produces an **unmatched**
`404` that takes the §8.2 fallback (`Cache-Control: no-store`, `X-Robots-Tag: noindex`) and is governed by
no endpoint's entry — not a placeholder, not a draft statement, and not a registered `GET` policy. The
amendment that implements the route arrives only after D-7 is approved and the statement has a dated M4
pass behind it.

#### 8.2.6 Inventory, with the counting rules stated

Four different things are counted below and they are not interchangeable:

- a **route row** is one line of §8.2.1 — one method on one path;
- a **path pattern** is a path template with its converters rendered as `<name>`, counted once however
  many methods it serves;
- a **`(method, pattern)` pair** is the unit cache and indexing policy is defined on;
- a **concrete URL** is what a client requests once real slugs are substituted; it is the only unit that
  grows with each new procedure.

| Measure | Canonical table | Legacy redirects | Total |
| --- | --- | --- | --- |
| Route rows | 24 | 2 | 26 |
| Distinct path patterns | 23 (17 fixed + 6 parameterised) | 2 | **25 patterns** (23 + 2 legacy shapes) |
| `(method, pattern)` pairs | 24 | 3 | 27 |

Two different figures in this section are both 25, and they are not the same 25: **25 patterns** counts
the two legacy shapes, while **25 concrete URLs** (below) excludes them entirely. The labels are spelled
out in the text for that reason.

Concrete URLs, with the exclusions stated:

- fixed canonical URLs: 17 in total — 16 reached by the end of Phase 3, plus the Phase 4 catalogue URL;
- each procedure adds 3 URLs (`/procedures/<slug>`, `/procedures/<slug>/document.json`,
  `/verification/<slug>`) and 4 `(method, pattern)` pairs;
- By the end of Phase 3, before the API: 16 fixed + 3 × 3 = **25 concrete URLs**, one of which (`/accessibility`)
  is reserved and returns 404, so 24 are served;
- Phase 4 adds the catalogue URL and two per procedure: **32 concrete URLs** in total;
- each new procedure adds 3 URLs (4 method entries) before the API, and 5 URLs (6 method entries) after.

Both totals — 25 and 32 — **exclude**:

1. **the `/static/<path>` asset space**, which is unbounded in content and handled as assets rather than
   enumerated;
2. **the six concrete legacy URLs**: three legacy page URLs (`/water-content`, `/specific-gravity`,
   `/particle-size-distribution`) and three legacy result-download URLs (`/<old-slug>/result.json`
   each), which exist only to redirect and are retired by design.

Including the legacy URLs, the totals are **31 concrete URLs by the end of Phase 3** (25 + 6) and
**38 with the Phase 4 API** (32 + 6). Those are the figures to use when counting what a crawler, a
monitor or a link checker can actually request.

The superseded figures are withdrawn, with the reason. An earlier revision of this table packed several
paths into single cells, so its "13 rows" was never a route count, and its "27 or 33 URLs" omitted the
static asset space, the favicon and the legacy redirects.

### 8.3 Retained route behaviours and their reasons

| Behaviour | Decision |
| --- | --- |
| Flat `/<slug>` URLs | **Permanently redirected (308)** to `/procedures/<slug>` (§8.2.2). The public shape is hierarchical from day one, and a stale bookmark still reaches the right page with its method intact. `[R]` |
| `/<slug>/result.json` | **Permanently redirected (308)** to `/procedures/<slug>/document.json`; the response already sets `attachment` and `no-store` and keeps both. `[V]` existing behaviour + `[R]` rename and redirect |
| Per-procedure example route | **Not added.** The worked example lives on `/` and in the documentation, rendered from a fixture. An extra route with no user story was unnecessary complexity. `[R]` |
| Dynamically generated sitemap | **Not added.** A hand-written `sitemap.xml` served by an explicit root route is sufficient, and cannot drift into a URL generator that must be maintained. `[R]` |

### 8.4 Navigation and page skeletons

- **Global header:** wordmark; `Procedures`; `Documents`; `Verification`; `About`. No mega-menu, no
  search at three items.
- **Global footer:** `/cli`, the three legal pages, the disclaimer statement, and `/accessibility` once
  it is published. The link inventory is fixed in §8.2.4; operational routes are never linked.
- **Procedure page order:** H1 (title + version chip) → what it computes (two sentences) → inputs table
  → form → result → basis → trace → diagnostics → verification panel → "what this does not establish"
  → citations.
- **Result block:** headline value with unit in a `tabular-nums` figure; state ledger (engine,
  procedure, schema, verification, finality); diagnostics; trace; basis; download.
- **Every result carries its own provenance.** The ledger is part of the result, repeated in the print
  view, not a site footer. `[R]`

### 8.5 Responsive strategy (desktop, tablet, phone — no shrink-to-fit)

| Breakpoint | Width | Layout | Tables | Chart |
| --- | --- | --- | --- | --- |
| Phone | ≤ 480 px | Single column; sticky header collapses to wordmark + `<details>` menu; fields full width; primary action full width | Horizontal scroll inside `.table-scroll` with the first column frozen; never stacked into cards, because stacking destroys column comparison | Server-rendered at 360 CSS px logical width, with label and tick density chosen for that width |
| Small tablet | 481–768 px | Single column; semantically paired fields may pair | As phone | 480–560 px rendering |
| Tablet / small laptop | 769–1120 px | Two-column form grid; result summary may sit beside the form after submission | As desktop | 640–760 px rendering |
| Desktop | ≥ 1121 px | Current 1120 px container; form and result in a 2:5 split | As designed | 760 px |

**Reflow requirement (1.4.10), stated precisely.** At a 320 CSS px viewport the page itself must scroll
in one direction only: no page-level horizontal scrolling, no clipped content, no information lost.
Wide two-dimensional tables may scroll horizontally *inside their own container* where the content
genuinely requires two-dimensional layout; that is evaluated table by table, and the mitigation is to
keep the identifying column visible. Wide tables are not blanket-exempt. `[E]` + `[R]`

**Chart legibility rule.** A 12 px label in a 760 px viewBox rendered at 360 px yields ≈ 5.7 px
effective (§3.4 AX10). The requirement is a **minimum effective label size of 11 CSS px at the narrowest
supported chart width**, achieved by re-rendering at a smaller width with adjusted type and tick
density — `render()` already accepts `width`/`height` `[V]` — or by redesigning the chart for narrow
screens. Uniform downscaling of a desktop chart is not acceptable. Verification: M2 for the arithmetic
(width, label size) and M3 for the rendered result.

### 8.6 Result lifecycle: refresh, focus, print, and the refusal of shareable URLs

Statelessness is retained, so the result is rendered on the POST response. That has consequences which
are now specified rather than left implicit:

| Behaviour | Requirement | Why |
| --- | --- | --- |
| Refresh after a calculation | Re-submits the request; browsers show their resubmission warning | The stateless alternative requires storing the document server-side or encoding it in a URL — both refused. Documented in the UI ("this page is the result of a submission; refresh will resubmit") |
| Focus after success | Moved to the result heading (`tabindex="-1"`), with a visually hidden completion announcement | AX15: otherwise a keyboard or screen-reader user restarts at the top of the form |
| Focus after validation failure | Moved to the error summary, which links to each field | GOV.UK pattern; AX8 |
| Anchor navigation | `scroll-margin-top` on `#result`, `#basis`, `#trace`, `#diagnostics` and every form field equal to the sticky header height | AX14 / 2.4.11 |
| Autofill | `autocomplete="off"` on the numeric and identifier fields | Prevents the browser substituting unrelated personal data into engineering inputs; recorded as a deliberate choice, not a default `[R]` |
| Print | A print action plus the Phase 6a print stylesheet; the POST response is printable directly | No stored artefact is needed to print |
| Shareable result URLs | **Refused**, explicitly and permanently under this architecture | Signing, expiry and revocation would be required to make a URL safe, and nothing justifies the storage or the leakage surface `[R]` |

Verification: M1 for `no-store`/`noindex` headers and the presence of `tabindex`/`scroll-margin`
tokens; M3 for focus movement and the sticky-header obstruction; M4 for the announcement behaviour.

---

## 9. Phase D — visual design system direction

### 9.1 What the current visual language already gets right

It reads as an engineering document rather than a marketing site: hairline borders, a single accent,
monospace for numbers, status colours used only for status (severity is also rendered as text in a
`.sev` chip, so no meaning is colour-only `[V]`), `prefers-reduced-motion` honoured, a print stylesheet
present. The direction extends it rather than replacing it. `[V]`

### 9.2 Tokens: keep, fix, add

All ratios computed with the WCAG relative-luminance formula against `#ffffff`, `#f6f8fa` and
`#fbfcfd`.

> **State at this audit, and what was actually adopted (2026-12-17).** The ratios below are the pre-fix
> measurements. The contrast remediation of `15dfeb0` adopted **smaller** changes than the candidates
> this table proposed, because they were the lightest values that cleared each threshold: `--muted`
> became `#627281` (4.95 / 4.82 / 4.65) rather than `#5b6b7a`; the input boundary became a new
> `--control-line` `#758fa9` (3.36 / 3.27 / 3.15) rather than `#7d8b99`, leaving `--line-strong` for the
> decorative rules; the chart axis became `#7c8d9e` (3.41 white, 3.32 `#fbfcfd`) and the ticks `#7c91a9`
> (3.24 white, 3.15 `#fbfcfd`)
> rather than `#7e8c9a`. **The "Change to" candidates below were not adopted**, and the shipped values
> are asserted by `tests/web/test_contrast.py`. The rest of the token work in this table is unchanged.

| Token | Current (pre-fix) | Computed (pre-fix) | Action proposed at the audit | Rationale |
| --- | --- | --- | --- | --- |
| `--muted` | `#6b7c8c` | 4.30 / 4.04 / 4.18 — **fails 4.5:1** | **Change** to `#5b6b7a` (5.48 / 5.15 / 5.34) — *not adopted; see the note above* | The caveat text is the product's differentiator and is currently its dimmest text, including table headers |
| Input border | `--line-strong` `#c4cfda` | 1.58 / 1.48 / 1.54 — **fails 3:1** | **Change** to `#7d8b99` (3.49 / 3.27 / 3.39) | 1.4.11: the field boundary is the affordance |
| Chart axis | `#9aa7b4` | 2.45 — **fails 3:1** | **Change** to `#7e8c9a` (3.44) | Axis strokes carry meaning; grid lines stay decorative |
| `--ok`, `--warn`, `--err`, `--note` | as declared | 5.43–6.36 on their soft backgrounds | Keep | Already pass; used semantically |
| `--accent` | `#1f4e79` | 8.66 on white | Keep | A document blue, not a product-gradient blue |
| `--radius` | 10 px | — | Split: 6 px controls, 10 px cards, 0 tables | Rounding a numeric table implies a card, not a table |
| `--shadow` | One elevation | — | Keep exactly one | A second elevation invites the generic card-stack look |
| Numeric type | Mono at 0.92 em | — | Add `font-variant-numeric: tabular-nums`, right-align numeric cells | Decimal alignment is a correctness cue |
| Breakpoints | 640 px only | — | 480 / 768 / 1120 px | Tablet support does not exist today |
| Focus | `outline: none` + 16 % ring | Border change reaches 8.66 | **Change:** keep a visible outline and add one `:focus-visible` token for links, buttons, row controls and `<summary>` | 2.4.7/2.4.11; a low-opacity glow alone is fragile against future border tweaks |

**Token changes are locked by a CI test (M2)** that recomputes every declared pair and fails below
4.5:1 (text) or 3:1 (non-text). A token cannot be "fixed" in review and regress later.

### 9.3 Typography

- **Text face:** the existing system stack, kept. A webfont adds a request, a CLS risk and a CSP entry
  for a marginal gain. `[R]`
- **Numeric face:** system monospace, already present. `[V]`
- **Scale:** fix a six-step scale — 12.5/14/15/18/22/30 px — because the current stylesheet declares
  nineteen distinct `rem` font sizes between 0.7 rem and 1.9 rem on top of a 15 px body `[V]`. That is
  not a scale, it is accretion. `[R]`
- **Measure:** body copy capped at 70 ch (already the case for `.lede`) `[V]`; caveat blocks capped at
  78 ch. `[R]`

### 9.4 Signature elements

1. **The trace rail.** A numbered, monospace derivation with a hairline gutter, each step carrying its
   expression, value, unit and source. It exists in the output document `[V]`; the design makes it the
   visual centrepiece of a result rather than a table at the bottom. `[R]`
2. **The band.** The PSD chart draws the reported interval as a shaded band rather than a curve, because
   the engine produces no curve `[V]`. Any future interval output uses the same language; a smoothed
   line is never substituted. `[R]`
3. **The state ledger.** A fixed-position block of key/value pairs (engine, procedure, schema,
   verification, finality) in monospace with 1 px rules, on every result and every print. `[R]`
4. **Epistemic chips.** `standard` / `literature` / `derived` / `project policy` as text inside a 1 px
   border — never colour alone, never an icon alone. `[R]`
5. **Refusal typography.** Where a value does not exist, the em dash and the word — never a zero, never
   a blank, never a guess, which the macros already do `[V]`. `[R]`

### 9.5 Explicit anti-patterns (prohibitions, not preferences)

- No gradient backgrounds, no glass/blur panels, no 3D or isometric illustrations.
- No stock photography of cliffs, soil cores, hard hats or site machinery.
- No stock "engineering" icon set; at most six line glyphs, drawn once, used consistently.
- No marketing counters ("10 M calculations") unless the number is measured and stamped with a date.
- No testimonial carousel, no logo wall, no "trusted by" strip while the service has no named users.
- No dark mode at launch (it doubles the contrast work); decide it explicitly later.
- No animated hero, no scroll-triggered reveals, no toast notifications, no skeleton loaders.
- No modal dialogs; inline panels and page states only.
- No colour-only encoding of diagnostics, state or basis type.
- No emoji, no badge counts, no decorative iconography.
- No inline `<style>` or `style=` attributes in templates or generated SVG, so the CSP stays strict
  (§5.4).

### 9.6 Motion and print

- Motion: 120 ms `ease-out` on state change only. No parallax, no skeleton loaders — the interface is
  server-rendered, so a skeleton would be theatre. Honour the existing `prefers-reduced-motion` block. `[V]` + `[R]`
- Print (Phase 6a): AX5, 12 mm margins, monochrome-safe, trace table retained, page footer carrying
  engine version, procedure version, schema version and the SHA-256 of the canonical document, with a
  page counter. This is the artefact Phase 6b turns into a server-side PDF, if that is justified. `[R]`

---

## 10. Phase E — public deployment readiness

Nothing in this section exists today except where a row says so. Every item is a deliverable, not a
description of current capability. `[V]`

### 10.1 Component review

| Component | Why it is needed | Launch-blocking? | Cost / complexity | Simpler alternative, and why not |
| --- | --- | --- | --- | --- |
| **WSGI server** (Gunicorn with `gthread` workers) | Flask's own guidance excludes the development server from public service `[E]`; the current entry point uses it `[V]` | **Yes** | Low / Low | None. `gthread` gives concurrency with a single process, which also keeps the in-process rate limiter exact (§10.4) |
| **TLS termination + reverse proxy** | HTTPS precedes HSTS and protects form submissions; `ProxyFix` is required so the app sees the real scheme and client address `[E]` | **Yes** | Low / Low | Platform-managed TLS (PaaS or edge CDN) removes the need to run nginx. Preferred |
| **Container image + lock file** | Reproducible deploys of a stateless service; ranges alone make two deploys of one commit differ `[V]` | **Yes** | Low / Low | Buildpack deploy from a pinned constraints file. Acceptable |
| **Image registry with retention** | Rollback needs the previous image to exist | **Yes** | Low / Low | Platform release history, if it keeps N previous releases |
| **Response caching policy** | Results are engineering data on possibly shared machines. JSON already sets `no-store` on success only; HTML results and every error response set no cache header `[V]` | **Yes** | Low / Low | None acceptable. Add `Cache-Control: no-store` and `X-Robots-Tag: noindex` to every response on every calculation pair — success and error alike — set centrally in `after_request` keyed on `(endpoint, policy_method)` — `HEAD` consulting the `GET` entry, `OPTIONS` its own — never on the path alone |
| **Security headers + strict CSP** | The app sets none `[V]`; OWASP recommends a standard set `[E]`; no third-party assets `[V]` | **Yes** | Low / Medium | Edge injection of headers is possible but drifts from templates and cannot be tested with the app |
| **SVG presentation attributes** | Required so the strict CSP does not break the chart (§5.4) | **Yes** | Low / Low | `style-src 'unsafe-inline'` — rejected |
| **CSRF counter-measure on HTML POST** | State-changing POST with no check today `[V]` | **Yes** | Low / Low | Fetch Metadata + `Origin` fallback; Flask-WTF only if sessions ever appear (§5.4) |
| **Rate limiting** | Public, unauthenticated calculation endpoints with no limit `[V]` | **Yes (modest)** | Low / Low | Coarse edge limit plus per-process backstop (§10.4). No shared store |
| **Row-count and payload bounds** | 1 MiB body cap exists `[V]`, but sieve rows are uncapped in the form layer | **Yes** | Low / Low | Cap rows in the form layer at a documented maximum and report the cap in the UI |
| **Consistent error handlers** | Only 404 is handled `[V]`; 400/405/413/429/500 fall through to framework defaults | **Yes** | Low / Low | None acceptable for a public service |
| **Request ID + structured logs** | Without them a public failure is undiagnosable; no logging configuration exists `[V]` | **Yes** | Low / Low | Platform log capture of plain text; JSON preferred |
| **Log content policy** | Logs are the one place user data could persist | **Yes** | Low / Low | None; §10.7 defines it and M2 proves it |
| **Liveness + readiness endpoints** | Platform health checks need a cheap endpoint, and readiness must catch a broken image (missing registry TOML) | **Yes** | Low / Low | `/` as health — rejected: it renders the registry and cannot distinguish "up" from "usable" |
| **Staging environment** | Every header, status and redirect claim in Phase 2 is verified there before production; Phase 2 acceptance depends on it | **Yes** | Low / Low | A preview hostname on the same platform, with the same container and a non-public DNS name |
| **Deployment metadata** (`DEPLOYED_COMMIT`, optional `DEPLOYED_AT` string) | `/status` must not read the clock (§3.2) | **Yes** | Low / Low | Omit `/status` entirely; acceptable |
| **Uptime monitor** | Users need to know whether a rejection is theirs or the service's | Yes | Low / Low | Monitor only; a status page is post-launch |
| **Error tracking (e.g. Sentry)** | Turns a production 500 into a diagnosable event | No | Low / Low | Request IDs plus logs until traffic justifies it |
| **Database** | No requirement exists: results are computed and returned, not stored `[V]` | **No — do not add** | High / High | None needed; adds migrations, backups, retention and a data-protection surface |
| **Accounts / authentication** | Nothing requires identity at launch | **No — do not add** | High / High | None. Deferred to Phase 7 and gated on research |
| **Shared rate-limit store (Redis)** | Only needed for exact limits across multiple processes | **No** | Medium / High | Single `gthread` process (§10.4) keeps limits exact without a new service |
| **Job queue / async worker** | Calculation is pure, in-process and fast; no I/O in the engine `[V]` | **No** | Medium / High | None; a queue adds failure modes without a measured need |
| **Analytics / RUM** | Would provide field Core Web Vitals, which lab tools cannot `[E]` | No | Low / Medium (privacy) | Server-side request counts, or aggregate field data only if traffic ever suffices; cookie-free if used at all |
| **Status page** | Internal operational transparency | No | Low / Low | `/status` covers the launch need |

### 10.2 Minimum reliable architecture

```
client ──TLS──▶ edge (managed CDN/proxy: TLS, static caching, coarse rate limit)
                     │
                     ▼
              one stateless container (non-root)
              ├── Gunicorn, gthread, 1 process × N threads
              ├── Flask app (create_app) ──▶ engine (pure)
              ├── security headers + strict CSP (after_request)
              ├── Fetch Metadata / Origin check on POST
              ├── Cache-Control: no-store + X-Robots-Tag: noindex on calculation routes
              ├── in-process rate limiter (backstop) + row caps + 1 MiB body cap
              ├── JSON logs to stdout with request id, no request bodies
              ├── /livez (process), /readyz (registry loads + fixture executes)
              ├── /status (release version, schema version, deployment commit only)
              └── documented error pages for 400/404/405/413/429/500
                     │
                     └── uptime monitor (external probe) → operator alert
```

No database, no cache tier (HTTP cache headers are set per `(endpoint, policy_method)` entry in the
application, not by a caching service), no
queue, no session store, no object storage, no second service. Scaling
means more replicas, and more replicas means the per-process limiter becomes a backstop rather than an
exact limit — which the edge limit covers. Recovery means redeploying the same image. The only durable
artefacts are the image and the documents users download. `[R]`

### 10.3 Failure modes and what the user sees

| Failure | Behaviour | Status | Requirement |
| --- | --- | --- | --- |
| Engine rejects input | Result page with diagnostics, no result value | **200** (a successful request producing a documented rejection) | Already the design `[V]`; keep |
| Form input invalid | Re-rendered page, error summary + inline errors, nothing sent to the engine | **200** for the HTML route (decision D-11, §13.2) | Changes current 400 behaviour `[V]` → `[R]` |
| API input invalid | Structured error document with diagnostics | **422** | Phase 4 |
| Malformed request (bad content type, unparseable body) | Plain, styled error page | **400** | Phase 2 |
| Method not allowed | Styled error page, `Allow` set intact, no `request.endpoint` to key on — so the unmatched fallback headers (`no-store`, `noindex`) apply (§8.2) | **405** | Phase 2 |
| Body over 1 MiB | Styled page explaining the limit and the row cap | **413** | Phase 2 |
| Rate limited | Styled page stating the limit and retry guidance | **429** + `Retry-After` | Phase 2 |
| Not ready (registry or fixture failure) | Readiness probe fails; edge stops routing | **503** from `/readyz` | Phase 2 |
| Unexpected exception | Generic page with a request id; traceback in logs only | **500** | Phase 2; never render a traceback publicly |

### 10.4 Rate-limit model (decided)

**Selected:** a coarse limit at the edge (per client IP, generous) plus a per-process in-process
backstop inside the application, with the application deployed as **one `gthread` process with N
threads** at launch.

| Consequence | Statement |
| --- | --- |
| Exactness | With one process the in-process counter is exact; with N processes the effective limit is N × the configured value, and the edge limit becomes the real control |
| Restart behaviour | In-process counters reset on deploy or restart — documented as a known limitation, not a defect |
| No shared store | Redis or an equivalent is **not** introduced; it would add a service, a failure mode and an operational cost that no measured requirement justifies |
| Registry tests | Limiter configuration is asserted by M1 (headers/status on the N+1th request in a test client), not by load testing |
| Client identity behind a proxy | `ProxyFix` must be configured with the correct number of trusted proxies, otherwise the limiter keys on the proxy address and every client shares one bucket |

### 10.5 Staging, promotion and rollback

| Item | Definition |
| --- | --- |
| Minimum staging environment | Same container image, same environment variables, same headers/CSP, same error handlers, a non-public hostname, no staging data, and the same engine version as the intended production release |
| What staging is *not* | Not a data replica, not a load-test target at launch, not a place where configuration may diverge silently — divergence is a defect |
| Promotion | A release is any tag whose CI run is green; promotion is deploying that exact image digest to production |
| Rollback | Redeploy the previous image digest; the runbook records the command, the verification request and the expected headers. Rehearsed once in Phase 2 |
| Verification after deploy | M5: `/livez` 200, `/readyz` 200, one fixture calculation producing a document byte-identical to the CLI output, headers present, result routes `no-store` |

### 10.6 HSTS rollout (staged)

OWASP recommends `max-age=63072000; includeSubDomains` and warns that a misconfigured HSTS header can
make the site unreachable for the `max-age` duration. `[E]` The rollout is therefore staged:

| Step | Header | Precondition | Verification |
| --- | --- | --- | --- |
| 1. Staging | `max-age=300` | TLS valid on the staging hostname | M5 on staging |
| 2. Production, short | `max-age=86400` | One week of production TLS without incident | M5 on production |
| 3. Production, long | `max-age=31536000` | No TLS or redirect incidents; every subdomain of the apex confirmed HTTPS-ready | M5 |
| 4. `includeSubDomains` / preload | only if step 3 is stable for a prolonged period | Explicit decision recorded, DNS inventory reviewed | M5 + M6 |

Preload is **not** part of launch and is not recommended by this roadmap unless step 4's preconditions
are met and recorded. `[R]`

### 10.7 Logging and privacy (decided)

| Question | Decision |
| --- | --- |
| What is logged per request | Timestamp, method, route pattern (not the raw path with identifiers), status code, duration, request id, response size, user-agent family, truncated client address |
| What is **never** logged | Request bodies, submitted engineering values, sample identifiers, `notes` fields, query strings containing data, full IP addresses, cookies (there are none), stack traces at `INFO` or below |
| Client address | Truncated to a /24 (IPv4) or /48 (IPv6) prefix, or omitted entirely if not needed for abuse handling — whichever is chosen must be written down |
| Retention | 14 days hot, then deleted; no archival copy |
| Access | Operator only; documented in the runbook |
| Purpose | Security, availability and debugging; stated in the privacy notice |
| Proof | M2: a test that submits a document containing a unique sentinel string through the HTML and JSON routes and asserts the string appears in no log line emitted during the test |

### 10.8 Jurisdiction-specific items to verify before launch

Flagged `[U]`: they depend on who operates the service, from where, and whether money changes hands.
None has been checked against current statute text.

| Item | Why it may apply | What would settle it | Owner |
| --- | --- | --- | --- |
| Operator identification on the site (German `Impressum` duty) | If operated commercially from Germany, provider identification is generally required | Written confirmation from a qualified adviser for the actual operator and legal form | D-1 (operator) |
| Privacy notice and lawful basis for logs | Logs may contain personal data | Short data-protection review; §10.7 minimisation reduces the work | D-1 |
| Cookie/consent posture | Relevant only if cookies or non-essential storage appear; the launch design has neither `[V]`/`[R]` | Confirm the launch build sets no non-essential storage | Phase 2 review |
| Accessibility obligation | The European Accessibility Act covers specified consumer-facing services; a B2B calculation tool is plausibly outside it, but this has **not** been verified | Legal check; regardless, WCAG 2.2 AA is the chosen engineering target | D-7 |
| Terms of use and liability wording | A public service needs terms distinct from the Apache-2.0 licence of the code | Draft by a qualified adviser, reusing `DISCLAIMER.md` content where accurate | D-1 |
| Standard designations on public pages | Permitted as citations; clause text, tables and acceptance criteria are not `[E]` | Editorial review of each method page against standing rule 4 | Phase 3 |

### 10.9 What the current README and footer would have to change

Both describe a local, single-operator, loopback-only tool `[V]`. That is accurate today and would be
false the moment the service is public. Phase 0 edits exactly these surfaces — README §"Graphical
interface" and the footer in `base.html` — before any deployment, so the first public impression is not
contradicted by the repository. `[R]`

---
## 11. Phase F — staged roadmap

Eight phases. Each is independently reviewable, ends with evidence in the repository, and adds no
calculation behaviour except where a phase says so explicitly. Priorities: P0 (blocks launch), P1
(materially improves the public product), P2 (defer until evidence). Complexity is Low/Medium/High in
implementation effort, not calendar time; no dates are proposed, because velocity for this project is
unknown and a fabricated schedule would be the least honest artefact in this document. `[R]`

### 11.0 Standing gates and ADR conventions

ADR files follow the existing `docs/adr/NNNN-slug.md` convention. The four this roadmap requires are
`0006-deployment-topology.md`, `0007-error-model-and-status-codes.md`,
`0008-api-and-input-schema.md` and `0009-pdf-pipeline.md`. Each is written before, or in the same
change as, the implementation decision it governs, and is reviewed as a document (M6). Where a phase's
required changes depend on a decision the ADR has to take, the ADR is **accepted** before that dependent
implementation lands — a draft is not a gate. ADR 0006 is the first case: its registry-shape decision is
accepted before the Phase 1 registry is implemented (§11 Phase 1, §11.10), while the deployment-topology
decisions it also carries remain Phase 2 gates. No ADR has been accepted: all four remain
`proposed — decision pending`.

Every phase closes only when all of the following hold. They are not restated per phase.

| Gate | Requirement | Method |
| --- | --- | --- |
| **G-CI** | `ruff check`, `ruff format --check`, `mypy src`, full pytest suite green on Python 3.11, 3.12 and 3.13 | M1 |
| **G-COV** | Coverage stays at or above **95 %**, branch coverage on, `source = ["stratalab"]`, enforced by `fail_under` in CI | M1 |
| **G-OSG** | Output-stability gate: every fixture's canonical document is byte-identical to its recorded snapshot, or the diff was reviewed and recorded as an intentional engineering change (procedure version bumped, `CHANGELOG.md` entry) | M1 + M6 (from Phase 1 onward) |
| **G-DOC** | The claims register and this roadmap are updated in the same change whenever public behaviour or a public claim changes | M6 |
| **G-SCOPE** | No new runtime dependency without a row in §10.1 and a note in the phase | M6 |

### Phase 0 — Truth pass, route freeze, claims register

| | |
| --- | --- |
| **Objective** | Make every public statement true at the moment the service becomes public; **prepare** the route and information architecture for freezing; record the claims that public text may make; seed the ADRs the later phases depend on; obtain the inputs that make implementation defensible. |
| **Required repository changes** | `README.md` §"Graphical interface" rewritten for a public service while keeping the local mode documented; footer copy in `web/templates/base.html` replaced (loopback claim, telemetry claim, "local interface"); the `DISCLAIMER.md` text reviewed by the operator's adviser and approved for publication by the Product Owner, recorded in [`legal-content-approval.md`](legal-content-approval.md); a **claims register** in `docs/product/` listing every public sentence that asserts something about capability, with the evidence it rests on; the route contract in §8.2 reviewed by a named person (M6) and declared frozen before Phase 1 begins, together with an explicit record of the legal and identification content D-1 must supply; ADR stubs created for 0006–0009 with scope and owner, so later phases cannot invent them mid-flight. **No route is created in Phase 0**: `/about` and the three legal pages are Phase 1 deliverables, and the only code edits in this phase are corrections to text that already exists (`README.md`, the `base.html` footer). |
| **Dependencies** | **Preconditions** — required before the phase opens and each answered and marked resolved in the decision record §3 before the criterion that consumes it can be met: D-1 (operator identity and legal content), D-2 (domain and name), D-4 (claims register policy), D-7 (accessibility statement wording), and D-11 for the status-code semantics ADR 0007 records. D-11's ADR is drafted by Phase 1, not here. **D-2 is a precondition and not an exit test of its own**: no Phase 0 criterion checks a canonical origin, because Phase 0 publishes nothing — the first criterion that consumes D-2 is Phase 3's sitemap (M2), and the sitemap is not built until then. Resolving a precondition means the owner records the answer, not that the phase builds anything with it. |
| **Priority / complexity** | P0 / Low in code; **externally gated** — the phase writes documents, but its acceptance waits on D-1 and a qualified adviser's review, which no phase can produce |
| **ADRs** | Seed placeholders for 0006, 0007, 0008, 0009 (full text lands in the phase that decides each). |
| **Risks** | (a) Rewriting the footer is easy to get wrong in the other direction — over-claiming to sound like a product. Mitigation: the claims register is reviewed line by line (M6), and G-DOC keeps it current. (b) **The phase's exit depends on an input no phase can produce** — D-1 answered, a qualified adviser's review, and the Product Owner's approval of the exact text. If that input slips, criteria 2 and 3 cannot be met and Phase 1 does not open; there is no in-repo fallback, and drafting the text to unblock the phase is out of scope by design. Mitigation: criteria 1, 4 and 5 are independent of it and can be completed while it is outstanding, and the approval record states exactly what is missing rather than leaving a reader to infer progress. |
| **Acceptance criteria** | (1) No public text claims a capability, standard relationship or engineering status that is not recorded in a contract, the registry, or the claims register — reviewed against the register (M6) and asserted against the banned-vocabulary list where applicable (M2). (2) The disclaimer text is approved for publication and §8.2.4 records, page type by page type, where its link appears; no page is required in this phase. **Testable against [`legal-content-approval.md`](legal-content-approval.md)**: the record names the content file and its SHA-256, the adviser's review reference, the approving role, the approver and the date, and a check recomputes the hash of the named file and fails when it differs from the approved one (M2, M6). **Not met — that record is a pending template: no review, no approval, no hash.** (3) The legal and about content set is supplied and approved — D-1 answered, operator identification and contact route recorded, terms, privacy and disclaimer text reviewed by a qualified adviser — so Phase 1 can render it without drafting legal text. **The same record is the evidence for all four documents, one row each**, and the criterion is met only when every row is approved, the approver and the adviser are named, and every stored hash matches the file on disk (M2, M6). **Not met — D-1 is unanswered and no content document exists.** **This criterion is about content, not routing: Phase 0 builds no page.** (4) The route contract is **approved and frozen** by a named person (M6). The evidence is the approval itself: a named reviewer, a date, and the frozen table — §8.2 of this document, unamended since that review — recorded in the decision record. **Nothing about Phase 1 is evidence for this criterion and nothing about Phase 1 is required to satisfy it.** The freeze has one binding consequence, and it is a constraint on later phases rather than a Phase 0 test: from the freeze onward, Phase 1 implementation and tests use these canonical URLs only, and any change to them requires a formally reviewed amendment under §8.2.5. (5) The claims register exists and covers every public sentence class (M6). |
| **Out of scope** | Any change to procedure behaviour, contracts, schemas, verification text or standards-registry content; **every route and every new page template**, including `/about` and the three legal pages (Phase 1); legal drafting of any kind; the accessibility rework. |

### Phase 1 — First route increment, accessibility, responsive correctness, snapshot harness, browser test capability

| | |
| --- | --- |
| **Objective** | Implement the route set §8.2 schedules for this phase — the `/procedures/<slug>` pair, the legacy redirects, the static and icon handlers, and the four informational pages whose content Phase 0 approved — and meet WCAG 2.2 AA on the three procedure pages, the start page and the catalogue; make the interface work at 320 CSS px without shrink-to-fit; and install the document-level regression protection and browser verification capability every later phase depends on. |
| **Required repository changes** | `static/app.css`: token corrections per §9.2 (**the three contrast tokens are already applied in `15dfeb0` with the values recorded in §9.2's status note**), four breakpoints, `:focus-visible` token, target-size minimums including a first `.remove-row` rule, `scroll-margin-top`, tabular numerals, print identity; `templates/base.html`: skip link, meta description, `theme-color`, favicon, `<main id>`; `templates/_macros.html`: error-summary macro, `aria-describedby` wiring, `<caption>` and `scope="col"`/`scope="row"`, hint/error moved out of the `<label>`; procedure templates: fieldset/legend where fields form a group, `<noscript>` note, `tabindex="-1"` on the result heading, visually hidden completion announcement, `autocomplete="off"` — *the skip link, `<main id>`, `scope="col"` and the `aria-describedby` wiring were delivered early, in PR #10 (`d62d989`), with the browser job that tests them*; `web/forms.py`: error model extended to carry field id + message, decimal-comma acceptance at the form boundary with an explicit grouping-separator rule, invalid-form responses return **200** per ADR 0007; `web/chart.py`: replace the inline `<style>` block with SVG presentation attributes, width-aware label sizing, three width variants; **new `tests/web/test_documents_snapshot.py`** plus `tests/fixtures/documents/` holding the canonical text for every fixture; **new `tests/web/test_web_a11y.py`, `test_web_contrast.py` (text **and** non-text pairs), `test_web_form_numbers.py`, `test_web_csp.py`**; `pyproject.toml` `dev` extra gains `playwright` and a pinned browser build; `.github/workflows/ci.yml` gains a browser job (install browsers, run the M3 suite, upload traces) — the first CI change in this roadmap, scoped to `contents: read`; **routes**: `web/app.py` gains the canonical `/procedures/<slug>` pair, the 308 redirects of §8.2.2, the `/static/<path>` and `/favicon.ico` handlers (the static handler replacing the framework's default mount so its cache policy is controlled), and the `/about`, `/legal/terms`, `/legal/privacy` and `/legal/disclaimer` pages rendered from the text Phase 0 approved — no legal wording is drafted in this phase; a **single authoritative web-layer slug mapping** in `PAGES` (one entry per registered procedure, no duplicate slug, every slug resolving to one procedure, asserted by a test); **the endpoint-policy registry §8.2 defines, introduced in this phase**: one logical record per registered endpoint, holding that endpoint's `GET` and/or `POST` entries where it serves those methods and an explicit `OPTIONS` entry in every case — `GET`-only, `POST`-only, `GET`+`POST` and the legacy endpoints of §8.2.2 alike — each `OPTIONS` entry holding exactly `Cache-Control: no-store` and `X-Robots-Tag: noindex`, never inherited, defaulted or resolved by a lookup fallback (the values may come from a shared constant; the entry must be in the record), with the registry's physical shape and data structure decided by **ADR 0006**, accepted for that decision **before** the registry is implemented; **`tests/web/test_web_policy_registry.py`**, the structural test criterion (12) requires — it enumerates endpoints from the registry's own records, cross-checks that enumeration against this phase's route inventory, and inspects each record for its explicit `OPTIONS` entry, so it fails when the registry, a record or an entry is absent and cannot pass from observed HTTP headers; and **`tests/web/test_web_routes.py`**, one assertion per `(method, URL)` pair **introduced up to and including this phase** — not the whole of §8.2.1 — covering success and error responses, canonical behaviour, the five legacy redirect cases of §8.2.2, `HEAD` and `OPTIONS` semantics, `405` with a correct `Allow` set, the matched/unmatched cache and indexing rules of §8.2 (including the fallback for an unmatched `404` and `405`), and the cache and indexing headers of each pair, driven by a route inventory that fails when a pair introduced in the current phase has no assertion. Later phases extend that inventory as they add pairs. |
| **Snapshot harness design** | Canonical serialisation already exists: `dump_document` uses `sort_keys=True`, `indent=2`, `ensure_ascii=False`, `allow_nan=False` and a trailing newline `[V]` (`serialization.py:89-108`). The harness stores the exact text for each of the 22 fixtures, hashes it, and compares byte-for-byte. Coverage is controlled: every registered procedure must have at least one snapshot per input branch that produces a document (accepted and rejected), asserted by a registry-driven test. Updates are **never** automatic in CI: an intentional change requires a recorded engineering reason, a `CHANGELOG.md` entry and a procedure-version bump where numbers change, and the regenerated file is reviewed in the pull request (M6). |
| **Dependencies** | **Phase 0 accepted against criteria 1–5** — not the route freeze alone: the freeze (criterion 4) is one of five, and criteria 2–3 are the legal and about content. Plus the claims register, ADR 0007, **ADR 0006 accepted for its registry-shape decision** — the registry is this phase's deliverable, so that decision cannot wait for Phase 2, while the deployment-topology part of the same ADR stays a Phase 2 gate — the D-1 content approved and recorded in `legal-content-approval.md`, and a recorded implementation authorisation (§8.2). D-5 (decimal separator) and D-6 (error model) settled before merge. The four informational pages cannot merge before D-1 is answered and the content approved; their content is Phase 0's, their implementation is this phase's. **The Phase 0 freeze binds this phase**: implementation and tests use the frozen canonical URLs from §8.2 only, and any change to them requires the reviewed amendment process of §8.2.5 — a constraint this phase inherits, not evidence that Phase 0 is complete. **The re-split that placed them here is a proposed planning amendment requiring the Product Owner's confirmation at the M6 review (Appendix A.6 is history, not that confirmation).** |
| **Priority / complexity** | P0 / Medium–High (the harness and the browser job are new capability, not styling). The four informational pages added by the Phase 0/Phase 1 re-split are an **unestimated scope increase**: no per-page effort figure is given here, because the estimate depends on D-1's content length and on how much of the page skeleton the accessibility work already builds, and a number invented today would be a guess dressed as a plan. What can be said without inventing anything: the phase now adds four routes, four templates and their content-binding tests on top of the work it already carried, which is why the rating rose from Medium to Medium–High. |
| **ADRs** | **ADR 0006 — deployment topology and operational model**, accepted for the registry-shape decision before the registry lands (the deployment-topology decisions the same ADR carries are Phase 2's); **ADR 0007 — error model and HTTP status-code semantics** (written before the form-status change lands). |
| **Risks** | (a) Automated checks give false comfort — mitigated by requiring an M4 pass as part of the phase, not an extra; (b) the decimal-comma parser could change documents — mitigated by G-OSG, which must be green for every existing fixture; (c) browser tests are slow and flaky — mitigated by a small fixed viewport matrix, one browser for the default run and a single Firefox job, retries limited to two, and traces uploaded on failure; (d) the four pages depend on content approved only at the Phase 0 gate, so a slipped D-1 blocks the phase's **exit** rather than its start — mitigated by building skeletons and tests first and binding content last; (e) the phase is now larger than the plan it inherited, without a re-estimate — recorded rather than hidden in a rounder number. |
| **Acceptance criteria** | (1) Every text token pair used in templates computes ≥ 4.5:1 (≥ 3:1 large text) **and** every non-text pair listed in §3.4 AX2 computes ≥ 3:1 — asserted by a test that recomputes from the stylesheet (M2). (2) No interactive target below 24 × 24 CSS px except inline links in prose — asserted in the browser at all three viewports (M3), with the CSS minimum declared so the assertion has a source (M2). (3) At 320 CSS px the page does not scroll horizontally and no content is lost; tables scroll only inside `.table-scroll` (M3). (4) On validation failure, focus lands on the error summary and every summary link reaches its field without the sticky header covering it (M3) and the announcement is heard with a screen reader (M4). (5) On success, focus lands on the result heading and the completion message is announced (M3, M4). (6) Rendered responses contain no inline `<style>` element or `style=` attribute (M2), and a strict CSP produces **no console violation** at all three viewports (M3). (7) With JavaScript disabled every procedure still calculates and renders a complete result (M3). (8) Chart labels render at ≥ 11 CSS px effective at 360 px width — arithmetic from `render()` width and label size (M2), confirmed in the browser (M3). (9) The snapshot harness fails when one value in one document is tampered with, and passes unchanged for all 22 fixtures otherwise (M1). (10) Every route pair introduced by this phase matches §8.2.1 and the legacy rules match §8.2.2: methods, `HEAD` and `OPTIONS` behaviour, `405` with a correct `Allow` **set**, redirect status and `Location`, and that no query string is forwarded — asserted pair by pair, with the inventory test failing when a pair has no assertion (M1). (11) The cache and indexing headers are asserted on the success **and** error responses of every pair this phase introduces (`400`, `404`, `409`, `413`, `429`, `500` as applicable), so no error body on a calculation pair is cacheable or indexable (M1). (12) The cache and indexing headers are asserted per `(endpoint, policy_method)` entry (§8.2), on every endpoint this phase introduces: a `GET` and an automatic `HEAD` on the same endpoint return the **same** cache and indexing headers, both having consulted the `GET` entry; an automatic `OPTIONS` carries `Cache-Control: no-store` and `X-Robots-Tag: noindex` from the endpoint's explicit `OPTIONS` entry; a `POST` returns its own `POST` entry's headers, so `GET` and `POST` on `/procedures/<slug>` differ; `Allow` values are compared as normalized **sets**, not as literal strings. Non-inheritance is asserted by **two separate tests**, because one header assertion cannot distinguish an explicit entry from an inherited policy when the two produce the same headers. **A structural registry test** enumerates every registered endpoint and asserts that an explicit `(endpoint, OPTIONS)` entry exists and that it holds exactly `Cache-Control: no-store` and `X-Robots-Tag: noindex`; it fails when the entry is missing, inherited from the `GET` entry, generated by a lookup fallback, or supplied by a default the endpoint's record does not contain — the value may come from a shared constant, but the entry must be present in the record. **An HTTP behaviour test** sends an automatic `OPTIONS` to a representative `GET`-only, `POST`-only and `GET`+`POST` endpoint, asserts the same two headers on each response, and asserts that none of the three carries the endpoint's `GET` or `POST` cache policy. The structural test proves explicit registration; the HTTP test proves effective response behaviour, and neither substitutes for the other: the structural test inspects the registry rather than responses, enumerates endpoints from the registry's own records, cross-checks that enumeration against this phase's route inventory, and **fails while no registry exists** — it does not skip, and it cannot pass because HTTP responses happen to carry the right headers. The unmatched case is asserted by its condition, not by a list of status codes: every response the suite can produce with `request.endpoint` `None` — an unmatched `404`, a `405` for an unaccepted method, and a synthetic response returned before dispatch on such a path — carries `Cache-Control: no-store` and `X-Robots-Tag: noindex`, and the test records `request.endpoint is None` for each, so the fallback is proved to be selected by the condition rather than by the status code (M1). (13) `/about` and the three legal pages render without JavaScript and without a database once the D-1 content is approved and recorded in `legal-content-approval.md`, and are the only pages added besides the procedure pair (M1, M3). (14) G-CI, G-COV, G-OSG green. |
| **Out of scope** | A visual redesign, dark mode, changes to result content or ordering, any change to engine rounding, any route beyond those §8.2.1 marks for this phase — the `/procedures/<slug>` pair, the `/static/<path>` and `/favicon.ico` handlers, the §8.2.2 redirects and the four informational pages — and therefore no catalogue, verification, document, machine or operational page, and no registry schema change. |

### Phase 2 — Deployment hardening, staging and operational readiness

| | |
| --- | --- |
| **Objective** | Make the service safe and diagnosable to operate publicly, with a rehearsed deploy and rollback, before any public hostname resolves. |
| **Required repository changes** | `gunicorn.conf.py` (gthread, one process, N threads, timeouts) invoking `create_app()`; `Dockerfile` (multi-stage, non-root, pinned base) and a lock/constraints file; `web/app.py`: `after_request` implementing the header set and the per-`(method, URL)` cache and indexing policy, keyed on `(endpoint, policy_method)` — `HEAD` consulting the `GET` entry, `OPTIONS` consulting the endpoint's own entry, `POST` consulting its own — so `GET` and `POST` on `/procedures/<slug>` are governed independently, error responses raised inside a matched view inherit their entry's headers, and responses with no matched endpoint take the fallback, `ProxyFix` with the correct trusted-proxy count, Fetch Metadata/`Origin` check on HTML POST, row cap, in-process rate limiter; error handlers for 400/405/413/429/500 with request ids and no tracebacks; `/livez`, `/readyz` (registry load + one fixture through `engine.run`), `/status` (versions + `DEPLOYED_COMMIT` string only); JSON logging per §10.7; uptime monitor configuration in the runbook; staging environment with the same image; `.github/workflows/ci.yml` gains dependency audit, container build, header/status assertions (M1 against the test client) and a tag-triggered deploy job with permissions scoped to the platform, never `contents: write`; `docs/operations/runbook.md` (deploy, rollback, rotate, incident, staging vs production differences). |
| **Dependencies** | Phase 0 accepted (contract frozen by review, claims register, D-1 content approved) and Phase 1 (the four informational pages must exist before a public hostname; the chart's presentation attributes must exist before the strict CSP is enabled; the browser job must exist to check for violations). ADR 0006 accepted for its deployment-topology part (its registry-shape part was accepted before the Phase 1 registry landed); D-3 (hosting), D-8 (monitoring owner), D-10 (rate-limit model). |
| **Priority / complexity** | P0 / Medium |
| **ADRs** | **ADR 0006 — deployment topology and operational model** (its registry-shape part accepted before the Phase 1 registry lands; its deployment-topology part before the container and the deploy job land). |
| **Risks** | (a) Headers breaking the app — mitigated by asserting headers and rendering in the same M1 test and by the M3 CSP check; (b) rate limits blocking legitimate batch entry — limits set generously and documented; (c) deploy credentials over-scoped; (d) staging diverging from production — §10.5 makes divergence a defect. |
| **Acceptance criteria** | (1) Staging returns HSTS (short `max-age`), `nosniff`, `frame-ancestors 'none'`, a referrer policy, a permissions policy and a strict CSP on every informational route, and no framework version banner (M5). (2) `/procedures/<slug>` POST responses and `/procedures/<slug>/document.json` both return `Cache-Control: no-store` and `X-Robots-Tag: noindex`, while `GET /procedures/<slug>` stays cacheable and indexable — asserted per `(method, URL)` pair, and asserted again on the `400`, `409`, `413`, `429` and `500` responses produced inside those pairs, so the policy is proved to hold for every matched response and not only for successes (M1, confirmed M5). The same test asserts the matched key and the unmatched condition: a `GET` and an automatic `HEAD` return identical headers, an automatic `OPTIONS` carries `Cache-Control: no-store` and `X-Robots-Tag: noindex` from the endpoint's own `OPTIONS` entry rather than the `GET` one, the registry introduced in Phase 1 having its `OPTIONS` entries checked structurally as Phase 1 criterion 12 requires, a `POST` carries its own, and every response produced with `request.endpoint` `None` — an unmatched `404`, a `405`, and a synthetic pre-dispatch response — carries `no-store` and `X-Robots-Tag: noindex`, with the `405`'s `Allow` set re-derived from the URL map rather than from `request.endpoint` (M1). (3) `/livez` returns 200 without touching the engine; `/readyz` returns 200 with a healthy registry and 503 with a deliberately removed registry file, and the fixture calculation it runs produces a document identical to the CLI's (M1 + M5). (4) 400, 405, 413, 429 and 500 each render a styled page containing a request id and no traceback; a 2 000-row POST returns the documented row-cap message, not 500 (M1). (5) An HTML POST without `Sec-Fetch-Site` or `Origin` is rejected; with a same-origin value it succeeds (M1). (6) The N+1th request from one client in the configured window returns 429 with `Retry-After` (M1). (7) A sentinel string submitted as an engineering value appears in no log line (M2). (8) The image builds from the lock file, starts as non-root, and the deploy job uses scoped permissions (M6 review of the workflow diff). (9) Rollback to the previous image digest is exercised once and recorded in the runbook (M5). (10) G-CI, G-COV, G-OSG green. |
| **Out of scope** | Autoscaling, multi-region, a database, a queue, a WAF rule set beyond rate limiting, SSO, a status page, HSTS steps 3–4. |

### Phase 3 — Public information architecture (content)

| | |
| --- | --- |
| **Objective** | Publish the pages described in §8, with procedure and verification content generated from the registry so it cannot drift. By this phase the route contract is frozen in Phase 0 — frozen only once the M6 review is recorded, which it is not today — and the routes it schedules for Phase 1 exist as shells. |
| **Required repository changes** | Templates for catalogue, method section, verification panel, document contract page; a view layer over `contract_for()` producing page models (no numbers typed into templates), including the **existing** `edition_status`, `edition_status_source` and `notes` fields — no registry schema change; `/verification` and `/verification/<slug>` rendered from the registry plus the web-layer slug mapping of §8.2, never by deriving a filename from `procedure_id`; `robots.txt` and `sitemap.xml` served from explicit root routes (§8.2.1) with the contents §8.2.3 specifies — the sitemap at the D-2 origin, the robots file disallowing nothing; a worked example on `/` rendered from an existing verified fixture chosen in this phase — no new fixture and no invented numerical example; unique `<title>` and meta description per page; a link-check script wired into CI; claims-register update. |
| **Dependencies** | Phase 0 (claims register, ADR stubs), Phase 1 (accessible page skeletons, M2/M3 capability), Phase 2 (headers and cache policy already enforced centrally so new routes inherit them). |
| **Priority / complexity** | P0 for the procedure/catalogue/verification/legal subset; P1 for `/documents` depth / Medium |
| **Risks** | (a) Generated pages describing standards status could read as a standards relationship — mitigated by rendering the registry's own `notes` and `edition_status` verbatim and by the claims register; (b) editorial drift into clause reproduction — mitigated by M6 review against standing rule 4. |
| **Acceptance criteria** | (1) Every string that describes the method, limits, assumptions, citations or standards status on a procedure page is rendered from the contract or the registry — asserted by a test that mutates a contract and a registry value in a fixture app and observes the page change (M1). (2) The catalogue count equals the number of registered procedures (M1). (3) `sitemap.xml` is a hand-written static file served by an explicit root route, valid XML, carrying the absolute D-2 origin and listing only eligible public informational canonical URLs: the reserved `/accessibility` (while it returns 404), every `noindex` route, the legacy redirects, `/static/*` and `/favicon.ico` are absent; `robots.txt` names the sitemap at the same origin and disallows nothing, so the `noindex` headers stay observable (M1, M6). (4) No page contains standard clause text or reproduced tables — checked by a review against the specifications and by the banned-pattern test (M6 + M2). (5) Every internal link resolves (M2 link check). (6) Each page has a unique title and a meta description (M2). (7) Every page is reachable and complete without JavaScript (M3). (8) New routes inherit the header and cache policy without duplicating configuration (M1): the header set comes from the central rule, and each new route's `OPTIONS` entry is registered explicitly in the endpoint-policy registry (§8.2) — a shared constant may supply its two values, but the entry is not resolved at request time from another entry. (9) For every procedure, the verification facts shown on `/procedures/<slug>`, on `/verification/<slug>` and in the result document agree, asserted from the registry rather than from hand-written text (M1). (10) G-CI, G-COV, G-OSG green. |
| **Out of scope** | A blog, newsletter, customer stories, pricing pages, internationalisation, dynamically generated sitemaps. |

### Phase 4 — Machine interface, input contract and schema governance

| | |
| --- | --- |
| **Objective** | Offer the same calculation over a versioned JSON interface with a published, strict input contract and error model, so integration does not depend on scraping HTML and cannot silently mis-key inputs. |
| **Required repository changes** | **Input contract work in `core/`**: an input `schema_version` field and a strict unknown-field policy shared by CLI, web and API (a single validation module so parity is structural); structured diagnostics for `INPUT_UNKNOWN_FIELD` and `INPUT_UNSUPPORTED_SCHEMA_VERSION`; `docs/specifications/` gains the input contract and the compatibility policy; `schema_version` handling documented for output as well; `POST /api/v1/calc/<slug>`, `GET /api/v1/procedures`, `GET /api/v1/schema/<slug>` — the catalogue and schema responses `public, max-age=300` with `X-Robots-Tag: noindex`, the calculation response `no-store` and `noindex`, per §8.2.3; a **hand-written, version-controlled** OpenAPI document plus contract tests that fail if implementation and document diverge; CORS denied by default; per-endpoint limits shared with Phase 2's limiter; API error responses use **422** for semantic validation and the documented error shape; snapshot fixtures extended to cover rejections. |
| **Dependencies** | Phase 2 (limiter, headers, cache policy), Phase 3 (document contract page), ADR 0008 written before the endpoint lands. Q5 decides whether the API is public at launch. |
| **Priority / complexity** | P1 / Medium |
| **Risks** | (a) Tightening input validation is an **engine-layer change** that can alter accepted documents — mitigated by G-OSG (all 22 fixtures must be unchanged), by keeping unknown-key rejection behind the documented policy, and by a `CHANGELOG.md` entry; (b) freezing a schema prematurely — mitigated by an additive-within-major policy in ADR 0008; (c) becoming an unattended scraping target — mitigated by the limiter and a fair-use note. |
| **ADRs** | **ADR 0008 — API compatibility, input schema versioning and unknown-field policy**. |
| **Acceptance criteria** | (1) An input document containing an unknown field is rejected with a structured diagnostic naming the field, and the **same** behaviour is observed through the CLI, the HTML form path and the API (M1, three-way test). (2) An input document declaring an unsupported `schema_version` is rejected with a specific diagnostic; the supported version is accepted; a document declaring no version follows the documented default and says so (M1). (3) Rejected inputs produce the documented error shape with diagnostics in all three surfaces; no bare 400 or bare 422 without a body (M1). (4) Diagnostic codes are identical across surfaces for the same input (M1). (5) For every accepted fixture, the API response bytes equal the CLI's output bytes — asserted because both must traverse the same serialiser, and the test fails if the API ever formats independently (M1). (6) Responses from an unlisted origin carry no CORS headers; `OPTIONS` behaviour is documented (M1). (7) The N+1th API request returns 429 with the documented shape (M1). (8) The OpenAPI document validates and matches the implementation under contract tests; adding a procedure needs no hand edit to the API layer (M1). (9) Each API route returns the cache and indexing headers its `(method, URL)` pair requires in §8.2.1 (M1). (10) G-CI, G-COV, G-OSG green. |
| **Out of scope** | Batch endpoints, webhooks, authentication, per-key quotas, SDK publication, GraphQL. |

### Phase 5 — Verification depth, edition currency and procedure admission

| | |
| --- | --- |
| **Objective** | Make the public verification surface as strong as it can honestly be, and formalise how any future procedure is admitted. |
| **Required repository changes** | Edition-currency verification for `D2216-19` and `D854-23` with a recorded source (registry fields updated in place — no new fields); academic reference fields completed or explicitly kept `pending_fields`; per-procedure public method pages expanded with the specification's scope paragraphs and an explicit, specific "not implemented" list; a documented admission page mirroring `CONTRIBUTING.md`; verification page rendering the blockers and prerequisites; `CHANGELOG.md` entry for any registry change. |
| **Dependencies** | Phase 3 (pages exist), Phase 4 optional, publisher access for the edition check. Reviewer availability (`D3`) is unchanged unless a reviewer appears. |
| **Priority / complexity** | P1 / High |
| **Risks** | (a) Edition verification may be impossible without publisher access — the status then stays `not_verified` and the page says so; (b) a future procedure could arrive with weaker evidence — mitigated by the existing meta-tests that refuse incomplete contracts. |
| **Acceptance criteria** | (1) Every cited standard carries an `edition_status` with a recorded source, or an explicit `not_verified` with the reason and the date of the attempt (M2 over the registry; M6 review). (2) No registered procedure lacks a verification document referenced from its contract (M1). (3) Each public method page's "not implemented" list is specific and non-empty, listing at least the procedural elements the registry `notes` already enumerate (M6). (4) The verification index matches the registry exactly (M1). (5) The existing meta-invariants pass unchanged (M1). (6) G-CI, G-COV, G-OSG green. |
| **Out of scope** | New procedures (they follow the admission page in their own change), any procedure requiring clause text that may not be reproduced. |

### Phase 6 — Calculation record: 6a print CSS, 6b server-side PDF

| | |
| --- | --- |
| **Objective** | Produce a review artefact of one calculation, in two separately justified stages. |
| **Required repository changes — 6a (print CSS)** | Print template and `@page` stylesheet: AX5, 12 mm margins, page-margin footer carrying engine, procedure and schema versions, the SHA-256 of the canonical document and `counter(page)`/`counter(pages)`; a print action on the result page; monochrome-safe rules; documentation of what the record does and does not assert. |
| **Required repository changes — 6b (server PDF, only if justified)** | A `pdf` extra pinning the renderer version; **pinned font files** installed in the image, with font discovery specified (no reliance on host fonts); metadata normalisation (creation/modification dates, producer, document `/ID`); an explicit decision between **byte-identical** and **content-hash-identical** acceptance in ADR 0009; render timeout and document-size limit; rendering from the output document only (no recomputation, no reformatting of numbers beyond the display layer); verification that runs **inside the deployment image**. |
| **Dependencies** | Phase 5 (edition status must be visible before a formal-looking record is produced), Phase 3 (method pages), Phase 2 (headers, limits, so a CPU-heavy endpoint is not exposed unlimited). Q6 answers whether 6b is needed at all. If Q6 says the print-CSS record suffices, 6b does not happen. |
| **Priority / complexity** | 6a P1 / Medium; 6b P2 / High |
| **ADRs** | **ADR 0009 — PDF generation pipeline and determinism** (before any 6b code). |
| **Risks** | (a) A PDF that looks more official than the result is — mitigated by the same withheld-finality block, a sentence naming the operator rather than a laboratory, and the version footer; (b) determinism failure across hosts — mitigated by pinned fonts, pinned renderer, metadata normalisation and image-level verification; (c) CPU/memory pressure inside sync workers — mitigated by timeouts, size caps and the single-process deployment shape; (d) scope creep into report building — refused in §7.3. |
| **Acceptance criteria** | **6a:** (1) The print stylesheet declares `@page` size/margins and a page-margin footer; a test asserts the presence and content of the version/hash footer (M2). (2) Browser print emulation in the M3 job produces a PDF whose text layer contains the engine version, procedure version, schema version and the document hash (M3). (3) No print artefact states or implies review, laboratory involvement or a standards relationship (M6). **6b (if built):** (4) Two renders of the same document in the same image produce either identical bytes or identical normalised content hashes, as ADR 0009 specifies, with metadata and `/ID` handled explicitly (M1 inside the image). (5) The PDF module imports no procedure and no serialiser that recomputes values, asserted by a layering test (M2). (6) Rendering aborts at the configured timeout and size cap with a documented error, not a hung worker (M1). (7) The PDF's displayed values equal the engine's reported values for every field it prints, asserted against the output document (M1). (8) G-CI, G-COV, G-OSG green. |
| **Out of scope** | Editing a PDF, merging calculations into a report, digital signatures, letterhead customisation, DOCX output, bulk export. |

### Phase 7 — Accounts, persistence and commercial features (decision-gated)

| | |
| --- | --- |
| **Objective** | Hold a decision, not a plan: build stateful features only if research shows they are the binding constraint. |
| **Required repository changes** | None until the decision. If taken: a new ADR, a data-protection impact assessment, a database with retention and deletion policy, authentication with session security, export-and-delete, an updated privacy notice, and CSRF via Flask-WTF with the cookie and consent consequences that follow. |
| **Dependencies** | Q1/Q2/Q5 results; a legal basis; an operator able to answer data-subject requests. |
| **Priority / complexity** | P2 / High |
| **Risks** | This is the phase where the product's central property — nothing is stored, so nothing can leak — would be traded away. |
| **Acceptance criteria** | If built: documented retention with a stated period (M6 review); deletion of a user's data proved by a test that creates, deletes and then asserts absence (M1); no result data in logs or URLs, proved by the log-sentinel test and a URL-pattern assertion (M2); the accessibility, determinism and output-stability gates still enforced by CI (M1, G-OSG). If not built (the expected outcome): the decision and its trigger conditions are recorded as an ADR (M6). |
| **Out of scope** | Teams, sharing, billing, SSO, mobile applications, on-premise distribution. |

### 11.9 Sequencing

```
Phase 0 ──▶ Phase 1 ──▶ Phase 2 ──▶ Phase 3 ──▶ Phase 4 ──▶ Phase 5 ──▶ 6a ──▶ 6b (if justified)
   │            │            │            │
   │            │            └────────────┴──▶ Phase 4 may start once 2 and 3 land
   │            └──▶ Phase 3 needs 1 (page skeletons, M2/M3 capability)
   └──▶ Phase 1 needs 0 accepted (criteria 1-5, D-1 content approved and recorded), ADR 0006 accepted
        (registry shape), ADR 0007 drafted

Phase 7: gated on evidence, may never run.
```

### 11.10 Dependency map

| Phase | Requires before it opens | ADR | Test infrastructure required | CI capability required | Environment required |
| --- | --- | --- | --- | --- | --- |
| 0 | **Preconditions** D-1, D-2, D-4, D-7 — known before the phase opens, answered and recorded as resolved in the decision record §3 before the criterion that consumes each one can be met; D-11 feeds ADR 0007, drafted by Phase 1 | stubs 0006–0009 | existing suite | existing | none |
| 1 | **Phase 0 accepted against criteria 1–5** — not the route freeze alone — with the D-1 content approved and recorded in `legal-content-approval.md` and an implementation authorisation recorded; D-5, D-6; ADR 0006 accepted for the registry shape; ADR 0007 drafted | **0006** (registry shape), **0007** | snapshot harness, contrast test, a11y structural test, Playwright suite, a structural policy-registry test, and a route/header inventory test covering matched and unmatched responses | browser job | none |
| 2 | Phase 1 (SVG attributes, browser job, the endpoint-policy registry); D-3, D-8, D-10; ADR 0006 accepted for its deployment-topology part | **0006** | header/status tests, log-sentinel test, readiness test | container build, dependency audit, scoped deploy job | **staging** |
| 3 | Phases 0–2 | — | link check, contract-driven page tests | link-check step | staging for verification |
| 4 | Phases 2–3; D-9 (public API or not); ADR 0008 drafted | **0008** | three-way parity tests, contract tests for OpenAPI | existing + container | staging |
| 5 | Phase 3; publisher access (U-10) | — | registry assertions | existing | none |
| 6a | Phases 2–3, 5 | — | print assertions | browser print step | staging |
| 6b | Q6 justifies it; 6a shipped; ADR 0009 drafted | **0009** | in-image determinism test | image-level test job | staging + image |
| 7 | Research evidence + legal basis | new ADR | retention/deletion tests | existing | staging |

---

## 12. Launch blockers versus post-launch work

### 12.1 Blockers (the service must not be public before all are true)

| # | Blocker | Phase | Why it cannot wait |
| --- | --- | --- | --- |
| B1 | Public claims true: README, footer and every page consistent with a public service | 0 | The repository currently says the opposite `[V]` |
| B2 | Disclaimer, terms, privacy and operator identification reachable from every page — **content prepared, reviewed and approved in Phase 0; pages implemented and merged in Phase 1** | 0 (content) + 1 (pages) | Legal exposure and user trust |
| B3 | Contrast (text **and** non-text), target size, focus visibility, error summary, table semantics, 320 px reflow, no-shrink-to-fit | 1 | Users who cannot read the caveats cannot use the product safely |
| B4 | Decimal-comma entry decided and tested | 1 | Silent rejection of a valid entry is a wrong-input risk in the target market |
| B5 | Post-submit focus, error-summary focus, sticky-header offset | 1 | Otherwise the result is unreachable for keyboard and screen-reader users |
| B6 | Real WSGI server, TLS, strict CSP with SVG attributes in place, security headers, CSRF counter-measure, rate limit, row cap | 2 | The framework's own guidance forbids the alternative `[E]`; the chart breaks without the SVG fix |
| B7 | `Cache-Control: no-store` and `X-Robots-Tag: noindex` on **all** calculation responses | 2 | Engineering data on shared machines; the HTML result currently sets neither `[V]` |
| B8 | Consistent error pages for 400/405/413/429/500 with request ids and no tracebacks | 2 | A stranger's first error must not be a framework page |
| B9 | Liveness and readiness endpoints with defined failure behaviour | 2 | A false-green health check hides a broken image |
| B10 | Log content policy enforced (no bodies, truncated addresses, retention) | 2 | Logs are the only place user data could persist |
| B11 | Staging verified, deploy scoped, rollback rehearsed | 2 | An undiagnosable public failure is worse than an unavailable one |
| B12 | Withheld finality and verification state rendered on every result | 1 + 3 | The engine's central honesty claim must not be a footnote |
| B13 | Standard edition status visible wherever a standard is cited | 3 | Two of three are `not_verified` `[V]` |
| B14 | Snapshot harness green, with all 22 fixtures unchanged | 1 onward | Otherwise a presentation change can alter documents unnoticed |

### 12.2 Post-launch, in order

| # | Item | Phase | Trigger to start |
| --- | --- | --- | --- |
| 1 | `/documents` contract page depth and the machine interface | 3–4 | After the API's first external user |
| 2 | Print record (6a), then server-side PDF (6b) | 6 | A reviewer asks for a file, then Q6 confirms the format matters |
| 3 | Verification and method page depth; edition verification | 5 | Immediately if publisher access exists; otherwise continuously blocked and stated |
| 4 | New procedures | 5 | Only with a full evidence set, one at a time |
| 5 | Error tracking, status page | 2 → post | First incident |
| 6 | Field performance measurement | post | Any traffic; cookie-free |
| 7 | Accessibility statement with a dated audit, published at the reserved `/accessibility` route (§8.2.5) | post | After the Phase 1 M4 pass plus an external audit, and only once D-7 is approved |
| 8 | HSTS steps 3–4 | post | §10.6 preconditions |
| 9 | Accounts, history, commercial tiers | 7 | Research evidence, not ambition |

### 12.3 Deliberately never

Automatic interpretation of results, client-side calculation of any kind, storage of submitted data by
default, shareable or signed result URLs, model-generated method text, and any wording that implies a
laboratory, a body that issues laboratory recognition, or a standards publisher has endorsed the
service. `[R]`

---
## 13. Phase G — risk register and decisions

### 13.1 Risk register

Likelihood and impact are judged for the public launch, not for the repository today. "Decision"
records what this document does, not what has been done.

| ID | Risk | Likelihood | Impact | Mitigation | Decision |
| --- | --- | --- | --- | --- | --- |
| R1 | A correct result is read as an authoritative, reviewable, standards-sanctioned answer | High | High | Withheld-finality block on every result and export; state ledger; wording that names the operator rather than a laboratory; no counter or logo wall implying adoption | Publish only with the withheld state as a first-class element; softening it is a defect |
| R2 | No independent reviewer (`D3`) and two `not_verified` editions (`D5`) | High | Medium | Publish the state rather than resolve it by assertion; edition checking as a named task; prerequisites remain unmet and named | Launch with the blockers visible; never convert policy into evidence |
| R3 | Accessibility defects exclude users and create legal exposure | Medium | Medium | Phase 1 automated tests plus M4; dated statement listing known gaps | Blocking; no launch without Phase 1 |
| R4 | Users misread the PSD band as a curve, or the interval as a tolerance | Medium | High | Band drawn as an interval with width stated; labels say "upper/lower bound"; worked example chosen to show a wide band; glossary | Keep the band; add a "how to read this chart" block in Phase 3 |
| R5 | Decimal-comma entry lost or misinterpreted in the German-speaking market | High | Medium | Decide D-5; if `type="number"` sanitises comma entries to empty (HTML Standard), the field arrives blank and the engine reports a missing input — so the fix is a text input with `inputmode="decimal"` and explicit parsing, or documented guidance | Decide and test in Phase 1 (AX9) |
| R6 | Abuse: scripted bulk use, or a very large sieve table, degrading the service | Medium | Medium | Edge limit, per-process backstop, row cap, 1 MiB body cap `[V]` | Generous but present limits; measure before tightening |
| R7 | Scope creep into analysis or design procedures | Medium | High | §7.3 refusals; admission page; meta-tests refusing incomplete contracts | Decline; new procedures only through Phase 5 |
| R8 | Silent numerical drift during presentation work | Low | High | Snapshot harness (Phase 1), G-OSG, `procedure_version` in every result | Any presentation change that alters a document is out of scope by definition |
| R9 | Copyright: a method page reproduces standard text, tables or worked examples | Medium | High | Standing rule 4 `[V]`, corroborated by the publisher's licence `[E]`; editorial review per page; no clause numbers quoted as implemented | Blocking for any page citing a standard |
| R10 | Vulnerability in a dependency, or framework version lag | Medium | Medium | Lock file, automated dependency updates, CI audit, container rebuild cadence | Phase 2 |
| R11 | Personal data creeps into logs or URLs by a later feature | Medium | Medium | §10.7 policy, sentinel test, no persistence, no identifiers in URLs | Phase 7 starts with a data-protection assessment |
| R12 | PDF output is not reproducible | Medium | Medium | Pin renderer and fonts, normalise metadata, choose content-hash or byte acceptance in ADR 0009, verify inside the image | Phase 6b criterion; 6b is optional |
| R13 | Single-operator bus factor | Medium | High | Container, runbook, rehearsed rollback, documented secret handling (or its absence) | Phase 2 |
| R14 | Marketing drift after launch ("used by", "validated", "trusted") | Medium | High | Claims register (Phase 0) and review of every copy change; G-DOC | Reject at review, not after publication |
| R15 | **A strict CSP silently breaks the chart** because of the inline `<style>` block `[V]` | High if unaddressed | Medium | Presentation attributes land in Phase 1, before the CSP in Phase 2; M2 asserts no `<style>`/`style=`; M3 asserts zero console violations | Never `style-src 'unsafe-inline'` |
| R16 | **Unknown input keys are silently ignored**, so a client typo yields a plausible but unintended calculation | Medium | High | Phase 4 input contract: `schema_version` + structured rejection, shared by CLI/web/API | Phase 4 release blocker |
| R17 | **Result pages cached or indexed**, exposing engineering data on shared machines | Medium | Medium | Central policy keyed on `(endpoint, policy_method)`: `no-store` + `noindex` on every response governed by a `POST` entry, on **every** endpoint's `OPTIONS` entry whatever its route class, and on every unmatched response, error responses included; M1/M5 assertions enumerate pairs, check the registry's `OPTIONS` entries structurally, and cover the fallback | Launch blocker B7 |
| R18 | Browser test suite is slow, flaky or treated as the only accessibility evidence | Medium | Medium | Small viewport matrix, one default browser plus a single Firefox job, two retries, traces on failure; M4 required in the same phase; screenshots never accepted as accessibility proof | Accept the cost; do not weaken |
| R19 | Rate limiting gives false assurance across workers or after restarts | Medium | Low | Single `gthread` process at launch, documented limitations, edge limit as the real control | §10.4; no shared store |
| R20 | An error path leaks internals (traceback, framework banner, config) | Low | High | Handlers for 400/405/413/429/500 with request ids; M1 asserts no traceback text; M5 asserts no version banner | Phase 2 |
| R21 | The roadmap's own acceptance criteria drift back into unverifiable claims | Medium | Medium | Every criterion names M1–M7; G-DOC requires the roadmap and claims register to change with behaviour; Appendix A records corrections | Review this document at each phase gate |
| R22 | Time or randomness enters `src/` through a status or diagnostic feature and breaks the determinism gate | Low | High | No clock use in `src/`; `/status` takes deployment metadata from the environment; M1 runs `tests/meta/test_meta.py` unchanged | §8.2 |

### 13.2 Pre-implementation decisions

These must be settled before the dependent phase starts. None is a matter of taste.

| ID | Decision | Why it blocks | Feeds |
| --- | --- | --- | --- |
| D-1 | Who operates the service, in which legal form and jurisdiction; who supplies the required identification and legal pages | Determines legal text, contact route and liability position | Phase 0 |
| D-2 | Domain and public name | Determines canonical URLs, TLS, email, and whether project and service share a name | Phase 0 |
| D-3 | Hosting platform and region, and who holds the account | Determines deploy job, region for data-protection analysis, rollback mechanism | Phase 2 |
| D-4 | The public claims register: which sentences about capability may appear, and the exact wording for withheld finality | Every page writes copy; without it the first marketing sentence breaks the project's rule | Phase 0, 3 |
| D-5 | Decimal separator policy: accept point only with guidance, or switch the field to a text input that accepts comma with an explicit normalisation and grouping-separator rule | Changes the form contract, the parser and the error text; a wrong choice loses or misreads inputs | Phase 1 |
| D-6 | Error model and focus management (summary with links, `aria-describedby`, title prefix, focus targets) | Determines the form state object and every form template | Phase 1 (ADR 0007) |
| D-7 | Accessibility target and the wording of the public statement (WCAG 2.2 AA as engineering target, known gaps listed) | Determines what may be said and prevents an unearned statement | Phase 0, 1 |
| D-8 | Monitoring owner, alert channel and acceptable unavailability | Determines whether a status page, a rota or a mailbox is right | Phase 2 |
| D-9 | Whether the JSON API is public at launch, and its limits | Determines whether Phase 4 is on the critical path | Phase 2, 4 |
| D-10 | Rate-limit model: edge limit plus per-process backstop, single `gthread` process | Determines deployment shape, limiter code and the honesty of the published limits | Phase 2 |
| D-11 | HTTP status semantics: 200 for re-rendered invalid HTML forms, 422 for API semantic failures, 400 only for malformed requests | Governs every route, test, monitor and the future API contract | Phase 1 (ADR 0007), Phase 2, 4 |
| D-12 | CSP strategy, including the SVG styling approach (presentation attributes, no `unsafe-inline`) | Governs the chart implementation and the header set | Phase 1, 2 |
| D-13 | Input unknown-field policy (reject with a diagnostic) and `schema_version` default behaviour | Governs the input contract, all three surfaces and the compatibility promise | Phase 4 (ADR 0008) |

### 13.3 Deferrable decisions

| ID | Decision | Default if deferred | Trigger to revisit |
| --- | --- | --- | --- |
| E-1 | Persistence of calculations / history | None (stateless) | Research Q1 plus repeated requests |
| E-2 | Accounts and identity | None | A feature that cannot exist without identity |
| E-3 | Commercial model | Free public service, no payments | D-1 settled and a cost baseline exists |
| E-4 | Internationalisation (German interface) | English only, stated | Traffic evidence, or Q3 finding a language barrier |
| E-5 | Dark theme | Not offered | After Phase 1, with a second contrast pass |
| E-6 | Self-hosted container distribution | Not offered | Integrator demand and a support model |
| E-7 | Field performance measurement / RUM | None (cookie-free aggregate only if ever) | Traffic sufficient for p75 to be meaningful `[E]` |
| E-8 | Additional procedures (Atterberg limits per `D2`) | Three procedures | Reviewer availability and edition access, per the Phase 5 gates |
| E-9 | Server-side PDF (Phase 6b) | Print-CSS record only | Q6 shows the file format matters |
| E-10 | OpenAPI generation from code | Hand-written specification with contract tests | The API surface outgrows manual maintenance |

### 13.4 Rejected options, with reasons

| Option | Why rejected |
| --- | --- |
| Rewrite the interface as a single-page application | Adds a build chain, client state and a JavaScript requirement; the calculation stays server-side regardless; the layering already delivers the property a rewrite would be for. `[R]` |
| Introduce a database and accounts before launch | No requirement; converts a stateless service into one with retention policy, deletion duties and a breach surface. `[R]` |
| Use the Flask development server behind a TLS proxy | Excluded by the framework's own deployment guidance `[E]`. |
| Add a language model to help fill the form | Breaks determinism and reproducibility; prohibited by §4. |
| Publish worked examples taken from a standard | Excluded by the publisher's licence `[E]` and standing rule 4 `[V]`. |
| Store results in the URL so they can be shared | Puts engineering data into logs, bookmarks, referrers and chat previews; would require signing, expiry and revocation (§8.6). |
| Add `style-src 'unsafe-inline'` to keep the chart's `<style>` block | Weakens the policy for the whole site to accommodate one generated artefact (§5.4). |
| Introduce Redis for exact rate limits across processes | A new service, failure mode and cost with no measured requirement (§10.4). |
| Promise byte-identical PDFs before fonts and metadata are controlled | An unmet determinism claim is worse than a bounded one (§11 Phase 6b). |
| Adopt a third-party component library or CSS framework | Imports a marketing-site visual language, adds weight for a handful of components, and makes print styling someone else's problem. `[R]` |
| Show a single interpolated PSD curve for familiarity | The engine produces no curve; displaying one would contradict `D7` `[V]`. |
| New `edition_status` fields in the standards registry | The fields already exist `[V]`; the missing work is rendering them (§3.7 D5). |

### 13.5 Conditions that would reopen the framework decision

The decision to retain Flask is recorded, not permanent. It would be reconsidered on evidence of:

| Condition | Why it would matter | How it would be measured |
| --- | --- | --- |
| A genuine hard offline-first requirement (calculation without a network, in the browser) | Server-side rendering and a pure Python engine are the current architecture's foundation | A user requirement that cannot be met by the CLI or a desktop wrapper |
| Sustained calculation runtimes above an explicitly justified threshold (proposed: p95 > 2 s per request) | Sync workers, timeouts and the PDF path all become harder | Server-side timing instrumentation, not a lab tool |
| Large binary or file-processing requirements (e.g. scanned worksheets, CAD exchange) that materially change the deployment model | Changes hosting, storage and the “no data retained” position | A specified requirement plus Q4 evidence |
| Real-time multi-user editing or collaboration | Requires state, identity and conflict handling | Q1 evidence that collaboration is the binding constraint |

None of these is a current requirement, and none should be presented as one. `[R]`

---

## 14. Sources, assumptions, and what this document does not establish

### 14.1 External sources consulted

Read during preparation or revision 2, as noted. "Supports" states the specific claim used, not
everything the page says. Vendor pages are marketing material, not capability audits.

| Source | URL | Supports | Read |
| --- | --- | --- | --- |
| W3C WAI — What's New in WCAG 2.2 | `https://www.w3.org/WAI/standards-guidelines/wcag/new-in-22/` | 2.2 is a Recommendation (5 Oct 2023); nine additional criteria; **4.1.1 Parsing removed**; text of 2.4.11 (AA) | Rev 2 |
| W3C WAI — Understanding 2.5.8 Target Size (Minimum) | `https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html` | 24 × 24 CSS px and its five exceptions; both dimensions count | Rev 1 |
| W3C WAI — Understanding 1.4.3 Contrast (Minimum) | `https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html` | 4.5:1 / 3:1; large text thresholds; ratios compared unrounded | Rev 1 |
| W3C WAI — Understanding 1.4.11 Non-text Contrast | `https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html` | 3:1 for components, states and meaningful graphics; inactive components exempt | Rev 2 |
| W3C WAI — Understanding 1.4.10 Reflow | `https://www.w3.org/WAI/WCAG22/Understanding/reflow.html` | 320 CSS px equivalent; two-dimensional-layout exception wording | Rev 2 (2.2 URL) |
| W3C WAI — WCAG 2.2 Quick Reference | `https://www.w3.org/WAI/WCAG22/quickref/` | Existence and level of the criteria cited; technique vocabulary | Rev 1 |
| web.dev — Web Vitals | `https://web.dev/articles/vitals` | LCP ≤ 2.5 s, INP ≤ 200 ms, CLS ≤ 0.1 at p75; field vs lab | Rev 1 |
| web.dev — CWV thresholds | `https://web.dev/articles/defining-core-web-vitals-thresholds` | Good/poor bands and percentile basis | Rev 1 |
| Flask — Deploying to Production | `https://flask.palletsprojects.com/en/stable/deploying/` | Development server must not serve production; WSGI server plus proxy; `ProxyFix` | Rev 1 |
| Flask — Development Server | `https://flask.palletsprojects.com/en/stable/server/` | The development-server warning and its scope | Rev 1 |
| OWASP Secure Headers — Response Headers | `https://secure-headers-project.owasp.org/response-headers/` | HSTS value and its lockout warning; `nosniff`; `frame-ancestors` superseding `X-Frame-Options` | Rev 1 |
| OWASP Cheat Sheet — HTTP Headers | `https://cheatsheetseries.owasp.org/cheatsheets/HTTP_Headers_Cheat_Sheet.html` | A concrete recommended header set including a `default-src 'self'` CSP | Rev 1 |
| OWASP Cheat Sheet — CSRF Prevention | `https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html` | Verify origin with standard headers / Fetch Metadata; double-submit for stateless; token pattern for stateful | Rev 2 |
| Flask-WTF — Developer Interface | `https://flask-wtf.readthedocs.io/en/latest/api/` | Session-backed CSRF token; `CSRFProtect`; `SECRET_KEY` requirement | Rev 1 |
| GOV.UK Design System — Error summary | `https://design-system.service.gov.uk/components/error-summary/` | Summary at top, focus move, "Error:" title prefix, links to fields, shown for a single error | Rev 1 |
| WeasyPrint — Features (stable) | `https://doc.courtbouillon.org/weasyprint/stable/features.html` | CSS Paged Media support: `@page`, margin boxes, page counters, running elements; SVG as vectors. Version must be pinned at implementation | Rev 2 (stable, v70 line at the time of reading) |
| HTML Standard — `input` number state | `https://html.spec.whatwg.org/multipage/input.html#number-state-(type=number)` | Value sanitisation: a value that is not a valid floating-point number becomes the empty string | Rev 2 |
| Google Search Central — What is a sitemap | `https://developers.google.com/search/docs/crawling-indexing/sitemaps/overview` | A sitemap may be unnecessary for a small, well-linked site; supports the static-sitemap decision | Rev 2 |
| Google Search Central — robots.txt | `https://developers.google.com/search/docs/crawling-indexing/robots/create-robots-txt` | robots.txt location and rule semantics | Rev 2 |
| ASTM — License Agreement | `https://www.astm.org/astm-license-agreement` | Standards are licensed, access-controlled, not reproducible or redistributable | Rev 1 |
| Calcs.com (served from `clearcalcs.com` when read) | `https://calcs.com/` | Positioning: 228 calculators, trial, account-gated app, reviewable calculations, printout export, vendor API | Rev 1 |
| CalcTree | `https://www.calctree.com/` | Positioning: model-assisted checking against templates, template library, collaboration, free sign-up | Rev 1 |
| Rocscience — Software catalogue | `https://www.rocscience.com/software` | Suite breadth; web-based borehole data product alongside desktop analysis | Rev 1 |
| Bentley — product listing | `https://www.bentley.com/en/` | PLAXIS 3D listed "Starting at USD 11,675.00" on the date read | Rev 1 |
| Bentley (Virtuosity) — gINT | `https://en.virtuosity.com/software/gint` | gINT being replaced by OpenGround, expiring-support phase; lab-test reporting; 13 lab tests | Rev 1 |

Removed in revision 2: a third-party price roundup for GeoStudio/OpenGround. It was secondary, carried
no date-stamped verification, and no decision depended on it.

### 14.2 Repository sources

`pyproject.toml` (including `[tool.coverage]`); `.github/workflows/ci.yml`; `README.md`;
`CONTRIBUTING.md`; `DISCLAIMER.md`; `src/stratalab/{cli.py,serialization.py}`;
`src/stratalab/core/{contract,conformance}.py` and `core/references/data/standards.toml`;
`src/stratalab/procedures/*`; `src/stratalab/web/{app,forms,chart,engine}.py`;
`src/stratalab/web/templates/*.html`; `src/stratalab/web/static/{app.css,app.js}`;
`tests/meta/test_meta.py`; `tests/unit/{test_serialization,test_cli}.py`; `tests/benchmark/*`;
`tests/web/*`; `tests/fixtures/*` (22 files); `docs/adr/0001-0005`; `docs/standards/decisions.md`;
`docs/specifications/particle_size_distribution.md`; `docs/verification/*.md`.

### 14.3 Assumptions register

| ID | Assumption | Impact if wrong | Owner / method that settles it |
| --- | --- | --- | --- |
| U-1 | The operator will be a commercial or semi-commercial entity reachable from Germany | Legal page content, hosting region and liability wording change | D-1 + qualified adviser |
| U-2 | A German provider identification duty and GDPR obligations apply to the deployment | Missing legal pages at launch | Legal review (D-1) |
| U-3 | European Accessibility Act scope does not cover a B2B calculation tool | Accessibility effort could be legally mandatory rather than chosen | Legal review (D-7) |
| U-4 | `input type="number"` behaviour for comma entries differs by browser in ways that matter | The failure mode could be "field silently cleared" rather than "rejected with a message" | Q3 + M3 scripted entry task; HTML Standard covers the sanitisation requirement |
| U-5 | The 760 → 360 px downscale makes tick labels illegible in practice, not only arithmetically | Part of the chart rework could be unnecessary | M3 at 360 px in Phase 1 |
| U-6 | One `gthread` process with N threads carries the expected traffic | Would require more processes, and the limiter becomes a backstop | M7 after launch; revisit with measurements |
| U-7 | WeasyPrint output is reproducible for a pinned version, pinned fonts and normalised metadata | Phase 6b's acceptance criterion fails | Prototype inside the deployment image in Phase 6b |
| U-8 | Three procedures are enough to be worth publishing | The product may need breadth sooner | Q1, Q4 |
| U-9 | English-only text is acceptable for the first audience | Localisation moves earlier | Q1, Q3 |
| U-10 | Publisher access for edition verification will be available to the operator | `D2216-19`/`D854-23` stay `not_verified` indefinitely, and the public page must say so | D-1 + Phase 5 |
| U-11 | The chosen browser matrix (Chromium default, one Firefox job, 360/768/1280) matches the audience | Accessibility regressions could pass CI | Q7 in Phase 1 |
| U-12 | Playwright with a pinned browser build runs within the CI budget on three Python versions | The browser job is run once on one Python version only, which is acceptable but must be stated | Phase 1 CI timing, recorded in the workflow |

### 14.4 What this document does not establish

- It does not verify any calculation and is not a verification record. The three procedures remain
  `BENCHMARK_VERIFIED` with `clause_review: not_reviewed` and `engineering_finality.state: withheld`.
- It does not claim the interface is accessible, responsive, fast or secure. It records what the source
  says, what arithmetic shows, and what a WCAG 2.2 AA target would require.
- It does not claim any of the deployment, header, caching, logging, health or browser-test
  capabilities exist. Each is a phase deliverable.
- It does not claim any relationship with ASTM, ISO, AASHTO, BSI or any other body, and neither the
  engine nor this plan should be described with vocabulary the repository forbids in its own source.
- It does not estimate demand, price or market size, and contains no user research.
- It does not promise dates, staffing or budget.
- It does not audit competitors; it records what their own pages said on one day.
- It does not resolve `D3`, `D7` or the unverified edition statuses. They stay open, visible and named.

### 14.5 How to use this document

Phases 0–2 are self-contained and can be started without any research answer. Phase 3 needs D-4 and
the claims register. Phase 4 needs D-9 and ADR 0008. Phase 5 needs publisher access. Phase 6b needs
Q6 and ADR 0009. Phase 7 should not start without evidence, and the expected outcome is a recorded
decision **not** to build it. Any change to a launch blocker is made here first, in a reviewed change,
so the reason is on the record. `[R]`

---

## Appendix A — Correction record (independent review, revision 2)

Review identifiers refer to the independent adversarial review of revision 1; AX identifiers refer to
§3.4 of this document. Every item is either corrected or explicitly deferred with a reason.

### A.1 Factual discrepancies

| Review ID | Finding | Status | Where |
| --- | --- | --- | --- |
| F1 | "No caching controls" was false; JSON download already sets `no-store` | Corrected | §3.3, §10.1, Phase 2, B7 |
| F2 | "Golden documents" did not exist | Corrected | §3.6 (new), §11 Phase 1, G-OSG |
| F3 | 23 modules / 5 web modules | Corrected to 24 / 6 | §3.1, §3.2 |
| F4 | Strict CSP "achievable without nonces" was false (inline `<style>` in SVG) | Corrected; SVG presentation attributes selected | §5.4, §9.5, Phase 1, R15 |
| F5 | Phase 0 asked for a registry field that already exists | Corrected; work is rendering it | §3.7 D5, §11 Phase 3, §13.4 |
| F6 | Contrast audit omitted `table.data th` and `--surface-alt` | Corrected | §3.4 AX1, §9.2 |
| F7 | "Four of five tables numeric" | Corrected: all five | §3.4 AX7 |
| F8 | Verified-correct facts | Retained unchanged | §3.1–§3.4 |

### A.2 Technical and architectural findings

| Review ID | Finding | Status | Where |
| --- | --- | --- | --- |
| T1 | Flask decision had no falsifiers | Corrected | §13.5 |
| T2 | Input documents unversioned; unknown keys silently ignored | Corrected; Phase 4 blocker | §4, §11 Phase 4, R16 |
| T3 | Validation failures return 400 | Corrected; decision recorded | §10.3, Phase 1, D-11, ADR 0007 |
| T4 | No PRG or focus strategy | Corrected; POST-render retained with specified consequences | §8.6, AX15 |
| T5 | `/healthz` "no engine call" too weak | Corrected: `/livez` + `/readyz` | §8.2, §10.1, §10.3, Phase 2 |
| T6 | `/status` uptime collides with determinism test | Removed; deployment metadata only | §8.2, §10.1, R22 |
| T7 | Rate-limit storage unresolved | Decided: edge + per-process, single `gthread` process | §10.4, D-10, R19 |
| T8 | HSTS hazard unmentioned | Corrected; staged rollout | §5.4, §10.6 |
| T9 | PDF over-scoped and under-risked | Split 6a/6b; constraints named; gated on Q6 | §11 Phase 6, ADR 0009, E-9 |
| T10 | API "byte-identical" criterion tautological | Replaced with parity/contract criteria | §11 Phase 4 |
| T11 | Coverage gate unmentioned | Added as standing gate G-COV | §11.0 and every phase |
| T12 | ADRs under-specified | ADRs 0006–0009 assigned to phases and dependency map | §11, §11.10 |
| T13 | Route restructure scheduled too late | Moved to Phase 0 (freeze) and Phase 1 (implementation) | §8.2, Phase 0, Phase 1 |
| T14 | Staging recommended but required by acceptance | Promoted to Phase 2 deliverable with definition | §10.5, Phase 2 |
| T15 | Browser-dependent criteria had no method | Playwright budgeted; M3 defined; criteria tagged | §2.3, Phase 1, U-12 |
| T16 | Removable complexity | `/status` uptime removed; example route dropped; static sitemap; hand-written OpenAPI; PDF after Phase 5 | §8.2, §8.3, Phase 4, Phase 6 |
| T17 | Only 404 handled | Corrected: 400/405/413/429/500 with request ids | §10.3, Phase 2 |
| T18 | Log-content policy missing | Corrected with a sentinel-proof criterion | §10.7, Phase 2 |

### A.3 Accessibility and security findings

| Review ID | Finding | Status | Where |
| --- | --- | --- | --- |
| A1 | WCAG 1.4.11 missing; input border 1.58:1, axis 2.45:1 | Corrected with element table, token candidates and CI test; **remediated in `15dfeb0`** and asserted by `tests/web/test_contrast.py` | AX2, §3.4, §5.1, §9.2, Phase 1 |
| A2 | 1.4.10 over-interpreted for tables | Corrected wording; per-case evaluation | §8.5 |
| A3 | 2.4.11 cited but not operationalised | Corrected: `scroll-margin-top` + verification | AX14, §8.6 |
| A4 | No post-submit focus or announcement | Corrected: focus, announcement, skip-to-result | AX15, §8.6, Phase 1 |
| A5 | `outline: none` with low-opacity ring | Corrected: visible outline retained, `:focus-visible` token | §9.2, AX5 |
| A6 | `.remove-row` has no style rule | Stated precisely; 24 px minimum required | AX11, §9.2, Phase 1 |
| A7 | Chart legibility was computable but left unverified | Computed (≈5.7 px); 11 px minimum rule | AX10, §8.5 |
| A8 | Table semantics | `caption` + `scope` required, with two-axis tables named | AX7, Phase 1 |
| A9 | Result caching and `noindex` | Added as launch blocker with assertions | §3.3, §10.1, B7, R17 |
| A10 | CSRF control uncited and dated | Corrected: OWASP CSRF cheat sheet, Fetch Metadata primary, Flask-WTF implications | §5.4, §14.1 |

### A.4 Citation and research findings

| Review ID | Finding | Status | Where |
| --- | --- | --- | --- |
| C1 | WeasyPrint cited at v52.5 | Replaced with stable documentation; version pinning required | §5.7, §14.1 |
| C2 | No citation for origin-based CSRF defence | Added OWASP CSRF cheat sheet | §5.4, §14.1 |
| C3 | No 1.4.11 reference | Added W3C Understanding 1.4.11 | §5.1, §14.1 |
| C4 | 4.1.1 removal not mentioned | Added | §5.1, §14.1 |
| C5 | Reflow cited from the 2.1 URL | Now the 2.2 URL | §5.1, §14.1 |
| C6 | `input type=number` claim uncited | HTML Standard cited; browser behaviour kept as U-4 | AX9, §5.1, §14.1, R5 |
| C7 | OWASP HSTS warning omitted | Quoted and operationalised | §5.4, §10.6 |
| C8 | Uncited robots/sitemap opinion; secondary price roundup | Google Search Central cited; roundup removed | §5.6, §8.3, §14.1 |

---

**Change summary for this revision.** One file modified — `docs/product/2027_public_product_roadmap.md`
(revision 2). No source, test, dependency, workflow, packaging, verification or release file was
modified; no commit, tag, push or release action was taken. No browser, screen reader or deployment was
used, and no measurement is claimed.

### A.5 Route-contract revision (owner design decisions, 2026-12-17)

This revision rewrote the route contract in §8.2 and the places that depend on it. It implements no
route, changes no code, and performs no review: **M6 remained outstanding and the contract remained
`PROPOSED — AWAITING NAMED HUMAN REVIEWER` at that time.** The review path has since changed by the
owner's direction — see the readiness update at the head of this document — and the marker now reads
`PROPOSED — AWAITING OWNER FREEZE`. The history above is left as it was written.

| ID | Finding in the previous contract | Status | Where |
| --- | --- | --- | --- |
| RC1 | The table packed several paths into one cell, so "13 rows" was never a route count, and the URL totals omitted the static asset space, the favicon and the legacy redirects | Corrected and explained: 24 canonical rows, 23 URL patterns, 24 `(method, pattern)` pairs; 2 legacy rows (26 / 25 / 27 in total); 25 concrete URLs by Phase 3, 32 with the API | §8.2.1, §8.2.6, decision record §2.8 |
| RC2 | Procedure URLs used an internal `<id>` placeholder | Corrected to the public `<slug>`, with `slug` and `procedure_id` distinguished and the redirect's relationship to both stated | §8.2 preamble, Phases 1–4, claims register |
| RC3 | The flat legacy URLs were described as "replaced", with no behaviour specified | Corrected: explicit per-slug `308` redirects; `GET` and `POST` redirected, `HEAD` follows `GET` and returns the same `308` and `Location`, `OPTIONS` returns `200` with an `Allow` set rather than redirecting, and any other method returns `405` with that set; shipped in the same change as the canonical routes | §8.2.2, §8.3 |
| RC4 | `/robots.txt` and `/sitemap.xml` were assumed to be files in the static directory | Corrected: explicit root routes, because the static mount serves under `/static/`; neither is a static-directory file | §8.2.1, §8.2.3, Phase 3 |
| RC5 | Static assets and the site icon were absent from the table | Added, with a cache policy and `immutable` gated on content-hashed filenames | §8.2.1, §8.2.3, Phase 1 |
| RC6 | The policy was stated row by row with no general principle and no indexing column — `GET` and `POST` on `/procedures/<id>` already carried different cache values, so the split existed, but only as one table's habit | Corrected: the principle is stated (per `(method, URL)` pair, never per URL or per class), indexing is its own column, and the implementation key is fixed as `(endpoint, method)` (§A.8 R1 refined the method component to `policy_method`) | §8.2 preamble, §8.2.3, Phase 2 |
| RC7 | `/status` already stated its contents (engine version, procedure versions, schema version, deployment commit, no uptime, no clock); what it lacked was a hard bound on the field set | Corrected by **narrowing**: exactly three fields — release version, schema version, deployment commit — with procedure versions moved to the procedure and catalogue pages and every other category forbidden | §8.2.1, §8.2.3, §10.2 |
| RC8 | API methods were unstated, and all three API rows carried the same `no-store` — the calculation policy applied indiscriminately to two read-only responses | Corrected: explicit methods (`POST` for calculation, `GET` for catalogue and schema) and a differentiated policy — calculation stays `no-store`, catalogue and schema are conservatively cacheable and `noindex` | §8.2.1, §8.2.3, Phase 4 |
| RC9 | Navigation had no fixed footer inventory | Corrected: a fixed header of four items and a fixed footer set, with the never-linked routes named | §8.2.4, §8.4 |
| RC10 | No route could be reserved, and `/accessibility` had no gate beyond D-7 | `/accessibility` reserved and returning 404, with a six-step amendment process; no statement before D-7 | §8.2.5, §12.2 |
| RC11 | Verification facts appeared on three surfaces with no consistency requirement | Added as a Phase 3 acceptance criterion, asserted from the registry | Phase 3 criterion 9 |
| RC12 | The homepage example invited an invented numerical example | Pinned to an existing verified fixture, selected in Phase 3; no fixture and no number invented here | Phase 3 |
| RC13 | The Phase 1 scope said "any new route" while Phase 1 must add the procedure routes | Corrected: Phase 1 adds the `/procedures/<slug>` pair, the static handlers and the redirects; no new route class | Phase 1 |

Deliberately unchanged: D-1 and D-7 stay open; every other decision status is as it was; no legal text,
operator identity, domain, contact route or accessibility claim was created; the ADRs stay
`proposed — decision pending`; `v0.1.0` and its release are untouched.

**Change summary for this revision.** Three documentation files modified —
`docs/product/2027_public_product_roadmap.md` (§8.2 rewritten, §8.3, §8.4, §10.2, §12.2, Phases 1–4,
Appendix A), `docs/product/phase0_decision_record.md` (§2 replaced, §6 criterion 4, §7 preamble,
blockers) and `docs/product/claims_register.md` (one route placeholder). No source, test, dependency,
workflow, packaging, verification or release file was modified; no tag, release or merge action was
taken; M6 has not occurred.

### A.6 Corrections after the independent adversarial review of PR #3 (2026-12-17)

The review verified the inventory arithmetic and the fidelity of the two mirrored tables, and raised
twelve mandatory and twelve recommended findings against §8.2. Each is recorded here with what changed.
No finding was resolved by weakening a claim: where the review found that the document described the
system inaccurately, the description was corrected and the requirement made testable.

| ID | Finding | Resolution | Where |
| --- | --- | --- | --- |
| **H1** | The §8.2 heading said implementation starts in Phase 1, while four rows targeted Phase 0 and Phase 0 required the legal pages to render — inside a phase whose acceptance is the gate for implementation | The stages are now separated explicitly (contract definition / Phase 0 exit criteria / implementation authorisation). Every route, `/about` and the three legal pages included, is a **Phase 1** deliverable; Phase 0's criteria are about *content* (D-1 answered, text approved), and Phase 0 is stated to build no route | §8.2 preamble, §8.2.1 rows, Phase 0, Phase 1 |
| **H2** | "the registry's `slug`" named a field that does not exist, and collided with Phase 3's "no registry schema change" | `procedure_id` is the engine identifier, `slug` the public web-layer identifier; the current home is `PAGES` in `web/app.py`; Phase 1 must make that mapping authoritative, with a uniqueness and resolution test; no registry schema change | §8.2 preamble, Phase 1 |
| **M1** | Policy was asserted per `(method, URL)` while the mechanism was described as route-class based | The class is defined as a label, not a key; the central rule keys on `(endpoint, method)`; §10.1, R17 and Phase 2 say so, and ADR 0006 must adopt the keying when it is decided (§A.8 R1 refined the method component to `policy_method`, because `HEAD` and automatic `OPTIONS` are not their own request methods in the key) | §8.2 preamble, §8.2.3, §10.1, R17, Phase 2, ADR 0006 |
| **M2** | "Any method a row does not define returns 405" was false for `HEAD` and `OPTIONS` | A method table states the four cases; `HEAD` follows `GET` without a body, `OPTIONS` returns `200` with `Allow`, other methods return `405`; all asserted by test, on canonical and legacy paths | §8.2.1, §8.2.2 |
| **M3** | The explicit-redirect rationale rested on "a `/<anything>` rule would shadow `/procedures`", which Werkzeug's precedence already prevents | Rationale replaced with the real reasons: open redirect, redirects into 404s, an unbounded and untestable set, and capture of future first segments | §8.2.2 |
| **M4** | Query-string preservation was presented as framework behaviour | Removed as an assertion and made an explicit requirement of the opposite kind: the canonical path only, query discarded, with a regression test | §8.2.2 |
| **M5** | Sitemap and robots contents were unspecified where they can do harm | Both specified: eligible/ineligible URL classes, D-2 origin, no placeholder, and a robots file that names the sitemap and disallows nothing so `noindex` stays observable | §8.2.3, Phase 3 criteria |
| **M6** | Policy was attached to pairs but not to every response on them | Stated that the pair's headers apply to `200`, `304`, `400`, `404`, `405`, `409`, `413`, `429` and `500`; the current code is recorded as not satisfying it; Phase 1 and Phase 2 criteria assert error paths. §A.7 then removed `405` from that list: a `405` has no pair and takes the unmatched fallback | §8.2 preamble, §8.2.3, Phase 1, Phase 2 |
| **M7** | A.5's RC6, RC7 and RC8 overstated what the previous contract omitted | Rewritten to describe the actual differences: the split existed but without a principle or an indexing column; `/status` had contents and was narrowed; the API rows had `no-store` and were differentiated | A.5 |
| **M8** | The decision record's §2.1 preamble said "Only the row marked Implemented exists today" while two rows carry an implemented status | Replaced with the roadmap's wording: `GET /` is an implemented application route, `/static/<path>` an existing framework mount whose policy is a Phase 1 target, everything else planned or reserved | Decision record §2.1 |
| **M9** | Route rows, patterns, pairs and concrete URLs were not consistently labelled, and the URL totals' exclusions were unstated | Counting rules defined; the two different 25s labelled; URL totals stated to exclude the asset space and the six legacy URLs, with the inclusive totals **31** (Phase 3) and **38** (Phase 4) | §8.2.6, decision record §2.8 |
| **M10** | Phase 1 was required to assert headers for every pair in §8.2.1, most of which do not exist until Phases 2–4, and had no acceptance criterion for its route work | The requirement is scoped to pairs introduced up to and including Phase 1, driven by an inventory test; criteria (10)–(13) cover route behaviour, error-path headers, matched and unmatched responses, and the four informational pages (§A.7 renumbered them) | Phase 1 |
| **L1** | `/about` cited §8.2.4 for identification placement, which §8.2.4 does not decide | The cross-reference is replaced by the open D-1 issue; the table records no identity | §8.2.1 |
| **L2** | The Access column disagreed with the header inventory | `/procedures`, `/verification`, `/documents` now read "Public, header link"; `/verification/<slug>` is marked as reached through its parent | §8.2.1 |
| **L3** | "Accounts are refused (E-2)" overstated a deferral | "Deferred with a default of none (E-2, §13.3)" | §8.2.1 |
| **L4** | The favicon's day-long cache was unexplained next to the 300-second asset policy | Explained: a fixed root name cannot be content-hashed, the cost of staleness is cosmetic, and a hashed `<link rel="icon">` can carry the long policy later | §8.2.3 |
| **L5** | The reserved route's 404 could be cached | `no-store` while it returns 404, `noindex` while 404; the published policy is set on publication | §8.2.1 |
| **L6** | The robots policy was undefined | Disallows nothing, names the sitemap, and explains why blocking would cancel the `noindex` it relies on | §8.2.3 |
| **L7** | Phase 3 read "Routes are already frozen (Phase 0)" as if the freeze had occurred | Reworded to a conditional: frozen only once the M6 review is recorded, which it is not | Phase 3 |
| **L8** | §3.3's route inventory omitted the framework's static mount that §8.2.1 now labels as existing | §3.3 lists `GET /static/<path:filename>` with its current headers, marked `[V]` | §3.3 |
| **L9** | `/verification/<slug>` could be read as a filename lookup into `docs/verification/`, whose files are named by `procedure_id` | Both the table row and Phase 3 state that the page is rendered from the registry and the slug mapping | §8.2.1, Phase 3 |
| **L10** | Nothing said what a redirect response carries | `Cache-Control: public, max-age=3600` set deliberately, no `X-Robots-Tag`, and the five legacy method cases defined | §8.2.2, §8.2.3 |
| **L11** | Decision record §2.6 mixed document scopes without labels | References now name the document, e.g. "roadmap §8.2 preamble; this record §2.1" | Decision record §2.6 |
| **L12** | The exact review marker appeared only in A.5, and §8.2 used a different phrasing | §8.2 now carries `PROPOSED — AWAITING NAMED HUMAN REVIEWER` verbatim, and every occurrence says plainly that no review has occurred | §8.2 preamble, decision record §2 |

What did **not** change, deliberately: M6 has still not happened and the contract is not frozen; Phase 0 is
still incomplete and its criteria are still unmet; D-1, D-2, D-4, D-7 and every other decision keep their
status; no legal text, operator identity, domain, contact route or accessibility claim was created; the
ADRs remain `proposed — decision pending`; `v0.1.0` and its release are untouched.

**Change summary for this revision.** Documentation only. The route tables in §8.2.1 and decision record
§2.1 were edited together and remain byte-identical; ADR 0006 received one clarification of the policy
key and kept its `proposed` status; no source, template, style, script, test, dependency, workflow,
packaging, verification or release file was modified.

### A.7 Corrections after the second independent adversarial review (2026-12-17)

The second review confirmed the inventory arithmetic (26 / 25 / 27 rows, patterns and pairs; 25 concrete
URLs by the end of Phase 3 and 32 after Phase 4) and the byte-identity of the mirrored tables, and
raised one mechanism defect, five consistency items and five low findings. Each is recorded here with
what changed. Nothing in this appendix is a review, an approval, a freeze or a planning decision.

| ID | Finding | Resolution | Where |
| --- | --- | --- | --- |
| **E1** | The contract required the pair's cache and indexing headers on every response "on the pair" while keying the mechanism on `(endpoint, method)`; a `405` has no matched rule, so `request.endpoint` is `None` and the requirement was unimplementable as written, with no fallback stated anywhere (§A.8 R1 and R2 later refined the key to `policy_method` and the fallback to its condition) | Matched and unmatched requests are now two stated rules. **Matched** (a resolved rule and view, including `HEAD`, a matched automatic `OPTIONS`, `304` and errors raised inside the view) keeps the `(endpoint, method)` key and the pair's policy. **Unmatched** (no rule for the path, or no rule for the method — the `405` case, where `request.endpoint` and `request.url_rule` are both `None`) takes a fixed fallback: `no-store`, `X-Robots-Tag: noindex`, and an `Allow` set re-derived from the URL map's valid methods. The endpoint-is-`None` case and its framework basis are stated, Phase 1 (10)–(12) and Phase 2 (2) assert both paths, and ADR 0006 must decide where the fallback lives | §8.2 preamble, §8.2.1, §8.2.3, Phase 1, Phase 2, ADR 0006 |
| **N2** | §11.10 opened Phase 1 on "Phase 0 route freeze" alone | Phase 1 now requires **Phase 0 accepted against criteria 1–5**, the approved D-1 content recorded in the approval record, and a recorded implementation authorisation; the inventory test is named in the phase's test infrastructure | §11.10 |
| **N3** | §12.1 B2 still assigned the four pages to Phase 0 implementation | B2 now reads "0 (content) + 1 (pages)" | §12.1 |
| **N4** | Criteria 2–3 demanded "approved" text with no approver, no artefact and no way to test it | Five stages and five responsibilities are separated, and a documentation-only approval record — [`legal-content-approval.md`](legal-content-approval.md) — is the evidence artefact for criteria 2–3, with hash re-computation as the M2 check and a sign-off row in the decision record §8. The record is a **pending template**: no review, no approval, no hash, no name | §8.2, §8.2.4, Phase 0, record §8, new file |
| **N5** | Phase 1 absorbed four pages with no change to its complexity, effort or risk description, and the re-split was presented as a correction rather than an amendment | Complexity rose to Medium–High with the increase labelled an **unestimated scope increase** and the reason for not estimating given; risks (d) and (e) added; at-a-glance rows 0 and 1 corrected; the re-split is stated to require Product Owner confirmation at M6, with A.6 explicitly not that confirmation | §11 Phase 0–1, at-a-glance, §8.2 |
| **N6** | Phase 1 criteria ran (1)–(9), (11)–(14) | Renumbered sequentially to (1)–(14); A.6's reference updated | Phase 1, A.6 |
| **N7** | A.5 RC3 summarised the legacy behaviour as "`GET` and `POST` only, other methods 405" while `OPTIONS` is documented as `200` | RC3 now names all five cases | A.5 |
| **N8** | Decision record §2.4 said criterion 4 alone allowed Phase 1 to open | Now requires all applicable criteria and an explicit acceptance | Record §2.4 |
| **N9** | D-2 was listed as a Phase 0 exit input with no criterion testing it | D-1, D-2, D-4, D-7 are stated as **preconditions** recorded as resolved in the decision record §3; D-2 carries no exit test of its own and the first criterion that consumes it is Phase 3's sitemap. D-2 remains open and no origin is invented | Phase 0, §11.10, record §3 |
| **N10** | Publication was not distinguished from implementation | Publication is stage 5, defined as the Phase 2 hostname and release gate, with the order for the four pages stated | §8.2 |
| **E2** | `Allow` was written as a literal ordered string | The method **set** is specified and tests compare normalized sets | §8.2.2, Phase 1 |
| **C-a** | The redirect's `max-age=3600` sat unexplained next to the destination's `max-age=300` | The relationship is explained, both are stated as proposed defaults pending ADR 0006, and a slug change must move redirect and destination in one reviewed change | §8.2.2 |
| **D-a** | §3.3's static-mount header claim had no provenance | The observation is dated and attributed (Flask 3.1.3, test client, `create_app()`), and labelled framework behaviour rather than a product guarantee | §3.3 |

Deliberately unchanged by this pass: M6 has still not happened and the contract is not frozen; Phase 0 is
still incomplete and its criteria are still unmet, with criteria 2 and 3 now evidenced as *pending*
rather than as vague; D-1, D-2, D-4, D-7 and every other decision keep their status; no legal text,
operator identity, domain, contact route or accessibility claim was created; ADRs 0006–0009 remain
`proposed — decision pending`; `v0.1.0` and its release are untouched.

**Change summary for this pass.** Documentation only, four files plus one new document. §8.2 gained the
matched/unmatched rules and the five stages; Phase 0 and Phase 1 and §11.10 were corrected together;
§12.1 and both appendices were corrected; ADR 0006 gained the fallback it must decide;
`docs/product/legal-content-approval.md` was added as a pending template. No source, template, style,
script, test, dependency, workflow, packaging, verification or release file was modified, and no human
approval of any kind is recorded.

### A.8 Corrections after the third independent adversarial review (2026-12-17)

The third review confirmed the route arithmetic, the byte-identity of the mirrored tables and every
governance invariant, and raised eight documentation findings: two Medium and six Low. Each is recorded
here with what changed. Nothing in this appendix is a review, an approval, a freeze or a planning
decision, and no finding was closed by weakening a requirement.

| ID | Finding | Resolution | Where |
| --- | --- | --- | --- |
| **R1** | The policy key was stated as `(endpoint, method)`, with `HEAD` said to inherit `GET` "because Flask routes `HEAD` to the `GET` endpoint" — a routing fact that does not make `(endpoint, HEAD)` equal `(endpoint, GET)`, and an automatic `OPTIONS` was told to take the `GET` policy although `OPTIONS` is not a pair in the table | The key is now `(endpoint, policy_method)` with an explicit mapping table: `GET` → the `GET` entry; automatic `HEAD` → the **same `GET` entry**, so its headers equal the `GET` response's; automatic `OPTIONS` → the endpoint's **own explicit `OPTIONS` entry**, never `GET`; `POST` → its own entry; anything else → no entry, so the fallback applies. Endpoint identity and policy-method normalization are stated as separate concepts, the registry entry is stated **not** to be a route in §8.2.1, a restrictiveness rule binds an endpoint's entries (replaced after the fourth review by a fixed `no-store` + `X-Robots-Tag: noindex` value on every `OPTIONS` entry — see A.9), and the per-endpoint cases (`GET`-only, `GET`+`POST`, `POST`-only) are spelled out. Phase 1 (12) and Phase 2 (2) assert the four consequences; ADR 0006 must record the mapping it adopts | §8.2, §8.2.1, §8.2.3, §10.1, R17, Phase 1 (12), Phase 2, ADR 0006, decision record §2.6 |
| **R2** | The fallback was selected by two status codes (`404`, `405`), although any response produced with no matched endpoint is unmatched — a `429` from a `before_request` limiter is the realistic case, and it had no stated policy | The fallback is now selected by the **condition** — no matched endpoint, `request.endpoint` and `request.url_rule` `None` — with `404` and `405` named as examples and a pre-dispatch `429` named explicitly; the framework observation is recorded; the headers are unchanged (`no-store`, `noindex`) and the requirement that the fallback never read `request.endpoint` is kept. Phase 1 (12) and Phase 2 (2) assert the condition rather than a status list | §8.2, §8.2.1, §8.2.3, Phase 1 (12), Phase 2 (2), ADR 0006 |
| **R3** | Decision record §7 was headed "recorded, not corrected" and cited only Appendix A.6, while it contained an item that had since been corrected | Retitled "Observations and cross-reference corrections", with an explicit split: item 1 corrected (R6, A.8), items 2 and 3 historical observations, and A.6/A.7/A.8 cited | Decision record §7 |
| **R4** | The claims register still said the disclaimer is linked "from every page in Phase 0", contradicting the Phase 0 content / Phase 1 page split | Both occurrences corrected: Phase 0 approves the text and records the intended placement; the link ships with each page when that page is implemented, and nothing is publicly reachable before the publication gate. The rest of the register was swept and contains no other page-implementation claim | Claims register, `CR-D-` prefix table and `CR-D-01` |
| **R5** | The §11.9 sequencing diagram contained literal `**` emphasis inside a fenced block | Emphasis removed; the diagram's structure is unchanged and the fence now contains no Markdown | §11.9 |
| **R6** | §11.10 listed "publisher access (U-2)" while §14.3 makes publisher access **U-10** | Corrected to U-10; the whole roadmap and the decision record were searched for further `U-2`/`U-10` slips, and the record's observation is now marked corrected. Neither U entry's status changed | §11.10, decision record §7 |
| **R7** | Phase 0 criterion 4 bundled the freeze with "Phase 1 tests reference final URLs only", which cannot exist during Phase 0 | Criterion 4 now asks only for Phase 0 evidence — a named reviewer, a date, and the unamended frozen table recorded in the decision record — and says explicitly that no Phase 1 artefact is evidence for it. The consequence is recorded as a binding constraint on Phase 1: frozen canonical URLs only, changes through §8.2.5 | Phase 0 criterion 4, Phase 1 dependencies, decision record §2.4 and §6 |
| **R8** | The approval record's hash-check command hard-coded `DISCLAIMER.md` | Replaced by a three-step procedure whose input list is §3 itself, with explicit failure conditions (approval without a hash, missing file, hash mismatch) and a command that derives every document name from the table, so a new approved document needs a row rather than an edit. The current disclaimer hash remains explicitly **not** an approved hash | `legal-content-approval.md` §5 |

Deliberately unchanged: M6 has still not happened and the contract is not frozen; Phase 0 remains
incomplete with its criteria unmet; D-1, D-2, D-4, D-7 and every other decision keep their status; no
legal text, adviser, operator identity, domain, contact route, acknowledgement of acceptance or approval
exists anywhere in these documents; the Phase 0/Phase 1 re-split is still a proposal requiring the
Product Owner's confirmation at M6; ADRs 0006–0009 remain `proposed — decision pending`; `v0.1.0` and
its release are untouched.

**Change summary for this pass.** Documentation only, five files, no new file. The policy key and the
fallback condition were rewritten consistently across §8.2, §8.2.1, §8.2.3, §10.1, R17, both tagged
phases, ADR 0006 and the decision record; Phase 0 criterion 4 was separated from its Phase 1 consequence;
the claims register, the record's §7 and the §11.10 dependency map were corrected; the approval record's
check procedure was made extensible. No source, template, style, script, test, dependency, workflow,
packaging, verification or release file was modified, and no human approval of any kind is recorded.

### A.9 Corrections after the fourth independent adversarial review (2026-12-17)

The fourth review confirmed the key mapping, the fallback condition, the R2–R8 corrections and every
governance invariant, and raised five findings on the `OPTIONS` entry: two Medium — no determinable value,
and a non-inheritance assertion that cannot fail when the values coincide — and three Low: the
`/accessibility` mechanism was described two ways, the route-row-to-endpoint association was left to
inference, and "indexable" was used of a method response. Each is recorded here with what changed.
Nothing in this appendix is a review, an approval, a freeze or a planning decision, and no finding was
closed by weakening a requirement.

| ID | Finding | Resolution | Where |
| --- | --- | --- | --- |
| **F1** | The `OPTIONS` entry was bounded by an undefined "at least as restrictive" comparison, so no cache or indexing value for an automatic `OPTIONS` response was determinable, and the registry had no stated shape | The comparison is gone. Every endpoint's `OPTIONS` entry carries `Cache-Control: no-store` and `X-Robots-Tag: noindex`, with no per-endpoint exception in the proposed V1 policy, and the registry is defined as one logical endpoint-policy record per endpoint that must contain the entry. Physical location and data structure stay ADR 0006 decisions, and no registry is claimed to exist in the codebase | §8.2, §8.2.3, Phase 1 (12), Phase 2 (2), R17, ADR 0006 item 4, decision record §2.1, §2.6 |
| **F2** | "the test fails if `OPTIONS` is shown to have inherited the `GET` entry" could not fail, because an explicit entry and an inherited policy are indistinguishable when the values coincide | Split into two future tests: a structural registry test that every registered endpoint has an explicit `(endpoint, OPTIONS)` entry with exactly those two values, failing on a missing, inherited, fallback-generated or defaulted entry; and an HTTP behaviour test over representative `GET`-only, `POST`-only and `GET`+`POST` endpoints asserting the headers and the absence of the `GET`/`POST` policy. Both are requirements, not results | Phase 1 (12), Phase 2 (2), ADR 0006 item 4 |
| **F3** | `/accessibility` was described both as an unimplemented route and as having a `GET` entry | It is reserved with **no URL rule and no endpoint** until its §8.2.5 amendment; a request is an **unmatched** `404` taking the fallback, and the reserved status vocabulary now says so. No route row was added and the route counts are unchanged | §8.2.1 status vocabulary and row, §8.2.3, §8.2.5, decision record §2.1 |
| **F4** | The association between a route row, its URL rule and its endpoint's entry set was left to inference | Stated explicitly: each row maps to one URL rule and endpoint, rows sharing a path share one registry record, `policy_method` selects among its entries, and no endpoint identifier has to be invented | §8.2 |
| **F5** | The paragraph permitted "`public, max-age=300` with indexing" on an informational endpoint's `OPTIONS` entry | Removed: no `OPTIONS` response is described as indexable anywhere, and every `OPTIONS` entry carries `X-Robots-Tag: noindex`. `GET` page indexing policy is untouched | §8.2, §8.2.3, Phase 1 (12) |

A.8 gained one clause in its R1 row — the pointer to this appendix — and no other content of A.8
changed. A.8's date stands: 2026-12-17 is the day the third and fourth passes were made.

Deliberately unchanged: M6 has still not happened and the contract is not frozen; Phase 0 remains
incomplete with its criteria unmet; D-1, D-2, D-4, D-7 and every other decision keep their status; no
legal text, adviser, operator identity, domain, contact route or approval exists anywhere in these
documents; the Phase 0/Phase 1 re-split is still a proposal requiring the Product Owner's confirmation at
M6; ADRs 0006–0009 remain `proposed — decision pending`; `v0.1.0` and its release are untouched.

**Change summary for this pass.** Documentation only, three files amended. The `OPTIONS` policy, the
registry definition, the `/accessibility` mechanism and the non-inheritance tests were rewritten
consistently across §8.2, §8.2.1, §8.2.3, §8.2.5, R17, both tagged phases, ADR 0006 and the decision
record. The claims register was read in full and needed no edit: it carries no `OPTIONS` claim and no
method-level indexing claim, only `CR-P-01`'s statement about calculation responses, which is unchanged
and still true. No source, template, style, script, test, dependency, workflow, packaging, verification or
release file was modified, and no human approval of any kind is recorded.

### A.10 Corrections after the fifth independent adversarial review (2026-12-17)

The fifth review was read-only and made none of these corrections itself. It raised four Low findings —
the `Allow` set on an automatic `OPTIONS`, the sequencing of the endpoint-policy registry against
ADR 0006 and Phase 1, the cache and indexing policy of a legacy path's automatic `OPTIONS`, and the
dates carried in front matter and in A.5–A.7 — and each is recorded here with what changed. This
appendix records a **correction pass**: it is not a review, not an approval, not a freeze and not a
planning decision, no finding was closed by weakening a requirement, and no sixth review has begun.

| ID | Finding | Resolution | Where |
| --- | --- | --- | --- |
| **A-1** | The method table said a matched `OPTIONS` returns an `Allow` set containing `HEAD` and `OPTIONS` unconditionally, which is false for the two `POST`-only paths (`POST /procedures/<slug>/document.json`, `POST /api/v1/calc/<slug>`): a `POST`-only rule does not accept `HEAD` | The rule is now derived from the methods the path's rows serve: `OPTIONS` plus those methods, with `HEAD` added where and only where the path serves `GET` — {`GET`, `HEAD`, `OPTIONS`} on a `GET`-only path, {`OPTIONS`, `POST`} on a `POST`-only path, {`GET`, `HEAD`, `OPTIONS`, `POST`} on a path serving both — compared as a set, never as a string. The paragraph under the table keeps three concepts apart (the methods the URL rule serves; the `OPTIONS` the framework generates; the `policy_method` the registry is keyed on), states the mapping unchanged, and bounds the claim to this contract's rows. Route rows, route counts, endpoint identities and the two `POST`-only paths are unchanged | §8.2.1 method table and the paragraph after it; decision record §2.1 |
| **A-2** | The registry's physical shape was deferred to a Phase 2 ADR while Phase 1 criterion (12) required a structural test of it, the Phase 1 required-changes row did not introduce it, and §11.0 already required an ADR before the decision it governs | The registry, its per-endpoint records (explicit `GET`/`POST` entries where served, an explicit `OPTIONS` entry in every case) and its structural test are Phase 1 required changes; ADR 0006 is accepted for the registry-shape decision **before** the registry is implemented, and the broader deployment-topology decisions it also carries stay Phase 2 gates. Phase 1 and Phase 2 criteria, dependencies, ADR slots, §11.9 and §11.10 now say so. ADR 0006 remains `proposed — decision pending`, and nothing here claims a registry exists | §8.2, §11.0, Phase 1, Phase 2, §11.9, §11.10, ADR 0006; decision record §2.6 item 14, §2.7 item 3 |
| **A-3** | A legacy path's automatic `OPTIONS` had no stated cache or indexing policy, so the redirect's `public, max-age=3600` could be read as covering it | Stated: the legacy `OPTIONS` is a **matched** response, consults the legacy endpoint's own explicit `OPTIONS` entry, carries `Cache-Control: no-store` and `X-Robots-Tag: noindex`, does not inherit the legacy `GET` policy, and must not carry `public, max-age=3600`, which governs the `308` only. The redirect's proposed policy, the legacy route inventory, the target, the status code and the cache duration are unchanged | §8.2.2; decision record §2.2 |
| **A-4** | Front-matter and appendix dates said 2026-12-16 against commits, reviews and a pull request that repository evidence dates to 2026-12-17 | Corrected where the event is dated by repository evidence, preserved where it is not, item by item below | This document's front matter, §3.3, §8.2, A.5–A.7; decision record, claims register, legal-content-approval, ADR 0006 |

**A.10.1 What each date labels.** A preparation date names the day a document was written against the
commit it cites; a commit date names when a change landed; an observation date names when a measurement
was made; a review or release date names when that event happened. They can differ, and this pass changed
only dates that the evidence contradicts.

| Line | Written as | Event it labels | Evidence | Result |
| --- | --- | --- | --- | --- |
| This document, front matter | 2026-12-16 | the day the roadmap was written, against `a59cec7` | `a59cec7` committed 2026-12-17T10:50:30Z; the roadmap itself was added in `d1972c5`, 2026-12-17T11:16:49Z | 2026-12-17 |
| §3.3, routes row | 2026-12-16 | the `send_file` header observation | the sentence entered the repository in `74e8078` (2026-12-17T14:24:22Z), the pass in which the observation was made | 2026-12-17 |
| §5.6 | 2026-12-16 | the day vendors' own pages were read | no repository record of the reading; it can precede the write-up, and the line states a source, not a commit | **preserved**, read as the date recorded for the reading rather than a date the repository proves |
| §8.2, endpoint-identity paragraph | 2026-12-16 | the framework observation on `HEAD` and `OPTIONS` reaching the `GET` endpoint | introduced by `74e8078` (2026-12-17T14:24:22Z) | 2026-12-17 |
| A.5 heading | 2026-12-16 | the owner's fourteen design decisions | applied in `911e21c` (2026-12-17T12:09:15Z) | 2026-12-17 |
| A.6 heading | 2026-12-16 | the first review, of PR #3 | PR #3 was created 2026-12-17T12:09:28Z; its first corrections are `1ddf3d9` (2026-12-17T12:48:54Z) | 2026-12-17 |
| A.7 heading | 2026-12-16 | the second review | its corrections are `74e8078` (2026-12-17T14:24:22Z) | 2026-12-17 |
| A.8, A.9 headings | 2026-12-17 | the third and fourth reviews | already the day those passes were made; the fourth pass's corrections are `d9f5c67` (2026-12-17T14:54:11Z) | unchanged |
| Decision record, front matter | 2026-12-16 | the day the record was written, against `770e4ba` | `770e4ba` committed 2026-12-17T11:57:48Z | 2026-12-17 |
| Decision record, route-contract line | 2026-12-16 | the route-contract revision | `911e21c` (2026-12-17T12:09:15Z) | 2026-12-17 |
| Claims register, front matter | 2026-12-16 | the day the register was written, against `12b252f` | `12b252f` (2026-12-17T11:16:49Z) | 2026-12-17 |
| Legal-content-approval, front matter | 2026-12-16 | the day the template was written, against `770e4ba` | `770e4ba` (2026-12-17T11:57:48Z) | 2026-12-17 |
| ADR 0006, date line | 2026-12-16 | the day the stub was created | all four stubs were added in `eac3c67` (2026-12-17T11:32:25Z) | 2026-12-17; see the closure note below |

**Preserved on purpose.** The `v0.1.0` release was published 2026-12-16T21:20:51Z, and nothing attached
to it changes here: that is a genuine 2026-12-16 event, and the tag, the release and its notes are
untouched. The §5.6 reading date is preserved because the repository records when the roadmap was
committed, not when each source page was opened; a reading on 2026-12-16 and a document written on
2026-12-17 are consistent, so there is nothing to correct. Dates were not made uniform: A.5–A.9 remain
dated by the evidence for each pass, and where a recorded date contradicted the evidence it was
corrected rather than harmonised to a house style.

**Closed: the ADR `0007`–`0009` date lines.** The residual recorded here was that ADRs `0007`, `0008`
and `0009` carried the creation date `2026-12-16` while all four stubs were created in the same commit
(`eac3c67`, 2026-12-17T11:32:25Z). The discrepancy was identified during the fifth-review correction
sequence and recorded here rather than hidden. Those three date lines were then corrected to
`2026-12-17` on the evidence of that commit — its author and committer date, and the fact that no later
commit touched any of the three files — in commit `835afc571719f3944e2c00310df7ed4b25f06473`. No date
in the corpus is now known to be wrong. The correction was metadata only: three date lines changed,
with no review, approval, governance decision, M6 acceptance or implementation authorisation, and ADRs
`0006`–`0009` remain `proposed — decision pending` with owners unresolved.

Deliberately unchanged: M6 has not happened and the contract is not frozen; Phase 0 remains incomplete
with its criteria unmet; Phase 1 is not authorised; D-1, D-2, D-4, D-7 and every other decision keep
their status; no legal text, adviser, operator identity, domain, contact route, approval date or hash
exists anywhere in these documents; the Phase 0/Phase 1 re-split is still a proposal requiring the
Product Owner's confirmation at M6; ADRs 0006–0009 remain `proposed — decision pending` with owners
unresolved; `/accessibility` remains reserved, unimplemented and an unmatched `404`; no endpoint-policy
registry exists and no cache or indexing policy is implemented; the two non-inheritance tests remain
requirements, not results; `v0.1.0` and its release are untouched.

**Change summary for this pass.** Documentation only, five files amended. The `Allow` rule, the
registry's phase and ADR sequencing and the legacy `OPTIONS` policy were corrected consistently across
§8.2, §8.2.1, §8.2.2, §11.0, both tagged phases, §11.9, §11.10, ADR 0006 and the decision record; the
front-matter dates of this document, the decision record, the claims register, the legal-content-approval
template and ADR 0006 were corrected against commit and pull-request timestamps. No route row, route
count, endpoint, redirect target, status code or cache duration changed; no source, template, style,
script, test, dependency, workflow, packaging, verification or release file was modified; the claims
register needed no content change beyond its preparation date; no human approval, review, freeze or phase
authorisation was created by this pass.
