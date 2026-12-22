"""在同一台机器上对 merge-base 和当前 checkout 做三组 quick 基准。"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from dataclasses import asdict
from pathlib import Path

from .check_pair import PAIRS, Comparison, evaluate


def _revision(root: Path) -> tuple[str, str]:
    def git(*args: str) -> str:
        return subprocess.check_output(["git", *args], cwd=root, encoding="utf-8").strip()

    if Path(git("rev-parse", "--show-toplevel")).resolve() != root:
        raise ValueError(f"{root} 不是仓库根目录")
    commit, tree = git("rev-parse", "HEAD", "HEAD:flashgaze").splitlines()
    if not all(re.fullmatch(r"[0-9a-f]{40}(?:[0-9a-f]{24})?", sha) for sha in (commit, tree)):
        raise ValueError(f"{root} 无法确认提交和产品目录树")
    if not (root / "flashgaze").is_dir() or git(
        "status", "--porcelain", "--untracked-files=normal", "--", "flashgaze"
    ):
        raise ValueError(f"{root} 中的 flashgaze/ 与提交不符")
    return commit, tree


def _measure(head: Path, root: Path, output: Path, stem: str) -> None:
    """始终使用 head 的基准和配置，从被测代码所在的目录启动新解释器。"""
    log = output / f"{stem}.log"
    print(f"{stem}  {root}", flush=True)
    with log.open("wb") as stream:
        run = subprocess.run(
            [
                sys.executable,
                "-m",
                "pytest",
                str(head / "benchmarks"),
                "-c",
                str(head / "pyproject.toml"),
                f"--rootdir={head}",
                "-m",
                "not bench_full",
                "--benchmark-disable-gc",
                f"--benchmark-json={output / stem}.json",
            ],
            cwd=root,
            env={
                **os.environ,
                "FLASHGAZE_BENCH_EXPECTED_ROOT": str(root),
                "PYTHONIOENCODING": "utf-8",
                "PYTEST_ADDOPTS": "",
            },
            stdout=stream,
            stderr=subprocess.STDOUT,
            check=False,
        )
    if run.returncode:
        raise RuntimeError(f"{stem} pytest 退出码 {run.returncode}，请检查 {log.name}")


def _report(
    status: str, cases: list[Comparison], threshold: int, base: str, head: str, same_tree: bool
) -> str:
    labels = {"pass": "通过", "noise": "测量波动", "regression": "性能回归"}
    lines = [
        f"## PR 性能基准 · {labels[status]}",
        "",
        f"A = `{base[:12]}`，B = `{head[:12]}`。各列均为 A → B 的平均耗时（ms）和变化率。",
        f"同一用例至少两组耗时增加严格超过 {threshold}% 且 `flashgaze/` 不同时阻断。",
        "两版产品目录树相同，越线仅作波动记录。" if same_tree else "两版产品目录树不同。",
        "",
        "| 用例 | 第 1 组 AB | 第 2 组 BA | 第 3 组 AB | 变化中位数 | 越线 | 结论 |",
        "|---|---:|---:|---:|---:|---:|---|",
    ]
    for case in cases:
        name = case.fullname.split("::", 1)[-1].replace("|", r"\|").replace("`", "'")
        cells = [
            f"{a * 1000:.3f} → {b * 1000:.3f} ({d:+.2f}%)"
            for a, b, d in zip(case.base_seconds, case.head_seconds, case.change_pct, strict=True)
        ]
        lines.append(
            f"| `{name}` | {' | '.join(cells)} | {case.median_pct:+.2f}% "
            f"| {case.exceeded}/{len(PAIRS)} | {labels[case.verdict]} |"
        )
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--threshold", required=True)
    args = parser.parse_args()
    output = args.output_dir.resolve()
    output.mkdir(parents=True, exist_ok=True)
    if any(output.iterdir()):
        parser.error("结果目录必须为空，避免混用旧数据")

    result: dict[str, object] = {}
    try:
        match = re.fullmatch(r"([0-9]+)%", args.threshold)
        if not match:
            raise ValueError("门限必须是整数百分比，例如 15%")
        threshold = int(match[1])
        roots = {"base": args.baseline.resolve(), "head": Path.cwd().resolve()}
        if roots["base"] == roots["head"]:
            raise ValueError("基线和被测版本不能使用同一目录")
        base, base_tree = _revision(roots["base"])
        head, head_tree = _revision(roots["head"])
        same_tree = base_tree == head_tree
        result.update(
            threshold_pct=threshold,
            base=base,
            head=head,
            base_tree=base_tree,
            head_tree=head_tree,
            same_tree=same_tree,
            order=PAIRS,
        )
        for i, order in enumerate(PAIRS, 1):
            for role in order:
                _measure(roots["head"], roots[role], output, f"{i}-{role}")

        cases = evaluate(output, threshold, same_tree=same_tree)
        verdicts = {case.verdict for case in cases}
        status = (
            "regression" if "regression" in verdicts else "noise" if "noise" in verdicts else "pass"
        )
        result.update(status=status, cases=[asdict(case) for case in cases])
        report = _report(status, cases, threshold, base, head, same_tree)
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError) as exc:
        status = "error"
        result.update(status=status, error=str(exc))
        print(exc, file=sys.stderr)
        report = (
            "## PR 性能基准 · 测量失败\n\n本次对比无效，请查看运行日志和产物中的 `result.json`。\n"
        )

    (output / "result.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )
    (output / "report.md").write_text(report, encoding="utf-8")
    return int(status in {"regression", "error"})


if __name__ == "__main__":
    sys.exit(main())
