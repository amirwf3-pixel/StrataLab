# M6 review package — canonical route contract and web access policy

> **Status of this document:** a review package prepared for a human M6 reviewer. It is **not** a
> review, **not** an approval, **not** a decision and **not** a freeze. It records what the repository
> says at one commit and nothing more. No reviewer has been named and no human has reviewed it.
>
> **Prepared:** 2026-12-17T15:58Z by the Arena execution agent (an AI agent), from the repository at
> the source commit below. The package is unreviewed documentation; it grants nothing and closes
> nothing.
>
> **Status snapshot at the source commit:** M6 is **pending**; Phase 0 is **incomplete** (criteria 1–4
> *not met*, criterion 5 *partially met*); Phase 1 is **unauthorised**; ADRs `0006`–`0009` are all
> `proposed — decision pending` with owners unresolved; the `v0.1.0` tag and release are unchanged.
>
> **Review-path update, 2026-12-17 (after this package was prepared).** The Product Owner has directed
> that the M6 review be performed as an **internal, AI-assisted assessment** by the project manager and
> the Arena agent, and that **no external human reviewer be sought**. This package is unchanged by that
> direction: it remains a review package, not a review, and the reviewer it was addressed to will not be
> appointed. The route-contract examination the owner's direction calls for is recorded in
> [`launch-readiness-and-go-no-go.md`](launch-readiness-and-go-no-go.md) §7, with its limits and its
> incompleteness stated there. Nothing in this package is approved, accepted or frozen, the contract
> marker has become `PROPOSED — AWAITING OWNER FREEZE`, and Phase 0 remains incomplete.

## 1. Identification and provenance

| Item | Value |
| --- | --- |
| Repository | `amirwf3-pixel/StrataLab` |
| Pull request | **#3** — open, **draft**, unmerged |
| Branch | `arena/ee58377d-stratalab` |
| Base commit | `770e4ba7b834b75bfa647a9a503cd6f7472452d3` |
| Source commit (HEAD when the package was prepared) | `263d2030cf5f447b9aabc515d4bbd7d62286b52b` |
| Package prepared | 2026-12-17T15:58Z |
| Package file | `docs/product/m6-route-contract-review-package.md` (this file) |

Sources consulted at the source commit:

- `docs/product/2027_public_product_roadmap.md` — §8.2 (route decision), §8.2.1 (canonical contract),
  §8.2.2 (legacy redirects), §8.2.3 (class obligations), §8.2.5 (amendment process), §8.2.6 (inventory),
  §11.0 (ADR scheduling rule), §11 Phase 0, Phase 1 and Phase 2, §11.9, §11.10, Appendix A.5–A.10.
- `docs/product/phase0_decision_record.md` — §2.1 (transcribed contract and method semantics), §2.2
  (legacy redirects), §2.3, §2.6 (owner design decisions), §2.7 (open issues), §2.8 (inventory),
  §6 (Phase 0 criterion status).
- `docs/adr/0006-deployment-topology.md`, `docs/adr/0007-error-model-and-status-codes.md`,
  `docs/adr/0008-api-and-input-schema.md`, `docs/adr/0009-pdf-pipeline.md`.
- `src/stratalab/web/app.py` (read, not executed).
- Git history and GitHub Actions run records for the commits named in §13.

The reviewer should review the **contract at the source commit**, not this package. This file is a
convenience index of what the repository already says; if the package and a source document disagree,
the source document governs and the disagreement should be recorded as a correction.

## 2. Purpose and exact scope of M6

M6 is the named-human review of the documented route contract and the web access policy attached to it.
The reviewer is asked to judge whether the documented design is fit for the stated purpose and scope
before any of its proposals becomes the basis of implementation. M6 does not review code, deployment or
legal text, and it is not the gate for any of them (§17).

In scope, for this review:

1. Completeness and internal consistency of the canonical route table.
2. Whether paths and HTTP methods match the behaviour the contract describes.
3. The separation of `GET`, `HEAD`, `OPTIONS` and `POST`.
4. The `Cache-Control` and `X-Robots-Tag` policy, per matched endpoint and for unmatched responses.
5. Legacy paths and their redirects.
6. The distinction between matched and unmatched responses, in particular `404` and `405`.
7. The policy that prevents inappropriate indexing.
8. Whether the route table is consistent with the Phase 0 / Phase 1 / Phase 2 / Phase 3 split.
9. Adequacy of the proposed endpoint-policy registry contract and of the two tests that must prove it.
10. Consistency between the roadmap, the Phase 0 decision record and ADRs `0006`–`0009`.

Out of scope: legal approval, operator identity, pricing or commercial decisions, accessibility
conformance testing, security testing of a deployed service, and any implementation review. See §17.

## 3. Verified canonical route-table counts

Counted from the canonical table in roadmap §8.2.1 (reproduced cell-for-cell in decision record §2.1).

| Measure | Count | Note |
| --- | --- | --- |
| Canonical route rows | **24** | one row per `(method, path)` pair |
| Distinct route patterns | **23** | 17 fixed + 6 parameterised |
| Fixed patterns | **17** | no converter in the path |
| Parameterised patterns | **6** | `<slug>` and `<path>` converters |
| `GET` rows | **21** | |
| `POST` rows | **3** | `POST /procedures/<slug>`, `POST /procedures/<slug>/document.json`, `POST /api/v1/calc/<slug>` |
| Rows whose status is Phase 0 | **0** | no canonical row is scheduled for Phase 0 |
| Legacy path/method pairs | **3** | `GET /<old-slug>`, `POST /<old-slug>`, `POST /<old-slug>/result.json` |

Counting rules, as the roadmap states them (§8.2.6, decision record §2.8): a **route row** is one
method on one path; a **path pattern** counts a converter template once however many methods it serves;
a **`(method, pattern)` pair** is the unit the policy is defined on and equals the row count here; a
**concrete URL** is what a client sends once real slugs are substituted.

Concrete-URL totals, also from §8.2.6: **25 concrete URLs by the end of Phase 3**, one of which
(`/accessibility`) is reserved and returns `404`, so 24 are served; **32** with the Phase 4 API; **31**
and **38** respectively once the six concrete legacy URLs are included. The two different 25s (25
patterns including the two legacy shapes; 25 concrete URLs excluding them) are labelled in §8.2.6.

## 4. Route-table status versus implemented URL rules

The canonical table's **Status · phase** column is a design schedule, not an inventory of running code:

- **Implemented** — the route exists in the codebase today.
- **Target — Phase N** — the design direction the owner selected, not yet built.
- **Reserved** — the URL is allocated by a recorded amendment but no URL rule and no endpoint exists;
  a request is an unmatched `404` under the §8.2 fallback.

Exactly **two** canonical rows carry *Implemented* (`GET /` and `GET /static/<path>`); the remaining
22 are targets or reserved. The code, however, also serves the three legacy flat URLs listed in §5,
which are **not** canonical rows — they are the old URLs that Phase 1 retires. Comparing the number of
canonical rows marked *Implemented* with the number of URL rules in the application is therefore
meaningless, and neither number is a measure of readiness.

## 5. Currently implemented URL rules and handlers

Read from `src/stratalab/web/app.py` at the source commit. This is a **source reading**, not a runtime
inspection: no Flask application was started and no request was sent in preparing this package.

| URL rule | Methods | Where | Kind |
| --- | --- | --- | --- |
| `/` | `GET` | `@app.get("/")`, `app.py:189` | canonical row marked *Implemented* |
| `/static/<path:filename>` | `GET` | framework mount created by `Flask(__name__)` (`app.py:185`) over `web/static/` | framework default mount; canonical row `GET /static/<path>` marks the *policy* as a Phase 1 target |
| `/<slug>` | `GET`, `POST` | `@app.route("/<slug>", methods=["GET", "POST"])`, `app.py:201` | legacy flat URL (§8.2.2) |
| `/<slug>/result.json` | `POST` | `@app.post("/<slug>/result.json")`, `app.py:223` | legacy flat URL (§8.2.2) |
| — | — | `@app.errorhandler(404)`, `app.py:268` | the only error handler; no handler for `400`, `405`, `413`, `429` or `500` |

`MAX_CONTENT_LENGTH` is set to 1 MiB (`app.py:186`); there are no other limits, no header set, no
`after_request` hook, no rate limiter, no logging policy and no health endpoints in the code today.

## 6. The reserved `GET /accessibility` row

The canonical table contains a row `GET /accessibility` whose status reads **"Reserved — no URL rule;
not implemented"**. It is an allocated placeholder:

- It is **counted** in the 24 canonical rows and in the 25 concrete URLs, but it is **not** an
  implemented endpoint and **not** a URL rule in the application.
- No URL rule and no endpoint exists for the path before its §8.2.5 amendment, so a request to it is
  **unmatched**: it takes the §8.2 fallback and is governed by no endpoint's registry entry.
- While it returns `404` it therefore carries the fallback policy — `Cache-Control: no-store` and
  `X-Robots-Tag: noindex` — not the `Informational` policy; once published under §8.2.5 it becomes
  indexable at `public, max-age=300`.
- No accessibility statement may be published before **D-7** is answered and approved; nothing in these
  documents claims an accessibility conformance result.

## 7. Phase 1 plan for the three legacy flat URLs

The contract retires the old URLs rather than reusing them (roadmap §8.2.2, decision record §2.2):

| Legacy request | Response | Canonical target |
| --- | --- | --- |
| `GET /<old-slug>`, `POST /<old-slug>` | `308 Permanent Redirect` | `GET`, `POST /procedures/<slug>` |
| `POST /<old-slug>/result.json` | `308 Permanent Redirect` | `POST /procedures/<slug>/document.json` |

Documented properties: the redirect is `308` because it preserves method and body; the `Location`
discards any query string (a requirement with a regression test); `HEAD` on a legacy path follows `GET`
and returns the same `308`; the redirect response sets `Cache-Control: public, max-age=3600` and sets
**no** `X-Robots-Tag`; both values are **proposed defaults** for ADR 0006 to adopt or change.

**This migration has not been implemented.** The roadmap binds it to Phase 1 — "Introduced in Phase 1,
in the same change as the canonical routes" — and the application at the source commit still serves the
three flat URLs directly (§5). No redirect exists in the code today.

## 8. HTTP method and `Allow` contracts

The canonical table lists the methods that serve content; the framework's own conventions then apply,
and Phase 1 asserts them rather than assuming them (roadmap §8.2.1, decision record §2.1):

| Path shape | Methods served | `Allow` set on a matched automatic `OPTIONS` |
| --- | --- | --- |
| `GET`-only | `GET` (+ automatic `HEAD`, `OPTIONS`) | {`GET`, `HEAD`, `OPTIONS`} |
| `POST`-only | `POST` (+ automatic `OPTIONS`) | {`OPTIONS`, `POST`} |
| `GET`+`POST` | `GET`, `POST` (+ automatic `HEAD`, `OPTIONS`) | {`GET`, `HEAD`, `OPTIONS`, `POST`} |

- `HEAD` is **not** served on a `POST`-only path: a `HEAD` there is a `405` like any other unaccepted
  method, and it must never appear in that path's `Allow` set.
- `Allow` is compared as a normalized **set**, never as a literal string: neither Flask nor Werkzeug
  promises an ordering.
- Three concepts are distinguished and none is inferred from another: the methods a **URL rule serves**
  (the table rows); the `OPTIONS` and `HEAD` responses the **framework generates automatically**
  (version-dependent behaviour, not routes in this contract); and the **policy method** the registry is
  keyed on. Mapping: `GET` consults the `GET` entry, an automatic `HEAD` consults the same `GET` entry,
  an automatic `OPTIONS` consults the endpoint's own `OPTIONS` entry, a `POST` consults its `POST` entry.
- The three sets above are the whole of this contract's inventory; the claim is bounded by the table and
  makes no statement about path shapes the contract does not define.

## 9. `OPTIONS` policy for every registered endpoint

Fixed by the proposed policy, with no per-endpoint exception (roadmap §8.2):

- Every registered endpoint — `GET`-only, `POST`-only or `GET`+`POST` — carries an **explicit
  `(endpoint, OPTIONS)` entry** holding exactly `Cache-Control: no-store` and `X-Robots-Tag: noindex`.
- The entry is never derived from the `GET` entry, never inherited from it, never synthesized by a
  lookup fallback, and never supplied by a default the endpoint's record does not contain. A shared
  constant that fills every record's entry is compatible; a record that omits the entry is not.
- No `OPTIONS` response is described as indexable anywhere in the contract.

Two future tests, required by Phase 1 criterion (12) and restated in Phase 2 criterion (2):

1. **Structural registry test.** It enumerates endpoints from the registry's own records, cross-checks
   that enumeration against the phase's route inventory, and inspects each record for its explicit
   `OPTIONS` entry with exactly the two values. It fails when the entry is missing, inherited,
   fallback-generated or defaulted, and — stated explicitly in the criterion — **it fails while no
   registry exists**. It does not skip.
2. **HTTP behaviour test.** It sends an automatic `OPTIONS` to a representative `GET`-only, `POST`-only
   and `GET`+`POST` endpoint, asserts both headers on each response, and asserts that none carries the
   endpoint's `GET` or `POST` policy.

**Neither substitutes for the other.** The structural test inspects the registry itself, so it cannot
pass because HTTP responses happen to carry the right headers; the HTTP test proves effective response
behaviour only.

**No registry exists in the repository today.** The only cache header in the codebase is `no-store` on
the JSON download (`app.py:262-265`). Both tests are requirements, not results.

## 10. Legacy `OPTIONS` behaviour

A legacy path's URL rule exists, so its automatic `OPTIONS` is a **matched** response, not the §8.2
fallback (roadmap §8.2.2, decision record §2.2):

- It returns `200`, is not redirected, and carries an `Allow` set of {`GET`, `HEAD`, `POST`, `OPTIONS`}.
- It consults **that legacy endpoint's own explicit `OPTIONS` entry** and carries
  `Cache-Control: no-store` and `X-Robots-Tag: noindex`, like every other endpoint.
- It does **not** inherit the legacy `GET` policy and **must not** carry `public, max-age=3600`; that
  value governs the `308` redirect response only.
- The redirect's proposed policy itself is unchanged by this rule.

## 11. Unmatched fallback behaviour

Responses produced with **no matched endpoint** — `request.endpoint` and `request.url_rule` both `None`
— take the fallback and are governed by no endpoint's entry (roadmap §8.2, Phase 2 criterion (2)):

- The condition selects the fallback, not the status code: the named cases are a `404` for a path no
  rule matches and a `405` for a method the path does not accept, and any other response returned
  before dispatch on such a path is unmatched too.
- Every such response carries `Cache-Control: no-store` and `X-Robots-Tag: noindex`.
- The `405`'s `Allow` set is re-derived from the URL map, never from `request.endpoint`.
- The two statuses are kept distinct: `404` means no rule matches the path, `405` means the path's rule
  does not accept the method. A test that keyed the fallback on the status code would never fire.
- Matched `304` responses and error responses raised **inside** a matched view (`400`, `404`, `409`,
  `413`, `429`, `500`) are matched, and carry their endpoint entry's headers, not the fallback.

## 12. Registry deliverable and the ADR 0006 dependency

- The **endpoint-policy registry** is a **Phase 1 deliverable**, listed in the Phase 1 required
  repository changes together with its per-endpoint records, its explicit `GET`/`POST`/`OPTIONS` entries
  and a structural test (`tests/web/test_web_policy_registry.py` in the roadmap's plan).
- **ADR 0006** records the registry's physical shape and data structure, and must be **accepted before
  the registry is implemented**; its broader deployment-topology decisions remain Phase 2 gates
  (roadmap §8.2, §11.0, §11 Phase 1 and Phase 2, §11.10, ADR 0006 "Roadmap slot").
- At the source commit ADR 0006 is `proposed — decision pending`, a stub with no option selected, and
  its owner is "unresolved — not established by repository evidence".
- ADRs `0007`, `0008` and `0009` are also `proposed — decision pending`, dated 2026-12-17, owners
  unresolved. None of the four has been accepted.
- **No registry is implemented, and nothing in these documents claims one is.**

## 13. Evidence history

Corrections already applied on this branch, each with its commit:

| Evidence | Commit | Scope |
| --- | --- | --- |
| `Allow` correction for `POST`-only paths; registry/ADR sequencing; legacy `OPTIONS` policy | `7484569` | A-1, A-2, A-3 across roadmap §8.2, §8.2.1, §8.2.2, §11.0, Phase 1/2, §11.9, §11.10, ADR 0006 and decision record §2.1/§2.2/§2.6 |
| Creation-date correction | `835afc5` | ADRs `0007`–`0009` date lines: 2026-12-16 → 2026-12-17, on the evidence of their creation commit `eac3c67` (2026-12-17T11:32:25Z) |
| Stale cross-reference correction | `263d203` | ADR 0006 date line and roadmap Appendix A.10 closure note |

Continuous integration at `263d203`:

| Run | Event | Jobs | Result |
| --- | --- | --- | --- |
| `50093079441` | `push` | Python 3.11, 3.12, 3.13 | all **success** |
| `50093093555` | `pull_request` | Python 3.11, 3.12, 3.13 | all **success** |

The CI jobs install the package with its dev extras and run `ruff check .`, `ruff format --check .`,
`mypy src`, `pytest --cov`, plus CLI and interface smoke steps. They are green at `263d203`, the head
this package is prepared against.

## 14. Evidence limitations

- **No runtime verification was performed for this package.** No Flask application was started, no
  request was sent, and no header was observed. The implemented-route table in §5 is a source reading.
- The `Cache-Control: no-cache` / `ETag` behaviour of the framework's static mount is documented in
  roadmap §3.3 as an earlier observation (Flask 3.1.3 test client); it was **not** re-observed here.
- **No security review, no accessibility review and no legal review** has been performed, and none is
  implied by CI passing.
- **CI green is not human approval.** It shows that linting, typing, tests and smoke steps pass for a
  documentation-only change; it says nothing about whether the contract is a good design.
- **No human has reviewed this package.** The reviewer fields in §16 are blank by design.
- The package does not claim that any proposed policy is implemented. Where the contract says "must",
  read "is required of a future implementation".

## 15. Reviewer decision

The reviewer records exactly one outcome, with reasons. The three options are those the project uses:

**A. Accept** — the documented route table and policies are acceptable for the stated purpose and
scope, with no required corrections.

**B. Accept with corrections** — the design is acceptable in substance, but named corrections are
required before final acceptance. Each correction must record its exact location (file and section) and
its acceptance criterion.

**C. Reject** — the design is not acceptable in its current state. The technical reasons and the
corrections required must be recorded.

A conditional acceptance is **not** full approval and is **not** authorisation to start Phase 1: Phase 1
opens only when Phase 0 is accepted against criteria 1–5 with the D-1 content approved and recorded, and
an implementation authorisation is recorded (roadmap §11 Phase 1 dependencies).

## 16. Human review record — to be completed only by the responsible reviewer

Nothing in this section may be completed by an AI agent, by Arena, or on the reviewer's behalf. Blank
fields are intentional; a completed section is the only evidence that M6 happened.

| Field | Value |
| --- | --- |
| Reviewer name | |
| Role or qualification relevant to this review | |
| Review date | |
| Decision (A / B / C) | |
| Reasons and explanation | |
| Required corrections (location and acceptance criterion for each) | |
| Exact commit reviewed | |
| Reviewer's final sign-off | |

## 17. M6 closure criteria and separation from other gates

M6 is **closed** only when all five hold:

1. A named human reviewer is identified.
2. The exact document version and commit reviewed are recorded.
3. The review outcome is recorded.
4. Any required corrections are completed **and re-reviewed**.
5. The final decision and its evidence are recorded in the project's documents, at a commit that can be
   cited.

Until then, and at the source commit of this package:

- **M6: pending.** No reviewer is named; decision record §2.7 item 5 still reads "named reviewer, still
  unnamed", and no M6 review record exists in `docs/` (the `docs/verification/` files are
  engineering test reports, not a review of this contract).
- **Phase 0: incomplete.** Criteria 1–4 are *not met*, criterion 5 is *partially met*
  (decision record §6). Criterion 4 — the contract approved and frozen by a named person — requires
  exactly this review plus its recorded outcome.
- **Phase 1: unauthorised.** No implementation authorisation is recorded.
- **ADR `0006`–`0009`: `proposed — decision pending`**, owners unresolved.
- **PR #3: draft, open, unmerged.** It stays that way unless an independent, explicit authorisation
  says otherwise.
- **D-1…D-13 and U-1…U-12**: unchanged (decision record §3, §4).
- **`v0.1.0`**: tag `035e9737e864dddcad4cc2ab1383b0e769f2bd55`, release published 2026-12-16T21:20:51Z,
  prerelease — unchanged.

Gates that M6 does **not** satisfy, each with its own decision and evidence:

| Gate | What it needs | State at the source commit |
| --- | --- | --- |
| Legal identity and publication | D-1 answered; operator identification; terms, privacy, disclaimer approved by a qualified adviser | Open — nothing invented, nothing approved |
| Phase 0 completion | Criteria 1–5 met, evidence recorded | Incomplete |
| Phase 1 authorisation | Phase 0 accepted plus a recorded implementation authorisation | Not granted |
| ADR acceptance | Each ADR reviewed and accepted as a document (M6), with the decision recorded | None accepted |
| Public release readiness | Blockers B1–B14 of roadmap §12.1 | Not met |
| Deployment and operational readiness | Phase 2 work, ADR 0006 accepted for its deployment-topology part | Not started |

**In one line:** this package asks a named human whether the documented route contract and web access
policy are acceptable for the stated scope. It does not ask them to approve the product, the
deployment, the legal position, Phase 0 or Phase 1.
