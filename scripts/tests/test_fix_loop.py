# ABOUTME: 本文件负责 FixLoop 的单元测试
# ABOUTME: 主要覆盖一次通过、修复后通过、超限放弃、成本累计等场景

from pathlib import Path

import pytest

from agent_runner import AgentResult
from fix_loop import FixLoop
from mvn_runner import MvnTestResult


def _test_result(success: bool) -> MvnTestResult:
    return MvnTestResult(success, 8, 0 if success else 1, 0, "test-log")


def _agent_result(success: bool, cost: float = 1.0) -> AgentResult:
    return AgentResult(success, "fixed", "sid-1", cost, None)


def test_should_pass_without_fix_on_first_try(mocker) -> None:
    test_runner = mocker.Mock()
    test_runner.run.return_value = _test_result(True)
    agent_runner = mocker.Mock()
    loop = FixLoop(test_runner, agent_runner)

    result = loop.run_until_pass(Path("."))

    assert result.success is True
    assert result.attempts == 1
    agent_runner.run.assert_not_called()


def test_should_fix_then_pass_on_second_try(mocker) -> None:
    test_runner = mocker.Mock()
    test_runner.run.side_effect = [_test_result(False), _test_result(True)]
    agent_runner = mocker.Mock()
    agent_runner.run.return_value = _agent_result(True, cost=2.0)
    loop = FixLoop(test_runner, agent_runner)

    result = loop.run_until_pass(Path("."))

    assert result.success is True
    assert result.attempts == 2
    assert result.total_cost_usd == 2.0
    assert agent_runner.run.call_count == 1


def test_should_give_up_after_max_attempts(mocker) -> None:
    test_runner = mocker.Mock()
    test_runner.run.return_value = _test_result(False)
    agent_runner = mocker.Mock()
    agent_runner.run.return_value = _agent_result(True, cost=1.0)
    loop = FixLoop(test_runner, agent_runner, max_attempts=3)

    result = loop.run_until_pass(Path("."))

    assert result.success is False
    assert result.attempts == 3
    assert agent_runner.run.call_count == 3
