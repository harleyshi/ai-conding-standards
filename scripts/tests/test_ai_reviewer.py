# ABOUTME: 本文件负责 AiReviewer 的单元测试
# ABOUTME: 主要覆盖审查报告返回、prompt 包含输入、失败传播等场景

from pathlib import Path
from typing import Tuple

import pytest

from agent_runner import AgentResult
from ai_reviewer import AiReviewer


@pytest.fixture
def reviewer(mocker) -> Tuple[AiReviewer, object]:
    agent_runner = mocker.Mock()
    return AiReviewer(agent_runner), agent_runner


def test_should_return_review_report(mocker, reviewer: Tuple[AiReviewer, object]) -> None:
    ai_reviewer, agent_runner = reviewer
    agent_runner.run.return_value = AgentResult(
        True, "审查意见：发现 2 个问题", "sid-1", 1.0, None,
    )

    result = ai_reviewer.review(Path("."), "spec内容", "diff内容")

    assert result.success is True
    assert result.report == "审查意见：发现 2 个问题"
    assert result.cost_usd == 1.0


def test_should_include_spec_and_diff_in_prompt(mocker, reviewer: Tuple[AiReviewer, object]) -> None:
    ai_reviewer, agent_runner = reviewer
    agent_runner.run.return_value = AgentResult(True, "", "sid", 0.0, None)

    ai_reviewer.review(Path("."), "SPEC_MARKER", "DIFF_MARKER")

    prompt = agent_runner.run.call_args.args[0]
    assert "SPEC_MARKER" in prompt
    assert "DIFF_MARKER" in prompt


def test_should_propagate_agent_failure(mocker, reviewer: Tuple[AiReviewer, object]) -> None:
    ai_reviewer, agent_runner = reviewer
    agent_runner.run.return_value = AgentResult(
        False, "", None, 1.0, "审查执行失败",
    )

    result = ai_reviewer.review(Path("."), "spec", "diff")

    assert result.success is False
    assert result.error_message == "审查执行失败"
