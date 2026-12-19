# Launch readiness and Go/No-Go — internal AI-assisted assessment

> **Superseded on two points — 2026-12-17.** [`launch-gate-reconciliation.md`](launch-gate-reconciliation.md)
> corrects this record in two places and leaves the rest standing. (1) This record says the *software*
> was ready for publication; it was not — at `9e63f68` the interface's input borders measured 1.58 : 1
> against a 3 : 1 non-text-contrast requirement, the chart axis 2.45 : 1, and the smallest supporting
> text 4.04–4.30 : 1 against 4.5 : 1, all computed from the declared colours and all named as blocking by
> risk `R3` in the roadmap. **All four were remediated in `15dfeb0`**, and the current values are in the
> reconciliation §2.5. (2) This record's §11 condition 1 offers the owner the option of recording
> that their jurisdiction requires no legal content; that option is withdrawn, because Phase 0
> criterion 3 requires the text to be supplied and reviewed, and no self-certification discharges it.
> The verdict in §11 is therefore replaced by the reconciliation's **NO-GO**, and its statement that
> `D-7` is an input the assessment lacked is corrected there: `D-7` gates publishing an accessibility
> statement, not opening the service.

**Assessment type: internal, AI-assisted. Not independent human approval, not legal advice, not a
certificate of conformity.** Performed by the Arena agent at the Product Owner's direction, with the
project manager (ChatGPT) coordinating the mission. No named human reviewer, adviser, laboratory or
certifying body has examined this repository, and nothing in this document may be read as though one
had. Every place where a human signature would ordinarily appear is marked as absent.

| Field | Value |
| --- | --- |
| Date | 2026-12-17 |
| Assessed commits | code `5a71be9`, record `0d8ec3f` on `arena/ee58377d-stratalab` from base `091e5d5`; merged to `main` as `6f92da0` |
| Release under assessment | the `v0.1.0` pre-release, **unchanged and untouched** |
| Scope | the whole repository: engine, procedures, CLI, web interface, tests, CI, packaging, governance documents, deployment files |
| Method | read the code and the documents; run the suites; probe the live application; run the server the deployment notes describe; build the wheel and the image recipe |
| Verdict | **CONDITIONAL GO** — see §11 |

**Historical snapshot — 2026-12-17:** at the time of this assessment, a browser or screen-reader
pass had not been performed. A hosted deployment, any account, domain or certificate configuration, an
external penetration test, a legal review, an ASTM clause review, an independent numerical
verification, and a review by a human other than the owner's own reading also had not been performed.
Section §3.4 records the limits on what could be claimed at that time. The M3 browser status was later
updated on 2026-12-19 below; M4 remains not performed.

### Dated correction — 2026-12-19: M3 browser verification

**M3 was completed through PR #11.** CI run [`50508874050`](https://github.com/amirwf3-pixel/StrataLab/actions/runs/50508874050) used Playwright 1.66.1 with Chromium 161.0.8219.4 and Firefox 162.0.1; **21 tests passed in each browser**. Responsive widths of 360, 768 and 1280 CSS pixels were tested, including device pixel ratio 2. The recorded evidence is in [`m3-browser-run-2026-12-19.md`](../verification/m3-browser-run-2026-12-19.md). This is browser verification only: **M4 screen-reader/manual assistive-technology testing remains NOT PERFORMED**. This correction does not claim accessibility conformance, change any gate, or change the NO-GO verdict.

## 1. Why this assessment exists, and what it replaces

The Phase 0 record required the route contract to be approved and frozen "by a named person (M6)".
That reviewer was never named and no review record exists; the requirement had become the single
largest governance blocker in the project, and it could not be satisfied by any amount of work in
this repository.

The owner has now directed that the M6 review be carried out as an **internal, AI-assisted technical
assessment** by the project manager and the Arena agent, that no external human reviewer be sought,
and that the absence of an external human signature is not, by itself, a blocker. That direction is
recorded here as the owner's decision. It changes *who* performs the review and *what evidence* the
review leaves behind; it does not remove the review itself, and it does not convert an AI-assisted
assessment into independent approval.

Consequently the review-path vocabulary in this repository changes as follows, and only as follows:

| Item | Before | Now |
| --- | --- | --- |
| M6 reviewer | a named external human, unnamed, blocking | an internal AI-assisted assessment, recorded in this document; **no external human is sought** |
| Evidence of review | a named reviewer's sign-off | this document: what was read, what was run, what was found, what was fixed, what remains |
| Phase 0 criterion 4 | unreachable | reachable: the route contract has been examined here (§7); the **freeze** and the acceptance remain the owner's act |
| Claims about this product | "no independent human review has been carried out" | unchanged and still true; the README and pages keep saying so |
| ADRs 0006–0009 | would be accepted by the reviewer | **remain `proposed`**; nothing in this assessment accepts them |

## 2. Verified repository state

Read from `git` and the GitHub API on 2026-12-17, not from earlier reports:

| Fact | Value |
| --- | --- |
| Branch | `arena/ee58377d-stratalab`, based on `main` at `579b403` |
| Head before this mission | `091e5d5` — "docs: add M6 route contract review package" |
| `origin/main` | `770e4ba` when the assessment began; the branch was 18 commits ahead then and 21 at merge |
| Pull request | **#3** — open and **draft** when the assessment began (9 files, 0 reviews, 0 comments); marked ready, then **merged** into `main` as **`6f92da0`** with 21 commits and 25 files changed |
| CI at `091e5d5` | green: push run `50095275820`, pull-request run `50095284305`, 3 Python versions each |
| CI for this change | green: push `50098583535`, pull request `50098604027` at `0d8ec3f`; merge commit `6f92da0` on `main` run `50099042213` — 3 Python versions **and** the container job, every time |
| Tag `v0.1.0` after the merge | still `035e973`, release still a pre-release published 2026-12-16T21:20:51Z — unchanged |
| Release | tag `v0.1.0` → `035e973`, pre-release published 2026-12-16T21:20:51Z — untouched by this mission |
| Version in the package | `0.1.0`, deliberately not changed: a launch does not rewrite a published pre-release |
| Governance | Phase 0 criteria 1–4 not met, 5 partially met; Phase 1 unauthorised; ADRs 0006–0009 `proposed`; blockers `B1`–`B14` unmet |

Two statements in earlier reporting were re-tested rather than trusted: PR #3 is indeed still a
**draft** (so merging it requires marking it ready), and no review or comment of any kind exists on
it.

## 3. Engineering audit

### 3.1 What was executed

All runs are on this checkout, Python 3.11.2, in an isolated environment, with `PYTHONPATH=src` and
the package installed; CI runs the same commands on 3.11, 3.12 and 3.13.

| Check | Command | Result |
| --- | --- | --- |
| Test suite | `pytest -q` | **752 passed**, 0 failed, 0 skipped |
| Coverage | `coverage run -m pytest` | **99 %** of 1 844 statements, **0 statements missed**, one partial branch; floor is 95 % |
| Lint | `ruff check .` | clean |
| Format | `ruff format --check .` | 76 files already formatted |
| Types | `mypy` (strict, `src` only) | clean, 24 source files |
| Wheel | `python -m build --wheel` | builds; contains the templates, static files and `error.html`; excludes the deployment files |
| Dependency audit | `pip-audit -r requirements-deploy.txt` | **no known vulnerabilities** in the resolved set (Flask 3.1.3, Werkzeug 3.1.9, Jinja2 3.1.6, Pint 0.25.3, Gunicorn 23.0.0, MarkupSafe 3.0.4, itsdangerous 2.2.0, click 8.5.1, blinker 1.9.0) |
| CLI determinism | two runs of the same fixture | byte-identical output |
| Server | `gunicorn -c gunicorn.conf.py wsgi:application` | serves pages, headers, 413 and 405 as intended (§3.3) |

CI status for the commits this document accompanies is recorded in §12.

### 3.2 What was examined, and what was found

- **Water content.** `tests/fixtures/wc_g_basic.json` reports `reported_percent` **25.0** from a raw
  `24.999999999999996`; the raw float is carried alongside the rounded value, as designed. The
  diagnostic `WC_STANDARD_CLAUSES_NOT_REVIEWED` is emitted on every run and the output says the
  procedural requirements of the cited standard have not been reviewed. No defect.
- **Specific gravity.** `sg_oven_dry_g.json` reports **2.67** at 20 °C with a correction factor of
  `1.0`, and both water densities, so the correction is recomputable from the document. The `moist`
  route and the temperature bounds are covered by the suite. No defect.
- **Particle size distribution.** `psd_case_d_material_loss.json` reports a 90 % recovery and 10 %
  unrecovered, with a passing band whose width is the unrecovered mass, `d10`/`d30`/`d60` as **bounds**
  rather than single values, an acceptance criterion whose `adopted_by` is `null` with
  `provenance: project_policy`, and `PSD_FINALITY_WITHHELD`. Finality is withheld for every result in
  the release. No defect; the withheld state is the correct behaviour and the copy says so.
- **Units and edge cases.** The engine converts through `pint` and the document records the units
  used; out-of-range temperature is refused rather than extrapolated; an unparsable value is refused
  before the engine is called (and the start page now says exactly that, see `CR-W-06`).
- **Determinism.** Repeat runs are byte-identical; no clock, no randomness, no I/O in the calculation
  path, and the meta tests enforce that purity.
- **Consistency across surfaces.** The web layer imports only the registry and the serialiser — the
  layering test passes — and the same `build_output` produces the CLI document and the download. A
  form submission was compared with the CLI document for the same input: identical values, identical
  diagnostics.
- **Route and method matrix.** `/`, the three procedure pages and `/static/*` answer `GET`; form pages
  answer `POST`; the download answers `POST` only; `HEAD` mirrors `GET`; `OPTIONS` answers with
  `Allow`. The reserved contract targets — `/about`, `/legal/*`, `/accessibility`, `/robots.txt`,
  `/sitemap.xml`, `/favicon.ico`, `/livez`, `/readyz`, `/status`, `/api/v1/calc/<slug>` — are not
  implemented and answer the unmatched fallback (`404`, `no-store`, `noindex`), which is exactly what
  the contract requires of a path with no rule.
- **Input handling.** A 2 MB body is refused by the 1 MiB cap; a 4 000-row sieve form (117 KiB)
  computes in about 0.2 s and returns 31 KiB; there is no row cap, and the request-size cap is the only
  bound.
- **Scientific scope.** No hydrometer, no Atterberg limits, no USCS classification, no ASTM clause
  text, no claim of a clause-level relationship: `not_reviewed` is carried per procedure and rendered.

### 3.3 Defects found, and what was done about them

Priority order as the brief requires: engineering correctness, then security and privacy, then
stability, then production configuration, then usability, then documentation.

| # | Defect | Evidence | Fix | Commit |
| --- | --- | --- | --- | --- |
| 1 | **No security headers at all** on any response | probe: no `X-Content-Type-Options`, `X-Frame-Options`, CSP, referrer policy | one `after_request` policy applied to every response | `c1387ba` |
| 2 | **Calculation responses were cacheable**, carrying submitted laboratory data; no indexing rule on results | probe: result pages had no `Cache-Control` | `no-store` + `noindex` on anything with submitted data, an error or no matched rule; public pages `public, max-age=300` and indexable | `c1387ba` |
| 3 | **Framework error pages**: 413, 405 and 500 fell through to a bare HTML page with no site chrome | probe: 2 MB POST returned Flask's default page | styled `error.html` for 400/403/404/405/413/429/500, keeping `Allow` on 405, never echoing the exception | `c1387ba` |
| 4 | **Unhandled exceptions** had no page of their own and no explicit production behaviour | code read | generic 500 page, exception logged server-side only, `debug` off, no `SECRET_KEY` | `c1387ba` |
| 5 | **Cross-origin form submissions were accepted** | code read | `Origin` check on `POST`, same-origin comparison with default-port normalisation; requests without `Origin` unaffected | `c1387ba` |
| 6 | **No proxy awareness**: behind TLS termination the scheme/host were wrong | code read | opt-in `ProxyFix` for one hop, gated by `STRATALAB_BEHIND_PROXY=1` | `c1387ba` |
| 7 | **No production entry point**: a development-server launcher bound to loopback was the only way to serve it | `main()` read | `wsgi.py`, `gunicorn.conf.py`, `requirements-deploy.txt`, `Dockerfile`, `.dockerignore`, deployment notes, CI container job | `5a71be9` |
| 8 | **Public copy asserted a loopback-only server** — false on a host | `templates/base.html` | footer states what holds everywhere; the claim about accounts, database and telemetry is unchanged and still true | `c1387ba` |
| 9 | **"Version 1"** on the start page while the package is `0.1.0` and the release is a pre-release (`CR-W-04`) | claims register | eyebrow reads the version from the installed distribution (`engine 0.1.0`), never a template literal; a test pins it | `c1387ba` |
| 10 | **"the engine, not the form, decides what a valid record is"** overstated the code (`CR-W-06`) | claims register; `forms.py` refuses unreadable values first | replaced with the register's permitted wording | `c1387ba` |
| 11 | **README said "all through one command line"** while an interface exists | README | "the same command line and, optionally, a local web interface" | `c1387ba` |
| 12 | **README sieve example quoted five numbers with no recorded derivation** (`CR-R-13`) | claims register | the numbers were re-derived by running the documented example; the README now says they are what the command prints, at the document's reporting precision, and that the input reproduces them byte for byte | `c1387ba` |
| 13 | **README never mentioned hosting**, so a reader could not tell whether a public instance exists | README | a paragraph pointing at the deployment notes and stating that **no public instance exists** | `c1387ba` |
| 14 | The wheel manifest did not assert the new error template was packaged | CI read | added to the assertion list; verified locally | `5a71be9` |

Every fix carries a test where a test can detect a regression: `tests/web/test_web_response_policy.py`
(15 cases over real requests, including the header set, the cache/indexing split, the error pages, the
origin check, proxy trust, HSTS and the version label) and `tests/web/test_wsgi_entrypoint.py` (the
entry point exports a Flask application; every Gunicorn setting has a usable type; `PORT` is honoured;
bad integer input falls back).

No test was added for a behaviour that already had one, and no test asserts an engineering value by
recomputing it.

### 3.4 Limits of this audit — what may not be claimed

- **Historical statement — 2026-12-17:** no browser was run for this assessment. Responsive layout,
  keyboard order, focus management, contrast and the chart's tick labels at 360 px were not verified
  in that assessment; no Playwright or axe run was performed then. M3 was subsequently completed as
  recorded in the dated correction above. M4 remains NOT PERFORMED; no accessibility conformance claim
  is made, and the reserved `/accessibility` route correctly answers `404`.
- **No hosted deployment was performed**, and no provider's terms were read in this session.
- **No legal review, no ASTM clause review, no independent numerical check** — and the procedures
  continue to say so themselves.
- The dependency audit covers the deploy requirements as resolved on this machine, not every
  transitive combination a host might install.

## 4. Security and privacy findings

| Area | Finding | State |
| --- | --- | --- |
| Transport headers | none sent before this change | fixed: nosniff, `X-Frame-Options: DENY` + `frame-ancestors 'none'`, `no-referrer`, permissions policy, CSP |
| CSP strength | `style-src 'unsafe-inline'` is required by the passing-band plot, which emits its own `<style>` block | accepted for now; the strict strategy is `D-12`, an open decision. Removing the inline block is the change that would allow the stricter value |
| Caching of results | result pages were cacheable | fixed: `no-store` on every calculation response, the JSON download, errors and unmatched paths |
| Indexing | results were indexable | fixed: `noindex` on the same set; public pages deliberately indexable |
| CSRF | no session, no state, no cookie — a forged request can change nothing; it could only make a visitor's browser compute | refused cross-origin submissions; no token added, because there is no session to tie one to |
| Rate limiting | none in the application | open decision `D-10`; the host's edge limit is the only limit, and that is stated in the deployment notes rather than papered over |
| Uploaded data | nothing is stored: no database, no session, no filesystem write | verified by reading the code and by the absence of any write path; results exist only in the responding browser |
| Logs | access log records the request line, not the body | verified in `gunicorn.conf.py`; a host's own proxy may log addresses independently, and the operator's privacy notice must say so |
| Secrets | none required; none stored | deployment notes say not to add any |
| Debug mode | `debug=False` on the launcher; no debugger reachable through the WSGI entry point | verified by test |
| Dependencies | no known vulnerabilities in the resolved runtime set | `pip-audit`, §3.1 |
| Error disclosure | framework pages disclosed exception class names | fixed: generic page, no exception text, no internal path |

## 5. Governance change and its rationale

The only governance requirement removed is the one the owner removed: **a named external human
reviewer**. Nothing else was waived, and no engineering, security, privacy, legal or operational
requirement was traded away to reach a recommendation.

| Document | Change | Why |
| --- | --- | --- |
| this document | new | the assessment record the owner's direction requires |
| [`phase0_decision_record.md`](phase0_decision_record.md) | note on the review path at the head of the review section | criterion 4 must stop pointing at a person who will not be sought |
| [`2027_public_product_roadmap.md`](2027_public_product_roadmap.md) | note at the route-contract gate | the roadmap also names the named-person review as the gate |
| [`m6-route-contract-review-package.md`](m6-route-contract-review-package.md) | status note at the top | the package must not promise a reviewer who will not come |
| [`claims_register.md`](claims_register.md) | the three correction rows record what was corrected and where | a register that still lists a fixed defect as outstanding is itself a defect |
| ADRs 0006–0009 | **no change** | they are proposals outside the owner's direction; accepting them silently would be exactly the kind of governance theatre this mission was asked to stop |

**The M6-equivalent assessment recorded here is incomplete, and is marked so.** Two of its inputs do
not exist: the legal and about content (`D-1`) and the accessibility statement (`D-7`). A review of the
public surface that includes pages which have never been written would be a review of a hypothesis.
The engineering, security, route and claims parts are done and are recorded above; the review as a
whole completes when the owner supplies those inputs or records a decision that they are not needed.

## 6. Triage: A (genuine launch blocker), B (governance overhead), C (owner or external action)

### 6.1 Phase 0 acceptance criteria

| # | Criterion | Class | Rationale |
| --- | --- | --- | --- |
| 1 | no public text claims a capability, standard relationship or status not recorded | **A**, closed here | three claims were wrong (`CR-W-04`, `CR-W-06`, `CR-R-13`) and are corrected; the footer claim that contradicted hosting is corrected. What remains is the register's own review rows, which are accurate as they stand |
| 2 | disclaimer text approved for publication | **C** | the text exists and is linked from the README; whether it is sufficient for a public service in the owner's jurisdiction is a question for the owner and, if the owner wants one, an adviser. No AI assessment can approve legal text, and this one does not |
| 3 | legal and about content supplied and approved | **C** | nothing exists to review: no identification, no contact route, no privacy notice. Only the owner can supply the facts, and their wording is theirs |
| 4 | route contract reviewed and frozen | **B** for the review, **C** for the freeze | the review of the contract against intent, scope and legal gates is performed in §7; the freeze and the acceptance are the owner's recorded act. The external human reviewer was the overhead, not the review |
| 5 | claims register exists and covers every public sentence class | **B** | it exists and covers README, templates, footer, disclaimer and proposed claims; its open rows are honest, and the three correction rows are now closed |

### 6.2 Decisions `D-1` … `D-13`

| Id | Decision | Class | Rationale, and what closes it |
| --- | --- | --- | --- |
| D-1 | operator identity, legal form, jurisdiction, legal pages | **C** | partly answered by the owner (individual, Iran, free, no advertising, no monetisation); the identification and notice text is the owner's to supply, and its sufficiency is not assessed here. **The stated jurisdiction makes the German-law working assumptions in `U-1`/`U-2` inapplicable; what applies instead is a legal question for the owner** |
| D-2 | domain and public name | **C** | a provider subdomain works until it is answered; no code depends on it, because no absolute URL is generated |
| D-3 | hosting platform, region, account holder | **C** for the account, **B** for the platform criteria | the criteria and the recipes are now written down; creating the account is the owner's |
| D-4 | claims register review and exact wording | **B** | the three corrections are made; the register's remaining rows are internal review, not an external gate |
| D-5 | decimal separator policy | **B** | the form accepts a point and says so; whether to accept a comma is a usability decision, not a blocker |
| D-6 | error model and focus management | **B** | errors are now rendered as pages with a link back to the form; a full error summary is an accessibility improvement, not a launch gate |
| D-7 | accessibility target and statement wording | **B** for the engineering pass, **C** for the statement | M3 browser verification is complete (dated correction above); M4 screen-reader/manual assistive-technology testing remains NOT PERFORMED. No statement may be published before the decision; nothing here publishes one |
| D-8 | monitoring owner and alert channel | **C** | a person, not code. For a stateless service the answer may be "the owner, by email", but it has to be written down |
| D-9 | JSON API public at launch | **B** | the download is a document for a submitted form, not an API; the API stays unbuilt, which is the smaller surface |
| D-10 | rate-limit model | **B**, with a **C** dependency | the host's edge limit covers a free tier; an in-application limiter would decide `D-10` by accident, so none was added |
| D-11 | HTTP status semantics | **B** | the application refuses a malformed submission with `400` and re-renders the form; the contract's preferred `200` is a decision, not a defect |
| D-12 | CSP strategy, including the SVG styling approach | **B** | the plot's inline `<style>` forces `'unsafe-inline'` for styles; the strict strategy is a design change, not a launch blocker |
| D-13 | unknown-field policy and `schema_version` default | **B** | the engine's behaviour is defined and tested; the public wording of the policy is documentation, not a gate |

### 6.3 Unknowns `U-1` … `U-12`

| Id | Assumption | Class | Rationale |
| --- | --- | --- | --- |
| U-1 | a commercial entity reachable from Germany operates the service | **C** | contradicted by the owner's stated facts; needs re-scoping by the owner |
| U-2 | German identification duty and GDPR obligations apply | **C** | follows from `U-1`; not assessed, because it is legal advice and outside this document's authority |
| U-3 | the European Accessibility Act does not cover a B2B calculation tool | **B** | with an individual owner and an Iranian jurisdiction the original gate no longer binds; it returns if the product is aimed at EU users |
| U-4 | `input type="number"` accepts a comma inconsistently | **B** | the current hint states the accepted form; a text input with explicit normalisation is the alternative and is not required to launch |
| U-5 | the chart's tick labels are illegible at 360 px | **B** | a legibility question that needs a browser; no browser was run |
| U-6 | one `gthread` process with N threads carries the traffic | **B** | measured at about 40 MiB per worker; sizing is an operational choice with a documented default |
| U-7 | WeasyPrint output is reproducible | **B** | Phase 6b only; there is no PDF pipeline in this release |
| U-8 | three procedures are enough to be worth publishing | **C** | a product judgement for the owner; nothing in the audit bears on it |
| U-9 | English-only text is acceptable for the first audience | **C** | owner's call; it decides the audience and the legal text |
| U-10 | publisher access for edition verification will be available | **C** | without it the standards stay `not_verified` — which is what the pages already say |
| U-11 | the chosen browser matrix matches the audience | **B** | unverified here; needs a browser run |
| U-12 | Playwright fits the CI budget | **B** | no browser job exists yet |

**Counts:** of the thirty items, **one** was a genuine launch blocker (Phase 0 criterion 1, closed by
this change); **seventeen** are governance or documentation overhead that no longer gates a launch;
**eleven** require the owner or an external party (legal text, domain, account, monitoring, audience and
product decisions); and one is closed by an owner decision already given (`D-1`'s product facts).

## 7. Route contract review (the M6-equivalent part)

The contract in [`phase0_decision_record.md`](phase0_decision_record.md) §2.1/§2.2 was compared with
what the application actually serves.

- **Implemented and matching.** `GET /`, `GET|POST /<slug>` for the three procedure pages,
  `POST /<slug>/result.json`, `GET /static/<path>`. `HEAD` consults the `GET` rule; `OPTIONS` answers
  with `Allow`.
- **Policy outcome honoured.** Public informational pages are `public, max-age=300` and indexable;
  calculation responses, the download, every error and every unmatched path are `no-store` with
  `noindex`. This is now enforced by one hook rather than by per-endpoint code, which is the opposite
  of the per-endpoint registry the contract eventually wants (ADR 0006 item 4, a Phase 1 deliverable).
  The *outcome* for every implemented endpoint is correct; the *structure* is deferred with the phase.
- **Reserved targets behave as the contract says they must.** `/about`, `/legal/*`, `/accessibility`,
  `/robots.txt`, `/sitemap.xml`, `/favicon.ico`, `/livez`, `/readyz`, `/status` and the API have no
  rule, so they take the unmatched fallback: `404`, `no-store`, `noindex`. Nothing pretends otherwise,
  and no statement or sitemap is published.
- **Contradiction found and fixed.** The contract requires the public surface to be describable
  truthfully per URL; a footer claiming a loopback-only server made that false on the first public
  page. Fixed in `c1387ba`.
- **Conclusion.** The contract is **reviewable and now reviewed for engineering, security and
  honesty**; it cannot be declared *complete*, because ten of its targets do not exist yet and two of
  its gates (`D-1`, `D-7`) are content the owner has not supplied. **It is not frozen**, and this
  document freezes nothing.

## 8. Remaining genuine blockers

Each is real; none is invented, and none is a restatement of the removed reviewer requirement.

| # | Blocker | Class | Who acts |
| --- | --- | --- | --- |
| 1 | legal/about/privacy/disclaimer content and its approval | **C** | owner (with advice, if the owner wants it) |
| 2 | domain and public name (`D-2`) | **C** | owner |
| 3 | host account, region, and the first deployment with recorded smoke-check output (`D-3`) | **C** | owner |
| 4 | monitoring owner and alert channel (`D-8`) | **C** | owner |
| 5 | the owner's recorded acceptance of this review path and of the route contract's state (`D-4`, criterion 4) | **C** | owner |
| 6 | an M4 screen-reader/manual assistive-technology pass before any accessibility statement (`D-7`) | **B** (M3 browser verification is complete; M4 remains NOT PERFORMED) | next phase |
| 7 | `robots.txt` and `sitemap.xml` before the site is announced to crawlers | **B** (contract targets, Phase 1/3) | next phase |
| 8 | rate limiting, once `D-10` is decided | **B** | next phase |
| 9 | strict CSP, once `D-12` is decided and the plot's inline style is removed | **B** | next phase |

Blockers 6–9 are improvements to a working product; blockers 1–5 are what stands between the product
and a public service that is honest about itself.

## 9. Deployment approach

Recorded in full in [`docs/operations/deployment.md`](../operations/deployment.md). In summary:

- **Shape:** one stateless container or one Python process behind the host's TLS proxy; no database,
  no filesystem, no session, about 40 MiB per worker.
- **Files:** `wsgi.py`, `gunicorn.conf.py`, `requirements-deploy.txt`, `Dockerfile`, `.dockerignore`,
  and a CI job that builds the image and checks it serves a page and a calculation.
- **Free hosting:** the notes give the five criteria a free tier must satisfy and list the categories
  of provider that satisfy them, **without naming a verified one**: no account was created, no terms
  were read, and no claim of availability is made.
- **Owner's exact minimum:** choose the host, create the account, connect the repository, set
  `STRATALAB_BEHIND_PROXY=1` (and `STRATALAB_HSTS_SECONDS` once TLS is confirmed), run the smoke
  check, record the output, then attach a domain when `D-2` is decided.
- **Explicitly not claimed:** no live URL, no certificate, no DNS entry, no cost figure, no
  performance under real traffic.

## 10. What this assessment does *not* license

- It does not license the words "independently reviewed", "verified by a human", "tested by a
  laboratory", "certified", "compliant", "accredited" or "approved" anywhere in this project. The
  package's own banned-vocabulary test still enforces part of that, and the README still says that no
  independent human review has been carried out.
- It does not accept ADR 0006, 0007, 0008 or 0009, and it does not decide any `D`/`U` item the owner
  has not decided.
- It does not declare Phase 0 accepted, does not authorise Phase 1, and does not freeze the route
  contract.
- It does not alter `v0.1.0`, its tag or its release.

## 11. Recommendation

### **CONDITIONAL GO**

**GO on the engineering artefact.** The software is fit to be published: it computes what it says it
computes, it is deterministic, its diagnostics and withheld finality are honest, its outputs are
consistent across the CLI and the interface, it carries a security and caching policy it did not have
this morning, it fails safely and visibly, and its packaging, server entry point and container recipe
are tested by CI. The three public sentences that were false are corrected. Nothing in the scientific
scope was expanded or claimed.

**CONDITIONAL on four things only the owner can do**, all of them recorded, none of them engineering:

1. **Supply or decide the legal and about content** (`D-1`, criterion 3), and record the decision in
   [`legal-content-approval.md`](legal-content-approval.md). If the owner's own reading is that no
   identification or notice is required for a free, individual, non-monetised service in their
   jurisdiction, *that decision is recorded* rather than content being invented here.
2. **Record the acceptance of the amended review path and of the contract's state** (criterion 4,
   `D-4`), so that "internal AI-assisted assessment" is a recorded decision and not an improvisation.
3. **Choose and configure the host and domain** (`D-2`, `D-3`), run the smoke check, and keep its
   output as the deployment record.
4. **Name a monitoring owner** and decide what an outage means (`D-8`).

With those four recorded, this assessment's verdict becomes an unqualified **GO** for a free public
release with no advertising and no monetisation. It would become a **NO-GO** if any of the following
happened: a public page made a claim this repository cannot support; the legal question were resolved
by assumption rather than by decision; a deployment exposed laboratory data through caching, logging
or indexing; or the withheld-finality and `not_reviewed` labels were removed to make the product look
stronger.

## 12. Evidence log

| Evidence | Location |
| --- | --- |
| Local suite, lint, format, types, coverage | §3.1; reproducible with `pytest`, `ruff check .`, `ruff format --check .`, `mypy`, `coverage run -m pytest` |
| Response policy and entry-point tests | `tests/web/test_web_response_policy.py`, `tests/web/test_wsgi_entrypoint.py` |
| Wheel contents | `python -m build --wheel`, plus the CI assertion list (now includes `error.html`) |
| Container path | `Dockerfile`; the CI job `container` builds it, serves it and checks a page and a calculation |
| Server run | Gunicorn 23.0.0 with `wsgi.py` and `gunicorn.conf.py`, §3.3 of the deployment notes |
| Dependency audit | `pip-audit -r requirements-deploy.txt` — no known vulnerabilities |
| CI for this change | the `quality` (3 Python versions) and `container` jobs at `0d8ec3f` (runs `50098583535`, `50098604027`) and on the merge commit `6f92da0` (run `50099042213`), all successful |
| Not available as evidence | any hosted URL, any browser run, any human review, any legal opinion |

This assessment is complete as an engineering and governance record and **incomplete as an M6
review** for the reason given in §5: two of its inputs do not exist yet. It is committed with the
change it describes and is superseded, never silently amended, by any later assessment.
