# ABOUTME: 本文件负责 coverage_gate 的单元测试
# ABOUTME: 主要覆盖映射表反序列化、零覆盖门禁判定

import json
from pathlib import Path

from coverage_gate import CoverageGate
from coverage_map import CoverageMap, load_map


def _write_map(tmp_path: Path) -> Path:
    path = tmp_path / "coverage_map.json"
    path.write_text(json.dumps({
        "com.w.foo.SupplierService.queryByCode": ["SupplierQueryTest"],
        "com.w.foo.SupplierService.calc": ["SupplierQueryTest", "SupplierCalcTest"],
    }), encoding="utf-8")
    return path


def test_load_map_reconstructs_coverage(tmp_path: Path) -> None:
    coverage = load_map(_write_map(tmp_path))

    assert coverage.method_to_tests["com.w.foo.SupplierService.calc"] == {
        "SupplierQueryTest", "SupplierCalcTest",
    }


def test_check_passes_when_all_covered(tmp_path: Path) -> None:
    coverage = load_map(_write_map(tmp_path))
    gate = CoverageGate()

    uncovered = gate.check(
        coverage,
        ["com.w.foo.SupplierService.queryByCode", "com.w.foo.SupplierService.calc"],
    )

    assert uncovered == []


def test_check_returns_uncovered_methods(tmp_path: Path) -> None:
    coverage = load_map(_write_map(tmp_path))
    gate = CoverageGate()

    uncovered = gate.check(
        coverage,
        ["com.w.foo.SupplierService.queryByCode", "com.w.foo.SupplierService.export"],
    )

    assert uncovered == ["com.w.foo.SupplierService.export"]
