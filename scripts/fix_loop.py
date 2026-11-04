# ABOUTME: 本文件负责测试失败自动修复循环
# ABOUTME: 主要包含 FixLoopResult 数据类、FixLoop 类及 run_until_pass 方法

"""修复循环：测试失败 → Agent 修复 → 重跑，最多 N 次，超限转人工。"""

from dataclasses import dataclass
from pathlib import Path

from agent_runner import AgentRunner
from mvn_runner import MvnRunner, MvnTestResult


@dataclass
class FixLoopResult:
    """修复循环结果。"""

    success: bool
    attempts: int
    final_test: MvnTestResult
    total_cost_usd: float


class FixLoop:
    """测试失败自动修复循环。"""

    _FIX_PROMPT = "以下测试失败，请根据日志修复代码并运行 mvn test 确认通过：\n\n{log}"

    def __init__(
        self,
        test_runner: MvnRunner,
        agent_runner: AgentRunner,
        max_attempts: int = 3,
    ) -> None:
        self._test_runner = test_runner
        self._agent_runner = agent_runner
        self._max_attempts = max_attempts

    def run_until_pass(self, cwd: Path) -> FixLoopResult:
        """循环执行测试，失败则调 Agent 修复，直到通过或超过最大次数。"""
        total_cost = 0.0
        last_test = MvnTestResult(False, 0, 0, 0, "")

        for attempt in range(1, self._max_attempts + 1):
            last_test = self._test_runner.run(cwd)
            if last_test.success:
                return FixLoopResult(True, attempt, last_test, total_cost)

            agent_result = self._agent_runner.run(
                self._FIX_PROMPT.format(log=last_test.log), cwd,
            )
            total_cost += agent_result.cost_usd
            if not agent_result.success:
                return FixLoopResult(False, attempt, last_test, total_cost)

        return FixLoopResult(False, self._max_attempts, last_test, total_cost)
