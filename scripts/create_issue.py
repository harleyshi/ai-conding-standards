# ABOUTME: 本文件负责通过 GitLab API 新建 issue 并返回新 issue 号
# ABOUTME: 主要包含 issues_url、create_issue_json、create_issue、main

"""需求讨论后的收口工具：把轻量需求说明作为正文，在 GitLab 上新建 issue。

复用 fetch_issue 的 derive_remote 派生 host/repo。token 需 api scope（read_api
只读不能建 issue）。脚本本身不打印、不落盘任何凭证。输入走 payload JSON 文件，
输出写 --out 文件，绕开 Windows GBK 控制台中文乱码。
"""

import argparse
import json
import os
import urllib.error
import urllib.parse
import urllib.request
from typing import Callable, Dict

from fetch_issue import derive_remote


def issues_url(host: str, repo: str) -> str:
    """拼出 GitLab API 的 issues 集合地址（项目路径做 URL 编码）。"""
    project = urllib.parse.quote(repo, safe="")
    return f"{host.rstrip('/')}/api/v4/projects/{project}/issues"


def create_issue_json(
    host: str, repo: str, title: str, description: str, token: str,
) -> Dict:
    """调 GitLab API 新建 issue，返回解析后的 dict（含 iid、web_url）。"""
    body = json.dumps(
        {"title": title, "description": description}, ensure_ascii=False,
    ).encode("utf-8")
    req = urllib.request.Request(
        issues_url(host, repo),
        data=body,
        method="POST",
        headers={"PRIVATE-TOKEN": token, "Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        if exc.code == 403:
            raise RuntimeError(
                "GitLab 返回 403：token 权限不足，建 issue 需要 api scope（read_api 只读不行）。"
            ) from exc
        raise RuntimeError(
            f"GitLab API 返回 {exc.code}：新建 issue 失败，请确认项目路径与 token 权限。"
        ) from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"无法连接 GitLab（{exc.reason}）：请确认 host 可达。") from exc


def create_issue(
    host: str,
    repo: str,
    title: str,
    description: str,
    token: str = "",
    runner: Callable[..., Dict] = create_issue_json,
) -> Dict:
    """新建 issue 并返回结果 dict；runner 可注入以便测试。"""
    return runner(host, repo, title, description, token)


def _load_payload(path: str) -> Dict:
    """读 payload JSON 文件，返回 {"title": ..., "description": ...}。"""
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    title = (data.get("title") or "").strip()
    if not title:
        raise SystemExit("payload 缺少 title 字段。")
    return {"title": title, "description": (data.get("description") or "").strip()}


def main() -> None:
    parser = argparse.ArgumentParser(
        description="通过 GitLab API 新建 issue（需求讨论收口）",
    )
    parser.add_argument("--payload-file", required=True, help="UTF-8 JSON 文件，含 title 与 description")
    parser.add_argument("--repo", default=None, help="GitLab 项目路径，如 group/project；缺省从 git remote 派生")
    parser.add_argument("--host", default=None, help="GitLab 地址；缺省从 git remote 派生")
    parser.add_argument("--cwd", default=".", help="派生 host/repo 时所在目录（目标项目根目录）")
    parser.add_argument("--out", default=None, help="可选：把结果（iid/web_url）写入文件而不是打印")
    args = parser.parse_args()

    payload = _load_payload(args.payload_file)

    token = os.environ.get("GITLAB_TOKEN")
    if not token:
        raise SystemExit(
            '未找到 GITLAB_TOKEN 环境变量。请先执行：setx GITLAB_TOKEN "<带 api 权限的token>" 并重开终端。'
        )

    repo, host = args.repo, args.host
    if not repo or not host:
        derived_host, derived_repo = derive_remote(args.cwd)
        repo = repo or derived_repo
        host = host or derived_host

    result = create_issue(host, repo, payload["title"], payload["description"], token)
    iid = result.get("iid", "?")
    web_url = result.get("web_url", "")

    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            json.dump({"iid": iid, "web_url": web_url}, fh, ensure_ascii=False, indent=2)
        print(f"新 issue 已创建：#{iid}，结果已写入 {args.out}")
    else:
        print(f"新 issue 已创建：#{iid} {web_url}")


if __name__ == "__main__":
    main()
