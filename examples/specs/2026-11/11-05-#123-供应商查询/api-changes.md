# 接口变更：新增供应商查询接口

**关联 GitLab Issue：** #123
**关联 Spec：** specs/2026-11/11-05-#123-供应商查询/spec.md
**状态：** 待前端确认

## 变更概览

| # | 接口 | 路由/签名 | 变更类型 | 破坏性 | 说明 |
|---|---|---|---|---|---|
| 1 | SupplierController#querySupplier | GET /supplier/page | 新增 | 否 | 供应商分页查询，供运营后台 |
| 2 | SupplierDubboService#getSupplier | SupplierVO getSupplier(String code) | 新增 | 否 | 按编码精确查询，供订单服务 |

## 接口 1：SupplierController#querySupplier

> 变更类型：新增
> 破坏性：否；本次为全新接口，前端直接对接即可。

### 请求参数（当前完整）

| 字段 | 类型 | 必填 | 约束/枚举 | 说明 | 变更 |
|---|---|---|---|---|---|
| code | String | 否 | — | 供应商编码，模糊匹配 | 🟢新增 |
| name | String | 否 | — | 供应商名称，模糊匹配（% / _ 已转义） | 🟢新增 |
| pageNo | int | 是 | ≥1 | 页码 | 🟢新增 |
| pageSize | int | 是 | 1~100 | 每页条数 | 🟢新增 |

### 响应字段（当前完整）

| 字段 | 类型 | 必填 | 约束/枚举 | 说明 | 变更 |
|---|---|---|---|---|---|
| total | long | 是 | — | 总条数 | 🟢新增 |
| records | List\<SupplierVO\> | 是 | — | 供应商列表 | 🟢新增 |
| records[].code | String | 是 | — | 供应商编码 | 🟢新增 |
| records[].name | String | 是 | — | 供应商名称 | 🟢新增 |
| records[].status | SupplierStatus | 是 | SupplierStatus.ON / SupplierStatus.OFF | 供应商状态 | 🟢新增 |

### 示例请求

```json
{
  "code": "SUP",
  "name": "",
  "pageNo": 1,
  "pageSize": 20
}
```

### 示例响应

```json
{
  "total": 1,
  "records": [
    {
      "code": "SUP001",
      "name": "某某供应商有限公司",
      "status": "ON"
    }
  ]
}
```

### 错误码

| 错误码 | 含义 | 前端处理建议 |
|---|---|---|
| 40001 | 分页参数非法（pageNo < 1 或 pageSize 不在 1~100） | 校验入参后再提交 |

---

## 接口 2：SupplierDubboService#getSupplier

> 变更类型：新增
> 破坏性：否；本次为全新接口，前端（订单服务侧）直接对接即可。

### 请求参数（当前完整）

| 字段 | 类型 | 必填 | 约束/枚举 | 说明 | 变更 |
|---|---|---|---|---|---|
| code | String | 是 | — | 供应商编码，精确匹配 | 🟢新增 |

### 响应字段（当前完整）

| 字段 | 类型 | 必填 | 约束/枚举 | 说明 | 变更 |
|---|---|---|---|---|---|
| code | String | 是 | — | 供应商编码 | 🟢新增 |
| name | String | 是 | — | 供应商名称 | 🟢新增 |
| status | SupplierStatus | 是 | SupplierStatus.ON / SupplierStatus.OFF | 供应商状态 | 🟢新增 |

### 示例请求

```json
{
  "code": "SUP001"
}
```

### 示例响应

```json
{
  "code": "SUP001",
  "name": "某某供应商有限公司",
  "status": "ON"
}
```

### 错误码

| 错误码 | 含义 | 前端处理建议 |
|---|---|---|
| 40002 | 编码 code 为空 | 校验入参后再调用 |

---

## 兼容性说明

- 本次为两个全新接口，无删除字段、无改类型 / 改必填，无破坏性变更，前端直接对接即可。

---

> 本文件是「变更层」接口契约文档：聚焦本次需求的接口字段变化，**面向前端联调**。
> 「变更」列由 AI 对比 `main...HEAD` 的入参 DTO / 出参 VO 字段增删改判定；类型 / 必填 / 枚举 / 说明由 AI 读代码补充，以代码为准，不臆造。
> **枚举硬性标准**：枚举字段的「约束/枚举」列必须写成 `{枚举类名}.{枚举值}`，枚举类名不带包路径、不带 `Enum` 后缀。例：代码 `SupplierStatusEnum.ON` → 文档写 `SupplierStatus.ON`。
> 与现状层 `docs/capabilities/{入口类型}/{入口类名}.md`（入口方法级能力文档）互补：能力文档管「有哪些入口」，本文件管「字段变了什么」。
> 留痕真相源 = git + Issue 号；本文件是给前端看的可读投影，允许滞后。
