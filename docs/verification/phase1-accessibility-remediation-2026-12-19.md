# Phase 1 source-level accessibility remediation — 2026-12-19

| Field | Value |
| --- | --- |
| Prepared | 2026-12-19 |
| Base | `main` at `e9cfd3650f6491c0467e58a4bec19caf4f157d6e` |
| Scope | The six source-level findings carried over from the interface audit; markup, stylesheet and the progressive-enhancement script only |
| What it establishes | What the rendered HTML now contains, and what the script does to it |
| What it does **not** establish | That any browser or assistive technology behaves as intended. `M3` and `M4` remain unperformed, and this record makes no claim about conformance to any standard |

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

## 4. Records that now describe the previous state

These documents still describe the interface as it was before this change. They are planning and statement records, not code, and the wording of the second is reserved to the owner (`D-7`), so neither was edited here:

- `docs/product/2027_public_product_roadmap.md` — `AX6` ("no skip link") and `AX8` ("hint and error inside the label"), and the Phase 1 list that schedules both.
- `docs/product/accessibility-statement-draft.md` — the row recording hint/error inside the label, and any row that assumes the absence of a skip link.

Whoever owns those records should decide whether to amend them; this change does not amend them silently.

## 5. Re-running the checks

```console
python -m pytest -q --cov=stratalab
ruff check . && ruff format --check src tests
mypy src
python -m build --outdir /tmp/distcheck
```
