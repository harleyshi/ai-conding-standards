# ABOUTME: 本文件负责把仓库 skills/ 同步到全局 ~/.claude/skills/
# ABOUTME: 主要包含 sync_skills、main

"""把标准仓库的 skill 同步到全局 skill 目录，让 Claude Code 生效。

团队标准仓库是真源，但 Claude Code 实际从 ~/.claude/skills/ 加载 skill。
本脚本把仓库 skills/ 下每个 skill 目录整体复制到全局目录（先清空目标再复制，
保证完全一致、不残留旧文件）。改完 skill 后跑一次本脚本即可，无需管理员权限。
"""

import argparse
import shutil
from pathlib import Path

DEFAULT_SRC = Path(__file__).resolve().parent.parent / "skills"
DEFAULT_DST = Path.home() / ".claude" / "skills"


def sync_skills(src: Path, dst: Path) -> list:
    """把 src 下每个子目录同步到 dst 对应位置，返回同步的 skill 名列表。"""
    synced = []
    for skill_dir in sorted(src.iterdir()):
        if not skill_dir.is_dir():
            continue
        target = dst / skill_dir.name
        shutil.rmtree(target, ignore_errors=True)
        shutil.copytree(skill_dir, target)
        synced.append(skill_dir.name)
    return synced


def main() -> None:
    parser = argparse.ArgumentParser(
        description="把仓库 skills/ 同步到全局 ~/.claude/skills/（改完 skill 后运行）",
    )
    parser.add_argument("--src", default=str(DEFAULT_SRC), help="源 skill 目录（默认仓库 skills/）")
    parser.add_argument("--dst", default=str(DEFAULT_DST), help="目标目录（默认 ~/.claude/skills/）")
    args = parser.parse_args()

    synced = sync_skills(Path(args.src), Path(args.dst))

    if not synced:
        print("未在源目录找到任何 skill，请确认路径正确。")
        return
    for name in synced:
        print(f"已同步 skill: {name}")
    print("提示：改完 skill 后，请重启 Claude Code 或执行 /clear，让 skill 列表刷新。")


if __name__ == "__main__":
    main()
