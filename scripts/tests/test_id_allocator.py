# ABOUTME: 本文件负责 IdAllocator 的单元测试
# ABOUTME: 主要覆盖 UUID 格式、唯一性、前缀归一化、异常等场景

import uuid

import pytest

from id_allocator import IdAllocator


@pytest.fixture
def allocator() -> IdAllocator:
    return IdAllocator()


def test_should_return_prefixed_uuid(allocator: IdAllocator) -> None:
    id_ = allocator.next_id("AC")
    assert id_.startswith("AC-")
    body = id_[len("AC-"):]
    assert "-" not in body  # UUID 连字符已去除
    assert len(body) == 32
    uuid.UUID(body)  # 不抛异常即合法 UUID


def test_should_generate_unique_ids(allocator: IdAllocator) -> None:
    ids = {allocator.next_id("AC") for _ in range(1000)}
    assert len(ids) == 1000


def test_should_normalize_prefix_to_upper(allocator: IdAllocator) -> None:
    assert allocator.next_id("ac").startswith("AC-")


def test_should_raise_when_prefix_is_empty(allocator: IdAllocator) -> None:
    with pytest.raises(ValueError):
        allocator.next_id("   ")
