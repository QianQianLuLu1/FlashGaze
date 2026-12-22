"""PR 性能门禁要测到两份实现，且每个基准都要有可比较的结果。"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from tools.bench import check_pair

ROOT = Path(__file__).resolve().parents[1]


def _collect(cwd: Path, expected: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            str(ROOT / "benchmarks"),
            "-c",
            str(ROOT / "pyproject.toml"),
            f"--rootdir={ROOT}",
            "-m",
            "not bench_full",
            "--collect-only",
            "-q",
        ],
        cwd=cwd,
        env={
            **os.environ,
            "FLASHGAZE_BENCH_EXPECTED_ROOT": str(expected),
            "PYTHONIOENCODING": "utf-8",
            "PYTEST_ADDOPTS": "",
        },
        capture_output=True,
        check=False,
        encoding="utf-8",
        timeout=60,
    )


def test_pr_baseline_rejects_import_from_head(tmp_path: Path) -> None:
    # 两个目录都能导入 flashgaze，单看收集成功或版本号无法识别测错代码。
    shutil.copytree(
        ROOT / "flashgaze", tmp_path / "flashgaze", ignore=shutil.ignore_patterns("__pycache__")
    )
    wrong = _collect(ROOT, tmp_path)
    assert wrong.returncode == pytest.ExitCode.USAGE_ERROR, wrong.stdout + wrong.stderr
    assert str(ROOT / "flashgaze") in wrong.stderr
    assert str(tmp_path / "flashgaze") in wrong.stderr

    baseline = _collect(tmp_path, tmp_path)
    head = _collect(ROOT, ROOT)
    for run in (baseline, head):
        assert run.returncode == 0, run.stdout + run.stderr
    ids = [line for line in baseline.stdout.splitlines() if "::test_" in line]
    assert ids and ids == [line for line in head.stdout.splitlines() if "::test_" in line]
    assert all("test_score_batch_full_" not in name for name in ids)


@pytest.mark.parametrize(
    ("base", "head", "expected_error"),
    [
        (["a", "b"], ["b", "a"], ""),
        ([], [], "baseline.json"),
        (["a"], [], "head.json"),
        (["a", "scan"], ["a"], "scan"),
        (["a"], ["a", "batch"], "batch"),
        (["a", "scan"], ["a", "batch"], "scan"),
        (["a", "a"], ["a"], "baseline.json"),
        (["a"], [""], "head.json"),
    ],
)
def test_pr_requires_one_result_per_fullname(
    tmp_path: Path, base: list[str], head: list[str], expected_error: str
) -> None:
    for filename, names in (("baseline.json", base), ("head.json", head)):
        data = {"benchmarks": [{"fullname": name} for name in names]}
        (tmp_path / filename).write_text(json.dumps(data), encoding="utf-8")
    result = subprocess.run(
        [sys.executable, str(ROOT / "tools/bench/check_pair.py"), "baseline.json", "head.json"],
        cwd=tmp_path,
        capture_output=True,
        check=False,
        encoding="utf-8",
        env={**os.environ, "PYTHONIOENCODING": "utf-8"},
        timeout=30,
    )
    if expected_error:
        assert result.returncode == 1, result.stderr
        assert expected_error in result.stderr
    else:
        assert result.returncode == 0, result.stderr


def _write_samples(directory: Path, head: tuple[float, float, float]) -> None:
    for i, value in enumerate(head, 1):
        for role, mean in (("base", 100.0), ("head", value)):
            rows = [
                {"fullname": "scan", "stats": {"mean": mean}},
                {"fullname": "batch", "stats": {"mean": 150 if role == "head" and i == 3 else 100}},
            ]
            if role == "base":
                rows.reverse()
            (directory / f"{i}-{role}.json").write_text(
                json.dumps({"benchmarks": rows, "selected_cases": ["scan", "batch"]}),
                encoding="utf-8",
            )


@pytest.mark.parametrize(
    ("times", "same_tree", "hits", "verdict"),
    [
        ((114, 115, 100), False, 0, "pass"),
        ((116, 115, 90), False, 1, "noise"),  # batch 也越线一次，不能跨用例累计
        ((116, 120, 110), False, 2, "regression"),
        ((116, 116, 116), False, 3, "regression"),
        ((116, 116, 116), True, 3, "noise"),
    ],
)
def test_gate_counts_exceedances_by_case(
    tmp_path: Path, times: tuple[float, float, float], same_tree: bool, hits: int, verdict: str
) -> None:
    _write_samples(tmp_path, times)
    cases = {c.fullname: c for c in check_pair.evaluate(tmp_path, 15, same_tree=same_tree)}
    assert cases["scan"].verdict == verdict
    assert cases["scan"].exceeded == hits
    assert cases["scan"].median_pct == sorted(times)[1] - 100
    assert cases["batch"].verdict == "noise"


@pytest.mark.parametrize("value", [0, -1, True, None, "10", float("inf"), float("nan")])
def test_invalid_times_always_block(tmp_path: Path, value: object) -> None:
    _write_samples(tmp_path, (100, 100, 100))
    path = tmp_path / "2-base.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    data["benchmarks"][0]["stats"]["mean"] = value
    path.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(ValueError, match="mean"):
        check_pair.evaluate(tmp_path, 15, same_tree=True)


def test_missing_group_or_changed_case_set_never_passes(tmp_path: Path) -> None:
    _write_samples(tmp_path, (100, 100, 100))
    (tmp_path / "3-head.json").unlink()
    with pytest.raises(FileNotFoundError):
        check_pair.evaluate(tmp_path, 15, same_tree=True)
    for role in ("head", "base"):
        sample = {
            "benchmarks": [{"fullname": "scan", "stats": {"mean": 100}}],
            "selected_cases": ["scan"],
        }
        (tmp_path / f"3-{role}.json").write_text(json.dumps(sample), encoding="utf-8")
    with pytest.raises(ValueError, match="batch"):
        check_pair.evaluate(tmp_path, 15, same_tree=True)


def _checkout(path: Path, ticks: int) -> None:
    package = path / "flashgaze"
    package.mkdir(parents=True)
    (package / "__init__.py").write_text(f"TICKS = {ticks}\n", encoding="utf-8")
    for args in (
        ["init", "-q"],
        ["add", "flashgaze"],
        ["-c", "user.name=test", "-c", "user.email=test@example.invalid", "commit", "-qm", "test"],
    ):
        subprocess.run(["git", *args], cwd=path, check=True)


def _gate(root: Path, baseline: str = "base") -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [
            sys.executable,
            "-m",
            "tools.bench.run_pr",
            "--baseline",
            str(root / baseline),
            "--output-dir",
            str(root / "out"),
            "--threshold",
            "15%",
        ],
        cwd=root / "head",
        env={
            **os.environ,
            "PYTHONPATH": str(ROOT),
            "PYTHONDONTWRITEBYTECODE": "1",
            "PYTHONIOENCODING": "utf-8",
            "PYTEST_ADDOPTS": "",
        },
        capture_output=True,
        check=False,
        encoding="utf-8",
        timeout=90,
    )


def test_real_pr_runner_uses_six_processes_and_preserves_direction(tmp_path: Path) -> None:
    _checkout(tmp_path / "base", 100)
    _checkout(tmp_path / "head", 116)
    suite = tmp_path / "head" / "benchmarks"
    suite.mkdir()
    shutil.copyfile(ROOT / "pyproject.toml", suite.parent / "pyproject.toml")
    shutil.copyfile(ROOT / "benchmarks/conftest.py", suite / "conftest.py")
    # 固定时钟驱动真实 pytest-benchmark，主机负载不影响期望值。
    (suite / "test_case.py").write_text(
        """import itertools
from pathlib import Path
import pytest
from flashgaze import TICKS

ticks = itertools.count(0, TICKS)
def clock():
    return next(ticks)

@pytest.mark.benchmark(timer=clock)
def test_score(benchmark):
    with (Path.cwd().parent / "order").open("a", encoding="utf-8") as log:
        print(Path.cwd().name, file=log)
    benchmark.pedantic(lambda: None, rounds=3)

@pytest.mark.bench_full
def test_full():
    pytest.fail("quick only")
""",
        encoding="utf-8",
    )
    result = _gate(tmp_path)
    out = tmp_path / "out"
    assert (out / "report.md").exists(), result.stdout + result.stderr
    assert result.returncode == 1, result.stdout + result.stderr
    assert (tmp_path / "order").read_text(encoding="utf-8").split() == [
        "base",
        "head",
        "head",
        "base",
        "base",
        "head",
    ]
    summary = json.loads((out / "result.json").read_text(encoding="utf-8"))
    assert summary["status"] == "regression"
    assert summary["cases"][0]["change_pct"] == [16, 16, 16]
    assert "3/3" in (out / "report.md").read_text(encoding="utf-8")
    assert len(list(out.glob("*.log"))) == 6
    for sample in out.glob("*-*.json"):
        data = json.loads(sample.read_text(encoding="utf-8"))
        assert data["selected_cases"] == [data["benchmarks"][0]["fullname"]]


def test_same_checkout_is_not_a_valid_baseline(tmp_path: Path) -> None:
    _checkout(tmp_path / "head", 100)
    result = _gate(tmp_path, "head")
    assert result.returncode != 0
    report = json.loads((tmp_path / "out" / "result.json").read_text(encoding="utf-8"))
    assert report["status"] == "error" and "同一目录" in report["error"]


def test_missing_collection_manifest_is_an_error(tmp_path: Path) -> None:
    _write_samples(tmp_path, (100, 100, 100))
    path = tmp_path / "1-head.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    del data["selected_cases"]
    path.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(ValueError, match="收集清单"):
        check_pair.evaluate(tmp_path, 15, same_tree=True)


def test_invalid_git_source_cannot_downgrade_to_noise(tmp_path: Path) -> None:
    (tmp_path / "head").mkdir()
    (tmp_path / "base").mkdir()
    result = _gate(tmp_path)
    assert result.returncode != 0
    report = tmp_path / "out" / "result.json"
    assert report.exists(), result.stdout + result.stderr
    assert json.loads(report.read_text(encoding="utf-8"))["status"] == "error"


def test_same_tree_does_not_hide_pytest_failure(tmp_path: Path) -> None:
    for role in ("base", "head"):
        _checkout(tmp_path / role, 100)
    suite = tmp_path / "head" / "benchmarks"
    suite.mkdir()
    shutil.copyfile(ROOT / "pyproject.toml", suite.parent / "pyproject.toml")
    (suite / "test_failure.py").write_text("def test_fail(): assert False\n", encoding="utf-8")
    result = _gate(tmp_path)
    assert result.returncode != 0
    log = tmp_path / "out" / "1-base.log"
    assert log.exists(), result.stdout + result.stderr
    assert "test_fail" in log.read_text(encoding="utf-8")
    report = tmp_path / "out" / "result.json"
    assert json.loads(report.read_text(encoding="utf-8"))["status"] == "error"


def test_collecting_more_cases_than_reported_is_an_error(tmp_path: Path) -> None:
    _write_samples(tmp_path, (100, 100, 100))
    for path in tmp_path.glob("*.json"):
        data = json.loads(path.read_text(encoding="utf-8"))
        data["selected_cases"] = ["scan", "batch", "skipped"]
        path.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(ValueError, match="skipped"):
        check_pair.evaluate(tmp_path, 15, same_tree=True)
