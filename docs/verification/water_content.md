# Verification record — `water_content` v1.0.0

**Verification status: `BENCHMARK_VERIFIED`**
**Clause review: `not_reviewed`**
**Human review: NOT PERFORMED**

This record states exactly what has been verified, how, and what has not been verified. It is
deliberately uncomfortable reading where evidence is missing.

## What the procedure computes

```
m_w = m₁ − m₂          mass of water
m_s = m₂ − m_c          mass of dry solids
w   = 100 · m_w / m_s   water content, in percent
```

where `m_c` is the container mass, `m₁` the container plus moist specimen, and `m₂` the container
plus oven-dry specimen. Masses may be supplied in any compatible mass unit and are normalised to
kilograms before subtraction.

## Reference cases

Recorded in `tests/fixtures/benchmarks_water_content.json` and exercised by
`tests/benchmark/test_water_content_benchmarks.py`.

| Case | Recorded masses | Arithmetic | Expected |
| --- | --- | --- | --- |
| WC-B1 | 40.00 / 115.00 / 100.00 g | m_w = 15.00 g, m_s = 60.00 g, w = 100 × 15 / 60 | 25.00 % |
| WC-B2 | 36.00 / 67.20 / 60.00 g | m_w = 7.20 g, m_s = 24.00 g, w = 100 × 7.2 / 24 | 30.00 % |
| WC-B3 | 0.040 / 0.115 / 0.100 kg | same specimen as WC-B1, in kilograms | 25.00 % |
| WC-B4 | 40.00 / 145.00 / 120.00 g | m_w = 25.00 g, m_s = 80.00 g, w = 31.25 % exactly | 31.25 %, reported 31.3 |
| WC-B5 | 50.00 / 130.00 / 110.00 g | m_w = 20.00 g, m_s = 60.00 g, w = 33.33… % | 33.3 % reported |

WC-B4 is the rounding case: the value is exactly 31.25 %, Python's built-in `round()` returns 31.2,
and the reporting rule returns 31.3. The distinction is asserted directly.

### Provenance, stated plainly

These cases were computed by direct arithmetic by the author of the implementation, on 2026-12-16.
The arithmetic is written out above so that any reader can confirm each value in a few seconds.

**The author of an implementation checking their own arithmetic is not independent verification,
and this record does not present it as such.** The provenance field in the fixture file says
`human_confirmation: PENDING`, and a test asserts that it stays that way until a person has actually
confirmed the cases.

## Automated evidence

| Property | Test |
| --- | --- |
| Reproduces the reference cases to 1 × 10⁻¹² relative | `tests/benchmark/` |
| Result is invariant to the unit the specimen is recorded in | `tests/property/test_invariants.py` |
| Result is invariant to a change of scale in all masses | `tests/property/test_invariants.py` |
| Result is never negative for valid input | `tests/property/test_invariants.py` |
| Result is monotonic in the mass of water | `tests/property/test_invariants.py` |
| Zero dry mass is refused, with no result | `tests/unit/test_water_content.py` |
| Negative water mass is refused | `tests/unit/test_water_content.py` |
| The high-water warning is applied to the reported value, not the raw double, so the threshold and the published number agree | `tests/unit/test_water_content.py` |
| A mass beyond the IEEE-754 range is refused, never clamped | `tests/unit/test_water_content.py`, `tests/unit/test_cli.py` |
| Non-finite values never reach the output document, whether they come from the input, the result or the trace | `tests/unit/test_serialization.py`, `tests/unit/test_cli.py` |
| Missing, non-numeric and non-finite values are refused with the field named | `tests/unit/test_water_content.py` |
| Incompatible units are refused; compatible units convert | `tests/unit/test_units.py` |
| Output is byte-identical across 100 runs | `tests/unit/test_water_content.py` |
| Trace is self-consistent and recomputable | `tests/unit/test_water_content.py` |

The recorded test run covers 100 % of statements and branches of the package. The CI
configuration (`pyproject.toml`, `fail_under = 95`) **enforces a floor of 95 %**, so a future
drop below that floor fails the build; the 100 % figure describes the run recorded in this
repository, not a guarantee that CI has executed — the workflow is defined but no run of it is
claimed here.

**A note on the full-precision value.** `water_content_percent` is the value as computed in IEEE
double precision and may display binary representation artefacts: the exact 25 % case reports
`24.999999999999996`. This is arithmetic, not measurement noise, and it is not hidden. The value to
publish is `reported_percent`, rounded half up to one decimal place. A reviewer comparing an output
document against a hand calculation should compare the rounded value.

## What is NOT verified

This is the important section.

1. **The procedural requirements of ASTM D2216 are not implemented and never have been reviewed.**
   Nothing in this release addresses specimen mass, oven temperature or drying duration, cooling and
   desiccation, balance accuracy or readability, repeat determinations, or the standard's reporting
   rules. The standard's designation is cited so that the calculation basis is identifiable, with
   edition status `not_verified` and clause review `not_reviewed`. A reader must not infer that a
   result would be accepted by an accredited laboratory.
2. **No human has reviewed this implementation.** No engineer has examined the code, the reference
   cases or this record.
3. **No comparison against a published worked example has been made.** Das 7th edition, chapter 3 is
   cited as an explanatory cross-reference only; its page numbers are pending and no worked example
   from it has been transcribed. Adding one is a named, worthwhile next step.
4. **Uncertainty is not propagated.** Balance resolution and reading uncertainty do not enter the
   result.
5. **Applicability limits are inherited from the user's judgement.** Soils for which drying alters
   the solid mass — gypsum-bearing, highly organic, high-salinity — require a drying regime the
   software does not choose and cannot check.

## How to raise this record's status

- To `TECHNICALLY_CHECKED`: already satisfied in substance; the state remains `BENCHMARK_VERIFIED`
  because that is the stronger of the two and both are supported.
- To strengthen the evidence without changing state: add a worked example from a cited source with
  its page number, and have a second person confirm the arithmetic.
- To `HUMAN_REVIEWED`: a named engineer reviews the module, the reference cases and this record, then
  signs `docs/verification/water_content.md` and a `HumanReview` record is added to the contract.
