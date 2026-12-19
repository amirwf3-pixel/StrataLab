# Changelog

All notable changes to this project are documented here.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project
adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html) with one engineering-specific
rule: **a change that alters the numeric output of a released procedure is a breaking change**,
even when it corrects a defect.

## [Unreleased]

### Added

#### Local graphical interface (`stratalab.web`)

- **Optional web interface** (`stratalab-web`, extra `web`): one page per registered procedure, built
  from server-rendered HTML forms with an explicit unit selector for every mass and sieve opening.
- **One bridge to the engine.** `src/stratalab/web/engine.py` runs the registered procedure and calls
  `build_output` and `dump_document`, exactly as the command line does. The interface re-implements no
  formula, rounds no value and derives no result.
- **Full result pages.** Each page shows the result values, the diagnostics with severity and code,
  the calculation trace, the calculation basis with its assumptions and limitations, the references
  with their provenance, and the verification statement recorded with the output.
- **Downloadable output document.** The complete JSON document is displayed and can be downloaded; it
  is byte-identical to the file `stratalab calc` writes for the same input, which a test asserts.
- **Gradation shown as its reported band.** The particle size page plots the lower and upper passing
  bounds on a logarithmic opening axis and shades the region between them; the band's width at each
  opening equals the unrecovered percentage the engine reports. No single curve is interpolated.
- **Withheld finality preserved.** The particle size page repeats the engine's `engineering_finality`
  state, its unmet prerequisites and its blockers, and adds no interpretation.
- **Refusals stay visible.** An input the engine rejects is shown with the engine's diagnostics and no
  result value, and no result document is offered for download.

#### Packaging, tests and documentation

- New optional extra `web` (Flask), the `stratalab-web` console script, and package data for the
  interface templates and static assets; the `dev` extra now includes the web framework so the
  interface tests run with the rest of the suite.
- `tests/web/` covers dispatch, valid and invalid inputs, diagnostics, trace visibility, the
  downloadable document, the passing-band geometry, and the layering rules that keep the interface a
  presentation layer.
- `README.md` documents installation, launch command, pages, and limitations of the interface;
  `docs/adr/0005-web-interface-flask.md` records the framework decision.

#### Response policy, error pages and hosting (`stratalab.web`)

- **One header policy on every response:** `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`
  with CSP `frame-ancestors 'none'`, `Referrer-Policy: no-referrer`, a permissions policy, and a
  content-security policy that permits only this origin's own script, styles, images and form actions.
- **A caching and indexing rule split by what a response carries.** The start page and the procedure
  pages are `public, max-age=300` and indexable; every calculation response, the JSON download, every
  error and every unmatched path is `Cache-Control: no-store` with `X-Robots-Tag: noindex`.
- **Errors are pages of this site.** `400`, `403`, `404`, `405`, `413`, `429` and `500` render
  `templates/error.html`, never the framework's page, never an exception message; a `405` keeps the
  `Allow` header the URL map derived.
- **Cross-origin submissions are refused** before their values are read; requests without an `Origin`
  header, including the command line and the tests, are untouched.
- **Proxy awareness is opt-in.** `STRATALAB_BEHIND_PROXY=1` trusts one proxy hop for scheme, host and
  port; `STRATALAB_HSTS_SECONDS` sends `Strict-Transport-Security` only over TLS.
- **A production entry point and its deployment recipe:** `wsgi.py`, `gunicorn.conf.py`,
  `requirements-deploy.txt`, `Dockerfile`, `.dockerignore`, and
  `docs/operations/deployment.md` (runtime requirements, two recipes, a smoke check, free-host
  criteria, the data-retention position and the owner's minimal action list). CI builds the image,
  serves it, and checks a page, a 404, the headers and one calculation through the container.
- **`docs/product/launch-readiness-and-go-no-go.md`** records the owner-directed internal AI-assisted
  assessment, its evidence, its limits, the A/B/C triage of Phase 0 and the `D`/`U` items, and a
  **CONDITIONAL GO**.
- Tests: `tests/web/test_web_response_policy.py` (policy, error pages, origin check, proxy trust, HSTS,
  version label) and `tests/web/test_wsgi_entrypoint.py` (entry point and server configuration).
- **A real-browser test layer** (`tests/browser/`, optional extra `browser`): Playwright drives the
  Flask application served by Gunicorn over HTTP, in Chromium and Firefox, at 360, 768 and 1280 CSS px
  and at device pixel ratio 2, with and without JavaScript. It covers the skip link, keyboard order,
  focus visibility, label and description association, sieve row add and delete, validation states,
  table headers, print styles, the download and the error pages. The `Browser (Chromium, Firefox)` CI
  job installs the browsers and uploads the screenshots, the print PDF and the environment record.
  The first run is recorded in `docs/verification/m3-browser-run-2026-12-19.md`; a screen-reader pass
  (`M4`) is still pending and no page claims one.

### Fixed

- **Public copy that contradicted the code or the release** (`CR-W-04`, `CR-W-06`, `CR-W-03`): the
  start page no longer says "Version 1" (the eyebrow renders the installed distribution's version), the
  claim that the engine decides everything is replaced by this project's permitted wording — the form
  refuses values it cannot read before the engine is called — and the footer no longer asserts a
  loopback-only server, which was false on any host. The statements that remain ("no accounts, no
  database, no telemetry") are unchanged and still true.
- **No form could be submitted from a browser** (`403 Submission refused` for every calculation in
  Chromium and Firefox, while the command line and the test client were unaffected). Fetch replaces a
  request's origin with `null` when the referrer policy forbids a referrer, and every response carries
  `Referrer-Policy: no-referrer`, so the interface's own forms arrived with `Origin: null` and the
  cross-origin guard refused them. A null origin is now accepted when the browser reports
  `Sec-Fetch-Site: same-origin`, and refused otherwise. Found by the browser suite; pinned by two
  tests in `tests/web/test_web_response_policy.py`.
- **The particle size page scrolled sideways by 46 px at 360 px.** The visually hidden table header
  cells are absolutely positioned, and no ancestor of the table was a containing block, so they
  widened the document instead of the table's own scroller. `.table-scroll` is now their containing
  block.
- **README:** the sieve example no longer quotes numbers without a derivation (they are what the
  documented command prints, and the input reproduces them byte for byte); "all through one command
  line" now names the optional interface; a paragraph states that no public instance exists and points
  at the deployment notes.

## [0.1.0] — 2026-12-16

This is the first release. It began as implementation task **V1.0 — repository foundation plus
water content end-to-end** and now delivers three procedures — gravimetric water content,
specific gravity of soil solids, and sieve-based particle size distribution — through one
deterministic command line, with no user interface.

### Added

#### Gravimetric water content (`water_content` v1.0.0)

- **Gravimetric water content** procedure (`water_content` v1.0.0), computing
  `w = 100 · (m₁ − m₂) / (m₂ − m_c)` from recorded container, container-plus-moist and
  container-plus-dry masses.

#### Repository foundation

- **Calculation trace**: every intermediate quantity is recorded with its expression, value and
  unit, so that a reviewer can recompute the result from the trace alone.
- **Structured diagnostics** with stable codes and three severities. Impossible inputs produce an
  `ERROR` and no result; unusual but possible inputs produce a `WARNING` and a result; nothing is
  silently clamped or corrected.
- **Explicit unit handling** delegated to `pint`. Mass units convert (grams and kilograms are the
  same dimension); incompatible dimensions are refused. See `docs/adr/0001-unit-handling.md`.
- **Two separate reference registries**: `standards.toml` for normative test standards and
  `literature.toml` for academic sources. Bibliographic fields that have not been verified are
  absent and reported as pending rather than guessed.
- **Procedure contracts**: a procedure cannot be registered without declaring its method, units,
  assumptions, limitations, deviations, citations and verification state.
- **Generated conformance statement** in every output document. Claim vocabulary
  (`compliant`, `certification`, `accreditation`, `approval`) is rejected by the test suite.
- **Deterministic JSON** input and output: sorted keys, fixed indentation, non-finite values refused.
- **CLI**: `stratalab calc water-content|specific-gravity|particle-size-distribution <input.json>`
  and `stratalab procedures`, with exit codes `0` / `1` / `2` and no result ever written when
  input is rejected.
- **Tests**: 670 tests across unit, property-based, benchmark and meta categories, at 100 % line and
  branch coverage of the package in the recorded run (CI enforces a 95 % floor). The property
  tests assert scale and unit invariance for all three procedures, that the reported PSD band
  width is the unrecovered percentage, that finality is always withheld, and that every
  determined size read back through its curve returns its target percentage.
- **Meta tests** that enforce the project's own rules: the core does not import outward and reads no
  clock or randomness, no module carries claim vocabulary, and every registered procedure is fully
  described.
- Apache-2.0 licence, engineering disclaimer, contribution guide, architecture decision records and
  a verification record for each procedure.

#### Specific gravity of soil solids (`specific_gravity` v1.0.0)

- **A second laboratory procedure**, computing the specific gravity of the solid particles from a
  pycnometer determination: `Gs(T) = m_s / (m_s + m_pw − m_psw)`, corrected to the reference
  temperature as `Gs(20) = Gs(T) · ρ_w(T) / ρ_w(20)`. Two routes are supported, and the route used
  is a required input: `oven_dry`, which records the dry mass directly, and `moist`, which derives
  it as `m_moist / (1 + w/100)`. Supporting a route means its arithmetic is defined and tested; it
  is not a statement that a determination was carried out as any standard directs.
- **The density of water is computed**, from the Tanaka et al. (2001) relation over 0–40 °C, not
  assumed to be 1000 kg/m³ and not interpolated from a table. A recorded temperature outside that
  interval is refused rather than extrapolated. The relation is checked against an independent
  published fit (Kell, 1975) to 5 × 10⁻⁶ relative, and every reference case reports the same value
  when its correction is recomputed with that independent fit.
- **The temperature correction has a derived direction**: `K > 1` below 20 °C and `K < 1` above it,
  because the mass balance fixes the density of the solids and cold water is denser. Both the
  uncorrected and corrected values, the factor and both densities are recorded in the result and in
  the trace, so the correction can be recomputed from the document alone.
- **Reporting to two decimal places** is a presentation policy of this project, documented as such
  in the contract and the verification record. Water content's one-decimal default is not reused:
  it is not evidence for this quantity.
- **The band 2.60–2.90 is a warning, never a limit.** Heavy minerals and organic soils fall outside
  it legitimately, so such a value is reported with `SG_OUTSIDE_TYPICAL_RANGE` and not refused.
- **Diagnostics distinguish five kinds of finding**: input error (`SG_VALUE_NOT_FINITE`,
  `SG_MASS_UNIT_INVALID`, `SG_TEMPERATURE_OUT_OF_RANGE`, …), mathematical impossibility
  (`SG_DISPLACED_WATER_NOT_POSITIVE`, `SG_DISPLACED_WATER_NOT_FINITE`), method applicability
  (`SG_METHOD_UNSUPPORTED`, `SG_FIELD_NOT_USED_BY_METHOD`), unusual-but-valid
  (`SG_OUTSIDE_TYPICAL_RANGE`) and informational (`SG_STANDARD_CLAUSES_NOT_REVIEWED`). An unknown
  route is refused rather than mapped onto a supported one.
- **ASTM D854-23** is added to the standards registry with edition status `not_verified` and clause
  review `not_reviewed`: the published text was not available to the implementation, so no clause is
  cited as implemented and none is quoted.
- **Documentation**: `docs/adr/0003-specific-gravity-method.md` records the method selection, the
  derivation of the mass balance, the correction direction and what is deliberately not claimed,
  and was written before the implementation; `docs/verification/specific_gravity.md` records the
  reference cases, the independent numeric checks and everything that remains unverified.
- **Water content is unchanged.** No behaviour, threshold, diagnostic or output byte of the existing
  procedure changes, and no new dependency is introduced.

#### Particle size distribution — engineering specification

- **A specification and readiness review for the third procedure, sieve-based particle size
  distribution**, in `docs/specifications/particle_size_distribution.md`: scope and exclusions, the
  verified source register, the calculation sequence, the sieve data model, the proposed input and
  output contract, the interpolation method, the diagnostic policy, the verification strategy, the
  open questions, the implementation sequence and the acceptance criteria. It was written before
  any code: no existing procedure, test or fixture was touched, and the implementation recorded
  under its own heading below followed the review of this document.
- **The normative basis was investigated before the design was fixed.** The current designation is
  `ASTM D6913/D6913M-17(2025)` — ASTM's own store listing shows the 2025 date suffix, the label
  *Standard Active* and DOI `10.1520/D6913_D6913M-17R25`; bare `-17` is superseded. `ASTM D1140-25`
  supersedes `D1140-17` and is investigated but deliberately **not** cited, because this phase does
  not consume wash-loss data. Neither standard was read clause by clause: `clause_review` stays
  `not_reviewed`, and the citations are recorded as such in `docs/standards/decisions.md` (D6).
- **Three consequential choices are recorded in `docs/adr/0004-psd-sieve-analysis-method.md`.**
  Percentages are taken on the dry mass placed on the top sieve, not on the recovered mass.
  Characteristic sizes are interpolated **linearly in log10(diameter) and linearly in percent
  passing**, because that is the line the semi-log plot is drawn and read with — the rejected
  linear-in-diameter variant differs by 3.2 % on the reference interval. And no `D`-value is ever
  extrapolated, guessed from a plateau, or invented to complete a triad.
- **The specification's reference case is arithmetic, not a claim of validation.** E1 is worked by
  hand from its masses (`D60 = 2.5756 mm`, `D30 = 0.6658 mm`, `D10 = 0.075 mm` on a measured point,
  `Cu = 34.34`, `Cc = 2.29`); every planned benchmark declares whether it is hand-calculated,
  unit-equivalent or synthetic, and none is described as experimental validation.

#### Particle size distribution (`particle_size_distribution` v1.0.0)

- **A third laboratory procedure, implemented to the specification and ADR recorded earlier today.**
  `src/stratalab/procedures/particle_size_distribution.py` reduces a recorded sieve analysis to a
  gradation curve: percentages on the initial dry mass, cumulative retained, and **two** passing
  bounds per opening whose width is exactly the unrecovered percentage. It is registered in the
  existing procedure registry, so `stratalab calc particle-size-distribution` works through the
  generic command line with no procedure-specific dispatch, serialisation or schema.
- **The unrecovered mass is bounded, never assigned.** The lower bound uses only recovered material
  and the upper bound counts the unrecovered mass as passing; with a closed balance the two coincide
  and the document says so. Percentages are never renormalised onto the recovered mass, and no
  fraction absorbs the difference.
- **Characteristic sizes are read from the curve, never invented.** Linear interpolation in
  `log10(opening)` against linear percent passing; plateau detection precedes the exact-point rule;
  nothing is extrapolated. The upper passing curve reaches a target at a smaller diameter, so it
  yields the **lower** size bound — the reversal is pinned by a case where only one end of a size
  exists and the other is `null`. `Cu` and `Cc` are per-curve indicators, never intervals.
- **Engineering finality is withheld for every result in v1**, including a complete recovery, with
  the five false prerequisites in `blockers` and a `PSD_FINALITY_WITHHELD` note. Withholding never
  rejects a valid calculation: `status` stays `ok`, the classification, curve, bounds, size bounds
  and indicators are all reported, and `acceptance_criterion` records the 1.0 % figure as this
  project's own unresolved policy.
- **Thirty-one diagnostic codes, the thousandths-tolerant comparison and the constants are those of
  the specification**, including the two policy constants that can classify but never grant
  finality. Malformed input is refused with a code and no result; over-recovery is an error, not a
  warning, because the bound interval inverts.
- **A fourth and fifth reference are registered**: `astm-d6913-17-2025` with `clause_review:
  not_reviewed` and the scope of what is *not* implemented spelled out, and
  `das-principles-7e-ch2-gradation` with no section number guessed and its bibliography pending.
- **The verification record is `docs/verification/particle_size_distribution.md`**: the arithmetic,
  the five constructed reference cases A–E, the property tests, the mutation results and an explicit
  statement of what none of it demonstrates. No measured dataset exists in the repository; agreement
  with hand arithmetic proves the arithmetic and nothing else.
- **No existing procedure changed.** Water content and specific gravity sources, tests and CLI output
  are untouched; the only shared-file change is a length-unit helper in
  `src/stratalab/core/units.py`, which previously handled mass only.

### Fixed

#### PSD specification: unrecovered mass is bounded, and a project policy no longer confers finality

- **A review found a real defect in the specification delivered earlier today.** It used
  `P = 100 − cumulative retained` as the passing percentage, which counts all mass that was not
  recovered as finer than the finest sieve, and it defended that as a documented consequence. A
  stated assumption is not a justified one: the size distribution of unrecovered material is not
  measured by a sieve analysis, so no percentage may absorb it.
- **Every passing value is now a bound, and both bounds are reported.** With `Fᵢ` the measured mass
  finer than each opening and `U` the unrecovered mass, `Pᵢ ∈ [100·Fᵢ/M, 100·(Fᵢ + U)/M]`, a width of
  exactly `U/M` at every sieve. The ends are `percent_passing_lower_bound` and
  `percent_passing_upper_bound`; the upper end is numerically the conventional formula. There is
  deliberately no single `percent_passing` field.
- **Finality, acceptability and completeness are three separate findings, and no policy number — and no
  closed balance — grants finality.** The earlier `final` / `provisional` status is withdrawn: it made
  a result final on the strength of a 1.0 % criterion that the same document recorded as an unresolved
  project policy. A result now carries computational completeness (the shared document status), a
  mass-balance `classification` (`complete` / `within_declared_criterion` /
  `outside_declared_criterion`), and an `engineering_finality` that is **withheld for every result in
  v1, including a complete recovery**. Withholding is derived from five prerequisites recorded in the
  result — standard and edition verified, procedural clauses reviewed, reporting-precision method
  verified, independent calculation validated, engineering review authorized — all `false` today, and
  each unmet one appears in `blockers`; the mass balance adds its own blockers
  (`outside_declared_criterion`, `acceptance_criterion_unresolved`) where they apply. A complete
  recovery keeps its `complete` classification and is never downgraded, and no valid input is rejected
  for missing verification: `status` stays `ok` and the numbers are reported. The criterion is recorded
  in `acceptance_criterion` with `provenance: "project_policy"` and a plain-language statement, and a
  `NOTE` (`PSD_FINALITY_WITHHELD`) accompanies every withheld result.
- **Engineering finality now has documented prerequisites instead of an inference.** Closing the balance
  proves that the recorded masses add up; it does not verify the standard, its clauses, the recording
  precision, the interpolation, the arithmetic or anyone's authorization to publish. Each gap is a named
  blocker (`Q11`), so the claim "finality withheld" is inspectable and its removal is a recorded act of
  verification rather than an edit to a threshold. Nothing about cases A–E, the bounds, their
  direction, the `Cu`/`Cc` indicators, the `null` handling or the classification rules changed.
- **The specification quantifies what the old model hid, with five constructed cases.** A 0.50 %
  loss moves `D₁₀` by 12.25 % because the curve is steep there — inside the declared criterion, still
  withheld, and still worth flagging, which is why the criterion comparison and the index sensitivity
  are separate checks. At 5 % the old model's `D₁₀ = 0.075 mm` / `Cu = 34.34` becomes `0.212 mm` /
  `14.05`; at 10 %, `0.370 mm` / `9.32`. At 12 % on a coarse specimen the loss changes *which*
  indices exist at all. For complete recoveries both bounds coincide and the earlier numbers are
  unchanged.
- **A related rule was also corrected.** `D₁₀` on a plateau is no longer reported as a measured
  point: a sieve that retains nothing creates a plateau, and the first matching point is arbitrary.
  Plateau detection now precedes the measured-point rule.
- **The bounds are not measured curves, and they invert when read as sizes.** Both ends are
  arithmetic consequences of the recorded masses, so neither is called "measured" and neither stands
  for the actual distribution; the earlier names (`percent_passing_measured`,
  `…_unrecovered_as_fines`) are retired because the first implied a measurement and the second named
  the assumption the model refuses. A further point was corrected with them: the **upper passing
  bound yields the lower size bound**, because a curve reporting more passing reaches a given
  percentage at a smaller diameter. The first draft of the new table had that backwards; case E's own
  numbers refute it (`D₁₀` has *no lower bound*, since the upper passing curve never reaches 10 %).
  Undefined ends stay `null`, and `Cu`/`Cc` are per-curve indicators rather than interval bounds,
  because a ratio of intervals is not the ratio of its ends.
- **No implementation, procedure, fixture or test was modified.** Specification, ADR `D4.2`, `D4.2a`,
  `D4.2b`, `D4.2c`, `D4.6`, `D4.8`, standards decision `D7`, the standing rule on finality and this
  entry are the whole change. The implementation that followed that review is recorded under Added.

#### Source provenance correction (specific gravity)

- **The textbook mapping for specific gravity was wrong, and the previous report understated what
  the project had.** The procedure cited the chapter-3 weight–volume entry of Das, *Principles of
  Geotechnical Engineering*, 7th edition. Specific gravity is chapter 2, *Origin of Soil and Grain
  Size*, section 2.4, *Specific Gravity (Gs)*, with table 2.4, *Specific Gravity of Common Minerals*,
  which lists quartz at `Gs = 2.65`. That mapping was verified by the project owner from the
  extracted text of their local copy of the book on 2026-12-16; the procedure now cites the
  registry entry `das-principles-7e-ch2`, which records the chapter, the section and the table.
  The chapter-3 entry stays in the registry, where it belongs, for water content.
- **No page number is recorded**, because none has been confirmed directly from the book. The field
  stays absent and is reported as pending. Nothing was filled in to make the record look complete.
- **The quartz reference cases are linked to that table at 1 % and no tighter.** The case computes
  2.6667 against the tabulated 2.65; a test asserts both the agreement and the fact that the claim
  is stated that loosely. The table contributes a corroborating reference value, not the source of
  the benchmark arithmetic.
- **The 2.60–2.90 band now carries its origin** — the interval covering most of the minerals in
  that table — with its role unchanged: a `WARNING`, never a physical limit and never a rejection
  criterion. Cases SG-B8 and SG-B9 still report their values with the flag.
- **Nothing else changed.** No calculation, input contract, diagnostic code, threshold or test
  expectation was altered. All nine reference cases and four document fixtures produce identical
  results, traces and diagnostics before and after the correction, and water-content output stays
  byte-identical. ASTM D854-23 remains `not_reviewed` and `not_verified`: a textbook cross-reference
  never upgrades a normative status.
- **Tests** now number 670, including registry tests for the chapter-2 mapping, a contract test that
  the chapter-3 entry is no longer cited, and benchmark tests that the corroboration invents no page
  and leaves the band a diagnostic.

#### Serialisation hardening (audit follow-up)

- **Non-finite values in calculated results and traces.** `build_output` sanitised the echoed input
  but passed `result` and `trace` through unchanged, so a procedure returning `NaN` or `±Infinity`
  would have made `dump_document` raise. Such a value is now replaced by `null`, reported as
  `RESULT_VALUE_NOT_REPRESENTABLE` naming its path and original category, and the document is
  downgraded to `status: "rejected"` with no result: a calculated number that cannot be written is
  not presented as an engineering value, not even alongside a warning. The CLI takes its exit code
  and its output-file decision from the document's status, so a procedure cannot bypass the policy.
  The serialiser itself is unchanged, and `allow_nan=False` remains the last line of defence.

#### Corrections V1–V3

Post-verification corrections V1–V3. None changes the numeric result of a valid calculation.

- **Oversized integer input.** A mass recorded as a JSON integer literal beyond the IEEE-754 range
  raised `OverflowError` from `float()`, escaping the documented no-raise contract and printing a
  traceback with exit code 1. It is now refused as `WC_VALUE_NOT_REPRESENTABLE` with no result. The
  value is not clamped and no physical mass limit is introduced; ordinary integers and floats are
  unaffected.
- **Non-finite values in the echoed input.** `NaN` and `±Infinity` are not representable in JSON, so
  echoing such an input crashed `dump_document` (`ValueError`) — and, on the rejection path, that
  crash happened before the diagnostics were printed, so the user was told nothing. The output
  document now follows one explicit policy: a non-finite number is never written, the echoed input
  records `null`, and each substitution is reported as the NOTE `INPUT_VALUE_NOT_REPRESENTABLE`
  naming the field. A non-finite calculation field is still refused by the procedure with an `ERROR`
  and no result; a non-finite value in metadata the procedure does not read no longer destroys a
  sound calculation. Diagnostics are now printed before the document is assembled, so no
  serialisation problem can suppress them. `allow_nan` remains `False`.
- **High-water diagnostic boundary.** A specimen that is nominally 100 % computes to
  `100.00000000000004 %` in binary floating point, which previously triggered
  `WC_HIGH_WATER_CONTENT` with a message reading "water content of 100.0% exceeds 100%". The
  comparison now uses the reported value — the same number the message quotes — so a nominal 100 %
  is silent while anything that reports above 100.0 % is still flagged. The zero-water check still
  tests the computed value for an exact zero, because it is a statement about the recorded masses.

#### Corrections C1–C7

Independent review of V1.0 found seven defects. All are corrected here; none changes the numeric
result for a valid input, so this is not a breaking change.

- **Numerical robustness.** An input whose water content overflows double precision (for example
  `m_c = 0`, `m₁ = 1e300 g`, `m₂ = 1e-300 g`) previously raised `ValueError`, contradicting the
  documented no-raise contract, and a large but finite result around `1e30 %` raised
  `decimal.InvalidOperation` while rounding. Both are now reported as `ERROR` diagnostics
  (`WC_RESULT_NOT_FINITE`, `WC_MASS_NOT_REPRESENTABLE`, `WC_REPORTED_VALUE_NOT_REPRESENTABLE`) with
  no result and a clean CLI message. No arbitrary upper limit on water content was introduced:
  genuinely finite values are still computed and rounded.
- **Rounding** now uses a decimal context sized to the magnitude of the value instead of the
  28-digit default, and converts decimal exceptions into `RoundingError` (a `ValueError` subclass).
- **Dispatch.** The CLI invoked a module-level function while ignoring the registry entry it had
  just looked up. It now calls the callable registered for the requested procedure, and the registry
  is typed with the `CalculationFn` protocol instead of `object`.
- **Serialisation** no longer imports the water-content outcome class; it accepts any object
  satisfying the `ProcedureOutcome` protocol. The JSON schema is unchanged.
- **Input unit metadata.** The contract declared the *dimension* `"mass"` where a *unit* belongs.
  It now names the declared unit (`<mass_unit>`) and lists the supported units in the selector.

### Changed

- **Tests** now number 670. New coverage includes synthetic-outcome tests for non-finite values in
  results and traces, and for a procedure attempting to bypass the policy, the two extreme-input
  regressions above, diagnostic boundary tests (75 % and 101 % water content), CLI tests independent
  of the working directory, a cross-process determinism test comparing complete output under
  differing `PYTHONHASHSEED`, a dispatch test proving the registered callable is the one invoked,
  and a serialiser test that uses no concrete procedure type. The specific-gravity suites add unit,
  property, benchmark and CLI coverage, including an exact-rational comparison of the mass balance
  and a cross-check of the temperature correction against an independent published water-density
  relation.

### Verification state at release

| Procedure | Verification | Standard clauses | Human review |
| --- | --- | --- | --- |
| `water_content` | `BENCHMARK_VERIFIED` | `not_reviewed` | pending |
| `specific_gravity` | `BENCHMARK_VERIFIED` | `not_reviewed` | pending |
| `particle_size_distribution` | `BENCHMARK_VERIFIED` | `not_reviewed` | pending |

No procedure is `HUMAN_REVIEWED`: no human review is recorded for any of the three, so
`human_review` is `null` in every contract. `BENCHMARK_VERIFIED` means the procedure reproduces
independently computed reference cases whose arithmetic and provenance are recorded in the
repository; it does not mean a human reviewed the code, and it says nothing about any standard.

The suite at release: 670 tests, 100 % line and branch coverage, with `ruff check`,
`ruff format --check`, `mypy --strict` and a `pytest -W error` run all clean. Those figures were
produced by running the commands locally on 2026-12-16; they are not a CI result.

### Known limitations

- **Water content.** Only the gravimetric relation is implemented. The procedural requirements of
  ASTM D2216 — specimen masses, oven temperature and drying duration, balance accuracy, replicate
  determinations and reporting rules — have **not** been reviewed or implemented. The cited standard
  is recorded with edition status `not_verified` and clause review `not_reviewed`.
- **Specific gravity.** Only the pycnometer mass balance and its temperature correction are
  implemented. The procedural requirements of ASTM D854-23 have not been reviewed, and the standard
  is recorded as `not_verified` and `not_reviewed`. The 2.60–2.90 band is a reporting flag, not a
  physical limit.
- **Particle size distribution.** Only the reduction of recorded masses is implemented; sieve-set
  selection, specimen mass, sieving duration, agitation, overloading limits, balance accuracy,
  drying, replicate determinations, the standard's own mass-balance rule and its reporting tables
  are not implemented. Because the unrecovered mass is not assigned to any fraction, the result is
  a band of two passing bounds rather than a single curve, and every characteristic size is
  reported as a lower and an upper bound, either of which may be `null`. Nothing is extrapolated,
  so a size outside the recorded range is `null`, and a bound that the curve never reaches is
  `null` rather than filled in. Engineering finality is withheld for every result in this
  release. Hydrometer analysis is not part of this procedure, and the cited standard is recorded
  with clause review `not_reviewed`.
- Publication year, publisher, ISBN and page numbers for the Das 7th edition reference are pending
  verification by the project owner and are intentionally absent.
- No user interface, API, database, reporting, or additional procedures in this release, and no
  measured laboratory dataset: no claim of experimental agreement is made anywhere in it.

### Not implemented, by design

Hydrometer (sedimentation) analysis, composite-sieving splits, wash-loss reduction, volumetrics,
Atterberg limits, USCS classification, compaction, permeability, consolidation, shear strength,
reporting, REST API, web interface, database and any AI involvement in numerical results.
