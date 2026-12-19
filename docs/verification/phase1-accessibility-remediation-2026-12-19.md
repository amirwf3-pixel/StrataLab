# Phase 1 source-level accessibility remediation — 2026-12-19

| Field | Value |
| --- | --- |
| Prepared | 2026-12-19 |
| Base | `main` at `e9cfd3650f6491c0467e58a4bec19caf4f157d6e` |
| Scope | The six source-level findings carried over from the interface audit; markup, stylesheet and the progressive-enhancement script only |
| What it establishes | What the rendered HTML now contains, and what the script does to it |
| What it does **not** establish | That any assistive technology behaves as intended. This record reads rendered HTML; it says nothing about announcements. `M3` has since been performed in CI — see [`m3-browser-run-2026-12-19.md`](m3-browser-run-2026-12-19.md) — and `M4` remains unperformed, so no claim about conformance to any standard is made by either record |

## 1. The six findings and what was changed

| # | Finding as recorded | Correction | Where |
| --- | --- | --- | --- |
| 1 | No skip link; the sticky header comes before `<main>` on every page | `base.html` opens with `<a class="skip" href="#main">`; `<main>` gained `id="main"` and `tabindex="-1"` so the fragment can take focus; `.skip` is off-screen until `:focus`, which brings it into view | `templates/base.html`, `static/app.css` |
| 2 | Sieve and result tables had no `scope` on their headers | Every `<th>` in every table now carries `scope="col"`; the row-number and action columns have visually hidden header text instead of a bare `#` and an empty cell | `templates/_macros.html`, `templates/particle_size_distribution.html` |
| 3 | No `aria-invalid` on a field that failed validation | `number_input`, `text_input` and `select_input` set `aria-invalid="true"` only when the form state holds an error for that field; a sieve cell sets it only when its own row and field failed. A pristine form and an accepted submission carry no invalid state | `templates/_macros.html`, `templates/particle_size_distribution.html` |
| 4 | Hint and error text lived inside the `<label>`, joining the accessible name | The label now holds only the field's name (and its unit badge); hint and error are siblings after the control, with stable ids, referenced by `aria-describedby` | `templates/_macros.html` |
| 5 | No rules for `.sieve-row`, `.remove-row` or `.skip` | `.skip` and `.visually-hidden` added. The remove control is already styled through `button.ghost` and the row through `table.data`: that part of the finding was re-examined and found to be a styling *assumption*, not a defect, so no rule was invented for it. The real defect in that area was the accessible name — every button said "Remove" | `static/app.css`, `templates/particle_size_distribution.html` |
| 6 | Dynamically added rows kept stale names and error references | Each sieve input carries `data-field` and `data-label`; one function, `renumberRows`, rebuilds the visible number, the input id (`sieve-<row>-<field>`), the accessible name, the remove button's name and the `aria-describedby` target of every failing input from the row's position. Deleting a row takes its message rows with it and renumbers the rest | `static/app.js` |

The header cell each input is described by is the `<td>` of its own `row-error` row (id `sieve-<row>-<field>-error`), so the message a screen reader would read is the message belonging to that cell, not the row above it.

## 2. Evidence in the repository

- `tests/web/test_web_accessibility.py` — fifteen tests reading rendered HTML: the skip link and its target on four pages, header scopes across every table on a result page, invalid and valid field states, hint/error association, label content, selector errors, sieve-row ids and names, sieve error association, unique ids per page.
- `tests/web/test_contrast.py` — one added test for the skip link's declared colours.
- Eleven of the fifteen fail on the pre-fix tree (`git stash push -- src/stratalab/web`), which is what makes them regression tests.
- The whole suite: 782 passed; coverage 99.96 %.

## 3. Evidence from outside the suite, and its limits

The sieve-row script was exercised once, locally, with Node v22.22.3 and jsdom 31.3.0 against the page the Flask test client rendered: add a row, delete a row, delete the row above a failing row, delete the failing row itself. No duplicate ids, no dangling `aria-describedby`, no invalid state left behind, and the message moved with its input.

That run used tooling that is neither a dependency of this project nor present in CI, and its harness was not committed. **jsdom is a DOM implementation, not a browser**: it does not lay out, paint, focus or expose anything to an assistive technology. It is evidence about references in a tree, and nothing more.

## 4. Records that described the previous state — reconciled

At the time this record was written, two documents still described the interface as it was before the change. They were left unedited then, because that change was a code change and those are owner-facing records. Both have since been reconciled against the code, in the documentation step that followed the browser run, and only where a sentence had become objectively false:

- `docs/product/2027_public_product_roadmap.md` — `AX6`, `AX7` and `AX8` now say what was corrected in PR #10 and what remains open, and the Phase 1 list marks the four items that arrived early.
- `docs/product/accessibility-statement-draft.md` — the hint/error gap is recorded as closed rather than present, its §2 evidence rows now cite the browser suite, and the draft status is untouched.

Neither document was turned into a claim of conformance, and neither was published.

## 5. Re-running the checks

The commands below are the ones used for this record. For the browser layer, add `-m browser` with the
`browser` extra installed; it is not part of the default run, and its own procedure and environment are
in [`m3-browser-run-2026-12-19.md`](m3-browser-run-2026-12-19.md).

```console
python -m pytest -q --cov=stratalab
ruff check . && ruff format --check src tests
mypy src
python -m build --outdir /tmp/distcheck
```
