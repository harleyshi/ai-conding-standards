# ABOUTME: 本文件负责 impact_assess 的单元测试
# ABOUTME: 主要覆盖影响范围评估、零覆盖告警与报告文本生成

from coverage_map import CoverageMap
from impact_assess import ImpactAssessor


def _coverage() -> CoverageMap:
    return CoverageMap(
        method_to_tests={
            "com.w.foo.SupplierService.queryByCode": {"SupplierQueryTest"},
            "com.w.foo.SupplierService.calc": {"SupplierQueryTest", "SupplierCalcTest"},
        }
    )


def test_assess_returns_affected_tests() -> None:
    assessor = ImpactAssessor()

    report = assessor.assess(
        _coverage(),
        ["com.w.foo.SupplierService.queryByCode"],
    )

    assert report.affected_tests == {"SupplierQueryTest"}
    assert report.uncovered_methods == []


def test_assess_returns_union_across_methods() -> None:
    assessor = ImpactAssessor()

    report = assessor.assess(
        _coverage(),
        ["com.w.foo.SupplierService.queryByCode", "com.w.foo.SupplierService.calc"],
    )

    assert report.affected_tests == {"SupplierQueryTest", "SupplierCalcTest"}


def test_assess_flags_uncovered_methods() -> None:
    assessor = ImpactAssessor()

    report = assessor.assess(
        _coverage(),
        ["com.w.foo.SupplierService.export"],
    )

    assert report.affected_tests == set()
    assert report.uncovered_methods == ["com.w.foo.SupplierService.export"]


def test_assess_deduplicates_changed_methods() -> None:
    assessor = ImpactAssessor()

    report = assessor.assess(
        _coverage(),
        ["com.w.foo.SupplierService.queryByCode", "com.w.foo.SupplierService.queryByCode"],
    )

    assert report.changed_methods == ["com.w.foo.SupplierService.queryByCode"]


def test_report_text_contains_warning_for_uncovered() -> None:
    assessor = ImpactAssessor()

    report = assessor.assess(
        _coverage(),
        ["com.w.foo.SupplierService.export"],
    )
    text = report.to_text()

    assert "风险告警" in text
    assert "无任何测试覆盖" in text
