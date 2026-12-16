# Standards and reference decisions

A running record of decisions that constrain how StrataLab cites and implements technical
authorities. Recorded here so that they are visible in the repository rather than lost in a
discussion thread.

## D1 — Verification strategy (2026-12-16)

Two independent published textbooks are **not** a hard release gate for every procedure.

Verification is proportionate and draws on whichever of the following are available: independently
hand-calculated reference cases; worked examples from Das, *Principles of Geotechnical Engineering*,
7th edition, where citable; applicable standard clauses and examples where they have been read;
boundary, edge-case and property-based tests; and clearly recorded provenance and verification
status.

**Constraint that is absolute:** an AI-generated or unreviewed calculation is never described as
human-verified. See `docs/adr/0002-verification-states.md`.

## D2 — Atterberg limits standard (2026-12-16)

ASTM **D4318-26** is the current normative reference for Atterberg limits, per the ASTM catalogue
listing confirmed by the project owner. `D4318-17e1` must not be used as the basis, having been
listed as withdrawn.

ISO 17892-12:2018 may be maintained as an alternative reference, but procedures from different
standards must never be mixed without the method being identified explicitly. Casagrande cup and
fall cone determinations are different methods producing different values and must be recorded as
such.

*Not yet implemented: the Atterberg module is outside the V1.0 scope. This decision governs it when
it is built.*

## D3 — Reviewer availability (2026-12-16)

No formal independent engineering reviewer is currently available. Software development is not
blocked by this. The four verification states are implemented instead, and human sign-off is never
claimed without evidence.

## D4 — Academic reference (2026-12-16)

Primary academic reference: Braja M. Das, *Principles of Geotechnical Engineering*, 7th edition.

ISBN, publication year, publisher and page numbers are **not** recorded, because they have not been
verified against a physical copy by the implementation. The registry reports them as `pending_fields`
and the test suite asserts that they stay absent until they are filled honestly.

Chapter mapping used for scope (supplied by the project owner from the table of contents):
chapter 2 particle size and specific gravity; chapter 3 weight-volume relationships and moisture
content; chapter 4 Atterberg limits and the plasticity chart; chapter 5 soil classification;
chapter 6 compaction; chapter 7 hydraulic conductivity; chapter 11 consolidation; chapter 12 shear
strength. Chapters 9, 10 and 13–18 are outside the laboratory scope.

## D5 — Permeability (2026-12-16)

Chapter 7 permeability remains outside V1. Priority is laboratory classification and core index
properties.

## D6 — Particle size distribution standards (2026-12-16)

Investigated before specifying the sieve-analysis procedure; specification at
`docs/specifications/particle_size_distribution.md`.

- **ASTM `D6913/D6913M-17(2025)` is the designation to cite.** ASTM's own store listing shows the
  2025 date suffix, the label *Standard Active*, a last-updated date of 2025-10-10 and DOI
  `10.1520/D6913_D6913M-17R25`. The `(2025)` suffix re-affirms the 2017 edition; it is not a new
  method, and nothing in this project is attributed to a 2025 technical change. Citing bare
  `D6913/D6913M-17` would cite a superseded designation.
- **ASTM `D1140-25` supersedes `D1140-17`.** ASTM's store page for `D1140-17` lists `D1140-25` as
  active and the earlier editions as historical. `D1140` is *investigated and not cited* by this
  phase: the procedure does not consume wash-loss data, and the reconciliation of the two
  determinations' mass bases needs text that has not been read.
- **Out of scope and therefore not cited:** `D2487` (classification), `D7928` (hydrometer
  sedimentation, the current route for material finer than the No. 200 sieve), `D5519` (gradation
  above the 3-in sieve), `D6026` (significant digits), `E11` (sieve cloth).
- **Neither standard has been read clause by clause.** Only their published scope and significance
  text was seen. `clause_review` is `not_reviewed` for both, and the procedure's contract says so.

## D7 — Mass recovery in a sieve analysis: unresolved normally, bounded numerically (2026-12-16)

Recorded after an independent review found that the particle-size-distribution specification assigned
unrecovered mass to the finest fraction by using `P = 100 − cumulative retained` as the result.

- **No criterion is cited, because none has been read.** Whether `ASTM D6913/D6913M-17(2025)`
  prescribes a mass-recovery criterion, what value it has, and whether a curve may be reported at all
  from a specimen that lost mass are **unresolved** and remain so until the text is read. The
  1.0 % figure in force is this project's policy, flagged as such in every result document
  (`acceptance_criterion`: `provenance: "project_policy"`, `status: "unresolved"`,
  `adopted_by: null`, `adopted_on: null`) so that no reader mistakes it for the standard's.
- **The size distribution of unrecovered material is not a normative question and needs no source.**
  A sieve analysis does not measure it, so no percentage may absorb it. Every passing value is
  reported as the interval `[100·Fᵢ/M, 100·(Fᵢ + U)/M]`, whose width is the unrecovered percentage at
  every sieve; the conventional formula is the upper end, named `percent_passing_upper_bound` because
  its assumption belongs in the prose and not in a name that reads like a method.
- **Neither a policy nor a closed balance confers finality (2026-12-16, after two reviews).** `D7`'s
  first draft let a policy threshold make a result final; its second draft let a *complete* recovery do
  it. Both are withdrawn. Finality requires five recorded prerequisites — the standard and edition
  verified, the procedural clauses reviewed, the reporting-precision method verified, the arithmetic
  validated against an independent route, and a named engineering authorization — and it requires the
  mass balance to qualify as well. A number written by this project, with no reader and no approver,
  classifies a balance and stops there; a mass balance that happens to close says nothing about the
  method that produced it. This is the same rule as `D3` in the other direction: without a named
  reviewer nothing is approved, so nothing is final by approval.
  **Consequence for V1:** every result reports `engineering_finality.state: "withheld"` with the
  unmet prerequisites named as blockers, while `status` stays `ok` and the classification is
  unaffected. The three axes and the prerequisites are stated in
  `docs/specifications/particle_size_distribution.md` §5.4 and `D4.2a` of ADR 0004.
- **This applies to every future procedure that computes percentages from a mass that includes
  material nobody weighed** — a wash-loss reduction, a composite-sieving split, a hydrometer
  determination. The rule is stated here rather than only in the PSD documents: *do not assign
  unmeasured mass to a fraction, and do not let a tolerance turn an assumption into a result.*

## Standing rules

1. **Academic and normative references are kept separate.** They live in different registries with
   different fields and different status vocabularies. A normative claim never rests on a textbook
   alone.
2. **No invented references.** No page, clause, ISBN or example number that has not been read in an
   accessible copy. Absent fields are reported as pending.
3. **No quality-claim vocabulary.** StrataLab does not describe itself as compliant, certified,
   accredited or approved, and does not claim ASTM compliance on the basis of a textbook formula.
4. **The standard text is copyrighted.** Designations and editions are cited; the physics and
   publicly documented relations are implemented; no clause text is reproduced.
5. **Finality is evidence, not arithmetic.** No result may be described as final because a number came
   out well. Finality is granted only when the verification prerequisites recorded in the result are all
   true and the mass balance qualifies, and the blockers list is the evidence for that claim.
6. **Edition status is data.** `verified_current`, `verified_superseded`, `verified_withdrawn` and
   `not_verified` are recorded per standard, with the source of that status.
