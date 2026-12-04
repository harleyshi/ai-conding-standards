# ABOUTME: 本文件负责 coverage_map 的单元测试
# ABOUTME: 主要覆盖 JaCoCo XML 解析、双向映射构建与反向查询

from pathlib import Path

import pytest

from coverage_map import CoverageMap, CoverageMapBuilder, JacocoXmlParser

SAMPLE_XML = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<report name="demo">
  <package name="com/wanchuan/scmmanage/api/controller">
    <class name="com/wanchuan/scmmanage/api/controller/AfterSaleExpressCostController"
           sourcefilename="AfterSaleExpressCostController.java">
      <method name="query" desc="()V" line="10">
        <counter type="LINE" missed="0" covered="3"/>
      </method>
      <method name="export" desc="()V" line="20">
        <counter type="LINE" missed="5" covered="0"/>
      </method>
    </class>
  </package>
  <package name="org/springframework/boot">
    <class name="org/springframework/boot/SpringApplication" sourcefilename="SpringApplication.java">
      <method name="run" desc="()V" line="1">
        <counter type="LINE" missed="0" covered="10"/>
      </method>
    </class>
  </package>
</report>
"""

PREFIX = "com.wanchuan.scmmanage"


@pytest.fixture
def xml_path(tmp_path: Path) -> Path:
    path = tmp_path / "jacoco.xml"
    path.write_text(SAMPLE_XML, encoding="utf-8")
    return path


@pytest.fixture
def parser() -> JacocoXmlParser:
    return JacocoXmlParser()


def test_parse_returns_covered_methods_only(parser, xml_path: Path) -> None:
    methods = parser.parse(xml_path, PREFIX)

    assert methods == {
        "com.wanchuan.scmmanage.api.controller.AfterSaleExpressCostController.query"
    }


def test_parse_excludes_uncovered_methods(parser, xml_path: Path) -> None:
    methods = parser.parse(xml_path, PREFIX)

    assert "com.wanchuan.scmmanage.api.controller.AfterSaleExpressCostController.export" not in methods


def test_parse_filters_non_project_classes(parser, xml_path: Path) -> None:
    methods = parser.parse(xml_path, PREFIX)

    assert not any(m.startswith("org.springframework") for m in methods)


def test_parse_accepts_slash_prefix(parser, xml_path: Path) -> None:
    methods = parser.parse(xml_path, "com/wanchuan/scmmanage")

    assert "com.wanchuan.scmmanage.api.controller.AfterSaleExpressCostController.query" in methods


def test_build_bidirectional_map(tmp_path: Path) -> None:
    xml_a = tmp_path / "a.xml"
    xml_a.write_text(SAMPLE_XML, encoding="utf-8")

    builder = CoverageMapBuilder()
    coverage = builder.build([("AfterSaleExpressCostControllerTest", xml_a)], PREFIX)

    method = "com.wanchuan.scmmanage.api.controller.AfterSaleExpressCostController.query"
    assert coverage.test_to_methods["AfterSaleExpressCostControllerTest"] == {method}
    assert coverage.method_to_tests[method] == {"AfterSaleExpressCostControllerTest"}


def test_tests_for_methods_returns_union() -> None:
    coverage = CoverageMap(
        method_to_tests={
            "a.b": {"TestA"},
            "c.d": {"TestB"},
        }
    )

    assert coverage.tests_for_methods(["a.b", "c.d"]) == {"TestA", "TestB"}


def test_uncovered_methods_returns_zero_coverage() -> None:
    coverage = CoverageMap(
        method_to_tests={"a.b": {"TestA"}}
    )

    assert coverage.uncovered_methods(["a.b", "x.y"]) == ["x.y"]
