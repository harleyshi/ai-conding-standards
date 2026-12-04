# AI Coding 标准与工具 · 新人使用指南

本仓库是团队级的 **AI Coding 标准规范 + 可执行工具**。它的作用是：让 AI（Claude Code）在帮你写代码时，遵守团队的流程、规范和门禁，而不是"随便写"。

首次配置两个客户端，或在 Codex 输入 `/` 找不到团队 Skill，请看 [Codex 与 Claude Code 一键接入](Codex%20与%20Claude%20Code%20一键接入.md)。

---

## 1. 一句话说明

你在日常开发里继续用 Claude Code，但它会自动遵守两样东西：

- **团队级标准**（本仓库）：6 条不可违背原则 + 产物模板 + ID 规范；
- **项目级规范**（如 `scmmanage` 的 `AGENTS.md`）：Java 8、事务、MyBatis 等硬红线。

AI 每次执行都会自动加载这些（已挂到全局 `~/.claude/CLAUDE.md`），**你不需要手动背**，只需知道"标准在哪、流程怎么走"。

---

## 2. 第一次使用：前置准备（5 分钟）

**2.1 确认 Claude Code CLI 可用**

```bash
claude --version
```

**2.2 配置 pip 代理 + 装胶水脚本依赖**（只在你想用 `scripts/` 下的工具时需要）

```bash
# 1) pip 走本地代理（否则公司网络拦 SSL）
python -m pip config set global.proxy http://127.0.0.1:7890
python -m pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple

# 2) 装依赖
cd D:/workspace/ai-coding-standards/scripts
pip install -r requirements.txt
```

> 如果你只是用 Claude Code 交互式开发（不跑胶水脚本），可以跳过 2.2。

---

## 3. 两层规范怎么配合（重点）

| 层 | 位置 | 管什么 |
|---|---|---|
| 全局标准 | 本仓库 | constitution（6 条原则）、模板、ID 规范 |
| 项目规范 | 各仓库 `CLAUDE.md` → `AGENTS.md` | 项目硬红线、编码细则 |

**以 `scmmanage` 为例**：它的 `AGENTS.md` 定义了"只允许 Java 8""中文注释""事务必须写全 `rollbackFor`"等硬红线。当你在这个项目里让 AI 写代码时，**全局标准 + AGENTS.md 会同时生效**，AI 两者都遵守。

**6 条不可违背原则（全局标准，详见 `constitution.md`）：**
1. 测试不可造假（不删/跳过/弱化测试，不改断言骗过测试）
2. 改代码必评估影响范围（改前定位改动点，评估影响模块/回归测试/关联需求，零覆盖标红）
3. 变更同步追踪（自动派生，靠覆盖率映射 + GitLab Issue）
4. 未确认不编码（spec 没人工确认前不写代码）
5. 依赖最小化（不引入未授权依赖）
6. 不做范围外修改（只做 spec/tasks 范围内的事）

---

## 3.5 产物放哪（目录约定）

- 变更层（按时间归档）：`specs/{年-月}/{月-日}-#{issue 号}-{需求名}/` 下放 spec.md / plan.md / tasks.md / traceability.md / api-changes.md（面向前端的接口变更清单）。
  - `{需求名}` 必须原样取自需求标题原文（带 issue 用 issue 标题，无 issue 用用户给的需求名），不得改写 / 意译 / 缩写 / 自行命名；仅替换文件系统非法字符为 `-`。
- 现状层（按入口组织）：`docs/capabilities/{入口类型}/{入口类名}.md`，入口类型为 controller / dubbo / jobhandler。
- 全局唯一键 = GitLab Issue 号；文档内用短 ID（SUB-1 / BR-2 / AC-3）。

---

## 4. 标准开发流程（以 scmmanage 为例）

假设你要在 `scmmanage` 里新增一个"供应商查询接口"，标准流程是这样：

### 4.1 提需求

直接对 Claude Code 说你的需求（或走飞书 / GitLab issue）。AI 会先读项目规范，了解 scmmanage 的模块结构。

> **需求还不清楚？** 细节不确定、想先讨论清楚再定，就对 Claude 说 `/requirement-analysis` 附上模糊需求，AI 会多轮提问澄清，生成「轻量需求说明」并新建 GitLab issue，拿到 issue 号后再走下面的标准流程。

### 4.2 生成 spec + 人工确认（关键卡点）

AI 按 `templates/spec.md` 生成需求规格，包含：
- 子需求（SUB）、业务规则（BR）、验收标准（AC）
- **待确认问题**（需求不明确的点，AI 不自己猜，列出来问你）

**你确认 spec 后，AI 才进入编码。** 这一步不能跳——这是防 AI 瞎猜需求的关键。

### 4.3 编码

AI 在独立分支/worktree 上编码，遵守 AGENTS.md 的硬红线（Java 8、事务规范、中文注释等）。

### 4.4 测试

按 scmmanage 的规范跑最小必要验证，不是整库构建：

```bash
# 只跑目标模块 + 目标测试类
mvn -pl scmmanage-api -am -Dtest=你的测试类 -DfailIfNoTests=false test
```

测试以真实退出码为准，AI 说"测试过了"不算数。

### 4.5 评审

提交 MR 前，会有独立的 AI 审查 + 人工 review（业务语义把关），通过后才合并。

---

## 5. 胶水脚本速查（scripts/）

这些脚本是"把 AI 当后台 worker 编排"的底层工具，一般由平台/CI 调用，你直接了解即可：

| 脚本 | 作用 |
|---|---|
| `agent_runner.py` | 封装 `claude -p` 调用（权限白名单/预算/超时） |
| `workspace_manager.py` | 创建/清理 git worktree（多任务隔离） |
| `mvn_runner.py` | 封装 `mvn test` + 解析结果 |
| `fix_loop.py` | 测试失败 → AI 修复 → 重跑（最多 N 次） |
| `ai_reviewer.py` | 独立会话的只读代码审查 |
| `collect_coverage.py` | 批量收集 per-test 覆盖率，生成「代码 ↔ 测试」映射表 JSON |
| `coverage_map.py` | 解析 JaCoCo XML 报告，构建「测试类 ↔ 覆盖方法」反向映射 |
| `impact_assess.py` | 输入改动方法，输出需回归测试 + 零覆盖风险告警 |
| `coverage_gate.py` | 增量覆盖率门禁，改动方法零测试覆盖即失败 |
| `create_issue.py` | 新建 GitLab issue（需求讨论收口，token 需 api 权限） |
| `fetch_issue.py` | 拉取 GitLab issue 生成 `/new-requirement` 提示块（阶段 1 手动触发） |
| `sync_skills.py` | 把仓库 `skills/` 同步到全局 `~/.claude/skills/`（改完 skill 后运行） |

跑测试（44 个单元测试）：

```bash
cd D:/workspace/ai-coding-standards/scripts
python -m pytest tests/
```

---

## 6. 常见坑（新人必看）

1. **pip 装包报 SSL 错误** → 没走代理，见第 2.2 节。
2. **`mvn` 命令找不到**（在 Python/脚本里）→ Windows 上要用 `mvn.cmd`。
3. **改了代码但测试没重跑（`Nothing to compile`）** → 用 `mvn clean test` 强制重编译，别信增量编译。
4. **AI 说"测试通过了"** → 别轻信，看真实退出码和测试报告。
5. **需求不明确时 AI 自作主张** → 它应该列"待确认问题"问你；如果它直接开写，提醒它先给 spec 确认。
6. **改了 skill 文件不生效** → skill 实际从 `~/.claude/skills/` 加载，仓库 `skills/` 只是真源；改完先跑 `python scripts/sync_skills.py` 同步，再重启 Claude Code 或 `/clear`。

---

## 7. 遇到问题看哪

- 全局标准细节：本仓库 `constitution.md`、`rules/id-spec.md`、`templates/`
- scmmanage 项目规范：`D:\workspace\scm\scmmanage\AGENTS.md`（及其 `.agents/skills/coding-rules/` 细则）
- 门禁与 GitLab：本仓库 `ci/` 目录
- 完整方案背景：`AI Coding调研/企业级 AI Coding 落地设计方案.md`
