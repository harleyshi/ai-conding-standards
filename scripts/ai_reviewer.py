# ABOUTME: 本文件负责独立会话的代码审查
# ABOUTME: 主要包含 ReviewResult 数据类、AiReviewer 类及 review 方法

"""代码审查器：独立会话 + 只读权限，与编码上下文分离。"""

from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from agent_runner import AgentRunner


@dataclass
class ReviewResult:
    """代码审查结果。"""

    success: bool
    report: str
    cost_usd: float
    error_message: Optional[str]


class AiReviewer:
    """独立会话的代码审查器（AI 写、AI 审分离上下文）。

    调用方应传入只读权限的 AgentRunner（allowed_tools 仅含 Read），
    确保审查过程不修改代码。
    """

    def __init__(self, agent_runner: AgentRunner) -> None:
        self._agent_runner = agent_runner

    def review(self, cwd: Path, spec: str, diff: str) -> ReviewResult:
        """基于需求规范和代码变更产出审查报告。"""
        result = self._agent_runner.run(self._build_prompt(spec, diff), cwd)
        return ReviewResult(
            success=result.success,
            report=result.result,
            cost_usd=result.cost_usd,
            error_message=result.error_message,
        )

    @staticmethod
    def _build_prompt(spec: str, diff: str) -> str:
        return (
            "你是独立的代码审查者，请基于需求规范和代码变更做审查，"
            "重点检查：是否符合需求、是否存在潜在 bug（空指针/并发/事务）、"
            "是否破坏已有逻辑、是否缺少测试。只输出审查意见，不要修改代码。\n\n"
            f"## 需求规范\n{spec}\n\n## 代码变更（Git Diff）\n{diff}"
        )
