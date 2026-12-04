# ABOUTME: 本文件负责 sync_skills 的单元测试
# ABOUTME: 主要覆盖目录复制、旧文件清理、非目录过滤、空源处理

from pathlib import Path

from sync_skills import sync_skills


def _make_skill(root: Path, name: str, files: dict) -> Path:
    """在 root 下建一个 skill 目录，写入给定文件，返回该目录。"""
    skill_dir = root / name
    skill_dir.mkdir(parents=True, exist_ok=True)
    for fname, content in files.items():
        (skill_dir / fname).write_text(content, encoding="utf-8")
    return skill_dir


def test_sync_copies_skill_dirs(tmp_path) -> None:
    src = tmp_path / "src"
    dst = tmp_path / "dst"
    _make_skill(src, "new-requirement", {"SKILL.md": "v1"})
    _make_skill(src, "other-skill", {"SKILL.md": "v2"})

    synced = sync_skills(src, dst)

    assert sorted(synced) == ["new-requirement", "other-skill"]
    assert (dst / "new-requirement" / "SKILL.md").read_text(encoding="utf-8") == "v1"
    assert (dst / "other-skill" / "SKILL.md").read_text(encoding="utf-8") == "v2"


def test_sync_clears_stale_files(tmp_path) -> None:
    src = tmp_path / "src"
    dst = tmp_path / "dst"
    _make_skill(src, "new-requirement", {"SKILL.md": "new"})
    # 目标里残留源里已不存在的旧文件
    _make_skill(dst, "new-requirement", {"SKILL.md": "old", "stale.txt": "x"})

    sync_skills(src, dst)

    assert (dst / "new-requirement" / "SKILL.md").read_text(encoding="utf-8") == "new"
    assert not (dst / "new-requirement" / "stale.txt").exists()


def test_sync_ignores_non_directory_files(tmp_path) -> None:
    src = tmp_path / "src"
    dst = tmp_path / "dst"
    src.mkdir(parents=True)
    (src / "README.md").write_text("not a skill", encoding="utf-8")
    _make_skill(src, "new-requirement", {"SKILL.md": "v1"})

    synced = sync_skills(src, dst)

    assert synced == ["new-requirement"]
    assert not (dst / "README.md").exists()


def test_sync_empty_src_returns_empty(tmp_path) -> None:
    src = tmp_path / "src"
    dst = tmp_path / "dst"
    src.mkdir(parents=True)

    assert sync_skills(src, dst) == []
