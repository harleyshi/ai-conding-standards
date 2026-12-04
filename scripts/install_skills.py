"""Install the repository skills for Codex and Claude Code."""

import json
import os
import sys
from pathlib import Path
from tempfile import TemporaryDirectory


def install_skills(repo: Path, destination_roots: tuple) -> None:
    skills = sorted((repo / "skills").glob("*/SKILL.md"))
    if not skills:
        raise ValueError(f"No skills found in {repo / 'skills'}")

    location = (json.dumps({"repo_root": str(repo)}, ensure_ascii=True) + "\n").encode("ascii")
    pending = {}
    for root in destination_roots:
        for skill in skills:
            target_dir = root / skill.parent.name
            pending[target_dir / skill.name] = skill.read_bytes()
            pending[target_dir / "standards-root.json"] = location

    for target, content in pending.items():
        if target.exists() and target.read_bytes() == content:
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=target.parent) as staging_dir:
            staged = Path(staging_dir) / target.name
            staged.write_bytes(content)
            staged.replace(target)

    for target in pending:
        if target.name == "SKILL.md":
            print(f"Ready: {target}")


if __name__ == "__main__":
    repo = Path(__file__).resolve().parent.parent
    user_dir = Path.home()
    claude_config = os.environ.get("CLAUDE_CONFIG_DIR")
    claude_dir = Path(claude_config).expanduser() if claude_config else user_dir / ".claude"
    try:
        install_skills(repo, (user_dir / ".agents" / "skills", claude_dir / "skills"))
    except (OSError, ValueError) as exc:
        sys.exit(str(exc))
