# ABOUTME: 本文件负责 fetch_issue 的单元测试
# ABOUTME: 主要覆盖 URL 拼接、API 调用、提示块拼装、失败处理

import json
import urllib.error

import pytest

from fetch_issue import api_url, build_prompt, fetch_issue, fetch_issue_json

ISSUE = {
    "title": "新增供应商查询接口",
    "description": "为运营后台提供供应商分页查询能力。",
    "iid": 123,
}


def test_api_url_encodes_project_path() -> None:
    assert api_url("http://git.wonchuan.top", "scm/scmmanage", 123) == (
        "http://git.wonchuan.top/api/v4/projects/scm%2Fscmmanage/issues/123"
    )


def test_build_prompt_includes_title_description_iid() -> None:
    prompt = build_prompt(ISSUE)

    assert "/new-requirement" in prompt
    assert "## 需求" in prompt
    assert "## Issue" in prompt
    assert "新增供应商查询接口" in prompt
    assert "为运营后台提供供应商分页查询能力。" in prompt
    assert "#123" in prompt


def test_build_prompt_handles_empty_description() -> None:
    prompt = build_prompt({"title": "只有标题", "iid": 1})

    assert "只有标题" in prompt
    assert "#1" in prompt


def test_build_prompt_missing_fields_uses_placeholder() -> None:
    prompt = build_prompt({})

    assert "/new-requirement" in prompt
    assert "#?" in prompt


def test_fetch_issue_uses_injected_runner() -> None:
    calls = []

    def fake_runner(host, repo, issue, token):
        calls.append((host, repo, issue, token))
        return ISSUE

    prompt = fetch_issue(123, "scm/scmmanage", "http://h", "tok", runner=fake_runner)

    assert calls == [("http://h", "scm/scmmanage", 123, "tok")]
    assert "新增供应商查询接口" in prompt


def test_fetch_issue_json_sends_token_header_not_url(mocker) -> None:
    fake = mocker.patch("urllib.request.urlopen")
    fake.return_value.__enter__.return_value.read.return_value = b"{}"

    fetch_issue_json("http://h", "scm/scmmanage", 123, "sekret")

    req = fake.call_args.args[0]
    assert "sekret" in req.headers.values()  # token 在 header 里
    assert "sekret" not in req.full_url      # token 不进 URL


def test_fetch_issue_json_parses_response(mocker) -> None:
    fake = mocker.patch("urllib.request.urlopen")
    body = json.dumps(ISSUE, ensure_ascii=False).encode("utf-8")
    fake.return_value.__enter__.return_value.read.return_value = body

    data = fetch_issue_json("http://h", "scm/scmmanage", 123, "tok")

    assert data["title"] == "新增供应商查询接口"


def test_fetch_issue_json_raises_on_http_error(mocker) -> None:
    mocker.patch(
        "urllib.request.urlopen",
        side_effect=urllib.error.HTTPError("http://h", 404, "Not Found", {}, None),
    )

    with pytest.raises(RuntimeError):
        fetch_issue_json("http://h", "scm/scmmanage", 123, "tok")
