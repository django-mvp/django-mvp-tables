"""Fixtures shared across the test suite."""

import fcntl
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
from django import template as dj_template
from django.template import Context
from django_cotton.compiler_regex import CottonCompiler


@pytest.fixture(scope="session")
def render():
    # No request is involved, which holds components to rendering anywhere a
    # template does, including outside the request cycle.
    compiler = CottonCompiler()

    def render_source(source, **context):
        return dj_template.Template(compiler.process(source)).render(Context(context))

    return render_source


@pytest.fixture(scope="session")
def project_stylesheet():
    """Build the demo's stylesheet, which a browser test measures the page against.

    The table's rules reach the page through the project's build, so a page without
    the built file is unstyled and every measurement on it is wrong.
    """
    npm = shutil.which("npm")
    if npm is None:
        pytest.skip("Node is not installed, and the Tailwind build runs on it")
    root = Path(__file__).resolve().parent.parent
    install = [npm, "install", "--silent", "--no-audit", "--no-fund"]
    build = [sys.executable, "manage.py", "mvp_tailwind", "build"]
    # Every xdist worker runs this fixture, and two installs or two builds in one
    # directory trample each other, so they take turns.
    with (root / ".tailwind-build.lock").open("w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        subprocess.run(install, cwd=root, check=True, capture_output=True)  # noqa: S603
        built = subprocess.run(  # noqa: S603
            build, cwd=root, capture_output=True, text=True, check=False
        )
    assert built.returncode == 0, built.stderr


@pytest.fixture(scope="session")
def chromium(project_stylesheet):
    # Locally a missing browser skips. In CI it fails, because a checks page
    # cannot tell a skipped test from a passing one.
    from playwright.sync_api import Error, sync_playwright

    try:
        with sync_playwright() as playwright:
            playwright.chromium.launch().close()
    except (Error, ImportError) as exc:  # pragma: no cover - environment probe
        unavailable = f"no chromium available to measure the page with: {exc}"
        if os.environ.get("CI"):
            pytest.fail(
                f"{unavailable}\n\nThe tests workflow installs chromium through "
                "the shared workflow's `install-playwright` input. Reaching this "
                "means that input was dropped or its install step did not run.",
                pytrace=False,
            )
        pytest.skip(unavailable)


@pytest.fixture
def product(db):
    from tests.factories import ProductFactory

    return ProductFactory()


def pytest_collection_modifyitems(config, items):
    """Mark every browser test ``e2e``.

    A test is a browser test when its fixtures reach Playwright's ``browser``.
    Marking here means a new browser test cannot miss the marker, and
    ``pytest -m "not e2e"`` is the whole suite without them.
    """
    for item in items:
        if "browser" in item.fixturenames:
            item.add_marker(pytest.mark.e2e)
