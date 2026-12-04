# GitLab 集成说明

本文档说明如何把 AI Coding 流程接入公司现有 GitLab。共五部分，分两个阶段落地：

| 节 | 内容 | 阶段 |
|---|---|---|
| 1. 需求提交：Issue 模板 | 提需求入口 | 阶段 1（现在配） |
| 2. Webhook 触发 Agent 流程 | 自动触发编排层 | 阶段 2（未来配） |
| 3. MR 分支保护与审批 | main 保护 + MR 审批 | 阶段 1（现在配） |
| 4. 关联关系 | Issue↔MR↔Commit 留痕 | 阶段 1（现在配） |
| 5. 部署步骤清单 | 落地 checklist | 阶段 1（现在配） |

> **阶段 1**：当前阶段，胶水脚本以手动/脚本方式触发，需配好 Issue 模板、分支保护、关联约定。
> **阶段 2**：编排层落地后接入，Webhook 自动触发 AI 流程，现在不用配。

---

## 1. 需求提交：Issue 模板（阶段 1）

在仓库根创建 `.gitlab/issue_templates/需求.md`，内容如下：

```markdown
## 需求标题

（一句话描述）

## 背景与价值

（为什么做、解决什么业务问题）

## 需求描述

（详细说明，尽量包含业务规则）

## 验收标准

- [ ] 场景 1：给定 X，期望 Y
- [ ] 场景 2：……

## 涉及服务 / 仓库

（列出涉及的微服务或代码仓库）

## 备注

（约束、风险、依赖等）
```

产品/业务人员按此模板开 Issue，即触发 AI Coding 流程的「需求提出」环节。

---

## 2. Webhook 触发 Agent 流程（阶段 2）

**触发链路设计**：

```text
GitLab Issue 创建 / 更新
        ↓ webhook
胶水脚本入口（接收器）
        ↓
agent_runner 生成 spec.md → 提交回仓库 → 关联 Issue
```

**GitLab 配置**：

1. 进入 `项目设置 → Webhooks`；
2. URL 填入胶水脚本接收器的地址（本阶段可先用一个临时 HTTP 服务占位）；
3. 勾选事件：`Issues events`、`Merge request events`；
4. Secret Token 用于校验请求来源。

**说明**：Webhook 接收器属于后续「编排层」的一部分，本阶段（阶段 1）胶水脚本以手动/脚本方式触发，Webhook 自动触发在编排层落地后接入。

---

## 3. MR 分支保护与审批（阶段 1）

在 `项目设置 → 仓库 → Protected branches` 配置：

| 配置项 | 建议值 | 作用 |
|---|---|---|
| 受保护分支 | `main`（或主干） | 禁止直接 push |
| 允许 push | 关闭（无人） | Agent 和开发者都走 MR |
| 允许 merge | Maintainers | 仅负责人可合并 |
| 合并前需审批 | 至少 1 人 | 人工卡点 |

**MR 审批流程**：

```text
Agent 在 worktree/branch 完成编码 + 测试通过
        ↓ push 分支
创建 MR
        ↓
Jenkins pipeline 自动跑门禁（Jenkinsfile）
        ↓
AI review（独立会话）+ 人工 review
        ↓
审批通过 → 合并主干 → 走现有 CD
```

---

## 4. 关联关系（Issue ↔ MR ↔ Commit）（阶段 1）

靠 GitLab 原生能力承载，无需自建追踪表：

| 关联 | 实现方式 |
|---|---|
| Issue ↔ MR | MR 描述里 `Closes #<issue号>` |
| MR ↔ Commit | GitLab 自动关联 |
| 需求资产（spec/tasks/plan） | 提交到仓库的 `specs/{年-月}/{月-日}-#{issue号}-{需求名}/` 目录，随 MR 一起评审 |

核心关联（代码 ↔ 测试 ↔ 需求）由覆盖率映射 + Issue 自动派生；`traceability.md` 为可选人工摘要。

---

## 5. 部署步骤清单（阶段 1）

1. **Jenkins**：将 `Jenkinsfile` 放到仓库根，新建 Pipeline 任务指向该文件；
2. **前置工具**：在 Jenkins agent 安装 gitleaks、配置 SonarQube server 凭据（未配置可先注释对应 stage）；
3. **GitLab**：按本文档第 1、3 节配置 issue 模板和分支保护；
4. **Webhook（阶段 2）**：待编排层就绪后按第 2 节接入；
5. **验证**：提交一个测试 MR，确认 pipeline 五道门禁全部执行、删除测试文件会被拦截。
