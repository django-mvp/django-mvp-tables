"""Installing Node packages for the stylesheet tests holds up on a busy machine."""

import subprocess

import pytest

from tests import npm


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

    monkeypatch.setattr(npm.subprocess, "run", run)
    monkeypatch.setattr(npm.time, "sleep", lambda seconds: None)
    return queued, runs


class TestInstall:
    def test_an_install_that_fails_once_is_tried_again(self, answers, tmp_path):
        queued, runs = answers
        queued += [result(1, "npm error code ECONNRESET"), result(0)]

        npm.install_packages(["install"], cwd=tmp_path, lock=tmp_path / "lock")

        assert len(runs) == 2

    def test_an_install_that_keeps_failing_says_what_npm_said(self, answers, tmp_path):
        queued, runs = answers
        queued += [result(1, "npm error code ENOTEMPTY")] * npm.ATTEMPTS

        with pytest.raises(AssertionError, match="ENOTEMPTY"):
            npm.install_packages(["install"], cwd=tmp_path, lock=tmp_path / "lock")

        assert len(runs) == npm.ATTEMPTS
