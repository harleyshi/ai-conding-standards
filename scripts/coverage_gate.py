# ABOUTME: 本文件负责增量覆盖率门禁
# ABOUTME: 主要包含 load_map、CoverageGate 类及 check 方法，零覆盖改动即失败

"""增量覆盖率门禁：改动方法若有任何零测试覆盖，则门禁失败。

输入「本次改动的方法」+「覆盖率映射表」，反查后若存在零覆盖方法，退出码非 0。
这是「改代码必评估影响范围」原则在 CI 层的兜底，防止改了代码却不写测试。
"""

import argparse
from pathlib import Path
from typing import List, Sequence

from coverage_map import CoverageMap, load_map
from impact_assess import ImpactAssessor


class CoverageGate:
    """增量覆盖率门禁。"""

    def check(self, coverage: CoverageMap, changed_methods: Sequence[str]) -> List[str]:
        """返回零覆盖的改动方法列表；空列表表示门禁通过。"""
        report = ImpactAssessor().assess(coverage, list(changed_methods))
        return report.uncovered_methods


def main() -> None:
    parser = argparse.ArgumentParser(
        description="增量覆盖率门禁：改动方法零测试覆盖即失败",
    )
    parser.add_argument("--map", required=True, help="coverage_map.json 路径")
    parser.add_argument("--methods", required=True, help="改动方法列表（逗号分隔）")
    args = parser.parse_args()

    coverage = load_map(Path(args.map))
    methods = [m.strip() for m in args.methods.split(",") if m.strip()]
    uncovered = CoverageGate().check(coverage, methods)

    if uncovered:
        print("门禁失败：以下改动方法无任何测试覆盖：")
        for m in uncovered:
            print(f"  - {m}")
        raise SystemExit(1)

    print(f"门禁通过：{len(methods)} 个改动方法均被测试覆盖")


if __name__ == "__main__":
    main()
