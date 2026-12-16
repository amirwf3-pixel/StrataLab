"""The StrataLab graphical interface.

This package is a presentation layer only. It builds the input documents the
command line accepts, runs them through the same registered procedures, and
renders the same output documents
:mod:`stratalab.serialization` produces for the CLI. No engineering value is
computed, rounded or inferred here.
"""

from __future__ import annotations

from stratalab.web.app import PAGES, Page, create_app, main

__all__ = ["PAGES", "Page", "create_app", "main"]
