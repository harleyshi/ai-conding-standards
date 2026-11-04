# ABOUTME: 本文件负责 MvnRunner 的单元测试
# ABOUTME: 主要覆盖测试成功、失败、结果解析等场景

import subprocess
from pathlib import Path
from types import SimpleNamespace

import pytest

from mvn_runner import MvnRunner


def _proc(returncode: int, stdout: str) -> SimpleNamespace:
    return SimpleNamespace(stdout=stdout, stderr="", returncode=returncode)


@pytest.fixture
def runner() -> MvnRunner:
    return MvnRunner()


def test_should_return_success_when_mvn_passes(mocker, runner: MvnRunner) -> None:
    mocker.patch("subprocess.run", return_value=_proc(
        0, "Tests run: 8, Failures: 0, Errors: 0\nBUILD SUCCESS",
    ))

    result = runner.run(Path("."))

    assert result.success is True
    assert result.tests_run == 8
    assert result.failures == 0


def test_should_return_failure_when_mvn_fails(mocker, runner: MvnRunner) -> None:
    mocker.patch("subprocess.run", return_value=_proc(
        1, "Tests run: 8, Failures: 1, Errors: 0\nBUILD FAILURE",
    ))

    result = runner.run(Path("."))

    assert result.success is False
    assert result.tests_run == 8
    assert result.failures == 1


def test_should_parse_counts_from_log(mocker, runner: MvnRunner) -> None:
    mocker.patch("subprocess.run", return_value=_proc(
        1, "Tests run: 5, Failures: 2, Errors: 1",
    ))

    result = runner.run(Path("."))

    assert result.tests_run == 5
    assert result.failures == 2
    assert result.errors == 1
