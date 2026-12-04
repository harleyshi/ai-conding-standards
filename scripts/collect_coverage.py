# ABOUTME: 本文件负责批量收集 per-test 覆盖率并生成「代码 ↔ 测试」映射表
# ABOUTME: 主要包含 discover_test_classes、run_single_test、CoverageCollector、save_map

"""覆盖率收集：逐个测试类跑 mvn test，收集各自的 JaCoCo XML，汇总为映射表。

映射表是派生产物：每次跑测试就从「代码 + 测试」两个唯一事实源自动重新生成，
人工不填任何字段，因此永不脱节、无维护成本。
"""

import argparse
import json
import platform
import subprocess
from pathlib import Path
from typing import List, Optional, Sequence, Tuple

from coverage_map import CoverageMap, CoverageMapBuilder

_MVN = "mvn.cmd" if platform.system() == "Windows" else "mvn"


def discover_test_classes(test_root: Path) -> List[str]:
    """扫描 test_root 下所有 *Test.java，返回简单类名（去重、排序）。"""
    return sorted({p.stem for p in test_root.rglob("*Test.java")})


def run_single_test(
    cwd: Path, module: str, test_class: str, timeout: int = 600,
) -> Optional[Path]:
    """对单个测试类跑 mvn test，返回生成的 jacoco.xml 路径；失败返回 None。"""
    proc = subprocess.run(
        [_MVN, "-pl", module, "-am", f"-Dtest={test_class}",
         "-Dsurefire.failIfNoSpecifiedTests=false", "test"],
        cwd=str(cwd), capture_output=True, text=True,
        encoding="utf-8", errors="replace", timeout=timeout,
    )
    if proc.returncode != 0:
        return None
    xml = cwd / module / "target" / "site" / "jacoco" / "jacoco.xml"
    return xml if xml.exists() else None


class CoverageCollector:
    """批量收集 per-test 覆盖率并构建映射表。"""

    def __init__(self, runner=run_single_test) -> None:
        self._runner = runner

    def collect(
        self,
        cwd: Path,
        module: str,
        test_classes: Sequence[str],
        package_prefix: str,
        limit: Optional[int] = None,
    ) -> CoverageMap:
        """逐个测试类跑 mvn，收集 jacoco.xml，汇总为 CoverageMap。"""
        targets = test_classes[:limit] if limit is not None else test_classes
        pairs: List[Tuple[str, Path]] = []
        for test_class in targets:
            xml = self._runner(cwd, module, test_class)
            if xml is not None:
                pairs.append((test_class, xml))
        return CoverageMapBuilder().build(pairs, package_prefix)


def save_map(coverage: CoverageMap, out_path: Path) -> None:
    """把反向索引 method_to_tests 序列化为 JSON。"""
    data = {m: sorted(ts) for m, ts in coverage.method_to_tests.items()}
    out_path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8",
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="收集 per-test 覆盖率，生成代码↔测试映射表",
    )
    parser.add_argument("--cwd", required=True, help="Maven 项目根目录")
    parser.add_argument("--module", required=True, help="目标模块名（Maven 模块，如 myproject-common）")
    parser.add_argument("--test-root", required=True, help="测试源码根目录（src/test/java）")
    parser.add_argument("--prefix", required=True, help="项目根包名（如 com.公司.项目），过滤第三方类")
    parser.add_argument("--limit", type=int, default=None, help="只跑前 N 个测试类（调试用）")
    parser.add_argument("--out", default="coverage_map.json", help="映射表输出路径")
    args = parser.parse_args()

    test_classes = discover_test_classes(Path(args.test_root))
    coverage = CoverageCollector().collect(
        Path(args.cwd), args.module, test_classes, args.prefix, args.limit,
    )
    save_map(coverage, Path(args.out))
    print(f"收集完成：发现 {len(test_classes)} 个测试类，映射表已写入 {args.out}")
    print(f"覆盖方法数：{len(coverage.method_to_tests)}")


if __name__ == "__main__":
    main()
