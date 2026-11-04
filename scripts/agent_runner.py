# ABOUTME: 本文件负责封装 claude -p 的 headless 调用
# ABOUTME: 主要包含 AgentResult 数据类、AgentRunner 类及 run 方法

"""Agent 执行器：封装 claude -p headless 调用，供胶水脚本调度。"""

import json
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional


@dataclass
class AgentResult:
    """Agent 执行结果。"""

    success: bool
    result: str
    session_id: Optional[str]
    cost_usd: float
    error_message: Optional[str]


class AgentRunner:
    """封装 claude -p 的 headless 调用。"""

    def __init__(
        self,
        allowed_tools: Optional[List[str]] = None,
        budget_usd: float = 3.0,
        timeout: int = 300,
    ) -> None:
        self._allowed_tools = allowed_tools or ["Read", "Edit", "Write", "Bash(mvn *)"]
        self._budget_usd = budget_usd
        self._timeout = timeout

    def run(self, prompt: str, cwd: Path) -> AgentResult:
        """执行一次 headless 任务，返回结构化结果。"""
        cmd = [
            "claude", "-p", prompt,
            "--allowedTools", " ".join(self._allowed_tools),
            "--output-format", "json",
            "--max-budget-usd", str(self._budget_usd),
        ]

        try:
            proc = subprocess.run(
                cmd, cwd=str(cwd), capture_output=True, text=True,
                encoding="utf-8", errors="replace", timeout=self._timeout,
            )
        except subprocess.TimeoutExpired:
            return AgentResult(False, "", None, 0.0, f"执行超时（>{self._timeout}s）")

        if proc.returncode != 0:
            return AgentResult(False, "", None, 0.0, f"claude 退出码 {proc.returncode}: {proc.stderr}")

        try:
            data = json.loads(proc.stdout)
        except json.JSONDecodeError:
            return AgentResult(False, "", None, 0.0, "无法解析 claude JSON 输出")

        is_error = bool(data.get("is_error", False))
        result = data.get("result") or ""
        session_id = data.get("session_id")
        cost_usd = float(data.get("total_cost_usd", 0.0))
        error = data.get("errors", [None])[0] if is_error else None

        return AgentResult(not is_error, result, session_id, cost_usd, error)
