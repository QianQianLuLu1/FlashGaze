"""重复锚点报告的口径与失败语义。仅使用临时样本，避免在测试矩阵重扫仓库。"""

from __future__ import annotations

import ast
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch

import pytest

from tools import dup_report


@pytest.fixture
def sources(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.setattr(dup_report, "REPO_ROOT", tmp_path)
    for name in dup_report.SCAN_DIRS:
        directory = tmp_path / name
        directory.mkdir()
        (directory / "sample.py").write_text("pass\n", encoding="utf-8")
    return tmp_path


def test_selection_counts_implementation_and_detects_second_copy(sources: Path) -> None:
    source = sources / "flashgaze" / "sample.py"
    source.write_text(
        "def mark_selected(rows, config):\n"
        "    for row in rows: row.selected = True\n"
        "def _reselect(rows, config):\n"
        "    return mark_selected(rows, config)\n"
        "def _mark_selected(self, rows):\n"
        "    mark_selected(rows, self.config)\n",
        encoding="utf-8",
    )
    anchors = dup_report.collect()
    assert anchors.selection_implementations == 1
    assert anchors.per_file["flashgaze/sample.py"]["selection_delegates"] == 2
    # 即使只有一条语句，自行重算也不是委托。
    original = source.read_text(encoding="utf-8")
    source.write_text(
        original.replace("return mark_selected(rows, config)", "return sorted(rows)"),
        encoding="utf-8",
    )
    assert dup_report.collect().selection_implementations == 2


def test_jsonl_append_uses_mode_not_filename(sources: Path) -> None:
    for directory, call in (
        ("flashgaze", "open(path, 'a')"),
        ("tests", "path.open(mode='a')"),
        ("benchmarks", "open('data.jsonl', 'r')"),
    ):
        (sources / directory / "sample.py").write_text(
            f"def log(path):\n    with {call} as stream:\n        stream.write(json.dumps(1))\n",
            encoding="utf-8",
        )
    anchors = dup_report.collect()
    assert anchors.per_file["benchmarks/sample.py"]["jsonl_impls"] == 0
    assert anchors.jsonl_implementations == 2


def test_report_uses_one_parse_per_file_and_no_fabricated_counts(
    sources: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sample = "".join(f"value = {i}\n" for i in range(12))
    for directory in ("tests", "benchmarks"):
        (sources / directory / "sample.py").write_text(sample, encoding="utf-8")
    output = sources / "report.json"
    with patch.object(ast, "parse", wraps=ast.parse) as parse:
        assert dup_report.main(["--json", str(output)]) == 0
    report = json.loads(output.read_bytes())
    assert parse.call_count == report["files_scanned"] == len(report["per_file"]) == 3
    assert report["cross_file_dup_groups_8"] == 5
    assert report["cross_file_dup_groups_12"] == 1
    assert report["selection_implementations"] == 0
    manual = next(line for line in capsys.readouterr().out.splitlines() if "人工核对" in line)
    assert "待核对" in manual and "7+" not in manual


def test_over_target_report_matches_json(sources: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """两种窗口都超出目标时，仍成功输出同一次扫描的实际值。"""
    sample = "".join(f"value = {i}\n" for i in range(14))
    for directory in ("tests", "benchmarks"):
        (sources / directory / "sample.py").write_text(sample, encoding="utf-8")
    # 给各行不同的计数，互换两行的值也必须能检出。两个日志函数各含一次序列化。
    code = (
        "def mark_selected(): pass\n"
        "def log_a(path):\n    with path.open('a') as f: f.write(json.dumps(1))\n"
        "def log_b(path):\n    with path.open('a') as f: f.write(json.dumps(2))\n"
        + "ScoringOptions()\n" * 4
        + "CVResult(sharpness=0.0)\n" * 5
        + "PortraitResult(face_count=0)\n" * 6
        + "_error(3)\n" * 8
        + "path.resolve()\n" * 9
        + "json.dumps(1)\n" * 8
        + "int(ExitCode.SUCCESS)\n" * 11
    )
    (sources / "flashgaze" / "sample.py").write_text(code, encoding="utf-8")
    output = sources / "report.json"
    assert dup_report.main(["--json", str(output)]) == 0
    report = json.loads(output.read_bytes())
    text = capsys.readouterr().out
    assert report["files_scanned"] == 3 and "文件数: 3" in text
    # 独立按展示名称取行，避免与渲染器共用同一份字段映射。
    for label, field, count, target in (
        ("8 行", "cross_file_dup_groups_8", 7, "≤6"),
        ("12 行", "cross_file_dup_groups_12", 3, "0"),
        ("ScoringOptions(", "scoring_options_calls", 4, "≤18"),
        ("CVResult(", "cv_error_placeholders", 5, "≤2"),
        ("PortraitResult(", "portrait_placeholders", 6, "≤3"),
        ("_error(", "error_magic_calls", 8, "0"),
        (".resolve()", "resolve_calls", 9, "≤70"),
        ("noqa:", "ble001_noql_comments", 0, "≤35"),
        ("json.dumps(", "json_dumps_calls", 10, "≤30"),
        ("入选算法", "selection_implementations", 1, "1"),
        ("JSONL", "jsonl_implementations", 2, "1 套"),
    ):
        assert report[field] == count
        (row,) = (line for line in text.splitlines() if line.startswith(label))
        assert re.search(rf"\s+{count}\s+{target}$", row), row
    assert report["error_exitcode_calls"] == 11
    assert "_error 魔数 8 次 / int(ExitCode.*) 11 次" in text


@pytest.mark.parametrize("problem", ["missing", "empty", "syntax"])
def test_incomplete_scan_fails_without_publishing(sources: Path, problem: str) -> None:
    script = sources / "tools" / "dup_report.py"
    script.parent.mkdir()
    shutil.copyfile(dup_report.__file__, script)
    sample = sources / "benchmarks" / "sample.py"
    if problem == "syntax":
        sample.write_text("def invalid(\n", encoding="utf-8")
    else:
        sample.unlink()
        if problem == "missing":
            sample.parent.rmdir()
    result = subprocess.run(
        [sys.executable, "-I", "-S", str(script)], capture_output=True, check=False
    )
    assert result.returncode != 0
    assert b"benchmarks" in result.stderr
    assert not result.stdout
    assert not (sources / "_dup_anchors.json").exists()


def test_advisory_uses_one_stdlib_run() -> None:
    workflow = dup_report.REPO_ROOT / ".github" / "workflows" / "dup-advisory.yml"
    lines = workflow.read_text(encoding="utf-8").splitlines()
    steps = "\n".join(line for line in lines if not line.lstrip().startswith("#"))
    assert "continue-on-error: true" in steps
    assert "pip install" not in steps
    assert steps.count("python tools/dup_report.py") == 1
    assert "GITHUB_STEP_SUMMARY" in steps
