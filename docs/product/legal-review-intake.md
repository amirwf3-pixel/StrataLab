# Legal-review intake package — `D-1`

**Status: internal working package. Not legal advice, not published, not linked from any page, and not
an approval of anything.** Nothing in this file is a legal conclusion. It exists to give a qualified
Iranian legal adviser the facts they need to advise, and to give the Product Owner a single place to
record the answers — without the repository inventing an identity, a contact route, a legal form or an
opinion.

| Field | Value |
| --- | --- |
| Prepared | 2026-12-17 |
| Against `main` | `3a462e7815cd4c4a9e29235137edf7c1edd12ef4` (merge of PR #7) |
| Gate this serves | `D-1` — operator facts, legal text and its sufficiency (roadmap §13.2; Phase 0 criteria 2–3) |
| Authority | none. `D-1` remains **open**. No row of [`legal-content-approval.md`](legal-content-approval.md) is filled in by this file |
| Publication | none. This file is internal and must not be served at any route |
| Adviser engaged | **no** — none is named, none is contacted by this repository |

Two rules govern the sections below, and they are the reason the package is shaped this way:

1. **Owner-stated facts are labelled as such.** Individual ownership, the intended jurisdiction, the
   free price, the absence of advertising and the absence of monetisation are the Product Owner's
   statements. They are not verified by the repository and they are **not evidence that no legal duty
   applies**. A free service is still a service.
2. **Repository-verified facts are cited to the file that contains them.** Everything in §3 and §4 was
   read from this repository at the commit above. Where a fact could not be established, it is marked
   `[U]` rather than guessed.

## 1. Owner-stated facts, as given

| # | Fact | Source | Evidence in the repository |
| --- | --- | --- | --- |
| O1 | The operator is an **individual**, not a company | owner instruction | none — no name, no registration, no address, no contact route is recorded anywhere |
| O2 | Intended jurisdiction is **Iran** | owner instruction | none |
| O3 | The service is **free of charge** | owner instruction | no payment code, no price, no checkout, no account — verified absent |
| O4 | **No advertising** | owner instruction | no ad markup, no third-party script — verified absent |
| O5 | **No monetisation** | owner instruction | as O3/O4 |

What follows from O1–O5 is a question for the adviser, not a conclusion here: whether a free,
non-monetised service operated by an individual in Iran carries identification, privacy-notice,
consumer-information or liability duties, and if so which. The project already records the general
position it must work from: [`launch-gate-reconciliation.md`](launch-gate-reconciliation.md) §3 states
that O1–O5 are not treated as evidence that no obligations exist, and that a self-certification that
"nothing is required" does not discharge Phase 0 criterion 3.

## 2. Product description and intended users

**What it is.** StrataLab is a small web application that performs three geotechnical calculations from
user-supplied laboratory measurements and shows the working behind each result:

| Procedure | Input | Output |
| --- | --- | --- |
| Water content | mass unit, container mass, container + moist mass, container + dry mass | water content as a percentage, with the relation and the intermediate values |
| Specific gravity | mass unit, dry soil mass, pycnometer + water, pycnometer + soil + water, temperature, optional moisture route | specific gravity at the measured temperature and corrected to 20 °C |
| Particle-size distribution | sieve table (opening, unit, retained mass), total sample mass | cumulative and passing percentages, with recovery bounds and a USCS-style classification band |

**What it is not.** It is not a laboratory information system, not a database, not a reporting service,
not a design tool, and it does not store, transmit or compare anything a user enters. The pages state
their own limits: the edition status of the standards the procedures rest on, the assumptions each
calculation makes, and the fact that no result has been compared against a reference laboratory.
[`claims_register.md`](claims_register.md) is the list of sentences that may and may not appear.

**Intended users** (roadmap §1, §3): geotechnical and materials laboratory staff, civil engineering
students and educators, and engineers checking a hand calculation. Assumed to be adults, reading
English (roadmap `U-9`: whether English-only is acceptable is not decided).

**What no page may claim** — and this is relevant to any legal text drafted later: no conformance to a
standard, no validation, no accreditation, no engineering approval, no warranty of fitness. The engine's
verification state is `conditional` by design (ADR 0002), and the pages say so.

## 3. Data collection and retention — read from the source

This section is the part a privacy notice must be built from, so it records only what the code does,
with the file that does it.

| Question | Answer | Evidence |
| --- | --- | --- |
| Does the service require an account, login or identity? | **No.** There is no user model, no password, no session, no cookie | no `session`, `set_cookie` or auth code in `src/stratalab/`; greps recorded 2026-12-17 |
| What is collected? | The values typed into one form, held in the request only | `src/stratalab/web/app.py`; templates under `web/templates/` |
| Is it stored server-side? | **No.** No database, no upload directory, no cache, no file write anywhere in the request path | `web/app.py`; `deployment.md` §1 and §7 |
| Is it sent anywhere else? | **No.** The package makes no outbound HTTP call; the only `urllib` import is `urllib.parse`, used to parse a same-origin referrer | `grep` over `src/stratalab/` for HTTP clients, 2026-12-17 |
| Are cookies set? | **None** | as above |
| Is there analytics, telemetry or a third-party asset? | **None.** One stylesheet and one script, both same-origin; the CSP in `web/app.py` forbids anything else | `Content-Security-Policy` header, verified in the smoke run of 2026-12-17 |
| How long does a submission live? | Until the response is sent. The JSON download is generated in that same response and handed to the browser | `web/app.py`; no persistence layer exists |
| What is logged? | **The client address, method, path, status, response size and latency** — Gunicorn's access log, format `'%(h)s "%(r)s" %(s)s %(b)s %(L)ss'`. **No form values and no request body are logged**, and the application writes no log lines of its own | `gunicorn.conf.py` `access_log_format`; `grep` for logging calls in `web/app.py` returns none |
| Is the client address personal data? | That is a legal question. The honest engineering statement is: **the access log contains the client's IP address**, which many regimes treat as personal data. It is the one place where data about a visitor persists — for as long as the host keeps its logs, which this repository does not control | `gunicorn.conf.py`; `deployment.md` §7 |
| Request size limit | 1 MiB per submission; larger bodies receive a styled `413` | `web/app.py` `MAX_CONTENT_LENGTH = 1 << 20` |
| Uploaded files? | Not accepted. The sieve table is typed into a form, not uploaded | templates; no file input exists |
| Email, marketing, profiling? | None of any kind | no mail client, no marketing code |

**The one residual data flow the repository cannot answer:** whatever the hosting provider's own proxy
or CDN logs (client address, user agent, timings) and for how long, and whether the provider is subject
to log-retention or disclosure duties. That belongs in the privacy notice as a named-provider fact, and
the provider is not chosen yet (`D-3`).

## 4. Hosting and third-party dependencies

| Party | Role | Data it sees | Chosen yet? |
| --- | --- | --- | --- |
| GitHub (`github.com`, GitHub Actions) | hosts the source, runs CI | the source code and CI logs; **no user submissions** — CI runs fixtures, not real traffic | yes (existing) |
| PyPI | distributes `pint`, `flask`, `gunicorn` | package downloads at build time | yes (existing) |
| The eventual host | would serve requests and terminate TLS | **all submitted form values in transit, and the access log with client addresses** | **no — `D-3` is open**, and no free host has been verified (`free-hosting-assessment.md`) |
| A legal adviser | would review the texts | the texts, not user data | no |
| Any analytics, CDN, font, captcha or mail provider | none | none | not used and not planned |

There is no other third party. The application has no outbound dependency at run time, which means an
outage of a third party cannot silently degrade a calculation.

## 5. Legal documents this review would need to produce

None of these exists. None is drafted here — drafting legal text is outside the repository's remit and
the adviser's. Each row states **what the document would have to cover for this specific product**, so
the adviser is not starting from a blank page.

| # | Document | Would have to cover, at minimum | Serves |
| --- | --- | --- | --- |
| 1 | Operator identification / about text | who operates the service, in what legal form, in what jurisdiction, and how to reach them | Phase 0 criterion 3, `GET /about` |
| 2 | Terms of use | what the service does and does not promise; the `conditional` verification state; the absence of any warranty; acceptable use; the user's responsibility for their inputs and for any engineering decision | criterion 3, `GET /legal/terms` |
| 3 | Privacy notice | that submissions are not stored by the application; that no account, cookie or analytics exists; that the host's access log contains IP addresses; the provider's log retention once known; the contact route for a data question | criterion 3, `GET /legal/privacy` |
| 4 | Disclaimer | the standing text linked from every page — currently [`DISCLAIMER.md`](../../DISCLAIMER.md), unapproved and legally unassessed | Phase 0 criterion 2, every page |
| 5 | Accessibility statement | already drafted from evidence in [`accessibility-statement-draft.md`](accessibility-statement-draft.md); DRAFT and unpublished. M3 browser testing was completed (21 tests each in Chromium and Firefox; see [`m3-browser-run-2026-12-19.md`](../verification/m3-browser-run-2026-12-19.md)); M4 screen-reader/manual assistive-technology testing remains NOT PERFORMED. This is not evidence of accessibility conformance. Publication remains gated by `D-7` | post-launch, `GET /accessibility` |
| 6 | Cookie notice | **not needed if nothing is set** — the engineering fact is that no cookie is set; the adviser should confirm that no notice is required in that case | — |

## 6. Questions for the qualified adviser

A checklist, not an opinion. Each question is answerable from §2–§4 plus Iranian law; none is answered
here.

**Operator identity and publication duties**

1. For a free service run by a private individual in Iran, does any identification duty apply to the
   operator of a website (name, legal form, address, contact route), and in what form?
2. If it does, what is the minimum set of facts that must be published, and where must they appear?
3. Does the answer change because the audience is professional and the service is a calculation aid?

**Privacy and data protection**

4. Given that the application stores nothing but the host may log IP addresses, what notice is required,
   and what retention period should the operator require of the host?
5. Is a privacy notice required at all for a service with no account, no cookie and no stored
   submission?
6. Do any registration, notification or record-keeping duties apply to such processing?

**Content, liability and consumer rules**

7. What limits on liability may lawfully be disclaimed in Iran for a free engineering calculation aid,
   and what may not?
8. Do consumer-protection or e-commerce rules apply to a free service with no transaction and no
   advertising?
9. Is there a duty to warn about the consequences of an incorrect engineering result, and in what
   wording?

**Accessibility**

10. Is an accessibility statement or a particular accessibility level mandatory for a website operated
    from Iran, or voluntary?

**Hosting abroad, sanctions and the service's own operation**

11. May a service operated by a resident of Iran be hosted by a provider in the EU, the UK or the US,
    and what does the answer depend on? (`free-hosting-assessment.md` finds that no free provider has
    been verified as usable; the adviser's answer changes what is possible, not what is free.)
12. Are there restrictions on the operator accepting visitors from other jurisdictions, and if so, what
    must the terms say?
13. Does using a `.ir` domain, or a provider subdomain, change any of the above?

**The standards question the product already discloses**

14. Does presenting results that reference ASTM/BS/ISO procedures, with their edition-verification state
    disclosed as `not_verified`, create any duty the current disclaimer does not meet?

## 7. Fields only the owner or the adviser can fill

Blank by design. No value here may be inferred, invented or delegated — [`legal-content-approval.md`](legal-content-approval.md)
§7 makes filling a row without the underlying act a false record.

| Field | Value | Who supplies it |
| --- | --- | --- |
| Operator legal name | *(blank)* | owner |
| Legal form (individual / registered entity) | *(blank)* | owner |
| Jurisdiction and, if applicable, registration number | *(blank)* | owner |
| Public contact route (email, form or postal) | *(blank)* | owner |
| Whether that contact route may be published | *(blank)* | owner |
| Adviser name and reference | *(blank)* | owner |
| Adviser's jurisdiction and qualification | *(blank)* | owner |
| Date advice was received | *(blank)* | owner |
| Scope the advice covered (which of questions 1–14) | *(blank)* | owner + adviser |
| Approved document hashes | *(blank)* | owner, after approval — see `legal-content-approval.md` §3 |

## 8. What this package is not

- It is not advice, and it does not tell the owner that anything is or is not legally required.
- It is not an approval, and it cannot close `D-1`; only supplied content, a recorded review and an
  approval by hash can (Phase 0 criteria 2–3).
- It is not public. Nothing here may be rendered at `/about`, `/legal/*` or anywhere else, and no route
  is created by it.
- It does not choose a host, a domain or a contact channel.
