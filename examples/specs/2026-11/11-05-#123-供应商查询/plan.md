# Plan：新增供应商查询接口

**关联 Spec：** specs/2026-11/11-05-#123-供应商查询/spec.md
**关联 GitLab Issue：** #123

## 1. 技术方案

- 新增 `SupplierController#querySupplier`，复用 `SupplierService` 现有分页逻辑，新增模糊查询转义。
- 新增 `SupplierDubboService#getSupplier` 接口及实现，按编码精确查询。

## 2. 涉及入口

| 入口类型 | 入口方法 | 改动方式 |
|---|---|---|
| controller | SupplierController#querySupplier | 新增 |
| dubbo | SupplierDubboService#getSupplier | 新增 |

## 3. 数据库变更

无

## 4. 风险

- `SupplierService.queryByKeyword` 的 % / _ 转义逻辑需新增测试，否则为零覆盖改动（标红）。
