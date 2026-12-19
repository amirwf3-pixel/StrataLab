"""Cloudflare Python Worker entry point for the StrataLab pilot.

This module is the pilot's only Cloudflare-specific code: it builds the same
application ``wsgi.py`` builds and hands it to the WSGI server that Python
Workers ship, which ``workers.wsgi.entrypoint`` requires. Everything after that
— routing, validation, the engine call, rendering, the security and cache
policy — is the unchanged Flask application in ``stratalab.web``.

It lives outside ``src/`` deliberately, so it is not part of the distribution:
the Docker image, the Gunicorn recipe, the CLI and ``pip install stratalab``
never import ``workers``, and the package's runtime dependencies are unchanged.

Run these from this directory: ``cloudflare/pyproject.toml`` is the Worker's
own project, and it already declares Flask, ``pint`` and this checkout's
``stratalab`` as dependencies plus an isolated ``dev`` group holding Cloudflare's
tooling. No extra or dependency group is passed on the command line, because
there is none to pass.

    cd cloudflare
    uv sync                      # flask, pint, stratalab (from ..), workers-py
    uv run pywrangler dev        # local emulation on http://localhost:8787
    uv run pywrangler deploy     # publishes the Worker; see the pilot document

The application object is built once, at import. Python Workers run the entry
module's top-level code at deploy time and snapshot the isolate's memory, so
that cost is paid on deploy rather than per request. That says nothing about the
Free plan's 10 ms CPU budget for a request: whether ``pint``'s unit registry and
a page render fit inside it is unresolved until the Worker is deployed and
measured. See ``docs/operations/cloudflare-workers-pilot.md``.
"""

from __future__ import annotations

from workers import wsgi

from stratalab.web.app import create_app

#: The same application ``wsgi.py`` exports, from the same factory.
app = create_app()

#: Python Workers look for a module-level ``Default`` handler; ``wsgi.entrypoint``
#: builds one from any WSGI application.
Default = wsgi.entrypoint(app)
