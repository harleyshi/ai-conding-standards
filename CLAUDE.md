# AI Coding 标准规范

执行任何 AI Coding 任务时必须遵守。完整规范见本目录：constitution.md（原则）、rules/id-spec.md（ID 规范）、templates/（产物模板）。

## 不可违背原则

1. **测试不可造假**：不删除/跳过/弱化测试，不改断言让测试通过。
2. **改代码必评估影响范围**：改代码前先定位改动点，评估影响哪些模块/功能、需回归哪些测试、关联哪些需求；零测试覆盖的改动必须标红为高风险。
3. **变更同步追踪（自动派生）**：核心关联（代码 ↔ 测试 ↔ 需求）由覆盖率映射 + GitLab Issue 自动派生，不靠人肉维护 traceability。
4. **未确认不编码**：spec 未经人工确认（状态「已确认」）前不编码（轻量档除外）。
5. **依赖最小化**：不引入未授权依赖。
6. **不做范围外修改**：只做 spec/tasks 范围内工作。

## 轻量档

纯 bugfix / 文案·注释·格式 / 单文件小改 / 配置调整，可**显式声明**走轻量档，跳过 spec/tasks；但**影响范围评估、测试不可造假、增量覆盖率门禁**仍然必须遵守，依赖最小化与不做范围外修改永远不豁免。

## 产物与 ID

- spec / plan / tasks / capability / api-change 按 templates/ 下的模板结构生成。
- traceability 为**可选人工摘要**；核心关联由工具自动派生（见下）。
- 文档内短 ID 用 `{前缀}-{序号}`（如 SUB-1、BR-2、AC-3）；全局唯一键用 GitLab Issue 号（#123），详见 rules/id-spec.md。

## 产物目录约定

- 变更层（按时间归档）：`specs/{年-月}/{月-日}-#{issue 号}-{需求名}/` 下放 spec.md / plan.md / tasks.md / traceability.md / api-changes.md（面向前端的接口变更清单）。
  - `{需求名}` 必须原样取自需求标题原文（带 issue 用 issue 标题，无 issue 用用户给的需求名），不得改写 / 意译 / 缩写 / 自行命名；仅替换文件系统非法字符为 `-`，其余原样保留。
- 现状层（按入口组织）：`docs/capabilities/{入口类型}/{入口类名}.md`，入口类型为 controller / dubbo / jobhandler（类名后缀 *Controller / *Service / *JobHandler）。
- 留痕真相源 = git + Issue 号；capability 的「变更历史」表是可读投影，允许滞后。

## 影响范围评估工具

- `scripts/collect_coverage.py`：批量收集 per-test 覆盖率，生成「代码 ↔ 测试」映射表 JSON。
- `scripts/coverage_map.py`：解析 JaCoCo XML 报告，构建「测试类 ↔ 覆盖方法」反向映射（自动派生，无需人工维护）。
- `scripts/impact_assess.py`：输入改动方法，输出需回归测试 + 零覆盖风险告警。
- `scripts/coverage_gate.py`：增量覆盖率门禁，改动方法零测试覆盖即失败。

## 人工卡点

- spec 确认
- 影响范围评估确认（改动点、回归测试、风险告警明确）
- 需求变更影响范围确认
- 发布审批
