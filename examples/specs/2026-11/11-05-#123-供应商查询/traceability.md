# Traceability：新增供应商查询接口（可选）

**作用：** 可选的人工摘要，记录需求 → 测试 → 代码的关键关联，方便人读。

> **核心关联已由覆盖率映射 + GitLab Issue 自动派生**，本文件不强制维护、不强制逐行同步。需要精确到「改代码 → 该跑哪些测试」时，用 `scripts/impact_assess.py` 反查覆盖率映射，不要依赖本表人肉同步。

| ID | 类型 | 上游 | 下游 |
|---|---|---|---|
| BR-1 | 业务规则：分页上限 | — | SUB-1 |
| SUB-1 | 子需求：供应商分页查询 | BR-1 | DEV-1 |
| DEV-1 | 开发任务：SupplierController | SUB-1 | AC-1 |
| AC-1 | 验收标准：编码模糊查 | BR-1 | TC-1 |
| TC-1 | 测试：SupplierControllerTest#querySupplier | AC-1 | — |
