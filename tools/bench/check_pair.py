"""校验基准用例集合，按用例汇总 PR 三组配对测量。命令行仍支持两份 JSON 对照。"""

from __future__ import annotations

import argparse
import json
import math
import statistics
import sys
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path

PAIRS = (("base", "head"), ("head", "base"), ("base", "head"))


@dataclass(frozen=True)
class Comparison:
    fullname: str
    base_seconds: list[float]
    head_seconds: list[float]
    change_pct: list[float]
    median_pct: float
    exceeded: int
    verdict: str


def _read(path: Path, *, require_selection: bool = False) -> dict[str, object]:
    data = json.loads(path.read_text(encoding="utf-8"))
    rows = data.get("benchmarks") if isinstance(data, dict) else None
    if not isinstance(rows, list) or not rows:
        raise ValueError(f"{path} 缺少非空的 benchmarks 列表")

    results: dict[str, object] = {}
    for row in rows:
        name = row.get("fullname") if isinstance(row, dict) else None
        if not isinstance(name, str) or not name.strip():
            raise ValueError(f"{path} 含无效的 fullname")
        if name in results:
            raise ValueError(f"{path} 含重复的 fullname {name}")
        stats = row.get("stats")
        results[name] = stats.get("mean") if isinstance(stats, dict) else None
    if require_selection or "selected_cases" in data:
        selected = data.get("selected_cases")
        if not isinstance(selected, list) or not all(isinstance(s, str) for s in selected):
            raise ValueError(f"{path} 缺少有效的收集清单")
        if sorted(selected) != sorted(results):
            raise ValueError(
                f"{path} 收集与实测不符，差异 {sorted(set(selected) ^ results.keys())}"
            )
    return results


def _means(path: Path) -> dict[str, float]:
    means: dict[str, float] = {}
    for name, value in _read(path, require_selection=True).items():
        if (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not math.isfinite(value)
            or value <= 0
        ):
            raise ValueError(f"{path.name} 中 {name} 的 stats.mean 无效")
        means[name] = value
    return means


def evaluate(directory: Path, threshold: int, *, same_tree: bool) -> list[Comparison]:
    """按身份读取，反序测量仍计算 head/base。任何一轮缺项都使对比失效。"""
    base = [_means(directory / f"{i}-base.json") for i in range(1, len(PAIRS) + 1)]
    head = [_means(directory / f"{i}-head.json") for i in range(1, len(PAIRS) + 1)]
    names = base[0].keys()
    for role, runs in (("base", base), ("head", head)):
        for i, run in enumerate(runs, 1):
            if names != run.keys():
                raise ValueError(f"{i}-{role}.json 用例不一致，差异 {sorted(names ^ run.keys())}")

    cases = []
    for name in sorted(names):
        a = [run[name] for run in base]
        b = [run[name] for run in head]
        # 依 JSON 中的十进制值判断严格越线，避免恰好 15% 时的二进制舍入。
        changes = [(Decimal(str(y)) / Decimal(str(x)) - 1) * 100 for x, y in zip(a, b, strict=True)]
        hits = sum(delta > threshold for delta in changes)
        verdict = "noise" if hits else "pass"
        if hits >= 2 and not same_tree:
            verdict = "regression"
        cases.append(
            Comparison(
                name,
                a,
                b,
                [float(d) for d in changes],
                float(statistics.median(changes)),
                hits,
                verdict,
            )
        )
    return cases


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("head", type=Path)
    args = parser.parse_args()
    try:
        baseline = _read(args.baseline).keys()
        head = _read(args.head).keys()
    except (OSError, ValueError) as exc:
        print(f"无法核对基准结果，{exc}", file=sys.stderr)
        return 1
    if baseline != head:
        print(
            f"基准用例不一致，基线独有 {sorted(baseline - head)}，被测版本独有 {sorted(head - baseline)}",
            file=sys.stderr,
        )
        return 1
    print(f"两轮基准的 {len(head)} 个 fullname 全部匹配")
    return 0


if __name__ == "__main__":
    sys.exit(main())
