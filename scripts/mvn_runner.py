# ABOUTME: 本文件负责封装 mvn test 的执行与结果解析
# ABOUTME: 主要包含 MvnTestResult 数据类、MvnRunner 类及 run 方法

"""测试执行器：封装 mvn test 调用并解析结果。"""

import platform
import re
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Tuple

_MVN = "mvn.cmd" if platform.system() == "Windows" else "mvn"


@dataclass
class MvnTestResult:
    """测试执行结果。"""

    success: bool
    tests_run: int
    failures: int
    errors: int
    log: str


class MvnRunner:
    """封装 mvn test 的执行与结果解析。"""

    def __init__(self, timeout: int = 300) -> None:
        self._timeout = timeout

    def run(self, cwd: Path) -> MvnTestResult:
        """执行 mvn test，返回解析后的结果。"""
        proc = subprocess.run(
            [_MVN, "test"],
            cwd=str(cwd), capture_output=True, text=True,
            encoding="utf-8", errors="replace", timeout=self._timeout,
        )
        log = proc.stdout + proc.stderr
        tests_run, failures, errors = self._parse_counts(log)
        return MvnTestResult(proc.returncode == 0, tests_run, failures, errors, log)

    @staticmethod
    def _parse_counts(log: str) -> Tuple[int, int, int]:
        m = re.search(r"Tests run: (\d+), Failures: (\d+), Errors: (\d+)", log)
        if m:
            return int(m.group(1)), int(m.group(2)), int(m.group(3))
        return 0, 0, 0
