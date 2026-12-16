# ADR 0002 — Verification states

- **Status:** accepted
- **Date:** 2026-12-16
- **Deciders:** project owner (decisions D1 and D3 of the V1.0 authorisation)

## Context

At this stage StrataLab has no independent engineering reviewer. There is a choice to make: block
development until one exists, or develop while being precise about what has and has not been checked.

Blocking is not acceptable — it stops the software for a reason that is about people, not code.
But proceeding without any discipline produces the worst outcome in engineering software: numbers
that look authoritative and have never been independently examined.

## Decision

**Use four explicit verification states, record one per procedure, and render it into every output.**

| State | Meaning | Who can set it |
| --- | --- | --- |
| `NOT_REVIEWED` | Implemented, not independently checked. | Default |
| `TECHNICALLY_CHECKED` | Dimensionally correct; invariants, boundaries and invalid inputs tested; core logic reviewed for internal consistency. | Author, on evidence in the repository |
| `BENCHMARK_VERIFIED` | Reproduces one or more independently computed reference cases whose arithmetic and provenance are recorded in the repository. | Author, on evidence in the repository |
| `HUMAN_REVIEWED` | A named human has reviewed the implementation and its evidence. | **Only with a `HumanReview` record** |

A `HumanReview` record requires, structurally, all three of: the reviewer's name, the date, and a
path to the review artifact in the repository. A contract claiming `HUMAN_REVIEWED` without one
fails validation, and the failure is caught by a test rather than by a reviewer's memory.

Two further constraints:

- A `HumanReview` record present while the status does **not** say `HUMAN_REVIEWED` is also rejected.
  State and evidence may not disagree in either direction.
- The generated conformance statement always prints whether a human review was performed. It is
  derived from the record, never written by hand.

## Verification strategy

Per the owner's decision D1, two independent published textbooks are not a hard release gate.
Verification is proportionate, drawing on whichever of the following are available for a procedure:

1. Independently hand-calculated reference cases.
2. Worked examples from Das, *Principles of Geotechnical Engineering*, 7th edition, where available
   and citable to a chapter (page-level references pending).
3. Applicable standard clauses and examples, where they have been read.
4. Boundary, edge-case and property-based tests.
5. Recorded provenance and an explicit verification state.

The distinction that must never blur: **an author's own arithmetic, a model's arithmetic and a
human's review are three different things.** The first two may support `BENCHMARK_VERIFIED`; only
the third supports `HUMAN_REVIEWED`, and only with a record.

## Consequences

- Users can see, per procedure and per output, exactly how far verification has gone.
- The repository can be developed in parallel with finding a reviewer, without overstating anything.
- `BENCHMARK_VERIFIED` is a weaker claim than it may sound: it means "reproduces reference cases",
  not "reviewed by an engineer". The README and the conformance statement both say so, because a
  reader will otherwise assume the stronger meaning.
- When a reviewer becomes available, the upgrade path is mechanical: add a `HumanReview` record,
  change one field, and every output changes to match.
