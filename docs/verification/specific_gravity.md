# Verification record — `specific_gravity` v1.0.0

**Verification status: `BENCHMARK_VERIFIED`**
**Clause review: `not_reviewed`**
**Human review: NOT PERFORMED**

This record states exactly what has been verified, how, and what has not been verified. It is
deliberately uncomfortable reading where evidence is missing.

The decisions behind the model — which routes are supported, why the mass balance is what it is,
and why the temperature correction has the direction it has — are recorded separately in
[`docs/adr/0003-specific-gravity-method.md`](../adr/0003-specific-gravity-method.md).

## What the procedure computes

```
m_s   = m_dry                                   oven_dry route
m_s   = m_moist / (1 + w/100)                   moist route

d     = m_s + m_pw − m_psw                      mass of water displaced by the solids
Gs(T) = m_s / d                                 specific gravity at the recorded temperature
K     = ρ_w(T) / ρ_w(20 °C)                     temperature correction factor
Gs(20)= K · Gs(T)                               specific gravity at the reference temperature
```

where `m_pw` is the mass of the pycnometer filled with water at `T`, `m_psw` the mass of the
pycnometer holding the soil and water at `T`, and `ρ_w` the density of water. Masses may be
supplied in any compatible mass unit and are normalised to kilograms before subtraction. `Gs` is
dimensionless and is never stored as a mass or a density.

`ρ_w(T)` is computed, not looked up and not assumed to be 1000 kg/m³, from the closed form of the
Tanaka et al. (2001) recommended table over 0–40 °C:

```
ρ_w(t) = a₅ · (1 − (t + a₁)² (t + a₂) / (a₃ (t + a₄)))
a₁ = −3.983035, a₂ = 301.797, a₃ = 522528.9, a₄ = 69.34881, a₅ = 999.974950
```

A recorded temperature outside 0–40 °C is refused, never extrapolated.

The reported value is `Gs(20 °C)` rounded half up to two decimal places. The unrounded
`Gs(T)`, `Gs(20 °C)`, `K` and both densities are retained in the result and in the trace.

## Inputs, outputs, diagnostics and trace

### Inputs

One `mass_unit` declares the unit of every mass in the document, and one `method` declares the
route. No input is required that the selected route does not use.

| Field | Unit | Required | Meaning |
| --- | --- | --- | --- |
| `method` | — | always | `oven_dry` or `moist`; records how the mass of solids was obtained |
| `mass_unit` | — | always | `mg`, `g`, `kg`, `t`, `lb` or `oz`, declared once for all masses |
| `test_temperature_celsius` | °C | always | temperature of the pycnometer contents, 0 to 40 |
| `dry_soil_mass` | `<mass_unit>` | `oven_dry` | mass of dry soil solids |
| `moist_soil_mass` | `<mass_unit>` | `moist` | mass of the specimen at its field water content |
| `water_content_percent` | % | `moist` | water content of a companion specimen, used to derive the dry mass |
| `pycnometer_water_mass` | `<mass_unit>` | always | pycnometer filled with water at the recorded temperature |
| `pycnometer_soil_water_mass` | `<mass_unit>` | always | pycnometer with the soil and water at the recorded temperature |
| `sample_id`, `notes` | — | optional | free text, echoed into the result and never read by the arithmetic |

A field belonging to the other route is accepted and flagged as `SG_FIELD_NOT_USED_BY_METHOD`; it
never changes the result.

### Outputs

`specific_gravity_at_test_temperature`, `specific_gravity_20c` and `reported_specific_gravity` are
dimensionless, as is `temperature_correction_factor`. `water_density_kg_m3`,
`water_density_at_20c_kg_m3` and the masses are physical quantities in kg/m³ and kg. The method,
the recorded temperature and the declared mass unit are echoed so that the document can be read
without the input file.

### Diagnostics

Every finding has a stable code and one of three severities. The vocabulary is asserted by
`test_the_diagnostic_vocabulary_is_stable`, so it cannot drift away from this table.

| Code | Severity | Class | Raised when |
| --- | --- | --- | --- |
| `SG_METHOD_MISSING` | error | input | `method` is absent |
| `SG_METHOD_NOT_STRING` | error | input | `method` is not a string |
| `SG_METHOD_UNSUPPORTED` | error | applicability | a route other than `oven_dry` or `moist` is named |
| `SG_MASS_UNIT_MISSING` | error | input | `mass_unit` is absent |
| `SG_MASS_UNIT_NOT_STRING` | error | input | `mass_unit` is not a string |
| `SG_MASS_UNIT_INVALID` | error | input | the unit is unknown, or does not measure mass |
| `SG_FIELD_MISSING` | error | input | a required field is absent; the field is named |
| `SG_VALUE_NOT_NUMERIC` | error | input | a value is a boolean, a string or another non-number |
| `SG_VALUE_NOT_REPRESENTABLE` | error | input | an integer literal exceeds the double range |
| `SG_VALUE_NOT_FINITE` | error | input | a value is `NaN` or `±Infinity` |
| `SG_MASS_NOT_REPRESENTABLE` | error | input | a mass overflows after conversion to kilograms |
| `SG_TEMPERATURE_OUT_OF_RANGE` | error | applicability | the temperature is outside 0–40 °C |
| `SG_WATER_CONTENT_NEGATIVE` | error | input | a negative water content is offered for the moist route |
| `SG_NEGATIVE_MASS` | error | impossibility | a recorded mass is negative |
| `SG_ZERO_MASS` | error | impossibility | a recorded mass is exactly zero |
| `SG_DISPLACED_WATER_NOT_FINITE` | error | impossibility | the mass balance overflows |
| `SG_DISPLACED_WATER_NOT_POSITIVE` | error | impossibility | the masses imply zero or negative displaced water |
| `SG_REPORTED_VALUE_NOT_REPRESENTABLE` | error | impossibility | the corrected value cannot be rounded for reporting |
| `SG_FIELD_NOT_USED_BY_METHOD` | warning | applicability | a field belonging to the other route is present |
| `SG_OUTSIDE_TYPICAL_RANGE` | warning | unusual but valid | the reported value is outside 2.60–2.90 |
| `SG_STANDARD_CLAUSES_NOT_REVIEWED` | note | informational | generated from the contract while clause review is `not_reviewed` |

A warning never suppresses the result, and a note never changes it.

### Trace

The trace records, in order: each recorded mass with the value and unit as written in the input and
its value in kilograms; the recorded temperature; the water content and the derived dry mass for
the `moist` route; the density of water at the recorded temperature and at 20 °C; the displaced
water mass; the uncorrected `Gs(T)`; the correction factor; the corrected `Gs(20 °C)`; and the
reported value with the rounding applied to it. A reviewer can therefore recompute the reported
number from the trace alone, which `test_trace_is_recomputable` asserts.


## Reference cases

Recorded in `tests/fixtures/benchmarks_specific_gravity.json` and exercised by
`tests/benchmark/test_specific_gravity_benchmarks.py`. All masses in the first column are
`dry (or moist) / pycnometer + water / pycnometer + soil + water`.

| Case | Recorded masses | Arithmetic | Expected |
| --- | --- | --- | --- |
| SG-B1 | 25.000 / 650.000 / 665.625 g at 20 °C | d = 9.375 g, Gs = 25/9.375 = 8/3 | 2.6667, reported 2.67 |
| SG-B2 | moist 31.250 g at w = 25 %, same pycnometer | m_s = 31.250/1.25 = 25.000 g, d = 9.375 g | 2.6667, reported 2.67 |
| SG-B3 | 0.025 / 0.650 / 0.665625 kg | SG-B1 recorded in kilograms | 2.6667, reported 2.67 |
| SG-B4 | SG-B1 measured at 25 °C | K = ρ(25)/ρ(20) = 0.998838 | 2.66357, reported 2.66 |
| SG-B5 | SG-B1 measured at 15 °C | K = 1.000897 | 2.66906, reported 2.67 |
| SG-B6 | SG-B1 measured at 0 °C | K = 1.001639 | 2.67104, reported 2.67 |
| SG-B7 | SG-B1 measured at 40 °C | K = 0.993998 | 2.65066, reported 2.65 |
| SG-B8 | 30.000 / 650.000 / 672.000 g | d = 8.000 g, Gs = 3.75 | 3.75, outside the typical band → warning |
| SG-B9 | 25.000 / 650.000 / 665.000 g | d = 10.000 g, Gs = 2.50 | 2.50, below the typical band → warning |

Three properties are asserted of these cases, and each is a separate test:

1. **The mass balance.** SG-B1 to SG-B3 use masses that are exactly representable in binary, so
   `d` is exact and `Gs = 8/3` follows by hand. The property suite goes further and reproduces the
   quotient from `fractions.Fraction` for random integer masses, which is a path independent of
   the floating-point implementation.
2. **The correction direction.** SG-B6, SG-B1, SG-B4 and SG-B7 record the *same masses* at 0, 20,
   25 and 40 °C, and the corrected values must be strictly ordered from cold to warm. A
   determination made in cold water under-reports `Gs` and must be scaled up; the inverse
   correction would double the error, and the test fails if the factor is inverted.
3. **Independence of the density relation.** Every case is recomputed with the independent Kell
   (1975) relation instead of the Tanaka relation, and must produce the *same reported value*.

The correction direction is only monotonic above about 4 °C, because the density of water peaks
there. Below that point warmer water is denser, so the correction factor rises with temperature.
The property test states its monotonicity over 4–40 °C for that reason, and a separate test
asserts the peak itself.

### Textbook cross-reference, and where the typical band comes from

SG-B1 and SG-B2 are quartz sand. Das, *Principles of Geotechnical Engineering*, 7th edition —
chapter 2, *Origin of Soil and Grain Size*; section 2.4, *Specific Gravity (Gs)*; table 2.4,
*Specific Gravity of Common Minerals* — lists quartz at `Gs = 2.65`. The case computes 2.6667,
which lies within 1 % of that tabulated value.

The case is **not** a transcription of the table, and it does not reproduce the table to more
figures: agreement to within 1 % is the whole of the claim, and
`test_quartz_case_is_linked_to_the_cited_table` asserts exactly that and no more. What the
reference value establishes is that the implemented mass balance returns the right order of
magnitude for a mineral whose specific gravity is not in dispute — a consistency check on the
science, not a benchmark of the arithmetic, which is carried by the cases above.

The same table is the origin of the 2.60–2.90 band used by `SG_OUTSIDE_TYPICAL_RANGE`: most of the
listed soil minerals fall approximately within that interval, while individual minerals fall outside
it. The band is therefore recorded as a *reference interval for a warning* — never as a physical
limit, never as a rejection criterion, and never as an input to the arithmetic. A value outside it
is reported, with a warning, and nothing else about the document changes.

The chapter, section and table mapping was verified by the project owner on 2026-12-16 from the
extracted text of their local copy of Das, *Principles of Geotechnical Engineering*, 7th edition.
The **printed page number is not recorded**, because it has not been confirmed directly from the
book; the registry reports `page` as pending and a test enforces that it stays absent until
someone confirms it. The implementation has not opened the book.

### The water-density relation, checked against an independent published fit

The relation the procedure uses was **not** checked against the paper it comes from: the paper is
not available to the implementation. It was instead checked against a different published
functional form (Kell, 1975), fitted to different data:

| Temperature | Tanaka et al. (used) | Kell (independent) | Difference |
| --- | --- | --- | --- |
| 0 °C | 999.84283 | 999.83952 | 3.3 × 10⁻⁶ relative |
| 10 °C | 999.70270 | 999.69963 | 3.1 × 10⁻⁶ relative |
| 20 °C | 998.20675 | 998.20413 | 2.6 × 10⁻⁶ relative |
| 40 °C | 992.21521 | 992.21577 | 5.6 × 10⁻⁷ relative |

The largest disagreement over 0–40 °C is 3.4 × 10⁻⁶ relative, and the test tolerance is
5 × 10⁻⁶. The two also reproduce the accepted densities of air-free water at 4 °C
(999.975 kg/m³) and 20 °C (998.207 kg/m³). Two published fits agreeing is evidence that the
implemented coefficients are not mistranscribed; it is not proof that either is correct to more
figures than the agreement shows.

### Provenance, stated plainly

These cases were computed by direct arithmetic by the author of the implementation, on 2026-12-16.
The arithmetic is written out above so that any reader can confirm each value in a few seconds.

**The author of an implementation checking their own arithmetic is not independent verification,
and this record does not present it as such.** The provenance field in the fixture file says
`human_confirmation: PENDING`, and a test asserts that it stays that way until a person has actually
confirmed the cases.

Two different things are recorded here and must not be conflated. The *source mapping* — which
chapter, section and table of the textbook defines specific gravity and lists the mineral values —
has been verified by the project owner against their copy. The *arithmetic* of the reference cases
has not been reviewed by any second person, and the verification status remains
`BENCHMARK_VERIFIED` rather than `HUMAN_REVIEWED` for that reason.

## Automated evidence

| Property | Test |
| --- | --- |
| Reproduces the reference cases to 1 × 10⁻¹² relative | `tests/benchmark/test_specific_gravity_benchmarks.py` |
| The reported value is unchanged when the independent water-density relation is used | `tests/benchmark/test_specific_gravity_benchmarks.py` |
| Matches exact rational arithmetic on binary-exact masses | `tests/property/test_specific_gravity_invariants.py` |
| Both routes give the same value for the same solids, so the specimen's water cancels | `tests/property/`, `tests/unit/test_specific_gravity.py` |
| Result is invariant to the unit the masses are recorded in | `tests/property/test_specific_gravity_invariants.py` |
| Result is invariant to a change of scale in the whole determination | `tests/property/test_specific_gravity_invariants.py` |
| The correction factor is exactly 1 at 20 °C and has the derived direction on both sides | `tests/unit/test_specific_gravity.py` |
| The correction peaks near 4 °C, as the density relation requires | `tests/property/test_specific_gravity_invariants.py` |
| The water-density relation agrees with an independent published fit to 5 × 10⁻⁶ | `tests/unit/test_specific_gravity.py` |
| Every reported field is finite and positive over the random input space | `tests/property/test_specific_gravity_invariants.py` |
| A temperature outside 0–40 °C is refused, never extrapolated | `tests/unit/test_specific_gravity.py` |
| A non-positive or non-finite displaced mass is refused, with no result | `tests/unit/test_specific_gravity.py` |
| A refused balance leaves no non-finite value in the trace or the document | `tests/unit/test_specific_gravity.py` |
| The typical band 2.60–2.90 is a warning, never a rejection | `tests/unit/test_specific_gravity.py`, benchmarks SG-B8/SG-B9 |
| Missing, non-numeric, non-finite and oversized values are refused with the field named | `tests/unit/test_specific_gravity.py` |
| An unknown route is refused rather than mapped onto a supported one | `tests/unit/test_specific_gravity.py` |
| A field belonging to the other route is flagged, and does not change the result | `tests/unit/test_specific_gravity.py` |
| Output is byte-identical across 100 runs | `tests/unit/test_specific_gravity.py` |
| The trace recomputes the reported value | `tests/unit/test_specific_gravity.py` |
| The CLI reaches the procedure, and a refusal exits non-zero with no result | `tests/unit/test_cli.py` |

The recorded test run covers 100 % of statements and branches of the package, including every
branch of the new procedure. The CI configuration (`pyproject.toml`, `fail_under = 95`) **enforces
a floor of 95 %**; the 100 % figure describes the run recorded in this repository, not a guarantee
that CI has executed — the workflow is defined but no run of it is claimed here.

**A note on the full-precision value.** `specific_gravity_20c` is the value as computed in IEEE
double precision. SG-B1 reports `2.6666666666666603` rather than exactly `8/3`, because the masses
are multiplied by 10⁻³ on the way to kilograms and the displaced mass is a small difference of
larger numbers. That is arithmetic, not measurement noise, and it is not hidden: the reported
value, 2.67, is unaffected. A reviewer comparing an output document against a hand calculation
should compare the rounded value, as for water content.

## What is NOT verified

This is the important section.

1. **No clause of ASTM D854-23 has been read.** The standard's text was not available to the
   implementation. Everything procedural is missing: removing entrained air by boiling or vacuum,
   temperature equilibration, filling the pycnometer to the mark, balance accuracy and
   readability, replicate determinations and their acceptance criteria, the standard's own
   temperature-correction table, and its reporting rules. The designation is recorded with edition
   status `not_verified` and clause review `not_reviewed`.
2. **Neither route is shown to be carried out as the standard directs.** `oven_dry` and `moist`
   describe how the mass of solids was obtained. Supporting both routes is a statement about
   arithmetic, not about method. A determinate value from a non-conforming determination is a
   correct calculation of the wrong measurement, and nothing here can detect that.
3. **The water-density relation was not checked against its source.** The paper was not read; the
   relation was validated against an independent published fit and against accepted values, as
   described above.
4. **No human has reviewed this implementation.** No engineer has examined the code, the reference
   cases or this record.
5. **No worked example from the textbook has been transcribed, and no page number is recorded.**
   The chapter, section and table mapping for specific gravity (chapter 2, section 2.4, table 2.4)
   has been verified by the project owner from their copy, and the procedure cites it. That table
   contributes a reference value for quartz and the origin of the typical-range band; it does not
   contribute a benchmark, and no page number appears anywhere in this repository because none has
   been confirmed from the book. Transcribing one worked example with its arithmetic, and recording
   the printed page, is a named, worthwhile next step.
6. **Uncertainty is not propagated.** Balance resolution and temperature reading uncertainty do not
   enter the result, and no sensitivity of `Gs` to `T` is reported.
7. **Salinity is not corrected.** Dissolved salts raise the density of the pore water and bias the
   result low. No correction is implemented, and a saline soil is outside what this procedure can
   compute correctly.
8. **The reporting precision is not derived from a reviewed clause.** 0.01 is a presentation
   policy of this project. Neither D854's reporting clause nor the ASTM practice on significant
   digits and rounding (D6026) has been consulted.

## How to raise this record's status

- To strengthen the evidence without changing state: have a second person confirm the arithmetic
  in SG-B1 to SG-B9 and set `human_confirmation` in the fixture to their name and date; and record
  the printed page of section 2.4 and table 2.4 from the book, which sets `page` on the
  `das-principles-7e-ch2` entry and removes it from `pending_fields`.
- To add real provenance: obtain the published text of the determination methods and record which
  clause each implemented step corresponds to, changing `clause_review` from `not_reviewed` only
  for clauses actually read. Reading the standard may well change the reporting precision and the
  temperature-correction convention; both are version-bumping changes.
- To `HUMAN_REVIEWED`: a named engineer reviews the module, the reference cases and this record,
  then signs this file and a `HumanReview` record is added to the contract.
