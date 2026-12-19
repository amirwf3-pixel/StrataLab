# Browser and assistive-technology verification plan — `M3` and `M4`

**Status: a plan. Nothing in it has been executed.** As at 2026-12-17 no browser, no automated browser
suite and no screen reader exists in the environment that wrote this file, and none was run. Where this
document says "pass", it means "what a pass would have to show", not "it passed".

| Field | Value |
| --- | --- |
| Prepared | 2026-12-17 |
| Against `main` | `3a462e7815cd4c4a9e29235137edf7c1edd12ef4` |
| Methods it plans | **M3** (automated browser, Playwright, headless Chromium plus one Firefox run, viewports 360 / 768 / 1280 CSS px) and **M4** (manual assistive-technology pass, keyboard only, NVDA or VoiceOver) |
| When it runs | Phase 1 for M3 and the phase's exit for M4, per roadmap §11 Phase 1 acceptance criteria 3, 4, 5, 6, 7, 8 |
| Gates it feeds | `D-7` (statement wording may cite a dated pass), `U-5` (chart labels at 360 px), `U-11` (browser matrix), and the `/accessibility` route's precondition |
| What it cannot establish | conformance to WCAG, an accessibility audit, laboratory or numerical correctness, or how any other browser or AT combination behaves |

## 1. First, a naming correction worth making

The instruction that commissioned this plan called it "the M4 browser test plan". In this repository
those are two different methods with two different artefacts, and conflating them would produce a
record that overstates what was done. Roadmap §2.3:

- **M3** is the *browser* method: an automated Playwright run at three fixed viewports, Chromium plus
  one Firefox job, with traces and screenshots as the artefact. It proves layout, focus movement,
  target size in CSS pixels and console cleanliness — things no unit test can.
- **M4** is the *assistive-technology* method: a manual, keyboard-only pass with a real screen reader
  (NVDA on Windows or VoiceOver on macOS), recorded in `docs/verification/` with the AT, browser and
  version named. It proves that an announcement is actually heard.

So this plan covers **both**, and every step below is labelled with the method that would produce its
evidence. A step labelled M4 matters: **only a human at a machine with a screen reader can produce it.**

## 2. What the environment that wrote this plan could and could not do

| Capability | State on 2026-12-17 | Consequence |
| --- | --- | --- |
| Python 3.11 + full test suite | **available** | `pytest`: 759 passed; the M1/M2 half of the evidence is current |
| Gunicorn 23 and `curl` | **available** | the deployment smoke check was re-run locally (§5.4); this is not M5 and not a browser |
| Playwright and a browser binary | **absent** — `import playwright` fails, no `chromium`, `google-chrome` or `firefox` on the image, and browser downloads come from a CDN this sandbox cannot reach | **no M3 step was executed** |
| A screen reader | **absent** — headless Linux, no AT, no audio | **no M4 step was executed** |
| A display server | **absent** | no visual inspection of any rendered page by this agent, ever |

That is why the roadmap schedules M3 into CI and M4 onto the operator's machine.

**The table above is a snapshot of the authoring environment on 2026-12-17 and is left as written.** Its
first row was resolved on 2026-12-19 by putting the browser where a browser can exist: the `Browser
(Chromium, Firefox)` job runs the suite on a GitHub runner, and the run is
[`50508874050`](https://github.com/amirwf3-pixel/StrataLab/actions/runs/50508874050), recorded in
[`m3-browser-run-2026-12-19.md`](m3-browser-run-2026-12-19.md). The screen-reader row did not change:
M4 belongs on a machine with an operator, and has not been performed.

## 3. The matrix to run

| Axis | Values |
| --- | --- |
| Pages | `/` (catalogue), `/water-content`, `/specific-gravity`, `/particle-size-distribution`, one `404` and one `413` page |
| Viewports (M3) | 360, 768, 1280 CSS px wide, at device pixel ratio 1 and 2 |
| Browsers (M3) | headless Chromium (every viewport), one Firefox run at 360 and 1280 |
| States per procedure page | pristine form; validation error (empty and malformed fields); a successful result; the result reached with JavaScript disabled |
| Keyboard paths (M3 + M4) | skip link → navigation → form → submit → result → download |
| AT combinations (M4) | **one** combination, named in the record — e.g. NVDA 2026.x with Firefox on Windows, or VoiceOver with Safari on macOS. Two are not required; one is honest and sufficient for `D-7`'s "dated pass" |

## 4. Steps

Each step has an exact action, the evidence it produces, and the condition that counts as failure.
A step is only "done" when its evidence is attached to the record.

### 4.1 Responsive layout (M3)

| # | Action | Pass condition |
| --- | --- | --- |
| 1 | Load every page at 360, 768 and 1280; screenshot each | no horizontal document scrollbar at any width (`document.documentElement.scrollWidth <= clientWidth`) |
| 2 | At 360, open the PSD page with 8 sieve rows and submit | the sieve table scrolls inside its own container; the page itself does not scroll sideways |
| 3 | At 360 and 768, tab through the whole catalogue | the header does not cover the focused element (SC 2.4.11); nothing is clipped |
| 4 | At 360, check the chart's labels | labels are legible and not overlapping; effective label size ≥ 11 CSS px (resolves `U-5`) |
| 5 | Zoom the browser to 200 % at 1280 | no content lost; no two-dimensional scrolling of the page (SC 1.4.4, 1.4.10) |

### 4.2 The three workflows (M3, and the numbers checked against the documents)

| Workflow | Input to use | Expected | What the browser adds |
| --- | --- | --- | --- |
| Water content | `g`, container `40`, container + moist `115`, container + dry `100` | `25.0 %`, reported to one decimal, with the relation and intermediate values shown | the result renders, the heading receives focus, the document downloads |
| Specific gravity | dry soil `50 g`, pycnometer + water `150 g`, pycnometer + soil + water `181 g`, 20 °C | `2.6316` at 20 °C, correction factor `1.0000` | the temperature field and the optional moisture route render and validate |
| Particle-size distribution | 5 sieves, total mass 1000 g, complete recovery | cumulative and passing percentages consistent with `passing_upper = 100 − cumulative`; band `well graded`-style summary shown as the class the engine returns | the table renders at all three widths, and the chart draws both bounds |

The numbers themselves are M1 evidence (the engine's tests and
[`docs/verification/gui_acceptance_test.md`](gui_acceptance_test.md), which records three hand-run
scenarios as **user-reported** observations). M3 does not re-derive them; it confirms that the same
numbers reach the screen.

### 4.3 Validation and error states (M3)

| # | Action | Pass condition |
| --- | --- | --- |
| 1 | Submit each form empty | a styled error page or error summary; status `200` for an invalid *form* per ADR 0007, with the fields marked; no traceback, no framework page |
| 2 | Enter text in a numeric field and submit | a form-level `role="alert"` appears; the message names the field; the invalid value is retained |
| 3 | Enter a physically impossible combination (e.g. dry mass greater than moist mass) and submit | the engine's refusal is rendered as the site's own page, not a `500` |
| 4 | Request a path that does not exist | the site's `404` page, with the site's header and navigation, status `404` |
| 5 | Send `PUT` to a procedure page | `405` with `Allow` intact, rendered as the site's page |
| 6 | Submit a body over 1 MiB | the styled `413` page; the browser shows no partial form state |
| 7 | Disable JavaScript and repeat one full workflow | the calculation completes and the result renders — the interface is server-rendered and must not depend on the script |

### 4.4 Report and download behaviour (M3)

| # | Action | Pass condition |
| --- | --- | --- |
| 1 | Submit a calculation with the JSON route | a file downloads with an attachment filename derived from the procedure |
| 2 | Re-request the same URL by `GET` | it is not a cached result and not a shareable result page; the route is `POST`-only |
| 3 | Inspect the response headers in the browser's network panel | `Cache-Control: no-store`, `X-Robots-Tag: noindex`, `Content-Disposition: attachment` on the download; the policy headers on the page |
| 4 | Open the downloaded JSON | it parses, and the values match what the page showed |
| 5 | Check the browser console on every page | no CSP violation, no JavaScript error, no mixed-content warning |

There is no PDF report, no server-side file, and no history: the download is generated in the response
from the same submission. A step that appears to show a saved report is a defect.

### 4.5 Keyboard navigation and visible focus (M3, with the announcement half in M4)

| # | Action | Pass condition |
| --- | --- | --- |
| 1 | Start at the address bar, press Tab once | a skip link appears first and becomes visible on focus |
| 2 | Activate the skip link | focus moves to the main region, not merely the viewport |
| 3 | Tab through a procedure form | every control is reachable in reading order; the focus indicator is visible on every one (the contrast of the ring is *not* measured by any test in this repository — record what is seen) |
| 4 | Submit an invalid form | focus lands on the error summary; each summary link moves focus to its field, and the sticky header does not cover it |
| 5 | Submit a valid form | focus lands on the result heading |
| 6 | Using the keyboard only, download the JSON | the download is reachable and its trigger has an accessible name |
| 7 | Shift+Tab back through a page | focus order is the reverse of the forward order, with no trap |

### 4.6 Basic accessibility checks that do not need a screen reader (M3, with M2 corroboration)

| # | Check | How | Pass condition |
| --- | --- | --- | --- |
| 1 | Landmarks and headings | browse the accessibility tree in the browser's inspector | one `main`, one `h1` per page, headings not skipped |
| 2 | Form labelling | inspect each input | every input has an accessible name; hint and error text are associated (`aria-describedby`), not merely adjacent |
| 3 | Table semantics | inspect a result or sieve table | `<caption>`, `scope="col"` on headers, no layout tables |
| 4 | Target size | measure at 360 px | no interactive target below 24 × 24 CSS px except links inside a sentence |
| 5 | Colour is not the only signal | inspect the error state | the error carries text and an icon or prefix, not just red |
| 6 | Contrast of what is rendered | browser inspector, computed styles | the values match the declared tokens (contrast itself is asserted by `tests/web/test_contrast.py` from the source; the browser step only confirms nothing overrides them) |

### 4.7 The manual assistive-technology pass (M4) — the only step that produces M4 evidence

Run once, recorded in full, with versions named. Keyboard only; no mouse; screen reader on.

| # | Action | Pass condition |
| --- | --- | --- |
| 1 | Start the screen reader, open `/` | the page title and the main heading are announced once; the page is not re-announced on every element |
| 2 | Tab to the skip link and activate it | the skip link is announced with its text, and the destination is announced after activation |
| 3 | Navigate a procedure form | each field's label, hint and any error are announced together, in that order |
| 4 | Submit the form empty | the error summary is announced as an alert, and its links are reachable and announced with their target |
| 5 | Submit a valid calculation | the completion is announced; the result heading is announced; the result is reachable without re-reading the form |
| 6 | Read the result with the screen reader's table commands | the table's caption and headers are announced with the cells |
| 7 | Trigger the JSON download | the trigger is announced by name, and the browser's download behaviour is described |
| 8 | Record: AT name and version, browser name and version, OS, date, and the result of each line above | the record exists in `docs/verification/`, dated, with no claim beyond the combination used |

### 4.8 What must be recorded

One record per run, appended to `docs/verification/`, containing: date; commit; the AT/browser/OS
combination with versions; every step number above with pass or fail; a screenshot for each M3 viewport;
the browser console output; and an explicit list of what was **not** covered. Two rules from the
roadmap's own method rules apply: screenshots are never accepted as accessibility proof, and a manual
pass is evidence of *that* pass on *that* combination, not a general statement about accessibility.

## 5. What is already covered, so the plan is not double work

| Evidence | Method | State | Covers |
| --- | --- | --- | --- |
| 759-test suite, coverage 99 % | M1 | green at `3a462e7` | routes, status codes, headers, caching, error pages, the engine, the serialiser |
| `tests/web/test_contrast.py` | M2 | 6 passed | every declared text and non-text pair against its threshold |
| Response-policy tests | M1 | green | `no-store` / `noindex` on calculations and errors; CSP present |
| Local Gunicorn smoke run, 2026-12-17 | M1-adjacent | re-run, output in [`deployment.md`](../operations/deployment.md) §11 | that the server serves the pages and a calculation — not that a browser renders them |
| [`gui_acceptance_test.md`](gui_acceptance_test.md) | user-reported manual | 3 scenarios, 2026-12-17 | that a person used the interface — **not** a browser-matrix or AT record |
| `tests/browser/`, 21 tests × 2 engines | M3 | green in CI, run `50508874050` at `bc102b3` | §4.1–§4.6 for Chromium 161 and Firefox 162 at 360/768/1280 px and at ratio 2 — see [`m3-browser-run-2026-12-19.md`](m3-browser-run-2026-12-19.md) |

## 6. Blockers and who can clear them

| Blocker | Who | Why the agent cannot |
| --- | --- | --- |
| ~~Install Playwright and a browser, add the CI job~~ — **cleared 2026-12-19** | — | the job now exists in `.github/workflows/ci.yml` and the binaries are installed by `playwright install --with-deps` on the runner; the run is [`50508874050`](https://github.com/amirwf3-pixel/StrataLab/actions/runs/50508874050) |
| Run the M4 pass | the owner, at a machine with NVDA or VoiceOver | a screen reader, audio output and a display are all absent here; no agent can hear an announcement |
| Record the pass, and only then let `D-7` wording cite it | owner | naming a pass that did not happen would be a false record |

The first blocker is cleared: `M3` has been performed, in CI, in two engines, and its record is
[`m3-browser-run-2026-12-19.md`](m3-browser-run-2026-12-19.md). The second is not. The position that
remains true is therefore narrower than when this plan was written, and just as strict:

- **no assistive-technology verification of this interface has been performed**, and no page may say
  otherwise;
- `M3` evidence is evidence about two browsers on Linux at 360–1280 CSS px, not about assistive
  technology, not about 320 px or 400 % zoom, and not about accessibility in general;
- `D-7` wording still cannot cite a pass that has not happened. [`m4-manual-at-checklist.md`](m4-manual-at-checklist.md)
  is the short form of §4.7, ready for whoever can run it.
