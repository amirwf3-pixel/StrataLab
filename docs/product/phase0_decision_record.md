# Phase 0 decision record — preparation package

> ## PROPOSED — AWAITING OWNER FREEZE
>
> Nothing in this document is approved, frozen or decided. The route table below reproduces roadmap
> §8.2 and has been compared with it cell by cell (§2.4) — a transcription check, not a review and not
> a freeze. **No human reviewer has been named, and under the owner's direction of 2026-12-17 none will
> be sought:** the M6 review is performed as an internal, AI-assisted assessment, recorded in
> [`launch-readiness-and-go-no-go.md`](launch-readiness-and-go-no-go.md), whose route-contract section
> (§7) is the review this record used to wait for. That assessment states its own limits: it is not
> independent human approval, and it is **incomplete** where its inputs (`D-1`, `D-7`) do not exist.
> Phase 0 is **not** complete, the table is **not** frozen, and this package does **not** authorise
> Phase 1. The freeze is now the owner's recorded act rather than an unnamed person's signature.

**Prepared:** 2026-12-17 against `main` at `770e4ba7b834b75bfa647a9a503cd6f7472452d3`.
**Route contract revised:** 2026-12-17, applying the owner's fourteen design decisions (§2.6). The
revision changes the proposed contract and this record's transcription of it; it implements no route
and approves nothing.
**Source of truth:** [`2027_public_product_roadmap.md`](2027_public_product_roadmap.md) — §8.2 (routes),
§10.8 (jurisdiction), §10.9 (README/footer), §11 Phase 0, §13.2 (D-1…D-13), §14.3 (U-1…U-12).
**Companion document:** [`claims_register.md`](claims_register.md) — also draft, also unreviewed.
**Approval record for criteria 2–3:** [`legal-content-approval.md`](legal-content-approval.md) — a **pending
template**: no supplier, no adviser, no approval, no hash. Nothing in it is a decision, and it is the only
artefact that can evidence those two criteria.
**Owner of this record:** unresolved — no owner is established by repository evidence.
**Reviewer:** unresolved. Required method **M6** (review of a document by a named person).

---

## 1. What this package is, and what it is not

It records, in one place: the proposed route table awaiting review; the decisions that must be taken
before Phase 0 can close; the unresolved assumptions that would settle them; and the exact approvals
still missing.

It is **not**:

- Phase 0 completion. Of the phase's five acceptance criteria, four are **not met** and the fifth is
  **partially met**; none is met. Four of the phase's required repository changes have not been made
  (§5 and §6 below);
- a freeze. The route table is marked `PROPOSED — AWAITING OWNER FREEZE` and may change until the
  owner records the freeze; the review that precedes it is the internal AI-assisted assessment of
  2026-12-17, not a human sign-off;
- a resolution of any decision. D-1 … D-13 are all recorded as open. Four of them (D-10, D-11, D-12,
  D-13) carry a **planning selection or policy recorded in the roadmap** — D-10 is stated there as
  "decided" and "Selected" (§10.4) — but a documented planning selection is not an approved
  operational decision, an ADR, or an implementation. §3.1 sets out the three levels precisely;
- legal text, and not a substitute for legal review. No operator, legal form, address, jurisdiction,
  domain, contact route or hosting provider is invented anywhere in this package;
- authorisation to begin Phase 1, Phase 2 or any implementation work.

---

## 2. Route freeze record

**Status: PROPOSED — AWAITING OWNER FREEZE. Not frozen.** The contract below is the design direction
the owner selected; the freeze is the act that would make it a commitment, and it is the owner's. The
review that precedes a freeze was performed on 2026-12-17 as an internal AI-assisted assessment
([`launch-readiness-and-go-no-go.md`](launch-readiness-and-go-no-go.md) §7): reviewed for engineering,
security, honesty and route behaviour, **not** reviewed by a human, and incomplete while `D-1` and `D-7`
are unanswered.

### 2.1 Canonical route contract (reproduced from roadmap §8.2.1)

Status vocabulary: **Implemented** = exists in the codebase today; **Target — Phase N** = the design
direction the owner selected, not yet built; **Reserved** = the URL is allocated by a recorded
amendment but **no URL rule and no endpoint exists for it yet**, so a request to it is an unmatched `404`
under the §8.2 fallback until the amendment that implements it lands. A row may qualify its status to
separate what exists from what the contract still requires, and the qualifier never upgrades a route to
built. `GET /` is an implemented application route;
`/static/<path>` is an existing framework mount whose **policy** is a Phase 1 target, not an implemented
policy; every other row is planned or reserved.

| Method · path | Class | Access | Cache-Control | Indexing | Status · phase | Purpose | Source of truth |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `GET /` | Informational | Public | `public, max-age=300` | Indexable | Implemented · content Target — Phase 3 | What the service does and does not establish; catalogue of three procedures; one worked example | Static template + registry + fixture |
| `GET /procedures` | Informational | Public, header link | `public, max-age=300` | Indexable | Target — Phase 3 | Title, basis type, version, verification state, edition status, one-line scope | Registry |
| `GET /procedures/<slug>` | Informational shell | Public | `public, max-age=300` | Indexable | Target — Phase 1 shell, Phase 3 content | Method, inputs with units, outputs, assumptions, limitations, deviations, cited standards with edition status, **what is not implemented**, verification state, then the form (anchors `#method`, `#calculate`, `#result`, `#basis`, `#trace`) | Contract + specification |
| `POST /procedures/<slug>` | Calculation | Public | `no-store` | `X-Robots-Tag: noindex` | Target — Phase 1 | The same page with the result rendered; state ledger and withheld-finality panel | Engine output document |
| `POST /procedures/<slug>/document.json` | Calculation | Public | `no-store`, `Content-Disposition: attachment` | `X-Robots-Tag: noindex` | Target — Phase 1 | The engine document, byte for byte | `serialization.build_output()` |
| `GET /verification` | Informational | Public, header link | `public, max-age=300` | Indexable | Target — Phase 3 | Verification state, blockers, what was and was not verified | `docs/verification/*` + registry |
| `GET /verification/<slug>` | Informational | Public, linked from `/verification` | `public, max-age=300` | Indexable | Target — Phase 3 | Per-procedure verification detail, rendered from the registry and the web-layer slug mapping — never by deriving a filename from `procedure_id` | `docs/verification/*` + registry + §8.2 slug mapping |
| `GET /documents` | Informational | Public, header link | `public, max-age=300` | Indexable | Target — Phase 3 | Output document contract: `schema_version`, every top-level key, diagnostic shape, one example | Serialiser + fixture |
| `GET /cli` | Informational | Public, footer link | `public, max-age=300` | Indexable | Target — Phase 3 | Install and run the command line; relation to the service | `README` |
| `GET /about` | Informational | Public, header link | `public, max-age=300` | Indexable | Target — Phase 1, blocked on D-1 | Governance links and a contact route. Operator identification and its placement are open under D-1 (decision record §2.7); no identity is recorded anywhere in this document | New text |
| `GET /legal/terms` | Informational | Public, footer link | `public, max-age=300` | Indexable | Target — Phase 1, blocked on D-1 | Terms of use; the text is supplied by D-1 and its legal review, never drafted by an implementation phase | New text + legal review |
| `GET /legal/privacy` | Informational | Public, footer link | `public, max-age=300` | Indexable | Target — Phase 1, blocked on D-1 | Privacy notice, including the log-content position of §10.7; the text is supplied by D-1 and its legal review | New text + legal review |
| `GET /legal/disclaimer` | Informational | Public, footer link | `public, max-age=300` | Indexable | Target — Phase 1 | Disclaimer, rendered from `DISCLAIMER.md` once that text is approved in Phase 0 | `DISCLAIMER.md` |
| `GET /accessibility` | Informational (reserved) | Public, never linked until published | `no-store` while it returns 404 — the unmatched fallback, because no rule exists; the Informational value once published | `X-Robots-Tag: noindex` while it returns 404 — the unmatched fallback; indexable once published | **Reserved — no URL rule; not implemented** | Accessibility statement. No rule and no endpoint exists for this path before its §8.2.5 amendment, so a request produces an **unmatched** `404` that takes the §8.2 fallback and is governed by no endpoint's entry. **No statement or claim may be published before D-7 is approved** | D-7 + a dated M4 pass |
| `GET /robots.txt` | Static | Public, root | `public, max-age=3600` | Not applicable | Target — Phase 3 | Crawler rules that name the sitemap at the D-2 origin and disallow nothing (§8.2.3). Served by an **explicit root route**, never by the static mount | Hand-written file + route |
| `GET /sitemap.xml` | Static | Public, root | `public, max-age=3600` | Not applicable | Target — Phase 3 | Static sitemap of eligible public informational URLs only, at the absolute D-2 origin (§8.2.3) | Hand-written file + route |
| `GET /static/<path>` | Static asset | Public | `public, max-age=300`; `public, max-age=31536000, immutable` only once filenames carry a content hash | Not a document; excluded from the sitemap | Implemented mount · policy Target — Phase 1 (print assets Phase 6a) | Stylesheet, progressive-enhancement script, print stylesheet, future assets | Files under `web/static/` |
| `GET /favicon.ico` | Static asset | Public, root | `public, max-age=86400` | Not a document | Target — Phase 1 | Site icon, served at the root by an explicit route so browsers do not receive the 404 page | One icon file |
| `GET /livez` | Operational | Public, never linked | `no-store` | `X-Robots-Tag: noindex` | Target — Phase 2 | Liveness: the process is up. Does not touch the engine | App |
| `GET /readyz` | Operational | Public, never linked | `no-store` | `X-Robots-Tag: noindex` | Target — Phase 2 | Readiness: the registry loads and one fixture executes through `engine.run`; 503 when either fails | App + fixture |
| `GET /status` | Operational | Public, never linked | `no-store` | `X-Robots-Tag: noindex` | Target — Phase 2 | Public release version, schema version and deployment commit identifier — and nothing else (§8.2.3) | Build metadata + environment |
| `POST /api/v1/calc/<slug>` | Machine | Public | `no-store` | `X-Robots-Tag: noindex` | Target — Phase 4 | JSON in, engine document out, same contract as the HTML path | Contracts + serialiser |
| `GET /api/v1/procedures` | Machine | Public | `public, max-age=300` | `X-Robots-Tag: noindex` | Target — Phase 4 | Catalogue as JSON | Registry |
| `GET /api/v1/schema/<slug>` | Machine | Public | `public, max-age=300` | `X-Robots-Tag: noindex` | Target — Phase 4 | Input schema for one procedure | Contracts |

**No route requires authentication.** Every row is anonymously reachable; the Access column records
reachability and linking, not authorisation, and accounts are deferred with a default of none (E-2).

**Method semantics.** `HEAD` is served wherever `GET` is, without a body and with the same status and
headers, and nowhere else — a `HEAD` on a `POST`-only path is a `405`; `OPTIONS` returns `200` with an
`Allow` header whose **set** is `OPTIONS` plus the methods the path's rows serve, `HEAD` added where and
only where the path serves `GET`: {`GET`, `HEAD`, `OPTIONS`} on a `GET`-only path, {`OPTIONS`, `POST`} on
a `POST`-only path, {`GET`, `HEAD`, `OPTIONS`, `POST`} on a path serving both, in any order; any other
method returns `405` with that `Allow` header and is neither redirected nor cached. A matched automatic
`OPTIONS` carries its own explicit `OPTIONS` entry —
`Cache-Control: no-store` and `X-Robots-Tag: noindex` — never the pair's `GET` or `POST` headers. Every
other matched response, `HEAD` and every error response included, carries its entry's headers, not only
the successes.

### 2.2 Legacy redirects (reproduced from roadmap §8.2.2)

| Legacy request (three known slugs) | Response | Canonical target |
| --- | --- | --- |
| `GET /<old-slug>`, `POST /<old-slug>` | `308 Permanent Redirect` | `GET`, `POST /procedures/<slug>` |
| `POST /<old-slug>/result.json` | `308 Permanent Redirect` | `POST /procedures/<slug>/document.json` |

Explicit per-slug routes, never a catch-all; `308` preserves method and body; `GET` and `POST` are
redirected, `HEAD` follows `GET` and returns the same `308` and `Location`, `OPTIONS` returns `200` with an
`Allow` **set** of {`GET`, `HEAD`, `POST`, `OPTIONS`} (compared normalized, never as an ordered string),
and any other method returns `405`; a legacy path's automatic `OPTIONS` is **matched** (its URL rule
exists), consults that legacy endpoint's own explicit `OPTIONS` entry, and carries `Cache-Control:
no-store` and `X-Robots-Tag: noindex` — it does not inherit the legacy `GET` policy and must not carry
`public, max-age=3600`, which governs the `308` only; the canonical path only — query
strings are discarded, by requirement and by test; the redirect sets `Cache-Control: public,
max-age=3600` and no `X-Robots-Tag`; the redirects land in the same change as the canonical routes.

### 2.3 Dependencies and gates, by route

Phase assignments are the roadmap's, and the roadmap separates five things this record must not conflate:
**contract definition** (this section and §8.2, prepared in Phase 0), **content preparation, legal review
and product approval** (the text and operator facts D-1 must supply, evidenced in
[`legal-content-approval.md`](legal-content-approval.md)), **Phase 0 exit criteria** (the in-repo work
those inputs feed), **implementation authorisation** (Phase 1, and only once Phase 0 is accepted against
all of its criteria) and **publication** (the Phase 2 hostname and release gate, which implementation does
not grant). Phase 0 builds no route, including `/about` and the three legal pages: their *content* is a
Phase 0 deliverable, their *implementation* is Phase 1, and their *publication* is later still.

| Routes | Depends on | Gate or blocker |
| --- | --- | --- |
| `GET /` | Registry; an existing verified fixture chosen in Phase 3; claims register | D-4 (claims policy), Phase 3 |
| `GET /procedures`, `GET /verification`, `GET /verification/<slug>`, `GET /documents` | Phase 1 skeletons; registry view layer; Phase 2 headers and cache policy | Phase 3; `/documents` also ADR 0008 for the version contract |
| `GET /cli` | README after the Phase 0 truth pass; footer link | B1, Phase 3 |
| `GET /procedures/<slug>` | Phase 1 accessible skeletons; error model | D-5, D-6, D-7; ADR 0007 |
| `POST /procedures/<slug>`, `POST /procedures/<slug>/document.json` | Phase 1 form path and error model; Phase 2 cache headers | ADR 0007; blocker B7; Phase 1–2 |
| `GET /robots.txt`, `GET /sitemap.xml` | Phase 3 templates; explicit root routes; the URL classes §8.2.3 admits | D-2 for the absolute origin both files use — the sitemap entries and the robots `Sitemap:` line |
| `GET /static/<path>`, `GET /favicon.ico` | Phase 1 asset set; print stylesheet in Phase 6a | Phase 1 |
| `GET /about`, `GET /legal/terms`, `GET /legal/privacy`, `GET /legal/disclaimer` | **Phase 0 supplies the content** (D-1 answered, operator identification and contact route recorded, terms/privacy/disclaimer text approved); **Phase 1 implements the pages** | **D-1**, qualified adviser; content Phase 0, routes Phase 1 |
| `GET /accessibility` | Accessibility statement wording; a dated M4 pass | **D-7**; reserved, returns 404 until then |
| `GET /livez`, `GET /readyz`, `GET /status` | Phase 2 deployment; build metadata; monitoring owner | ADR 0006, D-8; `/status` limited to three fields |
| `POST /api/v1/calc/<slug>`, `GET /api/v1/procedures`, `GET /api/v1/schema/<slug>` | Input contract and versioning; catalogue and schema generation | D-9, D-13, ADR 0008; Phase 4 |
| Legacy `/<old-slug>`, `/<old-slug>/result.json` | The canonical routes above | Phase 1, same change |

### 2.4 Verification status of the reproduced tables

Roadmap §11 Phase 0, acceptance criterion 4: *"The route contract is approved and frozen by a named
person (M6). The evidence is the approval itself: a named reviewer, a date, and the frozen table —
§8.2 of this document, unamended since that review — recorded in the decision record."* The criterion
carries no Phase 1 evidence; that the freeze binds Phase 1 to these URLs is a constraint on Phase 1,
stated in the roadmap's Phase 1 row and in §8.2.5, not a thing Phase 0 can demonstrate.

Three different things are commonly conflated here. **Only the first has happened.**

| # | Level | State | Evidence |
| --- | --- | --- | --- |
| 1 | **Automated textual/structural comparison** of §2.1 and §2.2 against roadmap §8.2.1 and §8.2.2 | **Completed** — both tables match cell for cell, including every method, cache and indexing cell | The script and its output are in §2.5; re-runnable against any checkout |
| 2 | **Human review** of the contract against the product's intent, scope and legal gates, by a named person (M6) | **Pending** — no named reviewer and no review record | None. A review record on the change that carries this contract is the required artefact |
| 3 | **Formal freeze**, and Phase 1 tests referencing only these URLs | **Not declared** — this document freezes nothing | Cannot occur before level 2 |

**Review-path update, 2026-12-17.** Level 2 previously meant review "by a named person (M6)". The owner
has directed that this level be performed as an internal, AI-assisted assessment and that no external
human reviewer be sought; the result is recorded in
[`launch-readiness-and-go-no-go.md`](launch-readiness-and-go-no-go.md) §7. It is a review of the
contract against product intent, scope and the legal gate — and it is **not** a human review, so the
words "reviewed by a named person" no longer describe it. What it establishes today: the implemented
routes match the contract; the cache/indexing obligation holds for every implemented endpoint and for
every unmatched path; the reserved targets take the documented fallback; and one public sentence that
contradicted the contract has been corrected. What it cannot establish while `D-1` and `D-7` are
unanswered is whether the informational and legal rows are right, because those pages do not exist.
**Criterion 4 is therefore "reviewed, not frozen" — still not met as written, and no longer blocked on a
person who will not be appointed.**

Level 1 establishes that the transcription is faithful. It establishes nothing about whether the route
design is right, complete or safe, and it is not approval of any kind.

**Approval still required, stated exactly:** one named person must review this contract against the
product intent, confirm or amend it, and record the confirmation in the review of the change that carries
it. That satisfies **criterion 4** and nothing else: criterion 4 being met is not Phase 0 acceptance and
does not open Phase 1. Phase 1 opens only when all applicable criteria (1–5) are met, the D-1 content is
approved and recorded in [`legal-content-approval.md`](legal-content-approval.md), and Phase 0's
acceptance and the implementation authorisation are recorded as decisions. Until then the contract is
marked `PROPOSED — AWAITING OWNER FREEZE` and the routes remain open to change.

Note for that reviewer: the class column is the part with consequences. A route reclassified out of
*Calculation* would lose the `no-store` / `noindex` obligation; a route reclassified into *Operational*
would acquire the no-clock obligation. The cache and indexing columns are a security statement, not a
performance note.

### 2.5 Reproducing the level-1 comparison

Run from the repository root. It compares both tables cell by cell; it does not interpret them.

```bash
python3 - <<'SCRIPT'
roadmap = open("docs/product/2027_public_product_roadmap.md", encoding="utf-8").read().splitlines()
record = open("docs/product/phase0_decision_record.md", encoding="utf-8").read().splitlines()

def table(lines, header):
    start = lines.index(header)
    rows = []
    for line in lines[start:]:
        if not line.startswith("|"):
            break
        rows.append([cell.strip() for cell in line.strip().strip("|").split("|")])
    return rows

headers = [
    "| Method \u00b7 path | Class | Access | Cache-Control | Indexing | Status \u00b7 phase | Purpose | Source of truth |",
    "| Legacy request (three known slugs) | Response | Canonical target |",
]
for header in headers:
    a, b = table(roadmap, header), table(record, header)
    print(("canonical" if "Method" in header else "legacy"),
          "rows:", len(a), len(b), "identical:", a == b)
SCRIPT
```

Output recorded when this contract was prepared:

```text
canonical rows: 26 26 identical: True
legacy rows: 4 4 identical: True
```

Each table counts its header and separator rows, so 26 = header + separator + 24 route rows, and 4 =
header + separator + 2 redirect rows.

The comparison is textual: it detects a changed cell, a missing route or a reordering. It would **not**
detect a contract that both documents state consistently and that is nevertheless wrong — which is
precisely what level 2 exists for.

### 2.6 Owner design decisions incorporated

| # | Decision | Applied in |
| --- | --- | --- |
| 1 | Procedure URLs use the public web-layer `slug`, not the engine's `procedure_id`; the distinction and the slug's current home defined | Roadmap §8.2 preamble; this record §2.1 |
| 2 | `/robots.txt` and `/sitemap.xml` served at the root by explicit routes, with contents specified | Roadmap §8.2.1, §8.2.3, Phase 3 |
| 3 | Static assets and `/favicon.ico` covered with a safe cache policy | Roadmap §8.2.1, §8.2.3, Phase 1 |
| 4 | Legacy flat URLs permanently redirected with 308, method semantics defined per method and query strings discarded | Roadmap §8.2.2, §8.3 |
| 5 | `POST` for `/api/v1/calc/<slug>`; `GET` for catalogue and schema | Roadmap §8.2.1, Phase 4 |
| 6 | `/cli` retained and linked from the footer | Roadmap §8.2.1, §8.2.4, §8.4 |
| 7 | `/about` and three legal routes kept separate; identification placement pending D-1; content Phase 0, implementation Phase 1 | Roadmap §8.2.1, §8.2.4; this record §2.3 |
| 8 | Conservative caching for public `GET` catalogue and schema, still `noindex`; calculation responses stay `no-store` | Roadmap §8.2.1, §8.2.3 |
| 9 | `/accessibility` reserved, with a six-step amendment process and `no-store` on its 404; no statement before D-7 | Roadmap §8.2.5, §12.2 |
| 10 | `/status` narrowed to release version, schema version and deployment commit — a bound on the field set, not the first content list | Roadmap §8.2.1, §8.2.3 |
| 11 | Verification facts preserved on all three surfaces, with a consistency requirement | Roadmap Phase 3, criterion 9 |
| 12 | Homepage example chosen from an existing verified fixture; none invented | Roadmap Phase 3 |
| 13 | Three legal routes plus a separate `/about`, all Phase 1 | Roadmap §8.2.1 |
| 14 | Cache and indexing defined per `(method, URL)` and applied to every response on the pair; keyed on `(endpoint, policy_method)` — `HEAD` consults the `GET` entry, `OPTIONS` has its own explicit entry rather than inheriting `GET`, and `POST` has its own (roadmap §8.2; refined after the third review's R1). Every registered endpoint has an explicit `OPTIONS` entry carrying `Cache-Control: no-store` and `X-Robots-Tag: noindex`, held in one logical endpoint-policy registry and never inherited, defaulted or substituted; non-inheritance is proved by a structural registry test and an HTTP test, not by a comparison between entries (roadmap §11 Phase 1 criterion 12; refined after the fourth review's F1–F2). The registry, its records and the structural test are **Phase 1 deliverables**, and ADR 0006 records the registry's physical shape and is accepted **before** the registry is implemented (refined after the fifth review's A-2) | Roadmap §8.2, §8.2.3, §11.0, Phase 1 criterion 12, Phase 2 criterion 2, ADR 0006 item 4 |

### 2.7 Open issues this contract still hands to the reviewer

| # | Open issue | Kind | Owner |
| --- | --- | --- | --- |
| 1 | Exact placement of operator identification and contact across `/about` and `/legal/*` | legal — nothing may be invented | **D-1** + qualified adviser |
| 2 | Whether the public accessibility statement may be published, and in which words | legal and editorial | **D-7** |
| 3 | Confirmation of the concrete `max-age` values with the deployment header set | engineering | ADR 0006 in Phase 2 — its deployment-topology part; its registry-shape part is settled in Phase 1, before the registry lands |
| 4 | Selection of the existing fixture used as the `/` worked example | editorial | Phase 3 |
| 5 | The M6 review itself, and the freeze declaration | human review | named reviewer, still unnamed |

### 2.8 Inventory, with the counting rules stated

Four units are counted and they are not interchangeable: a **route row** (one method on one path), a
**path pattern** (a template with converters as `<name>`, counted once however many methods it serves), a
**`(method, pattern)` pair** (the unit policy is defined on), and a **concrete URL** (what a client sends
once real slugs are substituted).

| Measure | Canonical table | Legacy redirects | Total |
| --- | --- | --- | --- |
| Route rows | 24 | 2 | 26 |
| Distinct path patterns | 23 (17 fixed + 6 parameterised) | 2 | **25 patterns** (23 + 2 legacy shapes) |
| `(method, pattern)` pairs | 24 | 3 | 27 |

Two figures here are both 25 and they are different 25s: **25 patterns** includes the two legacy shapes;
**25 concrete URLs** excludes them. The roadmap §8.2.6 uses the same labels.

Concrete URLs: 17 fixed canonical URLs in total — 16 reached by the end of Phase 3 plus the Phase 4
catalogue URL — and 3 per procedure, giving **25 by the end of Phase 3** (one of which, `/accessibility`,
is reserved and returns 404, so 24 are served) and **32 with the Phase 4 API**.

Both totals exclude (1) the `/static/<path>` asset space and (2) the **six concrete legacy URLs** — three
legacy page URLs and three legacy result-download URLs, which exist only to redirect. Including them:
**31** by the end of Phase 3 (25 + 6) and **38** with the API (32 + 6).

The earlier figures in this record — 13 rows, 21 path expressions, "27 or 33 URLs" — are withdrawn: that
table packed several paths into one cell, so the row count was never a route count, and the URL totals
omitted the static asset space, the favicon and the legacy redirects.

---

## 3. Pre-implementation decisions D-1 … D-13

Status vocabulary used here:

- **Open — input required**: the repository cannot supply the answer; only the user can, with a
  qualified adviser for D-1.
- **Open — pending review**: the material that would allow the decision exists, and has to be reviewed
  and accepted by a named person before it counts (D-4).
- **Open — planning selection or policy recorded**: the roadmap commits the plan — the wording
  "decided" or "**Selected:**" in §10.3–§10.5, or a policy stated in §11 or §13 — but no ADR records it
  as an operational decision, nothing implements it and nothing verifies it. §3.1 explains why this
  remains open (D-10, D-11, D-12, D-13).
- **Open — decision pending**: the shape of the decision is described and not yet taken, with no
  selection recorded in the roadmap (D-6).
- **Open — target proposed**: a target is proposed for the project to work to, while the public wording
  it would licence is unapproved (D-7).
- **Open — options recorded, none chosen**: the roadmap states alternatives and selects none (D-5).

**No decision below is approved.** Where the roadmap says "decided" or "Selected", that describes its
plan. It does not describe an approved or implemented system.

| ID | Decision (roadmap meaning) | Status | Owner | Feeds / dependency |
| --- | --- | --- | --- | --- |
| **D-1** | Who operates the service, in which legal form and jurisdiction; who supplies the required identification and legal pages | **Open — input required.** User input **and** qualified legal review are both required; no operator, entity, address, jurisdiction or contact route exists in the repository | **Unresolved** — not established by repository evidence | Phase 0; blocks `/about` and all three `/legal/*` routes, the footer and the privacy notice; settles U-1, U-2, U-10 |
| **D-2** | Domain and public name | **Open — input required.** User decision; no domain, hostname or public product name is recorded anywhere. **A Phase 0 precondition, not an exit test of its own:** Phase 0 publishes nothing, so no criterion checks a canonical origin; the requirement is that the owner records the answer here, and the first criterion that consumes it is Phase 3's sitemap (M2) | **Unresolved** | Phase 0 (precondition); blocks canonical URLs, `sitemap.xml` absolute URLs, TLS, contact address; affects CR-W-03 and the header wordmark |
| **D-3** | Hosting platform and region, and who holds the account | **Open — input required.** User decision | **Unresolved** | Phase 2; determines the deploy job, the data-protection analysis and the rollback mechanism; ADR 0006 |
| **D-4** | The public claims register: which sentences about capability may appear, and the exact wording for withheld finality | **Open — pending review.** The register now exists as a draft ([`claims_register.md`](claims_register.md)); that draft is not approval, and approval of it *is* the decision | **Unresolved** — this is the decision's own owner question | Phase 0, Phase 3; gates every public sentence; G-DOC keeps it current |
| **D-5** | Decimal separator policy: point only with guidance, or a text field accepting comma with an explicit normalisation and grouping-separator rule | **Open — options recorded, none chosen.** The roadmap states two options and selects neither | **Unresolved** | Phase 1; changes the form contract, the parser and the error text; affects U-4 |
| **D-6** | Error model and focus management (summary with links, `aria-describedby`, title prefix, focus targets) | **Open — decision pending.** The GOV.UK-derived pattern is described, not decided | **Unresolved** | Phase 1 via **ADR 0007**; determines the form state object and every form template |
| **D-7** | Accessibility target and the wording of the public statement (WCAG 2.2 AA as an engineering target, known gaps listed) | **Open — target proposed.** WCAG 2.2 AA is proposed as an **engineering target**; the public wording is unapproved. No conformance claim is made or permitted (CR-X-02) | **Unresolved** | Phase 0, Phase 1; settles U-3 with legal review; gates the accessibility statement |
| **D-8** | Monitoring owner, alert channel and acceptable unavailability | **Open — input required** | **Unresolved** | Phase 2; determines whether a status page, a rota or a mailbox is right |
| **D-9** | Whether the JSON API is public at launch, and its limits | **Open — input required** | **Unresolved** | Phase 2, Phase 4; determines whether Phase 4 is on the critical path |
| **D-10** | Rate-limit model: edge limit plus per-process backstop, single `gthread` process | **Open — planning selection or policy recorded.** The roadmap states the model as decided — §10.4 is titled "Rate-limit model (decided)" and opens "**Selected:**"; §13.4 rejects Redis — and §13.2 still lists D-10 among the decisions to settle before its phase. What is **not** settled: no ADR records it, nothing is implemented, no measured requirement exists, and the process/thread counts and edge parameters are unset | **Unresolved** | Phase 2 via **ADR 0006**, which must adopt or supersede the selection and fix the operational parameters; determines deployment shape and the honesty of published limits; affects U-6 |
| **D-11** | HTTP status semantics: 200 for re-rendered invalid HTML forms, 422 for API semantic failures, 400 only for malformed requests | **Open — planning selection or policy recorded** (roadmap §10.3 states it as a decision). **Not implemented.** The current code returns **400** for invalid HTML form input (`src/stratalab/web/app.py:218`) and **400** for an unreadable JSON-download form, and **409** when the engine produces no result (`app.py:254`) | **Unresolved** | Phase 1 via **ADR 0007**, then Phase 2, Phase 4; governs every route, test and monitor |
| **D-12** | CSP strategy, including the SVG styling approach (presentation attributes, no `unsafe-inline`) | **Open — planning selection or policy recorded** (roadmap §5.4 and §9.5 state the approach as chosen). Not implemented: `chart.py:324-333` still emits an inline `<style>` block and no CSP header is set anywhere | **Unresolved** | Phase 1 (SVG attributes) and Phase 2 (headers); the header set belongs in ADR 0006, the SVG approach in Phase 1. The roadmap assigns no separate ADR to this decision |
| **D-13** | Input unknown-field policy (reject with a diagnostic) and `schema_version` default behaviour | **Open — planning selection or policy recorded** (roadmap §11 Phase 4, risk R16). Not implemented; unknown keys are currently ignored by the procedures | **Unresolved** | Phase 4 via **ADR 0008**; governs the input contract and the compatibility promise |

### 3.1 Why "decided" in the roadmap is still open here

Three levels, in order. A decision is closed only at level 3.

| Level | What it means | Where it is recorded | State for D-10 |
| --- | --- | --- | --- |
| **L1 — planning selection** | The roadmap commits the plan to one approach, saying "decided" or "**Selected:**" and rejecting the alternatives in §13.4 | `2027_public_product_roadmap.md` §10.3–§10.5, §13 | **Recorded.** §10.4 is titled "Rate-limit model (decided)" and opens "**Selected:** edge limit + per-process backstop, one `gthread` process"; §13.4 rejects Redis |
| **L2 — operational decision** | An ADR records the decision with the parameters an operator needs: counts, values, failure behaviour, and what is accepted as a known limitation | ADR 0006 — not written | **Not recorded** |
| **L3 — implemented and verified** | The code implements it and a named test or deployment check proves it | Code + M1/M5 evidence | **Not done.** No limiter exists and nothing is deployed |

What follows for D-10 specifically:

- The roadmap's selection is **not downgraded** by this record. §10.4 says "decided", and that is what
  the roadmap decided; it is reproduced as such.
- It is **not upgraded** either. A plan cannot approve an operational control, and §13.2 lists D-10
  itself among the decisions that "must be settled before the dependent phase starts" — so the
  roadmap does not treat its own L1 selection as sufficient to open Phase 2.
- What ADR 0006 must settle: adopt or supersede the selection; fix the process and thread counts and
  the edge limit values; record the restart-reset behaviour as an accepted limitation or not; state how
  a published limit relates to the effective one when the configuration changes; and name who operates
  the edge rule (D-3, D-8).
- **No rate limiting is implemented by this package**, and nothing here approves one.

### 3.2 What is deliberately not in this table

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
| P0-B8 | No legal or about text exists, and D-1 is unanswered | decision + legal | Nothing can be drafted without D-1 and a qualified adviser, and a placeholder must not be presented as a legally sufficient page. The four pages are Phase 1 deliverables; what blocks Phase 0 is the content, not the routing |
| P0-B9 | The `DISCLAIMER.md` text is not approved for publication | review | Approval needs the adviser D-1 will appoint. Linking it from every page is a Phase 1 change, so the Phase 0 criterion is about the text, not the link |
| P0-B10 | Three claim corrections are outstanding in public text: CR-R-13 (sieve example numbers with no recorded derivation), CR-W-04 ("Version 1" on the start page, ambiguous against package version `0.1.0`), CR-W-06 ("the engine, not the form" overstates the code) | copy | Documented in the register; the edits are Phase 0 copy changes, not made here |
| P0-B11 | Legal sufficiency of `DISCLAIMER.md` for a public service unassessed | legal | Requires the adviser that D-1 will appoint |

None of these is a defect in this package. Each is an input the repository cannot supply.

---

## 6. Phase 0 acceptance criteria — current state

Reproduced from roadmap §11 Phase 0 **as revised by this revision**: the criteria are about *content and
documents*, because Phase 0 builds no route. **No criterion is met: four are not met and the fifth is
partially met.** A draft document is not a met criterion, and nothing below is upgraded because a draft
exists. Criteria 2 and 3 now have an evidence artefact — [`legal-content-approval.md`](legal-content-approval.md)
— and that artefact is empty of approvals, so the two criteria are still not met, and are now *testably*
not met rather than merely unapproved.

| # | Criterion | Method | State |
| --- | --- | --- | --- |
| 1 | No public text claims a capability, standard relationship or engineering status not recorded in a contract, the registry or the claims register | M6, M2 | **Met in substance, not approved** — the three claims `P0-B10` named and the footer claim `CR-W-03` were corrected in `c1387ba`; the register's rows now describe the shipped text. The criterion's approval step (`D-4`) has not happened |
| 2 | The disclaimer text is approved for publication, and §8.2.4 records where its link appears on each page type | M6, M2 | **Not met** — the approval record has no row for `DISCLAIMER.md` beyond the pending one: no review reference, no approval and no hash. No page is required by this criterion |
| 3 | The legal and about content set is supplied and approved — D-1 answered, identification and contact route recorded, terms, privacy and disclaimer text reviewed | M6, M2 | **Not met** — D-1 is unanswered and no content document exists, so the approval record's four rows are all `not supplied`. This is a content criterion; Phase 0 implements no page |
| 4 | The route contract is approved and frozen by a named person, with the reviewer, the date and the unamended frozen table recorded | M6 | **Not met** — the table is proposed and unreviewed; that its transcription matches roadmap §8.2 has been checked and recorded (§2.4), which is not a review. No Phase 1 artefact is required for this criterion |
| 5 | The claims register exists and covers every public sentence class | M6 | **Partially met** — the draft exists and covers README, templates, footer, disclaimer and proposed claims; review has not happened |

---

## 7. Observations and cross-reference corrections

Three items were recorded while reproducing the tables. **Two are historical observations, left standing
in the roadmap and recorded here for whoever reviews them**; the third was a cross-reference slip that
has since been corrected in both documents. Nothing in this section is a review, an approval or a
freeze, and correcting a cross-reference does not settle the question behind it.

- **Corrected in the latest pass:** item 1 (the Phase 5 `U-2` / `U-10` slip). The correction is
  recorded in the roadmap's Appendix A.8 (`R6`) and in the roadmap itself at §11.10; this record does
  not thereby acquire an opinion on publisher access, which remains **U-10** and unresolved.
- **Historical observations, left standing:** items 2 and 3. Item 2 was resolved by agreement between
  the two documents rather than by a correction to one of them, and is marked as such; item 3 is a
  property of the plan, not a defect to correct.

The route contract itself was changed in both documents together — first by the owner's instruction
(§2.6), then by the corrections five independent reviews required (roadmap Appendix A.6, then A.7, then A.8,
then A.9, then A.10).

1. **§11.10 Phase 5 dependency — corrected.** The dependency map listed "publisher access (U-2)", but
   in §14.3 publisher access is **U-10**; U-2 is the German-identification / GDPR assumption. It was a
   cross-reference slip, fixed in §11.10 of the roadmap in the latest pass (roadmap Appendix A.8, `R6`).
   The Phase 5 gate itself is unchanged and unambiguous: without publisher access the two editions stay
   `not_verified`.
2. **§11 Phase 0 dependencies vs §11.10 — now resolved in both documents.** §11 names D-1, D-2, D-4,
   D-7 **and D-11**; §11.10 lists D-1, D-2, D-4, D-7. The roadmap now states that D-1, D-2, D-4 and D-7
   are **preconditions** recorded as resolved in §3 of this record, and that D-11 belongs to ADR 0007,
   which Phase 1 drafts — so the two tables agree and neither reading is left implicit.
3. **D-11 is a proposal, not the current behaviour.** `app.py:218` returns 400 for invalid form input
   today; the roadmap proposes 200 for the HTML route. Nothing in this package implements the change,
   and no page should describe the 200 behaviour as current.

---

## 8. Sign-off

**Five responsibilities, and none of them is another.** They exist so that a later reader cannot mistake
one for another: an adviser's review is not a product approval, the route reviewer's confirmation is not a
legal opinion, and implementation authorisation is not publication permission.

| # | Responsibility | Who holds it | What it authorises | State |
| --- | --- | --- | --- | --- |
| 1 | **Content supplier** | the owner, once D-1 is answered | nothing on its own — supplies operator facts and the draft text | **Not supplied** |
| 2 | **Qualified legal adviser** | unresolved; named by the owner | advice on legal accuracy and jurisdiction-specific requirements, recorded by reference | **No adviser identified; no review exists** |
| 3 | **Product approver** | the human StrataLab Product Owner | approval of the exact content version for publication, by hash | **No approval exists** |
| 4 | **Implementation authority** | the Product Owner, at Phase 0 acceptance | the first change that creates a route | **Not granted** |
| 5 | **Publication authority** | the Product Owner, at the Phase 2 release gate | making a route reachable on a public hostname | **Not reached** |

The evidence artefact for responsibilities 1–3 is [`legal-content-approval.md`](legal-content-approval.md):
it is a **pending template** that records no supplier, no adviser, no approval, no date and no hash, and
it must not be filled in until those acts actually happen. Responsibility 4 is recorded in this section
when Phase 0 is accepted; responsibility 5 is recorded at the release gate in Phase 2. None of the five is
exercised by merging a pull request, by reviewing this record, or by any entry in Appendix A of the
roadmap.

| Role | Required action | Name | Date | Evidence |
| --- | --- | --- | --- | --- |
| Route-table reviewer (M6) | Confirm or amend the table against §8.2 | *unresolved* | — | — |
| Claims-register reviewer (D-4) | Line-by-line review of every claim row | *unresolved* | — | — |
| Decision holder (D-1, D-2) | Supply operator, legal form, jurisdiction, domain, name | *unresolved* | — | — |
| Legal reviewer (D-1) | Advise on provider identification, privacy notice, terms, EAA scope | *unresolved* | — | — |
| Content approver (criteria 2–3) | Approve the exact content version for publication, and sign the hash of each document | *unresolved* | — | [`legal-content-approval.md`](legal-content-approval.md) — pending, empty |
| Phase 0 acceptance (criterion 4 is not this) | Record that criteria 1–5 are met and authorise implementation | *unresolved* | — | this section, when it exists |

**This package is a preparation package.** It is not Phase 0 approval, not a route freeze, and not
authorisation to begin Phase 1.
