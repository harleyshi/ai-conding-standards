# Tasks：新增供应商查询接口

**关联 Spec：** specs/2026-11/11-05-#123-供应商查询/spec.md

## 子需求 SUB-1：供应商分页查询

| ID | 任务 | 入口 | 状态 |
|---|---|---|---|
| DEV-1 | 实现分页查询接口 + 模糊转义 | controller: SupplierController#querySupplier | [ ] |
| DEV-2 | 补查询接口单元测试 | controller: SupplierController#querySupplier | [ ] |

## 子需求 SUB-2：供订单服务取供应商

| ID | 任务 | 入口 | 状态 |
|---|---|---|---|
| DEV-3 | 实现 RPC 精确查询 | dubbo: SupplierDubboService#getSupplier | [ ] |
| DEV-4 | 补 RPC 接口测试 | dubbo: SupplierDubboService#getSupplier | [ ] |

> 任务完成后将 [ ] 改为 [√]。
> 关联关系（代码 ↔ 测试 ↔ 需求）由覆盖率映射自动派生，无需在此手动维护。
> 入口类型：controller / dubbo / jobhandler（类名后缀 *Controller / *Service / *JobHandler）。
