# ABOUTME: 本文件负责 WorkspaceManager 的单元测试
# ABOUTME: 主要覆盖 worktree 创建、删除、异常传播等场景

import subprocess
from pathlib import Path

import pytest

from workspace_manager import WorkspaceManager


@pytest.fixture
def manager() -> WorkspaceManager:
    return WorkspaceManager(Path("/base"))


def test_should_create_worktree_and_return_path(mocker, manager: WorkspaceManager) -> None:
    mock_run = mocker.patch("subprocess.run")

    result = manager.create(Path("/repo/ai-coding-demo"), "task-2")

    assert result == Path("/base") / "ai-coding-demo-task-2"
    cmd = mock_run.call_args.args[0]
    assert "worktree" in cmd
    assert "add" in cmd


def test_should_remove_worktree(mocker, manager: WorkspaceManager) -> None:
    mock_run = mocker.patch("subprocess.run")

    manager.remove(Path("/base/ai-coding-demo-task2"))

    cmd = mock_run.call_args.args[0]
    assert "worktree" in cmd
    assert "remove" in cmd


def test_should_propagate_git_failure(mocker, manager: WorkspaceManager) -> None:
    mocker.patch("subprocess.run", side_effect=subprocess.CalledProcessError(1, "git"))

    with pytest.raises(subprocess.CalledProcessError):
        manager.create(Path("/repo/ai-coding-demo"), "task-2")
