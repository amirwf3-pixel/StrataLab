# StrataLab

**Deterministic, auditable geotechnical laboratory calculations.**

[![CI](https://github.com/amirwf3-pixel/StrataLab/actions/workflows/ci.yml/badge.svg)](https://github.com/amirwf3-pixel/StrataLab/actions/workflows/ci.yml)
[![License: Apache 2.0](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)
[![Latest release](https://img.shields.io/github/v/release/amirwf3-pixel/StrataLab?include_prereleases&label=release&color=yellow)](https://github.com/amirwf3-pixel/StrataLab/releases/tag/v0.1.0)

A soil laboratory produces masses, sieve retentions and temperatures; engineering needs values
that someone else can check. The arithmetic is the easy part. What is hard is knowing, for any
number in a report, which observations produced it, in which units, by which formula, against
which reference — and how far that reference has actually been verified.

StrataLab is built around that question. Calculations are deterministic: the same input always
produces byte-identical output. Every result document carries the calculation trace (each
intermediate quantity with its expression, value and unit), the echoed input, the declared units,
the assumptions, the limitations, the citations with their review state, and a generated statement
of the calculation basis that explicitly does not establish conformance with any standard. A
reviewer can recompute the result from the document alone.

**Version 0.1.0 implements three procedures**, each available through the same command line and, optionally, through a local web interface:

| Procedure | Identifier | Reference the arithmetic follows |
| --- | --- | --- |
| Gravimetric water content | `water_content` | ASTM D2216-19 (method identified) |
| Specific gravity of soil solids | `specific_gravity` | ASTM D854-23 (method identified) |
| Sieve-based particle size distribution | `particle_size_distribution` | ASTM D6913/D6913M-17(2025) (method identified) |

What it deliberately does **not** do matters as much as what it does. Hydrometer (sedimentation)
analysis, Atterberg limits and USCS classification are not implemented, so nothing here classifies a
soil. No standard was read clause by clause, so no procedural requirement of one is implemented. No
independent human review has been carried out, and no measured laboratory dataset is included. These
are properties of the release, not disclaimers bolted onto it — they are recorded per procedure and
rendered into every output. See [Status](#status) and [`DISCLAIMER.md`](DISCLAIMER.md).

## Status

StrataLab is at **version 0.1.0**, published as a pre-release:
[`v0.1.0`](https://github.com/amirwf3-pixel/StrataLab/releases/tag/v0.1.0).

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
reviewed the code. No procedure in this release is marked `HUMAN_REVIEWED`, and none will be until a
named person has reviewed it and left a record.

Three further statements hold for all three procedures, and none of them follows from a passing test
run:

- **Standard clause review has not been carried out** (`not_reviewed`). A citation identifies the
  method the arithmetic follows; it does not mean the standard's procedural clauses were read or
  implemented.
- **Human engineering review is pending.** No reviewer has examined this implementation, and the
  reviewer field is empty rather than filled in.
- **No experimental validation exists.** No measured laboratory dataset is in this repository; the
  reference cases are hand-computed or constructed, and agreement with them proves the arithmetic,
  not agreement with a laboratory.

### Continuous integration

The workflow in [`.github/workflows/ci.yml`](.github/workflows/ci.yml) examines every push. It
passed on all three supported interpreters for the published release commit:

**CI passed on Python 3.11, 3.12 and 3.13 for commit `073d2aa`.**

Each job runs `ruff check`, `ruff format --check`, `mypy`, the full test suite with a coverage
floor, a smoke test of the installed command line, and an isolated wheel build that asserts the
packaged data files are present. The badge at the top of this page reports the current state of
that workflow on `main`; a green badge is evidence about the test suite, not about any
individual engineering result.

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

## Install

Python 3.11 or newer, from source:

```bash
git clone https://github.com/amirwf3-pixel/StrataLab.git
cd StrataLab
python -m venv .venv
. .venv/bin/activate
pip install -e ".[dev]"
```

The `dev` extra installs the same tools the automated checks use: `pytest`, `pytest-cov`, `ruff`,
`mypy`, `hypothesis` and the web framework the optional interface is built on. To install the
calculation engine and the command line without the interface, install the package without extras;
to add only the interface, use `pip install -e ".[web]"`.

## Use

Every procedure takes a JSON input document and writes one JSON output document to standard output,
or to a file with `--output`. List what is registered, and how far each procedure has been verified:

```bash
stratalab procedures
```

The listing shows each identifier, its version, its verification state and its clause-review state.
Exit codes are `0` when a result is produced, `1` when the input is understood but rejected (no
result is ever written), and `2` for unreadable input or an unknown command.

### Water content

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

This specimen computes **25.0 %** water content (the rounded reporting value; the full-precision
result is `24.999999999999996`). The output contains the value, the rounded reporting value, the
full calculation trace, the assumptions, the limitations, the citations with their verification
state, and the generated statement of calculation basis. It is deterministic: the same input
always produces byte-identical output.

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
recovered and 0.50 % is not. The document reports that band rather than hiding it: the engine
reports, for the input above, a No. 200 passing percentage of `9.5` to `10.0`, and characteristic
sizes of `d10` `0.075`/`0.089 mm` and `d60` `8.46`/`8.56 mm` (lower bound / upper bound, each
rounded to the document's reporting precision). Those are the values the command above prints; the
same input reproduces them byte for byte. The mass balance is classified `within_declared_criterion`
against this project's own 1.0 % policy — a policy adopted by no one — and
`engineering_finality.state` is `"withheld"`, as it is for every result in this release.

### Specific gravity

The pycnometer procedure takes the route used (`method`: `oven_dry` or `moist`), the three masses
and the test temperature in degrees Celsius. `tests/fixtures/sg_oven_dry_g.json` and
`tests/fixtures/sg_moist_g.json` show both routes:

```bash
stratalab calc specific-gravity tests/fixtures/sg_oven_dry_g.json --output specific-gravity.json
```

The density of water is computed over 0–40 °C rather than assumed to be 1000 kg/m³, a recorded
temperature outside that interval is refused rather than extrapolated, and the result records the
uncorrected value, the correction factor and both water densities so that the correction can be
recomputed from the document alone.

### Units

Masses may be recorded in any compatible mass unit — `mg`, `g`, `kg`, `t`, `lb`, `oz` — declared
once per document with `mass_unit`. Grams and kilograms are the same dimension, so they are
converted, never rejected. Every mass is normalised to kilograms before arithmetic, and the
conversion appears as an explicit step in the trace. Incompatible dimensions (`"m"`, `"K"`) are
refused, and unrecognised unit strings are refused rather than guessed.

Unit symbols follow the conventions of the unit library and are case sensitive: `g` is the gram, `G`
is the gauss.

Sieve openings are lengths and take a separate selector: `opening_unit` accepts `mm` (the default
when the field is absent), `um`, `cm`, `m` and `in`. Masses and openings are declared separately, so
one document may record masses in grams and openings in inches; every opening is converted to
millimetres before the curve is built.

## Graphical interface

An optional local web interface is included. It is a presentation layer over the same engine: it
collects the inputs of one procedure, builds the input document the command line accepts, calls the
same registered procedure, and displays the output document that `stratalab calc` would write. It
performs no engineering arithmetic of its own.

```bash
pip install -e ".[web]"
stratalab-web
```

`python -m stratalab.web` is the same launcher, for an environment where the console script is not
on the path.

The interface then serves <http://127.0.0.1:8000>. `stratalab-web --port 8010` changes the port and
`stratalab-web --host 127.0.0.1` makes the bind address explicit; both default to the loopback
interface, so nothing is exposed to the network unless you ask for it. `stratalab-web --help` lists
the options. The server is the development server shipped with the web framework: it is intended for
one local operator, with no accounts, no database, no history between requests and no telemetry.

The same application can be served to the public behind a WSGI server; the repository carries the
entry point (`wsgi.py`), the server configuration (`gunicorn.conf.py`), a `Dockerfile` and the
deployment notes in [`docs/operations/deployment.md`](docs/operations/deployment.md). **The functional Flask application is not publicly deployed.** A separate, static portfolio showcase is published at [amirwf3-pixel.github.io/StrataLab](https://amirwf3-pixel.github.io/StrataLab/) through GitHub Pages. That showcase is presentation-only HTML/CSS: it does not execute calculations, accept laboratory inputs, or replace the local Flask application described above.

There is one page per procedure:

| Page | Procedure | What it shows |
| --- | --- | --- |
| `/water-content` | `water_content` | reported water content, the masses it rests on, the seven trace steps |
| `/specific-gravity` | `specific_gravity` | specific gravity at the test temperature, corrected to 20 °C, the correction factor and both water densities |
| `/particle-size-distribution` | `particle_size_distribution` | the two passing bounds, the mass balance, characteristic sizes, coefficient indicators, and the withheld finality state |

Every result page carries the same six sections: the result values, the diagnostics with their
severity and code, the calculation trace, the calculation basis with its assumptions and
limitations, the references with their provenance, and the verification statement recorded with the
output. The complete output document is shown and can be downloaded; the downloaded file is
byte-identical to the one the command line writes for the same input, because both come from the
same serialiser.

Two properties of the engine are preserved rather than smoothed over:

- **A gradation is drawn as a band.** The page plots the reported lower and upper passing bounds on a
  logarithmic opening axis and shades the region between them. The band's width at every opening is
  exactly the unrecovered percentage the engine reports. No single curve is interpolated, because the
  engine does not produce one.
- **Withheld finality stays withheld.** Where the engine reports `engineering_finality.state` as
  `withheld`, the page repeats that state, lists the unmet prerequisites and the blockers, and adds
  no interpretation of its own.

The interface is independent of the calculation core: `src/stratalab/web/` imports only the procedure
registry, the serialiser and its own modules, and `tests/web/test_web_layering.py` enforces that.
Removing the package, or never installing the `web` extra, leaves the engine and the command line
untouched.

## Design principles

1. **One implementation of each formula.** Engineering arithmetic lives in a pure Python core with
   no I/O, no clock, no randomness and no web framework. Nothing else in the project recomputes a
   quantity — the optional interface in `src/stratalab/web/` is a presentation layer that calls that
   core and formats what it returns.
2. **Refuse rather than guess.** Impossible inputs produce an `ERROR` diagnostic and *no result*.
   Unusual but possible inputs produce a `WARNING` and a result. Nothing is silently clamped or
   corrected.
3. **Rounding is presentation.** Values are computed in full double precision and rounded once, at
   the boundary, half up on the decimal representation. Both are published: the full-precision
   result and the rounded `reported_percent`. Because the former is an IEEE double it can carry
   binary representation artefacts — 25 % may appear as `24.999999999999996` — which is a property
   of floating point, not of the measurement. Publish the rounded value.
4. **Traceability is enforced by the test suite.** A procedure cannot be registered without a
   complete contract, and every contract is checked for claim language the project is not entitled
   to use.
5. **Verification state is data.** It is recorded per procedure, rendered into every output, and
   never inferred.

## Repository layout

```text
.
├── src/stratalab/
│   ├── core/                  units, rounding, diagnostics, traces, contracts, references
│   │   └── references/data/   standards.toml (normative), literature.toml (academic)
│   ├── procedures/            one module per calculation procedure
│   ├── serialization.py       deterministic JSON input and output
│   ├── cli.py                 the `stratalab` command
│   ├── web/                   optional local interface: forms, pages, passing-band plot
│   │   ├── engine.py          the only bridge to the registry and the serialiser
│   │   ├── forms.py           form fields to input documents
│   │   ├── chart.py           the two passing bounds, as geometry and SVG
│   │   └── templates/ static/ server-rendered pages, stylesheet, progressive-enhancement script
│   ├── py.typed               PEP 561 marker
│   └── __init__.py            package version
├── tests/
│   ├── unit/                  module behaviour and the command line
│   ├── property/              invariants: scale, units, ordering, band width
│   ├── benchmark/             independently computed reference cases
│   ├── meta/                  the project's own rules, checked against itself
│   ├── web/                   the interface, end to end through the real engine
│   └── fixtures/              input documents and benchmark definitions
├── docs/
│   ├── adr/                   architecture decision records
│   ├── specifications/        the particle size distribution specification
│   ├── verification/          one verification record per procedure
│   └── standards/             standards policy and decisions
├── .github/workflows/ci.yml   the automated checks
├── pyproject.toml             packaging, dependencies and tool configuration
├── CHANGELOG.md               what each release contains
├── DISCLAIMER.md              the terms that apply to every output
├── CONTRIBUTING.md            how to add a procedure
└── LICENSE                    Apache License 2.0
```

`tests/meta/` deserves a note: those tests do not check arithmetic. They check that the project
keeps its own promises — that the core is pure, that no module claims a status it is not entitled
to, and that every registered procedure is fully described.

## Contributing

See [`CONTRIBUTING.md`](CONTRIBUTING.md). Adding a calculation is a verification exercise with some
code attached, not the other way round.

## Licence

Apache License 2.0 — see [`LICENSE`](LICENSE). Copyright 2026 StrataLab contributors.

You are responsible for your own use of this software. See [`DISCLAIMER.md`](DISCLAIMER.md).
