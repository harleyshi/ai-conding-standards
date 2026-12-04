# ABOUTME: 本文件负责 create_issue 的单元测试
# ABOUTME: 主要覆盖 URL 拼接、POST 请求构造、响应解析、失败处理

import json
import urllib.error

import pytest

from create_issue import create_issue, create_issue_json, issues_url

RESULT = {"iid": 456, "web_url": "http://git.wonchuan.top/scm/scmmanage/-/issues/456"}


def test_issues_url_encodes_project_path() -> None:
    assert issues_url("http://git.wonchuan.top", "scm/scmmanage") == (
        "http://git.wonchuan.top/api/v4/projects/scm%2Fscmmanage/issues"
    )


def test_create_issue_json_posts_json_body_and_token_header(mocker) -> None:
    fake = mocker.patch("urllib.request.urlopen")
    fake.return_value.__enter__.return_value.read.return_value = (
        json.dumps(RESULT, ensure_ascii=False).encode("utf-8")
    )

    create_issue_json("http://h", "scm/scmmanage", "供应商查询", "正文", "sekret")

    req = fake.call_args.args[0]
    assert req.method == "POST"
    assert "sekret" in req.headers.values()          # token 在 header 里
    assert "sekret" not in req.full_url              # token 不进 URL
    assert req.headers.get("Content-type") == "application/json"
    body = json.loads(req.data.decode("utf-8"))
    assert body["title"] == "供应商查询"
    assert body["description"] == "正文"


def test_create_issue_json_parses_response(mocker) -> None:
    fake = mocker.patch("urllib.request.urlopen")
    fake.return_value.__enter__.return_value.read.return_value = (
        json.dumps(RESULT, ensure_ascii=False).encode("utf-8")
    )

    data = create_issue_json("http://h", "scm/scmmanage", "t", "d", "tok")

    assert data["iid"] == 456
    assert "issues/456" in data["web_url"]


def test_create_issue_json_raises_on_forbidden(mocker) -> None:
    mocker.patch(
        "urllib.request.urlopen",
        side_effect=urllib.error.HTTPError("http://h", 403, "Forbidden", {}, None),
    )

    with pytest.raises(RuntimeError) as exc:
        create_issue_json("http://h", "scm/scmmanage", "t", "d", "tok")
    assert "api" in str(exc.value)  # 403 时提示需要 api scope


def test_create_issue_uses_injected_runner() -> None:
    calls = []

    def fake_runner(host, repo, title, description, token):
        calls.append((host, repo, title, description, token))
        return RESULT

    result = create_issue(
        "http://h", "scm/scmmanage", "供应商查询", "正文", "tok", runner=fake_runner,
    )

    assert calls == [("http://h", "scm/scmmanage", "供应商查询", "正文", "tok")]
    assert result["iid"] == 456
