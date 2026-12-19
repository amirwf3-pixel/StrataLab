# Free-hosting assessment — `D-3`

**Status: internal assessment, 2026-12-17. No account was created, no card was entered, no location was
misrepresented, and no geographic restriction was circumvented.** Nothing here is legal advice, and no
provider is recommended.

**Conclusion, stated first: no suitable free provider has been verified. `D-3` therefore stays open,
and hosting is a NO-GO on the evidence below — not because the application cannot be hosted, but
because every candidate examined fails at least one requirement, and the eligibility question for an
operator in Iran is not one this repository can settle.**

| Field | Value |
| --- | --- |
| Prepared | 2026-12-17 |
| Against `main` | `3a462e7815cd4c4a9e29235137edf7c1edd12ef4` |
| Question | can this Flask/Gunicorn/Docker application be served, free of charge and lawfully, to the public, from a host usable by an operator in Iran? |
| Answer | **not verified for any provider.** One candidate is close on technology and fails on stated plan rules; two require a payment card for the free tier; one has no free plan, only an unstated credit; one is card-free but capacity-capped with eligibility doubtful |
| Provider recommended | **none** |
| Decisions made here | none. `D-3`, `D-2`, `D-8` and `D-10` are untouched |

## 1. The requirements the host must meet

The first six are properties of the application and are fixed; the last three are the owner's
constraints. A host that fails any of them is not a candidate, however cheap it is.

| # | Requirement | Value | Source |
| --- | --- | --- | --- |
| R1 | Runs Python 3.11 or later, **or** runs the repository's `Dockerfile` | Python `>=3.11`; image builds in CI | `pyproject.toml`; `.github/workflows/ci.yml` |
| R2 | Serves a WSGI application (a Python host) or a container port | Gunicorn 23, one `gthread` pool | `requirements-deploy.txt`, `gunicorn.conf.py` |
| R3 | Injects `PORT` and terminates TLS in front of the app | `PORT` is honoured; `STRATALAB_BEHIND_PROXY=1` trusts exactly one hop | `gunicorn.conf.py`, `web/app.py` |
| R4 | Allows a 1 MiB request body | larger bodies get the app's styled `413` | `web/app.py` `MAX_CONTENT_LENGTH` |
| R5 | Needs no persistent disk and no database | about 40 MiB resident per worker, no writes | `deployment.md` §1, §11 |
| R6 | Tolerates an idle stop, or does not stop | a stopped instance means a slow first request, not data loss | `deployment.md` §9 |
| R7 | **Free**, without a required payment card or company account | the owner is an individual; the product is free | owner instruction |
| R8 | **Usable lawfully by an operator in Iran**, and reachable from Iran | intended jurisdiction Iran | owner instruction |
| R9 | Free subdomain and TLS on that subdomain | `D-2` (domain) is open, so a provider subdomain is the only honest address | `deployment.md` §8 |

R7–R9 are the ones that decide this assessment, and they are exactly the ones the repository cannot
test. R1–R6 are satisfied by the application itself, and by every candidate below except where noted.

## 2. How the evidence was gathered, and what it cannot show

Every claim about a provider below carries one of three grades, and the grade matters more than the
claim:

| Grade | Meaning |
| --- | --- |
| **[P]** | read on the provider's own page in this session (2026-12-17), URL recorded |
| **[S]** | the provider's own page or staff statement, read through a search result rather than fetched directly in this session |
| **[U]** | not established. Believed, suspected or plausible is not enough, and nothing is asserted |

What this assessment **could not** do, and therefore does not claim:

- It created no account, so no provider's sign-up flow was tested — including whether an Iranian
  address, phone number or IP is accepted at registration.
- It entered no payment details and holds none.
- It ran no access test **from inside Iran**. Whether a deployed instance would be reachable from
  Iran — through Iranian filtering and through any provider-side geo-blocking — is `[U]` for every
  candidate. Nothing in this sandbox can answer it.
- It did not read any provider's full terms of service end to end; where a sanctions or country clause
  was not found in the pages read, that is reported as "not found in the pages read", not as "absent".
- Free tiers change without notice. Every figure below is a reading of a page on 2026-12-17 and must be
  re-read on the day a decision is taken.

## 3. Candidates examined

Five candidates were examined. Three are excluded on the constraints the owner already established and
are listed in §6 rather than re-verified here.

| Provider | Free tier for a web service? | Card required? | Persistent, no sleep? | Python/WSGI or Docker? | Free subdomain + TLS? | Usable from Iran? | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **Koyeb** | **not established** — the plan cards are Pro $29/mo, Scale $299/mo and Enterprise; the FAQ refers to an "included monthly free credit" without stating its size | `[U]` | scale-to-zero, billed per second | container | custom domains free (10) | not reached | **fails R7 as written** (no free plan, only an unquantified credit) |
| **Fly.io** | **$5 of usage per month on the "Free" plan** | **yes — "(with a card)"** | yes (Machines) | container | shared IPv4 + *.fly.dev, TLS | `[U]` | **fails R7** (card) |
| **Northflank** | **yes** — "Sandbox", 2 services, up to $20/mo of resources, "always on, no sleeping" | **yes** — "a valid payment method is required" | yes | container | `[U]` | `[U]` | **fails R7** (card) and the free plan is not for production `[S]` |
| **PythonAnywhere** | **yes** — "Beginner", $0 | not stated on the pricing page `[U]` | yes (WSGI app, always running) | Python WSGI, one web app | `username.pythonanywhere.com` + free SSL | **doubtful** `[S]` | **fails R7/R8 unverified**; 100 CPU-seconds/day is a hard capacity cap |
| **alwaysdata** | **yes** — Free 0 €/month, "available for life" | **no** (free plan needs no card `[S]`) | yes, but the free plan's rules restrict this use `[S]` | Python hosting; WSGI support `[U]` in this session | `account.alwaysdata.net` only on Free + TLS `[U]` | `[U]` | **closest candidate; fails R8 unverified and the free-plan rules `[S]`** |

## 4. Candidate detail

### 4.1 Koyeb — no free plan, only an unquantified credit

Read 2026-12-17 at <https://www.koyeb.com/pricing> **[P]**.

The published plans are **Pro $29/month** ("$10 included compute"), **Scale $299/month** and
**Enterprise**; compute is billed per second and GPU instances are listed by the hour. There is **no
free plan card**. The only "$0" figure in the tables belongs to **Serverless Postgres** ("Free 5h"), not
to a web service, and the page's own FAQ says billing starts *"once you've consumed your included
monthly free credit"* — a credit whose size the page does not state, and which no plan card presents as
a free tier. The FAQ also notes that ten custom domains come with automatic SSL, which is the one
requirement Koyeb clearly satisfies.

**Verdict: fails R7 as written.** The application would run (container, injected port), but "free" here
means an unstated credit on a paid account, and whether a card is required to open one is `[U]` — either
way it is not a free plan the owner can rely on, and it is not a candidate until someone confirms the
credit's size and its conditions in writing. The assessment did not sign up to find out.

### 4.2 Fly.io — free allowance, but only with a card

Read 2026-12-17 at <https://docs.fly.io/about/pricing> **[P]**.

The page states: *"Your personal organization can use the Free plan, with $5 of usage every month"*,
and the plan table spells the condition out: **Free — `$0` monthly fee — "$5 of usage (with a card)"**.
The smallest always-on Machine (`shared-cpu-1x`, 256 MB) is **$2.19 per 30 days**, so this application
(≈40 MiB per worker) would fit inside the allowance. Machines can auto-stop when idle, which suits R6.

Two problems. First, the plan that includes the allowance is not available without a payment method,
which is R7's exclusion; an operator in Iran cannot obtain an internationally accepted card, and using
a third party's card would misrepresent the payer. Second, Fly.io is a US company and the question of
whether it may serve a customer ordinarily resident in Iran is `[U]` here; it is question 11 to the
adviser in [`legal-review-intake.md`](legal-review-intake.md) §6.

**Verdict: fails R7.**

### 4.3 Northflank — free and always-on, but card-gated and "not for production"

Read 2026-12-17 at <https://northflank.com/pricing> **[P]**; the billing documentation was read through
a search result **[S]**.

The **Sandbox** plan is free, includes **2 services**, **up to $20/month of resources** on Northflank
Cloud, and is **"always on, no sleeping"** — technically the best fit of the five, and it deploys the
repository's `Dockerfile` unchanged. It is disqualified twice over:

- The pricing page states, in the Sandbox panel: **"A valid payment method is required to help prevent
  abuse."** The billing docs add that **all** users must add a payment method regardless of plan. That
  is R7's exclusion.
- The same documentation says the free tier **"should not be used for production applications"**. A
  public service is a production application; using the free tier for one would be a terms breach even
  if the card problem were solved.

**Verdict: fails R7, and its own terms exclude the use case.**

### 4.4 PythonAnywhere — genuinely card-free, but capacity-capped and eligibility doubtful

Read 2026-12-17 at <https://www.pythonanywhere.com/pricing/> **[P]**; a staff statement on the
provider's own forum was read through a search result **[S]**.

The **Beginner** plan is $0/month and includes **one web app** at `your-username.pythonanywhere.com`,
**1 web worker**, **512 MB** of file storage, **100 CPU-seconds per day**, no custom domain, and
**free SSL on all accounts including free ones**. There is no Docker, but none is needed: the
application is a WSGI app, and `requirements-deploy.txt` is exactly the install line a WSGI host wants.
The free plan is not stated to sleep.

The blockers are capacity and eligibility:

- **100 CPU-seconds per day** is the hard limit. A calculation is milliseconds of CPU, so this is
  thousands of requests per day rather than dozens — but it is a cap the operator cannot raise without
  paying, and a busy day would take the service down until midnight UTC.
- **Eligibility is doubtful.** In a thread on PythonAnywhere's own forum, a user states they are in Iran
  and cannot pay by card or PayPal, and a **PythonAnywhere staff member replies "Yes, Iran is in the
  same situation"** **[S]**. That is a statement about payment and about the operator, not about free
  accounts; it is enough to make R8 `[U]` and not enough to assert an exclusion. The provider's terms
  read in this session do not contain a country list in the portion fetched **[P, partial]**.
- The free plan allows **HTTP(S)-only outbound access to a whitelist**; this application makes no
  outbound calls, so that is not a constraint here.

**Verdict: fails on capacity headroom and on unverified eligibility. Not recommended.**

### 4.5 alwaysdata — the closest candidate, and it still does not pass

Read 2026-12-17 at <https://www.alwaysdata.com/en/offers/> **[P]**; the plan's rules were read from the
provider's own help site through a search result **[S]**.

The **Free** plan is **0 €/month**, *"For personal needs, an ad-free plan available for life"*, with
**1 GB SSD**, **256 MB RAM**, **¼ CPU** and an **`alwaysdata.net`** address for its sites. It requires
**no payment card** `[S]`. It is a French company (ALWAYSDATA SARL, Paris), which makes it the one
candidate whose jurisdiction is not the United States.

This is the only candidate that is close on R7, and it still fails:

- **Plan rules.** The provider's help page lists what its **free** plan may not do, and two of the
  prohibitions bear directly on a public calculator `[S]`: it may not host *resource-consuming*
  applications, and it may not host *"generic programs intended to run 24/7 without any user
  interaction"*. It also may not be used for **lucrative ends**, and a free profile is **suspended after
  inactivity** (a login is required at least every 120 days for a profile under a year old — the service
  keeps answering, but the account must be tended). A request-driven calculator is not a 24/7 daemon,
  so the first prohibition is arguably satisfied; whether a stranger-facing public tool counts as
  "personal needs" is the provider's call, not this document's.
- **Python WSGI support on the Free plan `[U]`.** alwaysdata's help site was unreachable from this
  sandbox on 2026-12-17, so the site-type list was not read. The plan page advertises sites and the
  provider is widely used for Python; that is not evidence, and the pilot in §7 step 2 exists to
  establish it.
- **TLS on the free subdomain `[U]`** in the pages read; a certificate must be confirmed before launch.
- **Eligibility from Iran `[U]`.** No country restriction was found in the pages read `[P, partial]`,
  and none is asserted absent. Registration requires accurate personal information under the provider's
  general conditions `[S]`; whether it may lawfully contract with a customer in Iran is question 11 to
  the adviser.

**Verdict: closest on technology and on price; not verified as compliant with its own free-plan rules,
not verified for Python support, and not verified for Iran. Not recommended on this evidence.**

## 5. Why this is a structural problem, not a bad shortlist

Three facts interact, and each is outside the repository's control:

1. **Iran is subject to a comprehensive US trade embargo.** US sanctions regulations restrict the
   export of services to Iran, and OFAC's own guidance describes the position of service providers
   dealing with customers ordinarily resident in Iran (OFAC FAQ 37, read 2026-12-17 at
   <https://ofac.treasury.gov/faqs/37>; BIS country guidance at
   <https://www.bis.gov/licensing/country-guidance/iran-export-controls>). Most of the credible free
   container hosts are US companies. **Whether any given provider may serve this operator is a legal
   question for the adviser** (question 11), and this document does not answer it.
2. **Free tiers increasingly require a payment card** to prevent abuse — Fly.io and Northflank state it
   explicitly. A card issued in Iran is not accepted by international processors, so a card requirement
   is not a formality for this operator.
3. **Reachability works in both directions.** Even with a lawful host, an instance may be unreachable
   from inside Iran, or the owner may be unable to reach the provider's dashboard. Both are `[U]`, and
   neither can be tested from this environment.

None of that says a free host does not exist. It says that on 2026-12-17, with the evidence reachable
from this sandbox, **none has been verified** — and a recommendation without that verification would be
the kind of guess this repository forbids elsewhere.

## 6. Excluded without re-verification

Listed for completeness, on the constraints the owner already established; not re-read this session.

| Option | Why it is not a candidate |
| --- | --- |
| Render | the owner's constraint: its terms exclude users located in Iran, and its free services sleep after 15 minutes |
| Hugging Face Spaces (Docker/Gradio) | compute-backed Spaces require a paid plan; it is not a free Docker host |
| GitHub Pages | static file hosting only; it cannot run a Flask backend |
| Free cloud VMs (e.g. an "always free" tier of a large cloud) | all require a card and a verified billing identity, and the free allowances are attached to accounts that this operator cannot complete — `[U]` for each specific provider, and not investigated further because the card requirement decides it |

## 7. What would change this verdict

In the order that would settle it fastest. None of these is an agent action.

1. **Legal advice on the sanctions question** (question 11 in the legal intake): which jurisdictions'
   providers may lawfully serve an operator in Iran, and under what conditions. That narrows the field
   before any technical work.
2. **A pilot on alwaysdata's Free plan**, by the owner, from the owner's own location: does registration
   complete without a card, does the site type **Python WSGI** exist on Free, does a certificate issue
   for `*.alwaysdata.net`, and does the provider object to the use? Each answer is a yes/no, and each
   is `[U]` today. The owner is the only person who can run it, because it requires accepting a
   contract in their own name.
3. **A paid option the owner is willing to accept**, which changes a product constraint (`free`) and is
   therefore an owner decision, not an engineering one. At the prices read here, a 256–512 MB container
   costs a few dollars a month; the repository needs nothing else.
4. **A regional provider** (Iranian or regional hosting) that the owner can pay and that is lawful. It
   was not investigated: this sandbox cannot read such providers' pages reliably, and their terms and
   performance need the owner's own verification.

If none of these produces a usable host, the honest outcome is that the service is demonstrated locally
and not published, and the roadmap's Phase 1 exit does not depend on a public URL.

## 8. What was not done

- No account created anywhere; no sign-up form submitted; no card, bank or identity details entered.
- No VPN, proxy or location change was used, and none should be: every provider examined either permits
  a customer or does not, and misrepresenting location to obtain service is a breach of the terms and
  of the sanctions rules the terms implement.
- No provider's terms were accepted on the owner's behalf.
- No free tier was tested for performance, since none was reachable.
- Nothing in `Dockerfile`, `gunicorn.conf.py`, `wsgi.py` or the application was changed as a result of
  this assessment; it found no reason to change them (see [`deployment.md`](../operations/deployment.md)
  §13).

## Dated addendum — 2026-12-19

This addendum records the following later hosting information without changing the original assessment or approving a provider:

| Provider / option | Later information | Status for production |
| --- | --- | --- |
| Liara | No free tier; the cheapest identified plan was 750,000 Toman per month | not approved or verified for production |
| Gerdoo | 14-day trial with 100,000 Toman credit; this is not permanent free hosting | not approved or verified for production |
| Cloudflare Workers | PR #12 remains an unmerged Draft pilot; the actual Pyodide runtime was not executed and compliance with the Free-plan 10 ms CPU limit remains unverified | not approved or verified for production |

**No provider is approved or verified for production. `D-3` remains OPEN.** No account, production host or deployment is recorded by this addendum.
