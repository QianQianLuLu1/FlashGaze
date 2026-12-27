"""可恢复评分的提交、校验、恢复及 CLI 只读协议。"""

from __future__ import annotations

import json
import shutil
import sqlite3
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest

from flashgaze.cli.entry import main
from flashgaze.defaults import ENV_CONFIG_FILE, ENV_VLM_BREAKER_THRESHOLD, SCORE_TASK_DIR_NAME
from flashgaze.models.schemas import ExitCode
from tests.factories import make_score


@pytest.fixture
def photos(tmp_path: Path, fixtures_dir: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.delenv(ENV_CONFIG_FILE, raising=False)
    for name in ("blurry.jpg", "corrupted.jpg", "sharp.jpg"):
        shutil.copyfile(fixtures_dir / name, tmp_path / name)
    return tmp_path


_RUN = ["--no-vlm", "--task", "set1", "--top", "1"]
_PAUSE = [*_RUN, "--task-budget", "0.000001"]


def _json(directory: Path, capsys: pytest.CaptureFixture[str], *args: str) -> dict[str, Any]:
    capsys.readouterr()
    assert main(["score", str(directory), *args]) == ExitCode.SUCCESS
    result: dict[str, Any] = json.loads(capsys.readouterr().out)
    return result


def test_cv_interrupt_resume(
    photos: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    from flashgaze.core.pipeline import TaskScorer

    original = TaskScorer.score
    calls: list[str] = []
    interrupted = False

    def score(self: TaskScorer, path: str) -> Any:
        nonlocal interrupted
        if len(calls) == 1 and not interrupted:
            interrupted = True
            raise KeyboardInterrupt
        calls.append(Path(path).name)
        return original(self, path)

    monkeypatch.setattr(TaskScorer, "score", score)
    with pytest.raises(KeyboardInterrupt):
        main([str(photos), *_RUN])
    state = _json(photos, capsys, "--task-status", "set1")
    assert (state["state"], state["completed"]) == ("interrupted", 1)
    done = _json(photos, capsys, *_RUN)
    assert (done["state"], done["errors"], done["completed"]) == ("completed", 1, 3)
    assert _json(photos, capsys, *_RUN) == done
    report = _json(photos, capsys, "--task-result", "set1")
    assert calls == ["blurry.jpg", "corrupted.jpg", "sharp.jpg"]
    baseline = _json(photos, capsys, "--no-vlm", "--workers", "1", "--top", "1", "--json")
    for data in (report, baseline):
        data["summary"].pop("elapsed_ms")
    assert report == baseline
    print(f"interrupted 1/3 -> completed 3/3, score calls={calls}, report=equal")


@pytest.mark.parametrize("legacy", ["original", "smart", "fill"])
def test_can_resume_task_created_before_curation_options(
    photos: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch, legacy: str
) -> None:
    from dataclasses import fields

    from flashgaze.core import score_task

    added = {"classify", "group_people", "detect_defects", "personalize", "preset", "balance"}
    flags = []
    if legacy == "original":
        added.update(("smart_select", "fill_top"))
    elif legacy == "fill":
        flags = ["--fill-top"]
    with monkeypatch.context() as old:
        old.setattr(
            score_task, "fields", lambda cfg: [f for f in fields(cfg) if f.name not in added]
        )
        status = _json(photos, capsys, *_PAUSE, *flags)
    assert status["state"] == "paused"
    assert main([str(photos), *_RUN, *flags, "--detect-defects"]) == ExitCode.PARAM_ERROR
    assert _json(photos, capsys, "--task-status", "set1") == status
    assert _json(photos, capsys, *_RUN, *flags)["state"] == "completed"


def test_read_only_no_config_or_scan(
    photos: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    status = _json(photos, capsys, *_PAUSE)
    assert status["state"] == "paused"
    (photos / "sharp.jpg").unlink()
    from flashgaze.cli.parser import CLIParser

    def forbidden(*args: object, **kwargs: object) -> None:
        pytest.fail("查询不应读取配置、扫描或评分")

    monkeypatch.setattr(CLIParser, "_config_from_ns", forbidden)
    monkeypatch.setattr("flashgaze.core.score_task.prepare", forbidden)
    assert _json(photos, capsys, "--task-status", "set1") == status
    partial = _json(photos, capsys, "--task-result", "set1")
    assert [s["file"] for s in partial["images"]] == ["blurry.jpg"]
    assert "selected" not in partial["images"][0]


@pytest.mark.parametrize("change", ["content", "add", "remove", "top", "threshold", "weights"])
def test_reject_drift(photos: Path, capsys: pytest.CaptureFixture[str], change: str) -> None:
    status = _json(photos, capsys, *_PAUSE)
    args = _RUN.copy()
    if change == "content":
        path = photos / "blurry.jpg"
        path.write_bytes(b"x" * path.stat().st_size)
    elif change == "add":
        (photos / "new.png").write_bytes(b"new")
    elif change == "remove":
        (photos / "corrupted.jpg").unlink()
    elif change == "top":
        args[-1] = "2"
    elif change == "threshold":
        args.extend(["--threshold", "0"])
    else:
        args.extend(["--weights", '{"sharpness": 1, "exposure": 0}'])
    assert main([str(photos), *args]) == ExitCode.PARAM_ERROR
    assert _json(photos, capsys, "--task-status", "set1") == status


@pytest.mark.parametrize("task", ["", "..", "../bad", "a/b", "x:y", "A" * 65, "NUL", "com1"])
def test_reject_invalid_task(photos: Path, task: str) -> None:
    assert main([str(photos), "--task", task, "--no-vlm"]) == ExitCode.PARAM_ERROR
    assert not (photos / SCORE_TASK_DIR_NAME).exists()


def test_empty_missing_and_wrong_retry(photos: Path, tmp_path: Path) -> None:
    empty = tmp_path / "empty"
    empty.mkdir()
    assert main([str(empty), *_RUN]) == ExitCode.NO_IMAGES
    assert main([str(photos), "--task-status", "missing"]) == ExitCode.PARAM_ERROR
    assert not (photos / SCORE_TASK_DIR_NAME).exists()
    assert main([str(photos), *_RUN, "--task-retry-uncertain", "1"]) == ExitCode.PARAM_ERROR


def test_report_write_failure(
    photos: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    from flashgaze.core import score_task
    from flashgaze.core.pipeline import TaskScorer

    def fail_write(*args: object, **kwargs: object) -> None:
        raise OSError("disk full")

    with monkeypatch.context() as patch:
        patch.setattr(score_task, "atomic_write_text", fail_write)
        assert main([str(photos), *_RUN]) == ExitCode.EXPORT_ERROR
    status = _json(photos, capsys, "--task-status", "set1")
    assert (status["state"], status["completed"]) == ("failed", 3)

    def forbidden(*args: object) -> None:
        pytest.fail("重新发布报告不应重复执行评分或插件")

    monkeypatch.setattr(TaskScorer, "score", forbidden)
    monkeypatch.setattr(TaskScorer, "finalize", forbidden)
    assert _json(photos, capsys, *_RUN)["state"] == "completed"
    assert _json(photos, capsys, "--task-result", "set1")["summary"]["total"] == 3


def test_damaged_records_fail_closed(photos: Path, capsys: pytest.CaptureFixture[str]) -> None:
    _json(photos, capsys, *_PAUSE)
    db = photos / SCORE_TASK_DIR_NAME / "set1" / "task.sqlite3"
    connection = sqlite3.connect(db)
    try:
        with connection:
            connection.execute("DELETE FROM units")
    finally:
        connection.close()
    assert main([str(photos), *_RUN]) == ExitCode.EXPORT_ERROR
    assert main([str(photos), "--task-result", "set1"]) == ExitCode.EXPORT_ERROR


def test_deleted_checkpoint_is_not_a_new_task(
    photos: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    _json(photos, capsys, *_PAUSE)
    (photos / SCORE_TASK_DIR_NAME / "set1" / "task.sqlite3").unlink()
    assert main([str(photos), *_RUN]) == ExitCode.EXPORT_ERROR


def test_recover_hot_journal(photos: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """强制 SQLite 写回未提交的脏页再硬退出，首次查询应读到原有提交。"""
    paused = _json(photos, capsys, *_PAUSE)
    db = photos / SCORE_TASK_DIR_NAME / "set1" / "task.sqlite3"
    script = """
import sqlite3, sys, os
db = sqlite3.connect(sys.argv[1])
db.execute("PRAGMA cache_size=2")
db.execute("BEGIN IMMEDIATE")
db.execute("UPDATE task SET completed=999")
db.execute("UPDATE units SET data=zeroblob(1000000)")
os._exit(90)
"""
    child = subprocess.run([sys.executable, "-c", script, str(db)], timeout=30, check=False)
    assert child.returncode == 90
    assert Path(str(db) + "-journal").stat().st_size > 0
    assert _json(photos, capsys, "--task-status", "set1") == paused
    assert _json(photos, capsys, *_RUN)["state"] == "completed"


def test_resume_across_vlm_outage(
    photos: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    from flashgaze.core.vlm_client import VLM_CIRCUIT_OPEN, VLMClient

    shutil.copyfile(photos / "sharp.jpg", photos / "z.jpg")
    monkeypatch.setenv(ENV_VLM_BREAKER_THRESHOLD, "2")
    calls: list[str] = []

    def unavailable(client: VLMClient, payload: dict[str, Any]) -> None:
        calls.append(client.model)

    monkeypatch.setattr(VLMClient, "_post_with_retry", unavailable)
    args = ["--workers", "1", "--api-base", "http://127.0.0.1", "--api-key", "sample-secret"]
    run = [*args, "--task", "outage"]
    paused = _json(photos, capsys, *run, "--task-budget", "0.000001")
    assert paused["vlm_degraded"] == len(calls) == 1
    done = _json(photos, capsys, *run)
    assert (done["errors"], done["vlm_degraded"], len(calls)) == (1, 3, 2)
    root = photos / SCORE_TASK_DIR_NAME / "outage"
    assert all(b"sample-secret" not in p.read_bytes() for p in root.iterdir() if p.is_file())
    report = _json(photos, capsys, "--task-result", "outage")
    assert report == json.loads((root / "report.json").read_text(encoding="utf-8"))
    assert [s["file"] for s in report["images"] if s["vlm_error"] == VLM_CIRCUIT_OPEN] == ["z.jpg"]
    baseline = _json(photos, capsys, *args, "--json")
    for data in (report, baseline):
        data["summary"].pop("elapsed_ms")
    assert report == baseline and len(calls) == 4
    print("outage: resumed calls=2, baseline calls=2, circuit_open=z.jpg, report=equal")


def test_watchdog_stats_and_pause(
    photos: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    from flashgaze.core.pipeline import TaskScorer

    def score(self: TaskScorer, path: str) -> Any:
        failed = Path(path).name == "blurry.jpg"
        item = make_score(file=Path(path).name, path=path, error="timeout" if failed else None)
        return item, 2, {"timed_out": int(failed)}, None

    monkeypatch.setattr(TaskScorer, "score", score)
    status = _json(photos, capsys, *_RUN)
    assert (status["state"], status["completed"]) == ("paused", 1)
    _json(photos, capsys, *_RUN)
    summary = _json(photos, capsys, "--task-result", "set1")["summary"]
    assert summary["phase1_timeout"]["timed_out"] == 1
    assert summary["elapsed_ms"] == 6
