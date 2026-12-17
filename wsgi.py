"""WSGI entry point for a hosted instance.

A WSGI server imports the module-level ``application`` callable; nothing else in
this file runs. The application is the same object ``stratalab-web`` builds, so
a hosted instance and a local one behave identically apart from the bind address
and, when ``STRATALAB_BEHIND_PROXY=1``, the trust placed in one proxy's
forwarded headers.

The package must be importable, which means installed rather than merely
checked out: ``pip install ".[web]"`` provides the application, the templates
and the static files. ``docs/operations/deployment.md`` gives the full recipe.

Usage::

    gunicorn -c gunicorn.conf.py wsgi:application
"""

from __future__ import annotations

from flask import Flask

from stratalab.web.app import create_app

application: Flask = create_app()

#: Alias for servers configured with the more common convention.
app: Flask = application
