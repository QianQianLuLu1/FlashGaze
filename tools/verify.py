"""跨平台门禁。默认跑本地全量，CI 的静态检查由独立 job 承担。"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
import time
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree

from tests.golden_compare import fixture_digest

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = "test_mcp_schema_snapshot"
SNAPSHOTS = {
    SCHEMA,
    "test_cli_score_json_snapshot",
    "test_cli_score_csv_snapshot",
    "test_cli_score_xlsx_snapshot",
    "test_cli_cleanup_dry_run_snapshot",
    "test_mcp_responses_snapshot",
    "test_mcp_tool_states_snapshot",
    "test_webui_report_snapshot",
}


def check_snapshots(report: Path, *, full: bool) -> int:
    """仅接受约定的快照各执行成功一次，其他测试的正常 skip 不受影响。"""
    expected = SNAPSHOTS if full else {SCHEMA}
    seen: set[str] = set()
    for case in ElementTree.parse(report).iter("testcase"):
        if case.get("classname") != "tests.test_governance_baseline":
            continue
        name = case.get("name", "")
        if name in seen or name not in expected:
            raise ValueError(f"快照重复或未按分组执行: {name}")
        if any(case.find(tag) is not None for tag in ("skipped", "failure", "error")):
            raise ValueError(f"快照未通过: {name}")
        seen.add(name)
    if missing := expected - seen:
        raise ValueError(f"快照未执行: {sorted(missing)}")
    return len(seen)


def _run(*args: str) -> None:
    print(">", "python -m", *args, flush=True)
    env = os.environ.copy()
    if args[0] == "pytest":
        # 评分配置和 Pillow 的像素上限可能在模块导入时就已读取。
        for key in tuple(env):
            if key.startswith("FLASHGAZE_") or key == "PYTEST_ADDOPTS":
                del env[key]
    subprocess.run([sys.executable, "-m", *args], check=True, cwd=ROOT, env=env)


def _tests(report: Path, *, full: bool, golden_only: bool, ci: bool) -> None:
    args = ["-v" if ci else "-q", "--tb=short"]
    if golden_only:
        args.extend(["tests/test_governance_baseline.py", "-m", "golden"])
    else:
        args.extend(["tests/", "--cov=flashgaze", "--cov-report=term-missing"])
        if ci:
            args.append("--cov-report=xml:coverage.xml")
        if not full:
            args.extend(["-m", "not e2e and not golden_cv"])

    # 使用新文件，避免本轮 pytest 中断后误读上一次的 JUnit。
    started = time.monotonic()
    with TemporaryDirectory(dir=report.parent) as tmp:
        output = Path(tmp) / report.name
        try:
            _run("pytest", *args, f"--junitxml={output}")
            count = check_snapshots(output, full=full)
        finally:
            if output.is_file():
                output.replace(report)
    elapsed = time.monotonic() - started
    print(f"[verify] {report.name} snapshots={count} passed elapsed={elapsed:.2f}s", flush=True)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--golden", action="store_true", help="只复验八份快照")
    mode.add_argument("--ci", choices=("fast", "full"), help="CI 主矩阵测试分组")
    parser.add_argument("--junitxml", type=Path, help="保留 JUnit 报告")
    args = parser.parse_args(argv)
    try:
        if not args.golden and not args.ci:
            _run("ruff", "check", ".")
            _run("ruff", "format", "--check", ".")
            _run("mypy")
            _run("mypy", "--platform", "linux")
            _run("mypy", "--platform", "win32")
            _run("tools.check_agents_md")
            _run("tools.coverage_policy", "--check")
            _run("tools.sync_docs", "--check")
        full = args.ci != "fast"
        with TemporaryDirectory() as tmp:
            report = (args.junitxml or Path(tmp) / "junit.xml").resolve()
            digest = fixture_digest()
            print(f"[verify] fixtures sha256={digest}", flush=True)
            _tests(report, full=full, golden_only=args.golden, ci=bool(args.ci))
            if full and not args.golden:
                if fixture_digest() != digest:
                    raise ValueError("两轮测试的输入文件不一致")
                repeat = report.with_name(f"{report.stem}-golden.xml")
                _tests(repeat, full=True, golden_only=True, ci=bool(args.ci))
    except subprocess.CalledProcessError as exc:
        return exc.returncode
    except (AssertionError, OSError, ValueError, ElementTree.ParseError) as exc:
        print(f"[verify] FAILED: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
