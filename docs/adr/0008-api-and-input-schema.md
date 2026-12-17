# ADR 0008 — Input contract and schema versioning

- **Status:** proposed — decision pending. This is a **stub**. No decision has been taken and nothing
  described here is implemented.
- **Date:** 2026-12-17 (stub created during Phase 0 preparation)
- **Applies to:** input documents accepted by the CLI, the HTML form path and the future JSON API; the
  output document's `schema_version`; the diagnostics produced for contract violations; the
  compatibility promise; the `/documents` contract page; the OpenAPI document.
- **Related:** roadmap §8.2 (`/documents`, `/api/v1/*`), §13.2 D-9 and D-13, §11 Phase 4, ADR
  [0001](0001-unit-handling.md) (units as they appear in input documents), ADR
  [0007](0007-error-model-and-status-codes.md) (error shape), ADR [0006](0006-deployment-topology.md)
  (rate limits on the machine surface).
- **Owner:** unresolved — not established by repository evidence.
- **Roadmap slot:** full ADR written **before** the API is built, i.e. in Phase 4; a schema decision
  that also affects the `/documents` page may be drafted in Phase 3.

## Context

There are three ways to submit an input document, and only one of them exists today:

1. **CLI** — `stratalab calc <procedure> <file.json>` reads a JSON object
   (`serialization.load_document`).
2. **HTML form** — `web/forms.py` builds the same input document from form fields, refusing values it
   cannot read and passing the rest through.
3. **API** — does not exist.

Two facts constrain any decision:

- The **output** document is already versioned: it carries `schema_version` with the value `"1.0"`
  (`src/stratalab/serialization.py:62, 278`). The output contract therefore has a version to publish.
- The **input** document is not versioned at all: none of the 22 fixtures under `tests/fixtures/`
  declares a version, and no procedure reads one. There is also **no unknown-key check anywhere** in
  the codebase: a procedure reads the keys it knows and ignores the rest, so a misspelt field is
  silently discarded and the engine reports a missing input instead of an unknown one.

That last behaviour is the reason this ADR exists. Once a machine interface is public, silent
ignoring becomes a compatibility hazard: a caller can send a field that means something in a future
version, receive a result computed without it, and have no way to notice.

## Decision scope

1. **Whether the input document carries `schema_version`**, what its value is, and what happens when it
   is absent, unsupported, or malformed.
2. **The unknown-key policy** — reject with a diagnostic naming the field, or ignore. The roadmap
   proposes rejection; this stub does not adopt it.
3. **Where the check lives**, so that the same rule applies to the CLI, the form path and the API
   rather than being reimplemented per surface.
4. **The diagnostic** produced for an unknown key and for an unsupported version, including its stable
   code, so that one input yields the same code on all three surfaces.
5. **The compatibility policy**: what may change within a schema version, what requires a new one, and
   how a procedure-version bump relates to a schema-version bump.
6. **How versioning is published**: the `/documents` page content, the catalogue endpoint, and how the
   OpenAPI document stays consistent with the implementation.
7. **Machine-surface obligations**: CORS (no headers for unlisted origins), the error document shape
   (shared with ADR 0007), and the rate-limit response shape.

## What this stub does not decide

- It does not decide whether an API is public **at launch** — that is **D-9**, and if the answer is
  "no", Phase 4 leaves the critical path.
- It does not adopt the "reject unknown keys" policy. It records that the roadmap proposes it (§11
  Phase 4; R16) and that the code does the opposite today.
- It does not fix the schema version number, the field names, or the diagnostic codes.
- It does not decide whether the schema is published as JSON Schema, as an OpenAPI component, or as
  hand-written prose plus contract tests.

## Material carried from the roadmap (proposals, not decisions)

| Roadmap proposal | Where |
| --- | --- |
| An input document declaring an unsupported `schema_version` is rejected with a specific diagnostic | §11 Phase 4, criterion 2 |
| A document with no version follows a documented default and says so | §11 Phase 4, criterion 2 |
| Unknown fields are rejected with a structured diagnostic naming the field, identically on CLI, HTML and API | §11 Phase 4, criterion 1; risk R16 |
| Diagnostic codes are identical across surfaces for the same input | §11 Phase 4, criterion 4 |
| For every accepted fixture, API response bytes equal the CLI's output bytes (same serialiser, no independent formatting) | §11 Phase 4, criterion 5 |
| No CORS headers for unlisted origins | §11 Phase 4, criterion 6 |
| OpenAPI is hand-written and kept true by contract tests, not generated from code (E-10 deferred) | §11 Phase 4, §13.3 E-10 |

## Owner

**Unresolved.** D-9 and D-13 have no owner established by repository evidence.

## Decision questions

1. Does the input document carry `schema_version`, and is its absence an error, a default, or a
   warning?
2. Is the version a single global number, or per procedure? What happens when one procedure needs a new
   field?
3. Is an unknown key rejected, ignored, or reported as a warning? If rejected, is there any escape
   hatch for forward compatibility?
4. Which layer performs the validation, given that the CLI, the form decoder and the API must behave
   identically?
5. What diagnostic code signals an unknown field, and does it name the field in a machine-readable
   way?
6. What is the compatibility rule between `schema_version`, `procedure_version` and the output
   document's own version?
7. Is `application/json` the only accepted content type, and what is returned for anything else?
8. What exactly does the `/documents` page publish, and how is it kept from drifting from the
   serialiser?
9. Does the API return the output document unchanged, or a wrapper? (The roadmap's criterion 5 implies
   unchanged for accepted inputs.)

## Phases in which the full ADR must be completed

- **Stub:** Phase 0 (this file).
- **Full ADR:** **Phase 4**, before any `/api/v1/*` route is written. If D-9 defers the public API, the
  decision on input versioning still affects the CLI and the form path and should be taken no later
  than the change that introduces the check.
- **Reviews:** M6 for the document and the compatibility policy; M1 for the three-way parity tests and
  the OpenAPI contract tests.

## Consequences of leaving it open

Phase 4 cannot start, and the existing silent-ignore behaviour remains the de-facto contract — which
means the project would be publishing a machine interface whose central promise (a document means what
it says) is untrue. The roadmap blocks the phase on this decision for that reason (risk R16).
