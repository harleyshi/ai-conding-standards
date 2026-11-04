# AI Coding 标准规范

执行任何 AI Coding 任务时必须遵守。完整规范见本目录：constitution.md（原则）、rules/id-spec.md（ID 规范）、templates/（产物模板）。

## 不可违背原则

1. **测试不可造假**：不删除/跳过/弱化测试，不改断言让测试通过。
2. **变更同步追踪**：改 spec/tasks/代码/测试任意一层，必须同步更新 traceability.md。
3. **未确认不编码**：spec 未经人工确认（状态「已确认」）前不编码。
4. **依赖最小化**：不引入未授权依赖。
5. **不做范围外修改**：只做 spec/tasks 范围内工作。

## 产物与 ID

- spec / tasks / traceability 按 templates/ 下的模板结构生成。
- ID 用 `{前缀}-{9位数字}`（如 AC-000000001），全局唯一，由任务创建流程统一分配，不由 Agent 自起。

## 人工卡点

- spec 确认
- 需求变更影响范围确认
- 发布审批
