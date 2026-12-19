# M4 execution checklist — manual assistive-technology pass

**Status: NOT EXECUTED. Every line below is unverified.** No screen reader, no audio output and no
display have been available in any environment that has touched this repository, so nothing here has
been performed. A checklist that has been run is a record; this one is a plan, and it must not be
cited as evidence until somebody fills the record in §4 with a date, a commit and a combination of
assistive technology and browser that they actually used.

The full procedure is §4.7 of [`browser-and-at-verification-plan.md`](browser-and-at-verification-plan.md);
this page is the short form, written against the markup as it stands after PR #10 and the M3 run in
[`m3-browser-run-2026-12-19.md`](m3-browser-run-2026-12-19.md).

## 1. Preconditions

| Item | Requirement |
| --- | --- |
| Assistive technology | One screen reader, named with its version: NVDA on Windows with Firefox or Chrome; or VoiceOver with Safari on macOS |
| Browser | The same browser, named with its version |
| Input | Keyboard only. Do not use a mouse or a trackpad at any point, including to start |
| Build | A checkout of `main` at a named commit, served by `gunicorn -c gunicorn.conf.py wsgi:application` or by the local launcher |
| Environment | Windows or macOS. There is no screen reader for the Linux image this repository is developed on |

## 2. The pass

Record pass or fail for each line, with what was actually heard.

| # | Action | What the record must state |
| --- | --- | --- |
| 1 | Load `/`. Say nothing, listen | the page title and the `h1` are announced once; the navigation landmark is announced by name |
| 2 | Press Tab once | the skip link is announced by its text ("Skip to main content") and becomes visible |
| 3 | Activate the skip link | focus moves into the main region and the destination is announced; the announcement does not restart the whole page |
| 4 | Tab through `/water-content` | each field is announced with its visible label and unit; the order matches the visual order; the submit button is reachable and named |
| 5 | With focus on the container mass field | the hint ("Empty container, before the specimen is added.") is announced as a description, after the name, and is not repeated as part of the name |
| 6 | Submit an invalid form (provoke the error state as §3 describes) | the alert block is announced; the invalid field is announced as invalid; its message is announced with the field; no value reached the engine |
| 7 | Submit a valid calculation | the result is reachable without re-reading the form; the result heading is announced; the completion is described |
| 8 | In the result, read the calculation trace and the traded curve table with the screen reader's table commands | the table is announced as a table; each column header is announced with its cells (`scope="col"`); the row count is stated |
| 9 | On `/particle-size-distribution`, add a sieve row, fill it, then delete a row above it | the new row's fields are announced with their row number; after the deletion, the row numbers announced match the visible numbers; no field is announced with a deleted row's number |
| 10 | Trigger the JSON download from the result page | the trigger is announced by name; the browser's download behaviour is described by the person, not by the code |
| 11 | With the screen reader running, load a page and do not touch the keyboard for 30 s | nothing is announced spontaneously; there is no live region firing on load |
| 12 | Repeat 2–4 with the browser's JavaScript disabled | the same names and the same order; the sieve rows are those rendered by the server |

## 3. Provoking the states named above

- **An engine refusal** (no code needed): water content with container 40 g, container + moist 100 g,
  container + dry 120 g. The page says "No result." and lists the diagnostic.
- **A form-level refusal**, i.e. a field the server rejects: this state cannot be reached by typing,
  because a conforming `input[type=number]` will not accept text and sanitises a decimal comma to an
  empty value. Reaching it needs a field whose type has been changed or a scripted request; if the pass
  cannot provoke it, record it as not provoked rather than as passing.
- **A sieve row error**: the same limitation applies to the sieve cells.

## 4. The record to fill in

| Field | Value |
| --- | --- |
| Date | |
| Commit under test | |
| Screen reader and version | |
| Browser and version | |
| Operating system | |
| Lines 1–12: pass / fail / not provoked | |
| Anything announced wrongly, quoted as heard | |
| What was not covered | |

Store the completed record in `docs/verification/`, dated, with no claim beyond the combination used.
Two rules apply and are not negotiable: a screenshot is never evidence of an announcement, and one
pass is evidence about one combination, not about accessibility in general.
