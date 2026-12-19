# M3 — the automated browser run, 2026-12-19

| Field | Value |
| --- | --- |
| Prepared | 2026-12-19 |
| Method | **M3** only: an automated browser driving the application over HTTP |
| Code under test | `bc102b3ff5454198c3e08e47e1e8cbbc26ef627c`, branched from `main` at `d62d98920feeeb49003db3e7c29515219e0634d4` |
| Workflow run | [`50508874050`](https://github.com/amirwf3-pixel/StrataLab/actions/runs/50508874050) — event `push`, conclusion `success`, six jobs |
| Re-runs | the same suite also ran green at `4177fb8` and at `cc7c7cb` (`50509465056`, `50509965062`), the two documentation commits on this branch; no application code differs between them, so the results above apply unchanged |
| Browser jobs | `Browser chromium (Playwright)` — 21 passed; `Browser firefox (Playwright)` — 21 passed |
| Chromium | `161.0.8219.4`, headless, Linux, device pixel ratio 1 and 2 |
| Firefox | `162.0.1`, headless, Linux, device pixel ratio 1 and 2 |
| Driver | Playwright `1.66.1`, Python `3.12.16` on `ubuntu-latest` |
| Server | `gunicorn -c gunicorn.conf.py wsgi:application`, `STRATALAB_BIND=127.0.0.1:<free port>`, one worker, two threads |
| Harness | `tests/browser/` — `pytest -m browser`, `BROWSER=chromium` or `firefox`; the module skips when the `browser` extra is absent |
| Artifacts | `browser-chromium` 6 999 668 bytes, `browser-firefox` 7 587 111 bytes, retention 14 days |
| M4 | **not performed**, and nothing here substitutes for it |

## 1. Why this run exists

No browser binary could be installed in the environment that wrote and tested this code, so M3 had
never been executed; every earlier statement about the interface rested on HTTP responses, source
reading and a DOM implementation. The browser belongs in CI, where the binaries can be installed, so
the suite and its job were added and the run above is the first evidence of what an engine actually
does with the pages.

## 2. What was run — the sixteen scenarios

| # | Scenario | Test in `tests/browser/test_browser_ui.py` | Result |
| --- | --- | --- | --- |
| 1 | All four pages load | `test_all_four_pages_render_with_a_single_main_region` | passed (both) |
| 2 | Skip link hidden, visible on focus | `test_the_skip_link_is_hidden_until_it_takes_focus` | passed (both) |
| 3 | Activating it moves focus to `main` | `test_activating_the_skip_link_moves_focus_into_the_main_region` | passed (both) |
| 4 | Keyboard reaches every control | `test_keyboard_navigation_reaches_every_control` | passed (both) |
| 5 | Focus indicators are visible | `test_focus_indicators_are_visible` | passed (both) |
| 6 | Labels, hints, messages and invalid states | `test_a_label_names_its_control_and_the_hint_stays_out_of_it` | passed (both) |
| 7 | Sieve rows added and deleted | `test_sieve_rows_can_be_added_and_deleted_in_the_browser` | passed (both) |
| 8 | Row ids, names and error links after changes | `test_dynamic_rows_keep_ids_names_and_error_associations`, `test_a_forged_sieve_value_is_reported_on_its_own_row` | passed (both) |
| 9 | No duplicate ids or dangling references | same two tests, plus `test_no_page_renders_an_id_twice` in the web suite | passed (both) |
| 10 | `°C` renders as the character | `test_the_degree_symbol_is_the_character_not_the_entity` | passed (both) |
| 11 | Refused unit and validation states | `test_a_refused_unit_marks_the_selector_and_shows_the_message`, `test_an_impossible_calculation_is_refused_and_says_so` | passed (both) |
| 12 | Result tables expose header semantics | `test_result_tables_expose_scoped_column_headers` | passed (both) |
| 13 | Print styles produce a usable layout | `test_print_styles_produce_a_usable_page` | passed (both); the PDF is written by Chromium only |
| 14 | Responsive layout at 360 / 768 / 1280 | `test_no_page_overflows_horizontally_at_a_test_viewport[360|768|1280]`, `test_a_hidpi_viewport_does_not_overflow` | passed (both) |
| 15 | No horizontal overflow | same tests: `scrollWidth - clientWidth <= 1` on every page at every width, at ratio 1 and 2 | passed (both) |
| 16 | Download and error flows | `test_the_json_download_and_the_error_pages_work_in_the_browser` | passed (both) |

Three further tests support the same ground: `test_a_browser_form_submission_is_accepted` (the
submission is served, not refused), `test_the_interface_works_without_javascript` (a full calculation
with scripting disabled) and the id/reference invariant checks run inside the page.

## 3. Two defects this run found, and their fixes

Both were invisible to the HTTP tests, to the DOM-level tests and to source reading.

**1. No calculation could be run in a browser at all.** Every form submission was answered with the
application's own `403 Submission refused` page. Fetch replaces a request's origin with `null` when
the referrer policy forbids a referrer, and every response here carries `Referrer-Policy: no-referrer`,
so Chromium and Firefox posted the interface's own forms with `Origin: null`; the cross-origin guard
read that as another site. The CLI and the test client send no `Origin` header, so nothing caught it.
Fixed by judging a null origin with the browser's own Fetch Metadata header: `Sec-Fetch-Site:
same-origin` is accepted, anything else is still refused. A page on another origin cannot set that
header, and a client that forges it could already omit `Origin` entirely — which this guard has always
allowed — so the exposure is unchanged. Pinned by two tests in `tests/web/test_web_response_policy.py`.

**2. The particle-size page scrolled sideways by 46 px at 360 px.** The two visually hidden header
cells added in PR #10 are absolutely positioned, and no ancestor of the table was a containing block,
so their static position placed them in document space outside the table's own scroll container, where
they widened the page. Fixed by making `.table-scroll` the containing block. Found by the 360 px check
in both engines; pinned by the browser suite.

## 4. Artifacts

The suite writes into `tests/browser/artifacts/`, which the job uploads. The names are fixed by the
tests: `skip-link-focused.png`, `skip-link-activated.png`, `focus-ring.png`,
`validation-refused-unit.png`, `sieve-rows-after-add-and-remove.png`, `temperature-unit.png`,
`print-layout.png` and `print-layout.pdf` (Chromium), twelve `viewport-<width>-<page>.png`,
four `viewport-360-dpr2-<page>.png`, `no-javascript-result.png`, `not-found.png`,
`water_content-result.json`, `environment.txt` and `server.log`.

**These images were not opened.** The host GitHub serves artifacts from is not reachable from the
environment that wrote this record, so the sizes above are the whole of what is known about them here.
Nothing in this record rests on a screenshot: every pass condition above is a browser-computed value —
a bounding box, a computed style, a focus owner, a table's cells, a downloaded file.

## 5. What this run does not establish

- **No assistive-technology result of any kind.** How a screen reader announces a label, a
  described hint, an invalid field, a scoped table header or a renumbered row is untested; that is M4.
- No visual judgement: contrast *perception*, font rendering, the look of the focus ring, or whether a
  screenshot looks right. Contrast is asserted from declared colours by `tests/web/test_contrast.py`,
  not measured from pixels.
- No 320 px width, no 400 % zoom, no Safari, no mobile device, no touch input, and no screen larger
  than 1280 CSS px.
- No genuine user input for the *unparsable number* state: a conforming `input[type=number]` cannot
  hold text, so the browser tests reach the server's message only through a deliberately altered
  field, which the test says.
- No load, concurrency or long-session behaviour.

## 6. Gate position

Unchanged. This is evidence, not a decision: `D-7` still needs an owner and a dated M4 pass before any
wording may cite one, `M4` is pending, no launch gate is closed, and no page claims conformance to
anything. The M4 checklist that would produce the missing half is
[`m4-manual-at-checklist.md`](m4-manual-at-checklist.md); the steps it follows are §4.7 of
[`browser-and-at-verification-plan.md`](browser-and-at-verification-plan.md).
