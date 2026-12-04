---
name: requirement-analysis
description: 需求讨论：需求细节不确定、想先跟 AI 聊清楚时触发。多轮对话澄清（每轮 2~3 个关键问题逐轮收敛），生成轻量需求说明，新建 GitLab issue 作为真源。输入为模糊需求（通常无 issue），输出为新建 issue #N；之后用 /new-requirement #N 继续落地。
---

# 需求讨论（requirement-analysis）

从当前 `SKILL.md` 同目录的 `standards-root.json` 读取 `repo_root`。本 Skill 的脚本和模板路径相对于这个标准仓库根目录。直接从标准仓库加载时，根目录为当前 Skill 目录的上两级。若无法定位，请向用户确认路径。

把模糊需求**聊清楚、落成一份需求单（GitLab issue）**。和 `new-requirement` 解耦：本 skill 只负责「讨论 → 收敛 → 新建 issue」，不生成 spec、不定位代码、不编码——那些交给落地环节。

## 触发时机

- 需求细节不确定，想先跟 AI 讨论清楚再定。
- 通常**没有现成 issue**，讨论完新建一个作为锚点。
- 输入是一段模糊需求描述，可带可不带 issue 号；带 issue 时也走讨论，最终写回该 issue。

## 讨论流程（多轮澄清）

1. **读懂原始描述**：先复述你理解的需求一句话，让用户确认方向对不对。
2. **逐轮收敛**：按「目标 → 用户/场景 → 功能范围 → 业务规则 → 验收标准 → 边界」顺序推进，**每轮只问 2~3 个最关键的问题**，不一次抛一大堆；每个问题附建议默认值，用户答完再问下一组。
3. **收敛需求名**：讨论中顺带收敛出「需求名」（一句话说清、可当 issue 标题），到最后确认。
4. **不猜需求**：聊不清的点留在「待定问题」，不硬编；**不写代码、不读代码定位改动点**（那是落地环节的事）。

## 产出与新建 issue

1. 按 `templates/requirement.md` 生成「轻量需求说明」（标题到「待定问题」这段，不含底部说明），连同需求名一起给用户过目，**等用户确认后再建 issue**。
2. 确认后，把 `{"title": 需求名, "description": 需求说明正文}` 写成 UTF-8 JSON 文件（如临时文件），用脚本新建 issue：
   ```bash
   python "<标准仓库根目录>/scripts/create_issue.py" \
     --payload-file <上述JSON文件> --cwd <目标项目根目录> --out <结果临时文件>
   ```
   用 Read 读结果文件拿新 issue 号（不要直接 print 到 GBK 控制台，中文会乱码），读完删临时文件。
   - `--cwd` 指向目标项目根目录，脚本从 `git remote get-url origin` 派生 host/repo；派生失败再显式传 `--host`/`--repo`。
3. **停下**，提示用户：已建 issue `#N`，随时可 `/new-requirement #N` 继续落地。

## 硬性约束

- 如果系统的 Python 3 命令是 `python3`，使用 `python3` 调用脚本。

- **token 需 `api` scope**：`read_api` 只读不能建 issue。脚本报 403 时，引导用户去 GitLab 升级/重开一个带 `api` 权限的 token（`setx GITLAB_TOKEN`），不要让用户把 token 贴进对话。
- **确认后才建 issue**：需求说明 + 需求名未经用户确认，不新建 issue（避免留下废 issue）。
- **不越权落地**：本 skill 不做 spec/编码/测试；新建 issue 即终点。

## 产物模板

见标准仓库 `templates/requirement.md`。
