"""Fixtures for the browser suite.

The tests here drive a real browser. They are the only place in this repository
that does, and they are the only place where ``playwright`` is imported, so a
checkout without the ``browser`` extra skips the module instead of failing.

Two things are started once per run:

* the application, through the repository's own deployment entry point
  (``gunicorn -c gunicorn.conf.py wsgi:application``) on a free loopback port,
  because a browser test that only exercises Flask's test client proves nothing
  about what a browser receives;
* the browser named by ``BROWSER`` (``chromium`` by default, ``firefox`` when CI
  runs the second leg), headless.

Screenshots and the server log are written to ``tests/browser/artifacts`` (or
``STRATALAB_BROWSER_ARTIFACTS``), which CI uploads and git ignores.
"""

from __future__ import annotations

import os
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
ARTIFACTS = Path(
    os.environ.get("STRATALAB_BROWSER_ARTIFACTS", str(REPO_ROOT / "tests/browser/artifacts"))
).resolve()


def free_port() -> int:
    """Return a port that was free a moment ago on the loopback interface.

    Returns:
        The port number.
    """
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def wait_for_server(url: str, process: subprocess.Popen[bytes], log: Path) -> None:
    """Block until the server answers, or fail with its log.

    Args:
        url: The address to poll.
        process: The server process, so a crash is reported instead of waited on.
        log: File the server's output is being written to.

    Raises:
        RuntimeError: If the server exits or never answers within 90 seconds.
    """
    deadline = time.monotonic() + 90
    while time.monotonic() < deadline:
        if process.poll() is not None:
            raise RuntimeError(f"the server exited with {process.returncode}:\n{log.read_text()}")
        try:
            with urllib.request.urlopen(url, timeout=2) as response:
                if response.status == 200:
                    return
        except (urllib.error.URLError, ConnectionError, TimeoutError):
            time.sleep(0.25)
    raise RuntimeError(f"the server did not answer {url} within 90 s:\n{log.read_text()}")


@pytest.fixture(scope="session")
def artifacts() -> Path:
    """Return the directory screenshots are written to.

    Returns:
        The artifact directory, created if needed.
    """
    ARTIFACTS.mkdir(parents=True, exist_ok=True)
    return ARTIFACTS


@pytest.fixture(scope="session")
def base_url(artifacts: Path) -> Iterator[str]:
    """Serve the application with gunicorn and yield its address.

    Yields:
        The base URL, without a trailing slash.

    Raises:
        RuntimeError: If the server cannot be started or never answers.
    """
    port = free_port()
    log = artifacts / "server.log"
    environment = {
        **os.environ,
        "STRATALAB_BIND": f"127.0.0.1:{port}",
        "STRATALAB_WORKERS": "1",
        "STRATALAB_THREADS": "2",
        "STRATALAB_MAX_REQUESTS": "0",
        "STRATALAB_LOG_LEVEL": "warning",
    }
    command = [
        sys.executable,
        "-m",
        "gunicorn",
        "-c",
        "gunicorn.conf.py",
        "wsgi:application",
    ]
    with log.open("w", encoding="utf-8") as handle:
        process = subprocess.Popen(
            command,
            cwd=REPO_ROOT,
            stdout=handle,
            stderr=subprocess.STDOUT,
            env=environment,
        )
        try:
            url = f"http://127.0.0.1:{port}"
            wait_for_server(f"{url}/", process, log)
            yield url
        finally:
            process.terminate()
            try:
                process.wait(timeout=15)
            except subprocess.TimeoutExpired:  # pragma: no cover - a stuck server
                process.kill()


@pytest.fixture(scope="session")
def browser(base_url: str, artifacts: Path) -> Iterator[Any]:
    """Launch the browser named by ``BROWSER`` and record its version.

    Yields:
        The Playwright ``Browser`` object.
    """
    sync_api = pytest.importorskip("playwright.sync_api")
    name = os.environ.get("BROWSER", "chromium")
    with sync_api.sync_playwright() as playwright:
        engine = getattr(playwright, name)
        launched = engine.launch()
        (artifacts / "environment.txt").write_text(
            "\n".join(
                [
                    f"browser: {name}",
                    f"browser version: {launched.version}",
                    f"playwright: {_playwright_version()}",
                    f"python: {sys.version.split()[0]}",
                    f"platform: {sys.platform}",
                    f"base url: {base_url}",
                ]
            )
            + "\n",
            encoding="utf-8",
        )
        try:
            yield launched
        finally:
            launched.close()


def _playwright_version() -> str:
    """Return the driver version, read without importing the package at module level.

    Returns:
        The version string, or ``unknown``.
    """
    try:
        from importlib.metadata import version

        return version("playwright")
    except Exception:  # the version is a record, never a pass condition
        return "unknown"


@pytest.fixture
def context(browser: Any) -> Iterator[Any]:
    """Return a fresh browser context at the default viewport.

    Yields:
        The context, closed afterwards.
    """
    created = browser.new_context(viewport={"width": 1280, "height": 900}, device_scale_factor=1)
    try:
        yield created
    finally:
        created.close()


@pytest.fixture
def page(context: Any) -> Iterator[Any]:
    """Return a page that records console errors and page errors.

    Yields:
        The page. Collected messages are attached as ``page.console_errors`` and
        ``page.page_errors`` for the tests that assert a clean console.
    """
    opened = context.new_page()
    opened.console_errors = []  # type: ignore[attr-defined]
    opened.page_errors = []  # type: ignore[attr-defined]
    opened.on("console", lambda message: _record(opened, message))
    opened.on("pageerror", lambda error: opened.page_errors.append(str(error)))  # type: ignore[attr-defined]
    try:
        yield opened
    finally:
        opened.close()


def _record(page: Any, message: Any) -> None:
    """Keep console messages of type ``error``.

    Args:
        page: The page the listener belongs to.
        message: The console message.
    """
    if message.type == "error":
        page.console_errors.append(message.text)
