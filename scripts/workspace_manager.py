# ABOUTME: 本文件负责 git worktree 工作区的创建与清理
# ABOUTME: 主要包含 WorkspaceManager 类及 create/remove 方法

"""工作区管理器：封装 git worktree 操作，实现多任务目录隔离。"""

import subprocess
from pathlib import Path


class WorkspaceManager:
    """封装 git worktree 操作，用于多任务工作区隔离。"""

    def __init__(self, base_dir: Path) -> None:
        self._base_dir = base_dir

    def create(self, repo: Path, branch: str) -> Path:
        """在 base_dir 下为指定分支创建 worktree，返回其路径。"""
        worktree = self._base_dir / f"{repo.name}-{branch}"
        subprocess.run(
            ["git", "worktree", "add", str(worktree), "-b", branch],
            cwd=str(repo), check=True, capture_output=True, text=True,
            encoding="utf-8", errors="replace",
        )
        return worktree

    def remove(self, worktree: Path) -> None:
        """删除指定 worktree（强制）。"""
        subprocess.run(
            ["git", "worktree", "remove", str(worktree), "--force"],
            check=True, capture_output=True, text=True,
            encoding="utf-8", errors="replace",
        )
