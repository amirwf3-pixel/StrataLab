# Deployment notes — hosting the web interface

Status: **prepared, not performed.** These notes describe how to serve the existing application on a
public host and what an operator must still decide and supply. They are the repository side of the
deployment question; they do not accept ADR [0006](../adr/0006-deployment-topology.md) (topology),
which remains `proposed`, and they configure no account, domain or certificate. **No public instance
exists**, so there is no public URL to cite anywhere in this document. The only evidence behind what
follows is a local run of the exact files, recorded in §11.

The application is unchanged by hosting: the same `create_app()` factory serves a laptop and a public
host, and the command-line interface keeps working independently of both.

## 1. What the runtime needs

| Property | Requirement | Source of the number |
| --- | --- | --- |
| Python | 3.11, 3.12 or 3.13 | `requires-python = ">=3.11"`; the CI matrix runs all three |
| Dependencies | `pint` and, with the `web` extra, `flask`; nothing compiled | `pyproject.toml` |
| WSGI server | `gunicorn` 23 | `requirements-deploy.txt`; the bundled launcher is a development server |
| Memory | about 40 MiB resident per worker, engine included | measured locally on one request burst (§11) |
| Disk writes | none — no database, no upload directory, no cache, no session file | the application writes nothing |
| Persistent storage | not required; an ephemeral filesystem is sufficient | as above |
| Outbound network | not required at run time | the web layer imports only the engine; no HTTP client exists |
| Request size | 1 MiB per form submission (`MAX_CONTENT_LENGTH`); larger bodies receive a styled 413 | `web/app.py` |
| Workers | threads are enough: a calculation is milliseconds of CPU | §3 of the Gunicorn configuration |

Because nothing is stored, a redeploy, a restart or a wiped filesystem loses no data. The service is
stateless in the strong sense: two requests are independent, and a result exists only in the browser
that asked for it.

## 2. Files in this repository

| File | Purpose |
| --- | --- |
| `wsgi.py` | WSGI entry point; exports `application` (and `app`) from the same factory the launcher uses |
| `gunicorn.conf.py` | Server configuration, every setting an environment variable with a working default |
| `requirements-deploy.txt` | The two runtime lines: the package with its web extra, and Gunicorn |
| `Dockerfile` | Minimal image, unprivileged user, Gunicorn as the command |
| `.dockerignore` | Keeps the image free of tests, docs, git history and local state |
| `docs/operations/deployment.md` | This document |

Nothing else is needed: there is no build step, no asset pipeline and no database migration.

## 3. Environment variables

Only `PORT` is required on hosts that inject one. The rest have defaults and exist for a deliberate
choice, not for routine tuning.

| Variable | Default | Effect |
| --- | --- | --- |
| `PORT` | `8000` | Port in the default bind address |
| `STRATALAB_BIND` | `0.0.0.0:$PORT` | Full bind address, overriding `PORT` |
| `STRATALAB_BEHIND_PROXY` | unset | `1` makes the application trust **one** proxy's `X-Forwarded-Proto`/`-Host`/`-Port`/`-For` |
| `STRATALAB_HSTS_SECONDS` | unset | When set to a number, `Strict-Transport-Security` is sent **only** over TLS |
| `STRATALAB_WORKERS` | `min(4, cpu_count)` | Worker processes |
| `STRATALAB_THREADS` | `4` | Threads per worker |
| `STRATALAB_TIMEOUT` | `60` | Worker timeout in seconds |
| `STRATALAB_MAX_REQUESTS` | `1000` | Requests per worker before recycling |
| `STRATALAB_LOG_LEVEL` | `info` | Gunicorn log level |
| `STRATALAB_FORWARDED_ALLOW_IPS` | `*` | Which peers may set forwarded headers (see the warning in `gunicorn.conf.py`) |

`STRATALAB_BEHIND_PROXY` is a security switch, not a convenience: without it a forwarded header is
ignored, so a client cannot choose the scheme or host the application believes it is serving. Set it
**only** where a proxy terminates TLS in front of exactly one hop. If the port is reachable directly
as well as through the proxy, do not set it.

## 4. Two recipes

### 4.1 Container

```bash
docker build -t stratalab .
docker run --rm -p 8000:8000 -e STRATALAB_BEHIND_PROXY=1 -e STRATALAB_HSTS_SECONDS=31536000 stratalab
```

The image sets `STRATALAB_BEHIND_PROXY=1` for a platform proxy and runs as uid 10001. Set the HSTS
variable only once TLS in front of the container is confirmed; the header is never sent over plain
HTTP, but a value announced through a misconfigured proxy would be wrong.

### 4.2 A Python host

```bash
python -m venv .venv
.venv/bin/python -m pip install -r requirements-deploy.txt
PORT=8000 STRATALAB_BEHIND_PROXY=1 .venv/bin/gunicorn -c gunicorn.conf.py wsgi:application
```

`requirements-deploy.txt` installs the package from the checkout (`.[web]`), so the server imports the
installed distribution rather than the working directory. Run the command from the repository root so
that `wsgi.py` and `gunicorn.conf.py` are found; a platform that builds a wheel instead can use any
start command of the form `gunicorn -c gunicorn.conf.py wsgi:application` with the package installed.

## 5. Smoke check

Run this against a local instance before pointing a hostname at it, and again after the first
deployment. It checks the page, the security headers, the caching rule and one real calculation.

```bash
BASE=http://127.0.0.1:8000
curl -sS -o /dev/null -w 'start page %{http_code}\n' "$BASE/"
curl -sSI "$BASE/" | grep -iE 'content-security-policy|x-frame-options|cache-control'
curl -sS -o /dev/null -w 'procedure page %{http_code}\n' "$BASE/water-content"
curl -sS -o /dev/null -w 'unknown path %{http_code}\n' "$BASE/no-such-path"
curl -sS -D /tmp/headers -o /tmp/result.json -X POST \
  -d 'mass_unit=g&container_mass=40&container_plus_moist_mass=115&container_plus_dry_mass=100' \
  "$BASE/water-content/result.json"
grep -iE 'cache-control|x-robots-tag|content-disposition' /tmp/headers
python -c 'import json;print(json.load(open("/tmp/result.json"))["result"]["reported_percent"])'
```

A host that insists on a health-check path should be given `/`: it answers `200` without touching
the engine. `/livez`, `/readyz` and `/status` are route-contract targets, not implemented, and
currently answer `404`.

Expected: `200`, `200`, `404`; the header block shows `Content-Security-Policy`, `X-Frame-Options:
DENY` and `public, max-age=300`; the download carries `Cache-Control: no-store`,
`X-Robots-Tag: noindex` and an attachment filename; the last line prints `25.0`. The same command
appears, expanded, in the tests (`tests/web/test_web_response_policy.py`).

## 6. Choosing a free host

The brief requires a free first release, so the host has to satisfy the runtime above **and** be
available without payment. What matters, in order:

1. **Python 3.11+ or a container runtime.** A host that only offers an older interpreter cannot run
   this package; a container host always can, via the `Dockerfile`.
2. **An injected `PORT`** and a proxy that terminates TLS. Both are ordinary on platform hosts.
3. **A request body limit at or above 1 MiB.** Below that, a large sieve table is refused by the
   platform before the application can render its own explanation.
4. **A sleep policy you can accept.** Many free tiers stop an idle instance; the first request after
   that takes seconds to tens of seconds. For a laboratory tool used in bursts this is usually
   acceptable — but it must be stated in the pages if it is noticeable, or the instance must be kept
   warm within the provider's terms.
5. **No required payment card and no required organisation.** The owner is an individual; a host that
   requires a company account or a card is a constraint the owner must resolve, not something the
   repository can work around.

Candidate providers exist across these categories — platform hosts with a free web-service tier,
container hosts with a free allowance, notebook/hosting platforms with a free CPU tier, and
free-forever virtual machines from a cloud provider. **Availability, limits and terms change and none
of them was verified for this assessment** (no account was created, no terms were read in this
session). The check list above, not a provider name, is the decision criterion. Verify the five points
on the provider's own page on the day of the decision.

## 7. Data, privacy and logs

- **Nothing is stored server-side.** A submitted form exists in one request; the response encodes it
  and is then forgotten. There is no database, no session, no cookie and no server-side history.
- **No analytics, no telemetry, no third-party assets.** The pages load one stylesheet and one script
  from the same origin; the content-security policy in `web/app.py` enforces that.
- **Calculation responses are never cached by a shared cache** (`Cache-Control: no-store`) and are
  marked `noindex`, so a result cannot be served to another visitor or picked up by a crawler.
- **Access logs record the request line, not the body.** Gunicorn's access log format is set in
  `gunicorn.conf.py`; a path is logged, a mass is not. A platform's own proxy or CDN may log client
  addresses independently of this application — that is a property of the host, and it belongs in the
  privacy notice the operator still has to supply (D-1).
- **Uploaded data is not "uploaded" anywhere else.** The JSON download is generated in the response
  from the same request; nothing is written to disk.

## 8. HTTPS, domain and canonical URLs

- **TLS is required** for any public instance: the inputs are laboratory data in transit. Every free
  host above terminates TLS at its proxy, so no certificate work is needed in the application.
- **HSTS is opt-in** (`STRATALAB_HSTS_SECONDS`), because the same application also serves plain HTTP
  on a laptop where an HSTS header would be actively harmful.
- **The pages carry no absolute URLs.** Links, assets and form actions are generated relatively, so a
  hostname change needs no code change and no rebuild. Nothing in the application depends on a
  canonical origin — that decision (`D-2`: domain and public name) is still the owner's.
- **Subdomain or custom domain** is a hosting choice. Until `D-2` is answered, a provider subdomain is
  the only honest option, and it must not be presented as the product's permanent address.

## 9. Limits and failure modes

| Limit | What the user sees | What the operator should do |
| --- | --- | --- |
| Body over 1 MiB | The styled "Submission too large" page, status 413 | Keep the form small; the request-size cap is the only bound on the number of sieve rows |
| Idle instance stopped by the host | A slow first request, not an error | Accept it, or keep warm within the provider's terms |
| Worker timeout | The proxy returns its own error page | Not reachable in normal use: a calculation is milliseconds |
| Host memory limit | The process is killed and restarted; no data is lost | Lower `STRATALAB_WORKERS` before raising a plan |
| Traffic spike | Requests queue; threads serve them in turn | Free hosts front the application with their own limiter; see `D-10` |

There is **no in-application rate limiter**. `D-10` (rate-limit model) is open, and inventing one here
would decide it. Until it is answered, the edge limit of the host is the only limit, and that is the
honest description to publish.

## 10. Secrets

None are required and none should be added. The application has no API key, no database credential,
no signing key and no mail credential. Do not put a secret in `STRATALAB_*` variables; they are
configuration, they are not protected, and nothing in the code reads a credential.

## 11. Evidence behind this document

Recorded on 2026-12-17 in the assessment workspace, not on a public host:

- `gunicorn 23.0.0`, one `gthread` worker, this repository's `wsgi.py` and `gunicorn.conf.py`:
  `GET /` returned `200` with the full policy header set and `Cache-Control: public, max-age=300`;
  `POST /water-content/result.json` returned `200` with `no-store`, `noindex` and the attachment
  header; the document's `reported_percent` was `25.0`; a 2 MB body returned the styled `413`; `PUT`
  returned `405` with `Allow` intact.
- Resident memory after a request burst: about 40 MiB for one worker including the engine.
- Configuration parsing is covered by `tests/web/test_wsgi_entrypoint.py`; the response policy by
  `tests/web/test_web_response_policy.py`.
- **Not verified:** any hosted deployment, any provider's current free-tier terms, any DNS or
  certificate configuration, and any monitoring (`D-8`). There is no public URL.

## 12. The owner's minimal action list

1. **Choose the host and its region** (`D-3`) from the check list in §6, and record the answer.
2. **Create the account** in the owner's name — an individual account, not a company's.
3. **Connect this repository** (or push the image built from `Dockerfile`) to the host's free tier.
4. **Set the start command** `gunicorn -c gunicorn.conf.py wsgi:application`, and the single variable
   `STRATALAB_BEHIND_PROXY=1`. Add `STRATALAB_HSTS_SECONDS=31536000` once TLS is confirmed.
5. **Run the smoke check of §5** against the provider hostname and keep the output as the deployment
   record. If a step fails, stop: do not announce the URL.
6. **Decide the domain** (`D-2`), attach it when there is one, and record the canonical origin.
7. **Supply the legal and about content** (`D-1`, `D-7`) before the instance is announced, and record
   approval in [`legal-content-approval.md`](../product/legal-content-approval.md). Until that is
   done, the instance is a demonstration for the owner, not a published service.
8. **Name a monitoring owner** (`D-8`) — even if it is the owner alone — and decide what an outage
   means for a tool that stores nothing.

Steps 1, 2 and 6 are actions only the owner can take. Steps 3–5 are mechanical. Steps 7–8 are the
remaining genuine gates, and no engineering work in this repository substitutes for them.
