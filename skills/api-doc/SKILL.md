---
name: api-doc
description: 生成面向前端的接口变更文档（api-changes.md）。评审通过后 / fold-in 时自动触发，或前端联调前手动触发。对比当前分支相对 main 的 diff 识别本次变更的接口（Controller/Dubbo/JobHandler），读入参 DTO / 出参 VO 判定字段增删改，按 templates/api-change.md 落盘到变更层 specs 目录。
---

# 接口变更文档生成（api-doc）

从当前 `SKILL.md` 同目录的 `standards-root.json` 读取 `repo_root`，模板路径相对于这个标准仓库根目录。直接从标准仓库加载时，根目录为当前 Skill 目录的上两级。若无法定位，请向用户确认路径。

为本次需求生成一份**面向前端**的接口变更清单 `api-changes.md`，说清：哪些接口变了、新增 / 删除 / 修改了哪些字段、请求与响应长什么样、错误码、前端要不要跟着改。

## 触发时机

- **自动**：`new-requirement` 第⑧步评审通过、fold-in 时一并生成。
- **手动**：前端联调前，说 `/api-doc #123`（按 issue）或 `/api-doc`（默认当前分支 diff）。

## 执行步骤

1. **定位变更范围**：`git fetch` 后 `git diff main...HEAD`（或指定 issue 关联分支），识别本次改动的入口——类名后缀 `*Controller` / `*Service` / `*JobHandler` 及其方法。
2. **读字段契约**：对每个改动入口，读入参 DTO（请求）与出参 VO（响应）的字段定义：字段名、类型、必填注解（`@NotNull` / `@NonNull` 等）、枚举值、说明注解（`@ApiModelProperty` / `@Schema` 等）。
3. **判定字段变更**：对比 `main` 基线，把字段归为 🟢新增 / 🔴删除 / 🟡修改（改名、改类型、改必填、改枚举、改语义）/ — 未变。
4. **补示例与错误码**：读测试或用例、既有文档，补示例请求 / 响应 JSON（真实反映字段）；列本接口特有或本次新增的业务错误码（通用错误码不必重复）。
5. **落盘**：按 `templates/api-change.md` 生成 `specs/{年-月}/{月-日}-#{issue 号}-{需求名}/api-changes.md`；无 issue 时用需求名原文，目录名规则同 `new-requirement`。

## 硬性约束

- **只读代码，不写业务代码**；本 skill 只产出 `api-changes.md`。
- **字段以代码为准**：不臆造字段、类型、枚举；拿不准的（如某字段实际语义）在文档标「待确认」并问用户，不猜。
- **枚举硬性标准**：枚举字段的「约束/枚举」列必须写成 `{枚举类名}.{枚举值}`，枚举类名不带包路径、不带 `Enum` 后缀。例：代码 `com.xxx.enums.SupplierStatusEnum.ON` → 文档写 `SupplierStatus.ON`。
- **不重复维护**：本文件是变更层产物，与现状层 `docs/capabilities`（入口方法级）互补，不合并、不互相覆盖。
- 破坏性变更（删字段 / 改类型 / 改必填）必须在「兼容性说明」里显式标红。

## 产物模板

见标准仓库 `templates/api-change.md`。
