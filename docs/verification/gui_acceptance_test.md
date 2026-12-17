# Manual GUI acceptance test record — 2026-12-17

**Scope:** the local interface (`stratalab.web`) as operated by the project owner, for the three
implemented procedures.
**Status recorded here:** three scenarios tested by hand; all three judged successful by the project
owner; the arithmetic of each scenario spot-checked independently while writing this record.
**Not established by this record:** standards compliance, laboratory validation, independent
verification of the engine, engineering approval, or production readiness. See §10.

This record exists so that the manual exercise is documented with the same discipline as the
automated evidence. It is a record of **user-reported observations**, not a test run by the
reviewing environment, and it is not evidence that the automated suite was re-run.

## 1. Purpose and scope

The automated suite exercises the engine through Python, the serialiser and the command line. Until
this exercise nothing had been written down about a person using the interface end to end. This
record covers exactly that: the project owner operated the locally running interface on 2026-12-17,
entered the scenarios in §5–§7, and reported what was displayed.

In scope:

- one water content scenario (test A);
- one invalid and one valid specific gravity scenario (tests B1 and B2);
- one sieve analysis scenario with incomplete mass recovery (test C).

Out of scope, and not claimed: every other input combination, the `moist` specific gravity route,
temperature correction away from 20 °C, browser automation, and any comparison with laboratory
measurements. §9 lists this in full.

## 2. Evidence classification

Four categories are kept apart in this record, deliberately.

### A. Manual GUI observations — user-reported

The observations in §5–§7 are what the project owner reports having entered and seen. They are
labelled throughout as **user-reported**. They were not observed, reproduced, recorded or
cross-checked by the reviewing environment, which has no access to the local machine, the browser,
the running server, its address, its logs or any screenshot. No screenshot was taken or supplied,
and none is implied.

### B. Arithmetic spot-checks — independently checked here

For each scenario the elementary arithmetic is written out and was recomputed from the supplied
numbers alone, using the documented relations:

- water content, `w = 100 · (m₁ − m₂) / (m₂ − m_c)`
  (`docs/verification/water_content.md`);
- specific gravity, `d = m_s + m_pw − m_psw` and `Gs(T) = m_s / d`, with
  `Gs(20 °C) = K · Gs(T)` and `K = ρ_w(T) / ρ_w(20 °C)`
  (`docs/verification/specific_gravity.md`);
- sieve passing bounds, `passing_upper = 100 − cumulative`,
  `passing_lower = 100 − cumulative − 100·U/M`
  (`docs/verification/particle_size_distribution.md`, §2).

This is a check that each reported number is consistent with the supplied inputs and the published
relations. **It is not a reproduction of the interface, not a re-run of the engine, and not an
independent validation of the procedures.**

### C. Existing automated evidence — repository, unchanged by this exercise

The repository contains automated tests for the engine, the serialiser, the command line, the
visualisation geometry and the interface's own wiring:

| Layer | Location |
| --- | --- |
| Procedure unit tests | `tests/unit/test_water_content.py`, `tests/unit/test_specific_gravity.py`, `tests/unit/test_particle_size_distribution.py` |
| Property tests | `tests/property/` |
| Reference cases | `tests/benchmark/`, `tests/fixtures/benchmarks_*.json` |
| Serialisation, units, rounding, contracts, references | `tests/unit/test_serialization*.py`, `tests/unit/test_units.py`, `tests/unit/test_rounding.py`, `tests/unit/test_contract.py`, `tests/unit/test_references.py` |
| Interface wiring, pages, geometry, layering | `tests/web/` |
| Project invariants | `tests/meta/test_meta.py` |

For the published commit `1e7c16e9dca8991e3b51ac9058c8ccefe31f54db` the CI workflow run for that
commit is <https://github.com/amirwf3-pixel/StrataLab/actions/runs/50028991375>: three matrix jobs
(Python 3.11, 3.12, 3.13). Each job is `completed` with conclusion `success`, and all 14 steps of
each job succeeded — the nine defined steps, which include lint, format check, type check, the test
run with coverage, the installed-CLI check, the interface start page and the wheel-content
assertion, plus the setup, post and completion steps. That is automated evidence about the code
at that commit; it is **not** evidence about the manual exercise recorded here, and this document
is not a re-run of it.

The interface is a presentation layer: `src/stratalab/web/engine.py` looks the procedure up in
`registered_procedures()` and calls `build_output` and `dump_document`, and the repository's
`tests/web/test_web_layering.py` asserts that the interface imports no concrete procedure module.
Nothing in the interface computes an engineering value. The observations in §5–§7 are consistent
with that design, but this record does not rest on it: they are reported observations.

### D. Untested behaviour and limitations

See §9. Nothing in this record upgrades any `verification_status`, `clause_review` state, finality
state, diagnostic or acceptance criterion. All three procedures remain `BENCHMARK_VERIFIED`,
`clause_review: not_reviewed`, with human review not performed.

## 3. Test environment

A **user-operated local GUI**: the project owner ran the interface on their own machine and entered
the scenarios by hand. The repository documents the launcher as `stratalab-web`, binding
`127.0.0.1` by default, with `http://127.0.0.1:8000` as the default address
(`README.md`, "Graphical interface"). **The address actually used was not recorded, the page was not
accessed by the reviewing environment, and no endpoint is asserted to have been inspected.**

Deliberately not recorded, because it was not supplied: operating system and version, browser and
version, Python version used locally, hardware, screen or window size, and any timestamp other than
the test date.

## 4. Summary of results

| # | Test | Scenario | User-reported outcome | Arithmetic spot-check (§B) |
| --- | --- | --- | --- | --- |
| A | Water content | 20 / 80 / 70 g container, moist, dry | Reported 20.0 %; mass conversions shown; trace shown; clause-review diagnostic shown; judged successful | `m_w = 10 g`, `m_s = 50 g`, `w = 20.0 %` — consistent |
| B1 | Specific gravity, invalid | 100 g dry soil; pycnometer 650 / 820 g; 20 °C | Rejected; `SG_DISPLACED_WATER_NOT_POSITIVE`; no numerical result; rejection judged correct | `d = −70 g` — a non-positive displaced mass, so rejection is justified |
| B2 | Specific gravity, valid | 100 g dry soil; pycnometer 650 / 688 g; 20 °C | Reported 1.61; `SG_OUTSIDE_TYPICAL_RANGE` shown as a warning, not a rejection; trace, JSON, provenance and limitations shown; judged successful | `d = 62 g`, `Gs(20 °C) = 1.6129…`, reported `1.61` — consistent |
| C | Particle size distribution | 1000 g total, 7 sieves = 850 g retained, pan 100 g | Mass balance shown; 10.0–15.0 % passing at 0.075 mm; passing-band chart; sizes and indicators; missing-mass diagnostics and finality blockers visible; 44-step trace; JSON download available; judged successful | `recovery = 95.0 %`, `U = 5.0 %`, `cumulative = 85 %` ⇒ `10.0–15.0 %` — consistent |

Every observation above is a **user-reported manual GUI smoke test**. "Judged successful" is the
project owner's judgement, recorded as such.

## 5. Test A — water content

### Inputs as entered

| Field | Value |
| --- | --- |
| Container mass | 20 g |
| Container + moist soil | 80 g |
| Container + dry soil | 70 g |

### Arithmetic spot-check

```
m_w = 80 − 70            = 10 g
m_s = 70 − 20            = 50 g
w   = 100 · 10 / 50      = 20.0 %
```

The procedure reports to one decimal place, so `reported_percent` is `20.0` — the value the owner
reports seeing.

### User-reported observations

- Reported water content: **20.0 %**.
- The mass conversions (grams to kilograms) were displayed correctly.
- The calculation trace was displayed.
- The expected diagnostic stating that the standard's clauses have not been reviewed was displayed.
  The repository documents this as `WC_STANDARD_CLAUSES_NOT_REVIEWED`, severity `note`, generated
  from the contract while `clause_review` is `not_reviewed`
  (`docs/verification/water_content.md`); the code itself was not quoted in the observation.
- The owner considered the test successful.

### Qualification

This is one specimen. It demonstrates that a hand-entered water content reaches the interface, is
calculated and is displayed with its trace, and that the clause-review note is not suppressed by the
interface. It says nothing about drying practice, balance accuracy, replicate determinations or the
procedural requirements of the cited standard, none of which is implemented.

## 6. Test B — specific gravity

Both cases used the `oven_dry` route at 20 °C. The `moist` route was not exercised (§9).

### B1 — invalid mass balance

| Field | Value |
| --- | --- |
| Dry soil mass | 100 g |
| Pycnometer + water | 650 g |
| Pycnometer + soil + water | 820 g |
| Test temperature | 20 °C |

Arithmetic spot-check:

```
d = m_s + m_pw − m_psw = 100 + 650 − 820 = −70 g
```

A displaced-water mass of `−70 g` is physically impossible, so no result exists to report.

User-reported observations:

- The input was rejected.
- The diagnostic shown was `SG_DISPLACED_WATER_NOT_POSITIVE`.
- No numerical result was generated.
- The owner considered the rejection correct and the test successful.

That code is documented with severity `error` and class *impossibility* in
`docs/verification/specific_gravity.md`; the documented behaviour is an error diagnostic, no result,
and no `result` object in the output document. The user-reported outcome matches the supplied
arithmetic: the rejection is the correct response to a negative displaced mass.

### B2 — valid mass balance

| Field | Value |
| --- | --- |
| Dry soil mass | 100 g |
| Pycnometer + water | 650 g |
| Pycnometer + soil + water | 688 g |
| Test temperature | 20 °C |

Arithmetic spot-check:

```
d      = 100 + 650 − 688          = 62 g
Gs(T)  = 100 / 62                 = 1.612903… (dimensionless)
K      = ρ_w(20 °C) / ρ_w(20 °C)  = 1.0
Gs(20) = 1.0 · 1.612903…          = 1.612903…
reported (half up, 2 dp)          = 1.61
```

The temperature correction at exactly the reference temperature is the identity by definition, so
this case carries no information about the correction itself — a point that matters for §9.

User-reported observations:

- The reported result was **1.61**.
- `SG_OUTSIDE_TYPICAL_RANGE` was displayed as a **warning**, not as a rejection.
- The calculation trace, the JSON output, the provenance information and the limitations were
  displayed.
- The owner considered the test successful.

`SG_OUTSIDE_TYPICAL_RANGE` is documented with severity `warning` and class *unusual but valid*,
raised when the reported value falls outside the reference interval 2.60–2.90 taken from the cited
mineral table (`docs/verification/specific_gravity.md`). `1.61` is below that interval, which is
consistent with the warning being shown while the result is still reported. The interval is a
reference for a warning, never a rejection criterion and never an input to the arithmetic.

### Qualification that must not be dropped

The reported 1.61 lies well below the range expected of ordinary mineral soils. This test
demonstrates **numerical execution and warning behaviour**. It is **not** evidence that the input
represents a typical soil specimen, that the value is plausible for any real material, or that the
procedure agrees with laboratory measurements. It is deliberately kept in the record as a warning
path, not as a physically meaningful determination.

## 7. Test C — particle size distribution

### Inputs as entered

Total dry mass 1000 g; pan mass 100 g.

| Opening (mm) | Retained mass (g) |
| ---: | ---: |
| 4.75 | 100 |
| 2.00 | 150 |
| 0.850 | 200 |
| 0.425 | 150 |
| 0.250 | 100 |
| 0.150 | 100 |
| 0.075 | 50 |

### Arithmetic spot-check

```
R       = Σ mᵢ          = 100 + 150 + 200 + 150 + 100 + 100 + 50 = 850 g
M_rec   = R + P_pan     = 850 + 100                             = 950 g
U       = M − M_rec     = 1000 − 950                            = 50 g
recovery                = 100 · 950 / 1000                      = 95.0 %
100·U/M                 = 100 · 50 / 1000                       = 5.0 %
cumulative retained at 0.075 mm = 100 · 850 / 1000              = 85.0 %
passing_upper           = 100 − 85.0                            = 15.0 %
passing_lower           = 15.0 − 5.0                            = 10.0 %
```

So the documented missing-mass model gives a passing interval of **10.0–15.0 %** at 0.075 mm for
these readings, which is the interval the owner reports seeing. The interval is not a rounded
coincidence: the two bounds differ by exactly the unrecovered percentage, which is the property the
procedure is built on and the property `tests/web/test_chart.py` asserts of the plotted band.

With `100·U/M = 5.0 %`, the classification implied by the documented rule is
`outside_declared_criterion` (the 1.0 % figure is this project's own policy, `status: unresolved`,
adopted by no one), and finality remains `withheld` with non-empty blockers, as it does for every V1
result.

### User-reported observations

- The mass-balance values above were displayed.
- At the 0.075 mm sieve, the passing interval **10.0–15.0 %** was displayed.
- The passing-band chart was displayed.
- Characteristic-size bounds and coefficient indicators were displayed.
- Missing-mass diagnostics and engineering-finality blockers remained visible.
- A **44-step** calculation trace was displayed.
- JSON download was available.
- The owner considered the test successful.

### Qualification that must not be dropped

The mass balance and the stated passing interval are checked above from the supplied inputs and the
documented model. **No characteristic diameter, interpolation result, coefficient (`Cu`, `Cc`),
trace step count or chart coordinate was independently recalculated in this record**, and none is
claimed to have been verified. The 44-step trace length is recorded as reported, not checked. The
specific diagnostic codes beyond the categories the owner described were not recorded, so no code
list is asserted for this test; the repository documents the corresponding conditions (for example
the finality note and the mass-balance classification) in
`docs/verification/particle_size_distribution.md` and
`docs/specifications/particle_size_distribution.md`.

## 8. Diagnostics and warnings observed

Only the codes the owner quoted are reproduced as quoted. The severity and class are taken from the
repository's verification records, not from the observation.

| Code | Severity | Class (repository) | Test | Seen by the owner |
| --- | --- | --- | --- | --- |
| `WC_STANDARD_CLAUSES_NOT_REVIEWED` | note | informational | A | Expected and observed, described in words rather than quoted |
| `SG_DISPLACED_WATER_NOT_POSITIVE` | error | impossibility | B1 | Quoted exactly |
| `SG_OUTSIDE_TYPICAL_RANGE` | warning | unusual but valid | B2 | Quoted exactly |
| Missing-mass and finality diagnostics (no code quoted) | not recorded | — | C | Described as visible |

Two consequences of the severity model are visible in these tests and unchanged by them: a
`warning` does not suppress a result (B2 reported 1.61), and an `error` produces no result at all
(B1). The interface presents the engine's status and diagnostics unchanged, and
`tests/web/test_web_pages.py` asserts that a rejected input is shown as a rejection; the
observation is consistent with that design.

## 9. Untested functionality and limitations

1. **One local environment.** One machine, one operator, one session. Operating system, browser,
   Python version and hardware were not recorded, so nothing here generalises across environments.
2. **No automated browser test.** The manual exercise used a human and a browser. It did not run
   browser automation, and no such automation exists in the repository; `tests/web/` drives the
   application through its test client, which is a different kind of check.
3. **The `moist` specific gravity route was not tested.** Only `oven_dry` was exercised. The `moist`
   route derives the dry mass from a moist mass and a water content; that path has automated tests
   but no manual GUI observation recorded here.
4. **Temperature correction other than 20 °C was not tested.** B2 was run at the reference
   temperature, where the factor is 1.0 by definition. The correction has automated reference cases
   at 0, 15, 25 and 40 °C, but the interface was not exercised at any temperature other than
   20 °C.
5. **Not all inputs, edge cases or failure modes were tested.** One invalid case (B1) and one valid
   case (B2) exist for specific gravity, and one scenario for each of the other two procedures.
   Unit switching beyond grams, inch openings, unit-equivalent records, rounding boundaries, plateau
   curves, undeterminable characteristic sizes, zero-mass and non-finite inputs, and rejected sieve
   records were not exercised through the interface.
6. **No physical laboratory comparison.** No measured dataset was used. Nothing here compares a
   result with a laboratory determination, and none exists in the repository.
7. **No complete independent recalculation of the PSD output.** Characteristic sizes, the log-linear
   interpolation, `Cu`, `Cc`, chart coordinates and the trace length were not recomputed.
8. **No procedural clause review and no compliance assessment.** `clause_review` remains
   `not_reviewed` for all three procedures. Sieve-set selection, specimen mass, sieving procedure,
   balance accuracy, drying, replicates, reporting tables and the standards' own rules are not
   implemented, and these tests establish nothing about them.
9. **Finality restrictions and diagnostics remain in force.** Every V1 result is `withheld` with
   recorded blockers, and the 1.0 % mass-recovery figure remains an unresolved project policy that
   confers no finality. A successful manual test does not change either.
10. **No engineering review.** No named engineer has reviewed the implementation, the interface or
    this record. All three procedures remain `BENCHMARK_VERIFIED` with human review not performed.
11. **This file is not verification evidence named by a procedure contract.** The contracts name
    `docs/verification/<procedure>.md`; this record is additional documentation of a manual
    exercise and changes no status, threshold, diagnostic or evidence list.

## 10. Conclusion and non-claims

Conclusions, in the strongest form the evidence supports:

1. The three procedures received **successful user-reported manual smoke tests** for the specific
   scenarios in §5–§7. A fourth scenario (B1) was a deliberate invalid input, rejected as
   expected.
2. The invalid specific gravity case was **correctly rejected** according to the owner's
   observation and the supplied mass-balance arithmetic: `d = −70 g` cannot produce a result,
   and the documented diagnostic for that condition was the one displayed.
3. The tests demonstrate that the owner could operate the local interface and observe the expected
   outputs — results with their reported precision, traces, diagnostics with severity, provenance,
   limitations, the passing band and a JSON download — for these scenarios.
4. The arithmetic spot-checks in §B confirm that the primary outcomes the owner reported —
   `20.0 %` for A, the rejection in B1, `1.61` for B2, and the `95.0 %` recovery with a
   `10.0–15.0 %` passing interval for C — are consistent with the supplied inputs and the
   published relations. They say nothing about the outputs that were not recomputed (§9, item 7).

What these tests do **not** establish, stated plainly:

- **No ASTM procedural compliance.** No clause of ASTM D2216-19, ASTM D854-23 or
  ASTM D6913/D6913M-17(2025) has been reviewed; `clause_review` stays `not_reviewed`. Nothing here
  establishes compliance with those standards, and nothing here should be described as compliant.
- **No laboratory validation.** No measured specimen, no reference material, no round-robin result.
- **No independent verification of every engine calculation.** The spot-checks cover four short
  calculations; the engine's full behaviour is covered by its automated suite, not by this exercise.
- **No engineering approval or authorisation.** No engineer has approved this software or these
  results, and no review record exists.
- **No production readiness is established for unrestricted engineering use.** These are smoke
  tests of one interface in one environment.

No status in this repository is raised by this document. The procedures are `BENCHMARK_VERIFIED`,
`clause_review: not_reviewed`, finality `withheld`; that is exactly what they were before it.

## 11. Provenance of this record

- The observations in §5–§7 were **supplied by the project owner** from their own use of the
  locally running interface on 2026-12-17. No screenshot, log, trace dump or output document was
  supplied.
- The measurements, environment and procedure of the exercise were not instrumented; the record
  therefore describes what the owner reports, not what was captured.
- The reviewing environment has access to the repository only. It did **not** open the interface,
  reach `127.0.0.1`, run the Flask server, inspect a browser, or rerun the reported tests. The
  arithmetic in §B was recomputed from the supplied numbers and the repository's documented
  relations; that recomputation is all that was done here.
- This record was written 2026-12-17, at the owner's request, to place the manual exercise alongside
  the automated evidence without upgrading it.
- It is a documentation-only addition: no source file, test, dependency, workflow, changelog, ADR,
  standards registry, verification record or release artefact was modified, and no procedure
  contract was changed.
