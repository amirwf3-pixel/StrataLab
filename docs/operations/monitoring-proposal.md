# Monitoring and operating a free single-operator instance — `D-8` and `D-10`

**Status: proposal. Nothing in it is running, and no monitoring owner is named.** No alert channel
exists, no uptime check exists, and no person is responsible for noticing an outage today. This
document separates what the owner must decide and own from what the repository can hold, so that
neither is mistaken for the other.

| Field | Value |
| --- | --- |
| Prepared | 2026-12-17 |
| Against `main` | `3a462e7815cd4c4a9e29235137edf7c1edd12ef4` |
| Gates it addresses | `D-8` (monitoring owner and alert channel), `D-10` (rate-limit model) — **both stay open** |
| Decisions made here | none. Nothing is assigned, configured or published |

## 1. What monitoring a stateless tool actually needs

The application stores nothing: no database, no account, no upload directory, no cache
([`deployment.md`](deployment.md) §1, §7). That changes the shape of the problem:

| Property | Consequence for monitoring |
| --- | --- |
| Nothing is stored | an outage loses no user data. There is nothing to restore, so there is no backup check and no recovery-time objective |
| Every response is computed on demand | a "slow" instance is a compute or proxy problem, not a queue; the only useful latency signal is a real page load |
| The only persistent artefact is the host's access log | log review is about abuse and capacity, not about user data (the log holds client addresses; see the legal intake §3) |
| Availability is the product | if the page does not load, the service does not exist. This is the one signal that matters |
| Free tier | the host may stop an idle instance; a "down" result can be a cold start, not a fault. The check must distinguish them |

So the smallest viable arrangement is: **one external check that loads `/` and says so when it cannot,
one human who receives that message, and a written statement of what an outage means.** Everything else
is optional.

## 2. The role only the owner can fill

| Item | State | Who |
| --- | --- | --- |
| **Monitoring owner** — the person who receives alerts and acts | **not assigned** | the owner. It may be the owner alone; naming it is the act, and no agent can perform it |
| Alert destination — an address or channel that will actually be read | **not chosen** | the owner |
| Decision: what counts as an outage worth acting on | **not decided** | the owner |
| Decision: rate-limit model (`D-10`) | **open** | the owner |

A named role with no channel is not monitoring; a channel with no named person is not either. Both
halves are owner acts, and both are recorded nowhere today.

## 3. Technical monitoring the repository can hold

Three options, smallest first. Option A is already possible; Option B is a proposal with exact text;
Option C is a change of infrastructure and is not proposed here.

### Option A — a scripted smoke check (exists today, as a procedure)

[`deployment.md`](deployment.md) §5 is a `curl` sequence that checks a page, its headers and one real
calculation. Run by hand after a deployment and after any incident, it answers "is the deployment
answering correctly", which an uptime ping does not. It is a **manual** step: nothing schedules it, and
nothing reports its result. Making it a five-minute habit after each deploy is the cheapest real
improvement available, and it costs no account.

### Option B — a scheduled GitHub Actions check (proposed, **not added**)

The repository already has a GitHub Actions workflow; a scheduled job in the same place needs **no new
account and no third-party service**, and GitHub's own failure notification goes to the owner's account
email. It is not added by this document because it would run red every 15 minutes until a public URL
exists, and because adding CI work is not a documentation change. The exact job, to be added once `D-3`
and `D-8` are settled:

```yaml
name: Availability

on:
  schedule:
    - cron: "*/30 * * * *"   # every 30 minutes; GitHub may delay scheduled runs under load
  workflow_dispatch:

permissions:
  contents: read

jobs:
  probe:
    name: The public page answers
    runs-on: ubuntu-latest
    steps:
      - name: Check the start page and one calculation page
        env:
          PUBLIC_URL: ${{ vars.STRATALAB_PUBLIC_URL }}
        run: |
          if [ -z "$PUBLIC_URL" ]; then
            echo "STRATALAB_PUBLIC_URL is not set; nothing to probe."; exit 0
          fi
          for path in / /water-content; do
            code=$(curl -sS -o /dev/null -w '%{http_code}' --max-time 30 "$PUBLIC_URL$path") || code=000
            echo "$path -> $code"
            [ "$code" = "200" ] || { echo "::error::$path returned $code"; exit 1; }
          done
```

What it would and would not do:

| It would | It would not |
| --- | --- |
| notice that the host stopped answering, and fail the run, which notifies the owner's GitHub email | wake a sleeping instance before the check; a cold start that finishes inside 30 s passes, which is correct for this service |
| run from GitHub's network, which is outside Iran and therefore tests reachability from abroad only | prove reachability from Iran, which no check in this repository can do |
| cost nothing on a public repository | retry, escalate, page anyone, or measure latency trends usefully |

### Option C — an uptime service (not proposed)

Any third-party checker needs an account, usually a paid tier for sub-hourly checks and a second
channel (SMS or a chat app) that also needs an account. For a single-operator free instance that is
more surface than the problem warrants, and it adds a third party to the privacy notice
([`legal-review-intake.md`](../product/legal-review-intake.md) §4). If the owner prefers one, the
requirements are: HTTPS check of `/`, ≤ 30-minute interval, email alert, no JavaScript challenge on the
page being checked.

## 4. What an outage means, so the alert has a meaning

| Situation | Is it an incident? | Response |
| --- | --- | --- |
| `/` returns non-200 for more than 15 minutes | **yes** | restart or redeploy from the host's dashboard; re-run the smoke check |
| `/` takes 30–60 s once, then answers | **no** — cold start after an idle stop | note the sleep policy in the pages if it is frequent |
| `404` on a procedure page | **yes, configuration** | check the deployed commit and the route table |
| `413` on a normal-size submission | **yes** — request cap or proxy limit changed | compare the host's body limit with 1 MiB |
| TLS error or certificate warning | **yes** | the host's certificate; do not announce the URL until resolved |
| Traffic spike, slow responses | **capacity** | the host's edge limit is the only limiter; see `D-10` |
| A calculation returns a wrong number | **no monitor sees this** | the engine's own tests and the verification documents are the control; a user report is the only signal |

Since nothing is stored, an outage is an availability event only: no data is lost, no user needs to be
told anything, and there is nothing to reconcile afterwards. That is the honest severity model, and it
should be written down by the owner rather than assumed.

## 5. `D-10` — the rate-limit model, as options

The application has **no rate limiter**, and the repository deliberately does not add one: the choice
between these options decides how the service treats a stranger, and that is the owner's call.

| Option | What it costs | What it does | What it cannot do |
| --- | --- | --- | --- |
| **A. Host edge limit only** (today's state) | nothing | absorbs floods at the proxy; the limit is the provider's and is documented in their terms | be stated precisely in the pages, because the number belongs to the host and can change |
| **B. Publish the edge limit as the model** | a sentence in the terms and a decision by the owner | honest, free, and accurate while the host is unchanged | survives a host change only with a documented re-check |
| **C. Add an in-application limiter** | a new dependency, in-process state, a new failure mode, and a decision about what a legitimate user sees | a number the operator controls; per-IP limiting needs the client address, which is only trustworthy behind one proxy | work across more than one worker without shared state; break a shared address behind a university NAT |
| **D. A CDN or WAF in front** | an account, a DNS change, a new third party in the privacy notice | strong protection, cache rules | contradicts "free and minimal", and adds a data processor |

**Recommendation, not a decision: A with B recorded.** It is what the software already does, it needs
no new dependency, and the only missing piece is the owner writing down that the host's edge limit is
the accepted model. Option C is the one to reach for only if abuse actually happens, and at that point
the requirement will be informed by what the abuse was.

## 6. What this proposal is not

- It does not assign the monitoring role, name a person, or claim that monitoring is active. **No
  monitoring exists.**
- It does not add a workflow, a checker, an alert channel or a dependency.
- It does not decide `D-8` or `D-10`, and it does not change any page.
- It does not claim that an availability check says anything about the correctness of a calculation.
