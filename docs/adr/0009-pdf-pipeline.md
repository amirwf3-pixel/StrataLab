# ADR 0009 — PDF and report-generation architecture

- **Status:** proposed — decision pending. This is a **stub**. No decision has been taken, no renderer
  has been selected, and no PDF capability exists.
- **Date:** 2026-12-16 (stub created during Phase 0 preparation)
- **Applies to:** Phase 6a (print stylesheet) and Phase 6b (server-side PDF, only if justified); the
  printable record of a calculation; the dependency set; the deployment image; the determinism claim.
- **Related:** roadmap §5.7 (external research on the renderer), §11 Phase 6, §13.3 E-9, §13.2 D-9
  (adjacent: what is exposed publicly), ADR [0004](0004-psd-sieve-analysis-method.md) (the band the
  record must draw), ADR [0007](0007-error-model-and-status-codes.md) (error shape for an over-size or
  timed-out render), ADR [0006](0006-deployment-topology.md) (where the renderer runs).
- **Owner:** unresolved — not established by repository evidence.
- **Roadmap slot:** full ADR written **before any 6b code**, i.e. in Phase 6b. Phase 6a (print CSS)
  does not need a PDF decision and may proceed on its own evidence.

## Context

The product produces an output document, not a file a reviewer can sign. Two separate wants are
involved, and the roadmap keeps them apart deliberately:

- **6a — print.** A print stylesheet over the existing result page produces a record from the browser.
  It requires no new dependency and no server capability. The roadmap specifies the page-margin footer
  that must carry engine, procedure and schema versions and the hash of the canonical document.
- **6b — server-side PDF.** A rendered file produced by the service. This is where determinism becomes
  hard and where the project's own rules bite: a PDF that looks official, or that varies between
  renders, would be worse than no PDF at all.

External research (roadmap §5.7) records that WeasyPrint implements CSS Paged Media — `@page`,
margin boxes, counters, running elements — and can embed SVG as vector content. That is a research
finding about a candidate, **not a selection**. The version must be pinned and verified at
implementation time.

No PDF code, dependency, template, font asset or extra exists in the repository today.

## Decision scope

1. **Whether 6b is built at all.** The roadmap gates it on Q6 (does the file format matter?) and on 6a
   having shipped. If Q6 says the print record suffices, this ADR records a decision **not** to build.
2. **The renderer**, if built, and the pinning policy for it.
3. **The determinism acceptance criterion** — byte-identical output or identical normalised content
   hash — stated explicitly, with the metadata fields that must be normalised (creation and
   modification dates, producer, document identifier).
4. **Fonts**: which faces are embedded, where the files come from, their licences, and how discovery is
   made independent of host fonts.
5. **What goes into the document**: versions, the canonical document hash, page counters, the
   withheld-finality statement, and an explicit statement of what the record does and does not assert.
6. **Resource limits**: render timeout, document-size cap, and the error returned when either is hit.
7. **Layering**: the PDF layer renders from the output document only. It must not import a procedure,
   recompute a value, or reformat a number beyond the display layer.
8. **Where it runs**: inside the existing single-process deployment, and how that affects CPU budget
   and timeouts (ADR 0006).

## What this stub does not decide

- It does not select WeasyPrint. No renderer is chosen, and the research finding is not an
  endorsement.
- It does not promise byte-identical PDFs. The roadmap explicitly refuses that promise before fonts and
  metadata are controlled (§7.3, §13.4).
- It does not define what a "report" is: editing, merging calculations, digital signatures, letterhead
  customisation, DOCX output and bulk export are out of scope in §11 Phase 6 and remain refused.
- It does not decide the page size, locale, or typographic scale of the printed record.
- It does not decide whether the file is offered for download, attached, or both.

## Material carried from the roadmap (proposals, not decisions)

| Roadmap proposal | Where |
| --- | --- |
| 6a first: `@page` size and margins, a page-margin footer with versions, document hash and page counters | §11 Phase 6 |
| 6b only if Q6 justifies it, with a `pdf` extra pinning the renderer version | §11 Phase 6, §13.3 E-9 |
| Pinned font files installed in the image, with font discovery specified; no reliance on host fonts | §11 Phase 6 |
| Metadata normalisation, including document identifier | §11 Phase 6 |
| An explicit choice between byte-identical and content-hash-identical acceptance in this ADR | §11 Phase 6 |
| Verification runs **inside** the deployment image, not on a developer machine | §11 Phase 6 |
| The record must not look more official than the result: same withheld-finality block, operator named rather than a laboratory | §11 Phase 6, risk (a) |

## Owner

**Unresolved.** No owner for the PDF decision is established by repository evidence. It also depends on
Q6, which has no answer yet.

## Decision questions

1. Does a client-side print record satisfy the requirement, making 6b unnecessary?
2. If 6b is built, which renderer, at which pinned version, and what is the upgrade policy?
3. Is the acceptance criterion byte identity or content-hash identity — and is the weaker one honest
   enough to state publicly?
4. Which font faces are embedded, under which licences, and are those licences compatible with the
   project's own distribution?
5. How is the document identifier handled so that two identical renders agree?
6. What are the timeout and size caps, and what does the user see when they are hit?
7. Does the PDF endpoint inherit the calculation-route cache policy (`no-store`, `noindex`)?
8. How is it proved, in CI, that the PDF layer imports no procedure and recomputes nothing?
9. What exactly does the record assert about verification state, and what wording carries it?

## Phases in which the full ADR must be completed

- **Stub:** Phase 0 (this file).
- **Full ADR:** **Phase 6b**, before any 6b code. If the answer is "not built", the ADR is still
  completed as a decision record, with the reasoning and the trigger that would reopen it.
- **Reviews:** M6 for the document; M1 for in-image determinism and for the layering test; M3 for print
  emulation in 6a.

## Consequences of leaving it open

Phase 6b cannot start, and the project must not describe any PDF capability — the determinism claim in
particular (claims register `CR-X-08`). 6a remains available and unblocked, which is the point of
splitting the phase.
