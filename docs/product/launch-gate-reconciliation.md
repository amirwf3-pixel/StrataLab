# Launch-gate reconciliation — D-1, D-7 and the remaining gates

**Type: internal, AI-assisted reconciliation. Not independent human approval, not legal advice.**
No external reviewer, adviser, lawyer or certifying body has examined this repository or this document.
Owner decisions are **not** recorded here; every place one is required says so explicitly.

| Field | Value |
| --- | --- |
| Date | 2026-12-17 |
| Repository | `amirwf3-pixel/StrataLab` |
| Verified `main` | `9e63f68fe4f2c7aa71b3e596abe601afe1fc65a8` (merge of PR #4) |
| Work branch | `arena/ee58377d-stratalab` at `e6d5d2c5425bc02aaa2405ccc9559d8cae5234c2` (an ancestor of `main`) |
| PR #3 merge | `6f92da0edd84e30c5a7b99911a417ec70a3212f9` |
| Previous assessment commit | `0d8ec3f7c957a9abb5ed11afc6656131faf4ae22` |
| `v0.1.0` | tag `035e9737e864dddcad4cc2ab1383b0e769f2bd55`; pre-release, unchanged |
| Purpose | resolve the D-1/D-7 inconsistency in the previous report, reconcile every remaining gate, and state the verdict |
| Verdict | **NO-GO** — see §8 |

This document supersedes two claims of
[`launch-readiness-and-go-no-go.md`](launch-readiness-and-go-no-go.md), which is otherwise unchanged and
remains the engineering record: its statement that the *software* was ready (it is not — §2.5), and its
suggestion that the owner might record that their jurisdiction requires nothing (they may not — §3).

### Dated evidence update — 2026-12-19: M3 completed; M4 outstanding

M3 automated browser verification was completed through PR #11. CI run [`50508874050`](https://github.com/amirwf3-pixel/StrataLab/actions/runs/50508874050) used Playwright 1.66.1, Chromium 161.0.8219.4 and Firefox 162.0.1; 21 tests passed in each browser. Responsive widths 360, 768 and 1280 CSS pixels were tested, including DPR 2. PR #11 merged at `442807fe1b335c29bb428e5ac79fbb7987c9a883`. The run record is [`m3-browser-run-2026-12-19.md`](../verification/m3-browser-run-2026-12-19.md).

**M4 screen-reader/manual assistive-technology testing was NOT PERFORMED. It is not being assigned to the user by this update.** Hosting remains unapproved and `D-3` remains open. Cloudflare PR #12 is an unmerged Draft pilot: its Pyodide runtime was not executed, and compliance with the Free-plan 10 ms CPU limit remains unmeasured. These are evidence updates only: the deployment gate status and the **NO-GO** verdict remain unchanged.

## 1. Why this reconciliation exists

The previous report contained a real inconsistency, and the owner was right to challenge it. It said the
assessment remained incomplete because `D-1` **and** `D-7` did not exist, and then listed four owner
actions to reach GO, none of which was `D-7`. Both statements cannot be true. Resolving them required
asking three questions the earlier report did not answer precisely: what each decision actually requires,
which part of it gates a *launch*, and whether anything else in the gate list had been missed.

One thing had been missed, and it is a software defect rather than a governance one: §2.5.

## 2. The five questions put to this reconciliation

### 2.1 What exactly does D-1 require?

`D-1` is defined as: *"Who operates the service, in which legal form and jurisdiction; who supplies the
required identification and legal pages"* (roadmap §13.2), consumed by Phase 0 criteria 2–3. It decomposes
into three things that the repository must not conflate:

| Component | What it consists of | Who can supply it | State |
| --- | --- | --- | --- |
| **Operator facts** | the legal identity of the operator, the legal form, the jurisdiction, and a contact route the public may use | **the owner alone** — no agent can invent an identity or a contact address | the owner has stated individual ownership, Iran, free, no advertising, no monetisation; no identification, contact route or legal name is recorded anywhere, and none is invented here |
| **Legal text and its sufficiency** | terms of use, a privacy notice, a disclaimer, and an assessment that their wording is adequate in the operator's jurisdiction | **a qualified professional**, or an authoritative source the owner chooses to rely on | nothing exists to review; `DISCLAIMER.md` exists but is unapproved and legally unassessed (`P0-B9`, `P0-B11`) |
| **Repository work** | the content files under approval, and the pages that render them (`GET /about`, `GET /legal/terms`, `GET /legal/privacy`, `GET /legal/disclaimer`) | **Arena**, once the content exists and Phase 1 is authorised | the content files do not exist (`legal-content-approval.md` §3 rows 2–4 all `not supplied`); the routes do not exist (all four answer `404` today, verified) |

Phase 0 criterion 3 says the terms, privacy and disclaimer text are *"reviewed by a qualified adviser"*
(decision record §6; `legal-content-approval.md` §1–§2). That is the project's own requirement, and it is
not something an AI assessment can substitute for. **D-1 is a genuine launch blocker**, and its blocking
part is external.

### 2.2 What exactly does D-7 require?

`D-7` is defined as: *"Accessibility target and the wording of the public statement (WCAG 2.2 AA as
engineering target, known gaps listed)"* (roadmap §13.2), feeding Phase 0 and Phase 1. It too decomposes:

| Component | What it consists of | State |
| --- | --- | --- |
| **The target** | a decision that WCAG 2.2 AA is the engineering target (or a different, explicit one) | not decided; the roadmap carries it as the proposed target only |
| **The statement wording** | the sentences of a public accessibility statement, including the known gaps it must list | not approved; no statement is published, and `/accessibility` answers `404` |
| **The published page** | a route rendering the statement, with the evidence behind it | not implemented, and **deferred to post-launch by the roadmap itself**: §13.3 row 7 schedules *"Accessibility statement with a dated audit, published at the reserved `/accessibility` route"* as **post**, triggered *"after the Phase 1 M4 pass plus an external audit, and only once D-7 is approved"*; §8.2.5 adds that the route is created only *"after D-7 is approved and the M4 pass is recorded"* |

### 2.3 Is D-7 a genuine prerequisite for initial public launch?

**No — not the published statement, and not the decision, provided nothing claims accessibility.** The
reasons are the roadmap's own:

1. The statement page is scheduled **post-launch** (§13.3 row 7), and its route may not be created before
   D-7 is approved and an M4 pass exists (§8.2.5). Requiring it *at* launch would invert the schedule.
2. The project's rule is that *"no statement or claim may be published before D-7 is approved"* (phase 0
   record §2.7 route row). It forbids publishing an unapproved statement; it does not require one at
   launch. Today no page makes any accessibility claim — verified by grep over `templates/` and by the
   route table (only `/`, `/<slug>`, `/<slug>/result.json` and `/static/<path>` are served).
3. `D-7` remains a **Phase 0 acceptance precondition** (roadmap §13.4), i.e. a governance input, not a
   publication gate. It stays open, and it is the owner's decision to make.

**But D-7's absence is not the same as accessibility being fine.** §2.5 is the part the previous report
missed: the *defects* are a launch blocker independently of the *statement*.

### 2.4 If D-7 is not a launch blocker, what rationale and governance change are required?

- **Rationale to be recorded** (recorded here, in §2.3, with its sources): D-7 is a Phase 0 acceptance
  input and a precondition for *publishing an accessibility statement*, not for opening the service; the
  roadmap schedules the statement post-launch.
- **Governance change required:** none to `D-7`'s text, and **no decision is made here.** What changes is
  the *classification* of the item in a launch checklist — from "launch blocker" to "Phase 0 acceptance
  input / post-launch publication gate" — and the correction that the previous report's "assessment
  incomplete because D-7 does not exist" was a statement about the review's inputs, not about the launch.
- **What this reconciliation explicitly does *not* do:** decide the target, approve wording, publish a
  statement, waive the M4 pass, or create the route.

### 2.5 Does anything else remain a genuine launch blocker? — **yes, as at `9e63f68`: non-text contrast (fixed in `15dfeb0`)**

> **Status update, 2026-12-17 (added with the remediation PR; no decision changed).** The defect
> below was **remediated in commit `15dfeb0a663c2541293ad15dd1fdbcff5b3a65e7`**, and the measurements in
> the first table are **superseded** — they record what was true at `9e63f68`. The verified post-fix
> values are in the second table. This annotation records a fact and a fix; the launch decision, the
> accessibility target (`D-7`) and the verdict in §8 are **not** re-decided by it.

The previous report said the software was ready and limited itself to "no browser run, so no accessibility
claim". That was too soft. Three contrast failures are **computable from the source** and are exactly what
the roadmap already flags as the project's largest accessibility defect (roadmap §0 finding 3; risk `R3`:
*"Blocking; no launch without Phase 1"*). They were verified this session with the WCAG 2.2 relative-
luminance formula over the declared hex values. **These are the pre-fix values and are kept only as the
record of what the remediation had to fix.**

**Superseded measurements — state at `9e63f68`, before commit `15dfeb0`:**

| Element | Colours | Ratio | Requirement | Verdict |
| --- | --- | --- | --- | --- |
| Input and select boundary | border `#c4cfda` on input fill `#ffffff` (`app.css` `--line-strong` on `--surface`) | **1.58 : 1** | 3 : 1 — WCAG 2.2 SC 1.4.11 (the border is the only visual boundary; the field is white, the card is white) | fail |
| Chart axis line | `#9aa7b4` on page white (`chart.py` `.band .axis`) | **2.45 : 1** | 3 : 1 — the axis carries the scale of the plot | fail |
| Chart tick marks | `#c7d0da` on white (`chart.py` `.band .tick`) | **1.56 : 1** | 3 : 1 if read as scale information | fail |
| Hint and unit text | `--muted` `#6b7c8c` on white `4.30 : 1`, on `--bg` `#f6f8fa` **4.04 : 1** | 4.04–4.30 : 1 | 4.5 : 1 — SC 1.4.3 for normal text (12.5 px and 14 px) | fail |
| Body text, labels, error text, band stroke | `#14202b`, `#46586a`, `#a02c22` on red-tint, `#1f4e79` on white | 6.36–16.52 : 1 | as above | pass |

**Verified post-fix measurements — commit `15dfeb0`, by `tests/web/test_contrast.py`:**

| Element | Colour after the fix | Ratio | Requirement | Verdict |
| --- | --- | --- | --- | --- |
| Input and select boundary | `#758fa9` on `#ffffff`, `#fbfcfd`, `#f6f8fa` | **3.36 / 3.27 / 3.15 : 1** | 3 : 1 — SC 1.4.11 | pass |
| Chart axis line | `#7c8d9e` on `#fbfcfd` and white | **3.32 / 3.41 : 1** | 3 : 1 | pass |
| Chart tick marks | `#7c91a9` on `#fbfcfd` and white | **3.15 / 3.24 : 1** | 3 : 1 | pass |
| Hint, unit and footer text | `#627281` on `#ffffff`, `#fbfcfd`, `#f6f8fa` | **4.95 / 4.82 / 4.65 : 1** | 4.5 : 1 — SC 1.4.3 | pass |
| Body text, labels, error text, band stroke | unchanged | 6.36–16.52 : 1 | as above | pass |

Each new value is the lightest hue-preserving darkening of its predecessor that clears the threshold, so
the design changes as little as the requirement allows. The control boundary became its own token,
`--control-line`; `--line-strong` keeps its value for the decorative rules that carry no requirement. The
chart's axis still measures darker than its ticks (3.32 vs 3.15), so the scale reads as before.

**What this does and does not measure.** The test computes ratios from the **declared hex values** in
`app.css` and `chart.py`. It does not render pixels, does not inspect a browser's computed styles, and is
**not** an accessibility audit, a conformance test or a screen-reader test. Reverting the four values makes
three of its six tests fail, which is how the regression was confirmed to be caught.

Reproduce with the WCAG formula over those literals; the values are stable because they are hex constants,
not rendered colours. What a browser was **not** used for: verifying that no other style overrides the
border, and checking the focus ring visually. That does not change the computation: the observed ratio
follows from the declared values.

**Classification (as at `9e63f68`): a genuine software launch blocker, small and precisely specified.**
It was not new feature work, and fixing it was not a superficial UI change made to close a governance item
— it is the defect the project's own risk register names as blocking. **It is now fixed** in `15dfeb0`
and covered by a regression test; the classification is left as written because that is what the gate
looked like when it was assessed.

## 3. Legal and jurisdiction handling

The owner has stated: individual ownership, intended jurisdiction Iran, free initial product, no
advertisements, no monetisation. **None of that is treated here as evidence that no legal obligations
exist.**

| Class | Content | Why it belongs there |
| --- | --- | --- |
| **Repository work Arena can complete** | the page templates and content-file plumbing for `/about` and the three legal pages; the hash-check procedure already written in `legal-content-approval.md` §5; a draft accessibility statement (§4) | it is code and documentation around content, and it needs no legal opinion — but implementing routes is Phase 1 work, which the owner has not authorised, so it is **not** done |
| **Information only the owner can provide** | the operator's identification, legal form, jurisdiction, contact route, and the decision to publish any of it | an identity and a contact address cannot be inferred, invented or delegated to an agent |
| **Legal determination requiring qualified advice or authoritative sources** | whether identification, privacy-notice, consumer-information or liability rules apply to a free, non-monetised individual service in Iran, and to any jurisdiction the audience reaches; the adequacy of any draft text; whether an accessibility statement is mandatory rather than voluntary | this is legal advice. It is not produced here, not implied here, and a self-certification that "nothing is required" would not discharge it — for the same reason `legal-content-approval.md` §7 forbids filling a row without the underlying act |

The previous report's phrasing — *"or record that your jurisdiction requires none"* — is withdrawn: it
invited a self-certification the project's criterion 3 does not accept. The only closing evidence for
`D-1` is content supplied by the owner, reviewed as criterion 3 requires, and approved with a hash.

## 4. Accessibility statement — what can and cannot be drafted

A truthful **draft** can be written from static evidence, and has been:
[`accessibility-statement-draft.md`](accessibility-statement-draft.md). It is marked DRAFT, unapproved and
unpublished, makes **no** conformance claim, states **no** screen-reader verification and **no** audit, and
lists the contrast failures of §2.5 as known gaps. It cannot be published:

- publishing requires D-7 approval, a dated M4 pass and — if the word "audit" is to appear — an external
  audit, all of them absent;
- the `/accessibility` route does not exist, and creating it is Phase 1 work that is not authorised;
- until the contrast defects were fixed, any statement had to disclose them, which is why fixing them was
  the cheaper and more honest route. They were fixed in `15dfeb0`; the draft now reports the measured
  values instead of disclosing a failure.

Missing evidence for publication, precisely: (1) the owner's target decision; (2) approved wording; (3) a
dated browser-based pass (M4) recorded by procedure and date; (4) a contact route; (5) ~~the contrast
remediation or its explicit disclosure~~ — **done in `15dfeb0`**, asserted by `tests/web/test_contrast.py`;
(6) an authorised route.

## 5. Decisions only the owner can make

None of these is recorded, assumed, or performed by this reconciliation.

| # | Decision | Status | Reference |
| --- | --- | --- | --- |
| 1 | Accept the amended AI-assisted review process in place of a named external M6 reviewer | **not recorded** — the direction was given in the owner's instruction; no acceptance entry exists in the decision record | phase 0 record §2.4 note; roadmap §8.2 |
| 2 | `D-7`: accessibility target and statement wording | **open** | roadmap §13.2 |
| 3 | Route-contract freeze (`PROPOSED — AWAITING OWNER FREEZE`) | **open** — reviewed, not frozen | phase 0 record §2 |
| 4 | `D-1`: operator facts, legal text, approval by hash | **open** | `legal-content-approval.md` |
| 5 | `D-2`: domain and public name | **open** | roadmap §13.2 |
| 6 | `D-3`: hosting account, region, deployment authorisation | **open** — no account exists | `deployment.md` §12 |
| 7 | `D-8`: monitoring owner and alert channel | **open** | roadmap §13.2 |
| 8 | `D-4`: approval of the claims register as a whole | **open** | `claims_register.md` §10 |
| 9 | **Public launch authorisation** | **not granted** | `legal-content-approval.md` §2 responsibility 5 |

## 6. Gate reconciliation

Legend: **Blocker?** answers *"does this prevent responsible publication today"*, not *"is this
outstanding"*.

### 6.1 Phase 0 acceptance criteria

| ID | Verified status | Evidence / source | Blocker? | Exact resolution | Party |
| --- | --- | --- | --- | --- | --- |
| Criterion 1 — no unrecorded public claim | **met in substance** — the three false or overstated sentences and the footer claim were corrected in `c1387ba`; the register's open rows now describe reality | `claims_register.md` §10; commit `c1387ba`; grep over `templates/` shows no claim vocabulary | no | approve the register as a whole (`D-4`) | owner |
| Criterion 2 — disclaimer text approved | not met — `DISCLAIMER.md` unapproved, legally unassessed | `legal-content-approval.md` §3 row 1 | **yes** (as part of `D-1`) | owner supplies/approves; hash recorded | owner + qualified adviser |
| Criterion 3 — legal and about content supplied and approved | not met — `D-1` unanswered; no content; adviser review absent | `legal-content-approval.md` §3 rows 2–4; the four routes answer `404` | **yes** | content + review + approval by hash | owner + qualified adviser |
| Criterion 4 — route contract reviewed and frozen | **reviewed, not frozen** — reviewed by the internal assessment §7; freeze is the owner's act | decision record §2.4 note; assessment §7 | no (the freeze is a governance act, and a launch does not depend on its wording) | record the freeze, or launch with the contract unfrozen and say so | owner |
| Criterion 5 — claims register exists and covers the classes | met in substance — exists; three correction rows closed | `claims_register.md` | no | approve it (`D-4`) | owner |

### 6.2 Decisions `D-1` … `D-13`

| ID | Verified status | Evidence / source | Blocker? | Exact resolution | Party |
| --- | --- | --- | --- | --- | --- |
| D-1 | open; no content, no review, no approval | `legal-content-approval.md` | **yes** | §2.1 | owner + adviser; pages later by Arena |
| D-2 | open; no domain or public name | roadmap §13.2 | no — a provider subdomain suffices initially | decide, or launch on a provider subdomain and say so | owner |
| D-3 | open; no account, no deployment | `deployment.md` §12 | **yes**, for a public instance to exist | create the account, set the variables, run the smoke check | owner |
| D-4 | open; register not approved as a whole | `claims_register.md` §10 | no | approve the register | owner |
| D-5 | open; decimal separator policy; the form accepts a point and says so | `forms.py`, template hints | no | decide in Phase 1 | owner |
| D-6 | open; error model and focus management; a form-level `role="alert"` exists, focus returns to the top after a submission | `_macros.html` `form_alert` | no | Phase 1 improvement | Arena after authorisation |
| D-7 | open; target and wording undecided; statement unpublished; route absent | §2.2–§2.4 | **no** for launch, **yes** for publishing a statement | §2.4 | owner |
| D-8 | open; no monitoring owner named | roadmap §13.2 | **yes**, operationally: nobody is responsible for noticing an outage | name an owner and a channel | owner |
| D-9 | open; no JSON API exists; the download is not an API | route table | no | leave unbuilt | owner |
| D-10 | open; no in-application rate limiter; the host's edge limit is the only limit, and that is stated | `deployment.md` §9 | no | decide the model, or accept the edge limit in writing | owner |
| D-11 | open; malformed submissions answer `400`, not the contract's preferred `200` | `app.py`, tests | no | decide in Phase 1 | owner |
| D-12 | open; CSP ships `style-src 'unsafe-inline'` because the plot carries an inline `<style>` block — **this contradicts the roadmap's `R15` treatment ("never `style-src 'unsafe-inline'`")** and must be recorded as a deviation or removed | `app.py` `_SECURITY_HEADERS`; `chart.py:324` | no — there is no user-controlled data in the style context; the risk is a weaker policy, not an exploitable path | move the plot's styles to presentation attributes in Phase 1, then tighten the header | Arena after authorisation |
| D-13 | open; unknown keys are ignored — verified: a fixture with `mass_unti` computes and exits `0`; the web form ignores extra parameters harmlessly | CLI probe; `models` | no for the web launch; a documented CLI limitation, pre-existing in `v0.1.0` | decide in Phase 4 | owner |

### 6.3 Unknowns `U-1` … `U-12`

| ID | Verified status | Evidence / source | Blocker? | Exact resolution | Party |
| --- | --- | --- | --- | --- | --- |
| U-1 | superseded by the owner's stated facts (individual, Iran) | owner instruction | no | re-scope the assumption in the roadmap when convenient | owner |
| U-2 | follows `U-1`; whether identification or data-protection duties apply is a legal question | §3 | **yes**, as part of `D-1` | qualified advice or an authoritative source | qualified professional |
| U-3 | EAA scope no longer assumed; returns only if the audience is EU | roadmap §13.3 | no | decide audience | owner |
| U-4 | comma decimal entry; the hint states the accepted form | templates | no | `D-5` | owner |
| U-5 | chart labels at 360 px; unverified without a browser | — | no | M4 pass in Phase 1 | Arena |
| U-6 | capacity; measured ~40 MiB per worker; gthread default documented | `deployment.md` §1, §11 | no | adjust workers if traffic grows | owner/operator |
| U-7 | WeasyPrint reproducibility; no PDF pipeline exists | — | no | Phase 6b | — |
| U-8 | three procedures are enough | — | no | product judgement | owner |
| U-9 | English-only text acceptable | — | no | decide with the audience | owner |
| U-10 | publisher access for edition verification; without it two editions stay `not_verified`, which the pages already state | registry | no | obtain access or keep stating `not_verified` | owner |
| U-11 | browser matrix matches the audience | — | no | M4 job in Phase 1 | Arena |
| U-12 | Playwright fits the CI budget | **resolved** by the completed CI browser verification: run `50508874050` succeeded with 21 tests in each of Chromium and Firefox | no | completed browser verification | recorded in M3 evidence |

### 6.4 Software gates found in this reconciliation

| Gate | Verified status | Evidence / source | Blocker? | Exact resolution | Party |
| --- | --- | --- | --- | --- | --- |
| Non-text contrast (inputs, chart axis, ticks) | **was failing** — 1.58 : 1, 2.45 : 1, 1.56 : 1 at `9e63f68`; **fixed in `15dfeb0`** — control 3.15–3.36 : 1, axis 3.32–3.41 : 1, ticks 3.15–3.24 : 1 | §2.5; `app.css` `--control-line`; `chart.py` `.axis`/`.tick`; `tests/web/test_contrast.py` | **no** — remediated and covered by a regression test | done: four literals darkened, thresholds asserted | Arena (done) |
| Text contrast (hints, units, footer) | **was failing** — 4.04–4.30 : 1 at `9e63f68`; **fixed in `15dfeb0`** — 4.65 : 1 or better on every background | §2.5; `--muted`; `tests/web/test_contrast.py` | **no** — remediated | done: `--muted` darkened | Arena (done) |
| Security headers, caching, error pages, cross-origin POSTs | fixed and tested | `tests/web/test_web_response_policy.py`; CI green at `9e63f68` | no | — | — |
| Production entry point and container | ready; CI builds and serves it | `Dockerfile`, `wsgi.py`, `gunicorn.conf.py`; container job in every run | no | — | — |
| Dependency vulnerabilities | none known in the resolved deploy set | `pip-audit`, assessment §3.1 | no | re-run at each deploy | Arena/operator |

### 6.5 Readiness by dimension

| Dimension | State | What stands in the way |
| --- | --- | --- |
| **Software** | **ready** as of `15dfeb0` — the contrast defect of §6.4 is fixed and covered by `tests/web/test_contrast.py`; everything else was audited and green | M3 browser verification is complete (run `50508874050`); M4 screen-reader/manual assistive-technology testing remains NOT PERFORMED. No accessibility conformance claim is made |
| **Legal** | **not ready** — no operator identity, contact route or legal text; sufficiency unassessed and not assessable here | `D-1`, `U-2` |
| **Deployment** | **ready in the repository, not performed** — image, server config, notes and CI job exist; no account, no approved production host, no deployment, no URL. The free-hosting assessment found no provider verified for production. Cloudflare PR #12 remains an unmerged Draft pilot; its Pyodide runtime was not executed and the Free-plan 10 ms CPU limit remains unmeasured | `D-3` remains open; `D-2` for a domain — see [`free-hosting-assessment.md`](free-hosting-assessment.md) and [`../operations/deployment.md`](../operations/deployment.md) §13 |
| **Operational** | **not ready** — no monitoring owner; rate limiting is the host's edge only and `D-10` is open. The smallest viable arrangement is proposed, and nothing in it is running | `D-8`, `D-10` — see [`../operations/monitoring-proposal.md`](../operations/monitoring-proposal.md) |
| **Public launch authorisation** | **not granted** — nothing in the repository can grant it | owner's recorded decision |

## 7. What was *not* done here, deliberately

No code or style change **in the reconciliation turn** — including the contrast fix, which was a UI
change and belonged to a separately authorised follow-up (commit `15dfeb0`, one test added, three files
changed); no route created; no release; no deployment; no account; no legal text; no accessibility
statement published; no owner decision recorded; no D/U item decided; no ADR accepted; `v0.1.0` untouched.

## 8. Verdict

### **NO-GO**

> **Status update, 2026-12-17.** Blocker 1 below was remediated in `15dfeb0` and is covered by
> `tests/web/test_contrast.py`; the software dimension now reads ready in §6.5. Blocker 2 is untouched.
> **This verdict is not re-issued here**: whether the remaining gates justify publication, and when, is the
> owner's launch-authorisation decision (§5 item 9), and the reconciliation's own rule is that only the
> evidence for each gate, not a count of completed actions, produces a GO.

Two genuine blockers prevented responsible publication at `9e63f68`, and neither could be closed by
writing about it:

1. **The interface's primary control failed non-text contrast** (1.58 : 1 against a 3 : 1 requirement),
   and the chart's axis failed it too (2.45 : 1), with hint text at 4.04–4.30 : 1 against 4.5 : 1. The
   project's own risk register calls this blocking. It is small, well specified and mechanical to fix.
   **Fixed in `15dfeb0`** — every non-text pair now measures 3.15 : 1 or better (control 3.36 at its
   highest, axis 3.41, ticks 3.24) and the smallest text pair 4.65 : 1 (§2.5).
2. **No legal content exists and no legally sufficient text has been reviewed**: no operator
   identification, no contact route, no terms, no privacy notice, and an unapproved disclaimer. Whether
   any of it is statutorily required in Iran is a legal question this assessment does not answer; the
   project's criterion 3 requires supplied, reviewed and hash-approved content either way.

`D-7` is **not** among them: the statement's publication is scheduled post-launch by the roadmap, and
nothing currently claims accessibility. My previous report was wrong to imply that a fixed set of four
actions would convert CONDITIONAL GO into GO; closing the gates above plus the owner decisions in §5 is
necessary, and only the evidence for each gate — not a count of completed actions — produces a GO.

**Reconciliation of the closeout pass, 2026-12-17:** the Phase 0 closeout added four internal artefacts
— a legal-review intake package, the free-hosting assessment, a monitoring proposal and an M3+M4
verification plan — and a provider-neutral deployment checklist. It closed no gate and changed no
verdict; the per-gate state after that pass is in
[`phase0-closeout-2026-12-17.md`](phase0-closeout-2026-12-17.md).

**Path from here, in order:**

1. ~~**Authorise or decline the contrast remediation** (owner).~~ **Done:** authorised, implemented in
   `15dfeb0`, asserted by `tests/web/test_contrast.py`; the software dimension reads ready in §6.5.
2. **Supply `D-1`** (owner, with advice where the owner chooses to rely on it) and record it in
   `legal-content-approval.md`, with hashes.
3. **Record the owner decisions** in §5 items 1–4, 6–8, as the owner sees fit.
4. **Deploy** (`D-3`), run the smoke check, keep the output; attach a domain when `D-2` is decided.
5. **Record the launch authorisation.** When step 1 is done and evidenced, the software dimension reads
   ready and the verdict becomes **CONDITIONAL GO**, with steps 2–5 as its explicit external list.
   **GO** follows only when every row of §6 reads "no" in the blocker column *and* the owner's launch
   authorisation is recorded in the sense of `legal-content-approval.md` §2 responsibility 5. No step
   auto-advances another, and no fixed count of completed actions produces a GO.

## 9. Smallest next-action list for the owner

1. Say yes or no to the four-colour contrast fix (one commit, one test; nothing else changes).
2. Provide, or arrange, the operator facts and legal text; record approval in
   `legal-content-approval.md`.
3. Record your acceptance of the AI-assisted review path and, separately, whether the route contract is
   frozen now or left open.
4. Create the host account, set `STRATALAB_BEHIND_PROXY=1` (and `STRATALAB_HSTS_SECONDS` once TLS is
   confirmed), run the smoke check, and keep its output.
5. Name who is responsible for noticing an outage, and whether the host's edge limit is the accepted
   rate-limit model.

Everything else in §6 is either already done, or waits on one of these five.
