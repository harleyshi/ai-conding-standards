# ABOUTME: 本文件负责通过 GitLab API 拉取 issue 并生成 /new-requirement 提示块
# ABOUTME: 主要包含 api_url、fetch_issue_json、build_prompt、fetch_issue、main

"""手动触发需求流程的入口：用 GitLab API 拉取 issue，拼成可直接贴给 Claude 的提示块。

阶段 1（Webhook 未落地前）的桥接工具：需求已经写在 GitLab issue 里，本脚本直接调
GitLab REST API 把 issue 正文拉出来，拼成 /new-requirement 提示块，让提需求的人不用
重新贴一遍正文。token 从环境变量 GITLAB_TOKEN 读取，脚本本身不打印、不落盘任何凭证。
"""

import argparse
import json
import os
import subprocess
import urllib.error
import urllib.parse
import urllib.request
from typing import Callable, Dict, Tuple


def parse_remote_url(url: str) -> Tuple[str, str]:
    """把 git remote 地址解析成 (host, repo)。支持 http(s)、ssh://、scp-like 三种。"""
    url = url.strip()
    if url.endswith(".git"):
        url = url[:-4]
    if url.startswith(("http://", "https://")):
        parsed = urllib.parse.urlsplit(url)
        return f"{parsed.scheme}://{parsed.netloc}", parsed.path.lstrip("/")
    if url.startswith("ssh://"):
        parsed = urllib.parse.urlsplit(url)
        host = parsed.netloc.split("@", 1)[-1]
        return f"https://{host}", parsed.path.lstrip("/")
    if ":" in url:
        left, _, path = url.partition(":")
        host = left.split("@", 1)[-1]
        return f"https://{host}", path
    raise ValueError(f"无法解析 git remote 地址：{url}")


def derive_remote(cwd: str = ".") -> Tuple[str, str]:
    """从目标项目 `git remote get-url origin` 派生 (host, repo)。"""
    proc = subprocess.run(
        ["git", "remote", "get-url", "origin"],
        cwd=cwd, capture_output=True, text=True,
        encoding="utf-8", errors="replace",
    )
    if proc.returncode != 0 or not proc.stdout.strip():
        raise RuntimeError(
            "无法从 git remote 派生 host/repo：当前目录不是 git 仓库或没有 origin，"
            "请显式传入 --host 与 --repo。"
        )
    return parse_remote_url(proc.stdout.strip())


def api_url(host: str, repo: str, issue: int) -> str:
    """拼出 GitLab API 的 issue 地址（项目路径做 URL 编码）。"""
    project = urllib.parse.quote(repo, safe="")
    return f"{host.rstrip('/')}/api/v4/projects/{project}/issues/{issue}"


def fetch_issue_json(host: str, repo: str, issue: int, token: str) -> Dict:
    """调用 GitLab API 拉取 issue，返回解析后的 dict。"""
    req = urllib.request.Request(
        api_url(host, repo, issue), headers={"PRIVATE-TOKEN": token},
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        raise RuntimeError(
            f"GitLab API 返回 {exc.code}：请确认 issue 号、项目路径是否正确，token 是否为 read_api 只读。"
        ) from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"无法连接 GitLab（{exc.reason}）：请确认 host 可达。") from exc


def build_prompt(issue: Dict) -> str:
    """把 issue dict 拼成 /new-requirement 提示块。"""
    title = (issue.get("title") or "").strip()
    description = (issue.get("description") or "").strip()
    iid = issue.get("iid", "?")

    parts = ["/new-requirement", "", "## 需求"]
    if title:
        parts += [title, ""]
    if description:
        parts += [description, ""]
    parts += ["## Issue", f"#{iid}"]
    return "\n".join(parts)


def fetch_issue(
    issue: int,
    repo: str,
    host: str,
    token: str = "",
    runner: Callable[[str, str, int, str], Dict] = fetch_issue_json,
) -> str:
    """拉取 issue 并生成提示块；runner 可注入以便测试。"""
    return build_prompt(runner(host, repo, issue, token))


def main() -> None:
    parser = argparse.ArgumentParser(
        description="通过 GitLab API 拉取 issue，生成 /new-requirement 提示块（阶段 1 手动触发）",
    )
    parser.add_argument("--issue", type=int, required=True, help="GitLab issue 号（iid）")
    parser.add_argument("--repo", default=None, help="GitLab 项目路径，如 group/project；缺省从 git remote 派生")
    parser.add_argument("--host", default=None, help="GitLab 地址；缺省从 git remote 派生")
    parser.add_argument("--cwd", default=".", help="派生 host/repo 时所在目录（目标项目根目录）")
    parser.add_argument("--out", default=None, help="可选：把提示块写入文件而不是打印到屏幕")
    args = parser.parse_args()

    token = os.environ.get("GITLAB_TOKEN")
    if not token:
        raise SystemExit(
            '未找到 GITLAB_TOKEN 环境变量。请先执行：setx GITLAB_TOKEN "<你的只读token>" 并重开终端。'
        )

    repo, host = args.repo, args.host
    if not repo or not host:
        try:
            derived_host, derived_repo = derive_remote(args.cwd)
        except RuntimeError as exc:
            raise SystemExit(str(exc)) from exc
        repo = repo or derived_repo
        host = host or derived_host

    prompt = fetch_issue(args.issue, repo, host, token)

    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(prompt + "\n")
        print(f"提示块已写入 {args.out}，复制内容贴给 Claude Code 即可。")
    else:
        print(prompt)


if __name__ == "__main__":
    main()
