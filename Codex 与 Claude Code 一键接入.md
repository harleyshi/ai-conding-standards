# Codex 与 Claude Code 一键接入

运行仓库中的安装脚本，即可为当前用户安装团队的四个 Skill。Claude Code 在输入 `/` 时提供团队 Skill 的命令补全。Codex CLI 或 IDE 扩展里输入 `$` 选择 Skill，也可以用 `/skills` 打开选择器。 [Codex Skills](https://learn.chatgpt.com/docs/build-skills) · [Claude Code Skills](https://code.claude.com/docs/en/skills)

## 一次安装两个客户端

先确认两个客户端已安装并能登录，同时在终端确认能运行 Python 3.7 或更新版本。把标准仓库克隆到任意目录，然后任选适合当前系统的入口。

- Windows 在仓库根目录运行 `.\install-skills.bat`，也可以在资源管理器双击该文件。批处理通过 `python` 命令启动安装程序。
- macOS、Linux 或 WSL 在仓库根目录运行 `sh ./install-skills.sh`。

脚本从自身所在位置查找 `skills/`，也可以从其他工作目录用脚本路径执行。安装目录分别是用户目录下的 `.agents/skills/` 和 `.claude/skills/`。设置了 `CLAUDE_CONFIG_DIR` 时，Claude Code 端使用该目录下的 `skills/`。每个已安装 Skill 旁的 `standards-root.json` 记录当前标准仓库的位置，供 Skill 查找模板和脚本。看到八条 `Ready` 表示两个客户端都已就绪。

首次从旧版迁移、团队更新 Skill 或移动仓库后，直接重跑安装脚本。同名团队 Skill 的 `SKILL.md` 和 `standards-root.json` 会更新为当前版本。如果曾在这些文件里写入个人改动，请在运行前自行备份。

## 在业务项目里验证和使用

重启客户端，然后在要开发的业务项目目录开新会话。Codex CLI 或 IDE 扩展输入 `$`，或运行 `/skills`，确认能找到下表四个名称。Claude Code 输入 `/new-`，确认出现 `/new-requirement`。检查补全时无需发送消息。

| 用途 | Codex | Claude Code |
|---|---|---|
| 澄清模糊需求 | `$requirement-analysis` | `/requirement-analysis` |
| 按 Issue 落地需求 | `$new-requirement #123` | `/new-requirement #123` |
| 在独立会话评审变更 | `$diff-review #123` | `/diff-review #123` |
| 生成接口变更说明 | `$api-doc` | `/api-doc` |

安全试跑可以在任一客户端调用 `new-requirement`，附上「仅复述流程和人工确认卡点，先不要写文件或连接 GitLab」。正式开发仍按[操作手册](操作手册.md)执行，先确认 spec，再做影响评估和实现，评审时另开会话。

## 能看到 Skill 但跑不起来

- **目录或客户端不一致**。安装位置取决于执行脚本的用户和运行环境。若客户端运行在 WSL、远程主机或云环境，在对应环境配置 Skill。Codex 若出现同名选项，检查业务仓库的 `.agents/skills/` 是否也提供了同名版本。 [Codex Skill 发现规则](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills)
- **找不到标准仓库文件**。检查当前 Skill 同目录的 `standards-root.json` 中 `repo_root` 是否指向标准仓库，并确认会话能读取它。业务项目的编码和测试规则继续看项目自己的指引文件，例如 Codex 的 `AGENTS.md`、Claude Code 的 `CLAUDE.md`。
- **GitLab Issue 步骤失败**。先按[操作手册](操作手册.md)配置 `GITLAB_TOKEN`。只拉取 Issue 用 `read_api`，创建 Issue 需要 `api` 权限。可以先粘贴 Issue 正文试跑需求流程。凭证放在环境变量中，避免写入对话或仓库。
