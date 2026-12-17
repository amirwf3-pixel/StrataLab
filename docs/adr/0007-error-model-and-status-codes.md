# ADR 0007 — Error model and HTTP status-code semantics

- **Status:** proposed — decision pending. This is a **stub**. No decision has been taken and nothing
  described here is implemented.
- **Date:** 2026-12-17 (stub created during Phase 0 preparation)
- **Applies to:** every route and every future API route; the form state object; the error summary and
  inline error macros; the templates; the tests that assert status codes; the monitoring rules.
- **Related:** roadmap §10.3 (failure modes), §13.2 D-6 and D-11, §11 Phase 1 and Phase 2, §8.6 (focus
  behaviour), ADR [0005](0005-web-interface-flask.md), ADR [0006](0006-deployment-topology.md) (request
  identifiers and log correlation).
- **Owner:** unresolved — not established by repository evidence.
- **Roadmap slot:** full ADR written **before** the form-status change lands, i.e. in Phase 1, and
  extended in Phase 2 (error pages) and Phase 4 (API error shape).

## Context

The current status-code behaviour is partial and inconsistent, and it is the code that a public
deployment would inherit unchanged:

| Situation | Current behaviour | Source |
| --- | --- | --- |
| Page not found | Styled page, 404 | `app.py:268-278` |
| Invalid HTML form input | Re-rendered page with inline errors, **400** | `app.py:218` |
| Unreadable field on the JSON download route | Plain-text message, **400** | `app.py:238-242` |
| Engine rejects the calculation (HTML route) | Re-rendered page with diagnostics, **200** | `app.py:220-221` |
| Engine rejects the calculation (JSON download) | Plain-text message, **409** | `app.py:245-256` |
| Wrong method | Framework default page, 405 | no handler |
| Body over the 1 MiB cap | Framework default page, 413 | `app.config["MAX_CONTENT_LENGTH"]` |
| Rate limited / unexpected exception | No handler exists | — |

So of the status codes a stranger will meet, exactly one (404) is styled, one class of rejection is
signalled twice with different codes depending on the surface, and the JSON download distinguishes
"form unreadable" (400) from "engine refused" (409) without documenting either.

## Decision scope

1. **Status semantics per situation and per surface** — HTML page, JSON document, future API — stated
   as a table that the tests assert, not as prose.
2. **The distinction between a documented rejection and a failure.** A rejected calculation is a
   successful request that produced a documented outcome; a malformed request, an over-size body or an
   unexpected exception is not.
3. **Error body shape** for the machine surface: a structured document with a stable code per
   condition, the diagnostics it carries, and a request identifier.
4. **The HTML error presentation**: error summary at the top with links to each field, inline messages,
   a title prefix, focus moved to the summary, `aria-describedby` wiring — and the corresponding focus
   behaviour on success (result heading). This overlaps D-6 and is recorded here because the two
   decisions share the same state object.
5. **Request identifiers**: their format, where they are shown, and how they correlate with logs
   without exposing internals.
6. **The prohibition on public tracebacks** and on framework version banners.
7. **Retry guidance** for 429 (`Retry-After`) and for 413 (the documented row and body limits).
8. **Handler coverage**: 400, 405, 413, 429, 500, plus the existing 404, each rendering a styled page
   with no traceback.

## What this stub does not decide

- It does not adopt the roadmap's proposed policy. §10.3 proposes **200** for re-rendered invalid HTML
  forms, **422** for API semantic failures and **400** only for malformed requests. That is a
  **proposal**: it is not implemented, and the code returns 400 today (`app.py:218`).
- It does not decide what the **machine** surface returns when the engine refuses a calculation. The
  current **409** is an existing behaviour with no recorded rationale; 422, 200-with-error-document and
  keeping 409 are all open.
- It does not decide the diagnostic-code vocabulary beyond requiring that the same input produces the
  same code on every surface.
- It does not decide the accessibility implementation details beyond the focus targets, which are
  D-6's.

## Material carried from the roadmap (proposals, not decisions)

| Roadmap proposal | Where |
| --- | --- |
| Invalid HTML form → 200 (re-render); API semantic failure → 422; malformed request → 400 | §10.3, §13.2 D-11 |
| Styled pages for 400/405/413/429/500, each with a request id and no traceback | §10.3, §11 Phase 2 |
| 429 carries `Retry-After`; 413 explains the 1 MiB body cap and the row cap rather than saying "too large" | §10.3 |
| Focus moves to the error summary on failure and to the result heading on success | §8.6, D-6 |
| Error summary follows the GOV.UK pattern (summary with links, "Error:" title prefix) | §5.1 |

## Owner

**Unresolved.** The decision holder for D-6/D-11 is not established by repository evidence. The
implementing change is Phase 1 (form path) and Phase 2 (handlers and edges).

## Decision questions

1. Which status code does an invalid HTML form return, and does that change depend on anything besides
   the desire to distinguish a rejection from a failure?
2. What does the machine surface return when the engine produces no result — and is the current 409
   kept, replaced by 422, or replaced by a 200 carrying an error document?
3. What is the error document's shape, and which field carries the stable machine-readable code?
4. What is the request-id format, and is it generated per request even when no error occurs?
5. Are 405 responses required to carry `Allow`, and how is that asserted?
6. How is the 413 page kept styled when the framework raises before any view runs?
7. What exactly is shown for a 500, and how is the traceback kept out of the response while remaining
   findable in logs?
8. How do the same input and the same failure produce the same diagnostic code on the HTML, JSON and
   API surfaces, and which test proves it?
9. Which focus target applies when both a form error and a stale result are present?

## Phases in which the full ADR must be completed

- **Stub:** Phase 0 (this file).
- **Full ADR:** **Phase 1**, before `web/forms.py` gains the extended error model and before the
  invalid-form status changes. The 405/413/429/500 handlers and the API error shape are added in
  Phase 2 and Phase 4 respectively, in the same document.
- **Reviews:** M6 for the document; M1 for status assertions; M3 for focus movement; M4 for the
  announcement.

## Consequences of leaving it open

Phase 1 cannot change the form-status behaviour, and Phase 2 cannot write the error handlers, without
contradicting whatever is chosen later. Every public error would continue to surface the framework's
own page, and the same rejection would keep producing two different codes depending on which surface
the user happened to use.
