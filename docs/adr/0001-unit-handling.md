# ADR 0001 — Unit handling

- **Status:** accepted
- **Date:** 2026-12-16
- **Deciders:** project owner (decision 2.7 of the V1.0 authorisation), implementation author

## Context

Every physical quantity in StrataLab crosses a unit boundary at least once: laboratory masses are
recorded in grams, calculations are normalised, results are reported in engineering units. Two
failure modes are common in geotechnical spreadsheets and both are silent:

1. **Unit mismatch** — a mass recorded in grams added to one recorded in kilograms, producing a
   plausible but wrong result.
2. **Dimensional confusion** — density (Mg/m³) treated as unit weight (kN/m³), or a length entered
   where a mass was expected.

The project owner's instruction was explicit: *do not build a custom unit framework without
demonstrating that an existing reliable solution is unsuitable.*

## Options considered

| Option | Notes |
| --- | --- |
| **pint** | Mature dimensional-analysis library; ships `py.typed`; pure Python; no mandatory NumPy. |
| **unyt** | NumPy-oriented units library with arrays as its primary use case. |
| **Custom narrow mass-conversion layer** | 50–150 lines, no dependency, but reimplements conversion tables and dimensionality checks that already exist and are maintained elsewhere. |
| **No unit handling (assume one unit)** | Rejected: it is the defect this project exists to avoid. |

## Measurements

Taken on 2026-12-16 in the development sandbox; they are indicative, not a benchmark suite.
Versions: `pint 0.25.3`, `unyt 3.2.0`, Python 3.11.2.

| Criterion | pint | unyt | Custom |
| --- | --- | --- | --- |
| `1000 g → kg` | `1.0`, exact | `1.0` | would need own table |
| Round trip `12.345 g → kg → g` | `12.345`, exact | not tested | would need own table |
| `40 g → kg` equals literal `0.04` | yes | not tested | would need own table |
| Incompatible dimension (`g → m`) | raises `DimensionalityError` | raises | must be implemented |
| Unknown unit (`"zzz"`) | raises `UndefinedUnitError` | raises | must be implemented |
| Ships type information (`py.typed`) | **yes** | **no** | n/a |
| Requires NumPy | **no** | **yes** (observed: NumPy installed as a dependency) | no |
| Import cost | 166 ms | 402 ms | ~0 ms |
| Registry construction | 135–151 ms | n/a | n/a |
| CLI cold start (import + one conversion) | ~345 ms vs ~11 ms bare Python | not measured | ~11 ms |

## Decision

**Use `pint`.** It satisfies the reliability criterion, is the only candidate that ships inline type
information (which `mypy --strict` depends on here), needs no NumPy, and its conversion semantics are
exactly what is required: compatible units convert, incompatible dimensions raise.

`unyt` was rejected on concrete grounds rather than preference: it has no `py.typed`, and it pulls
NumPy into a package whose numerical core is otherwise dependency-free.

A custom layer was rejected because a maintained, tested solution exists. The only advantage offered
was ~330 ms of CLI start-up time, which is not worth owning conversion tables. The registry is built
lazily, so the cost is paid once per process and only when a unit is actually used.

## Consequences

- One runtime dependency (`pint>=0.25,<0.26`). It must be pinned and updated deliberately.
- `stratalab.core.units` is a thin, reviewed wrapper, not a framework. It adds three things pint does
  not: a mass-only allowlist, error types the procedures can catch, and normalisation to a canonical
  unit (the kilogram).
- Unit symbols are case sensitive, as in pint: `g` is the gram, `G` is the gauss. This is documented
  in the README and reported in the error message rather than silently reinterpreted.
- Every mass is converted to kilograms before arithmetic and the conversion appears as an explicit
  trace step, so a reviewer sees which number entered the calculation.
- If pint is ever replaced, the blast radius is confined to `stratalab.core.units` and its tests.
