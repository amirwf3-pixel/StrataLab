# Cloudflare Workers pilot — Python Workers + Flask

**Status: pilot, not a deployment.** Nothing here replaces the container in `Dockerfile`, and no
Worker has been deployed. The reference deployment is still the Docker/Gunicorn recipe in
[`deployment.md`](deployment.md); this page exists so that the question "could the interface run on
Cloudflare's edge?" can be answered with a configuration and a list of measurements instead of an
opinion.

- Official reference: <https://developers.cloudflare.com/workers/languages/python/packages/flask/>
- Files: `cloudflare/worker.py`, `cloudflare/wrangler.jsonc`, `cloudflare/pyproject.toml`
- Nothing in the package, the CLI, the Dockerfile or the Gunicorn recipe imports `workers`.

## 1. What the pilot consists of

| File | What it does |
| --- | --- |
| `cloudflare/worker.py` | Builds the application with `create_app()` — the same factory `wsgi.py` uses — and passes it to `workers.wsgi.entrypoint(app)`, which is the handler Python Workers dispatch to |
| `cloudflare/wrangler.jsonc` | Worker `stratalab-pilot`, `main: worker.py`, `compatibility_flags: ["python_workers"]`, `compatibility_date: "2026-12-19"`, `workers_dev: true`. No route, no custom domain, no KV/D1/R2/Durable Objects/Queues/service bindings |
| `cloudflare/pyproject.toml` | The Worker's own dependency set (`flask`, `pint`, `stratalab` from this checkout) plus an isolated `dev` dependency group holding Cloudflare's tooling (`workers-py`, `workers-runtime-sdk`) |

### Why the Worker has its own project file

`pywrangler sync` vendors **`[project.dependencies]` of the nearest `pyproject.toml` and nothing else**
— not extras, not dependency groups (it is `parse_requirements()` in `pywrangler/resolve.py`, read in
`workers-py` 1.17.10). The library's runtime dependency is `pint` alone and `flask` lives in the `web`
extra, so a Worker pointed at the repository root would be deployed **without Flask and without the
package itself** and would fail on import. `cloudflare/pyproject.toml` declares the three packages the
Worker needs, and the library's own `pyproject.toml` is unchanged: same `requires-python = ">=3.11"`,
same dependencies, same extras.

## 2. Commands

Prerequisites: Node 18+ (wrangler), [uv](https://docs.astral.sh/uv/), and a Cloudflare account only for
the last step. The Worker runs on **CPython 3.14** — a `compatibility_date` of 2026-12-19 selects the
`python_workers_314` runtime, which Cloudflare gates from 2026-09-08 — so `uv` will fetch a 3.14
interpreter if the machine has none.

```bash
cd cloudflare

# 1. Resolve and install the Worker's dependencies (flask, pint, stratalab from ..).
uv sync

# 2. Vendor them for Pyodide and start the local emulator on http://localhost:8787.
#    `pywrangler dev` runs `sync` itself; run it explicitly to see the vendoring output.
uv run pywrangler sync
uv run pywrangler dev

# 3. In another shell, against the emulator:
BASE=http://localhost:8787
curl -sS -o /dev/null -w 'start %{http_code}\n' "$BASE/"
curl -sS -o /dev/null -w 'water content %{http_code}\n' "$BASE/water-content"
curl -sS -o /dev/null -w 'css %{http_code}\n' "$BASE/static/app.css"
curl -sS -D - -o /tmp/r.json -X POST \
  -d 'mass_unit=g&container_mass=40&container_plus_moist_mass=115&container_plus_dry_mass=100' \
  "$BASE/water-content/result.json"
python3 -c 'import json;print(json.load(open("/tmp/r.json"))["result"]["reported_percent"])'  # 25.0

# 4. Publish to https://stratalab-pilot.<account>.workers.dev (needs `wrangler login`
#    or CLOUDFLARE_API_TOKEN in the environment — never in the repository).
uv run pywrangler deploy

# 5. Undo everything: one command, and the Worker and its workers.dev hostname are gone.
npx wrangler delete stratalab-pilot
```

Generated locally and ignored by git: `node_modules/`, `.wrangler/`, `python_modules/` (the vendored
packages), `uv.lock`, `.venv/`, `.venv-workers/`.

## 3. What was verified in this repository, and with what

| Check | How | Result |
| --- | --- | --- |
| `wrangler.jsonc` is valid and accepted by wrangler | `npx --yes wrangler@latest deploy --dry-run --outdir /tmp/cf-dry` (wrangler 4.176.0) in `cloudflare/` | passes: `Total Upload: 1.66 KiB / gzip: 0.86 KiB`, `--dry-run: exiting now` |
| The config declares the Python runtime and the Worker name | `tests/meta/test_cloudflare_pilot.py` | pass |
| The config declares no paid resource, service or custom domain | same test | pass |
| The entry point wrangler names exists | same test | pass |
| The Worker's dependency list is the complete vendored set | same test (reads `cloudflare/pyproject.toml`) | pass |
| The entry point hands a Flask app to `wsgi.entrypoint` | same test, with `workers` stood in for | pass |
| The dependency set resolves | `uv sync` in `cloudflare/` in a scratch copy with the floor relaxed to 3.11 (no 3.14 available here) | resolves and installs flask 3.1.3, pint, stratalab 0.1.0 from `..`, workers-py 1.17.10, workers-runtime-sdk 1.9.7 |
| A non-editable install carries the templates and static files | `python -m build --wheel`, then listing the wheel | `stratalab/web/templates/*` (8), `stratalab/web/static/*` (2), `core/references/data/standards.toml`, `py.typed` |
| Bundle weight, for the 64 MiB Worker limit | `du` + `tar \| gzip -9` over the vendored packages | 4.7 MiB raw, **1.00 MiB gzipped** — well inside the limit |
| The application the Worker serves answers every route | a WSGI harness that imports `cloudflare/worker.py` (with `workers` stood in for) and drives `module.app` at `https://stratalab-pilot.example.workers.dev`: `/` 200, three procedure pages 200, valid water content 200 with `25.0 %`, JSON download 200 with `reported_percent = 25.0` and `no-store`, specific gravity 200, PSD page 200, invalid input 400 with an invalid state, engine refusal page, `/static/app.css` and `/static/app.js` 200 with `text/css`, CSP/X-Frame-Options/Referrer-Policy/Permissions-Policy present, no HSTS over plain http, same-origin POST 200, cross-origin POST 403, unknown path 404, body over 1 MiB 413 | **29/29 checks pass** |

## 4. What was **not** verified — and cannot be, from this environment

**`pywrangler dev` did not run.** Two blockers, both environmental, both reproduced:

1. `uv sync` in `cloudflare/` needs CPython 3.14 and downloads it from
   `github.com/astral-sh/python-build-standalone/releases/download/…` — the download host is not
   reachable here (`client error (Connect)`, `tls handshake eof`).
2. `pywrangler sync` resolves Pyodide wheels from `https://index.pyodide.org/…` (0.27.7 for 3.12,
   `314.0.7` for 3.14) — also unreachable (`000` from `curl`). Without vendored `python_modules/`, no
   Worker bundle can be built, and `wrangler dev` cannot fetch the Pyodide runtime either.

Consequently **none of the following has been observed**, and no claim in this document rests on them:

- that the Worker boots under workerd/Pyodide at all;
- that Jinja2 finds `stratalab/web/templates/*.html` and that Flask's static route serves
  `app.css`/`app.js` from the vendored package inside the Pyodide filesystem;
- that `request.scheme` is `https` and `request.host` is the public hostname as `workers.wsgi`
  presents them — if either differs, the same-origin guard refuses **every** form POST with 403, the
  exact defect the browser suite found in the Gunicorn path in PR #11;
- that `pint` imports and builds its unit registry in Pyodide memory;
- any CPU figure. **The Free plan's 10 ms CPU limit per HTTP request has not been measured, and local
  emulation would not measure it**: Cloudflare's own limit table says the average Worker uses ~2.2 ms
  and that server-side rendering typically costs 10–20 ms, which is the class this interface is in.

## 5. Risks, in the order they would bite

| # | Risk | Why it is credible | What would settle it |
| --- | --- | --- | --- |
| 1 | **10 ms CPU per request on the Free plan** | Every page renders Jinja2 server-side, and the result pages call `pint`-backed formatting; Cloudflare documents SSR at 10–20 ms. Exceeding it is not a slow page — it is **Error 1102, `Worker exceeded resource limits`** | Deploy and read `exceededCpu` in **Metrics → Errors by outcome** (or `wrangler tail`), for `/`, `/water-content` GET, and a POST result page |
| 2 | **CPython 3.14 runtime** | The pinned compatibility date selects the 3.14 runtime; this project's CI matrix is 3.11/3.12/3.13 and nothing in the repository has ever executed the library on 3.14 | Run the suite on 3.14 in CI; nothing else substitutes |
| 3 | **Pyodide is not CPython-on-Linux** | Templates and static files are read from the filesystem, and `importlib.metadata.version("stratalab")` reads distribution metadata; both depend on the bundle's virtual filesystem. The fallback label ("development checkout") covers the second, nothing covers the first | `pywrangler dev`, then a deployment, checking the rendered pages and `/static/app.css` |
| 4 | **Proxy and scheme handling** | The app trusts no forwarded headers on Workers (`STRATALAB_BEHIND_PROXY` unset) and compares `Origin` against `request.scheme`/`request.host`; `workers.wsgi` decides both | One browser form submission against the deployed Worker |
| 5 | **128 MB memory per isolate** | Pyodide plus `pint`'s registry plus a request is unknown here; the local Gunicorn footprint (~40 MiB/worker) says nothing about Wasm | Deployment metrics |
| 6 | Nothing to fall back on at the edge | No logs beyond Workers Logs/`wrangler tail`, no shell, no `curl` inside, and a 1 s startup budget that the memory snapshot is meant to cover | Accepted for a pilot; disqualifying for the reference deployment until measured |

## 6. Recommendation

**NO-GO for production on the Free plan; GO only as a bounded experiment.** The configuration in this
directory is complete and its wiring is tested, but the one number that decides the question — CPU per
request — cannot be produced without deploying, and the documented behaviour when it is exceeded is a
hard `1102` for the visitor, not degradation. If the owner wants the experiment: deploy to
`workers.dev`, drive the four pages plus one POST, read the outcome, and treat a single `exceededCpu`
as a NO-GO for Free. The Workers **Paid** plan raises the CPU ceiling (up to 5 minutes) and is the only
version of this path worth comparing with the Docker deployment, at which point the comparison is
$5/month against a VPS — not a technical question.

The Docker/Gunicorn deployment remains the reference, and nothing in this pilot changes it, the
calculations, the procedure contracts, the Flask routes or `v0.1.0`.
