# StrataLab

**Deterministic, auditable geotechnical laboratory calculations.**

[![CI](https://github.com/amirwf3-pixel/StrataLab/actions/workflows/ci.yml/badge.svg)](https://github.com/amirwf3-pixel/StrataLab/actions/workflows/ci.yml)
[![License: Apache 2.0](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)

> The CI workflow in `.github/workflows/ci.yml` is configured but has not yet run for this
> repository, so the badge shows no status. Every result quoted in these documents was produced by
> running the commands locally; none is presented as having been validated by GitHub Actions.

StrataLab turns raw soil laboratory observations into engineering values by a method that
can be checked: every result is deterministic, every number is accompanied by the trace that
produced it, and every calculation declares the reference it follows and how far that reference
has actually been reviewed.

It is deliberately small. It computes; it does not guess, does not "correct" your data, and
does not involve machine learning in any number it produces.

## Status

StrataLab is at **version 0.1.0**: an early implementation with three procedures — gravimetric
water content, specific gravity of soil solids, and sieve-based particle size distribution. It is
honest about that.

| Procedure | Basis | Verification | Standard clauses |
| --- | --- | --- | --- |
| `water_content` — gravimetric water content | ASTM D2216-19 (method identified) | `BENCHMARK_VERIFIED` | `not_reviewed` |
| `specific_gravity` — specific gravity of soil solids | ASTM D854-23 (method identified) | `BENCHMARK_VERIFIED` | `not_reviewed` |
| `particle_size_distribution` — sieve-based particle size distribution | ASTM D6913/D6913M-17(2025) (method identified) | `BENCHMARK_VERIFIED` | `not_reviewed` |
| hydrometer / sedimentation analysis | — | not included in this release | — |
| Atterberg limits | — | not implemented | — |
| USCS classification | — | not implemented | — |

Sieve analysis is implemented. **Hydrometer (sedimentation) analysis is not**, and neither are
Atterberg limits or USCS classification: nothing in this release classifies a soil.

`BENCHMARK_VERIFIED` means the implementation reproduces independently computed reference cases
whose arithmetic and provenance are recorded in this repository. It does **not** mean a human has
reviewed the code. No procedure in this release is marked `HUMAN_REVIEWED`, and none will be
until a named person has reviewed it and left a record.

Three further statements hold for all three procedures, and none of them follows from a passing
test run:

- **Standard clause review has not been carried out** (`not_reviewed`). A citation identifies the
  method the arithmetic follows; it does not mean the standard's procedural clauses were read or
  implemented.
- **Human engineering review is pending.** No reviewer has examined this implementation, and the
  reviewer field is empty rather than filled in.
- **No experimental validation exists.** No measured laboratory dataset is in this repository; the
  reference cases are hand-computed or constructed, and agreement with them proves the arithmetic,
  not agreement with a laboratory.

### Gradation is reported as a band, not a single curve

A sieve analysis does not measure where the mass that was not recovered would have gone, so the
sieve procedure assigns it to no fraction. Each percentage passing is reported as two bounds —
`percent_passing_lower_bound` (recovered material only) and `percent_passing_upper_bound`
(unrecovered mass counted as passing) — whose difference is exactly the unrecovered percentage at
every opening. There is deliberately no single `percent_passing` field, and no fraction is
renormalised onto the recovered mass.

The characteristic sizes inherit the band: `d10`, `d30` and `d60` each carry a `lower_bound` and an
`upper_bound`, and an end that does not exist is `null` rather than filled by extrapolation. `Cu`
and `Cc` are computed on each bound and are indicators, not interval bounds. When the mass balance
closes, the two bounds coincide and the document says so.

### `status: ok` is not engineering finality

A document's `status` reports whether the calculation succeeded. The sieve procedure additionally
reports `engineering_finality`, and in version 0.1.0 that state is **withheld for every result**,
including a complete mass recovery. The five prerequisites are recorded in the document — standard
and edition verified, procedural clauses reviewed, reporting-precision method verified, independent
calculation validated, engineering review authorised — and each unmet one appears in `blockers`,
alongside a `PSD_FINALITY_WITHHELD` note.

Withholding is not rejection: `status` stays `ok`, and the classification, curve, bounds and
indicators are all reported. A closed balance, or a mass-recovery percentage inside this project's
own 1.0 % policy, cannot grant finality; only recorded verification can.

**Read [`DISCLAIMER.md`](DISCLAIMER.md) before using any output.** StrataLab is a calculation aid.
It is not certified, not accredited, and does not claim conformance with any standard.

## Install

Python 3.11 or newer.

```bash
git clone https://github.com/amirwf3-pixel/StrataLab.git
cd StrataLab
python -m venv .venv && . .venv/bin/activate
pip install -e ".[dev]"
```

## Use

Given a specimen with a container mass of 40.00 g, container plus moist specimen 115.00 g and
container plus oven-dry specimen 100.00 g:

```bash
cat > specimen.json <<'JSON'
{
  "mass_unit": "g",
  "container_mass": 40.0,
  "container_plus_moist_mass": 115.0,
  "container_plus_dry_mass": 100.0,
  "sample_id": "BH-01/S1"
}
JSON

stratalab calc water-content specimen.json
```

The output document contains the value, the rounded reporting value, the full calculation trace,
the assumptions, the limitations, the citations with their verification state, and a generated
conformance statement. It is deterministic: the same input always produces byte-identical output.

```
stratalab procedures            # what is implemented, and how far it has been verified
```

Exit codes: `0` result produced, `1` input understood but rejected (no result is ever written),
`2` unreadable input or unknown command.

### Sieve-based particle size distribution

A sieve analysis is recorded as the dry mass placed on the top sieve, the mass retained on each
sieve, and the mass in the pan. Masses are declared once with `mass_unit`; openings may carry their
own unit with `opening_unit`.

```bash
cat > gradation.json <<'JSON'
{
  "mass_unit": "g",
  "opening_unit": "mm",
  "total_dry_mass": 1000.0,
  "pan_mass": 95.0,
  "sieves": [
    {"sieve": "3/4 in", "opening": 19.0, "retained_mass": 100.0},
    {"sieve": "3/8 in", "opening": 9.5, "retained_mass": 250.0},
    {"sieve": "No. 4", "opening": 4.75, "retained_mass": 300.0},
    {"sieve": "No. 8", "opening": 2.36, "retained_mass": 150.0},
    {"sieve": "No. 200", "opening": 0.075, "retained_mass": 100.0}
  ],
  "sample_id": "BH-01/S1"
}
JSON

stratalab calc particle-size-distribution gradation.json
```

The specimen records 900 g retained on the sieves and 95 g in the pan, so 995 g of the 1000 g is
recovered and 0.50 % is not. The document reports that band rather than hiding it: at the No. 200
sieve the passing percentage is `9.5` to `10.0`, and the characteristic sizes come out as `d10`
`0.075`/`0.089 mm` and `d60` `8.46`/`8.56 mm` (lower bound / upper bound). The mass balance is
classified `within_declared_criterion` against this project's own 1.0 % policy — a policy adopted
by no one — and `engineering_finality.state` is `"withheld"`, as it is for every result in this
release.

### Specific gravity

The pycnometer procedure takes the route used (`method`: `oven_dry` or `moist`), the three masses
and the test temperature in degrees Celsius; `tests/fixtures/sg_*.json` shows both routes, and
`stratalab calc specific-gravity <input.json>` runs it.

### Units

Masses may be recorded in any compatible mass unit — `mg`, `g`, `kg`, `t`, `lb`, `oz` — declared
once per document with `mass_unit`. Grams and kilograms are the same dimension, so they are
converted, never rejected. Every mass is normalised to kilograms before arithmetic, and the
conversion appears as an explicit step in the trace. Incompatible dimensions (`"m"`, `"K"`) are
refused, and unrecognised unit strings are refused rather than guessed.

Unit symbols follow the conventions of the unit library and are case sensitive: `g` is the gram,
`G` is the gauss.

Sieve openings are lengths and take a separate selector: `opening_unit` accepts `mm` (the default
when the field is absent), `um`, `cm`, `m` and `in`. Masses and openings are declared separately, so
one document may record masses in grams and openings in inches; every opening is converted to
millimetres before the curve is built.

## Design principles

1. **One implementation of each formula.** Engineering arithmetic lives in a pure Python core with
   no I/O, no clock, no randomness and no web framework. Nothing else in the project recomputes a
   quantity.
2. **Refuse rather than guess.** Impossible inputs produce an `ERROR` diagnostic and *no result*.
   Unusual but possible inputs produce a `WARNING` and a result. Nothing is silently clamped or
   corrected.
3. **Rounding is presentation.** Values are computed in full double precision and rounded once, at
   the boundary, half up on the decimal representation. Both are published: the full-precision result
   and the rounded `reported_percent`. Because the former is an IEEE double it can carry binary
   representation artefacts — 25 % may appear as `24.999999999999996` — which is a property of
   floating point, not of the measurement. Publish the rounded value.
4. **Traceability is enforced by the test suite.** A procedure cannot be registered without a
   complete contract, and every contract is checked for claim language the project is not entitled
   to use.
5. **Verification state is data.** It is recorded per procedure, rendered into every output, and
   never inferred.

## Repository layout

```
src/stratalab/
├── core/           pure calculation core: units, diagnostics, traces, contracts, references
│   └── references/data/   standards.toml (normative) and literature.toml (academic)
├── procedures/     one module per calculation procedure
├── serialization.py       deterministic JSON
└── cli.py
tests/              unit · property · benchmark · meta
docs/               architecture decisions, specifications, verification records, standards policy
```

`tests/meta/` deserves a note: those tests do not check arithmetic. They check that the project
keeps its own promises — that the core is pure, that no module claims a certification it does not
have, and that every registered procedure is fully described.

## Contributing

See [`CONTRIBUTING.md`](CONTRIBUTING.md). Adding a calculation is a verification exercise with
some code attached, not the other way round.

## Licence

Apache License 2.0 — see [`LICENSE`](LICENSE). Copyright 2026 StrataLab contributors.

You are responsible for your own use of this software. See [`DISCLAIMER.md`](DISCLAIMER.md).
