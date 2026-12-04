# ABOUTME: 本文件负责 collect_coverage 的单元测试
# ABOUTME: 主要覆盖测试类扫描、批量收集汇总、映射表序列化

import json
from pathlib import Path

from collect_coverage import CoverageCollector, discover_test_classes, save_map
from coverage_map import CoverageMap

SAMPLE_XML_A = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<report name="a">
  <package name="com/wanchuan/scmmanage/service">
    <class name="com/wanchuan/scmmanage/service/SupplierService" sourcefilename="SupplierService.java">
      <method name="queryByCode" desc="()V" line="10">
        <counter type="LINE" missed="0" covered="5"/>
      </method>
    </class>
  </package>
</report>
"""

SAMPLE_XML_B = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<report name="b">
  <package name="com/wanchuan/scmmanage/service">
    <class name="com/wanchuan/scmmanage/service/SupplierService" sourcefilename="SupplierService.java">
      <method name="calc" desc="()V" line="30">
        <counter type="LINE" missed="0" covered="3"/>
      </method>
    </class>
  </package>
</report>
"""

PREFIX = "com.wanchuan.scmmanage"


def test_discover_test_classes_filters_and_sorts(tmp_path: Path) -> None:
    (tmp_path / "FooTest.java").write_text("", encoding="utf-8")
    (tmp_path / "sub").mkdir()
    (tmp_path / "sub" / "BarTest.java").write_text("", encoding="utf-8")
    (tmp_path / "Helper.java").write_text("", encoding="utf-8")  # 不以 Test 结尾，不匹配

    classes = discover_test_classes(tmp_path)

    assert classes == ["BarTest", "FooTest"]


def test_collect_builds_map_from_runner(tmp_path: Path) -> None:
    xml_a = tmp_path / "a.xml"
    xml_a.write_text(SAMPLE_XML_A, encoding="utf-8")
    xml_b = tmp_path / "b.xml"
    xml_b.write_text(SAMPLE_XML_B, encoding="utf-8")

    def fake_runner(cwd, module, test_class):
        return xml_a if test_class == "ATest" else xml_b

    collector = CoverageCollector(runner=fake_runner)
    coverage = collector.collect(tmp_path, "mod", ["ATest", "BTest"], PREFIX)

    method_query = "com.wanchuan.scmmanage.service.SupplierService.queryByCode"
    method_calc = "com.wanchuan.scmmanage.service.SupplierService.calc"
    assert coverage.test_to_methods["ATest"] == {method_query}
    assert coverage.test_to_methods["BTest"] == {method_calc}
    assert coverage.method_to_tests[method_query] == {"ATest"}


def test_collect_skips_failed_runs(tmp_path: Path) -> None:
    xml_a = tmp_path / "a.xml"
    xml_a.write_text(SAMPLE_XML_A, encoding="utf-8")

    def fake_runner(cwd, module, test_class):
        # BTest 跑失败返回 None，应被跳过
        return xml_a if test_class == "ATest" else None

    collector = CoverageCollector(runner=fake_runner)
    coverage = collector.collect(tmp_path, "mod", ["ATest", "BTest"], PREFIX)

    assert "BTest" not in coverage.test_to_methods
    assert "ATest" in coverage.test_to_methods


def test_collect_honors_limit(tmp_path: Path) -> None:
    xml_a = tmp_path / "a.xml"
    xml_a.write_text(SAMPLE_XML_A, encoding="utf-8")

    calls = []

    def fake_runner(cwd, module, test_class):
        calls.append(test_class)
        return xml_a

    collector = CoverageCollector(runner=fake_runner)
    collector.collect(tmp_path, "mod", ["ATest", "BTest", "CTest"], PREFIX, limit=2)

    assert calls == ["ATest", "BTest"]


def test_save_map_writes_sorted_json(tmp_path: Path) -> None:
    coverage = CoverageMap(method_to_tests={"a.b": {"BTest", "ATest"}})
    out = tmp_path / "map.json"

    save_map(coverage, out)

    data = json.loads(out.read_text(encoding="utf-8"))
    assert data["a.b"] == ["ATest", "BTest"]
