# ABOUTME: 本文件负责 AgentRunner 的单元测试
# ABOUTME: 主要覆盖成功、失败、超时、命令参数组装等场景

import json
import subprocess
from pathlib import Path
from types import SimpleNamespace

import pytest

from agent_runner import AgentRunner


def _success_stdout(result: str = "正常", session_id: str = "abc-123", cost: float = 2.0) -> SimpleNamespace:
    data = {
        "type": "result",
        "subtype": "success",
        "is_error": False,
        "result": result,
        "session_id": session_id,
        "total_cost_usd": cost,
    }
    return SimpleNamespace(stdout=json.dumps(data), stderr="", returncode=0)


@pytest.fixture
def runner() -> AgentRunner:
    return AgentRunner()


def test_should_return_success_result_when_claude_succeeds(mocker, runner: AgentRunner) -> None:
    mocker.patch("subprocess.run", return_value=_success_stdout())

    result = runner.run("hello", Path("."))

    assert result.success is True
    assert result.result == "正常"
    assert result.session_id == "abc-123"
    assert result.cost_usd == 2.0
    assert result.error_message is None


def test_should_return_failure_when_claude_reports_error(mocker, runner: AgentRunner) -> None:
    data = {
        "type": "result",
        "subtype": "error_max_budget_usd",
        "is_error": True,
        "result": "",
        "session_id": "abc-123",
        "total_cost_usd": 1.5,
        "errors": ["Reached maximum budget ($1)"],
    }
    mocker.patch("subprocess.run", return_value=SimpleNamespace(
        stdout=json.dumps(data), stderr="", returncode=0,
    ))

    result = runner.run("hello", Path("."))

    assert result.success is False
    assert result.error_message == "Reached maximum budget ($1)"


def test_should_return_failure_when_timeout(mocker, runner: AgentRunner) -> None:
    mocker.patch(
        "subprocess.run",
        side_effect=subprocess.TimeoutExpired(cmd="claude", timeout=300),
    )

    result = runner.run("hello", Path("."))

    assert result.success is False
    assert "超时" in (result.error_message or "")


def test_should_build_command_with_allowed_tools_and_budget(mocker, runner: AgentRunner) -> None:
    mock_run = mocker.patch("subprocess.run", return_value=_success_stdout())

    runner.run("hello", Path("."))

    cmd = mock_run.call_args.args[0]
    assert "claude" in cmd
    assert "-p" in cmd
    assert "--allowedTools" in cmd
    assert "--max-budget-usd" in cmd
    assert "3.0" in cmd
