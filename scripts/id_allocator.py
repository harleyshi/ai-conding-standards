# ABOUTME: 本文件负责全局唯一 ID 的生成
# ABOUTME: 主要包含 IdAllocator 类及 next_id 方法（基于 UUID4，去中心化）

"""ID 分配器：基于 UUID4 生成全局唯一的研发资产 ID，去中心化无需中心节点。"""

import uuid


class IdAllocator:
    """基于 UUID4 的 ID 分配器，本地生成全局唯一 ID。"""

    def next_id(self, prefix: str) -> str:
        """生成一个全局唯一 ID，例如 ``AC-550e8400-e29b-41d4-a716-446655440000``。

        前缀会转为大写，空前缀抛出 :class:`ValueError`。
        """
        normalized = prefix.strip().upper()
        if not normalized:
            raise ValueError("ID 前缀不能为空")

        return f"{normalized}-{uuid.uuid4().hex}"
