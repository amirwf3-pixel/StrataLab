"""Gunicorn configuration for a StrataLab instance on a public host.

Every value is an environment variable with a working default, so a host that
only sets ``PORT`` can start the server with ``gunicorn -c gunicorn.conf.py
wsgi:application``. The defaults assume one free-tier container behind the
platform's reverse proxy: a small worker pool, a thread pool for the cheap
CPU-bound form posts, and a request cap that recycles workers to bound
fragmentation.

Notes for operators:

* ``bind`` defaults to ``0.0.0.0`` because a container's port must be reachable
  from the platform proxy. The bundled ``stratalab-web`` launcher still defaults
  to loopback; use that one for a laptop.
* ``forwarded_allow_ips`` defaults to ``*`` because the proxy address is not
  stable on every free host. That is safe only when the bound port is not
  reachable except through the proxy, which is the case on the hosts described
  in the deployment notes. Set ``STRATALAB_FORWARDED_ALLOW_IPS`` to the proxy
  address when it is fixed.
* Workers are synchronous-by-thread rather than forked-per-core because a
  calculation is milliseconds of work; concurrency here is about accepting
  connections, not about parallelism.
"""

from __future__ import annotations

import multiprocessing
import os


def _env_int(name: str, default: int) -> int:
    """Read a positive integer from the environment.

    Args:
        name: Environment variable name.
        default: Value used when the variable is unset, empty or invalid.

    Returns:
        The parsed value, or ``default``.
    """
    raw = os.environ.get(name, "").strip()
    if not raw:
        return default
    try:
        value = int(raw)
    except ValueError:
        return default
    return value if value > 0 else default


#: Host and port the server binds to. ``PORT`` is what most free hosts inject.
bind = os.environ.get("STRATALAB_BIND") or f"0.0.0.0:{os.environ.get('PORT', '8000')}"

#: Worker processes. One is enough for a demonstration; four covers a small class.
workers = _env_int("STRATALAB_WORKERS", min(4, multiprocessing.cpu_count() or 1))

#: Threads per worker. A request spends its time rendering a template, not waiting.
threads = _env_int("STRATALAB_THREADS", 4)

#: Threaded workers let a slow client hold a connection without blocking the rest.
worker_class = "gthread"

#: A calculation finishes in milliseconds; anything near this is a stuck client.
timeout = _env_int("STRATALAB_TIMEOUT", 60)
graceful_timeout = 30
keepalive = 5

#: Recycle workers periodically: a cheap guard against slow leaks in a long-lived process.
max_requests = _env_int("STRATALAB_MAX_REQUESTS", 1000)
max_requests_jitter = 100

#: Logs go to stdout/stderr, which the host collects. Paths are logged, never form values.
accesslog = "-"
errorlog = "-"
loglevel = os.environ.get("STRATALAB_LOG_LEVEL", "info")
access_log_format = '%(h)s "%(r)s" %(s)s %(b)s %(L)ss'

#: Trust one proxy hop for the scheme, host and client address.
forwarded_allow_ips = os.environ.get("STRATALAB_FORWARDED_ALLOW_IPS", "*")
secure_scheme_headers = {"X-FORWARDED-PROTO": "https"}

#: Applications must not be restarted into a half-written state; nothing is written.
preload_app = False
