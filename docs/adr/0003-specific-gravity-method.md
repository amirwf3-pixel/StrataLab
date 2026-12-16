# ADR 0003 — Specific gravity of soil solids: route, mass balance and temperature correction

- **Status:** accepted (2026-12-16)
- **Applies to:** `specific_gravity` v1.0.0
- **Supersedes:** nothing

Written before the procedure was implemented, so that the scientific choices are recorded
independently of the code that carries them out. Every numeric statement below was checked by
running the arithmetic; the checks and their outcomes are recorded in
`docs/verification/specific_gravity.md`.

## Context

Specific gravity of the solid particles, `Gs`, is the first procedure after water content. It
needs a model that is defensible on its own terms, an explicit statement of which of the
pycnometer routes are supported, a deterministic relation for the density of water, and honesty
about what has not been read.

Three references are relevant and only one of them is in this repository:

- **ASTM D854**, the standard test methods for specific gravity of soil solids by water
  pycnometer. Two routes are described there: a moist-specimen route and an oven-dry route. The
  published text is **not available to the implementation**. No clause of it has been read, and
  the clause review status recorded for it is `not_reviewed`.
- **Das, *Principles of Geotechnical Engineering*, 7th edition.** The literature registry holds
  the mapping for this procedure, verified by the project owner on 2026-12-16 from the extracted
  text of their local copy of the book: chapter 2, *Origin of Soil and Grain Size*;
  section 2.4, *Specific Gravity (Gs)*; table 2.4, *Specific Gravity of Common Minerals*, which
  lists quartz at `Gs = 2.65`. The printed page number is **not** recorded, because it has not been
  confirmed directly from the book. The book is not accessible to the implementation, which cites
  the mapping without having opened it. The chapter-3 entry, which covers weight–volume
  relationships, stays in the registry for the water-content procedure and is not cited here.
- **The density of water as a function of temperature.** Needed because `Gs` is defined against
  the density of water, and because a pycnometer determination is temperature dependent.

An earlier revision of this record stated that `§2.4` of the textbook could not be verified, and
cited the chapter-3 weight–volume entry instead. **That was wrong.** The owner's copy confirms
chapter 2, section 2.4 and table 2.4, the procedure now cites that mapping, and the chapter-3 entry
is no longer associated with specific gravity. What remains unverified is narrower and is stated as
such: the printed page number, deliberately absent rather than guessed, and the bibliographic
fields (year, publisher, ISBN, page) that the registry still reports as pending.

## Decisions

### D3.1 — Both pycnometer routes are supported, and the route is an explicit input

The input document carries a required `method` field with two accepted values:

| `method` | Masses recorded | Where the dry mass comes from |
| --- | --- | --- |
| `oven_dry` | `dry_soil_mass`, `pycnometer_water_mass`, `pycnometer_soil_water_mass` | recorded directly |
| `moist` | `moist_soil_mass`, `water_content_percent`, `pycnometer_water_mass`, `pycnometer_soil_water_mass` | `m_s = m_moist / (1 + w/100)` |

**Why both.** The calculation performed by the two routes is *identical*; they differ only in how
the mass of solids is obtained, and each route's dry mass is available in closed form. Supporting
one route and refusing the other would withhold a calculation that is fully determined by the
inputs, and would force a user holding a moist specimen to dry it — a procedural step this
project does not implement, simulate or check. The route that was used is recorded in the result
and in the trace, so an auditor can always see which one produced the reported number.

**What "supported" means here, precisely.** StrataLab implements a *calculation*, not a test
method. Neither route's procedural requirements are implemented: removing entrained air (boiling
or vacuum), equilibration to the recorded temperature, filling the pycnometer to the mark,
balance accuracy, replicate determinations, or acceptance criteria. A document that names a route
records how the masses were obtained; it does not establish that the determination was carried
out as the standard directs.

**Why no third route.** The standard's other documented variations (for example determinations
made on a specimen that has been dried in a way that alters the solids, or corrections for
solubility) are not implemented. An input that names them is refused with a message naming the
two routes that do exist, rather than being silently mapped onto one of them.

### D3.2 — The mass balance is the model

With the pycnometer filled to the same mark in both weighings, the volume of the solid particles
is the volume of water they displace:

```
V_s * rho_w(T) = m_s + m_pw - m_psw
```

hence

```
Gs(T) = m_s / (m_s + m_pw - m_psw)
```

where `m_s` is the mass of dry soil solids, `m_pw` the mass of the pycnometer filled with water at
`T`, `m_psw` the mass of the pycnometer with the soil and water at `T`, and `rho_w(T)` the density
of water at `T`.

This is a **derived relationship**, not a quoted clause: it follows in three lines from the
definition `Gs = rho_s / rho_w` and the conservation of volume, and does not depend on reading the
standard.

**The soil's own water cancels.** For the moist route the pycnometer-plus-soil-plus-water mass is
unaffected by the specimen's water content, because the specimen's water displaces an equal mass
of the water that would otherwise have filled the pycnometer:

```
m_psw = M_pyc + m_s + m_w + m_add,   m_w + m_add = (V_pyc - V_s) * rho_w
      = m_s + m_pw - V_s * rho_w
```

This is why the two routes share one equation, and it is verified directly: the benchmark cases
record the *same* `m_psw` for a dry specimen and for the same specimen moistened to 25 %, and
require both routes to return the same specific gravity.

**Denominator policy.** `m_s + m_pw - m_psw` is a mass of water, so it must be strictly positive.
It is refused when it is zero or negative (physically impossible: the soil cannot displace a
negative or zero mass of water) and when it is not finite (the sum of the recorded masses
overflowed). It is *not* refused for being small; a small displaced mass is a low-precision
determination, not an invalid one, and the resulting value is reported with the warning that
applies to values outside the usual range.

### D3.3 — A computed water density, not `1000 kg/m³`

`Gs` is a ratio of densities, so the density of water at the recorded temperature is part of the
calculation, not a decoration. The procedure uses the internationally recommended table of Tanaka
et al. (2001), whose published closed form over 0–40 °C is

```
rho_w(t) = a5 * (1 - (t + a1)^2 * (t + a2) / (a3 * (t + a4)))
a1 = -3.983035, a2 = 301.797, a3 = 522528.9, a4 = 69.34881, a5 = 999.974950
```

with `t` in °C and `rho_w` in kg/m³. It gives 998.207 kg/m³ at 20 °C and 999.975 kg/m³ at 4 °C,
which are the accepted values, and it is smooth and differentiable, so the correction factor below
cannot jump.

**Why a formula rather than a lookup table.** A table would need interpolation rules and a
tolerance for where the recorded temperature falls; a closed form is exactly reproducible from the
recorded temperature, which is what the trace has to be able to show.

**Why not 1000 kg/m³.** Using 1000 kg/m³ introduces an error of about 0.18 % in `Gs` — larger
than the reporting precision — and would make the temperature correction meaningless, since a
constant cannot correct anything.

**Range.** The relation is used over 0–40 °C and nowhere else. A temperature outside that interval
is **refused**, not extrapolated: the polynomial is well behaved outside its fitted range, which is
precisely the danger, since it would return plausible numbers with no experimental support.

**Not verified against the source.** The paper was not read by the implementation. The relation
was validated instead against an independent published fit (Kell, 1975) at eight temperatures
between 0 °C and 40 °C, agreeing to better than 3.4 × 10⁻⁶ relative, and against the accepted
density of water at 4 °C and 20 °C. That is recorded as `not_reviewed` provenance, not as a
verified citation.

### D3.4 — The correction is `Gs(20) = K * Gs(T)` with `K = rho_w(T) / rho_w(20)`

`K > 1` below 20 °C and `K < 1` above it. The direction is derived, not assumed: the mass balance
fixes the volume of the solids and their mass, hence `rho_s`, independently of temperature;

```
Gs(20) = rho_s / rho_w(20) = m_s * rho_w(T) / (d * rho_w(20)) = Gs(T) * rho_w(T) / rho_w(20)
```

with `d` the displaced water mass measured at `T`. A determination made in cold water
under-reports `Gs`, because cold water is denser and a smaller mass of it fills the same volume;
the correction multiplies that smaller value up. Inverting `K` would double the error instead of
removing it, so the direction is asserted by a test at both sides of 20 °C.

Both `Gs(T)` and `Gs(20 °C)` are reported, with `K` and both densities, so the corrected value can
be recomputed from the trace without redoing the mass balance.

### D3.5 — Rounding: two decimal places, as a presentation policy

`Gs` is reported to the nearest 0.01. This is a **presentation policy of this project**, chosen
because 0.01 is the precision at which specific gravity is conventionally tabulated and discussed
in geotechnical practice. It is **not** derived from a reviewed clause of D854, nor from the ASTM
practice on significant digits and rounding (D6026), whose text has not been consulted; no
significant-digit rule is claimed. The unrounded values remain in the result and in the trace, so
nothing is lost by the rounding.

Water content's one-decimal default is **not** reused. A water content is a percentage with a
natural precision of 0.1 %; a specific gravity is a ratio quoted to 0.01. Copying the neighbouring
procedure's constant would have been a presentation decision made by proximity rather than by
evidence.

### D3.6 — The typical range is a warning, never a limit

Table 2.4 of the cited textbook lists the specific gravity of common minerals. Quartz, the most
abundant of them in soils, is 2.65; most of the listed values fall approximately between 2.60 and
2.90, and individual minerals fall outside that interval. That table is the origin of the band used
here — it is a *reference interval for a flag*, not a property of the quantity and not an
acceptance window.

A reported value outside the band is a `WARNING`: unusual but possible, never refused, never
altered, never withheld. Iron-rich minerals, heavy minerals, organic soils and any mineral whose
specific gravity lies above or below the bulk of the table legitimately fall outside it, and a
determination is often *supposed* to surprise the analyst. Nothing in the procedure treats 2.60 or
2.90 as a limit, and no diagnostic severity, result or exit code depends on the band other than the
warning itself. The warning is attached to the reported value, so the flag and the published number
cannot disagree.

## Consequences

- An input document must name its route and the temperature at which the masses were recorded.
  Both are required, because a specific gravity without them is not a defined quantity.
- Temperature outside 0–40 °C is refused. A user working outside that interval gets an `ERROR`
  naming the supported interval, not a number.
- Fields belonging to the other route are tolerated but flagged, so a template carried over from
  the other route cannot silently mislead: an `oven_dry` document containing a moist mass is
  accepted, with a warning that the field was not used.
- Publishing the standard's own correction table, or adding a second water-density relation, is a
  version bump of the procedure, because the reported number would change.
- The contract's clause review status stays `not_reviewed` until a named person reads the standard
  and records what was read. Nothing in this ADR shortens that path.

## Not established by this ADR

- That the implemented calculation is what D854-23 prescribes, in whole or in part.
- The exact title, edition status or clause numbering of D854-23; all remain `not_verified` /
  `not_reviewed` in the standards registry.
- The printed page number of the textbook section and table cited: the owner's copy was consulted
  for the chapter, section and table mapping, not for a page reference, and the implementation has
  not opened the book.
- That the reference cases reproduce any value in table 2.4 to more than the stated tolerance. The
  table corroborates the order of magnitude for a well-known mineral; it is not the source of the
  benchmark arithmetic.
- That the Tanaka relation is correctly transcribed from its source; only that it reproduces
  independent published values.
- Any statement about the accuracy of a real laboratory determination.
