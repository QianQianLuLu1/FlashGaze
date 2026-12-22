"""命令行预检与真实命令共用同一组准入条件，预检不执行评分或写操作。"""

from __future__ import annotations

import io
import json
import logging
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest

from flashgaze.cli.contract import build_contract
from flashgaze.cli.entry import main
from flashgaze.defaults import DEFAULT_EXPORT_DIR, ENV_API_KEY, ENV_CONFIG_FILE, SCORE_TASK_DIR_NAME
from flashgaze.models.schemas import ExitCode
from tests import REPO_ROOT
from tests.factories import write_json


@pytest.fixture(autouse=True)
def _isolate_config(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv(ENV_API_KEY, raising=False)
    monkeypatch.delenv(ENV_CONFIG_FILE, raising=False)


def _check(
    capsys: pytest.CaptureFixture[str], argv: list[str], expected: ExitCode = ExitCode.SUCCESS
) -> dict[str, Any]:
    assert main(["--check", *argv]) == expected
    result: dict[str, Any] = json.loads(capsys.readouterr().out)
    assert result["code"] == expected
    assert result["status"] == ("success" if expected == ExitCode.SUCCESS else "error")
    return result


@pytest.mark.parametrize(
    "argv",
    [
        ["score"],
        ["score", ".", "--threshold", "101"],
        ["score", ".", "--top", "0"],
        ["score", ".", "--top", "no"],
        ["score", ".", "--weights", "{}"],
        ["score", ".", "--task", "../escape"],
        ["score", ".", "--task", "photos", "--workers", "2"],
        ["score", ".", "--task-status", "photos", "--no-vlm"],
        ["score", ".", "--task-result", "missing"],
        ["score", ".", "--move"],
        ["score", ".", "--export-dir", "photos"],
        ["score", ".", "--exif", "--no-exif-backup"],
        [".", "--json", "--output", "../outside.json"],
        ["cleanup", ".", "--no-vlm", "--force"],
        ["cleanup", ".", "--no-vlm", "--no-recycle"],
        ["cleanup", ".", "--output", "out.json"],
        ["cleanup", ".", "--json", "--output", "../outside.json"],
        ["cleanup", ".", "--apply", "--dry-run"],
        ["restore", "missing.jsonl"],
    ],
)
def test_preflight_rejects_invalid_arguments(
    argv: list[str],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.chdir(tmp_path)
    _check(capsys, argv, ExitCode.PARAM_ERROR)
    assert not list(tmp_path.iterdir())


def test_preflight_respects_effective_config(
    photo_dir: str, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    config = Path(photo_dir) / "settings.json"
    config.write_text('{"output_path":"file.json", "no_vlm":true}', encoding="utf-8")
    monkeypatch.setenv(ENV_CONFIG_FILE, str(config))
    _check(capsys, [photo_dir], ExitCode.PARAM_ERROR)
    _check(capsys, [photo_dir, "--task", "job"], ExitCode.PARAM_ERROR)
    _check(capsys, [photo_dir, "--json"])
    _check(capsys, ["cleanup", photo_dir])
    assert not (Path(photo_dir) / "file.json").exists()


@pytest.mark.parametrize("use_env", [False, True])
@pytest.mark.parametrize("directory", ["dest", DEFAULT_EXPORT_DIR])
@pytest.mark.parametrize("task", [False, True])
def test_explicit_export_directory_requires_switch_before_scan(
    photo_dir: str,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    use_env: bool,
    directory: str,
    task: bool,
) -> None:
    config = Path(photo_dir) / "settings.json"
    write_json(config, {"export_dir": directory})
    args = [photo_dir, "--no-vlm"]
    if use_env:
        monkeypatch.setenv(ENV_CONFIG_FILE, str(config))
    else:
        args.extend(["--config-file", str(config)])
    if task:
        args.extend(["--task", "job"])
    monkeypatch.setattr("flashgaze.cli.entry.prepare", lambda *_: pytest.fail("不应扫描目录"))
    result = _check(capsys, args, ExitCode.PARAM_ERROR)
    if not task:
        assert "--export-dir" in result["message"]
    assert main(args) == ExitCode.PARAM_ERROR
    assert not (Path(photo_dir) / SCORE_TASK_DIR_NAME).exists()


def test_export_switch_effective_across_sources(
    photo_dir: str,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    workspace = Path(photo_dir)
    env_config = workspace / "env.json"
    cli_config = workspace / "cli.json"
    write_json(env_config, {"export_dir": "env-picks", "no_vlm": True, "workers": 1})
    write_json(cli_config, {"export": True, "export_dir": "file-picks"})
    monkeypatch.setenv(ENV_CONFIG_FILE, str(env_config))
    _check(capsys, ["cleanup", photo_dir])
    for flags, dest in [
        (["--export"], "env-picks"),
        (["--config-file", str(cli_config)], "file-picks"),
        (["--config-file", str(cli_config), "--export-dir", "cli-picks"], "cli-picks"),
    ]:
        args = [photo_dir, "--top", "1", *flags]
        _check(capsys, args)
        assert not (workspace / dest).exists()
        assert main(args) == ExitCode.SUCCESS
        assert len(list((workspace / dest).iterdir())) == 1


def test_preflight_no_work(
    photo_dir: str, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    def forbidden(*args: object, **kwargs: object) -> None:
        pytest.fail("预检不应调用评分、网络、写入或清理")

    for target in (
        "flashgaze.cli.entry._cleanup_output_tmp",
        "flashgaze.cli.entry.make_scorer",
        "flashgaze.cli.entry.run_cleanup",
        "flashgaze.core.score_task.run_task",
        "socket.getaddrinfo",
    ):
        monkeypatch.setattr(target, forbidden)
    workspace = Path(photo_dir)
    before = sorted(workspace.rglob("*"))
    _check(capsys, [photo_dir, "--api-key", "dummy", "--export", "--move"])
    _check(capsys, [photo_dir, "--no-vlm", "--task", "preflight"])
    assert not (workspace / SCORE_TASK_DIR_NAME).exists()
    _check(
        capsys,
        [photo_dir, "--no-vlm", "--task", "new", "--task-retry-uncertain", "1"],
        ExitCode.PARAM_ERROR,
    )
    result = _check(
        capsys,
        ["cleanup", photo_dir, "--no-vlm", "--apply", "--force", "--confirm-fingerprint", "old"],
    )
    assert "fingerprint" in result["details"]["deferred"]
    assert sorted(workspace.rglob("*")) == before


def test_preflight_stdin_and_secrets(
    photo_dir: str, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    key = "secret-should-never-be-printed"
    stdin = io.StringIO(key)
    monkeypatch.setattr(sys, "stdin", stdin)
    for args in ([photo_dir], ["cleanup", photo_dir]):
        result = _check(capsys, [*args, "--api-key-file", "-"])
        assert "api_key_stdin" in result["details"]["deferred"]
        assert stdin.tell() == 0
    assert key not in json.dumps(_check(capsys, [photo_dir, "--api-key", key]))
    for flags in (["--api-key", key, "--api-key-file", "-"], ["--top", key]):
        assert main(["--check", photo_dir, *flags]) == ExitCode.PARAM_ERROR
        output = capsys.readouterr()
        assert json.loads(output.out)["code"] == ExitCode.PARAM_ERROR
        assert key not in output.out + output.err


def test_preflight_sanitizes_bound_log_handler(
    photo_dir: str, capsys: pytest.CaptureFixture[str], caplog: pytest.LogCaptureFixture
) -> None:
    # get_logger 已在导入时绑定 stderr，redirect_stderr 无法拦截该 handler。
    marker = "sensitive-argument"
    with caplog.at_level(logging.WARNING, logger="flashgaze"):
        _check(capsys, [photo_dir, "--api-key-file", marker], ExitCode.PARAM_ERROR)
        result = _check(capsys, [photo_dir, "--config-file", marker, "--no-vlm"])
        assert marker not in caplog.text and marker not in json.dumps(result)
        assert "configuration" in result["details"]["warnings"]
        # 异常和正常返回都不能把静默过滤器留给后续真实调用。
        assert main([photo_dir]) == ExitCode.CONFIG_ERROR
        assert "API Key" in caplog.text


@pytest.mark.parametrize("command", ["score", "cleanup"])
def test_preflight_and_run_missing_key(
    command: str, photo_dir: str, capsys: pytest.CaptureFixture[str]
) -> None:
    args = [command, photo_dir, "--json"]
    check = _check(capsys, args, ExitCode.CONFIG_ERROR)
    assert main(args) == ExitCode.CONFIG_ERROR
    actual = json.loads(capsys.readouterr().out)
    for report in (check, actual):
        assert report["code"] == ExitCode.CONFIG_ERROR
        assert report["details"]["retryable"] is False
        assert report["details"]["next_action"]
    assert actual["details"]["next_action"] == check["details"]["next_action"]
    assert main(args[:-1]) == ExitCode.CONFIG_ERROR
    assert not capsys.readouterr().out


def test_preflight_help_and_empty_dir(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    for argv in ([], ["--help"], ["cleanup", "--version"], ["restore", "--help"]):
        _check(capsys, argv)
    assert main(["--contract", "--json"]) == ExitCode.PARAM_ERROR
    assert json.loads(capsys.readouterr().out)["code"] == ExitCode.PARAM_ERROR
    _check(capsys, [str(tmp_path)], ExitCode.NO_IMAGES)
    _check(capsys, ["cleanup", str(tmp_path)], ExitCode.CONFIG_ERROR)


def test_existing_task_preflight_never_opens_database(
    photo_dir: str, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    args = [photo_dir, "--task", "job", "--no-vlm"]
    assert main(args) == ExitCode.SUCCESS
    assert json.loads(capsys.readouterr().out)["state"] == "completed"

    def forbidden(*args: object, **kwargs: object) -> None:
        pytest.fail("静态预检不打开任务数据库，不扫描已有任务的目录")

    monkeypatch.setattr("sqlite3.connect", forbidden)
    monkeypatch.setattr("flashgaze.cli.entry.prepare", forbidden)
    result = _check(capsys, args)
    assert "task_state" in result["details"]["deferred"]
    monkeypatch.setattr("flashgaze.cli.parser.build_config_with_sources", forbidden)
    for query in ("--task-status", "--task-result"):
        result = _check(capsys, [photo_dir, query, "job"])
        assert "task_state" in result["details"]["deferred"]


def test_restore_preflight_and_json(photo_dir: str, capsys: pytest.CaptureFixture[str]) -> None:
    contract = build_contract()
    fields = contract["cli"]["report_fields"]
    assert main([photo_dir, "--no-vlm", "--workers", "1", "--json"]) == ExitCode.SUCCESS
    scored = json.loads(capsys.readouterr().out)
    assert set(scored) == set(fields["score"])
    for image in scored["images"]:
        assert set(image) == set(contract["image"]["properties"])
    assert (
        main(
            ["cleanup", photo_dir, "--apply", "--no-vlm", "--top", "1", "--json", "--workers", "1"]
        )
        == ExitCode.SUCCESS
    )
    cleanup = json.loads(capsys.readouterr().out)
    assert set(cleanup) == set(fields["cleanup"])
    summary = cleanup["summary"]
    assert summary["deleted"] > 0
    args = ["restore", summary["delete_manifest"], "--json"]
    _check(capsys, args)
    assert main([*args, "--dry-run"]) == ExitCode.SUCCESS
    preview = json.loads(capsys.readouterr().out)
    assert set(preview) == set(fields["restore"])
    assert preview["summary"]["pending"] == summary["deleted"]
    assert main(args) == ExitCode.SUCCESS
    result = json.loads(capsys.readouterr().out)
    assert result["restored"] == preview["restored"]
    assert result["summary"]["restored"] == summary["deleted"]
    _check(capsys, args, ExitCode.EXPORT_ERROR)
    assert main(args) == ExitCode.EXPORT_ERROR
    assert json.loads(capsys.readouterr().out)["failed"][0]["kind"] == "target_exists"


def test_invalid_manifest_preflight_and_json(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    manifest = tmp_path / "manifest.jsonl"
    args = ["restore", str(manifest), "--json"]
    assert main(args) == ExitCode.PARAM_ERROR
    assert json.loads(capsys.readouterr().out)["code"] == ExitCode.PARAM_ERROR
    manifest.write_bytes(b"\xff")
    _check(capsys, args, ExitCode.EXPORT_ERROR)
    assert main(args) == ExitCode.EXPORT_ERROR
    assert json.loads(capsys.readouterr().out)["details"]["kind"] == "restore_failure"


def test_no_site_packages_still_diagnosable() -> None:
    for argv in (["--contract"], ["--check"], ["--check", "score", "."], [".", "--json"]):
        proc = subprocess.run(
            [sys.executable, "-E", "-X", "utf8", "-S", "-m", "flashgaze", *argv],
            cwd=REPO_ROOT,
            capture_output=True,
            encoding="utf-8",
            check=False,
        )
        result = json.loads(proc.stdout)
        if argv == ["--contract"]:
            assert proc.returncode == 0 and result
        else:
            assert proc.returncode == result["code"] == ExitCode.CONFIG_ERROR
            assert result["details"]["kind"] == "missing_dependency"
