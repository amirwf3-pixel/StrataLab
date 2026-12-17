# ADR 0006 — Deployment topology and operational model

- **Status:** proposed — decision pending. This is a **stub**. No decision has been taken, no option
  has been selected, and nothing described here is implemented.
- **Date:** 2026-12-17 (stub created during Phase 0 preparation). Stubs `0007`–`0009` were created by
  the same change and still carry `2026-12-16`; they lie outside this correction pass's permitted file
  set, and roadmap Appendix A.10 records the discrepancy.
- **Applies to:** `src/stratalab/web/app.py` runtime configuration, the process model, the HTTP header
  set, the per-`(endpoint, policy_method)` cache and indexing policy, `/livez`, `/readyz`, `/status`, logging, the container image, the
  deploy and rollback job, and staging.
- **Related:** ADR [0005](0005-web-interface-flask.md) (the framework this topology serves), roadmap
  §10.1–§10.7 and §11 Phases 1–2, roadmap decision D-3 (hosting), D-8 (monitoring), D-10 (rate limits),
  D-12 (CSP).
- **Owner:** unresolved — not established by repository evidence.
- **Roadmap slot:** two parts, two gates, and neither has been accepted. The **registry-shape** part —
  item 4's endpoint-policy registry: where it lives and what data structure holds it — is accepted
  **before** the Phase 1 registry is implemented (roadmap §11 Phase 1, §11.10), because the registry is a
  Phase 1 deliverable and cannot wait for Phase 2. The rest — server, proxy, header set, health, logging,
  image, deploy and rollback — is written **before** the container image and the deploy job land, i.e. in
  Phase 2. Both parts are reviewed as a document (M6).

## Context

The interface currently runs on the Flask development server, bound to the loopback interface, for one
local operator (`src/stratalab/web/app.py:283`). That is documented as intended for local use
(`README.md`), and the framework's own deployment guidance excludes it for anything public.

Nothing about a public deployment exists in the repository today: no WSGI server configuration, no
container image, no header set of any kind, no `after_request` hook, no health endpoints, no rate
limiter, no logging policy, no deploy job. The only error handler is a styled 404
(`app.py:268`). The one caching header in the codebase is `Cache-Control: no-store` on the JSON
download (`app.py:262-265`); the HTML result page sets no cache header at all.

A public deployment therefore forces decisions that are not stylistic: how requests reach the
application, which proxy headers may be trusted, what is cached and what may be indexed, what an
operator sees when a dependency fails, and what is written to logs about a stranger's submission.

## Decision scope

If and when taken, this ADR must record and justify:

1. The WSGI server, its worker class, its process and thread counts, and the request timeout.
2. The proxy in front of it, how TLS terminates, and **how many trusted proxy hops** the application
   consumes for client-identity purposes (the count is security-relevant: a wrong count makes the rate
   limiter key on the proxy address).
3. The complete response-header set and its values, and the route class to which each header applies —
   including the CSP (D-12), `X-Content-Type-Options`, frame embedding, referrer and permissions
   policies, and the HSTS rollout stages with their `max-age` progression.
4. The cache and indexing policy per `(method, URL)` pair, expressed as a rule the application enforces
   centrally rather than per view, **keyed on `(endpoint, policy_method)`** — not on the path and not on
   a broad route class, because `GET` and `POST` on `/procedures/<slug>` are governed independently:
   `no-store` and `X-Robots-Tag: noindex` on every response of every calculation endpoint's entries,
   error responses raised inside a matched view included (roadmap §8.2.3).
   `policy_method` is not always the request method, and this ADR must record the mapping it adopts:
   `GET` consults the endpoint's `GET` entry; an **automatic `HEAD` consults the same `GET` entry**, so
   its status and headers equal the `GET` response's — endpoint identity and policy-method normalization
   are separate concepts, and the inheritance is a policy rule, not a consequence of the framework
   routing `HEAD` to the `GET` view; a **matched automatic `OPTIONS` consults an explicit `OPTIONS`
   entry** owned by the endpoint, never the `GET` entry, and that entry carries `Cache-Control: no-store`
   and `X-Robots-Tag: noindex` — fixed by the proposed policy, with no per-endpoint exception and no
   comparison between entries; a `POST` consults its `POST` entry. The `OPTIONS` entry is a
   policy-registry entry and does not add an `OPTIONS` row to the canonical route table.
   This ADR must also record the **endpoint-policy registry** roadmap §8.2 defines: one logical record per
   endpoint holding that endpoint's entries, with an explicit `OPTIONS` entry present for every registered
   endpoint — `GET`-only, `POST`-only and `GET`+`POST` alike — and never inferred, inherited, defaulted or
   substituted for. Where the registry lives physically (module, table, mapping, decorator) and what data
   structure holds it are decisions this ADR must take **before the registry is implemented**, which is
   in Phase 1, not in Phase 2; the roadmap's requirement is logical only, and nothing in the repository
   implements it today. Roadmap §11 Phase 1 criterion 12 requires two tests of
   it: a structural one that every endpoint's `OPTIONS` entry exists with exactly those two values, and an
   HTTP one that an automatic `OPTIONS` response carries them and not the endpoint's `GET` or `POST`
   policy.
   The key cannot cover an **unmatched** request, which is one with **no matched endpoint**:
   `request.endpoint` and `request.url_rule` are both `None` (framework behaviour, not repository
   behaviour — roadmap §8.2 records the observation). The named cases are a `405`, produced because no
   rule matched the method, and a `404` for a path no rule matched, but the condition is what selects
   the fallback, not the status code — a `429` raised by a `before_request` limiter on such a path is
   unmatched too. This ADR must therefore also record the **fallback**: `Cache-Control: no-store` and
   `X-Robots-Tag: noindex` on every response produced with no matched endpoint; the `405`'s `Allow` set
   re-derived from the URL map's valid methods for the requested path, never from `request.endpoint`;
   and where the fallback is implemented — in the `after_request` hook, in the 404/405 handlers, or in
   both. Roadmap §8.2, §8.2.1 and §8.2.3 state the two rules; this stub adopts neither and decides
   nothing.
5. The health model: what `/livez` asserts (process up), what `/readyz` asserts (registry loads and a
   named fixture executes through `engine.run`), and what failure each returns.
6. What `/status` exposes exactly — versions and a platform-supplied deployment commit, no uptime, no
   clock — and where that commit string comes from.
7. Where logs go, in what format, what they may never contain, and their retention.
8. The deploy trigger, the scope of the credentials the deploy job holds, the rollback mechanism, and
   the minimum staging environment plus how divergence between staging and production is detected.

## What this stub does not decide

- It does not select a hosting platform, region or account holder (that is **D-3**, a user decision).
- It does not select a monitoring owner or alert channel (**D-8**).
- It does not select a domain or public name (**D-2**).
- It does not resolve the rate-limit model (**D-10**) or the CSP strategy (**D-12**); it is the
  document in which their outcomes must be recorded once decided.
- It states no header values. None has been chosen. The roadmap proposes default values in §8.2.3
  (`max-age=300`, `3600`, `86400`, the `immutable` condition on hashed filenames, the redirect's
  `max-age=3600`, and `no-store` + `X-Robots-Tag: noindex` on every endpoint's automatic `OPTIONS` entry —
  the one proposed value that is flat across all endpoints, with no per-endpoint exception); they are
  defaults for this ADR to adopt, change or reject, not decisions, and this stub adopts none of them.
  Changing the `OPTIONS` value is a contract amendment under roadmap §8.2.5, not a header tweak, because
  Phases 1–2 assert it.

## Material carried from the roadmap (positions, not adopted here)

The roadmap records preferred options in §10.2–§10.7. They are repeated here **so that the eventual
decision can consider them**, and are explicitly not adopted by this stub.

They are not all the same kind of statement. Some the roadmap states as **decided** — §10.4 is titled
"Rate-limit model (decided)" and opens "**Selected:**", and §10.5 states staging as a definition —
while others are recommendations. A decision in the roadmap is a **planning selection**: it commits the
plan, and it is the position this ADR must work from. It is not an approved operational decision and
not an implemented control. This ADR must adopt each position explicitly, with its parameters, or
supersede it with recorded reasons.

| Roadmap position | Where |
| --- | --- |
| A single `gthread` process with N threads at launch, with the process count stated publicly because it changes the effective rate limit | §10.2, §10.4 |
| A coarse edge rate limit per client IP plus an in-process backstop; no shared store, no Redis | §10.4 |
| In-process counters reset on restart, documented as a known limitation | §10.4 |
| Staged HSTS (short `max-age` first, then increase), with the OWASP lockout warning recorded | §10.6 |
| Logs never contain request bodies or engineering inputs; IP addresses truncated; retention stated; sentinel test | §10.7 |
| Readiness runs one fixture through `engine.run` and fails closed | §10.2, §11 Phase 2 |
| Promotion by immutable image digest; rollback by redeploying the previous digest, rehearsed once | §10.5 |
| Staging must match production in image, environment, headers and handlers; divergence is a defect | §10.5 |

**The rate-limit model in particular (D-10).** The roadmap's §10.4 selection — a coarse edge limit per
client IP plus an in-process backstop, one `gthread` process at launch, no shared store — is the
position this ADR has to resolve. Three things are still missing and only this ADR can supply them:

1. the numbers: process and thread counts, the per-client window and threshold, and the edge rule;
2. the accepted limitations, stated as limitations: in-process counters reset on restart, and with more
   than one process the effective limit is a multiple of the configured value;
3. the relationship between any **published** limit and the effective one, so the public statement
   remains true when the configuration changes.

Until those are recorded, D-10 is open at the operational level regardless of what the roadmap says,
and no rate limiting is implemented.

## Owner

**Unresolved.** No person, role or team is established by repository evidence as the owner of
deployment decisions, and none is invented here. D-3 and D-8 must name the people who hold the
account and the alerts before this ADR can be completed.

## Decision questions

1. Which WSGI server and worker class, and why is that one sufficient for a single stateless service?
2. How many processes and threads; given that choice, is the in-process limiter exact, and does the
   public statement about limits remain true?
3. How many proxy hops are trusted, and what exactly does that configuration assume about the edge?
4. What is the complete header set, and how is it asserted in tests (M1) and against a deployment (M5)?
5. What are the HSTS stages, the `max-age` values, and the preconditions for each step?
6. Which routes are cacheable, and how is the calculation-route rule enforced so a new route cannot
   silently inherit the wrong policy?
7. What does `/readyz` do when the registry file is missing or the fixture fails, and what does the
   edge do with a failing readiness probe?
8. What is logged, in what format, for how long, readable by whom — and how is the prohibition on
   logging engineering inputs proved?
9. What triggers a deploy, what permissions does the job hold, and how is a bad deploy rolled back?
10. What is the minimum staging definition, and what test detects staging/production divergence?

## Phases in which the full ADR must be completed

- **Stub:** Phase 0 (this file).
- **Registry shape:** settled and accepted **before the Phase 1 registry is written** — item 4's
  physical location and data structure, and nothing else of this ADR. The Phase 1 required changes
  introduce the registry, its per-endpoint records and the structural test, so this part cannot be
  deferred to Phase 2.
- **Full ADR:** **Phase 2**, before `gunicorn.conf.py`, the `Dockerfile`, the header set and the deploy
  job are written. Phase 1 must already have replaced the chart's inline `<style>` block, because the
  strict CSP cannot be enabled before that.
- **Reviews:** M6 (document review) of the registry-shape part in Phase 1, before the registry lands,
  and of the complete ADR in the Phase 2 change that implements it; M5 (deployment verification) after
  staging is up.

## Consequences of leaving it open

Phase 2 cannot start: the header set, the cache policy, the health endpoints, the logging policy and
the deploy job all depend on the topology. Phase 1's registry is halted too: its required changes
introduce the registry, so the registry-shape part of this ADR must be accepted before that work can
begin. Leaving it open also leaves blockers B6–B11 of the roadmap unassignable, and leaves D-10 and
D-12 without a place to be recorded.
