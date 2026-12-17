# Public claims register — draft

**Status:** DRAFT — UNREVIEWED, UNAPPROVED. Preparation material for Phase 0, not Phase 0 completion.
**Class of document:** register of permitted and prohibited public wording (roadmap §11 Phase 0; §13.2 D-4).
**Prepared:** 2026-12-17 against `main` at `12b252f9661eb81fcf3f64931bd946003dd25506`.
**Owner:** unresolved — no owner for D-4 is established by repository evidence.
**Reviewer:** unresolved. Required review method: **M6** — review by a named person, line by line.
**Authority:** none. This document does not approve any wording, does not authorise publication of any
page, and does not supersede `DISCLAIMER.md`, the roadmap, or any ADR.

---

## 1. What this register is, and what it is not

It is an inventory of the public-facing sentences **on the surfaces this register covers** — the
README, the seven web templates including the shared footer, `DISCLAIMER.md`, and the claims that the
roadmap's proposed public pages would need — together with the evidence each sentence rests on, the
wording that may be republished on a public product surface, and the wording that may never be used.

Coverage is bounded, not exhaustive: this is not a sentence-by-sentence inventory of the repository.
§4 states which documents are in scope and which are excluded, and why. A sentence outside that
scope is not thereby safe to publish — the prohibitions in §9 apply to the product as a whole, and a
surface that is out of scope still needs its own review before it goes public.

It is **not**:

- an approval. Nothing here is approved, and no row is marked approved;
- legal text. No terms, privacy notice, imprint or disclaimer is drafted here, and nothing here is
  offered as legally sufficient;
- a licence to publish. Phase 0 also requires a README rewrite, a footer rewrite, the approved legal and
  about content, and a reviewed route contract; Phase 1 then renders that content on four pages. All of
  it remains **blocked** (see §5 of [`phase0_decision_record.md`](phase0_decision_record.md)). Legal and
  about content is approved, if ever, through
  [`legal-content-approval.md`](legal-content-approval.md), which is a pending template with no approval
  in it — and approval of wording is not approval of a page, which this register does not grant;
- evidence in itself. Every row cites evidence that exists in the repository at the commit named
  above, or states that the evidence does not exist.

## 2. Classification vocabulary

| Code | Class | Definition used here |
| --- | --- | --- |
| `[V]` | Verified repository fact | True of the repository at the named commit, as read from source, registry, tests or documents. Not a browser measurement, not a deployment result, not a test executed for this register. |
| `[E]` | Externally supported fact | Restates a named external source (roadmap §14.1). Used only where the repository itself is not the authority. |
| `[U]` | Unresolved | Believed or plausible but not established by evidence in the repository. May not be published on a public surface while it is `[U]`. |
| `[X]` | Prohibited | May never be published in any wording, by this project, on any surface — because the repository's own rules forbid it, or because it is false given what the repository establishes. |

The roadmap's fourth class, `[R]` (product recommendation), is deliberately absent: a recommendation
is not a claim about the world and is therefore out of scope for a claims register.

## 3. Standing rules applied to every row

1. **Prohibited vocabulary.** The stems `complian`, `certif`, `accredit` and `approv` are the project's
   own banned vocabulary (`src/stratalab/core/conformance.py:23`), enforced for Python string
   literals and registry data by `tests/meta/test_meta.py:58-79`. No public sentence may use them.
   This register names them only in order to prohibit them.
2. **No standard relationship.** A designation identifies the method the arithmetic follows. It never
   implies conformance, endorsement, adoption, or that the clauses were read
   (`DISCLAIMER.md`; `docs/standards/decisions.md` standing rule 3).
3. **Verification vocabulary is closed.** Public text may use only the four states of ADR
   [`0002`](../adr/0002-verification-states.md), and only with the meaning recorded there. The current
   values are `BENCHMARK_VERIFIED` with `clause_review: not_reviewed` for all three procedures, and
   `HUMAN_REVIEWED` appears nowhere.
4. **Finality stays withheld.** Every particle-size result carries
   `engineering_finality.state: "withheld"`; the 1.0 % mass-recovery figure is the project's own policy
   with `provenance: "project_policy"`, `status: "unresolved"`, `adopted_by: null`
   (`docs/standards/decisions.md` D7).
5. **Nothing is claimed as executed unless it was.** Source inspection is not rendered behaviour, and a
   passing test is not an engineering result (roadmap §2.3).
6. **Every claim needs a surface.** A claim is registered because it appears somewhere, or because a
   future surface is expected to need it. Speculative marketing copy is not registered.

## 4. Claim identifiers

| Prefix | Source surface | Count |
| --- | --- | --- |
| `CR-R-` | `README.md` (current, public on GitHub) | 16 |
| `CR-W-` | Web interface templates and static assets (currently local-only) | 12 |
| `CR-D-` | `DISCLAIMER.md` (linked from README today; the pages it will be linked from are implemented in Phase 1 and later, after Phase 0 approves the text and records its intended placement) | 5 |
| `CR-P-` | Proposed future public claims — none currently publishable | 8 |
| `CR-X-` | Prohibited claims, with the permitted substitute | 10 |

Coverage limits, stated plainly: the register covers the README, the seven web templates, the footer,
the disclaimer and the roadmap's proposed public pages. It does **not** cover `CHANGELOG.md`,
`CONTRIBUTING.md`, the ADRs or the verification records as *public product* surfaces — those are
repository documents, and Phase 0 does not publish most of them as marketing surfaces. Their sentences
are nonetheless evidence for the rows below.

---

## 5. Claims in `README.md`

### CR-R-01 — Determinism tagline

- **Wording (exact):** "**Deterministic, auditable geotechnical laboratory calculations.**"
- **Surface:** README line 3; proposed for `/about` and the `/` hero.
- **Evidence:** canonical serialisation settings in `src/stratalab/serialization.py:89-108`
  (`sort_keys`, `indent=2`, `ensure_ascii=False`, `allow_nan=False`, trailing newline); the determinism
  scan at `tests/meta/test_meta.py:82-95` (no clock, no randomness in `src/`); ADR 0002 for the
  audit trail.
- **Classification:** `[V]`.
- **Permitted:** as written. "Auditable" is permitted only because every result carries its trace
  (§4 invariant); do not strengthen it to "audited".
- **Must not be used:** "laboratory-accredited", "laboratory-grade", "audited".
- **Evidence still required:** none.
- **Review:** draft; reviewer D-4 owner (unresolved).

### CR-R-02 — Determinism and recomputability

- **Wording (exact):** "Calculations are deterministic: the same input always produces byte-identical
  output." … "A reviewer can recompute the result from the document alone."
- **Surface:** README introduction.
- **Evidence:** `serialization.py:89-108`; `tests/web/test_web_pages.py:234`
  (`test_download_is_byte_identical_to_the_command_line`); the trace and echoed input are contract
  fields (`src/stratalab/core/contract.py:86-104`).
- **Classification:** `[V]`.
- **Permitted:** as written, for the CLI. On a public web surface, restrict to "the same input document
  produces the same output document".
- **Must not be used:** "byte-identical results across versions", "guaranteed reproducible on any
  machine".
- **Evidence still required:** none for CLI determinism. Cross-version byte identity is not claimed
  and would need a version-compatibility statement first.
- **Review:** draft; reviewer D-4 owner (unresolved).

### CR-R-03 — Three procedures in version 0.1.0

- **Wording (exact):** "**Version 0.1.0 implements three procedures**, all through one command line"
  with the table of `water_content` / `specific_gravity` / `particle_size_distribution` and the
  references "ASTM D2216-19 (method identified)", "ASTM D854-23 (method identified)",
  "ASTM D6913/D6913M-17(2025) (method identified)".
- **Surface:** README; proposed for `/procedures` and `/`.
- **Evidence:** `src/stratalab/procedures/__init__.py` registry; `pyproject.toml:7` (`version =
  "0.1.0"`); designations and edition status in
  `src/stratalab/core/references/data/standards.toml`.
- **Classification:** `[V]`.
- **Permitted:** as written, provided the parenthetical "(method identified)" is retained wherever a
  designation appears in public text.
- **Must not be used:** "implements ASTM D2216", "per ASTM", "ASTM-compliant", "to standard".
- **Evidence still required:** none for the count. Edition currency is separate — see CR-P-08.
- **Review:** draft; reviewer D-4 owner (unresolved).

### CR-R-04 — What is not implemented

- **Wording (exact):** "Hydrometer (sedimentation) analysis, Atterberg limits and USCS classification
  are not implemented, so nothing here classifies a soil." … "Sieve analysis is implemented.
  **Hydrometer (sedimentation) analysis is not**, and neither are Atterberg limits or USCS
  classification: nothing in this release classifies a soil."
- **Surface:** README (twice); also `index.html` scope list.
- **Evidence:** registry contains exactly three procedures; `docs/standards/decisions.md` D6 (D7928,
  D2487 out of scope); `docs/standards/decisions.md` D2 (Atterberg not implemented).
- **Classification:** `[V]`.
- **Permitted:** as written. On a public page the sentence must remain adjacent to the procedure
  list, not in a footnote.
- **Must not be used:** any implication that sub-sieve analysis, classification, correlation or design
  checks are available, planned for a named release, or available "on request".
- **Evidence still required:** none.
- **Review:** draft; reviewer D-4 owner (unresolved).

### CR-R-05 — Release status

- **Wording (exact):** "StrataLab is at **version 0.1.0**, published as a pre-release".
- **Surface:** README "Status".
- **Evidence:** tag `v0.1.0` (annotated, `035e9737…` → peeled `073d2aa9…`); the GitHub release is
  flagged pre-release.
- **Classification:** `[V]` at the named commit. It is **time-bound**: it becomes false when a later
  release is published.
- **Permitted:** as written, with the pre-release qualifier never dropped.
- **Must not be used:** "stable", "production release", "v1", "1.0".
- **Evidence still required:** re-verification at every release; the public product must not restate
  a version number that the release page contradicts.
- **Review:** draft; reviewer D-4 owner (unresolved).

### CR-R-06 — Verification state of the three procedures

- **Wording (exact):** the status table rows "`BENCHMARK_VERIFIED`" and "`not_reviewed`" for each
  procedure, plus "`BENCHMARK_VERIFIED` means the implementation reproduces independently computed
  reference cases whose arithmetic and provenance are recorded in this repository. It does **not** mean
  a human has reviewed the code."
- **Surface:** README "Status"; `index.html` cards (rendered from the contract).
- **Evidence:** contracts in `src/stratalab/procedures/`; ADR 0002 (state definitions); benchmarks in
  `tests/fixtures/benchmarks_*.json`; verification records in `docs/verification/`.
- **Classification:** `[V]`.
- **Permitted:** exactly the four state names with the ADR 0002 meanings, and the negative clause
  ("does not mean a human has reviewed it") wherever the positive statement appears.
- **Must not be used:** "verified", "independently verified", "validated", "checked by an engineer",
  "reviewed" — including in marketing summaries, badges or metadata descriptions.
- **Evidence still required:** none; the state is data, rendered from the contract.
- **Review:** draft; reviewer D-4 owner (unresolved).

### CR-R-07 — Human review pending

- **Wording (exact):** "No procedure in this release is marked `HUMAN_REVIEWED`, and none will be
  until a named person has reviewed it and left a record." … "**Human engineering review is
  pending.**"
- **Surface:** README; `DISCLAIMER.md`.
- **Evidence:** `human_review: HumanReview | None = None` (`contract.py:104`); no `HumanReview` record
  in the repository; ADR 0002 rule that `HUMAN_REVIEWED` requires a named reviewer, date and artifact.
- **Classification:** `[V]`.
- **Permitted:** as written, in the present tense, with the date of publication.
- **Must not be used:** "under review", "being reviewed", "review in progress" — none is true — and
  never "reviewed by a qualified engineer".
- **Evidence still required:** none; absence is the evidence.
- **Review:** draft; reviewer D-4 owner (unresolved).

### CR-R-08 — No clause review, no experimental validation

- **Wording (exact):** "Standard clause review has not been carried out (`not_reviewed`)." and "No
  experimental validation exists."
- **Surface:** README; registry `notes`; result documents.
- **Evidence:** `clause_review = "not_reviewed"` for all three standards in `standards.toml`; no
  measured laboratory dataset in `tests/fixtures/` (22 fixtures, all constructed or hand-computed).
- **Classification:** `[V]`.
- **Permitted:** as written.
- **Must not be used:** "clause-reviewed", "validated against laboratory data", "tested to standard".
- **Evidence still required:** none.
- **Review:** draft; reviewer D-4 owner (unresolved).

### CR-R-09 — Continuous integration statement

- **Wording (exact):** "**CI passed on Python 3.11, 3.12 and 3.13 for commit `073d2aa`.**" and "a green
  badge is evidence about the test suite, not about any individual engineering result."
- **Surface:** README "Continuous integration".
- **Evidence:** workflow run `49907218455` (push, `success`) for commit
  `073d2aa91bfa941e3eec6c3cae3fc77768914563`; `.github/workflows/ci.yml` matrix
  `["3.11", "3.12", "3.13"]`.
- **Classification:** `[V]` for that commit, at the time of checking.
- **Permitted:** as written, with the commit hash retained. A public page should show the current
  workflow state rather than a frozen sentence.
- **Must not be used:** "all checks pass" without a commit, "fully tested".
- **Evidence still required:** the sentence ages; it needs re-verification before republication.
- **Review:** draft; reviewer D-4 owner (unresolved).

### CR-R-10 — Gradation reported as a band

- **Wording (exact):** "Each percentage passing is reported as two bounds … whose difference is exactly
  the unrecovered percentage at every opening. There is deliberately no single `percent_passing`
  field" … "`Cu` and `Cc` are computed on each bound and are indicators, not interval bounds."
- **Surface:** README; PSD page; proposed `/procedures/<slug>`.
- **Evidence:** ADR 0004; `docs/specifications/particle_size_distribution.md`; property tests for band
  width; `docs/standards/decisions.md` D7.
- **Classification:** `[V]`.
- **Permitted:** as written.
- **Must not be used:** "gradation curve", "grading curve" (unqualified), any single-valued passing
  percentage, "D50" as if reported — the field does not exist.
- **Evidence still required:** none.
- **Review:** draft; reviewer D-4 owner (unresolved).

### CR-R-11 — Withheld finality

- **Wording (exact):** "in version 0.1.0 that state is **withheld for every result**, including a
  complete mass recovery." … "A closed balance, or a mass-recovery percentage inside this project's
  own 1.0 % policy, cannot grant finality; only recorded verification can."
- **Surface:** README; PSD page; every PSD result document.
- **Evidence:** `engineering_finality.state: "withheld"` in all PSD outputs; five prerequisites recorded
  in the document; `docs/standards/decisions.md` D7 (the 1.0 % policy is `provenance:
  "project_policy"`, `status: "unresolved"`, `adopted_by: null` — "a policy adopted by no one").
- **Classification:** `[V]`.
- **Permitted:** as written. Any public result page must repeat the withheld state without softening.
- **Must not be used:** "final", "approved", "issued", "certified result", "passes the acceptance
  criterion" — and never the 1.0 % figure without "this project's own policy, adopted by no one".
- **Evidence still required:** none.
- **Review:** draft; reviewer D-4 owner (unresolved).

### CR-R-12 — Worked water-content example

- **Wording (exact):** "This specimen computes **25.0 %** water content (the rounded reporting value;
  the full-precision result is `24.999999999999996`)."
- **Surface:** README "Water content".
- **Evidence:** `docs/verification/water_content.md:75` records the full-precision value;
  `tests/fixtures/benchmarks_water_content.json` case WC-B1 records 40.00 / 115.00 / 100.00 g →
  25.00 %.
- **Classification:** `[V]`.
- **Permitted:** as written.
- **Must not be used:** presenting the example as a laboratory result, or as evidence of accuracy.
- **Evidence still required:** none.
- **Review:** draft; reviewer D-4 owner (unresolved).

### CR-R-13 — Sieve example numbers (**evidence missing**)

- **Wording (exact):** "at the No. 200 sieve the passing percentage is `9.5` to `10.0`, and the
  characteristic sizes come out as `d10` `0.075`/`0.089 mm` and `d60` `8.46`/`8.56 mm` (lower bound /
  upper bound)."
- **Surface:** README "Sieve-based particle size distribution".
- **Evidence:** **none located.** The example's inputs (1 000 g total, 95 g pan, retained 100 / 250 /
  300 / 150 / 100 g on 19.0 / 9.5 / 4.75 / 2.36 / 0.075 mm) match **no** fixture. The nearest fixture,
  `tests/fixtures/psd_case_b_small_loss.json`, has the same total and pan mass but ten sieves with
  different retentions, so its recorded `d10`/`d60` values are not these. No verification record,
  specification section or test asserts `9.5`, `10.0`, `0.089`, `8.46` or `8.56`.
- **Classification:** `[U]` — plausible arithmetic, unrecorded derivation.
- **Permitted:** only after the numbers are recorded in a fixture or verification document, or the
  sentence is replaced by a reference to an existing fixture's recorded values.
- **Must not be used:** on any public page, until the above is done.
- **Evidence still required:** either a recorded fixture reproducing these five sieve masses with the
  asserted bounds, or removal of the numbers and a pointer to `psd_case_b_small_loss.json`.
- **Review:** **corrected 2026-12-17** in commit `c1387ba`: the numbers were re-derived by running the
  documented example (`stratalab calc particle-size-distribution` on the input printed above), and the
  README now states that they are what that command prints at the document's reporting precision and
  that the same input reproduces them byte for byte. Derivation recorded in
  [`launch-readiness-and-go-no-go.md`](launch-readiness-and-go-no-go.md) §3.3 row 12.

### CR-R-14 — Specific-gravity method description

- **Wording (exact):** "The density of water is computed over 0–40 °C rather than assumed to be
  1000 kg/m³, a recorded temperature outside that interval is refused rather than extrapolated, and
  the result records the uncorrected value, the correction factor and both water densities".
- **Surface:** README "Specific gravity".
- **Evidence:** water-density table and range check in the procedure; fixture
  `tests/fixtures/sg_outside_range.json` exists for the refusal path; result fields rendered on the
  SG page (`specific_gravity_at_test_temperature`, `temperature_correction_factor`,
  `water_density_kg_m3`, `water_density_at_20c_kg_m3`).
- **Classification:** `[V]`.
- **Permitted:** as written.
- **Must not be used:** "corrected according to ASTM D854", "standard temperature correction table" —
  the correction is the project's own implementation, not the standard's table.
- **Evidence still required:** none.
- **Review:** draft; reviewer D-4 owner (unresolved).

### CR-R-15 — Units and refusal behaviour

- **Wording (exact):** "Masses may be recorded in any compatible mass unit — `mg`, `g`, `kg`, `t`,
  `lb`, `oz`" … "Incompatible dimensions (`"m"`, `"K"`) are refused, and unrecognised unit strings
  are refused rather than guessed." … "Unit symbols follow the conventions of the unit library and are
  case sensitive: `g` is the gram, `G` is the gauss."
- **Surface:** README "Units"; form unit selectors.
- **Evidence:** `src/stratalab/core/units.py` (`SUPPORTED_MASS_UNITS`, `SUPPORTED_LENGTH_UNITS`);
  `src/stratalab/web/forms.py:24-27`; unit tests for refusal.
- **Classification:** `[V]`.
- **Permitted:** as written, including the case-sensitivity warning.
- **Must not be used:** "supports any unit", "automatic unit conversion" without naming the accepted
  sets.
- **Evidence still required:** none.
- **Review:** draft; reviewer D-4 owner (unresolved).

### CR-R-16 — Local interface and its guarantees

- **Wording (exact):** "An optional local web interface is included." … "The server is the development
  server shipped with the web framework: it is intended for one local operator, with no accounts, no
  database, no history between requests and no telemetry." … "both default to the loopback interface,
  so nothing is exposed to the network unless you ask for it." … "the downloaded file is byte-identical
  to the one the command line writes for the same input, because both come from the same serialiser."
  … "`src/stratalab/web/` imports only the procedure registry, the serialiser and its own modules, and
  `tests/web/test_web_layering.py` enforces that."
- **Surface:** README "Graphical interface".
- **Evidence:** `src/stratalab/web/app.py:11, 283` (loopback default); `tests/web/test_web_pages.py:234`
  (byte identity); `tests/web/test_web_layering.py` (import allow-list); no telemetry or external
  request code in `src/stratalab/web/` (source inspection); `app.config["MAX_CONTENT_LENGTH"] = 1 << 20`.
- **Classification:** `[V]` for the local interface. **Every clause of it becomes false or moot once a
  public hostname serves the same templates** — this is the claim class roadmap §10.9 requires Phase 0
  to rewrite.
- **Permitted:** as written **while** the product is described as a local interface.
- **Must not be used:** any of these sentences on the public product. In particular "no telemetry" and
  "nothing is exposed to the network" may not be carried over, and "development server" must not appear
  as a description of a public deployment.
- **Evidence still required:** for a public service, new evidence per phase: Phase 2 for the server,
  headers and logging; Phase 4 for any statement about the API.
- **Review:** draft; reviewer D-4 owner (unresolved). **Blocked on D-1 and D-2.**

---

## 6. Claims in the web interface

### CR-W-01 — Header subtitle

- **Wording (exact):** "Geotechnical calculation engine"
- **Surface:** `templates/base.html` (`.brand-sub`), every page.
- **Evidence:** the package implements an engine and an interface over it (ADR 0005).
- **Classification:** `[V]`.
- **Permitted:** as written.
- **Must not be used:** "geotechnical analysis software", "design tool", "laboratory".
- **Evidence still required:** none.
- **Review:** draft; reviewer D-4 owner (unresolved).

### CR-W-02 — Footer determinism statement

- **Wording (exact):** "StrataLab computes with a deterministic engine: every value shown here is
  reported by that engine, together with its trace, its diagnostics and the basis it rests on. Results
  are calculation aids for engineering use, and responsibility for that use rests with the user."
- **Surface:** `templates/base.html` footer, every page.
- **Evidence:** `web/engine.py` is the only bridge and performs no arithmetic; charts and tables render
  document fields; ADR 0005.
- **Classification:** `[V]`.
- **Permitted:** as written. The second sentence may be kept on a public surface.
- **Must not be used:** dropping "calculation aids" while keeping the rest, or replacing it with
  "professional", "consultancy" or "engineering service".
- **Evidence still required:** none.
- **Review:** draft; reviewer D-4 owner (unresolved).

### CR-W-03 — Footer locality statement

- **Wording (exact):** "Local interface · the server listens on the loopback interface only · no
  accounts, no database, no telemetry."
- **Surface:** `templates/base.html` footer, every page.
- **Evidence:** `app.py:283` default `--host 127.0.0.1`; no database, no session store, no external
  calls.
- **Classification:** `[V]` today; **`[X]` on a public deployment** — the reason this register was
  written.
- **Replacement adopted 2026-12-17 (commit `c1387ba`):** "No accounts, no database, no telemetry · the
  bundled launcher binds to the loopback interface unless you configure otherwise." Each clause is true
  of the software on a laptop and on a host: the launcher's default is loopback, and the absence of
  accounts, database and telemetry does not change when the same application is served publicly.
- **Must not be used:** the original sentence on any public hostname.
- **Evidence still required:** nothing further for the sentence itself. A footer that names an operator,
  a contact route or a jurisdiction still needs D-1, and that is a different claim.
- **Review:** corrected; `P0-B10` row 4's first half is closed. The register as a whole still awaits D-4.

### CR-W-04 — Start-page headline and version label (**ambiguous**)

- **Wording (exact):** "Deterministic soil calculations, with the evidence attached." and, in the
  eyebrow directly above it, "Version 1 · three procedures".
- **Surface:** `templates/index.html` hero. The eyebrow is the chip immediately above the H1, and
  nothing on the page qualifies what "Version 1" refers to.
- **Evidence about the two statements:** the headline rests on CR-R-01 and CR-R-03 and is `[V]`. The
  version label does not rest on anything verifiable, because the repository never defines it:
  - the package version is `0.1.0` (`pyproject.toml:7`, and `__version__ = "0.1.0"` in
    `src/stratalab/__init__.py:12`), and the only release, `v0.1.0`, is flagged a pre-release;
  - the repository's *internal* vocabulary uses "V1.0" as a **milestone / authorisation label**:
    "the V1.0 authorisation" (ADR [0001](../adr/0001-unit-handling.md), ADR
    [0002](../adr/0002-verification-states.md)), "outside the V1.0 scope" (`docs/standards/decisions.md`
    D2, D5), "no result in V1 is final" (ADR [0004](../adr/0004-psd-sieve-analysis-method.md)),
    "implementation task **V1.0**" (`CHANGELOG.md`);
  - the string entered the template in commit `f9fc74e`, whose message does not define it;
  - **no** record states whether the label means the milestone or the software version.
- **Classification:** `[U]` — ambiguous as rendered. The author's intent decides which reading applies,
  and the evidence does not decide it.
- **Reading A — product-generation label.** Consistent with the internal "V1.0" usage and distinct
  from the semantic version. Permissible **only if made explicit**, for example
  "Milestone 1 · engine 0.1.0 · three procedures", where the version is rendered from the package
  rather than typed into the template.
- **Reading B — software-version claim.** False as rendered: the software is `0.1.0` and unreleased as
  anything but a pre-release.
- **Permitted:** drop the label and state the real version — "Three procedures · engine 0.1.0" — or
  Reading A's explicit milestone wording. Either is a copy change for Phase 0, not made in this
  package.
- **Must not be used:** bare "Version 1", "v1.0", "Version 1.0" or "1.0" as a version of the software
  while the package is `0.1.0` and the release is a pre-release; and "evidence attached" on a surface
  that shows a result without its trace, basis or verification panel.
- **Evidence still required:** a statement of intent from the author (milestone label or version), then
  D-4 review of whichever wording is adopted.
- **Review:** **corrected 2026-12-17** in commit `c1387ba`, by Reading B's permitted form: the eyebrow
  now reads "Three procedures · engine 0.1.0", with the version rendered from the installed
  distribution (`importlib.metadata`) rather than typed into the template, and a test pins the two
  together (`test_start_page_states_the_installed_package_version`). `P0-B10` row 3 is closed.

### CR-W-05 — Interface adds nothing

- **Wording (exact):** "Nothing is filled in, smoothed or estimated by the interface."
- **Surface:** `templates/index.html` lede.
- **Evidence:** no arithmetic in `web/`; layering test; chart draws only reported bounds.
- **Classification:** `[V]`.
- **Permitted:** as written.
- **Must not be used:** any variant implying the *engine* fills gaps; and it must not be shown next to
  a chart or table that extrapolates (none does).
- **Evidence still required:** none.
- **Review:** draft; reviewer D-4 owner (unresolved).

### CR-W-06 — "The engine decides what a valid record is" (**needs qualification**)

- **Wording (exact):** "Inputs passed through to the engine unchanged; the engine, not the form,
  decides what a valid record is."
- **Surface:** `templates/index.html`, "Before the calculation".
- **Evidence:** partly contradicted. `forms.py` converts numbers and rejects unparsable values before
  the engine is called — asserted by
  `tests/web/test_web_pages.py:215` (`test_unparsable_number_is_refused_before_the_engine`) and
  `test_a_sieve_cell_that_is_not_a_number_is_refused`. The form therefore decides *readability*, while
  the engine decides *acceptability*.
- **Classification:** `[V]` only after rewording; as written it overstates.
- **Permitted:** "Values the form cannot read are refused before the engine is called; everything the
  form can read is passed through unchanged, and the engine decides whether the record is acceptable."
- **Must not be used:** the current sentence on a public page, and never "no client-side validation".
- **Evidence still required:** reworded copy reviewed under M6.
- **Review:** **corrected 2026-12-17** in commit `c1387ba` to the permitted wording above, verbatim.
  `P0-B10` row 2 is closed. What remains is D-4's approval of the register as a whole.

### CR-W-07 — Scope list on the start page

- **Wording (exact):** "Three procedures are implemented: water content, specific gravity of soil
  solids, and sieve analysis of the coarse fraction." / "Sub-sieve methods (hydrometer, sedimentation)
  and classification or design checks are not part of this version and are not simulated here." /
  "This is a single-user local tool: no accounts, no database, no remote service, and no history is
  kept between requests."
- **Surface:** `templates/index.html`, "Scope and limitations".
- **Evidence:** registry; roadmap §7.3 refusals.
- **Classification:** `[V]` for the first two, today; the third is `[V]` now and becomes false for a
  public service.
- **Permitted:** the first two as written on any surface; the third only while local.
- **Must not be used:** "coarse fraction" as a claim of completeness — the procedure accepts any sieve
  set the user records; and no public page may claim "no remote service".
- **Evidence still required:** Phase 0 rewrite for the local-only sentence.
- **Review:** draft; reviewer D-4 owner (unresolved).

### CR-W-08 — Same engine as the command line

- **Wording (exact):** "The interface calls the same registered procedures and the same output builder
  as `stratalab calc`. A document downloaded here and a document written by the CLI are byte-identical
  for the same input" … "The complete output document is shown and can be downloaded."
- **Surface:** `templates/index.html`; `_macros.html` (`download_section`, `json_section`).
- **Evidence:** `web/engine.py` calls `calculate` → `build_output` → `dump_document`;
  `tests/web/test_web_pages.py:234`.
- **Classification:** `[V]`.
- **Permitted:** as written.
- **Must not be used:** "identical to the CLI in every version", "interchangeable documents across
  releases".
- **Evidence still required:** none.
- **Review:** draft; reviewer D-4 owner (unresolved).

### CR-W-09 — Result banners

- **Wording (exact):** "Result produced by the engine." / "The document below is identical to the JSON
  file offered at the end of this page." / "No result." / "The engine rejected this input and produced
  no result value. The diagnostics below state why; nothing has been estimated to fill the gap."
- **Surface:** `_macros.html` (`status_banner`), every result page.
- **Evidence:** `run.ok` is derived from the document's `status`; no result document is offered on
  rejection (`app.py:245-256`).
- **Classification:** `[V]`.
- **Permitted:** as written.
- **Must not be used:** "error", "failed" as a description of an engine rejection — the roadmap's
  wording is "documented rejection", and a rejection is not a malfunction.
- **Evidence still required:** none.
- **Review:** draft; reviewer D-4 owner (unresolved).

### CR-W-10 — Band and withheld-finality statements on the PSD page

- **Wording (exact):** "The engine reports both bounds and does not interpolate a single curve between
  them." / "The axes are logarithmic in opening size and linear in percent passing by mass, as reported
  by the engine." / "The mass balance closes, so the two bounds coincide."
- **Surface:** `templates/particle_size_distribution.html`.
- **Evidence:** `web/chart.py` geometry derived from result fields; ADR 0004; property tests for band
  width; the coincidence sentence is conditional on `unrecovered_mass_kg == 0`.
- **Classification:** `[V]`.
- **Permitted:** as written, with the coincidence sentence kept conditional.
- **Must not be used:** "gradation curve", "smooth curve", "fitted".
- **Evidence still required:** none.
- **Review:** draft; reviewer D-4 owner (unresolved).

### CR-W-11 — Specific-gravity correction wording

- **Wording (exact):** "**Specific gravity of soil solids** at 20 °C, reported to N decimal places, by
  the `oven_dry` route." and the field labels "corrected to 20 °C", "temperature correction factor".
- **Surface:** `templates/specific_gravity.html`.
- **Evidence:** the result fields named in CR-R-14.
- **Classification:** `[V]`.
- **Permitted:** as written.
- **Must not be used:** "standard-corrected", "ASTM temperature correction".
- **Evidence still required:** none.
- **Review:** draft; reviewer D-4 owner (unresolved).

### CR-W-12 — Not-found page

- **Wording (exact):** "That address does not correspond to a procedure page. Available pages:"
- **Surface:** `templates/not_found.html`, `app.py:268`.
- **Evidence:** the 404 handler; `_page_or_404`.
- **Classification:** `[V]`.
- **Permitted:** as written, but the sentence becomes inaccurate when the public route table adds
  informational pages — it must then say "page", not "procedure page".
- **Must not be used:** after Phase 3, until updated.
- **Evidence still required:** update with the route freeze implementation.
- **Review:** draft; reviewer D-4 owner (unresolved).

---

## 7. Claims in `DISCLAIMER.md`

### CR-D-01 — Status and non-substitution

- **Wording (exact):** "**StrataLab is a calculation aid. It is not a substitute for engineering
  judgement, and it carries no official status of any kind.**"
- **Surface:** `DISCLAIMER.md`, linked from each applicable page when that page is implemented (Phase 1
  or later). Phase 0 approves the text and records its intended placement; it does not require the pages
  to exist, and nothing here is publicly reachable until the publication gate of roadmap §8.2.
- **Evidence:** consistent with the engine's scope, the verification states and §7.3 refusals.
- **Classification:** `[V]` as a statement of position.
- **Permitted:** as written, verbatim.
- **Must not be used:** any paraphrase that weakens "no official status of any kind".
- **Evidence still required:** none. Legal sufficiency is a separate question (D-1).
- **Review:** draft; reviewer D-4 owner (unresolved); legal review by D-1 holder.

### CR-D-02 — No conformance, no third-party relationship

- **Wording (exact):** "It does **not** claim conformance with any standard, and it is **not**
  certified, accredited, validated or endorsed by ASTM International, ISO, AASHTO, BSI or any other
  body. No such relationship exists or is implied."
- **Surface:** `DISCLAIMER.md` §"No conformance, certification or accreditation".
- **Evidence:** standing rule 3; `BANNED_STEMS`; no such relationship exists in the repository.
- **Classification:** `[V]` (a true negative statement).
- **Permitted:** this negative formulation, verbatim, on public pages.
- **Must not be used:** the same words in the affirmative anywhere — for any body, for any edition.
- **Evidence still required:** none.
- **Review:** draft; reviewer D-4 owner (unresolved).

### CR-D-03 — The four verification states

- **Wording (exact):** the table defining `NOT_REVIEWED`, `TECHNICALLY_CHECKED`,
  `BENCHMARK_VERIFIED`, `HUMAN_REVIEWED`, and "`HUMAN_REVIEWED` is only ever set together with the
  name of the reviewer, the date and the review artifact."
- **Surface:** `DISCLAIMER.md`; README; result pages.
- **Evidence:** `src/stratalab/core/contract.py:50-84`; ADR 0002; `contract_problems` refusing a claim
  of human review without a record.
- **Classification:** `[V]`.
- **Permitted:** the table as written, with all four rows.
- **Must not be used:** any shortening that leaves only the lower states, or that presents
  `BENCHMARK_VERIFIED` as the top of a scale.
- **Evidence still required:** none.
- **Review:** draft; reviewer D-4 owner (unresolved).

### CR-D-04 — Prohibition on the reader's own wording

- **Wording (exact):** "Do not describe an unreviewed calculation as human-verified. If you need
  verified results, commission the review."
- **Surface:** `DISCLAIMER.md`.
- **Evidence:** ADR 0002; standing rule; `docs/standards/decisions.md` D3.
- **Classification:** `[V]` as a statement of position.
- **Permitted:** as written.
- **Must not be used:** softening to "results should be checked" — the prohibition is on describing the
  calculation as verified, not on the user's own review.
- **Evidence still required:** none.
- **Review:** draft; reviewer D-4 owner (unresolved).

### CR-D-05 — Data and privacy

- **Wording (exact):** "StrataLab performs no network access, sends no telemetry and stores nothing
  outside the files you give it. Inputs and outputs are plain JSON documents that you control."
- **Surface:** `DISCLAIMER.md`.
- **Evidence:** true of the CLI and of the local interface today. **False or unverifiable for a public
  deployment**: a public service logs requests, and roadmap §10.7 defines what may be logged.
- **Classification:** `[V]` for the local tool; `[U]` → must not be republished for the service.
- **Permitted:** for the local tool and the CLI only.
- **Must not be used:** on any public product page until Phase 2's logging specification (blocker B10)
  is implemented and verified, and then only in the wording that specification supports.
- **Evidence still required:** Phase 2 log-content test (sentinel), retention policy, and the privacy
  notice produced under D-1.
- **Review:** draft; reviewer D-4 owner (unresolved). **Blocked on D-1 and Phase 2.**

---

## 8. Proposed future claims — none currently publishable

Every row here is a claim the public product may want to make. All are `[U]` until the cited phase
produces evidence; none may appear on a page before that.

| ID | Proposed claim | Would rest on | Status |
| --- | --- | --- | --- |
| CR-P-01 | "Calculation responses are not cached and not indexed." | `Cache-Control: no-store` + `X-Robots-Tag: noindex` on all calculation routes (blocker B7, Phase 2), asserted by M1 and confirmed by M5 | `[U]` — today only the JSON download sets `no-store` (`app.py:262-265`) |
| CR-P-02 | "We do not store what you enter." | Phase 2 logging specification + sentinel test, no persistence (E-1 refused) | `[U]` — no logging policy exists yet |
| CR-P-03 | "Built to WCAG 2.2 AA as an engineering target; known gaps are listed." | Phase 1 work, M4 pass, published statement (D-7) | `[U]` — the phrase "WCAG 2.2 AA conformant" is `[X]` under any circumstance (see CR-X-02) |
| CR-P-04 | "There are no cookies and no analytics." | Phase 2 confirmation that the launch build sets no non-essential storage (roadmap §10.8) | `[U]` — true of the current code, unverified for the deployed build |
| CR-P-05 | "Every cited standard shows its edition status and where it was checked." | Phase 3 rendering of the **existing** `edition_status`, `edition_status_source` and `notes` fields | `[U]` — the data exists, the page does not |
| CR-P-06 | "The API is versioned; unknown fields are rejected with a diagnostic." | Phase 4, ADR 0008, D-13 | `[U]` — no API exists; unknown fields are currently ignored |
| CR-P-07 | "You can print a record of a calculation carrying its versions and document hash." | Phase 6a print stylesheet | `[U]` — no print stylesheet exists |
| CR-P-08 | "Two of the three cited editions have not been verified against the publisher." | Registry `edition_status: not_verified` for `D2216-19` and `D854-23` | `[V]` **stating the gap**; the claim is publishable, the omission of it is not |

## 9. Prohibited claims

Each row names wording that may never appear, and the permitted substitute. Rows marked "no substitute"
mean the project has nothing truthful to put in its place.

| ID | Prohibited wording (examples) | Why | Permitted substitute |
| --- | --- | --- | --- |
| CR-X-01 | "ASTM-compliant", "meets ASTM D2216", "per ISO 17892", "in accordance with the standard" | No clause has been read; no procedural requirement is implemented (CR-R-08) | "follows the calculation method identified in ASTM D2216-19" |
| CR-X-02 | "certified", "accredited", "ISO/IEC 17025", "WCAG 2.2 AA compliant", "conformant" | Prohibited vocabulary; no audit or accreditation exists; accessibility is an engineering target, not a conformance claim | "built to WCAG 2.2 AA as a target, with known gaps listed" |
| CR-X-03 | "independently validated", "independently reviewed", "peer-reviewed", "verified by an engineer" | No human review exists; the reviewer field is empty (CR-R-07) | "reference cases are recorded in the repository; no human review has been carried out" |
| CR-X-04 | "trusted by laboratories", "used in industry", "the professional standard", "industry-validated" | No user, customer or deployment evidence exists anywhere in the repository | No substitute. Delete the sentence. |
| CR-X-05 | "laboratory results", "accredited laboratory output", "official test report" | The software is not a laboratory and produces no official status (CR-D-01) | "calculation record produced by the engine" |
| CR-X-06 | "hydrometer analysis", "particle size distribution including fines", "Atterberg limits", "USCS classification", "soil classification" | Not implemented; the registry contains three procedures and no classification (CR-R-04) | "sieve-based gradation of the coarse fraction; sub-sieve methods are not implemented" |
| CR-X-07 | "AI-powered", "machine learning", "smart", "intelligent suggestions" | The engine is deterministic arithmetic; a language model is refused in §7.3 | No substitute. Delete the sentence. |
| CR-X-08 | "byte-identical PDF", "deterministic PDF report", "tamper-proof document" | No PDF pipeline exists; determinism for PDFs is unproven and gated on Phase 6b (ADR 0009) | "printable record carrying engine, procedure and schema versions and a document hash" |
| CR-X-09 | "final result", "approved result", "issued value", "certified value" | Finality is withheld for every result (`docs/standards/decisions.md` D7) | "result with engineering finality withheld, and the unmet prerequisites listed" |
| CR-X-10 | "professional engineering advice", "design values", "ready for submission" | Not engineering advice; no licensed engineer is involved (CR-D-01) | "calculation aid; responsibility for use rests with the user" |

Additional prohibitions that apply to any future surface, recorded here so they are not rediscovered
late: "shareable result link" (refused in roadmap §8.6), "guaranteed accuracy", "error-free", "secure by
design", "production-ready", and any sentence naming an operator, address, jurisdiction, contact route
or hosting provider — those are `[U]` until D-1, D-2 and D-3 are decided.

---

## 10. Open items this register hands to the reviewer

| # | Item | Kind | Owner |
| --- | --- | --- | --- |
| 1 | CR-R-13: the README's sieve example numbers have no recorded derivation | **closed 2026-12-17** (`c1387ba`) | numbers re-derived from the documented command; derivation recorded |
| 2 | CR-W-06: "the engine, not the form, decides what a valid record is" overstates the code | **closed 2026-12-17** (`c1387ba`) | replaced with this register's permitted wording |
| 3 | CR-W-04: "Version 1" is ambiguous — a milestone label if read one way, a false software-version claim if read the other; the author's intent must resolve it | **closed 2026-12-17** (`c1387ba`) | version rendered from the installed distribution; a test pins it |
| 4 | CR-W-03 and CR-R-16: every local-only sentence must be replaced before a public hostname | **CR-W-03 closed 2026-12-17** (`c1387ba`); **CR-R-16 open** | the footer sentence is replaced; any remaining local-only sentence in the README is D-1/D-2 copy work |
| 5 | CR-D-05: privacy sentence must not be carried to a public page | blocked | D-1, Phase 2 |
| 6 | CR-P-01 … CR-P-08: all proposed public claims remain unpublishable | gated | Phases 2–6 |
| 7 | Approval of this register, as the substance of D-4 | decision | unresolved — D-4 |

**Nothing in this register is approved.** The register becomes usable only when it has been reviewed
line by line and D-4 records the outcome. Under the owner's direction of 2026-12-17 that review is an
internal, AI-assisted assessment rather than a named human reviewer; the engineering part of it is
recorded in [`launch-readiness-and-go-no-go.md`](launch-readiness-and-go-no-go.md) §3.3 and §6.2, and
D-4 itself remains open.
