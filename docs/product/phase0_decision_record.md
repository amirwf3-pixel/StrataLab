# Phase 0 decision record — preparation package

> ## PROPOSED — AWAITING NAMED HUMAN REVIEWER
>
> Nothing in this document is approved, frozen or decided. The route table below is a reproduction of
> the roadmap's proposal, not a freeze. No reviewer has been named. Phase 0 is **not** complete, and
> this package does **not** authorise Phase 1.

**Prepared:** 2026-12-16 against `main` at `12b252f9661eb81fcf3f64931bd946003dd25506`.
**Source of truth:** [`2027_public_product_roadmap.md`](2027_public_product_roadmap.md) — §8.2 (routes),
§10.8 (jurisdiction), §10.9 (README/footer), §11 Phase 0, §13.2 (D-1…D-13), §14.3 (U-1…U-12).
**Companion document:** [`claims_register.md`](claims_register.md) — also draft, also unreviewed.
**Owner of this record:** unresolved — no owner is established by repository evidence.
**Reviewer:** unresolved. Required method **M6** (review of a document by a named person).

---

## 1. What this package is, and what it is not

It records, in one place: the proposed route table awaiting review; the decisions that must be taken
before Phase 0 can close; the unresolved assumptions that would settle them; and the exact approvals
still missing.

It is **not**:

- Phase 0 completion. Five of the phase's acceptance criteria are unmet and four of its required
  repository changes have not been made (§5 and §6 below);
- a freeze. The route table is marked `PROPOSED — AWAITING NAMED HUMAN REVIEWER` and may change until
  a named person signs it;
- a resolution of any decision. D-1 … D-13 are all recorded as open, including the four where the
  roadmap already records a proposal (D-10, D-11, D-12, D-13): a proposal in a planning document is
  not a decision record;
- legal text, and not a substitute for legal review. No operator, legal form, address, jurisdiction,
  domain, contact route or hosting provider is invented anywhere in this package;
- authorisation to begin Phase 1, Phase 2 or any implementation work.

---

## 2. Route freeze record

### 2.1 Route table as proposed (reproduced from roadmap §8.2)

**Status: PROPOSED — AWAITING NAMED HUMAN REVIEWER. Not frozen. Not reviewed.**

| Route | Class | Cache policy | Content | Source of truth |
| --- | --- | --- | --- | --- |
| `/` | Informational | Public, cacheable | What the service does and does not establish; catalogue of three procedures; one worked example rendered from a fixture | Static template + registry + fixture |
| `/procedures` | Informational | Public, cacheable | Title, basis type, version, verification state, edition status, one-line scope | Registry |
| `/procedures/<id>` | Informational shell | Public, cacheable | Method, inputs with units, outputs, assumptions, limitations, deviations, cited standards with edition status, **what is not implemented**, verification state, then the form (anchors `#method`, `#calculate`, `#result`, `#basis`, `#trace`) | Contract + specification |
| `POST /procedures/<id>` | **Calculation** | `no-store`, `noindex` | The same page with the result rendered | Engine output document |
| `POST /procedures/<id>/document.json` | **Calculation** | `no-store`, `noindex`, `attachment` | The engine document | `serialization.build_output()` |
| `/verification`, `/verification/<id>` | Informational | Public, cacheable | Verification state, blockers, what was and was not verified | `docs/verification/*` + registry |
| `/documents` | Informational | Public, cacheable | Output document contract: `schema_version`, every top-level key, diagnostic shape, one example | Serialiser + fixture |
| `/cli` | Informational | Public, cacheable | Install and run the command line; relation to the service | `README` |
| `/about`, `/legal/terms`, `/legal/privacy`, `/legal/disclaimer` | Informational | Public, cacheable | Operator, governance links, contact, terms, privacy, disclaimer | New text + `DISCLAIMER.md` |
| `/robots.txt`, `/sitemap.xml` | Static | Public, cacheable | **Static files** committed to `static/` — a six-page site does not need generation | Hand-written, checked by test |
| `/livez`, `/readyz` | Operational | `no-store` | Liveness (process up) and readiness (registry data loads; one fixture executes through the engine) | App + fixture |
| `/status` | Operational | `no-store` | Engine version, procedure versions, schema version, **deployment commit string supplied by the platform** (no uptime, no clock) | Build metadata + environment |
| `/api/v1/calc/<id>`, `/api/v1/procedures`, `/api/v1/schema/<id>` | Machine (Phase 4) | `no-store` | JSON in/out, catalogue, input schema | Contracts + serialiser |

### 2.2 Purpose, page type, required content and dependencies, route by route

| Route | Purpose | Page type | Required content | Dependencies |
| --- | --- | --- | --- | --- |
| `/` | State what the service does and does not establish; give one honest worked example | Informational, server-rendered | Scope statement; catalogue of three procedures; one example rendered from a fixture, not typed into a template | Registry read model (Phase 3); a recorded fixture (Phase 3); claims register approval (D-4); route freeze (this document) |
| `/procedures` | Catalogue with per-procedure status | Informational, generated | Title, `basis_type`, version, `verification_status`, `clause_review_status`, edition status, one-line scope | Registry; the existing `edition_status` / `edition_status_source` / `notes` fields (no schema change); Phase 3 view layer |
| `/procedures/<id>` | Method page and the calculation entry point | Informational shell + form | Method, input units, output units, assumptions, limitations, deviations, cited standards with edition status, explicit "not implemented" list, verification state; anchors `#method`, `#calculate`, `#result`, `#basis`, `#trace` | Contract + specification (§Phase 3 depth); accessible skeletons (Phase 1); error model (ADR 0007); accessibility target wording (D-7) |
| `POST /procedures/<id>` | Produce and render one result | **Calculation** | Result, state ledger, diagnostics, trace, basis, withheld-finality panel, download | Engine; cache policy on calculation routes (blocker B7, Phase 2); focus and announcement behaviour (Phase 1); error semantics (ADR 0007) |
| `POST /procedures/<id>/document.json` | Hand out the engine's document | **Calculation**, attachment | The exact serialised output document | `serialization.build_output()` / `dump_document`; `no-store` (already set for the current JSON route); `X-Robots-Tag: noindex` (Phase 2); input contract (ADR 0008, Phase 4) |
| `/verification`, `/verification/<id>` | Publish what was and was not verified | Informational, generated | Verification state, blockers, prerequisites, what the evidence does and does not establish | `docs/verification/*`; registry; Phase 3 templates; Phase 5 depth; publisher access (U-10) for edition currency |
| `/documents` | Publish the output-document contract | Informational, generated | `schema_version`, every top-level key, diagnostic shape, one example | Serialiser; a fixture example; ADR 0008 and schema versioning (Phase 4) if the version field is added |
| `/cli` | Explain the command line and its relation to the service | Informational, static | Install, run, exit codes, relation to the web service | README after the Phase 0 truth pass (B1) |
| `/about`, `/legal/terms`, `/legal/privacy`, `/legal/disclaimer` | Operator identification and governance | Informational, static | Operator, legal form, contact, terms, privacy notice, disclaimer | **D-1** (operator, legal form, jurisdiction), **D-2** (name and domain), legal review, `DISCLAIMER.md` reuse where accurate. **Blocked.** |
| `/robots.txt`, `/sitemap.xml` | Crawler guidance and discovery | Static files in `static/` | Hand-written files, checked by a test | **D-2** for absolute URLs in `sitemap.xml`; Phase 3 |
| `/livez`, `/readyz` | Liveness and readiness | Operational | Liveness: process up. Readiness: registry loads, one fixture executes through `engine.run` | Phase 2; ADR 0006; a designated fixture |
| `/status` | Machine-readable build identity | Operational | Engine version, procedure versions, schema version, `DEPLOYED_COMMIT` supplied by the platform. **No uptime, no clock** | Phase 2; ADR 0006; build metadata plumbing. ADR 0006 must also record the decision that uptime is out of scope |
| `/api/v1/*` | Machine interface | Machine (Phase 4) | JSON in/out, catalogue, input schema, documented error shape | **D-9** (public API at launch or not), **D-13** (unknown-field policy), ADR 0008, Phases 2–3 |

### 2.3 Route classes and their obligations (reproduced from §8.2)

- **Informational** routes may be cached and indexed and must be correct without a calculation.
- **Calculation** routes must never be cached, never be indexed, and must carry the state ledger and
  the withheld-finality panel.
- **Operational** routes must be deterministic, must not touch the clock, and must not leak internals.
- **Machine** routes inherit the calculation obligations and add a version contract.

The freeze is recorded in Phase 0; any later change requires a redirect plus a compatibility note.

### 2.4 What "frozen" would require, and the approval still missing

Roadmap §11 Phase 0, acceptance criterion 4: *"The route table is frozen and Phase 1 tests reference
final URLs only — reviewed before Phase 1 opens (M6)."*

| Item | State |
| --- | --- |
| A named human reviewer for the route table | **Not identified.** No name, role or owner is established by repository evidence; none is invented here |
| A review artefact (M6) | **Does not exist.** The required artefact is a review record in the pull request that carries this table |
| Confirmation that the table matches §8.2 | Reproduced here; not independently confirmed |
| Confirmation that Phase 1 tests may reference only these URLs | Cannot be given before the above |
| Declaration that the table is frozen | **Not made.** This document is not a freeze |

**Approval still required, stated exactly:** one named person must review this route table against
roadmap §8.2, confirm or amend it, record the confirmation in the review of the change that carries
it, and only then may Phase 0 criterion 4 be marked met and Phase 1 open. Until then the table is
marked `PROPOSED — AWAITING NAMED HUMAN REVIEWER` and the routes remain open to change.

Note for that reviewer: the class column is the part with consequences. A route reclassified out of
*Calculation* would lose the `no-store` / `noindex` obligation; a route reclassified into
*Operational* would acquire the no-clock obligation. The cache-policy column is therefore a security
statement, not a performance note.

---

## 3. Pre-implementation decisions D-1 … D-13

Status vocabulary used here: **Open — input required** (the repository cannot supply the answer);
**Open — proposal recorded** (the roadmap states a preferred option, but no decision record or ADR
exists and nothing is implemented); **Blocked** (waits on another open decision). **No decision below
is approved.**

| ID | Decision (roadmap meaning) | Status | Owner | Feeds / dependency |
| --- | --- | --- | --- | --- |
| **D-1** | Who operates the service, in which legal form and jurisdiction; who supplies the required identification and legal pages | **Open — input required.** User input **and** qualified legal review are both required; no operator, entity, address, jurisdiction or contact route exists in the repository | **Unresolved** — not established by repository evidence | Phase 0; blocks `/about` and all three `/legal/*` routes, the footer and the privacy notice; settles U-1, U-2, U-10 |
| **D-2** | Domain and public name | **Open — input required.** User decision; no domain, hostname or public product name is recorded anywhere | **Unresolved** | Phase 0; blocks canonical URLs, `sitemap.xml` absolute URLs, TLS, contact address; affects CR-W-03 and the header wordmark |
| **D-3** | Hosting platform and region, and who holds the account | **Open — input required.** User decision | **Unresolved** | Phase 2; determines the deploy job, the data-protection analysis and the rollback mechanism; ADR 0006 |
| **D-4** | The public claims register: which sentences about capability may appear, and the exact wording for withheld finality | **Open — pending review.** The register now exists as a draft ([`claims_register.md`](claims_register.md)); that draft is not approval, and approval of it *is* the decision | **Unresolved** — this is the decision's own owner question | Phase 0, Phase 3; gates every public sentence; G-DOC keeps it current |
| **D-5** | Decimal separator policy: point only with guidance, or a text field accepting comma with an explicit normalisation and grouping-separator rule | **Open — options recorded, none chosen.** The roadmap states two options and selects neither | **Unresolved** | Phase 1; changes the form contract, the parser and the error text; affects U-4 |
| **D-6** | Error model and focus management (summary with links, `aria-describedby`, title prefix, focus targets) | **Open — decision pending.** The GOV.UK-derived pattern is described, not decided | **Unresolved** | Phase 1 via **ADR 0007**; determines the form state object and every form template |
| **D-7** | Accessibility target and the wording of the public statement (WCAG 2.2 AA as an engineering target, known gaps listed) | **Open — target proposed.** WCAG 2.2 AA is proposed as an **engineering target**; the public wording is unapproved. No conformance claim is made or permitted (CR-X-02) | **Unresolved** | Phase 0, Phase 1; settles U-3 with legal review; gates the accessibility statement |
| **D-8** | Monitoring owner, alert channel and acceptable unavailability | **Open — input required** | **Unresolved** | Phase 2; determines whether a status page, a rota or a mailbox is right |
| **D-9** | Whether the JSON API is public at launch, and its limits | **Open — input required** | **Unresolved** | Phase 2, Phase 4; determines whether Phase 4 is on the critical path |
| **D-10** | Rate-limit model: edge limit plus per-process backstop, single `gthread` process | **Open — proposal recorded** (roadmap §10.4 "selected"). No ADR, no implementation, no measured requirement | **Unresolved** | Phase 2 via **ADR 0006**; determines deployment shape and the honesty of published limits; affects U-6 |
| **D-11** | HTTP status semantics: 200 for re-rendered invalid HTML forms, 422 for API semantic failures, 400 only for malformed requests | **Open — proposal recorded** (roadmap §10.3). **Not implemented.** The current code returns **400** for invalid HTML form input (`src/stratalab/web/app.py:218`) and **400** for an unreadable JSON-download form, and **409** when the engine produces no result (`app.py:254`) | **Unresolved** | Phase 1 via **ADR 0007**, then Phase 2, Phase 4; governs every route, test and monitor |
| **D-12** | CSP strategy, including the SVG styling approach (presentation attributes, no `unsafe-inline`) | **Open — proposal recorded** (roadmap §5.4, §9.5). Not implemented: `chart.py:324-333` still emits an inline `<style>` block and no CSP header is set anywhere | **Unresolved** | Phase 1 (SVG attributes) and Phase 2 (headers); the header set belongs in ADR 0006, the SVG approach in Phase 1. The roadmap assigns no separate ADR to this decision |
| **D-13** | Input unknown-field policy (reject with a diagnostic) and `schema_version` default behaviour | **Open — proposal recorded.** Not implemented; unknown keys are currently ignored by the procedures | **Unresolved** | Phase 4 via **ADR 0008**; governs the input contract and the compatibility promise |

### 3.1 What is deliberately not in this table

Deferrable decisions E-1 … E-10 (roadmap §13.3) are out of Phase 0 scope and are not restated. Their
defaults stay as the roadmap records them. No option in §13.4 (rejected options) is reopened here.

---

## 4. Unresolved items U-1 … U-12

Status for every row: **open**. Owner and method are the roadmap's, not inferred.

| ID | Unresolved item | Owner / method that settles it | Status |
| --- | --- | --- | --- |
| U-1 | The operator will be a commercial or semi-commercial entity reachable from Germany | D-1 + qualified adviser | Open |
| U-2 | A German provider identification duty and GDPR obligations apply to the deployment | Legal review (D-1) | Open |
| U-3 | European Accessibility Act scope does not cover a B2B calculation tool | Legal review (D-7) | Open |
| U-4 | `input type="number"` behaviour for comma entries differs by browser in ways that matter | Q3 + M3 scripted entry task; the HTML Standard covers the sanitisation requirement | Open |
| U-5 | The 760 → 360 px downscale makes tick labels illegible in practice, not only arithmetically | M3 at 360 px in Phase 1 | Open |
| U-6 | One `gthread` process with N threads carries the expected traffic | M7 after launch; revisit with measurements | Open |
| U-7 | WeasyPrint output is reproducible for a pinned version, pinned fonts and normalised metadata | Prototype inside the deployment image in Phase 6b | Open |
| U-8 | Three procedures are enough to be worth publishing | Q1, Q4 | Open |
| U-9 | English-only text is acceptable for the first audience | Q1, Q3 | Open |
| U-10 | Publisher access for edition verification will be available to the operator | D-1 + Phase 5 | Open — if unavailable, `D2216-19` and `D854-23` stay `not_verified` and the public page must say so |
| U-11 | The chosen browser matrix (Chromium default, one Firefox job, 360/768/1280) matches the audience | Q7 in Phase 1 | Open |
| U-12 | Playwright with a pinned browser build runs within the CI budget on three Python versions | Phase 1 CI timing, recorded in the workflow | Open |

---

## 5. Blockers preventing Phase 0 from closing

| # | Blocker | Type | Why it cannot be closed inside this package |
| --- | --- | --- | --- |
| P0-B1 | No named human reviewer for the route table | human | M6 requires a person; none is identified in repository evidence and none may be invented |
| P0-B2 | D-1 unresolved: no operator, legal form, jurisdiction or contact | decision + legal | Cannot be answered from the repository; a qualified adviser must review it |
| P0-B3 | D-2 unresolved: no domain or public name | decision | User decision; blocks canonical URLs, the sitemap and the contact route |
| P0-B4 | D-4 unapproved: the claims register is a draft | review | Approval is the substance of the decision and requires line-by-line review |
| P0-B5 | D-7 wording unapproved | review | Determines what may be said about accessibility |
| P0-B6 | README `§"Graphical interface"` rewrite not performed | scope | Explicitly excluded from this package; also depends on D-1 and D-2 for what replaces it |
| P0-B7 | Footer copy in `templates/base.html` not replaced | scope | Same dependency; the local-only sentences (CR-W-03) remain in the template |
| P0-B8 | `/about`, `/legal/terms`, `/legal/privacy` templates not created | scope | Cannot be drafted without D-1; a placeholder must not be presented as a legally sufficient page |
| P0-B9 | `DISCLAIMER.md` not linked from every page | scope | A code change (templates), excluded from this package |
| P0-B10 | Two claim corrections are outstanding in public text (CR-R-13 sieve example without a recorded derivation; CR-W-06 "the engine, not the form" overstates the code) | copy | Documented in the register; the edits are Phase 0 copy changes, not made here |
| P0-B11 | Legal sufficiency of `DISCLAIMER.md` for a public service unassessed | legal | Requires the adviser that D-1 will appoint |

None of these is a defect in this package. Each is an input the repository cannot supply.

---

## 6. Phase 0 acceptance criteria — current state

Reproduced from roadmap §11 Phase 0. **None is met.**

| # | Criterion | Method | State |
| --- | --- | --- | --- |
| 1 | No public text claims a capability, standard relationship or engineering status not recorded in a contract, the registry or the claims register | M6, M2 | **Not met** — the register exists as a draft; README and footer are unchanged; two claims need correction (P0-B10) |
| 2 | Every template renders a link to the disclaimer | M1 | **Not met** — no template links it |
| 3 | The three legal pages render without JavaScript and without a database | M1, M3 | **Not met** — the pages do not exist |
| 4 | The route table is frozen and Phase 1 tests reference final URLs only | M6 | **Not met** — the table is proposed, unreviewed |
| 5 | The claims register exists and covers every public sentence class | M6 | **Partially met** — the draft exists and covers README, templates, footer, disclaimer and proposed claims; review has not happened |

---

## 7. Cross-references for the reviewer (recorded, not corrected)

These are observations made while reproducing the tables. **The roadmap has not been modified**; it is
a merged, reviewed document and changing it is outside this package's authority.

1. **§11.10 Phase 5 dependency.** The dependency map lists "publisher access (U-2)", but in §14.3
   publisher access is **U-10** and U-2 is the German-identification / GDPR assumption. Likely a
   cross-reference slip. The Phase 5 gate itself is unambiguous: without publisher access the two
   editions stay `not_verified`.
2. **§11 Phase 0 dependencies vs §11.10.** The Phase 0 row in §11 names D-1, D-2, D-4, D-7 **and
   D-11** (for ADR 0007 by Phase 1); the "requires before it opens" column of §11.10 lists D-1, D-2,
   D-4, D-7 only. The stricter reading — five decisions — is the one used above.
3. **D-11 is a proposal, not the current behaviour.** `app.py:218` returns 400 for invalid form input
   today; the roadmap proposes 200 for the HTML route. Nothing in this package implements the change,
   and no page should describe the 200 behaviour as current.

---

## 8. Sign-off

| Role | Required action | Name | Date | Evidence |
| --- | --- | --- | --- | --- |
| Route-table reviewer (M6) | Confirm or amend the table against §8.2 | *unresolved* | — | — |
| Claims-register reviewer (D-4) | Line-by-line review of every claim row | *unresolved* | — | — |
| Decision holder (D-1, D-2) | Supply operator, legal form, jurisdiction, domain, name | *unresolved* | — | — |
| Legal reviewer (D-1) | Advise on provider identification, privacy notice, terms, EAA scope | *unresolved* | — | — |

**This package is a preparation package.** It is not Phase 0 approval, not a route freeze, and not
authorisation to begin Phase 1.
