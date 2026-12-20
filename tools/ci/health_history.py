"""在独立检出的 gh-pages 分支上读写夜间历史，推送并核实后才允许执行治理动作。"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any

from tools.extras_health import fresh_run, load_history

HISTORY = "dev/extras-health/history.json"
REMOTE = "refs/remotes/origin/gh-pages"


def _git(repo: Path, *args: str) -> bytes:
    return subprocess.run(
        ["git", *args],
        cwd=repo,
        stdout=subprocess.PIPE,
        check=True,
        env={**os.environ, "GIT_TERMINAL_PROMPT": "0"},
    ).stdout


def _current(repo: Path) -> list[dict[str, Any]]:
    if _git(repo, "symbolic-ref", "HEAD").strip() != b"refs/heads/gh-pages":
        raise ValueError("必须独立检出 gh-pages")
    if _git(repo, "status", "--porcelain", "--", HISTORY):
        raise ValueError("历史文件有未提交的改动")
    # 只有查询成功、树中尚无文件时才允许冷启动。检出不完整或内容损坏均失败。
    target = repo.resolve() / HISTORY
    if target.resolve() != target:
        raise ValueError("不允许通过链接读写历史文件")
    entry = _git(repo, "ls-tree", "HEAD", "--", HISTORY)
    if not entry:
        return []
    if not entry.startswith((b"100644 blob ", b"100755 blob ")):
        raise ValueError("历史路径必须是普通文件")
    return load_history(target)


def _publish(repo: Path, source: Path, history: list[dict[str, Any]], run_id: str) -> None:
    new = load_history(source)
    if (
        not fresh_run(history, run_id)
        or not new
        or new[-1].get("run_id") != run_id
        or new[:-1] != history
    ):
        raise ValueError("只允许在当前历史末尾追加本次运行的一条记录")
    _git(repo, "fetch", "origin", f"+refs/heads/gh-pages:{REMOTE}")
    # 允许其他工作流更新图表，拒绝覆盖并发写入的健康历史或推送本地无关提交。
    _git(repo, "merge-base", "--is-ancestor", "HEAD", REMOTE)
    _git(repo, "diff", "--quiet", "HEAD", REMOTE, "--", HISTORY)
    target = repo / HISTORY
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(source.read_bytes())
    _git(repo, "add", "--", HISTORY)
    _git(
        repo,
        "-c",
        "user.name=github-actions[bot]",
        "-c",
        "user.email=41898282+github-actions[bot]@users.noreply.github.com",
        "commit",
        "--only",
        "-m",
        f"Record extras health for run {run_id}",
        "--",
        HISTORY,
    )
    subprocess.run(
        [sys.executable, str(Path(__file__).with_name("push_gh_pages.py")), "--repo", str(repo)],
        check=True,
    )
    _git(repo, "fetch", "origin", f"+refs/heads/gh-pages:{REMOTE}")
    if json.loads(_git(repo, "show", f"{REMOTE}:{HISTORY}")) != new:
        raise ValueError("远端历史回读结果不一致")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["read", "publish"])
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--file", type=Path, required=True)
    parser.add_argument("--run-id", default="")
    args = parser.parse_args()
    try:
        history = _current(args.repo)
        if args.command == "read":
            fresh = not args.run_id or fresh_run(history, args.run_id)
            if not fresh:
                print(f"跳过已处理或过旧的运行 {args.run_id}", file=sys.stderr)
            args.file.write_text(json.dumps(history, ensure_ascii=False), encoding="utf-8")
            print(f"fresh={str(fresh).lower()}")
        else:
            _publish(args.repo, args.file, history, args.run_id)
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        print(f"extras-health history: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
