# ABOUTME: 本文件负责生成「测试类 ↔ 覆盖方法」反向映射表
# ABOUTME: 主要包含 JacocoXmlParser、CoverageMap、CoverageMapBuilder

"""覆盖率映射：解析 JaCoCo XML 报告，构建「测试 ↔ 覆盖方法」双向映射。

这是「影响范围评估」的核心数据来源：改某段代码，反查映射表即可知道
哪些测试用例覆盖了它，从而确定回归测试范围。

映射表是**派生产物**——每次跑测试就从「代码 + 测试」两个唯一事实源
自动重新生成，人工不填任何字段，因此永不脱节、无维护成本。
"""

import json
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Set, Tuple


@dataclass
class CoverageMap:
    """测试类 ↔ 覆盖方法 的双向映射。"""

    test_to_methods: Dict[str, Set[str]] = field(default_factory=dict)
    method_to_tests: Dict[str, Set[str]] = field(default_factory=dict)

    def tests_for_methods(self, methods: Iterable[str]) -> Set[str]:
        """返回覆盖了任一给定方法的测试类集合。"""
        result: Set[str] = set()
        for method in methods:
            result |= self.method_to_tests.get(method, set())
        return result

    def uncovered_methods(self, methods: Iterable[str]) -> List[str]:
        """返回给定方法中没有任何测试覆盖的方法（零覆盖风险）。"""
        return [m for m in methods if m not in self.method_to_tests]


class JacocoXmlParser:
    """解析 JaCoCo XML 报告，提取被覆盖的「类.方法」。"""

    def parse(self, xml_path: Path, package_prefix: str) -> Set[str]:
        """返回 covered>0 且属于 package_prefix 的「类.方法」集合。

        package_prefix 用于过滤第三方依赖（如 Spring），只保留项目自身代码；
        支持斜杠或点分隔（如 ``com/company/project``）。
        """
        root = ET.parse(str(xml_path)).getroot()
        prefix = package_prefix.replace("/", ".").rstrip(".")
        covered: Set[str] = set()
        for cls in root.iter("class"):
            class_name = cls.get("name", "").replace("/", ".")
            if not class_name.startswith(prefix):
                continue
            for method in cls.findall("method"):
                if self._is_covered(method):
                    covered.add(f"{class_name}.{method.get('name', '')}")
        return covered

    @staticmethod
    def _is_covered(method: ET.Element) -> bool:
        """方法被覆盖 = 存在 LINE 计数器且 covered>0。"""
        for counter in method.findall("counter"):
            if counter.get("type") == "LINE" and int(counter.get("covered", "0")) > 0:
                return True
        return False


class CoverageMapBuilder:
    """从「测试类 → jacoco.xml」集合构建映射表。"""

    def __init__(self, parser: Optional[JacocoXmlParser] = None) -> None:
        self._parser = parser or JacocoXmlParser()

    def build(
        self,
        test_xml_pairs: Iterable[Tuple[str, Path]],
        package_prefix: str,
    ) -> CoverageMap:
        """test_xml_pairs 为 [(测试类名, 该测试单独跑出的 jacoco.xml 路径), ...]。"""
        test_to_methods: Dict[str, Set[str]] = {}
        method_to_tests: Dict[str, Set[str]] = {}
        for test_name, xml_path in test_xml_pairs:
            methods = self._parser.parse(xml_path, package_prefix)
            test_to_methods[test_name] = methods
            for method in methods:
                method_to_tests.setdefault(method, set()).add(test_name)
        return CoverageMap(test_to_methods, method_to_tests)


def load_map(path: Path) -> CoverageMap:
    """从 JSON（method_to_tests 反向索引）反序列化出 CoverageMap。"""
    data = json.loads(path.read_text(encoding="utf-8"))
    method_to_tests = {m: set(ts) for m, ts in data.items()}
    return CoverageMap(method_to_tests=method_to_tests)
