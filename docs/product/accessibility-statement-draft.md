# Accessibility statement — DRAFT, UNPUBLISHED, NOT A CLAIM

> ## Status: draft only. Nothing here is approved, published or verified by testing.
>
> This file is the text a published statement *could* carry. It is **not** an accessibility statement:
> it is not reachable at any URL (the reserved `/accessibility` route answers `404`), it is not linked
> from any page, it has not been approved (`D-7` is open), and no screen reader and no external audit
> has been run against it. An automated browser does now run against the interface, and §2 says which
> sentences that touches; a browser measures markup and layout, not whether this text is true for a
> person. It makes **no** conformance claim, cites **no** standard as met, and asserts **no** user
> outcome.
>
> **Prepared:** 2026-12-17 by the Arena agent, from the source at `9e63f68fe4f2c7aa71b3e596abe601afe1fc65a8`.
> **Revised:** 2026-12-19, to keep the evidence rows in §2 true after PR #10 and to record the first browser
> run. The status above is unchanged: still a draft, still not published, still not reviewed, and no
> screen-reader pass has been made.
> **Approver:** none. **Reviewer:** none. **Publication authority:** not granted.
> **Why it exists:** so that the owner has concrete wording to approve, amend or reject, instead of a
> governance item that cannot be closed.

---

## 1. Text proposed for publication (subject to approval and to §4)

### Accessibility of this service

StrataLab is a free calculation aid for three geotechnical procedures. This page describes what the
service does for users with disabilities, what it does not do, and where it falls short of the standard
its developers aim at.

**The target we work to.** The engineering target is WCAG 2.2 level AA. It is a target, not a result.

**What has been done.**

- Every page declares its language, and uses a header, a navigation landmark, a main region and a
  footer, so that assistive technology can move between regions.
- Every input has a visible label, and the label states the unit the field expects.
- The interface is plain HTML forms: it works with JavaScript disabled. Two conveniences need it —
  adding or removing a sieve row in the particle-size table, and highlighting which specific-gravity
  route the selected method uses. Without JavaScript the table submits the rows shown on the page, and
  both gravity routes stay visible rather than one being emphasised.
- When a submission cannot be read, a message near the top of the page names the problem and the
  affected field is marked invalid. No value is sent to the calculation engine in that case.
- No value is computed in the browser, so nothing depends on a script running.
- The service can be zoomed and reflowed: no content is fixed to a pixel width, and the tables scroll
  horizontally rather than being clipped.

**Known gaps — stated plainly.** Two items below are closed, and each is kept and labelled rather than
deleted, so that a fixed gap leaves a record instead of vanishing.

- **Contrast — closed on 2026-12-17, and the closure measured rather than asserted.** The control
  boundary now measures **3.36 / 3.27 / 3.15 : 1** against the three backgrounds it is drawn on, the
  particle-size chart's axis **3.32–3.41 : 1**, its tick marks **3.15–3.24 : 1**, and the smallest
  supporting text **4.65 : 1 or better**; body text, labels and error messages already exceeded the
  requirement. **This is a measurement of the colours declared in the stylesheet and the chart, made by
  an automated test — not of rendered pixels, not an audit, and not a conformance result.**
  - *Superseded historical evidence — not a current known gap.* Before commit `15dfeb0` the same
    elements measured 1.58 : 1 (the input border, against a 3 : 1 requirement), 2.45 : 1 (the chart
    axis), 1.56 : 1 (the chart's tick marks) and 4.04–4.30 : 1 (the smallest supporting text, against
    4.5 : 1). Those four colours were darkened in that commit. The figures are kept only as the record
    of what the fix addressed, and they describe no current state of the interface.
- The service has **not** been tested with a screen reader, a magnifier, voice control or switch
  access, and it has not been audited by anyone outside the project.
- After a submission the page reloads and keyboard focus returns to the top of the document rather
  than to the result or to the first field in error.
- **Hint and error text — closed on 2026-12-19, verified in a browser and not with a screen reader.**
  A hint and a validation message used to sit inside the field's `<label>`, where a screen reader could
  read them as part of the field's name. They are now siblings of the control, joined to it by
  `aria-describedby`, and the label carries the field name and its unit only. The association is
  asserted in Chromium and Firefox; how any screen reader *announces* it has not been tested and is not
  claimed.
- There are no accounts, no stored history and no settings, so there is nothing to configure for a
  disability; what the page shows is what the calculation produced.

**Reporting a problem.** <!-- OWNER MUST SUPPLY: a contact route. No address, mailbox or form exists,
and none is invented here. Without it this paragraph cannot be published. -->

**How this statement is maintained.** It will be revised when the interface changes in a way that
affects the list above, and when a dated accessibility pass is recorded.
The date of the last revision will be shown with it. <!-- The date cannot be stated before the first
approved revision exists. -->

## 2. What each sentence above rests on

A statement is only as good as the evidence behind it. Every factual sentence in §1 is traceable; none
depends on a judgement that has not been made.

| Sentence in §1 | Evidence | State |
| --- | --- | --- |
| language, landmarks (header / nav / main / footer) | `templates/base.html`: `<html lang="en">`, `<header>`, `<nav aria-label="Procedures">`, `<main>`, `<footer>` | verified by reading the source |
| visible label and unit per input | `templates/_macros.html`: each control has `<label class="field-label" for=...>` and a `.unit` chip beside the name; the hint and the message sit outside the label | verified by reading the source, and in Chromium and Firefox by `tests/browser/` |
| works without JavaScript; two conveniences need it | `static/app.js`: `wireSieveTable` (add/remove rows) and `wireRouteHint` (route emphasis); the server renders the rows and both routes | verified in Chromium and Firefox with scripting disabled (`test_the_interface_works_without_javascript`) |
| error summary and invalid marking, nothing sent to the engine | `_macros.html` `form_alert` with `role="alert"`; `aria-invalid="true"` on the field; `forms.py` refuses before calling the engine; test `test_unparsable_number_is_refused_before_the_engine` | verified by source and tests |
| no value computed in the browser | `app.js` computes nothing; `tests/web/test_web_layering.py` keeps arithmetic out of the interface layer | verified by source and tests |
| reflow / no fixed widths / tables scroll | `app.css`: `.table-scroll { overflow-x: auto; }`, `max-width` in `ch` on prose blocks, one `34px` brand mark; no fixed-width containers | verified at 360, 768 and 1280 CSS px, and at device pixel ratio 2, in Chromium and Firefox with no horizontal document scroll; **not** verified at 320 px or at 400 % zoom |
| contrast figures | computed with the WCAG 2.2 relative-luminance formula over the declared hex values, as of commit `15dfeb0`: `--control-line` `#758fa9` on `#ffffff` = 3.36 : 1, on `#fbfcfd` = 3.27 : 1, on `#f6f8fa` = 3.15 : 1; `.band .axis` `#7c8d9e` on `#fbfcfd` = 3.32 : 1 and on white 3.41 : 1; `.band .tick` `#7c91a9` on `#fbfcfd` = 3.15 : 1 and on white 3.24 : 1; `--muted` `#627281` on `#ffffff` = 4.95 : 1, on `#fbfcfd` = 4.82 : 1, on `#f6f8fa` = 4.65 : 1; `--ink` `#14202b` = 16.52 : 1; `--ink-soft` `#46586a` = 7.33 : 1; error text `#a02c22` on `#fbeceb` = 6.36 : 1. **Superseded pre-fix values** (`#c4cfda` 1.58 : 1, `#9aa7b4` 2.45 : 1, `#c7d0da` 1.56 : 1, `#6b7c8c` 4.04–4.30 : 1) are kept in [`launch-gate-reconciliation.md`](launch-gate-reconciliation.md) §2.5 | verified by computation in `tests/web/test_contrast.py`; independent of a browser, and **not** a rendering, audit or conformance result |
| not tested with assistive technology, not audited | no such test or audit exists in the repository or in this session | verified by absence |
| focus returns to the top after a submission | no focus-management code exists; the form is a normal POST that reloads the page | verified by source; **not** verified with a keyboard in a browser |
| hint/error outside the label, described instead | the macros place `.hint` and `.error` after the control with ids, and the control names them in `aria-describedby` | verified by source and in Chromium and Firefox; the *announcement* itself needs a screen reader and has not been measured |

## 3. What must not be said, in this draft or anywhere else

- No "conforms to", "complies with", "WCAG 2.2 AA compliant", "accessible", "certified accessible",
  "audited", "screen-reader tested" — none of it is true, and the project's banned-vocabulary test
  refuses part of that vocabulary in generated text.
- No "we are committed to accessibility" sentence on its own: a commitment with no gap list beside it is
  the marketing form of this problem.
- No claim about a user's outcome ("fully usable with a screen reader").
- No date of an audit, a pass or a review that has not happened.

## 4. What is missing before this text may be published

| # | Missing | Why it blocks publication | Who supplies it |
| --- | --- | --- | --- |
| 1 | `D-7` decision: the target, and the wording above approved or amended | the project forbids publishing an accessibility claim before `D-7` is approved | owner |
| 2 | a dated M4 pass: at least one screen reader, with keyboard only | the roadmap requires it before the `/accessibility` route exists. The browser, keyboard and viewport half now exists as `M3` (`docs/verification/m3-browser-run-2026-12-19.md`); a screen reader is the part no automated environment here can supply | the owner, at a machine with NVDA or VoiceOver — checklist in `docs/verification/m4-manual-at-checklist.md` |
| 3 | ~~the contrast remediation~~ — **done in `15dfeb0`**, and asserted by `tests/web/test_contrast.py` | no longer outstanding; the statement may now describe the measured values above, subject to the other five rows | Arena (done) |
| 4 | a contact route | a statement with no way to report a problem is not a statement | owner |
| 5 | an authorised route and page | the route does not exist; creating it is Phase 1 work | owner authorises; Arena implements |
| 6 | — an external audit, **only if** the word "audit" is to appear | otherwise the statement must say no audit was performed (as it does) | external professional, owner's choice |

None of the six is closed by this file. The draft exists so that closing them is a matter of approval and
evidence rather than of authorship.
