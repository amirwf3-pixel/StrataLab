# Engineering specification — Sieve-based particle size distribution (`particle_size_distribution`)

- **Phase:** specification and readiness. **No implementation exists yet.**
- **Prepared:** 2026-12-16, on branch `arena/ee58377d-stratalab`, HEAD `579b403d31a8fde6418a3296047ed92e7f85e698`.
- **Revised:** 2026-12-16 after an independent review found that the mass-balance model assigned
  unrecovered mass to the finest fraction. §3, §5, §6.3, §7, §8, §9 and §11 were rewritten; the
  change is recorded in `D4.2` of the ADR and the retracted position is named in §3.2.
- **Revised:** 2026-12-16 again, on finality semantics. `final` is no longer a status a policy number
  can grant: computational completeness, mass-balance acceptability and engineering finality are three
  separate axes (§5.4), and the two curves are named as bounds rather than measured/as-fines (§5.3).
  (Its rule that an incomplete recovery is never final stands; it was **widened** hours later — see the
  next bullet — because a complete recovery does not verify anything either.)
  §1.3, §3.3–§3.8, §5, §6.5, §7, §8, §9 and §11 were revised; the decision is `D4.2a` of the ADR.
- **Revised:** 2026-12-16 a third time, on what confers engineering finality. Complete mass recovery
  closes the mass balance; it does not verify the standard, the procedural clauses, the reporting
  precision, the arithmetic or the engineering authorization. `engineering_finality` is therefore
  **withheld for every V1 result, including a complete recovery**, and its blockers name the five
  outstanding verification prerequisites (§5.4, `D4.2a`). Complete recovery is still classified
  `complete` — the two axes stay independent.
- **Verdict:** **READY for implementation**, subject to the conditions in §11.5 — with finality
  withheld by design for every result in this release, which is a property of the specification, not
  a defect awaiting a number.
- **Design decisions:** `docs/adr/0004-psd-sieve-analysis-method.md` (decisions `D4.1`–`D4.11`, with `D4.2` retracted and rewritten, and `D4.2a`–`D4.2c` covering the status model, the bound terminology and the size-bound reversal).
- **Standard-currency decision:** `docs/standards/decisions.md`, entry `D6`.
- **What this document is not:** an implementation, a validation report, or a claim that any
  standard has been satisfied. Nothing here has been run, because nothing has been written.

Status vocabulary used below, matching `docs/adr/0002-verification-states.md`:

| Term | Meaning in this document |
|---|---|
| **Verified** | Seen by the author at the stated source on the stated date. Includes *what was seen* and *what was not*. |
| **Policy** | A choice this project makes for its own reporting, labelled as such wherever it appears. Carries no normative weight. |
| **Unresolved** | A requirement that needs a source this project has not read; a conservative default is stated and recorded as an open question (§9). |

---

## 1. Scope and exclusions

### 1.1 In scope

The procedure reduces a single-set sieve analysis of one soil specimen to a particle-size
distribution curve and the indices conventionally read from it:

- total dry mass of the specimen sieved, the mass retained on each sieve, and the pan mass;
- mass recovery and mass loss, with the loss reported rather than absorbed;
- percentage retained and cumulative percentage retained on each sieve;
- the **two bounds on percentage passing** (percent finer) implied by the recorded masses, as a pair;
- the curve as a table of `(opening, lower passing bound, upper passing bound)` triples;
- bounds on `D10`, `D30`, `D60`, computed on each passing bound where it determines them;
- the coefficient of uniformity `Cu` and the coefficient of curvature `Cc` as per-curve indicators,
  where all three sizes exist on that curve;
- the three-axis status of §5.4: computational completeness, mass-balance classification, and
  engineering finality.

### 1.2 Out of scope for this phase

| Excluded | Why, and where it is tracked |
|---|---|
| Hydrometer / sedimentation analysis (ASTM D7928) | Separate determination, separate physics, separate specimen. Not started. |
| USCS / AASHTO classification (D2487, D3282) | Depends on `Cu`, `Cc` **and** Atterberg limits. Classification is deliberately a later procedure. |
| Composite (split) sieving | Requires the standard's split-factor rules, which have not been read. Question `Q1`. |
| Wash-loss handling (ASTM D1140) | Investigated in §2 and deliberately not consumed. Question `Q2`. |
| Sample preparation, drying, washing, sieving execution | The procedure computes from masses; it never claims a determination was performed in any particular way. |
| Balance accuracy, replicate determinations, acceptance criteria | Not implemented, not checked, not claimed. |
| Sieve-series validation (E11 designations ↔ openings) | Would require a transcribed series table. Question `Q7`. |
| Uncertainty propagation, significant-digit rules of D6026 | Out of scope; reporting precision is a stated policy (§7.3). |

### 1.3 Non-negotiable behavioural rules

1. **No extrapolation.** A characteristic size is never computed outside the recorded range, and
   never "estimated" from a trend.
2. **No silent correction.** Masses are never clamped, renormalised to close the balance, or
   replaced. An inconsistent specimen is refused or flagged; the numbers that were read are the
   numbers that are reported.
3. **Unrecovered mass is never assigned.** Its particle-size distribution is unknown, so no
   percentage may absorb it. Every passing value is reported as the two bounds the data imply, and
   the conventional formula that counts it all as passing is shown as one bound, not as the result
   (§3.2).
4. **No quality claim.** The result carries no statement about the standard beyond the reference
   status registered for it.
5. **No finality without documented verification.** Neither a complete recovery nor a recovery inside
   a criterion this project wrote for itself makes a result final. Finality requires the five
   prerequisites of §5.4 to be satisfied and recorded — the standard and its edition verified, the
   procedural clauses reviewed, the reporting-precision method verified, the arithmetic validated
   against an independent reference, and an engineering review authorization — none of which exists
   today. Every V1 result is therefore `withheld`, with its blockers named, and completeness,
   acceptability and finality remain three separate statements about it. A withheld result is a
   computed result, not a rejected one.

---

## 2. Verified source and standard register

### 2.1 What was actually checked

The investigation was performed on 2026-12-16 by searching for the publisher's own catalogue
listings and the standards' published scope text, and reading what was returned. **No full
normative text was obtained, opened or read by the implementation. No clause is implemented from
it.** What was seen is enough to fix the citation, the edition and the scope boundaries — and
nothing more.

### 2.2 Evidence table

| # | Source (as retrieved) | Statement it supports | What it does **not** establish |
|---|---|---|---|
| E-1 | `store.astm.org/standards/d6913_d6913m` — ASTM's own store listing | Designation **`ASTM D6913/D6913M-17(2025)`**; labelled **Standard Active**; *last updated 2025-10-10*; DOI `10.1520/D6913_D6913M-17R25`; 34 pages; Book of Standards Vol. 04.09; Subcommittee D18.03 | That the technical content changed in 2025 — the `(2025)` suffix marks a re-affirmation of the 2017 edition, not a new method. |
| E-2 | `astm.org/Standards/D6913.htm` — product page carrying the standard's own scope and significance text | Scope §1.1–1.14 (square-opening criterion; gradation between 3 in./75 mm and No. 200/75 µm; single-set vs composite sieving selection by maximum particle size; Methods A/B differing in *recording* precision — 1 % and 0.1 %; not applicable to fibrous peat, extraneous matter, cementitious materials; SI used for mass determinations, calculations and results; D5519 for coarser, D7928 for finer). Significance §5.1–5.2: gradation is used for classification per D2487, and the curve is used to calculate `Cu` and `Cc` | The *values* to use: no specimen mass, sieve-set selection, sieving duration, balance accuracy, mass-loss criterion, replicate count or reporting table was seen. |
| E-3 | Publicly indexed copy of the 2017 edition (third-party host) | Edition history: current edition 2017-04-15, published May 2017; supersedes `D6913-04(2009)ε1` | Nothing beyond corroboration of E-1/E-2 scope wording. Not used as a source of requirements. |
| E-4 | `store.astm.org/d1140-17.html` — edition list on ASTM's own store page | `D1140-25` listed **Active**; prior editions `D1140-14`, `D1140-00R06`, `D1140-00`. **`D1140-17` is therefore not the current edition.** | The text of `D1140-25`. |
| E-5 | Independent reseller listings (BSI Knowledge, AENOR, Accuris, SIS) | Corroborate E-1 and E-4: `D6913/D6913M-17(2025)` current/active, dated 2025-10-01; `D6913/D6913M-17` superseded by it; `D1140-25` current | Nothing new; listed for corroboration only. |

### 2.3 Register (as this specification fixes it)

| Reference | Designation to cite | Edition status | Clause review | Role in this procedure |
|---|---|---|---|---|
| Sieve analysis | **`ASTM D6913/D6913M-17(2025)`** | `verified_current` (source E-1, seen 2026-12-16) | `not_reviewed` | Normative basis of the *reduction*: mass basis, percentage definitions, curve, recording precision. Cited, **not implemented clause by clause**. |
| Material finer than No. 200 by washing | **`ASTM D1140-25`** | `verified_current` (source E-4, seen 2026-12-16) | `not_reviewed` | **Investigated, not cited.** No wash data is consumed in this phase (`Q2`). Recorded here so that the superseded `-17` edition is not cited later. |
| Gradation chapter | Das, *Principles of Geotechnical Engineering*, 7th ed., **chapter 2** | chapter mapping supplied by the project owner (see `D4`) | n/a (literature) | Academic cross-reference for the semi-log gradation curve, the definition of `D10/D30/D60` and the `Cu`/`Cc` relations. **No section number and no page number is recorded**, because neither has been confirmed from the PDF. |

Deliberately **not** cited: `D2487` (classification), `D7928` (hydrometer), `D5519` (rock-size
gradation), `D6026` (significant digits), `E11` (sieve cloth). They appear in §1.2 as boundaries,
not as sources of this procedure's arithmetic.

### 2.4 What the register does not establish

- **No clause-level requirement is implemented.** Sieve-set selection, specimen mass, sieving
  time, agitation, overloading limits, balance accuracy, drying, replicates, the standard's own
  mass-balance tolerance and its reporting table were not read. The contract therefore records
  `clause_review: not_reviewed` and says so in its limitations. This is the same position as
  `astm-d854-23` (`docs/adr/0003-specific-gravity-method.md`) and is the honest one.
- **`verified_current` here means "the publisher's catalogue lists this designation as active",**
  checked from the listing text on 2026-12-16. It does not mean the text was read.
- **The `(2025)` suffix is a re-affirmation.** Statements taken from the 2017 scope text (E-2, E-3)
  are attributed to the `-17` content and are not re-attributed to 2025 changes; the implementation
  cites the `-17(2025)` designation because that is what must be cited today.

### 2.5 Registry entries to be added at implementation step 1

Normative registry (`standards.toml`), entry to add verbatim in spirit (wording avoids the
prohibited claim vocabulary that `tests/meta/test_meta.py` enforces):

```toml
[[standards]]
id = "astm-d6913-17-2025"
designation = "ASTM D6913/D6913M-17(2025)"
title = "Standard Test Methods for Particle-Size Distribution (Gradation) of Soils Using Sieve Analysis"
publisher = "ASTM International"
edition_status = "verified_current"
edition_status_source = """ASTM's own store listing for this standard was read on 2026-12-16: it shows
the designation with the 2025 date suffix, the label "Standard Active", a last-updated date of
2025-10-10 and DOI 10.1520/D6913_D6913M-17R25. The (2025) suffix marks a re-affirmation of the 2017
edition; no technical change is implied by it and none is assumed."""
clause_review = "not_reviewed"
notes = """Cited so that the reduction implemented here is identifiable. The scope and significance
text of the standard was read (sections 1.1-1.14 and 5.1-5.2 of the 2017 edition, as published);
no other clause was read, and no clause is implemented. Sieve-set selection, specimen mass, sieving
duration, agitation, overloading limits, balance accuracy, drying, replicate determinations, the
standard's own mass-balance criterion and its reporting rules are not implemented, performed or
checked. The arithmetic implemented here is the definitional mass-fraction reduction of a set of
recorded masses, which is algebra rather than a transcription of any clause."""
```

Literature registry (`literature.toml`), entry to add:

```toml
[[literature]]
id = "das-principles-7e-ch2-gradation"
authors = ["Das, Braja M."]
title = "Principles of Geotechnical Engineering"
edition = "7th"
chapter = "2"
chapter_topic = "Origin of soil and grain size - particle-size distribution (gradation), the semi-log gradation curve and the characteristic sizes read from it"
provenance = """Chapter mapping supplied by the project owner from their local copy of the book and
recorded in docs/standards/decisions.md (D4). The section within chapter 2 that covers gradation is
NOT recorded, because it has not been confirmed; no section number is guessed. The book was not
opened by the implementation. Publication year, publisher, ISBN and page number are deliberately
absent and reported as pending fields."""
notes = """Cited as the academic cross-reference for the conventional semi-log plot of the gradation
curve, for reading D10, D30 and D60 from it, and for the relations Cu = D60/D10 and
Cc = D30^2/(D10*D60). It carries no normative weight and is not a substitute for the applicable
standard."""
```

`das-principles-7e-ch2` (the specific-gravity mapping, §2.4 and table 2.4) is **not** reused here:
one entry per topic, so that a citation never implies a section it does not have.

---

## 3. Mass basis, bounds and computational sequence

### 3.1 The five masses, and the one that is the basis

| Quantity | Symbol | Where it comes from |
|---|---|---|
| **Initial dry mass** — the specimen placed on the top sieve of the supplied set | `M` | **Required input.** After any washing and drying the laboratory performed. *Not* the field-sample mass, and *not* the recovered mass. |
| Sieve-retained total | `R = Σᵢ mᵢ` | Supplied per sieve |
| **Pan mass** — material passing the finest sieve | `P_pan` | **Required input** |
| **Recovered mass** | `M_rec = R + P_pan` | What the balance actually weighed |
| **Unrecovered mass** | `U = M − M_rec` | The difference; zero for a complete recovery |

> **The basis of every percentage is `M`, not `M_rec`.** A gradation curve describes the *specimen*,
> and the specimen is the mass that went onto the sieve set. Percentages on `M_rec` would describe
> only the material that came back — a different, and unstated, object.

### 3.2 The unrecovered mass has no known size distribution — and the old formula assumed one

For sieve *i* (openings descending, `d₁ > d₂ > …`), let

```
Fᵢ = Σⱼ>ᵢ mⱼ + P_pan        the recorded mass finer than opening dᵢ
CRᵢ = Σⱼ≤ᵢ mⱼ               the recorded mass retained on dᵢ and coarser
M   = Fᵢ + CRᵢ + U          because those three parts are the whole specimen
```

The specimen's **true** passing mass at `dᵢ` is `Fᵢ + uᵢ`, where `uᵢ` is the part of the unrecovered
mass that is finer than `dᵢ`. Nothing in a sieve analysis measures `uᵢ`; all that is known is
`0 ≤ uᵢ ≤ U`. Therefore

```
Pᵢ ∈ [ 100·Fᵢ/M , 100·(Fᵢ + U)/M ]        width = 100·U/M = unrecovered_percent at every sieve
```

and, since `100·(Fᵢ + U)/M = 100 − CRᵢ`,

> **The conventional `Pᵢ = 100 − CRᵢ` is exactly the *upper* end of that interval.** It is not an
> estimate of the passing percentage; it is the value obtained by assuming that **all** of the
> unrecovered mass is finer than every sieve in the set. The lower end assumes the opposite, and
> both assumptions are equally unsupported by the data.

The earlier revision of this specification reported the upper end as *the* passing value and
described its implicit attribution of `U` to the finest fraction as "a documented consequence". That
is retracted: a stated assumption is not a justified one, and `P_finest = pan % + U %` is an artefact
of the formula, not a measurement. `U` is now reported as its own quantity and neither end is
presented as the truth (§3.7 and §3.8 show how much difference it makes).

A bound is exact, not approximate: the true value lies inside it for any possible distribution of
the unrecovered mass. What the software cannot do is choose a point inside the interval, and it does
not.

Two limits of the statement, so that it is not read as more than it is: the band accounts for the
**unrecovered mass only**. Balance resolution, reading error and any error in the recorded masses are
not modelled, and the band is not a confidence interval — it is an exact interval for one unknown,
holding the recorded masses fixed. A specimen with a complete recovery has a zero-width band and can
still be wrong by the resolution of the balance.

### 3.3 Sequence

| Step | Quantity | Equation | Notes |
|---|---|---|---|
| C1 | Read and validate | — | §5.1. A failure is an `ERROR` and no result is produced. |
| C2 | Normalise | masses → kg; openings → mm | Existing `pint` path for mass; a new `to_canonical_length` helper (mm canonical) on the same registry (`D4.9`). |
| C3 | Order the sieves | `d₁ > d₂ > … > dₙ` | Supplied order echoed; reordering is reported (`PSD_SIEVE_ORDER_NORMALISED`), never silent. |
| C4 | Components | `R = Σᵢ mᵢ`, `M_rec = R + P_pan`, `U = M − M_rec` | `U < 0` is refused (`PSD_RECOVERED_MASS_EXCEEDS_TOTAL`, ERROR: the basis is contradicted). |
| C5 | Balance percentages | `recovery % = 100·M_rec/M`; `unrecovered % = 100·U/M`; `pan % = 100·P_pan/M` | |
| C6 | Percent retained | `Rᵢ = 100·mᵢ/M` | |
| C7 | Cumulative retained | `CRᵢ = Σⱼ≤ᵢ Rⱼ` | Non-decreasing in *i*. |
| C8 | **Lower passing bound** | `Pᵢ^lo = 100 − CRᵢ − unrecovered %` = `100·Fᵢ/M` | Uses only recorded masses, so it is the *least* passing the truth can be; it is still a bound, not a measurement of the true percentage. |
| C9 | **Upper passing bound** | `Pᵢ^up = 100 − CRᵢ` = `100·(Fᵢ + U)/M` | The conventional formula; it holds only if all unrecovered mass were finer than the sieve, which is stated as an assumption and never claimed as fact. |
| C10 | Bounds check | `0 ≤ Pᵢ^lo ≤ Pᵢ^up ≤ 100` | Violation is an `ERROR` (`PSD_PASSING_OUT_OF_BOUNDS`). |
| C11 | Monotonicity | `CR` non-decreasing ⇔ both `P` curves non-increasing | Violation is `PSD_CURVE_NOT_MONOTONIC` (ERROR), reported for each bound. |
| C12 | **Classification** | `unrecovered % ≤ COMPLETE_RECOVERY_RELATIVE_TOLERANCE·100` ⇒ `complete`; else `≤ RECOVERY_CRITERION_PERCENT` ⇒ `within_declared_criterion`; else `outside_declared_criterion` | A statement about the balance only (§5.4). The criterion is policy, §7.3. |
| C12a | **Finality** | `granted` iff all five prerequisites of §5.4 are `true` **and** the classification is not `outside_declared_criterion` **and** (the classification is `complete` or the criterion is `adopted`); otherwise `withheld`, with every unsatisfied prerequisite and every mass-balance blocker named | In V1 no prerequisite is `true`, so **no result is granted finality** — including case A, whose recovery is complete (§5.4). |
| C13 | Characteristic sizes | `D₁₀`, `D₃₀`, `D₆₀` by §6, **independently on each of the two curves**, then mapped to the published ends by §6.5 | Each curve can succeed or fail on its own; the ends are named after the quantity, not the curve. |
| C14 | Coefficient indicators | `Cu = D₆₀/D₁₀`, `Cc = D₃₀²/(D₁₀·D₆₀)`, **on each bound curve** | Indicators, not interval bounds: a ratio of intervals is not the ratio of its ends (§6.5). |
| C15 | Materiality | `max relative difference` over the sizes present on both bounds | Above the policy threshold it raises a `WARNING`, whatever the finality. |
| C16 | Reporting | percentages to 1 dp; coefficients to 2 dp | From full precision, never from rounded values. Both bounds are rounded and reported. |

### 3.4 Consequences worth stating explicitly

1. **The two bounds differ by exactly `unrecovered_percent`, at every sieve.** One number describes
   the whole band.
2. `P^lo(finest) = pan %` and `P^up(finest) = pan % + unrecovered %`. With complete recovery the two
   coincide; otherwise they differ by the loss, and the earlier formula's headline value is the
   second one.
3. `Σᵢ Rᵢ + pan % + unrecovered % = 100`, while `Σᵢ Rᵢ + pan % = 100 − unrecovered %`. The rounded
   column does **not** sum to 100 when material is missing, and is not made to.
4. **Mass tolerance and index tolerance are different things.** A 0.50 % loss on the reference
   specimen moves `D₁₀` by 12.25 % (§3.7, case B), because the curve is steep where `D₁₀` sits. The
   sensitivity depends on the local slope, not on the size of the loss, and it is reported per
   specimen (C15) rather than assumed away by a mass threshold.
5. **The two curves are bounds, and neither is a measured PSD.** The true curve lies between them and
   is not recoverable from the data. A bound is not a measurement with an error bar: it is the exact
   consequence of one unknown, and the pair is all the determination produced.
6. Because the pass-through direction reverses (a *higher* passing curve reaches a given percentage at
   a *smaller* diameter), the **upper passing bound gives the lower size bound** and vice versa. The
   specification therefore names the sizes by the bound they are, not by the curve they came from,
   and §6.5 states the mapping once.
7. A result is *computable* and, in this release, *never final* — neither a complete recovery nor the
   1.0 % criterion changes that, because finality depends on five verification prerequisites that are
   recorded as unmet (C12a, §5.4). Computability and finality are separate findings, and withholding
   one never removes the other.

### 3.5 Invariants (asserted by tests)

| Id | Invariant |
|---|---|
| I1 | `Pᵢ^up − Pᵢ^lo = unrecovered_percent` for every *i* (1e-9); the width is constant. |
| I2 | `Σᵢ Rᵢ + pan % + unrecovered % = 100` (1e-9). |
| I3 | `Pᵢ^up = 100 − CRᵢ` and `Pᵢ^lo = 100 − CRᵢ − unrecovered %`. |
| I4 | `P^lo(finest) = pan %` and `P^up(finest) = pan % + unrecovered %`. |
| I5 | `unrecovered % = 0` ⇒ the two bounds are identical everywhere and equal `100 − CRᵢ`. |
| I6 | Both curves are non-increasing in diameter; `CR` is non-decreasing. |
| I7 | `0 ≤ P^lo ≤ P^up ≤ 100` for every *i*. |
| I8 | An interpolated `D_t` lies strictly between the bracketing openings; one that lands on a single recorded point equals that opening exactly. |
| I9 | `Cu ≥ 1` whenever defined, on either passing curve (`D₆₀ ≥ D₁₀`). |
| I10 | Multiplying every mass by `k > 0` leaves every percentage, bound and `D`-value unchanged (1e-12 relative). |
| I11 | Re-expressing the specimen in other mass or opening units changes nothing except the echoed input and `input_units`. |
| I12 | `classification` is derived from `unrecovered_percent` and the declared criterion alone; no finality field feeds back into it, and `complete` is never downgraded for want of verification (§5.4). |
| I13 | `engineering_finality.state = "granted"` ⇔ all five prerequisites are `true` **and** `classification ≠ "outside_declared_criterion"` **and** (`classification = "complete"` or `acceptance_criterion.status = "adopted"`); otherwise `"withheld"`. In V1 the state is `"withheld"` for every result, including `classification = "complete"` (§5.4). |
| I14 | `acceptance_criterion.status = "unresolved"` ⇒ `provenance = "project_policy"` and `adopted_by`/`adopted_on` are `null`; `"adopted"` requires both. A criterion is never adopted by inference. |
| I15 | For every size *t*, `d{t}.lower_bound ≤ d{t}.upper_bound` when both exist, and each `null` is preserved rather than filled (case E has one open end on each of two sizes). |
| I16 | `blockers` is exactly the set of prerequisites that are `false`, followed by the mass-balance blockers that apply (`outside_declared_criterion`, `acceptance_criterion_unresolved`), in that fixed order; it is non-empty whenever the state is `"withheld"`, and the `NOTE` `PSD_FINALITY_WITHHELD` is present exactly then. |

### 3.6 Worked example E1 — complete recovery (the two bounds coincide)

`M = 1000.000 g`, masses in grams, `U = 0`.

| Sieve | Opening (mm) | Retained (g) | `Rᵢ` (%) | `CRᵢ` (%) | `Pᵢ` both bounds (%) |
|---|---:|---:|---:|---:|---:|
| 3/4 in | 19.000 | 0.0 | 0.000 | 0.000 | 100.000 |
| 3/8 in | 9.500 | 60.0 | 6.000 | 6.000 | 94.000 |
| No. 4 | 4.750 | 130.0 | 13.000 | 19.000 | 81.000 |
| No. 8 | 2.360 | 240.0 | 24.000 | 43.000 | 57.000 |
| No. 16 | 1.180 | 160.0 | 16.000 | 59.000 | 41.000 |
| No. 30 | 0.600 | 130.0 | 13.000 | 72.000 | 28.000 |
| No. 40 | 0.425 | 60.0 | 6.000 | 78.000 | 22.000 |
| No. 50 | 0.300 | 50.0 | 5.000 | 83.000 | 17.000 |
| No. 100 | 0.150 | 40.0 | 4.000 | 87.000 | 13.000 |
| No. 200 | 0.075 | 30.0 | 3.000 | 90.000 | 10.000 |
| pan | — | 100.0 | — | — | — |

Checks: `R = 900.0 g`, `M_rec = 1000.0 g`, `U = 0.0 g`; `Σ Rᵢ = 90.0`, `pan % = 10.0`, I2 gives
100.00; I4 gives `P(finest) = 10.0` on both bounds.

`D₆₀ = 2.5756372878 mm`, `D₃₀ = 0.6657951046 mm`, `D₁₀ = 0.075 mm` (**on a single recorded point**, so
it is taken at that point rather than interpolated), hence `Cu = 34.3418305044` and `Cc = 2.2947492047`,
reported as `34.34` and `2.29`. Both bounds give these numbers, because `U = 0`, and the two size
bounds collapse to a point: `d10 = {lower: 0.075, upper: 0.075}`.

The status of this case is worth stating precisely, because it is the case that most invites a false
inference. `classification: "complete"` — nothing is missing, and the two bounds coincide.
`engineering_finality: "withheld"`, with all five verification prerequisites listed as blockers: a
closed mass balance says that the masses add up, and says nothing about whether the standard, its
clauses, the reporting precision, the arithmetic or the engineering authorization have been verified.
That is *not* a statement that the procedure implements the standard (it does not; `clause_review` is
`not_reviewed`), not a claim that the numbers are experimentally validated (they are not; the case is
constructed), and not a rejection of the computation (it is computed in full and is usable for
inspection and for the planned tests).

**This is the point of the correction:** a complete recovery is unaffected by it — the two bounds
collapse onto the number the earlier revision reported. The correction changes nothing about the
normal case and everything about the abnormal one.

### 3.7 Mass-balance cases A–E (synthetic, independently calculated)

Every case below is **constructed**, not measured. `M = 1000.000 g` throughout; case A is E1. Cases
B–D reuse E1's retained masses and change only the pan, so their **upper** curve *is* E1's curve and
their **lower** curve is E1's minus `unrecovered %` (invariant I1) — which makes the arithmetic
checkable by inspection.

| Case | Retained (g) | Pan (g) | `M_rec` (g) | `U` (g) | recovery % | unrecovered % | classification | finality |
|---|---:|---:|---:|---:|---:|---:|---|---|
| **A** complete | 900.0 | 100.0 | 1000.0 | 0.0 | 100.00 | 0.00 | `complete` | `withheld` (5 prerequisites) |
| **B** small loss | 900.0 | 95.0 | 995.0 | 5.0 | 99.50 | 0.50 | `within_declared_criterion` | `withheld` (5 + criterion) |
| **C** significant loss | 900.0 | 50.0 | 950.0 | 50.0 | 95.00 | 5.00 | `outside_declared_criterion` | `withheld` (5 + 2) |
| **D** material loss | 900.0 | 0.0 | 900.0 | 100.0 | 90.00 | 10.00 | `outside_declared_criterion` | `withheld` (5 + 2) |
| **E** availability flip (coarse set) | 780.0 | 100.0 | 880.0 | 120.0 | 88.00 | 12.00 | `outside_declared_criterion` | `withheld` (5 + 2) |

**Two independent ways to be withheld, and the table shows both.** **A** is complete and withheld
because none of the verification prerequisites of §5.4 is satisfied — a closed balance is not a
verified method. **B** is additionally withheld because the 1.0 % criterion it meets is a policy this
project wrote for itself. C–E add their mass-balance blockers on top. The classification column is
unaffected by any of this: A stays `complete`, and no result is downgraded, refused or given a
different classification for want of verification (§5.4, I12).

Sum of retained percentages is 90.00 in A–D and 78.00 in E; `Σ R + pan % + unrecovered % = 100.00` in
all five (I2); `Σ R + pan %` is 100.00, 99.50, 95.00, 90.00 and 88.00 respectively — the column that
is *not* forced to 100.

**Sizes and coefficients, per curve** — the columns are the *curve the value was computed on*, and the
size bounds follow from them by the reversal of §6.5:

| Case | computed on | `D₁₀` (mm) | `D₃₀` (mm) | `D₆₀` (mm) | `Cu` indicator | `Cc` indicator |
|---|---|---:|---:|---:|---:|---:|
| A | either (identical) | 0.075000 | 0.665795 | 2.575637 | 34.341831 | 2.294749 |
| B | upper passing bound | 0.075000 | 0.665795 | 2.575637 | 34.341831 | 2.294749 |
| B | lower passing bound | 0.084185 | 0.683342 | 2.613446 | 31.044206 | 2.122411 |
| C | upper passing bound | 0.075000 | 0.665795 | 2.575637 | 34.341831 | 2.294749 |
| C | lower passing bound | 0.212132 | 0.863603 | 2.979700 | 14.046440 | 1.179911 |
| D | upper passing bound | 0.075000 | 0.665795 | 2.575637 | 34.341831 | 2.294749 |
| D | lower passing bound | 0.369728 | 1.120179 | 3.447152 | 9.323490 | 0.984538 |
| E | upper passing bound | **null** | 0.841427 | 11.969250 | **null** | **null** |
| E | lower passing bound | 0.075000 | 3.654059 | **null** | **null** | **null** |

Restated as the bounds the result publishes (§5.3) — the reversal is visible here, and it is the
single easiest thing to get wrong in the whole procedure:

| Case | `d10.lower` / `upper` (mm) | `d30.lower` / `upper` (mm) | `d60.lower` / `upper` (mm) |
|---|---|---|---|
| A | 0.075000 / 0.075000 | 0.665795 / 0.665795 | 2.575637 / 2.575637 |
| B | 0.075000 / 0.084185 | 0.665795 / 0.683342 | 2.575637 / 2.613446 |
| C | 0.075000 / 0.212132 | 0.665795 / 0.863603 | 2.575637 / 2.979700 |
| D | 0.075000 / 0.369728 | 0.665795 / 1.120179 | 2.575637 / 3.447152 |
| E | **null** / 0.075000 | 0.841427 / 3.654059 | 11.969250 / **null** |

Case E is the one to read twice, because the reversal of §6.5 is what produces the open ends:

- `d10`: **no lower bound** — the upper passing curve never reaches 10 % (its lowest value is
  22.00 %), so nothing in the data rules out a much finer `D₁₀`, *or no `D₁₀` at all*; the **upper**
  bound is 0.075 mm, from the lower passing curve.
- `d60`: the other way round — a finite **lower** bound of 11.969 mm from the upper passing curve,
  and **no upper bound**, because the lower passing curve peaks at 58.00 %, so nothing rules out a
  much coarser `D₆₀`, or none at all.

Two open ends, no fill-in: an undefined end is published as `null` and never replaced by the other
end, by a measured value, or by a guess.

**Materiality** (largest relative difference over the sizes present on both bounds):

| Case | `D₁₀` | `D₃₀` | `D₆₀` | max | diagnostic |
|---|---:|---:|---:|---:|---|
| A | 0.00 % | 0.00 % | 0.00 % | 0.00 % | none |
| B | **12.25 %** | 2.64 % | 1.47 % | **12.25 %** | `PSD_GRADATION_SENSITIVE_TO_MASS_LOSS` |
| C | 182.84 % | 29.71 % | 15.69 % | 182.84 % | `PSD_GRADATION_SENSITIVE_TO_MASS_LOSS` |
| D | 392.97 % | 68.25 % | 33.84 % | 392.97 % | `PSD_GRADATION_SENSITIVE_TO_MASS_LOSS` |
| E | — | 334.27 % | — | 334.27 % | `PSD_GRADATION_SENSITIVE_TO_MASS_LOSS` |

What the five cases establish:

- **B is the uncomfortable one.** A 0.50 % loss — inside the project's own criterion — moves `D₁₀` by
  12.25 %, because the curve is steep between 0.150 mm (12.50 %) and 0.075 mm (9.50 %). The result is
  within the criterion and simultaneously flagged as sensitive. Both statements are true; reporting
  only the first would be misleading, and neither makes the result final.
- **C and D show the failure mode the earlier model hid.** At 5 % loss the reported `D₁₀` would have
  been 0.075 mm with `Cu = 34.34` (the upper passing bound, which is what the old formula computed);
  the lower passing bound gives 0.212 mm and `Cu = 14.05`. At
  10 % the two disagree by a factor of 4.9 in `D₁₀` and 3.7 in `Cu` — differences that change how the
  material would be described. No classification criterion is applied here (D2487 is out of scope),
  and none is needed to see that the earlier revision was presenting one end of a wide interval as
  if it were the answer.
- **E shows availability, not just value.** With a coarse specimen and 12 % missing, `D₆₀` can be
  computed on the upper passing bound (11.97 mm) and not on the lower passing bound (whose highest
  value is 58.00 %), while `D₁₀` can be computed on the lower passing bound (0.075 mm, a single
  recorded point) and not on the upper passing bound (whose lowest value is 22.00 %). `Cu` and `Cc`
  therefore exist on neither curve. A procedure that reported one curve would have answered a
  question it cannot answer.

### 3.8 What the previous model would have reported

The earlier revision's single curve is, numerically, the **upper passing bound**. For case D it
would have reported `D₁₀ = 0.075 mm`, `Cu = 34.34`, `Cc = 2.29`, `status: ok`, with the 10 % difference
between the basis and the recovered mass as a footnote — a material described from a specimen that
had lost a tenth of its mass, with the missing tenth assumed to be the finest tenth. The corrected
model reports both bounds, withholds finality, and states that the answer could be `Cu = 9.32`.

The cost of the correction in the normal case is zero: for case A, and every specimen with a
complete recovery, both bounds are the same numbers.

## 4. Sieve data model

**Entry** (one sieve):

| Field | Type | Required | Meaning |
|---|---|---|---|
| `sieve` | string | no | The laboratory's designation, e.g. `"No. 4"`, `"3/4 in"`, `"2.00 mm"`. Echoed verbatim; free text, never parsed. |
| `opening` | number | yes | Nominal opening in `opening_unit`. Must be finite and `> 0`. |
| `retained_mass` | number | yes | Mass retained on this sieve, in `mass_unit`. Must be finite and `≥ 0`. |

- **The opening is the physics; the label is provenance.** If `sieve` is absent, the label is
  generated as `"<opening> <opening_unit>"` and the row records `label_source: "generated"` — a
  missing label cannot change a result, so it is not an error.
- **Identical openings are refused** (`PSD_DUPLICATE_OPENING`), not summed: two entries for one
  opening would make "the mass retained on that opening" ambiguous, and merging them is a
  laboratory decision, not a software one. The diagnostic says to combine them at source.
- **A zero retained mass is legitimate** and produces a `NOTE` (`PSD_ZERO_RETAINED_MASS`): it means
  no particles in that interval, and it creates a plateau in the curve, which §6.3 handles.
- **The pan is its own field**, not a pseudo-sieve with opening 0. A zero opening has no
  logarithm and would poison every interpolation and every plot.
- **Minimum data:** at least one sieve plus a pan. One sieve yields a one-point curve (legal, and
  flagged as sparse); no sieve entry is refused (`PSD_NO_SIEVE_ENTRIES`).
- **Ordering:** the supplied order is preserved in `input` (echoed by the serialiser) and the
  canonical order is descending opening. The result lists `order_normalised: true|false`.

---

## 5. Input and output contract

### 5.1 Input document

```json
{
  "mass_unit": "g",
  "opening_unit": "mm",
  "total_dry_mass": 1000.0,
  "pan_mass": 100.0,
  "sieves": [
    {"sieve": "3/4 in", "opening": 19.0,  "retained_mass": 0.0},
    {"sieve": "3/8 in", "opening": 9.5,   "retained_mass": 60.0},
    {"sieve": "No. 4",  "opening": 4.75,  "retained_mass": 130.0},
    {"sieve": "No. 8",  "opening": 2.36,  "retained_mass": 240.0},
    {"sieve": "No. 16", "opening": 1.18,  "retained_mass": 160.0},
    {"sieve": "No. 30", "opening": 0.6,   "retained_mass": 130.0},
    {"sieve": "No. 40", "opening": 0.425, "retained_mass": 60.0},
    {"sieve": "No. 50", "opening": 0.3,   "retained_mass": 50.0},
    {"sieve": "No. 100","opening": 0.15,  "retained_mass": 40.0},
    {"sieve": "No. 200","opening": 0.075, "retained_mass": 30.0}
  ],
  "sample_id": "BH-01/S1",
  "notes": "Reference case E1: complete recovery, D60 and D30 interpolated, D10 on a recorded point"
}
```

The zero retained on the 3/4-in sieve is deliberate: it is a legitimate reading that yields a
plateau at 100 % passing and a `PSD_ZERO_RETAINED_MASS` note. It also shows why a plateau must not be
interpolated across (§6.3, rule 1).

**Field table and validation matrix.** Every row is a test (§8); "on failure" names the diagnostic
and its severity (`ERROR` means no result).

| Field | Type | Allowed | On failure |
|---|---|---|---|
| `mass_unit` | string | any `pint` mass unit (`g`, `kg`, `mg`, `lb`, …) | `PSD_FIELD_MISSING` / `PSD_UNKNOWN_MASS_UNIT` (ERROR) |
| `opening_unit` | string | `mm` (default), `um`, `µm`, `in` | `PSD_UNKNOWN_OPENING_UNIT` (ERROR) |
| `total_dry_mass` | number | finite, `> 0` | `PSD_FIELD_MISSING` / `PSD_FIELD_TYPE_INVALID` / `PSD_VALUE_NOT_FINITE` / `PSD_TOTAL_MASS_NOT_POSITIVE` (ERROR) |
| `pan_mass` | number | finite, `≥ 0` | same family (ERROR) |
| `sieves` | array | length `≥ 1` | `PSD_FIELD_MISSING` / `PSD_FIELD_TYPE_INVALID` / `PSD_NO_SIEVE_ENTRIES` (ERROR) |
| `sieves[i]` | object | see §4 | `PSD_SIEVE_ENTRY_INVALID` (ERROR) |
| `sieves[i].opening` | number | finite, `> 0`, distinct | `PSD_OPENING_NOT_POSITIVE` / `PSD_DUPLICATE_OPENING` (ERROR); `PSD_OPENING_OUTSIDE_STANDARD_SCOPE` (WARNING) outside 0.075–75 mm |
| `sieves[i].retained_mass` | number | finite, `≥ 0`, `≤ total_dry_mass` | `PSD_NEGATIVE_MASS` / `PSD_COMPONENT_MASS_EXCEEDS_TOTAL` (ERROR) |
| `sieves[i].sieve` | string | free text | label generated (no diagnostic; `label_source: "generated"`) |
| `sample_id`, `notes` | string | free text | echoed; never affects arithmetic |

**Optional inputs deliberately absent from v1.** No `wash_mass`, no `fines_percent`, no
`reporting_method`, no `allow_extrapolation`, no `redistribute_loss`, no `recovery_tolerance` override
and **no `finality` or `approved` flag**. A tolerance supplied by the user would let the answer's
classification be chosen by the person asking, and a flag would let finality be asserted rather than
earned; both are the mechanism this correction removes. `Q2`, `Q4`, `Q5`, `Q10`, `Q11`.

### 5.2 Contract alternatives evaluated

The decisive question is the denominator, so it is evaluated three ways.

| Option | Verdict | Reason |
|---|---|---|
| **D-total** — percentages on `M`, passing reported as the two bounds | **Adopted** | Percentages describe the specimen that went in; the bounds are exact consequences of the data and assume nothing about where the missing mass sits. |
| **D-recovered** — percentages on `M_rec` | **Rejected** | The curve would describe only the material that came back, and every percentage would shift with the recovery efficiency — a procedural artefact, not a property of the soil. It also hides the loss inside every number instead of reporting it once. |
| **D-renormalised** — retained masses scaled by `M/M_rec` | **Rejected** | The same objection, plus it fabricates masses that were never weighed. |
| **P2** — explicit `pan_mass` required | **Adopted** | Without it the finest recorded passing value is unknown (`P^lo(finest) = pan %`) and the balance cannot be closed. Deriving the pan as `M − Σmᵢ` would convert every gram of loss into fines — the exact error this correction removes. |
| **P3** — optional wash-fines mass (`D1140`) folded into the curve | **Rejected for v1** | Two determinations, two specimens, two mass bases; reconciliation needs text that has not been read. `Q2`. |
| **P4** — per-sieve mass units | **Rejected** | One `mass_unit` per document, as in the existing procedures. |
| **P5** — openings in millimetres only | **Rejected** | Inch-designated sieves are ubiquitous and D6913 designates sieves that way. One `pint` helper is cheaper than a transcription error. |
| **P6** — no finality gate; always report one curve | **Rejected** | This is the defect under correction: it presents an assumption as a measurement. |
| **P7** — finality granted when the recovery is complete | **Rejected** | Closure of the mass balance is not verification of the standard, the clauses, the reporting precision, the arithmetic or the authorization. Replaced by the five prerequisites of §5.4, all unmet in V1. |

### 5.3 Result schema

```json
{
  "sample_id": "BH-01/S1",
  "notes": "…",
  "input_units": {"mass_unit": "g", "opening_unit": "mm"},
  "mass_balance": {
    "total_dry_mass_kg": 1.0,
    "sieve_retained_total_kg": 0.9,
    "pan_mass_kg": 0.1,
    "recovered_mass_kg": 1.0,
    "unrecovered_mass_kg": 0.0,
    "recovery_percent": 100.0,
    "unrecovered_percent": 0.0,
    "pan_percent": 10.0,
    "classification": "complete"
  },
  "acceptance_criterion": {
    "percent": 1.0,
    "provenance": "project_policy",
    "status": "unresolved",
    "adopted_by": null,
    "adopted_on": null,
    "statement": "no clause of the cited standard has been read by this project, so whether it prescribes a mass-recovery criterion, and what value, is not known here. 1.0 % is a policy of this project, adopted by no one."
  },
  "engineering_finality": {
    "state": "withheld",
    "scope": "result_usability",
    "prerequisites": {
      "standard_and_edition_verified": false,
      "procedural_clauses_reviewed": false,
      "reporting_precision_method_verified": false,
      "independent_calculation_validated": false,
      "engineering_review_authorized": false
    },
    "blockers": [
      "standard_and_edition_verified",
      "procedural_clauses_reviewed",
      "reporting_precision_method_verified",
      "independent_calculation_validated",
      "engineering_review_authorized"
    ]
  },
  "curve": [
    {
      "position": 2,
      "sieve": "3/8 in",
      "label_source": "recorded",
      "opening_mm": 9.5,
      "retained_mass_kg": 0.06,
      "percent_retained": 6.0,
      "cumulative_percent_retained": 6.0,
      "percent_passing_lower_bound": 94.0,
      "percent_passing_lower_bound_reported": 94.0,
      "percent_passing_upper_bound": 94.0,
      "percent_passing_upper_bound_reported": 94.0
    }
  ],
  "curve_extent": {
    "sieve_count": 10,
    "coarsest_opening_mm": 19.0,
    "finest_opening_mm": 0.075,
    "finest_passing_lower_bound": 10.0,
    "finest_passing_upper_bound": 10.0,
    "order_normalised": false
  },
  "characteristic_size_bounds_mm": {
    "interpolation": "log_linear",
    "d10": {"lower_bound": 0.075, "upper_bound": 0.075},
    "d30": {"lower_bound": 0.6657951046192743, "upper_bound": 0.6657951046192743},
    "d60": {"lower_bound": 2.5756372878280227, "upper_bound": 2.5756372878280227}
  },
  "coefficient_indicators": {
    "from_upper_passing_bound": {
      "cu": 34.3418305044, "cc": 2.2947492047,
      "cu_reported": 34.34, "cc_reported": 2.29
    },
    "from_lower_passing_bound": {
      "cu": 34.3418305044, "cc": 2.2947492047,
      "cu_reported": 34.34, "cc_reported": 2.29
    }
  },
  "max_relative_difference_percent": 0.0,
  "reporting": {"percent_decimals": 1, "coefficient_decimals": 2},
  "calculation_notes": ["…"]
}
```

Rules for the schema:

- **There is no single `percent_passing` field, and no field called `measured`.** Both curves are
  bounds; the lower one uses only the recovered material (`100·Fᵢ/M`) and the upper one counts all
  unrecovered mass as passing (`100·(Fᵢ + U)/M`). With `U = 0` they are equal (I5), which is the
  ordinary case, and the pair still tells the reader that.
- **Sizes are interval ends named for the quantity they bound**, not for the curve they came from;
  §6.5 gives the reversal and §3.7 tabulates it both ways. An undefined end is `null`, kept, never
  filled (I15).
- **`coefficient_indicators` are indicators**, computed on each curve. They are not interval bounds
  and are not named as such (§6.5). Each pair carries the full-precision value and, as
  `cu_reported`/`cc_reported`, the figure a report would show at `reporting.coefficient_decimals`;
  the rounded figure is never used in any later calculation, and it is `null` exactly when its value
  is `null`.
- **`mass_balance.classification`** is one of `complete`, `within_declared_criterion`,
  `outside_declared_criterion`, derived by the rules of §5.4. It says nothing about finality.
- **`acceptance_criterion`** carries the number *and its provenance*. In v1 `status` is always
  `unresolved`, `provenance` is always `project_policy`, and `adopted_by`/`adopted_on` are `null`;
  a test pins that `adopted` cannot appear without both fields (I14).
- **`engineering_finality`** is the only place in the result where finality is expressed. No other
  field, and no key containing `final`, may appear (pinned by a schema test). In V1 every
  prerequisite is `false` and every `blockers` list is therefore non-empty — including for this
  example, whose recovery is complete (§5.4).
- Every number is finite by construction, except the `null`s that mean "not determined".

### 5.4 Three axes, deterministic rules, and why finality is withheld

Two earlier revisions of this specification compressed two or three different questions into one field.
The first used `mass_balance.status: "final" | "provisional"`, gated on a 1.0 % criterion that the same
document called an unresolved policy. The second separated the axes but still let a complete mass
recovery grant finality — which is the same error one step further out: closure of the mass balance is
not verification of the method that produced it. Both are withdrawn. Three axes are computed
separately, and **no axis can be inferred from another**:

| Axis | Where it lives | What it means | Who sets it |
|---|---|---|---|
| **1. Computational completeness** | document `status` (`ok` / `rejected`) | the calculation and its trace were produced, or the input was refused | the existing serialiser; unchanged |
| **2. Mass-balance acceptability** | `mass_balance.classification` + `acceptance_criterion` | how the recovery compares with a *declared* criterion, and whose criterion it is | the procedure, by comparison |
| **3. Engineering finality** | `engineering_finality.state` + `prerequisites` | whether the *determination* may be presented as finalized, which depends on verification this project has not performed | the procedure, from the recorded prerequisite states |

Axis 1 is not duplicated inside the result: a rejected input has no result, so within a result
completeness is always true. Axis 2 is a statement about masses and nothing else. Axis 3 is a statement
about **evidence**, and it is derived from a fixed set of prerequisites that are recorded in the result
rather than asserted in prose.

**Classification (axis 2), in this order — unchanged, and independent of axis 3:**

```
U := unrecovered mass,  M := basis,  unrecovered % := 100·U/M

classification := "complete"                  if |U| ≤ COMPLETE_RECOVERY_RELATIVE_TOLERANCE · M
               := "within_declared_criterion" if unrecovered % ≤ acceptance_criterion.percent
               := "outside_declared_criterion" otherwise
```

The `complete` test is a numerical tolerance of 1e-12 relative, not an engineering one: it exists so
that a set of recorded masses whose sum is the basis to within binary floating-point resolution is
recognised as complete, and it can never turn a real loss into a complete recovery (1e-12 of a
kilogram is a picogram). Nothing downstream may downgrade `complete` because verification is missing —
that would falsify the mass balance to express an unrelated deficiency.

**Finality (axis 3): the prerequisites.** Five things must be true, and each must be recorded, before
a determination may be finalized:

| Key | Requirement | State today |
|---|---|---|
| `standard_and_edition_verified` | The cited standard and the edition in force are verified against the publisher's own record, not an index or a reseller listing. | `false` — the *designation* and *edition* are verified (`E-1`, `D6`), but the edition has not been read or confirmed in its current form. |
| `procedural_clauses_reviewed` | The clauses this procedure depends on — mass basis, specimen mass, sieving execution, mass-balance criterion, reporting table — have been read and reconciled with what is implemented. | `false` — `clause_review: not_reviewed` for `astm-d6913-17-2025`. |
| `reporting_precision_method_verified` | The standard's own recording-precision selection (Methods A/B) has been read, and the project's 0.1 % policy is either shown to match it or recorded as a deviation. | `false` — `Q4` is open and the policy is documented *not* to be Method B. |
| `independent_calculation_validated` | The arithmetic has been checked against an independent route, and — for a finality claim about a *method* — against a reference case with documented provenance. | `false` — the hand cases and the bisection cross-check are planned, and the five synthetic cases are constructed, not experimental. |
| `engineering_review_authorized` | A named person has reviewed the result and authorized its presentation, recorded with a date, as `HumanReview` is recorded in `core/contract.py`. | `false` — no reviewer exists (`D3` of `docs/standards/decisions.md`). |

**The rule, in full:**

```
state := "granted"  if  all five prerequisites are true
                    and classification != "outside_declared_criterion"
                    and (classification = "complete" or acceptance_criterion.status = "adopted")
      := "withheld" otherwise

blockers := [prerequisite keys that are false, in the fixed order above]
         + ["outside_declared_criterion"]                 if classification = "outside_declared_criterion"
         + ["acceptance_criterion_unresolved"]            if acceptance_criterion.status = "unresolved"
                                                          and classification != "complete"
```

The two halves are consistent by construction: a `granted` state can only occur when every prerequisite
is true, so no prerequisite blocker exists, and when the criterion is either unnecessary (complete
recovery) or adopted, so no criterion blocker exists either. `blockers` is therefore empty exactly when
finality is granted (I16).

**In V1 every prerequisite is `false`, so every result is `withheld`** — including case A, whose
recovery is complete. The exact V1 outcome per case is in §3.7; the complete recovery keeps its
`complete` classification and its `PSD_MASS_BALANCE_COMPLETE` note, and additionally carries
`PSD_FINALITY_WITHHELD` naming the five outstanding prerequisites.

**Why completeness does not confer finality.** Complete recovery establishes one thing: the recorded
masses account for the recorded basis. It establishes nothing about whether the reduction follows the
standard's clauses, whether the recording precision is the one the standard prescribes, whether the
interpolation convention is the one the laboratory reads, whether the arithmetic is right, or whether
any qualified person has looked at the result. Each of those is a separate, documented act, and each is
listed above. Granting finality on a closed balance would let the mass balance stand as a proxy for all
five — the same substitution this project rejects in the opposite direction when it refuses to let a
policy threshold stand as a norm. It is also the substitution that would make the word `final` mean
"nothing was spilled" rather than "the determination is sound".

**Why a withheld result is still a result.** `engineering_finality` describes what may be *presented as
finalized*. It never withholds the numbers: a valid input produces `status: ok`, the full curve, both
bounds, the size bounds and the classification, and remains usable for inspection, for comparison and
for the verification work itself. The `NOTE PSD_FINALITY_WITHHELD` carries the blocker list, so a CLI
user sees the state on stderr and a JSON reader sees it in `diagnostics`; no `ERROR` is raised, because
nothing about the computation failed.

**The exhaustive V1 outcome** (this replaces the earlier truth table; `status` is `ok` in every row
shown, and a rejected input produces no result at all):

| Classification | Prerequisites | Mass-balance blockers | Finality | `blockers` |
|---|---|---|---|---|
| `complete` | all false (V1) | none | **`withheld`** | the 5 prerequisite keys |
| `within_declared_criterion` | all false (V1) | `acceptance_criterion_unresolved` | **`withheld`** | 5 keys + `acceptance_criterion_unresolved` |
| `outside_declared_criterion` | all false (V1) | `outside_declared_criterion`, `acceptance_criterion_unresolved` | **`withheld`** | 5 keys + both |
| `complete`, or `within_declared_criterion` with an adopted criterion | all true | none | `granted` | empty — **not reachable in V1** |
| `outside_declared_criterion` | all true | `outside_declared_criterion` | `withheld` | that one key — **not reachable in V1** |
| `within_declared_criterion` | all true | `acceptance_criterion_unresolved` | `withheld` | that one key — **not reachable in V1** |

**The extension path is defined, not open-ended.** Closing a prerequisite means recording it: a
registry entry with its source and date, a clause-review status change, a verification record, a
reference case with documented provenance, and an authorization with a name and a date. When all five
are recorded as `true`, the result reports them and the rule above grants finality without any change
to the schema. Until then the state is `withheld` and the blockers say exactly what is missing, one
key per missing prerequisite — a to-do list that is machine-readable and cannot be mistaken for a
quality claim.

**What finality is not.** It is scoped to `result_usability`, not to the mass balance alone: it says
"this determination may be presented as finalized", and nothing more. It is not a verification status,
not a statement of ASTM compliance, not an acceptance of the standard's procedure, and not experimental
validation. The document's `verification` block still reports what has actually been checked, and the
conformance note still states what the result is and is not.

**Consumer rules.** Read `engineering_finality.state` before presenting a curve. In V1 it is always
`withheld`: plot the band, report the classification, and do not describe the output as a finalized
PSD determination. When finality is eventually granted, the blockers list is the evidence that it was.

### 5.5 Trace

`TraceStep` carries one scalar per step, so the curve is derived in the trace and tabulated in the
result. For `n` sieves the trace is `4n + k` steps:

| Steps | Label pattern | Expression example |
|---|---|---|
| 1–3 | `total_dry_mass`, `sieve_retained_total`, `pan_mass` | `recorded mass, converted to kg` (`source` echoes the input) |
| per sieve *i*, ×4 | `sieve_{i}_percent_retained`, `sieve_{i}_cumulative_percent_retained`, `sieve_{i}_percent_passing_lower_bound`, `sieve_{i}_percent_passing_upper_bound` | `(total_dry_mass - cumulative_retained - unrecovered_mass) / total_dry_mass x 100` |
| then | `recovered_mass`, `unrecovered_mass`, `recovery_percent`, `unrecovered_percent`, `pan_percent` | `total_dry_mass - recovered_mass` |
| then | `max_relative_difference_percent` | `largest relative difference between the two passing bounds` |
| then | `d10_lower_bound`, `d10_upper_bound`, `d30_…`, `d60_…`, `cu_from_upper_passing_bound`, `cu_from_lower_passing_bound`, `cc_…` — only those computed | `log-linear interpolation on the upper passing bound between No. 4 (4.75 mm) and No. 8 (2.36 mm)` |

A third party must reproduce every reported number from the trace plus the echoed input.
`unrecovered_percent` appears as its own step precisely so that the width of the band is not left to
be inferred, and it is also the one quantity from which the classification of §5.4 follows — the trace
therefore contains everything needed to re-derive axis 2. Axis 3 is not a computed number at all: it
follows from the classification, `acceptance_criterion.status` and the `prerequisites` record, all of
which appear in the result, so the finality state can be re-derived without the trace and the trace
cannot contradict it.

### 5.6 Contract self-description (sketch, to be completed at step 7)

| Contract field | Value |
|---|---|
| `procedure_id` / `version` | `particle_size_distribution` / `1.0.0` |
| `basis_type` | `NORMATIVE` (it reduces a standard's determination to numbers) |
| `standards` | `("astm-d6913-17-2025",)` |
| `literature` | `("das-principles-7e-ch2-gradation",)` |
| `clause_review_status` | `not_reviewed` |
| `verification_status` | `TECHNICALLY_CHECKED` at first green, `BENCHMARK_VERIFIED` once the hand-calculated cases pass; **never** `HUMAN_REVIEWED` without a named reviewer |
| `input_units` | selectors and fields as in §5.1 |
| `output_units` | percentages `%`, lengths `mm`, `cu`/`cc` `1`, masses `kg` |
| `assumptions` | ≥ 8, including: the basis is the mass placed on the top sieve; every mass is dry and from one specimen; openings are nominal and correct; the pan holds the material passing the finest sieve; **the unrecovered mass has an unknown size distribution, and the result reports the two extreme assignments rather than choosing one**; the log-linear convention of §6.2 holds between sieves |
| `limitations` | ≥ 10, including: only the reduction is implemented; composite sieving, washing and hydrometer are excluded; **no unmeasured mass is assigned to any fraction, so an incomplete recovery yields a band, not a curve**; **no result in this release is final — a complete or acceptable recovery does not verify the standard, its procedural clauses, the reporting precision, the arithmetic or the engineering authorization, and each of the five is an outstanding prerequisite**; no uncertainty is propagated beyond the band; percentages depend on the recorded `total_dry_mass`; size bounds inherit the interpolation convention |
| `deviations` | the standard's recording-precision selection (Methods A/B) is not implemented; the recovery criterion is this project's policy rather than a cited requirement; the conventional single-curve result is reported as one bound of the pair, not as the result; finality is withheld for every result rather than granted by policy or by a closed balance |

## 6. Interpolation methodology

### 6.1 Why a semi-log axis, and what that implies numerically

The gradation curve is read and drawn with **logarithmic diameter against arithmetic percent
passing**; that presentation is what makes a graded soil's curve straight between sieves and is the
convention the academic reference explains. A straight segment on that plot *is* a straight line in
`(log₁₀ d, P)`.

Reading `D₁₀` off such a plot is therefore **linear interpolation in `log₁₀ d`**, not in `d`.
Computing it by interpolating the diameter linearly would produce a value that does not correspond
to the drawing that laboratories and textbook figures actually use — on the E1 interval
(4.75 mm, 81 %) → (2.36 mm, 57 %), `D₆₀` is **2.57564 mm** log-linearly and **2.65875 mm** linearly,
a difference of **3.23 %**, which is far above the reporting precision. The linear variant is
rejected (`D4.5`).

The method is applied **independently to each of the two passing bounds** of §3. A value is never
copied from one curve to the other, and a curve that cannot determine a size leaves that end
undefined even when its sibling can (case E, §3.7). Because a higher passing curve reaches a target
percentage at a smaller diameter, the results are published with the direction reversed: §6.5 states
it and §3.7 tabulates it.

### 6.2 Closed form

For a target percentage `t`, with points ordered by descending opening and therefore ascending
percentage (`d₁ > d₂ > …`, `P₁ > P₂ > …`), find the bracketing pair with `P_k > t > P_{k+1}` and

```
log₁₀ D_t = log₁₀ d_k + (t − P_k) · (log₁₀ d_{k+1} − log₁₀ d_k) / (P_{k+1} − P_k)
D_t       = 10 ** log₁₀ D_t
```

Equivalent, and the form to state in the docstring: `D_t = d_k^(1−w) · d_{k+1}^w` with
`w = (t − P_k)/(P_{k+1} − P_k)`.

### 6.3 Boundary rules (in this order)

| # | Condition | Behaviour | Diagnostic |
|---|---|---|---|
| 1 | `t` lies on a **plateau** — two or more recorded points within `1e-9` of `t` | `D_t = null`: every diameter between the plateau's ends has that passing value, so the diameter at `t` is not unique, and the midpoint is **not** invented | `PSD_D{T}_NOT_DETERMINABLE` (WARNING) + `PSD_CURVE_PLATEAU` (NOTE, once) |
| 2 | `t` equals exactly **one** recorded `Pᵢ` (including the first and last point) | return `dᵢ` **exactly**; trace records "recorded point" | none |
| 3 | `t` is strictly between two adjacent recorded values | interpolate as in §6.2 | none |
| 4 | `t` outside `[min Pᵢ, max Pᵢ]` | `D_t = null`; **no extrapolation** | `PSD_D{T}_NOT_DETERMINABLE` (WARNING) |
| 5 | fewer than two recorded points | `D_t = null` | as in 4 |

Two ordering traps are pinned by these rules, and both are easy to get wrong:

- **The scan for a recorded point must cover every point, including the last.** In E1 the target
  `t = 10` is the *last* point of the curve; an implementation that only tests the left-hand end of
  each interval reports "not determinable" and silently loses `D₁₀`, and with it `Cu` and `Cc`.
- **Rule 1 must precede rule 2.** A plateau occurs whenever a sieve retains nothing, so a specimen
  with zero on its finest sieve has equal passing values at its two finest openings. If the target
  happens to equal that value, the first matching point is returned by a naive scan and the answer
  looks precise while it is arbitrary. A redesigned version of case E hit exactly this: with zero on
  the 0.075 mm sieve, `D₁₀` was "measured" at 0.150 mm when every diameter from 0.075 to 0.150 has
  the same passing percentage.

The single equality tolerance `PERCENT_EQUALITY_TOLERANCE = 1e-9` percentage points serves both the
"on a recorded point" test and the plateau test. It is a numerical constant, not an engineering
tolerance; it sits six orders of magnitude below the 0.1 % reporting precision.

### 6.4 Verification of the method itself

- **Closed form vs. bisection.** The property tests solve the same equation by bisection on the
  piecewise `(log d, P)` polyline to 1e-12 and require agreement with the closed form — an
  independent numerical route, not a restatement.
- **Monotonicity.** For `t` increasing across an interval, the returned `D_t` increases.
- **Containment.** `d_{k+1} < D_t < d_k` strictly whenever the value is interpolated (I8).
- **Endpoint agreement.** For `t` equal to a recorded percentage, the returned value is the *same
  float* as the recorded opening, not merely close.

---

### 6.5 From passing bounds to size bounds: the direction reverses

The two passing curves of §3 are pointwise ordered, `L(d) ≤ U(d)` for every diameter. The size at which
a curve reaches a given percentage moves the **other way**: a curve reporting more passing everywhere
reaches `t` at a *smaller* diameter. Therefore

```
D_t(U) ≤ D_t(true) ≤ D_t(L)
```

that is: **the upper passing bound produces the lower size bound, and the lower passing bound produces
the upper size bound.** The result publishes the sizes under the names `lower_bound` and `upper_bound`
(because those name the quantity being bounded), and §3.7 shows the arithmetic both ways round so that
nobody has to take this paragraph on trust:

| Quantity | `lower_bound` comes from | `upper_bound` comes from |
|---|---|---|
| `d10`, `d30`, `d60` | the **upper** passing curve (all unrecovered mass as fines) | the **lower** passing curve (unrecovered mass counted as retained) |
| `Cu`, `Cc` indicators | computed *on* each curve, reported per curve, **not** an interval bound | as for the lower |

Three limits on what these bounds mean, so that they are not read as more:

1. **They are exact bounds given the interpolation convention of §6.2.** Between sieves the curve is not
   measured at all; the bounds are exact for the recorded sieves and inherit the log-linear convention
   between them. A different interpolation convention would move both ends.
2. **An undefined end stays undefined.** If a curve never reaches `t`, that side of the interval is open
   in the strong sense: not only is the bound unknown, it is not even established that the size exists
   (case E). `null` expresses exactly that and is never filled (§3.7, I15).
3. **`Cu` and `Cc` are indicators, not bounds.** A ratio of two intervals is *not* the ratio of its ends:
   `Cu_true ∈ [D60_lo/D10_hi, D60_hi/D10_lo]`, which is wider than either per-curve value and can be
   unbounded when an end is open. The result therefore reports `Cu` and `Cc` computed on each curve,
   names them as indicators, and claims no interval for them. Anyone who needs a bounded `Cu` can form it
   from the published size bounds and must accept the wider interval it implies.

## 7. Diagnostic policy

### 7.1 Inheritance

Severity semantics are the core's, unchanged: `ERROR` blocks the result, `WARNING` flags an
unusual-but-reportable outcome, `NOTE` is informational. The vocabulary is pinned by a
`TestDiagnosticVocabulary`-style test, exactly as for `specific_gravity` and `water_content`.

### 7.2 Vocabulary (31 codes)

| Code | Severity | Condition |
|---|---|---|
| `PSD_FIELD_MISSING` | ERROR | A required field is absent. |
| `PSD_FIELD_TYPE_INVALID` | ERROR | Wrong JSON type. |
| `PSD_VALUE_NOT_FINITE` | ERROR | `NaN` / `±Infinity` in a numeric field. |
| `PSD_UNKNOWN_MASS_UNIT` | ERROR | `mass_unit` is not a mass unit that `pint` recognises. |
| `PSD_UNKNOWN_OPENING_UNIT` | ERROR | `opening_unit` is not an accepted length unit. |
| `PSD_NO_SIEVE_ENTRIES` | ERROR | `sieves` is empty. |
| `PSD_SIEVE_ENTRY_INVALID` | ERROR | An entry is not an object, or lacks `opening` / `retained_mass`. |
| `PSD_OPENING_NOT_POSITIVE` | ERROR | Opening ≤ 0 (no logarithm exists). |
| `PSD_DUPLICATE_OPENING` | ERROR | Two entries share an opening after conversion to mm. |
| `PSD_NEGATIVE_MASS` | ERROR | Any mass is negative. |
| `PSD_TOTAL_MASS_NOT_POSITIVE` | ERROR | `total_dry_mass ≤ 0`. |
| `PSD_COMPONENT_MASS_EXCEEDS_TOTAL` | ERROR | A retained or pan mass exceeds `total_dry_mass`. |
| `PSD_RECOVERED_MASS_EXCEEDS_TOTAL` | **ERROR** (was WARNING) | `M_rec > M`, i.e. `U < 0`. The basis is contradicted and the bound interval inverts (`P^up < P^lo`), so no PSD is computable. |
| `PSD_PASSING_OUT_OF_BOUNDS` | ERROR | Any passing value outside `[0, 100]`, or `P^lo > P^up`. |
| `PSD_CURVE_NOT_MONOTONIC` | ERROR | `CR` decreases at some opening, so passing increases with diameter. The offending pair is named. |
| `PSD_OUTSIDE_DECLARED_CRITERION` | WARNING | `unrecovered % > acceptance_criterion.percent`, i.e. `classification: "outside_declared_criterion"`. The result is still produced, with both bounds. It is a statement about the project's own number, not about the standard. |
| `PSD_GRADATION_SENSITIVE_TO_MASS_LOSS` | WARNING | The two bounds disagree by more than `GRADATION_SENSITIVITY_WARNING_PERCENT` in at least one size present on both. Fires on case B, which is inside the criterion — mass acceptability and index sensitivity are separate findings. |
| `PSD_SPARSE_CURVE` | WARNING | Fewer than four distinct openings. |
| `PSD_OPENING_OUTSIDE_STANDARD_SCOPE` | WARNING | Opening outside 0.075–75 mm, the interval the cited standard's published scope covers. Reported, never refused. |
| `PSD_D10_NOT_DETERMINABLE` | WARNING | One end of `characteristic_size_bounds_mm.d10` is `null`; the message and `field` name the end (`…d10.lower_bound` / `…d10.upper_bound`) and the reason (outside range, plateau, too few points). |
| `PSD_D30_NOT_DETERMINABLE` | WARNING | as above. |
| `PSD_D60_NOT_DETERMINABLE` | WARNING | as above. |
| `PSD_CU_NOT_DETERMINABLE` | WARNING | `D₁₀` or `D₆₀` undefined on that curve, so the indicator is `null` there. |
| `PSD_CC_NOT_DETERMINABLE` | WARNING | Any of `D₁₀`, `D₃₀`, `D₆₀` undefined on that curve, so the indicator is `null` there. |
| `PSD_MASS_BALANCE_COMPLETE` | NOTE | `|U| ≤ COMPLETE_RECOVERY_RELATIVE_TOLERANCE·M`, i.e. `classification: "complete"`: the two bounds coincide (I5). Says nothing about finality, which is withheld on its own grounds. |
| `PSD_FINALITY_WITHHELD` | NOTE | `engineering_finality.state = "withheld"`. Emitted on **every** result in V1 — including a complete recovery — naming the outstanding prerequisites and mass-balance blockers, so that no document implies finality silently and no reader mistakes a closed balance for a verified method. Absent only when finality is granted. |
| `PSD_ZERO_RETAINED_MASS` | NOTE | A sieve retained nothing; creates a plateau. |
| `PSD_CURVE_PLATEAU` | NOTE | Two adjacent openings report the same passing percentage, on either bound. |
| `PSD_SIEVE_ORDER_NORMALISED` | NOTE | Supplied order differed from descending opening. |
| `PSD_FINEST_SIEVE_NOT_NO_200` | NOTE | Finest opening is not 0.075 mm. |
| `PSD_STANDARD_CLAUSES_NOT_REVIEWED` | NOTE | Emitted on every successful result. |

Fifteen are `ERROR`, sixteen are `WARNING`/`NOTE`.

**Changed by the two revisions recorded in this document.** `PSD_RECOVERED_MASS_EXCEEDS_TOTAL` is an
`ERROR` (the bounded model is defined only for `U ≥ 0`); `PSD_MASS_LOSS_EXCEEDS_POLICY` became
`PSD_RECOVERY_OUTSIDE_TOLERANCE` and is now `PSD_OUTSIDE_DECLARED_CRITERION`, because the finding is
"outside a criterion this project wrote", not "a loss too large to tolerate";
`PSD_MASS_BALANCE_EXACT` became `PSD_MASS_BALANCE_COMPLETE`; `PSD_GRADATION_SENSITIVE_TO_MASS_LOSS`
was added; and `PSD_FINALITY_WITHHELD` is new with the status model of §5.4, where it is now emitted on
every result rather than only on an incomplete recovery.

### 7.3 Every numeric constant, with its epistemic status

| Constant | Value | Status |
|---|---|---|
| `RECOVERY_CRITERION_PERCENT` | `1.0` | **Policy, unresolved, unadopted** (`Q3`). Decides `within_declared_criterion` and nothing else. Inclusive (`unrecovered % == 1.0` is within). It cannot grant finality: see `acceptance_criterion.status` and §5.4. |
| `COMPLETE_RECOVERY_RELATIVE_TOLERANCE` | `1e-12` | **Numerical.** Recognises a recorded sum that equals the basis to floating-point resolution as `complete`; a picogram of slop cannot hide a real loss. |
| `GRADATION_SENSITIVITY_WARNING_PERCENT` | `5.0` | **Policy.** A reporting flag on the disagreement between the two bounds; it never changes the numbers, never blocks, and never affects finality. |
| `REPORTED_PERCENT_DECIMALS` | `1` | **Policy.** Presentation. Not offered as the standard's Method A/B selector (`Q4`). |
| `REPORTED_COEFFICIENT_DECIMALS` | `2` | **Policy**, as for the dimensionless index in `specific_gravity`. |
| `OPENING_SCOPE_MIN_MM` / `MAX_MM` | `0.075` / `75` | **Reported from the standard's published scope** (§2.2, E-2). A `WARNING` boundary only. |
| `SPARSE_CURVE_MIN_OPENINGS` | `4` | **Policy.** A reporting heuristic. |
| `PERCENT_EQUALITY_TOLERANCE` | `1e-9` | **Numerical**, not engineering; six orders below the recording precision. |

The register of *unresolved normative requirements* is therefore: whether a mass-recovery criterion
exists and what it says (`Q3`), the standard's treatment of a specimen that loses mass (`Q3`), and the
recording-precision method (`Q4`). None of them is invented here, and `acceptance_criterion` states in
every document — with `status: "unresolved"`, `provenance: "project_policy"` and a plain-language
`statement` — that the number in force is this project's own and was adopted by no one.

**Two consequences that follow from the table above, and are the reason for it:** a policy constant
can classify a result, and a numerical constant can make a comparison robust to floating point; neither
can make a determination final. That authority is reserved for the five verification prerequisites of
§5.4 — a recorded clause review, a verified reporting-precision method, an independent validation and a
named authorization — and no constant in this table contributes to it.

### 7.4 What the procedure will never do

- Never assign unrecovered mass to any fraction, no matter how small it is. The band is reported even
  when it is 0.01 % wide, because deciding that 0.01 % "does not matter" is a judgement this project
  has no basis for.
- Never renormalise percentages to force a 100 % total, and never scale retained masses.
- Never report a single passing column when `U > 0`, and never let the upper passing bound stand alone
  as the result.
- Never present a bound as a measured curve, and never present a size bound as an independently
  measured characteristic size (§6.5).
- Never grant finality on the strength of a policy number **or of a closed mass balance**. A withheld
  result says so in `engineering_finality`, in `prerequisites`, in `blockers` and in a `NOTE`, and a
  test pins that those four cannot disagree.
- Never let a withheld finality become a refusal: the classification, the curve, the bounds and the
  sizes are still reported, and no `ERROR` is raised for missing verification.
- Never sort the data and discard the fact that it arrived out of order; never interpolate across a
  plateau or past the last recorded point.
- Never treat a `WARNING` as a reason to withhold a computable result: unusual soils and incomplete
  recoveries are both reported, with their status stated.

## 8. Verification and testing strategy

### 8.1 Benchmark classes, each labelled in the fixture

Fixture provenance records `kind`, and the tests assert the label is present. Permitted kinds:

| Kind | Meaning | Permitted claim |
|---|---|---|
| `hand_calculated` | Arithmetic performed by hand from these masses, shown in this repository. | "Reproduces an independently computed reference case." |
| `unit_equivalent` | Derived from another case by converting units. | Invariance only; explicitly **not** an independent case. |
| `synthetic_constructed` | Built to exercise a diagnostic (an inversion, an over-recovery, a plateau). | "Exercises a code." Never "validation". |
| `experimental` | A measured laboratory dataset with documented provenance. | **Not available** (`Q8`). No fixture may claim it. |

The provenance block must state, for each fixture, that no measured laboratory data was used and
that a synthetic case is not experimental validation. `review_status` stays `"PENDING"` until a
named reviewer exists.

### 8.2 Planned reference cases

The five mass-balance cases of §3.7 are the core of the suite; the remaining cases cover input,
interpolation and refusal behaviour.

| Id | Kind | What it proves |
|---|---|---|
| `PSD-B1` | `hand_calculated` | **Case A** (E1, complete recovery): percentages, cumulative, both bounds, `D₆₀`, `D₃₀`, `D₁₀` on a recorded point, `Cu`, `Cc`, `PSD_MASS_BALANCE_COMPLETE`, `classification: "complete"`, the two bounds identical (I5) — **and `engineering_finality.state: "withheld"` with all five prerequisites false.** The named regression: a closed balance is not a verified method. |
| `PSD-B2` | `hand_calculated` | **Case B** (0.50 % unrecovered): `classification: "within_declared_criterion"` **and** `engineering_finality.state: "withheld"` with the five prerequisite blockers plus `acceptance_criterion_unresolved`; `PSD_GRADATION_SENSITIVE_TO_MASS_LOSS` fires on the 12.25 % `D₁₀` disagreement; both bounds present; I1 constant width. The regression guard against re-collapsing the two axes. |
| `PSD-B3` | `hand_calculated` | **Case C** (5.00 % unrecovered): `classification: "outside_declared_criterion"`; `PSD_OUTSIDE_DECLARED_CRITERION` and `PSD_FINALITY_WITHHELD`; finality withheld with seven blockers; `d10` bound `0.075000 / 0.212132` mm. |
| `PSD-B4` | `hand_calculated` | **Case D** (10.00 %): the upper passing bound reproduces the earlier revision's numbers while the lower passing bound does not; `Cu` indicator 9.323490 vs 34.341831; `d10` bound `0.075000 / 0.369728` mm. |
| `PSD-B5` | `hand_calculated` | **Case E** (12.00 %, coarse): the availability flip in both directions — `d10` bound `null / 0.075000` mm (the upper passing curve never reaches 10 %), `d60` bound `11.969250 / null` mm (the lower passing curve never reaches 58 %); `Cu`/`Cc` null on both; four `NOT_DETERMINABLE` warnings (`PSD_D10_NOT_DETERMINABLE`, `PSD_D60_NOT_DETERMINABLE`, `PSD_CU_NOT_DETERMINABLE`, `PSD_CC_NOT_DETERMINABLE` — `D30` is determinate on both curves, so it raises none). Proves that a `null` end is preserved, not filled (I15). |
| `PSD-B6` | `unit_equivalent` | E1 in kilograms: identical curve, bounds and sizes, `input_units` echoing `kg` (I11). |
| `PSD-B7` | `unit_equivalent` | E1 with `opening_unit: "in"`: identical `opening_mm` (first use of the length helper). |
| `PSD-B8` | `synthetic_constructed` | Plateau at a target: a specimen with zero on its finest sieve, `D`-value null, `PSD_CURVE_PLATEAU`, and no arbitrary endpoint chosen (rule 1 of §6.3). |
| `PSD-B9` | `synthetic_constructed` | Boundary of the criterion: `unrecovered % == 1.00` is `within_declared_criterion`; `1.001` is `outside_declared_criterion`. Both sides asserted, **and finality withheld on both** — the boundary test must not double as a finality test. |
| `PSD-B13` | `synthetic_constructed` | **Finality is never granted in V1**: a sweep over A–E plus the invalid-input set asserts `engineering_finality.state == "withheld"` for every `status: ok` document, that `blockers` equals the exact ordered list of I16, and that `PSD_FINALITY_WITHHELD` is present exactly once per document. |
| `PSD-B10` | `synthetic_constructed` | Non-monotonic data: refused, no result, offending pair named. |
| `PSD-B11` | `hand_calculated` | Coarse specimen with a complete recovery and `D₁₀` outside the recorded range: null `D₁₀`, `Cu`/`Cc` null, no extrapolation. |
| `PSD-B12` | `synthetic_constructed` | Finest sieve 0.150 mm (complete recovery): `PSD_FINEST_SIEVE_NOT_NO_200`, curve ends honestly. |

Invalid-input cases (each ≥ 1 test, all `ERROR`, no result): negative mass, zero total, duplicate
opening, zero/negative opening, non-finite value, missing field, wrong type, unknown mass unit,
unknown opening unit, empty sieve list, malformed entry, retained mass exceeding the basis, and
**over-recovery (`U < 0`)**.

### 8.3 Independent arithmetic verification

1. **Invariants I1–I7** recomputed in the test from the fixture's own masses, not from the result —
   including the constant band width, which is the correction's signature.
2. **Sizes by bisection** (§6.4) on **each** passing curve, compared to the closed form to 1e-12,
   and mapped to the published ends with the reversal of §6.5 asserted explicitly (so that a swapped
   end fails a test rather than passing silently).
3. **Exact rational cross-check** where masses are binary-exact: percentages and both bounds
   recomputed with `fractions.Fraction` and required to equal the float result to 1e-12.
4. **A second, deliberately different formulation** of the passing bounds: `P^lo = 100·Fᵢ/M` from the
   mass finer than each opening, against `P^lo = 100 − CRᵢ − unrecovered %`; and `P^up = 100·(Fᵢ + U)/M`
   against `100 − CRᵢ`. Two routes, same numbers. Case A additionally asserts `P^lo = P^up`, which is
   the identity that a single-curve implementation cannot satisfy for `U > 0`.
5. **Both derived axes are derived again in the test**: from the fixture's masses the test recomputes
   the classification of §5.4, then the finality state from the recorded `prerequisites` and the
   classification, and requires the emitted state, the exact `blockers` list, the presence of
   `PSD_OUTSIDE_DECLARED_CRITERION` and the presence of `PSD_FINALITY_WITHHELD` to agree (I12–I14,
   I16). A fixture matrix covers the three V1 rows, and a unit test covers the two future rows by
   setting the prerequisites to `true` on the pure function — proving the extension path without
   claiming it has been taken.
6. **The sensitivity figure is recomputed** from the two `gradation` blocks and required to match
   `max_relative_difference_percent`, and to trigger the warning exactly above the policy threshold.

### 8.4 Property-based tests (`hypothesis`)

- Random monotone datasets (`n ∈ [1, 12]`, with `pan` and an unrecovered fraction drawn
  independently): I1–I7 hold; every percentage in `[0, 100]`; both curves monotone; the band width
  equals `unrecovered %` at every sieve.
- **Random mass distributions of the unrecovered fraction.** For a drawn `U` and a drawn partition
  of it among the fractions, the true passing values computed from that partition must lie inside
  `[P^lo, P^up]` for every sieve. This is the invariant that proves the bounds are bounds, not
  estimates.
- Zero unrecovered mass collapses the band (I5) for arbitrary retained masses.
- Scale invariance I10 (`k ∈ [1e-3, 1e3]`) and unit invariance I11.
- Interpolation, per bound: monotone in `t`; containment; single-point exactness; `null` on a
  plateau; no value returned outside the recorded range for any `t`; the published end swaps
  direction as §6.5 requires.
- `Cu ≥ 1` whenever defined on either curve; `Cc > 0` whenever defined.
- `classification` never contradicts the criterion; `engineering_finality` never contradicts the
  prerequisites and the classification; `blockers` is empty exactly when finality is granted; and a
  `complete` classification never acquires a mass-balance blocker it did not earn.
- **Scenario sweep over both dimensions:** for drawn `U`, a drawn criterion status
  (`unresolved` / `adopted`) and percent, and a drawn prerequisite vector, the emitted pair
  (classification, finality) and the `blockers` list always equal the rules of §5.4 — with the V1
  vector (all false) asserted to yield `withheld` for every classification, `complete` included.
- Duplicate openings always refused, whatever the masses.

### 8.5 Determinism, CLI, serialisation, references

- Byte-identical output across repeated runs and across process boundaries (as for the existing
  procedures).
- The output envelope is the existing serialiser's, unchanged (`status`, `procedure`,
  `procedure_version`, `human_confirmation: "PENDING"`, `references`, `diagnostics`, `trace`,
  `result`); `references` resolves `astm-d6913-17-2025` and `das-principles-7e-ch2-gradation`;
  `clause_review` stays `not_reviewed`. The `result` payload gains `acceptance_criterion` and
  `engineering_finality`, renames `characteristic_sizes_mm` to `characteristic_size_bounds_mm`, and
  renames its per-curve coefficient block to `coefficient_indicators` — all pre-implementation, so no
  published contract is broken.
- **No field outside `engineering_finality` may carry a finality word**, and every document with
  `U > 0` carries `acceptance_criterion.status: "unresolved"` — both asserted by a schema test.
- CLI: `stratalab calc particle-size-distribution <fixture>` — exit 0 with a result, 1 when
  rejected, 2 for usage; `--output` writes the same bytes as stdout.
- Every number in the document is JSON-safe; a hypothetical non-finite value is caught by the
  serialiser's existing downgrade path (a test drives it through the procedure's own contract).

### 8.6 Regression protection

- `tests/fixtures/wc_*.json` and `sg_*.json` regenerated through the CLI before and after the
  implementation: **byte-identical** stdout and stderr, exit codes unchanged.
- Full suite green; coverage floor unchanged (95 %) with an intent to keep 100 %; `ruff`,
  `ruff format`, `mypy --strict`, and a `-W error` run from a writable directory.
- Meta tests (claim vocabulary, layering, no clock/randomness, registry honesty) must pass with the
  new contract strings and the new registry entries.

### 8.7 Mutation testing

As for `specific_gravity` (10/10 killed), the harness targets, in addition to the whole
`specific_gravity`/`water_content` sets: replacing `P^lo` with `P^up` (the defect under correction — it
must be killed by the bound-identity and classification tests); dropping the `− unrecovered %` term;
the inclusive criterion comparison at exactly 1.00 %; the **bound reversal of §6.5** (publishing the
lower size bound under the upper name must die at case E, where only one end exists); the
`complete`/`within`/`outside` ordering, since a `U < 1.0 %` case that is not `complete` must not be
labelled `complete`; **granting finality when the prerequisites are false** — in particular granting it
for `classification: complete` — **and clearing `blockers` while withholding**; downgrading `complete`
to `within_declared_criterion` for want of verification; the plateau-before-recorded-point rule order;
the monotonicity comparison; the sort direction; the `D₆₀` bracketing condition; the `Cu`/`Cc`
composition; the sensitivity threshold comparison; and the `sieve`-with-nothing-retained plateau.
Expected survivors: none.

### 8.8 What this plan is not

It is not experimental validation. It does not demonstrate that the procedure agrees with a real
sieve analysis, because no measured dataset exists in the repository and none may be invented.
Agreement with hand arithmetic proves the arithmetic, and that is all it is claimed to prove.

---

## 9. Unresolved engineering questions

Each carries the conservative default now in force; none blocks implementation.

| Id | Question | Why unresolved | Default in force | What would close it |
|---|---|---|---|---|
| `Q1` | Composite (split) sieving for specimens with material above the top sieve. | The split-factor rules were not read. | Refused by scope: the basis is the mass on the top sieve; composite cases are documented as out of scope. | Reading the relevant clause. |
| `Q2` | Consuming a wash-loss determination (`ASTM D1140-25`) — as an input, a cross-check, or not at all. | Different specimen and mass basis; `D1140-25` supersedes `-17` and its text has not been read. | Not consumed. Sketch: optional `material_finer_than_75um_by_washing_percent`, echoed and compared, never blended — deferred to v2. | Reading `D1140-25` §§5, 11 and the mass-basis clauses. |
| `Q3` | **The mass-recovery criterion, the standard's treatment of a specimen that loses mass, and whether an incomplete recovery may yield a finalized curve at all.** Is there a normative criterion, is the determination re-run above it, and does the standard permit a curve from an incomplete recovery? | The standard's text has not been read; no criterion, and no rule about re-testing, is cited anywhere in this project. | 1.0 % of `M` as `acceptance_criterion` with `provenance: "project_policy"` and `status: "unresolved"` in **every** result; it decides `within_declared_criterion` and nothing else, so an incomplete recovery is never final (§5.4). | Reading the standard's mass-balance and calculation clauses; then either adopting a cited criterion through `acceptance_criterion` (`adopted_by` + `adopted_on`), or recording that none exists — in which case the criterion is withdrawn and finality rests on complete recovery alone. |
| `Q4` | Whether to expose the standard's recording-precision methods (A/B) as an input. | Requires the relevant clause. | Not exposed; 0.1 % reporting is a policy that is documented not to be Method B. | Reading the recording/reporting clauses. |
| `Q5` | Whole-specimen workflow: a set that does not start at the top of the specimen. | Needs a field (`mass_retained_above_coarsest_sieve`) and a decision about whether it belongs in the basis. | User supplies the mass placed on the top sieve; §3.1 states it in bold. | A worked workflow decision. |
| `Q6` | Severity of non-monotonic data (`ERROR` chosen). | Some laboratories report a curve with a flagged inversion. | `ERROR`, no result: an inversion cannot be plotted as a gradation curve, and interpolating across it would fabricate values. | A documented laboratory policy, or the standard's treatment. |
| `Q7` | Sieve-series validation (E11 designations ↔ openings). | Needs a transcribed, verified series table. | Free-text labels; the opening is authoritative. | A verified table plus a mismatch diagnostic. |
| `Q8` | Experimental validation. | No measured dataset; using one would need documented provenance and permission. | None claimed; every fixture declares its kind. | A released dataset with a citable source. |
| `Q9` | Hydrometer and classification integration. | Separate procedures (D7928, D2487). | Out of scope; the result schema is shaped so that a sieve curve can be combined later without being redefined. | Their own specification phase. |
| `Q10` | Whether the document-level status vocabulary should gain anything beyond `ok` / `rejected`. | It lives in `serialization.py`, which is shared with the existing procedures; changing it in this phase would alter their output. | Nothing is added: computational completeness stays a two-value document status, and the other two axes live inside `result` (`mass_balance.classification`, `engineering_finality.state`). The vocabulary of §5.4 is deliberately **narrower** than "provisional", which conflation this phase removed. | A core change with its own ADR and regression evidence across all procedures. |
| `Q11` | **What authorizes engineering finality for a PSD result**, and who signs it. | The five prerequisites of §5.4 are named and each is unmet; no authorization record exists, and no reviewer is available (`D3`). | `withheld` for every result, with the unmet prerequisites named as blockers; the calculation itself is unaffected. | Recording each prerequisite with its source, date and signer — including the clause review and the reporting-precision decision — then setting the corresponding key `true`. |

---

## 10. Implementation sequence

Each step ends green (tests, lint, types). Nothing is committed.

| Step | Work | Gate |
|---|---|---|
| 1 | Registry entries (§2.5) + tests for them (chapter, edition, pending fields, no invented section). | `test_references.py` extended; meta tests still pass. |
| 2 | `to_canonical_length` in `core/units.py` (pint-based, mm canonical) + unit tests incl. rejected dimensionalities. | Units tests green; no change to mass helpers. |
| 3 | Input parsing and validation, diagnostics vocabulary, **no arithmetic yet**; `TestDiagnosticVocabulary` pins all 31 codes. | Validation tests green; contract not yet registered. |
| 4 | Ordering, the five masses, balance percentages, both passing bounds (C3–C9) + E1 and case B assertions. | Hand cases green; band identity I1 green. |
| 5 | Bounds check, monotonicity, plateau detection, **classification (C12) and the finality gate (C12a)**: the `prerequisites` block, the ordered `blockers`, and the withheld `NOTE`. | Inversion/refusal tests green; both derivation tests green, including the future rows driven directly on the pure function. |
| 6 | Interpolation **on each passing curve**, size bounds mapped by the reversal of §6.5, `Cu`/`Cc` indicators, materiality figure, reporting (C13–C16) + bisection cross-check. | Property tests green, including the partition-inside-the-band property and the reversal assertion. |
| 7 | Result/trace dataclasses, `to_dict`, contract completion, registration in `procedures/__init__.py`. | `validate_contract` passes; serialisation round-trip test green. |
| 8 | Fixtures `PSD-B1…B10` + benchmark suite + provenance tests. | Benchmarks green; evidence cited in the contract. |
| 9 | CLI end-to-end tests, determinism/cross-process tests, mutation run. | Every enumerated mutant killed, including the bound-reversal and finality-grant mutants of §8.7. |
| 10 | Documentation: `docs/verification/particle_size_distribution.md`, ADR 0004 status → accepted, ADR/spec open questions updated, CHANGELOG, README procedure list (README is user-modified: additive edit only). | Full suite + 100 % coverage + `-W error` + ruff/mypy; WC/SG byte-identical. |

---

## 11. Acceptance criteria

### 11.1 Functional

| Id | Criterion |
|---|---|
| `A1` | `stratalab calc particle-size-distribution` runs `PSD-B1` and produces the existing envelope with the §5.3 result payload, including `acceptance_criterion` and `engineering_finality`. |
| `A2` | `PSD-B1` reproduces E1: percentages, cumulative and both bounds to 1e-9 relative; `D₆₀`, `D₃₀`, `D₁₀`, `Cu`, `Cc` to 1e-9 relative of §3.6; reported values `34.34` and `2.29`. |
| `A3` | `PSD-B2`…`PSD-B5` reproduce cases B–E of §3.7 exactly, including the `null`s in case E. |
| `A4` | Every code in §7.2 is raised by at least one test, and no code outside the pinned vocabulary is ever emitted. |
| `A5` | No extrapolation and no invented end: for every case whose target lies outside the recorded range or on a plateau, the affected `lower_bound` or `upper_bound` is `null`, its `WARNING` appears, and the other end is still reported when it exists. |
| `A6` | Non-monotonic input produces `ERROR`, no result, and names the offending pair. Over-recovery produces `ERROR`. |
| `A7` | Unit invariance: `PSD-B6` and `PSD-B7` are identical to `PSD-B1` beyond 1e-12 except `input` and `input_units`. |
| `A8` | Invariants I1–I15 hold under property tests with `n ∈ [1, 12]`, arbitrary unrecovered fractions, and any distribution of the unrecovered mass inside the band. |
| `A9` | Output is byte-identical across repeated runs and processes. |

### 11.2 Mass-balance integrity and the status model

| Id | Criterion |
|---|---|
| `A10` | `percent_passing_upper_bound − percent_passing_lower_bound == unrecovered_percent` at every sieve, for every fixture (I1). A mutant that drops the subtraction is killed. |
| `A11` | There is no single `percent_passing` field in the result, no key named `measured` or `as_fines`, and no code path returns one passing curve without the other. |
| `A12` | `mass_balance.classification` is derived by the rule of §5.4 from the fixture's masses and the recorded criterion, and cannot contradict either (I12). A test recomputes it from the masses. |
| `A13` | No unrecovered mass is assigned to any fraction, in the arithmetic or in the wording: a test asserts that the contract's limitations and deviations say so, and the meta tests pass on the new strings. |
| `A14` | `acceptance_criterion.status` is `"unresolved"` with `provenance: "project_policy"`, `adopted_by: null` and `adopted_on: null` in every result until `Q3` is closed; a test constructs the `adopted` variant directly to prove the field pair cannot be split (I14). |
| `A21` | `engineering_finality.state` is `"withheld"` for **every** result in V1, including `classification: "complete"`; `prerequisites` records all five keys; `blockers` equals the exact ordered list of I16 and is empty iff finality is granted; `PSD_FINALITY_WITHHELD` is emitted exactly once per document iff finality is withheld (I13, I16). Cases A and B are the named regressions: a complete recovery and an in-criterion recovery are both withheld. |
| `A24` | Withholding finality never removes information: every `status: ok` document still carries the classification, the curve, both bounds, the size bounds and the indicators, and no `ERROR` is raised for an unmet prerequisite. |
| `A22` | Finality appears nowhere but in `engineering_finality`: no `status: "final"`, no `gradation.final`, no boolean elsewhere. A schema test walks the result for the token and fails on a hit. |
| `A23` | `d10`/`d30`/`d60` ends are published with the reversal of §6.5, and an end that does not exist is `null` rather than filled (I15); case E pins both directions. |

### 11.3 Metadata honesty

| Id | Criterion |
|---|---|
| `A15` | The contract cites `astm-d6913-17-2025` and `das-principles-7e-ch2-gradation`, with `clause_review: not_reviewed`; a test asserts it. |
| `A16` | The literature entry records no section number and no page; the test asserts the absent fields stay pending. |
| `A17` | No fixture claims `experimental`; every provenance block declares its kind (and that cases A–E are constructed), and states that synthetic cases are not validation. |
| `A18` | The generated conformance note contains no prohibited claim vocabulary. |

### 11.4 Regression

| Id | Criterion |
|---|---|
| `A19` | All `wc_*` and `sg_*` fixtures are byte-identical (stdout + stderr, exit codes) before and after. |
| `A20` | Full suite passes; coverage ≥ 95 % (target 100 %); `ruff`, `ruff format --check`, `mypy --strict` and a `-W error` run are clean. |

### 11.5 Readiness verdict and its conditions

**READY**, after the three corrections recorded in §3.2 (`D4.2`), §3.7 and the status model of §5.4.
Every engineering decision needed to write the code is made and recorded: the mass basis, the two
bounds and why they are bounds, the reversal that maps them to size bounds, the three axes with a
deterministic rule for every combination, the five finality prerequisites and the blocker ordering,
the interpolation rule with its corrected precedence, the diagnostic vocabulary, the constants and
their provenance, the schemas, the sequence and the criteria. The finality rule is settled precisely
*because* it is not satisfiable yet: the code can implement it, the fixtures can pin it, and the
prerequisites become true by recording evidence rather than by editing arithmetic.

The verdict is conditional on these staying true; any one failing returns the phase to **NOT READY**:

1. `clause_review` stays `not_reviewed` — no acceptance, conformance or compliance claim of any kind,
   and no result is described as normatively validated.
2. **Unrecovered mass is never assigned to a fraction**: both passing bounds are always computed and
   always reported, neither is presented as the measurement, and their ends keep the direction of
   §6.5.
3. **Finality is never conferred by a policy number or by a closed balance.** It is `granted` only
   when all five verification prerequisites are recorded as true *and* the mass balance qualifies (no
   missing mass, or an adopted criterion), and every withheld result carries its blockers and a
   `NOTE`. In V1 that means no result is final, and none is refused for it.
4. The criterion stays `project_policy` / `unresolved` until `Q3` is closed, and is never presented as
   the standard's.
5. No extrapolation is ever added to make a size appear, and an undefined end is never filled.
6. The mass basis stays the mass placed on the top sieve, stated in the contract's assumptions.
7. No fixture is described as experimental validation.

**Nothing has been implemented in this phase**, and no existing procedure, test or fixture was
modified.
