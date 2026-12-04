# ABOUTME: 本文件负责影响范围评估
# ABOUTME: 主要包含 ImpactReport 数据类、ImpactAssessor 类及 assess 方法

"""影响范围评估：基于覆盖率映射表，评估改动代码的影响范围。

输入「本次改动的方法」，反查映射表，输出：
- 覆盖了这些方法的测试用例（需回归的测试）
- 没有任何测试覆盖的方法（零覆盖风险告警）
"""

import argparse
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Set

from coverage_map import CoverageMap, load_map


@dataclass
class ImpactReport:
    """影响范围评估报告。"""

    changed_methods: List[str]
    affected_tests: Set[str] = field(default_factory=set)
    uncovered_methods: List[str] = field(default_factory=list)

    def to_text(self) -> str:
        """生成人类可读的评估报告。"""
        lines = ["# 影响范围评估报告", ""]

        lines.append("## 改动方法")
        for method in self.changed_methods:
            lines.append(f"- {method}")
        lines.append("")

        lines.append("## 需回归测试")
        if self.affected_tests:
            for test in sorted(self.affected_tests):
                lines.append(f"- {test}")
        else:
            lines.append("（没有任何测试覆盖到改动方法，需补测试）")
        lines.append("")

        lines.append("## 风险告警（零覆盖）")
        if self.uncovered_methods:
            for method in self.uncovered_methods:
                lines.append(f"- {method} 无任何测试覆盖，改动有风险")
        else:
            lines.append("（无）")

        return "\n".join(lines)


class ImpactAssessor:
    """影响范围评估器。"""

    def assess(
        self,
        coverage_map: CoverageMap,
        changed_methods: List[str],
    ) -> ImpactReport:
        """评估改动的影响范围，changed_methods 会被去重保序。"""
        unique = list(dict.fromkeys(changed_methods))
        affected = coverage_map.tests_for_methods(unique)
        uncovered = coverage_map.uncovered_methods(unique)
        return ImpactReport(unique, affected, uncovered)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="影响范围评估：改动方法 → 需回归测试 + 零覆盖风险告警",
    )
    parser.add_argument("--map", required=True, help="coverage_map.json 路径")
    parser.add_argument("--methods", required=True, help="改动方法列表（逗号分隔）")
    args = parser.parse_args()

    coverage = load_map(Path(args.map))
    methods = [m.strip() for m in args.methods.split(",") if m.strip()]
    report = ImpactAssessor().assess(coverage, methods)
    print(report.to_text())


if __name__ == "__main__":
    main()
