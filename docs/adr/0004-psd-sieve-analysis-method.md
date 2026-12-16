# ADR 0004 — Sieve-based particle size distribution: basis, interpolation and refusal rules

- **Status:** accepted (2026-12-16), **revised three times** the same day; implementation **not
  started**
- **Applies to:** `particle_size_distribution` v1.0.0 (specified, not built)
- **Supersedes:** its own `D4.2`, both earlier finality models in `D4.2a` (one `status` field gated on
  a policy number; then finality granted for a complete recovery), and the severity of over-recovery
  in `D4.8` — all retracted in place below
- **Specification:** `docs/specifications/particle_size_distribution.md`

Written before the procedure is implemented, so that the scientific choices are recorded
independently of the code that will carry them out. This record decides; the specification derives,
tabulates and quantifies. Where a number appears here, the specification shows its arithmetic.

## Context

Particle size distribution is the third procedure, after water content and specific gravity, and it
is the first one whose input is a *set* of observations rather than a handful of scalars. Three
things make it different and harder:

1. **A denominator has to be chosen.** A sieve analysis produces many masses; every percentage needs
   a basis, and different bases give different curves from the same readings.
2. **It has a curve, and curves are read, not just computed.** `D10`, `D30` and `D60` are read off a
   semi-log plot in practice. An implementation that interpolates the wrong quantity quietly
   produces a different soil than the one the laboratory plotted.
3. **Specimens have losses.** Unlike a pycnometer mass balance, a sieve set can leave material
   behind. The temptation is to renormalise. That is the one thing this project may not do.

**An earlier revision of this record got the mass balance wrong, and it is corrected here.** It
took the conventional formula `Pᵢ = 100 − CRᵢ` as the result, noted that this counts all unrecovered
mass as finer than the finest sieve, and described that as "a property of the definition, not an
assumption the code makes". The first half is true and the second is false: the formula *is* the
assumption, expressed arithmetically. An independent review identified it, and `D4.2` is now replaced
by a bounded model in which neither end of the interval is presented as the measurement. The
correction changes nothing for a complete recovery and everything for an incomplete one — the
specification quantifies both (§3.7).

**A second review found the same kind of error one level up, in the word "final".** It found the
record calling a result final on the strength of a 1.0 % criterion that the record itself described as
an unresolved project policy. That was corrected in `D4.2a`, which removed the `final` state a number
could grant, and in `D4.2b`/`D4.2c`, which rename the bounds and fix their direction when they become
characteristic sizes.

**A third review then found the replacement still too generous.** Separating the axes had left one
path to finality intact: a complete recovery granted it. But complete recovery is a statement about
masses, and finality is a statement about evidence — the standard's clauses, the reporting precision,
the arithmetic and the engineering authorization are all unverified, and none of them becomes verified
by closing a balance. `D4.2a` is rewritten so that no result in V1 is final, the five prerequisites are
recorded in every result, and each blocker names an act of verification rather than a mass. Nothing
about the arithmetic of `D4.1`–`D4.11` changed in either revision, except the direction of the size
mapping, which the first draft had backwards.

The normative basis was investigated before any of this was decided. The current designations are
`ASTM D6913/D6913M-17(2025)` (sieve analysis; re-affirmation of the 2017 edition) and
`ASTM D1140-25` (material finer than 75 µm by washing, superseding `-17`). Neither text was read:
the scope and significance sections were seen as published, and the clause review status recorded
for both is `not_reviewed`. That is the same position as `astm-d854-23` in ADR 0003, and it has the
same consequence — the procedure may cite the standard, and may not claim to implement it clause by
clause.

## Decisions

### D4.1 — The basis is the dry mass placed on the top sieve, and it is a required input

`total_dry_mass` is required and is defined as **the dry mass of the specimen placed on the top
sieve of the supplied set**, not the mass of the field sample and not the recovered mass.

*Why.* Every percentage is a fraction of this number. Defining it explicitly separates two things
that laboratory spreadsheets conflate: material coarser than the coarsest supplied sieve (outside
the basis, not a loss) and material not recovered from the set (inside the basis, a loss). The
definition is stated in bold in the specification and repeated in the contract's assumptions,
because an unstated basis is how a curve ends up describing a different specimen than the report
claims.

*Rejected.* Deriving the basis as the recovered mass. It makes the loss invisible inside *every*
percentage instead of reporting it once, and it makes percentages depend on the recovery efficiency
— a measurement artefact, not a property of the soil.

### D4.2 — Unrecovered mass has no known size distribution, so every passing value is a bound

**Retracted (2026-12-16).** The earlier reading of this decision is described in the Context: it
treated the implicit attribution of `U = M − M_rec` to the finest fraction as acceptable once it was
stated. It is not acceptable. The particle-size distribution of material that was not recovered is
unknown; a sieve analysis measures no part of it. Presenting `Pᵢ = 100 − CRᵢ` as the passing
percentage asserts that all of `U` is finer than `dᵢ` — for every sieve, simultaneously — and that
assertion is not in the data.

The replacement is a bound, and it is exact rather than approximate. With `Fᵢ` the measured mass
finer than `dᵢ` and `uᵢ ∈ [0, U]` the (unknown) finer part of the unrecovered mass:

```
Fᵢ ≤ Fᵢ + uᵢ ≤ Fᵢ + U        ⇒        Pᵢ ∈ [ 100·Fᵢ/M , 100·(Fᵢ + U)/M ]
```

The ends are reported as `percent_passing_lower_bound` and `percent_passing_upper_bound` (`D4.2b`),
their difference is exactly `100·U/M` at every sieve, and **neither is called the passing
percentage**. The upper end is numerically identical to the conventional formula, which is why the
correction costs nothing where recovery is complete and why published reports can still be compared
with it — but it carries its assumption in its name.

*Why not the alternatives.* Percentages on `M_rec` (or on retained masses scaled by `M/M_rec`)
describe only the material that came back: the curve would then shift with the recovery efficiency,
which is a procedural artefact, and the loss would be hidden inside every number instead of being
reported once. Bounding is the only treatment that uses exactly the information the determination
produced.

*Consequence.* There is no single `percent_passing` field in the result. The ambiguity is a property
of the specimen, so it is not resolved by the schema.

### D4.2a — Three axes, and no result in V1 is final

**Decision.** Engineering finality is withheld for **every** result in this release, including one whose
recovery is complete. It is not granted by mass closure, and not granted by the 1.0 % project
criterion. It becomes available only when five verification prerequisites are recorded as true — and
none of them is.

This decision has been corrected twice in the same day, in the same direction each time: the first
revision collapsed three questions into one `status` field (`final` / `provisional`) gated on a policy
number; the second separated the axes but let a complete recovery grant finality. The second was still
too generous, for a simple reason: **a closed mass balance says that nothing was spilled. It says
nothing about whether the reduction follows the standard, whether the recording precision is the one
the standard prescribes, whether the arithmetic is right, or whether anyone qualified has looked at the
result.** Each of those is a separate act of verification, and none has been performed.

The three axes survive unchanged in structure:

| Axis | Field | Rule |
|---|---|---|
| Computational completeness | document `status` (`ok` / `rejected`) | the numbers and their trace exist, or the input was refused; unchanged from the shared serialiser |
| Mass-balance acceptability | `mass_balance.classification` ∈ {`complete`, `within_declared_criterion`, `outside_declared_criterion`} | `complete` if `|U| ≤ 1e-12·M`; else `within` if `unrecovered % ≤ acceptance_criterion.percent`; else `outside` |
| Engineering finality | `engineering_finality.state` ∈ {`granted`, `withheld`} + `prerequisites` + `blockers` | `granted` iff all five prerequisites are true **and** the mass balance qualifies (complete, or within an *adopted* criterion) and is not outside; else `withheld`, with every unsatisfied prerequisite named |

**The five prerequisites, all `false` today.** They are recorded in the result as
`engineering_finality.prerequisites`, so the claim "finality withheld" is inspectable rather than
rhetorical:

1. `standard_and_edition_verified` — the cited standard and the edition in force verified against the
   publisher's own record. The designation and edition are verified (`E-1`, `D6`); the edition has not
   been read or confirmed in its current form.
2. `procedural_clauses_reviewed` — the clauses the procedure depends on (mass basis, specimen mass,
   sieving execution, mass-balance criterion, reporting table) read and reconciled with what is
   implemented. Today `clause_review: not_reviewed`.
3. `reporting_precision_method_verified` — the standard's own recording-precision selection read, and
   the project's 0.1 % policy shown to match it or recorded as a deviation. Today `Q4` is open and the
   policy is documented *not* to be Method B.
4. `independent_calculation_validated` — the arithmetic checked against an independent route, and,
   for a claim about the *method*, against a reference case with documented provenance. Today the
   hand cases and the bisection cross-check are planned, and the five synthetic cases are constructed,
   not experimental.
5. `engineering_review_authorized` — a named person has reviewed the result and authorized its
   presentation, recorded with a date, as `HumanReview` is recorded in `core/contract.py`. Today no
   reviewer exists (`D3` of `docs/standards/decisions.md`).

**Consequences for V1, stated as testable facts.** Case A keeps `classification: "complete"` and its
`PSD_MASS_BALANCE_COMPLETE` note, and carries `engineering_finality.state: "withheld"` with all five
prerequisites as blockers. Cases B–E add their mass-balance blockers (`outside_declared_criterion`,
`acceptance_criterion_unresolved`). No case is refused, none is downgraded, and every valid input still
produces a full result. `PSD_FINALITY_WITHHELD` (NOTE) accompanies every one of them.

*Why not let completeness grant finality.* It is the same substitution this project rejects in the
opposite direction when it refuses to let a policy threshold stand as a norm: one local fact is allowed
to stand in for an authority that has not been established. It also makes `final` mean "nothing was
spilled" rather than "the determination is sound" — and the difference is exactly what a reader of a
geotechnical report would be entitled to assume.

*Why not option A either.* Option A would define `final` as "computationally complete under an approved
policy". "Approved policy" has no referent here: nothing is approved by anyone, and a threshold written
by the same author who wrote the code cannot discharge a sign-off. The threshold does not even buy the
protection the word implies — case B moves `D₁₀` by 12.25 % while sitting inside it.

*Extension path, not an open end.* Each prerequisite is closed by recording evidence, not by editing
arithmetic: a registry entry with source and date, a clause-review status change, a verification
record, a reference case with provenance, and an authorization with a name and a date. When all five
read `true` the rule grants finality for a qualifying balance, with no schema change. The blockers list
in every V1 document is therefore a to-do list, and its emptiness would be evidence.

*What finality is not.* It is scoped to `result_usability`: "this determination may be presented as
finalized". It is **not** a verification state — the document's `verification` block still says what
has actually been checked — and it is not a statement of ASTM compliance, normative validation or
experimental agreement. Withholding finality is likewise **not** a rejection: the computation completed,
`status` is `ok`, and the numbers are reported.

*Why a derivation rather than an assertion.* A stored `final: true` can disagree with the fields it
summarises and has to be checked by hand. Derived from the recorded prerequisites and the
classification, it cannot disagree, and the test recomputes it (`A21`, `I12`–`I14`, `I16`). A `NOTE`
accompanies every withheld result, so the state is visible in a CLI run as well as in the JSON.

### D4.2b — The two curves are named as bounds, and `null` means undefined

The first revision of `D4.2` named the ends `measured` and `unrecovered_as_fines`. Both names are
wrong in a way that matters:

- **`measured`** claims a measured curve. Neither end is measured: both are arithmetic consequences of
  the recorded masses, and the lower end is only the *least* passing consistent with them. A reader who
  sees "measured" will plot it as the determination, which is the error `D4.2` exists to prevent.
- **`unrecovered_as_fines`** names the assumption the model refuses to make. It describes a
  hypothetical assignment as though it were a method, and invites "use the as-fines curve — it is the
  conventional one", which is true and irrelevant.

They are therefore renamed `percent_passing_lower_bound` and `percent_passing_upper_bound`, with the
same treatment for the finest-sieve values, and the size fields take `lower_bound` / `upper_bound`.
`null` is preserved wherever a bound does not exist — an undefined end is information, and filling it
would be the extrapolation §1.3 forbids.

### D4.2c — The bounds invert when converted to characteristic sizes

The lower *passing* bound yields the upper *size* bound, because a curve that reports more passing
everywhere reaches a given percentage at a smaller diameter. The result publishes sizes under the
names of the quantity they bound (`d10.lower_bound` = from the upper passing curve), and §3.7 of the
specification tabulates both directions rather than leaving the reader to invert the logic.

*How this was caught.* The first draft of that table published case E's `d10` as `0.075000 / null`,
i.e. with the direction reversed. Its own numbers refute it: the upper passing curve's minimum is
22.00 %, so it never reaches 10 %, and no lower size bound can exist. The lesson is recorded here
because it is the kind of error that reads plausibly: the fix is a table computed both ways plus a
test that asserts the direction (`A23`), not a sentence asserting it.

*Coefficients are indicators, not intervals.* `Cu` and `Cc` are computed on each curve and reported as
such. A ratio of intervals is not the ratio of its ends —
`Cu_true ∈ [D60_lo/D10_hi, D60_hi/D10_lo]`, which is wider than either per-curve value and unbounded
when an end is open — so no interval is claimed for them.

### D4.3 — The pan is a required field and is not a curve point

`pan_mass` is required. The pan is not given an opening of zero: zero has no logarithm, and a
fictitious "0 mm" point would sit at an infinite distance on the only axis the curve is read on.

*Why required.* Without the pan the measured passing value at the finest opening cannot be known —
`P^lo(finest) = pan %` — and the balance cannot be closed. Deriving the pan as `M − Σmᵢ` would
convert every gram of unrecovered mass into fines, which is the error `D4.2` exists to prevent.

### D4.4 — Duplicate openings are refused; free-text labels are accepted but not validated

Two entries sharing an opening would make "the mass retained on that opening" ambiguous. They are
refused with an instruction to combine them at source, because merging is a laboratory judgement
about whether two pans belong to the same sieve.

Sieve labels are free text, echoed verbatim, and never parsed. A missing label is generated from the
opening and recorded as generated — a label cannot change a result, so its absence is not an error.
Validating labels against a sieve series is deferred (`Q7`): it would require a transcribed series
table, and a mistranscribed table is worse than no table.

### D4.5 — Interpolation is linear in `log10(d)` and linear in percent passing

For a target `t` between measured points `(d_k, P_k)` and `(d_{k+1}, P_{k+1})`:

```
D_t = 10 ** ( log10(d_k) + (t − P_k) · (log10(d_{k+1}) − log10(d_k)) / (P_{k+1} − P_k) )
```

*Why.* The gradation curve is drawn and read on a semi-log plot. A straight segment on that plot is
a straight line in `(log d, P)`, so log-linear interpolation is the computational counterpart of
reading the plot; interpolating diameter linearly answers a different question and gives a different
soil. On the specification's reference interval the two differ by 3.2 % — twenty times the reporting
precision.

The method is applied **independently to each of the two bound curves of `D4.2`**, never borrowed
from one basis to fill the other.

*Rejected.* Linear-in-diameter interpolation, and any spline: a spline through four or five points
invents curvature the data does not support, and its value at 10 % would depend on points far away
from that percentage.

### D4.6 — Four refusal rules for characteristic sizes, in this order

1. A target that lies on a **plateau** (two or more measured points within `1e-9` of it) returns
   `null` with a `WARNING`: every diameter between the plateau's ends has that passing value, so the
   diameter at that percentage is not unique, and the midpoint would be an invention.
2. A target equal to **exactly one** measured passing value returns that opening **exactly**,
   recorded as "measured point" — including the first and last point of the curve.
3. A target strictly between two adjacent measured values is interpolated (`D4.5`).
4. A target outside the measured range returns `null` with a `WARNING`. **No extrapolation, ever.**

*Why this order, and why the earlier one was wrong.* The first revision of this ADR put the
measured-point rule first and justified it with the case where an adjacent interval is flat. That
justification was backwards: **a plateau occurs whenever a sieve retains nothing**, so a specimen
with zero on its finest sieve has equal passing values at its two finest openings, and if the target
equals that value a naive scan returns the first match — precise-looking and arbitrary. The
specification's case E caught it during this correction: `D₁₀` was reported as "measured at
0.150 mm" when every diameter from 0.075 to 0.150 mm has the same passing percentage. Ambiguity must
be detected before a point can be called measured.

*Consequence.* `Cu` and `Cc` are computed only from values that exist on the basis concerned; a
missing `D30` costs `Cc` and nothing else.

### D4.7 — Non-monotonic data is an `ERROR`

Cumulative retained must not decrease as the opening decreases. If it does, the dataset contradicts
the definition of "retained", cannot be plotted as a gradation curve, and any interpolation across
the inversion would fabricate values. The procedure refuses it and names the offending pair.

*Rejected.* Reporting the curve with the inversion flagged: the flag would sit in the document while
the `D`-values derived across it would not.

*Reconsiderable.* `Q6` keeps this open, because some laboratories do report flagged inversions. The
decision to change it would be recorded here, with the reason.

### D4.8 — Severity policy: refuse contradictions, warn about unusual soils

`ERROR` (no result) is reserved for: unreadable input, impossible mass relations, contradictions
such as an inversion or a passing value outside `[0, 100]`, and **over-recovery** (`M_rec > M`, which
makes the bound interval invert). `WARNING` (result produced) covers everything unusual but real: a
coarse soil whose `D10` is below the measured range, a sparse set, an incomplete recovery, an
opening outside the standard's scope, and a gradation that is sensitive to the residual loss. `NOTE`
records what a reader should know without alarm.

*Why.* A workbench that refuses a gap-graded or coarse soil is not a workbench. A workbench that
returns a curve from contradictory data is not an instrument.

*Change of severity.* Over-recovery was a `WARNING` in the earlier revision; it is now an `ERROR`,
because the bounded model of `D4.2` is defined only for `U ≥ 0`. The three axes of `D4.2a` are the
only vocabulary a consumer needs, and each is derived, never inferred: classification follows the
masses and the criterion, finality follows classification and the criterion's provenance, and a test
pins that none of them can contradict another.

*Consequence.* The 1.0 % recovery criterion is a **policy**, labelled as such in the contract, the
diagnostic table, the specification and every result document (`acceptance_criterion`:
`provenance: "project_policy"`, `status: "unresolved"`), because the standard's own criterion has not
been read (`Q3`). It classifies a balance and never rescales anything — and, since `D4.2a`, it grants
no finality.

### D4.9 — Openings carry a unit; masses keep one unit per document

Masses follow the existing pattern: one `mass_unit` per document, normalised to kilograms. Openings
accept a document-level `opening_unit` (`mm` default, `um`, `in`) normalised to millimetres through
a new `pint`-based helper, because inch-designated sieves are ubiquitous and forcing manual
conversion invites exactly the transcription error the project exists to prevent.

*Constraint honoured.* This extends the existing `pint` infrastructure with one function in
`core/units.py`; it does not introduce a unit framework, a dependency or a second registry.

### D4.10 — The result decays gracefully; the trace stays linear

A value that does not exist is `null`, never `0` and never omitted: the schema is fixed, so a
consumer never has to distinguish "absent" from "not applicable". Both bounds are carried through
every layer — result, curve table, extent, trace — and each basis of `gradation` reports its own
`null`s, so case E can say `D60` is undefined on one basis and 11.97 mm on the other without either
statement being softened.

The trace carries one scalar per step and therefore emits **four** steps per sieve (retained,
cumulative, and both bounds) plus the summary steps, with sieve *indices* in the labels and the
designations in the expressions — designations contain spaces and slashes, and a label is a machine
key. `unrecovered_percent` is a step of its own, so the width of the band is never left to be
inferred.

### D4.11 — Basis type is `NORMATIVE`, and the honest part is in the limitations

The procedure reduces a standard's determination, so it cites the standard (`NORMATIVE`), and it
cites the textbook for the gradation-curve conventions and the `Cu`/`Cc` relations (`literature`).
Because no clause was read, the contract records `clause_review: not_reviewed`, states in its
limitations that only the reduction is implemented, and lists the deviations: the standard's
recording-precision selection is not implemented; the recovery tolerance is this project's policy;
and the conventional single-curve result is reported as one bound of the pair rather than as the
result.

The limitations also carry the correction itself: **no unmeasured mass is assigned to any fraction,
so an incomplete recovery yields a band, not a curve** — a reader of the contract should be able to
learn that without reading this ADR.

### D4.12 — Implementation record (v1.0.0)

The procedure is implemented as a single module, `src/stratalab/procedures/particle_size_distribution.py`,
registered in the existing registry under `particle_size_distribution` so that the generic command line
(`stratalab calc particle-size-distribution`) and the generic serialiser serve it without any
procedure-specific dispatch, schema or output path. The decisions above are the specification it
implements: `D4.1` (basis `M`), `D4.2`/`D4.2c` (the two bounds and their reversal into size bounds),
`D4.2a`/`D4.2b` (three axes, withheld finality, `null` for undefined), `D4.3`–`D4.7` (input rules and
the interpolation precedence), `D4.8`–`D4.11` (severity, units, trace, basis type).

Two things were settled while writing it, and neither changes a published rule:

- **The reported coefficient figures are published.** The specification requires the numbers a report
  shows (`34.34`, `2.29`) as well as the full-precision value, so each indicator pair carries
  `cu_reported`/`cc_reported` alongside `cu`/`cc`. The rounded figure is never fed back into a
  calculation, and it is `null` exactly when the value is `null`.
- **Case E raises four `NOT_DETERMINABLE` warnings, not three.** `D10` and `D60` each have one
  undefined end, and because `Cu` and `Cc` need those sizes the two indicator warnings follow. `D30`
  is determinate on both curves, so it raises none. The count in the fixture table was corrected; no
  value, bound or blocker list changed.

The length-unit helper used for openings lives in `src/stratalab/core/units.py` beside the existing
mass helper, so that both procedures share one unit layer. The verification record is
`docs/verification/particle_size_distribution.md`.

## Consequences

- The result schema is settled for v1: the balance with its classification, the criterion with its
  provenance and adoption record, the derived finality with its recorded prerequisites and blockers,
  percentages, cumulative and
  **both passing bounds** per sieve, the **size bounds** with their reversed direction, the
  coefficients as per-curve indicators, the disagreement between the bounds, the extent and the
  reporting precision. There is deliberately no single `percent_passing` field and no `final` field
  that stands on its own.
- Two new registry entries (one standard, one literature) are required before the contract can
  validate; both are specified verbatim in the specification, §2.5.
- Sixteen of the thirty-one diagnostics describe reporting conditions (`WARNING`/`NOTE`) and are
  expected to appear in ordinary use — `PSD_FINALITY_WITHHELD` is one of them, and in V1 it appears on
  every result, because finality is withheld from all of them (`Q11`); fifteen describe *input or
  arithmetic* failures and should not.
- Every `D`-value costs two computations instead of one, and the benchmark suite doubles in
  expectation rather than in construction (the same masses, two bounds). That is the price of not
  inventing a distribution for mass nobody weighed, and it is small.
- A consumer that ignores `engineering_finality` can still plot the wrong thing. The schema cannot
  prevent that; the finality state, its blockers, the `NOTE` and the classification all point at it,
  and the verification record states the consumer rule.
- The procedure can be combined with a future hydrometer procedure without redefining its schema,
  because its curve is a table of `(opening, lower passing bound, upper passing bound)` and nothing
  else.

## Not established by this ADR

- That the implementation carries out `ASTM D6913/D6913M-17(2025)` as written. No clause was read.
- Any specimen mass, sieving duration, agitation, overloading limit, balance accuracy, drying
  regime, replicate count, mass-balance tolerance or reporting table taken from the standard.
- Any experimental agreement with a measured sieve analysis. No such dataset exists in this
  repository.
- **The recovery criterion, and whether the standard permits a curve at all from a specimen with an
  incomplete recovery.** Both are unresolved (`Q3`); the 1.0 % figure is this project's policy, is
  labelled as one in every result, and confers no finality.
- **That any policy in this repository has been adopted by a named person.** None has.
- **That any of the five finality prerequisites of `D4.2a` is satisfied.** None is: the clause review
  is `not_reviewed`, the reporting-precision method is unresolved (`Q4`), the validation is planned
  rather than performed, no reviewer exists (`D3`), and the edition has not been read. That is why
  every V1 result is `withheld` — and why the withholding is not a claim that the calculation failed.
- The location of gradation material inside Das chapter 2: the chapter is mapped, the section is
  not, and no page number is recorded.
- The suitability of the curve for classification: `Cu` and `Cc` here are indices, not a
  classification, and Atterberg limits are a different procedure.
