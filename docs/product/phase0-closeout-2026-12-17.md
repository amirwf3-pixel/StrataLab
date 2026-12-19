# Phase 0 closeout pass — 2026-12-17

**Status: internal. One documentation pass against the launch-gate ledger. No gate is closed, waived or
re-classified, no owner decision is recorded, and the verdict remains NO-GO.** This document exists so
that the next reader can see, in one place, what the closeout pass added, what it could not touch, and
exactly whose act each remaining row needs.

| Field | Value |
| --- | --- |
| Date | 2026-12-17 |
| `main` at the start of the pass | `3a462e7815cd4c4a9e29235137edf7c1edd12ef4` (merge of PR #7) |
| Authoritative ledger | [`launch-gate-reconciliation.md`](launch-gate-reconciliation.md) — unchanged by this pass except for a pointer to this file |
| Verdict | **NO-GO**, unchanged. A closeout pass does not produce a GO; only the evidence for each gate plus the owner's launch authorisation does |
| Change class | documentation only. No code, test, calculation, target, legal text, governance decision or deployment configuration was changed |

### Dated note — 2026-12-19: subsequent M3 evidence

The historical gate table above is retained as the state recorded on 2026-12-17. M3 automated browser verification was subsequently completed through PR #11: CI run `50508874050` used Playwright 1.66.1 with Chromium 161.0.8219.4 and Firefox 162.0.1, with 21 tests passed in each browser; responsive widths 360, 768 and 1280 CSS pixels were tested, including DPR 2. **M4 screen-reader/manual assistive-technology testing remains NOT PERFORMED.** This later evidence does not change any gate classification or the NO-GO verdict. See [`m3-browser-run-2026-12-19.md`](../verification/m3-browser-run-2026-12-19.md).

## 1. What this pass added, and what each artefact can and cannot do

| Artefact | What it is | What it is not | Gate it helps |
| --- | --- | --- | --- |
| [`legal-review-intake.md`](legal-review-intake.md) | the facts a qualified adviser needs, the questions to ask, and blank fields for the answers | not advice, not a review, not an approval; it does not close `D-1` | `D-1` (preparation only) |
| [`free-hosting-assessment.md`](free-hosting-assessment.md) | five providers examined against nine requirements, with source URLs and reading dates, and an explicit no-provider-verified finding | not a recommendation and not a deployment; no account was created and no card entered | `D-3` (evidence, negative) |
| [`../operations/monitoring-proposal.md`](../operations/monitoring-proposal.md) | the smallest viable monitoring arrangement, split into the owner's role, a repository-holdable check and account-gated channels | not monitoring. Nothing is running and nobody is named | `D-8`, `D-10` |
| [`../verification/browser-and-at-verification-plan.md`](../verification/browser-and-at-verification-plan.md) | an exact M3 + M4 plan, with the pass conditions and the environment limits stated | not a browser run and not an AT pass. Neither was performed | `D-7` precondition, `U-5`, `U-11` |
| [`../operations/deployment.md`](../operations/deployment.md) §13 | a provider-neutral deployment checklist with pass conditions | not a deployment record; there is no host and no URL | `D-3` (readiness) |

## 2. The gates, as they stand after the pass

Legend, as in the ledger: **Blocker?** asks whether the row prevents responsible publication *today*.
"Agent-completable" asks whether anything in this repository can close it without an owner or a third
party — for every row below, the answer is no.

| Gate | State on 2026-12-17 | Evidence | Blocker? | What would close it | Who |
| --- | --- | --- | --- | --- | --- |
| **`D-1`** operator facts, legal text, adviser review, approval by hash | **open**; no content, no review, no approval. The intake package now exists; the fields are blank | `legal-review-intake.md` §7; `legal-content-approval.md` §3 (all rows `not supplied`) | **yes** | operator facts supplied, adviser review recorded, each text approved by hash in `legal-content-approval.md` | owner + qualified adviser |
| **`D-2`** domain and public name | **open**; no domain, no public name | roadmap §13.2 | no — a provider subdomain would do, if there were a provider | record the name, or record that a subdomain is acceptable | owner |
| **`D-3`** hosting account, region, deployment | **open, and now evidenced as blocked**: no free provider verified (five examined; one card-free candidate fails its own plan rules) | `free-hosting-assessment.md` §3–§5; `deployment.md` §13 | **yes** — a public instance cannot exist without it | legal advice on the sanctions question, then a pilot or a paid/regional host the owner accepts | owner (+ adviser for question 11) |
| **`D-4`** claims register approved as a whole | **open** | `claims_register.md` §10 | no | approve the register | owner |
| **`D-5`** decimal separator policy | **open**; the form accepts a point and says so | `forms.py`, template hints | no | decide in Phase 1 | owner |
| **`D-6`** error model and focus management | **open**; form-level alert exists, focus handling partial | `_macros.html` | no | Phase 1 work after authorisation | owner then Arena |
| **`D-7`** accessibility target and statement wording | **open**; target undecided, wording unapproved, statement unpublished, `/accessibility` absent | `accessibility-statement-draft.md` (DRAFT); reconciliation §2.2–§2.4 | **no** for launch; **yes** for publishing a statement | decide the target, approve wording, record a dated M4 pass | owner (+ the AT pass) |
| **`D-8`** monitoring owner and channel | **open**; nobody named; **no monitoring exists** | `monitoring-proposal.md` §2 | **yes**, operationally | name the owner and the channel; optionally accept the proposed scheduled check | owner |
| **`D-9`** JSON API | **open**; no API exists and the download is not one | route table | no | leave unbuilt | owner |
| **`D-10`** rate-limit model | **open**; no in-app limiter, host edge limit only | `deployment.md` §9; `monitoring-proposal.md` §5 | no | record the accepted model (proposal: accept the edge limit) | owner |
| **`D-11`** malformed submissions answer `400`, not the contract's `200` | **open** | `app.py`, tests | no | decide in Phase 1 | owner |
| **`D-12`** CSP ships `style-src 'unsafe-inline'` | **open**; contradicts the roadmap's `R15` treatment | `app.py` `_SECURITY_HEADERS`; `chart.py` | no — no user-controlled data in the style context | move the plot's styles to presentation attributes in Phase 1, then tighten | Arena after authorisation |
| **`D-13`** unknown keys ignored | **open**; pre-existing in `v0.1.0` | CLI probe | no for the web launch | decide in Phase 4 | owner |
| **`M3`** automated browser pass | **not performed**; no browser in the environment, and the CI job belongs to Phase 1 | `browser-and-at-verification-plan.md` §2 | no for launch; yes for the Phase 1 exit | install the suite, run it, record it | Arena after authorisation |
| **`M4`** manual assistive-technology pass | **not performed**; no screen reader exists here | as above, §4.7 | yes for `D-7`'s wording and the accessibility statement | run the pass at a machine with NVDA or VoiceOver, record it | owner |
| **`M5`** deployment verification | **not performed**; there is no target environment | `free-hosting-assessment.md`; `deployment.md` §13 | yes, once a host exists | run the smoke check against the host and keep the output | owner + Arena |
| **Phase 0 criterion 1** no unrecorded public claim | met in substance; approval step open (`D-4`) | `claims_register.md` | no | approve the register | owner |
| **Phase 0 criterion 2** disclaimer approved | **not met** | `legal-content-approval.md` §3 row 1 | yes | owner supplies, adviser reviews, owner approves by hash | owner + adviser |
| **Phase 0 criterion 3** legal and about content supplied and approved | **not met** | `legal-content-approval.md` §3 rows 2–4 | yes | as criterion 2, for three more documents | owner + adviser |
| **Phase 0 criterion 4** route contract frozen | reviewed, not frozen | decision record §2.4 | no | record the freeze, or launch unfrozen and say so | owner |
| **Phase 0 criterion 5** claims register exists and covers the classes | met in substance | `claims_register.md` | no | approve it (`D-4`) | owner |
| **Launch authorisation** | **not granted** | `legal-content-approval.md` §2 responsibility 5 | yes | the owner records it, in the sense that record defines | owner |

## 3. What the pass verified rather than asserted

The pass was not allowed to report a task complete because a document was written about it, so four
things were re-run or re-read on 2026-12-17 and are recorded with their output:

| Check | Result |
| --- | --- |
| Full test suite on the `main` commit | **759 passed**, coverage 99 %, 0 missed lines |
| `ruff check`, `ruff format --check`, `mypy` | clean (80 files formatted, 24 modules typed) |
| Local Gunicorn 23.0.0 run of `wsgi.py` + `gunicorn.conf.py`, with the deployment smoke check | `200`, `200`, `404`; policy headers present; download `no-store` / `noindex` / attachment; `reported_percent` `25.0`; 2 MB body `413`; `PUT` `405` — the output is in [`deployment.md`](../operations/deployment.md) §11 |
| Container image | built and served by the CI job on `3a462e7`, run `50107697724` |
| Data-handling claims in the legal intake | re-read from the source, not from the previous documents: no cookie, no session, no outbound HTTP client, no external asset, no application logging |

## 4. What this pass did not do

- It closed no gate, waived nothing, and re-classified nothing. The verdict is unchanged and is the
  owner's to change by authorising a launch, not by any commit.
- It created no route, no page, no account, no release and no deployment; `v0.1.0` is untouched.
- It changed no calculation, test, target, legal text or governance decision.
- It did not start Phase 1. The browser suite, the four informational pages, the focus work and the CSP
  tightening all wait on an authorisation that does not exist.
- It did not claim a browser run, a screen-reader pass, an audit, conformance, or a public URL.

## 5. The shortest honest path from here

1. Owner: obtain the legal advice (questions 1–14 in the intake), then supply the operator facts and the
   texts, and record approval by hash. This is `D-1` and it is the largest item.
2. Owner: take the hosting question to the same advice (question 11), then either pilot alwaysdata's
   Free plan or accept a paid or regional host. This is `D-3`.
3. Owner: name the monitoring owner and channel, and record whether the host's edge limit is the
   accepted rate-limit model. This is `D-8` and `D-10`.
4. Owner: run and record the M4 pass at a machine with a screen reader; then decide `D-7` and approve the
   statement wording. That is the precondition for the post-launch accessibility page, not for launch.
5. Owner: record the launch authorisation, or record that the service remains a local demonstration.

No step substitutes for another, and no count of completed documents produces a GO.
