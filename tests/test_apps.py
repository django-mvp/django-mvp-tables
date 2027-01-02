"""The stylesheet the app names produces every class the package writes."""

import json
import re
import shutil
import subprocess
from os.path import relpath
from pathlib import Path

import pytest
from django.apps import apps

import mvp_tables
import tests.npm
from mvp_tables.badges import Badge
from tests.npm import ATTEMPTS, install_packages

REPO_ROOT = Path(__file__).resolve().parent.parent
TEMPLATES = Path(mvp_tables.__file__).parent / "templates"
VARIANTS = [
    "neutral",
    "primary",
    "secondary",
    "accent",
    "info",
    "success",
    "warning",
    "error",
]
STYLES = ["soft", "outline", "dash", "solid", "ghost"]
SIZES = ["xs", "sm", "md", "lg"]
ALIGNMENTS = ["start", "center", "end"]
TEMPLATE_CLASS = re.compile(r"""(?<![:\w-])class=(["'])(.*?)\1""", re.DOTALL)
TEMPLATE_CODE = re.compile(r"\{%.*?%\}|\{\{.*?\}\}|\{#.*?#\}", re.DOTALL)
CLASS_SELECTOR = re.compile(r"\.((?:\\.|[^\s\\.,:{}>+~\[\]()])+)")
ESCAPE = re.compile(r"\\([0-9a-fA-F]{1,6}) ?|\\(.)", re.DOTALL)
# Written on markup so a script or a project's own stylesheet can find it. The
# package's own `mvp-` rules are in tables.css and `mvpl-` ones are django-mvp-layout's.
HOOK = re.compile(r"mvpl?-.+|sort-icon(-asc|-desc)?")
# A word inside a class attribute that is not a class: a Cotton dictionary.
NOT_A_CLASS = re.compile(r"[{}'\",:]")


def template_classes():
    """Return every class a template writes outside a tag or a variable."""
    return {
        name
        for path in TEMPLATES.rglob("*.html")
        for match in TEMPLATE_CLASS.finditer(
            TEMPLATE_CODE.sub(" ", path.read_text(encoding="utf-8"))
        )
        for name in match.group(2).split()
        if not NOT_A_CLASS.search(name)
    }


def python_classes():
    """Return every class the badge and column code puts together from a value."""
    badges = {
        name
        for variant in [None, *VARIANTS]
        for style in STYLES
        for size in SIZES
        for name in Badge.class_list(variant, style, size).split()
    }
    icons = {f"text-{variant}" for variant in VARIANTS}
    aligned = {f"text-{align}" for align in ALIGNMENTS}
    return badges | icons | aligned


def selector_names(stylesheet):
    """Return the class names a stylesheet has a rule for."""
    return {
        ESCAPE.sub(unescaped, escaped) for escaped in CLASS_SELECTOR.findall(stylesheet)
    }


def unescaped(match):
    """Return the character a CSS escape stands for."""
    hexadecimal = match.group(1)
    return chr(int(hexadecimal, 16)) if hexadecimal else match.group(2)


def without_rule(written, produced):
    """Return the classes written that the build has no rule for."""
    return {
        name for name in written if name not in produced and not HOOK.fullmatch(name)
    }


@pytest.fixture(scope="session")
def produced(tmp_path_factory):
    """Build the file the app names with Tailwind, as a project's build imports it."""
    config = apps.get_app_config("mvp_tables")
    source = Path(config.path) / config.tailwind_css
    npm = shutil.which("npm")
    if npm is None:
        pytest.skip("Node is not installed, and the Tailwind build runs on it")
    versions = json.loads((REPO_ROOT / "package.json").read_text(encoding="utf-8"))[
        "devDependencies"
    ]
    root = tmp_path_factory.mktemp("tailwind")
    install = [
        npm,
        "install",
        "--silent",
        "--no-audit",
        "--no-fund",
        *(f"{name}@{version}" for name, version in versions.items()),
    ]
    install_packages(install, cwd=root)
    (root / "entry.css").write_text(
        f'@import "tailwindcss" source(none);\n'
        f'@plugin "daisyui";\n'
        f'@import "{relpath(source, root)}";\n',
        encoding="utf-8",
    )
    build = [root / "node_modules" / ".bin" / "tailwindcss", "-i", "entry.css"]
    built = subprocess.run(  # noqa: S603
        [*build, "-o", "out.css"], cwd=root, capture_output=True, text=True, check=False
    )
    assert built.returncode == 0, built.stderr
    return selector_names((root / "out.css").read_text(encoding="utf-8"))


class TestTailwindSource:
    def test_every_class_in_the_templates_gets_a_rule(self, produced):
        written = template_classes()

        assert "badge" in written
        missing = without_rule(written, produced)
        assert not missing, f"The templates write classes with no rule: {missing}"

    def test_every_class_built_from_a_value_gets_a_rule(self, produced):
        written = python_classes()

        assert "badge-success" in written
        missing = without_rule(written, produced)
        assert not missing, f"Python builds classes with no rule: {missing}"


def result(returncode, stderr=""):
    return subprocess.CompletedProcess([], returncode, stdout="", stderr=stderr)


@pytest.fixture
def answers(monkeypatch):
    """Answer each npm run in turn with the next result, and record every run."""
    queued = []
    runs = []

    def run(command, **kwargs):
        runs.append(command)
        return queued.pop(0)

    monkeypatch.setattr(tests.npm.subprocess, "run", run)
    monkeypatch.setattr(tests.npm.time, "sleep", lambda seconds: None)
    return queued, runs


class TestInstallingTailwind:
    def test_an_install_that_fails_once_is_tried_again(self, answers, tmp_path):
        queued, runs = answers
        queued += [result(1, "npm error code ECONNRESET"), result(0)]

        install_packages(["install"], cwd=tmp_path, lock=tmp_path / "lock")

        assert len(runs) == 2

    def test_an_install_that_keeps_failing_says_what_npm_said(self, answers, tmp_path):
        queued, runs = answers
        queued += [result(1, "npm error code ENOTEMPTY")] * ATTEMPTS

        with pytest.raises(AssertionError, match="ENOTEMPTY"):
            install_packages(["install"], cwd=tmp_path, lock=tmp_path / "lock")

        assert len(runs) == ATTEMPTS
