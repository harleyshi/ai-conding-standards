# ABOUTME: 本文件负责胶水脚本的端到端验证
# ABOUTME: 串起 agent_runner、mvn_runner、fix_loop、ai_reviewer 做真实闭环验证

"""端到端验证：编码 → 测试通过 → 制造失败 → 自动修复 → 独立审查。"""

import subprocess
from pathlib import Path

from agent_runner import AgentRunner
from ai_reviewer import AiReviewer
from fix_loop import FixLoop
from mvn_runner import MvnRunner

DEMO = Path("D:/workspace/vscode/xiaoniu-work/ai-coding-demo")
SERVICE_FILE = DEMO / "src/main/java/com/xiaoniu/demo/PriceSnapshot.java"


def _git_diff(cwd: Path) -> str:
    proc = subprocess.run(
        ["git", "diff", "HEAD"], cwd=str(cwd), capture_output=True, text=True,
        encoding="utf-8", errors="replace",
    )
    return proc.stdout


def _break_impl() -> bool:
    """把 getPriceAsDouble 的返回值改错，制造测试失败。"""
    content = SERVICE_FILE.read_text(encoding="utf-8")
    old = "return price.doubleValue();"
    if old not in content:
        print("警告：未找到 return price.doubleValue();，跳过制造失败")
        return False
    SERVICE_FILE.write_text(content.replace(old, "return 0.0;"), encoding="utf-8")
    return True


def main() -> None:
    agent = AgentRunner()
    mvn = MvnRunner()

    # Step 1: 编码（正确实现 getPriceAsDouble + 测试）
    task = (
        "给 PriceSnapshot 类添加一个 getPriceAsDouble() 方法，返回 price.doubleValue()。"
        "同时添加单元测试 should_returnPriceAsDouble，"
        "断言 getPriceAsDouble() 等于 price.doubleValue()。"
    )
    enc = agent.run(task, DEMO)
    print(f"[1] 编码: success={enc.success}, cost={enc.cost_usd:.2f}")

    # Step 2: 测试（预期通过）
    t = mvn.run(DEMO)
    print(f"[2] 测试: success={t.success}, run={t.tests_run}, failures={t.failures}")

    # Step 3: 制造失败
    broken = _break_impl()
    print(f"[3] 制造失败: {'已改坏' if broken else '跳过'}")

    # Step 4: 测试（预期失败）
    t = mvn.run(DEMO)
    print(f"[4] 测试: success={t.success}, failures={t.failures}")

    # Step 5: 自动修复循环
    fix = FixLoop(mvn, agent, max_attempts=2)
    f = fix.run_until_pass(DEMO)
    print(f"[5] 修复循环: success={f.success}, attempts={f.attempts}, cost={f.total_cost_usd:.2f}")

    # Step 6: 独立审查（只读权限）
    reviewer = AiReviewer(AgentRunner(allowed_tools=["Read"]))
    diff = _git_diff(DEMO)
    r = reviewer.review(DEMO, "给 PriceSnapshot 添加 getPriceAsDouble 方法", diff)
    print(f"[6] 审查: success={r.success}, report长度={len(r.report)}")
    if r.report:
        print("--- 审查报告摘要 ---")
        print(r.report[:500])


if __name__ == "__main__":
    main()
