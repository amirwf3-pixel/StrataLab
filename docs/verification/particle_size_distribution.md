# Verification record — sieve-based particle size distribution

**Procedure** `particle_size_distribution` **1.0.0** · **Implemented** 2026-12-16 ·
**Contract status** `BENCHMARK_VERIFIED`, `clause_review: not_reviewed`, no human review.

This record states what was checked, how, and what the checks do **not** establish. It is the
artifact named by the procedure contract's `verification_evidence`, so it must not claim more than
the tests behind it demonstrate.

---

## 1. What was implemented

| Item | Location |
|---|---|
| Procedure module | `src/stratalab/procedures/particle_size_distribution.py` |
| Registry entry | `src/stratalab/procedures/__init__.py` (`_REGISTRY["particle_size_distribution"]`) |
| Length units | `src/stratalab/core/units.py` (`parse_length_unit`, `length_to`, `to_canonical_length`, `is_length_unit`) |
| Normative reference | `src/stratalab/core/references/data/standards.toml` → `astm-d6913-17-2025` |
| Literature reference | `src/stratalab/core/references/data/literature.toml` → `das-principles-7e-ch2-gradation` |
| Unit tests | `tests/unit/test_particle_size_distribution.py` |
| Reference cases | `tests/benchmark/test_particle_size_distribution_benchmarks.py`, `tests/fixtures/benchmarks_particle_size_distribution.json` |
| Property tests | `tests/property/test_particle_size_distribution_invariants.py` |
| Fixtures | `tests/fixtures/psd_*.json` |

The module imports only `stratalab.core.*`; the CLI, the serialiser and the reference registry were
not specialised for it. Water content and specific gravity sources are unchanged, as are their tests
and fixtures.

## 2. The arithmetic it performs

With `M` the recorded initial dry mass, `mᵢ` the mass retained on opening `dᵢ` (descending), `P_pan`
the pan mass, `R = Σmᵢ`, `M_rec = R + P_pan` and `U = M − M_rec`:

```
complete           ⇔ |U| ≤ 1e-12·M           (the residual is floating-point noise, not mass)
retained_i         = 100·mᵢ/M
cumulative_i       = Σ_{j≤i} retained_j
passing_lower_i    = 100 − cumulative_i − 100·U/M
passing_upper_i    = 100 − cumulative_i
classification     = complete | within_declared_criterion (100·U/M ≤ 1.0) | outside_declared_criterion
```

Characteristic sizes are read from a curve of `(opening, percent passing)` pairs in the documented
order: **plateau** (two or more points within `1e-9` of the target → `null`), **exact recorded
point**, then **linear interpolation in `log10(opening)`** against linear percent, and otherwise
`null` — nothing is extrapolated. The upper passing curve reaches a target at a smaller diameter, so
its reading is the **lower** size bound and the lower curve's reading is the **upper** bound.
`Cu = D60/D10` and `Cc = D30²/(D10·D60)` are computed separately on each curve and are `null` when a
size they need is `null`.

Finality is derived, not inferred: five prerequisites (all `false` in V1), plus
`outside_declared_criterion` and `acceptance_criterion_unresolved` where they apply, in a fixed
order. Blockers are empty exactly when finality is granted, and V1 never grants it.

## 3. Reference cases A–E

All five are **constructed specimens**, not measurements: masses chosen so the results can be checked
by hand. `M = 1000 g` throughout; the set of ten openings is the same in A–D.

| Case | `mᵢ` (g) | pan (g) | `U` | `U %` | class | `D10` lo / hi | `D30` lo / hi | `D60` lo / hi |
|---|---|---|---|---|---|---|---|---|
| A | 0/60/130/240/160/130/60/50/40/30 | 100 | 0 | 0.00 | complete | 0.075000 / 0.075000 | 0.665795 / 0.665795 | 2.575637 / 2.575637 |
| B | as A | 95 | 5 | 0.50 | within | 0.075000 / 0.084185 | 0.665795 / 0.683342 | 2.575637 / 2.613446 |
| C | as A | 50 | 50 | 5.00 | outside | 0.075000 / 0.212132 | 0.665795 / 0.863603 | 2.575637 / 2.979700 |
| D | as A | 0 | 100 | 10.00 | outside | 0.075000 / 0.369728 | 0.665795 / 1.120179 | 2.575637 / 3.447152 |
| E | 300/150/100/80/50/40/30/20/8/2 | 100 | 120 | 12.00 | outside | null / 0.075000 | 0.841427 / 3.654059 | 11.969250 / null |

Indicators, per curve:

| Case | `Cu` upper | `Cc` upper | `Cu` lower | `Cc` lower |
|---|---|---|---|---|
| A | 34.341831 | 2.294749 | 34.341831 | 2.294749 |
| B | 34.341831 | 2.294749 | 31.044206 | 2.122411 |
| C | 34.341831 | 2.294749 | 14.046440 | 1.179911 |
| D | 34.341831 | 2.294749 | 9.323490 | 0.984538 |
| E | null | null | null | null |

What the cases are for: A shows a closed balance makes the two bounds coincide without making the
result final; B shows a 0.50 % loss moving `D10` by 12.25 % because the curve is steep there (inside
the criterion, still withheld, and the sensitivity warning fires); C and D show the band widening as
the loss grows (`Cu` falling from 34.34 to 14.05 to 9.32) while the upper curve is unchanged; E shows
the loss changing *which* indices exist, with one undefined end at each end of the size range.

## 4. Checks performed

### 4.1 Arithmetic, independently

- **Hand calculation of E1** (case A), recorded in the benchmark fixture's `arithmetic` field:
  `log10 D60 = log10 4.75 + (60−81)/(57−81)·(log10 2.36 − log10 4.75)` → `2.5756372878` mm; `D30` →
  `0.6657951046` mm; `D10` on the recorded point; `Cu`, `Cc` from those.
- **Bisection cross-check in the test suite** (`TestIndependentArithmetic`): the published `D30` and
  `D60` are reproduced by bisecting the same piecewise log-linear curve built in the test from the
  fixture's raw masses, to `1e-9` relative. The linear-in-diameter alternative is shown to differ by
  more than 3 % on the same interval, which is why the log-linear convention is used.
- **Percentages recomputed in the test** from the fixture's masses and compared with every published
  cumulative, lower and upper value to `1e-12`.
- **Indicators recomputed** from the published sizes, and the rounded figures shown to differ from the
  values used in calculation.

### 4.2 Contract shape

Tests pin: the result carries both bounds and no single `percent_passing`; no key contains `measured`
or `as_fines`; `final` appears in no key outside `engineering_finality`; `AcceptanceCriterion` stores
only the number, so provenance, status and adoption cannot be split from it; every fixture declares
itself constructed and `human_confirmation: "PENDING"`; the 31 diagnostic codes are exactly the
specification's table, with 15 `ERROR` and 16 `WARNING`/`NOTE`.

### 4.3 Properties

Hypothesis runs over arbitrary retained masses and pan masses, with 100–150 examples per property:
the band width equals the unrecovered percentage at every sieve; bounds are ordered and (to
`1e-9`) inside `[0, 100]`; size bounds are ordered where both exist; results are invariant to the
unit of the same dimension and to the order the sieves were written in; finality is withheld for every
valid input and no valid input is rejected; the classification matches the published balance; every
determined size, read back through its curve, returns its target percentage.

### 4.4 Mutation testing

Twelve single-line defects were injected, one at a time, into a copy of the module in a scratch
directory and the focused test set (unit, benchmark and property modules) was run against each; a
mutant counts as killed when any test fails. All twelve were killed. The harness is a throwaway
script, not a repository artifact — the mutant list below is the record, and it can be repeated by
applying the described change to the named expression:

| Mutant | Result |
|---|---|
| upper passing bound published as both bounds | killed |
| unrecovered percentage forced to zero | killed |
| criterion comparison made exclusive (`<` instead of `<=`) | killed |
| size-bound reversal dropped (`d10` published from the wrong curve) | killed |
| complete recovery tolerated at 1.0 % instead of `1e-12` | killed |
| finality granted with every prerequisite false | killed |
| blockers cleared while finality stays withheld | killed |
| exact recorded point preferred over a plateau | killed |
| curve sorted ascending | killed |
| `Cu` inverted (`D10/D60`) | killed |
| sensitivity threshold raised out of reach | killed |
| pan mass dropped from the recovered mass | killed |

### 4.5 Determinism and the command line

Repeated calls and separate processes with `PYTHONHASHSEED=0` and `=1` produce byte-identical
documents. `stratalab calc particle-size-distribution <fixture>` exits `0` with `status: "ok"`, `1`
when the calculation is rejected (over-recovery) with nothing on stdout, and the `--output` file is
byte-identical to stdout. `null` ends survive serialisation as JSON `null`; no `NaN` is emitted.

### 4.6 Regression

Water content and specific gravity modules, their tests and their fixtures were not modified (their
file timestamps precede this phase and no edit touched them). Their full test suites pass unchanged,
including the tests that pin their exact numeric output, and every `wc_*` and `sg_*` fixture still
round-trips through the CLI with its expected exit code. The only shared-file change is the
length-unit helper in `core/units.py`, which adds a dimension rather than altering the mass path.

**A strict before-and-after byte comparison was not possible, and is not claimed.** The working tree
is uncommitted by policy, so there is no stored baseline of the earlier output to diff against; the
evidence is that the code paths were untouched, the pinned-output tests still pass, and the fixtures
still behave as their tests require.

### 4.7 Mapping to the planned fixtures

`PSD-B1`–`PSD-B5` are the benchmark cases above. `PSD-B6` (kilograms) and `PSD-B7` (inch openings)
are the unit-equivalent fixtures, asserted to give the same curve and sizes as the millimetre case.
`PSD-B8` is the plateau fixture, where the target percentage is not unique and both `D10` ends are
`null`. `PSD-B9` asserts the criterion boundary at 1.00 % (within) and just beyond it (outside), with
finality withheld on both. `PSD-B11` is a coarse specimen with a closed balance whose finest passing
value is 55 %, which leaves `D10` undefined and `Cu`/`Cc` `null`. `PSD-B12` is a curve ending above
0.075 mm, which raises `PSD_FINEST_SIEVE_NOT_NO_200`. `PSD-B13` sweeps the whole fixture matrix and
compares each `blockers` list with the ordered rule of the specification.

**`PSD-B10` is different, and this is a limitation rather than a pass.** The non-monotonic curve that
`PSD_CURVE_NOT_MONOTONIC` describes cannot be built from valid input: retained masses are
non-negative, so cumulative retained cannot decrease. The check is therefore defensive. It is tested
in two ways — directly on the pure function, with a decreasing sequence, and through the procedure by
substituting the checker, so that the refusal path (error, no result, no summary step) is exercised.
No input can reach it, which is the point of the invariant.

## 5. Gates (2026-12-16)

| Gate | Command | Result |
|---|---|---|
| Full suite | `pytest` | 670 passed |
| Warnings as errors | `pytest -W error` | 670 passed |
| Coverage | `pytest --cov=stratalab --cov-branch` | 100 %, floor 95 % |
| Lint | `ruff check src tests` | clean |
| Format | `ruff format --check src tests` | clean |
| Types | `mypy src` (strict) | clean, 18 files |
| CLI | `stratalab calc particle-size-distribution …` | exit 0 / 1 as documented |
| Determinism | two processes, different `PYTHONHASHSEED` | byte-identical |
| Entry point | `stratalab procedures`, `… calc particle-size-distribution …` | lists and runs the new procedure |
| Wheel | `python -m build --wheel --outdir …`, `pip wheel . --no-deps` | built, 67 468 bytes; both frontends give the same 27 members with identical payloads, so the archive's sha256 varies only with the zip timestamps |
| Clean install | wheel into a fresh `venv`, `pip check` | no broken requirements; CLI smoke tests pass |

**Packaging, corrected after a follow-up investigation.** An earlier note in this section said a
wheel could not be built because `project.license` was rejected. That diagnosis was wrong, and the
correction matters: `python -m build --wheel` and `pip wheel .` both succeed, using **setuptools
84.2.1** in the isolated build environment that `[build-system] requires = ["setuptools>=77"]`
provides. The failure appears only when the build is run with isolation disabled
(`--no-build-isolation`) inside an environment whose setuptools is older than that declared floor
(the development virtual environment carried 66.1.1, which predates PEP 639 and therefore reads
`license = "Apache-2.0"` with the pre-PEP-639 schema). The metadata is valid PEP 639 and was left
unchanged; the ambient toolchain was below the project's own stated minimum.

The built wheel was inspected (metadata 2.4, `License-Expression: Apache-2.0`, `License-File:
LICENSE`, `Requires-Python: >=3.11`, `Requires-Dist: pint<0.26,>=0.25`, the console script, 18
modules, both reference TOMLs, `py.typed`, and no tests), its `RECORD` hashes were re-verified, and
it was installed into a clean virtual environment, where `--help`, `procedures`, a water-content
calculation, a specific-gravity calculation and the three PSD cases above were re-run. Their output
is byte-identical to the same commands run from the source tree, including the `null` ends and the
rejected exit code of 1.

## 6. What this record does not establish

- **That the procedure agrees with a real sieve analysis.** No measured dataset exists in this
  repository and none was invented. Agreement with hand arithmetic proves the arithmetic.
- **That `ASTM D6913/D6913M-17(2025)` was followed.** No clause was read; `clause_review` is
  `not_reviewed`. Sieve-set selection, specimen mass, sieving duration, agitation, overloading limits,
  balance accuracy, drying, replicates, the standard's own mass-balance rule and its reporting tables
  are neither implemented nor performed.
- **That any recovery criterion is correct or adopted.** The 1.0 % figure is this project's own
  policy, `status: "unresolved"`, adopted by no one, and it can classify a result but confer no
  finality.
- **That any result is final.** Every V1 result is `withheld` with the five prerequisites recorded as
  blockers. Withholding is not a statement that the calculation failed.
- **That `Cu` and `Cc` classify the soil.** They are indicators computed per curve; classification is
  a different procedure and is out of scope.
- **That the reviewer field is populated.** It is `null`: no independent human review has taken place.
