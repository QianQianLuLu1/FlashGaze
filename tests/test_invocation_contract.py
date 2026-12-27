"""离线调用契约、配置和预检查的可观测行为。"""

from __future__ import annotations

import argparse
import json
import os
import re
import socket
import subprocess
import sys
from dataclasses import fields
from importlib import util
from pathlib import Path

import pytest

from flashgaze import __version__, defaults
from flashgaze.cli.contract import build_contract
from flashgaze.cli.parser import CLIParser
from flashgaze.core.preflight import check_environment
from flashgaze.models.schemas import MANIFEST_COLUMNS, ExitCode, ImageScore
from tests.factories import make_config_direct


def test_missing_key_has_machine_readable_recovery() -> None:
    result = check_environment(make_config_direct(no_vlm=False, api_key=None))
    assert result["status"] == "error"
    assert result["code"] == ExitCode.CONFIG_ERROR
    assert result["details"]["kind"] == "missing_api_key"
    assert result["details"]["retryable"] is False
    assert result["details"]["next_action"] == "configure_api_key_or_disable_vlm"

    result = check_environment(make_config_direct(no_vlm=False, api_key="secret-test"))
    assert result["code"] == 0
    assert "secret-test" not in json.dumps(result)
    assert "vlm_request" in result["details"]["deferred"]


def test_dependency_checks_follow_requested_operation(monkeypatch: pytest.MonkeyPatch) -> None:
    find = util.find_spec
    absent = {"face_recognition", "imagededup", "piexif", "openpyxl", "pillow_heif"}
    monkeypatch.setattr(util, "find_spec", lambda name: None if name in absent else find(name))
    cfg = make_config_direct(
        enable_portrait=True, dedup=True, exif=True, output_xlsx=True, enable_plugins=True
    )
    # 清理不消费配置文件里的 EXIF/XLSX 选项。
    result = check_environment(cfg, images=["photo.heic"])
    assert result["code"] == 0
    assert {"portrait", "dedup", "heic"} <= set(result["details"]["warnings"])
    assert "plugins" in result["details"]["deferred"]
    result = check_environment(cfg, cli_outputs=True)
    assert result["code"] == ExitCode.CONFIG_ERROR
    assert result["details"]["kind"] == "missing_dependency"
    assert result["details"]["checks"]["xlsx"] is False
    assert result["details"]["checks"]["exif"] is False
    assert check_environment(cfg, images=[])["code"] == ExitCode.NO_IMAGES


def test_static_endpoint_checks_never_resolve_or_echo_url(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(socket, "getaddrinfo", lambda *a: pytest.fail("DNS"))
    for url, code in [
        ("https://a:secret@example.invalid/v1?token=secret", ExitCode.SUCCESS),
        ("file:///secret", ExitCode.CONFIG_ERROR),
        ("https://example.invalid:secret", ExitCode.CONFIG_ERROR),
    ]:
        cfg = make_config_direct(no_vlm=False, api_key="key", api_base=url)
        report = check_environment(cfg)
        assert "secret" not in json.dumps(report)
        assert report["code"] == code
        if not code:
            assert "api_base" in report["details"]["warnings"]


def test_standalone_check_reports_base_and_optional_capabilities() -> None:
    report = check_environment()
    assert report["code"] == 0
    checks = report["details"]["checks"]
    assert checks["cv2"] and checks["numpy"] and checks["PIL"]
    assert {
        "mcp",
        "portrait",
        "dedup",
        "cv-enhanced",
        "exif",
        "heic",
        "xlsx",
        "gui",
        "vlm-multi",
    } <= checks.keys()


def test_preflight_does_not_load_optional_vlm_backend(tmp_path: Path) -> None:
    # 可选后端的导入本身可能拉取远程模型表。只探测可发现性。
    (tmp_path / "litellm.py").write_text("raise AssertionError('loaded backend')", encoding="utf-8")
    check = subprocess.run(
        [sys.executable, "-X", "utf8", "-m", "flashgaze", "--check"],
        env={**os.environ, "PYTHONPATH": str(tmp_path)},
        capture_output=True,
        check=True,
    )
    assert json.loads(check.stdout)["details"]["checks"]["vlm-multi"] is True


def test_report_and_exit_are_separate_contracts() -> None:
    contract = build_contract()
    cli = contract["cli"]
    assert not cli["report_code_is_process_exit_code"]
    assert cli["report_possible_on_nonzero_exit"] == {
        "score": [1, 5, 6, 7],
        "review": [1, 5, 6],
        "preferences": [1, 5, 6],
        "cleanup": [1, 5, 6],
        "restore": [1, 5, 6],
    }
    assert cli["partial_failure_priority"] == [ExitCode.EXPORT_ERROR, ExitCode.EXIF_ERROR]
    assert not contract["task"]["exit_zero_guarantees_completed"]
    assert contract["preflight"]["fields"] == contract["mcp"]["fields"]


def test_contract_tracks_parser_codes_image_and_documented_environment(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv(defaults.ENV_API_KEY, "secret-key")
    monkeypatch.setenv(defaults.ENV_MODEL, "private-model")
    monkeypatch.setenv(defaults.ENV_MCP_ALLOWED_ROOTS, "private-root")
    text = json.dumps(build_contract(), allow_nan=False)
    assert "secret-key" not in text and "private-model" not in text
    assert "private-root" not in text
    data = json.loads(text)
    for name in ("score_images", "export_selected_images"):
        assert data["mcp"]["tools"][name]["allowed_roots"] == defaults.ENV_MCP_ALLOWED_ROOTS
    assert data["version"] == __version__
    assert data["exit_codes"] == {e.name: int(e) for e in ExitCode}
    assert data["manifest_columns"] == list(MANIFEST_COLUMNS)
    assert set(data["image"]["properties"]) == {f.name for f in fields(ImageScore)}
    env = data["environment"]
    assert set(env) == {value for name, value in vars(defaults).items() if name.startswith("ENV_")}
    readme = (Path(__file__).parents[1] / "README.md").read_text(encoding="utf-8")
    sections = readme.split("| `FLASHGAZE_CONFIG_FILE` |")[1:]
    assert len(sections) == 2
    for part in sections:
        variables = re.findall(
            r"^\| `(FLASHGAZE_\w+)` \|", part.split("</details>")[0], re.MULTILINE
        )
        assert set(variables) == set(env) - {defaults.ENV_CONFIG_FILE}
    assert env[defaults.ENV_API_KEY]["sensitive"] is True
    assert env[defaults.ENV_TIMEOUT]["field"] == "timeout_sec"

    parser = CLIParser().parser
    actual = next(a for a in parser._actions if isinstance(a, argparse._SubParsersAction))
    commands = data["cli"]["commands"]
    assert set(commands) == set(actual.choices)
    for name, subcommand in actual.choices.items():
        properties = commands[name]["inputSchema"]["properties"]
        assert {a.dest: a.option_strings for a in subcommand._actions} == {
            key: spec["x-flags"] for key, spec in properties.items()
        }


def test_draft_schema_rejects_invalid_argv_combinations() -> None:
    validator = pytest.importorskip("jsonschema").Draft202012Validator
    commands = build_contract()["cli"]["commands"]
    for spec in commands.values():
        validator.check_schema(spec["inputSchema"])
    score = validator(commands["score"]["inputSchema"])
    assert score.is_valid({"help": True})
    weights = validator(score.schema["properties"]["weights"]["contentSchema"])
    assert weights.is_valid({"sharpness": 1, "exposure": 1})
    assert not weights.is_valid({"sharpness": 1})
    assert not weights.is_valid({"sharpness": 0, "exposure": 0})
    assert not weights.is_valid({"sharpness": -1, "exposure": 1})
    assert score.is_valid({"directory": ".", "task": "A", "workers": 1})
    assert score.is_valid({"directory": ".", "top": 1, "threshold": 70})
    invalid: list[dict[str, object]] = [
        {"top": 0},
        {"threshold": 101},
        {"scene": "bad"},
        {"unknown": True},
        {"task": "x", "workers": 2},
        {"task": "x", "export": True},
        {"task_status": "x", "top": 1},
        {"task_result": "x", "task": "x"},
        {"task_budget": 0},
        {"task_retry_uncertain": 1},
        {"task": "../"},
        {"api_key": "a", "api_key_file": "-"},
    ]
    for args in invalid:
        assert not score.is_valid({"directory": ".", **args}), args
    cleanup = validator(commands["cleanup"]["inputSchema"])
    assert cleanup.is_valid({"directory": ".", "apply": True})
    for bad in [{"dry_run": True, "apply": True}, {"no_recycle": True}, {"force": True}]:
        assert not cleanup.is_valid({"directory": ".", **bad})
    assert not validator(commands["restore"]["inputSchema"]).is_valid({})


def test_image_degradation_predicates_are_exclusive() -> None:
    validator = pytest.importorskip("jsonschema").Draft202012Validator
    states = build_contract()["degradation"]["image"]
    for spec in states.values():
        validator.check_schema(spec)
    base = {
        "error": None,
        "selected": False,
        "vlm_error": "",
        "vlm_applied": False,
        "vlm_adjustment": 0,
    }
    for state, changed in (
        ("image_error", {"error": "decode_failed"}),
        ("vlm_disabled", {}),
        ("vlm_failed", {"vlm_error": "circuit_open"}),
        ("vlm_applied", {"vlm_applied": True}),
    ):
        assert [
            name
            for name, schema in states.items()
            if validator(schema).is_valid({**base, **changed})
        ] == [state]


def test_numbered_review_contract_requires_compatible_actions() -> None:
    schema = pytest.importorskip("jsonschema").Draft202012Validator
    commands = build_contract()["cli"]["commands"]
    score = schema(commands["score"]["inputSchema"])
    review = schema(commands["review"]["inputSchema"])
    base = {"directory": "photos", "review_id": "trip"}
    assert score.is_valid({**base, "smart_select": True})
    for option in ("move", "exif", "task"):
        assert not score.is_valid({**base, option: "t" if option == "task" else True})
    assert review.is_valid(base)
    assert not review.is_valid({**base, "photo_id": 1})
    for action in ("swap", "reset", "keep", "exclude", "undo", "learn", "export"):
        assert not review.is_valid({**base, "action": action})
    swap = dict(**base, action="swap", photo_id=2, replace_with=8, revision=1)
    assert review.is_valid(swap)
    for field in ("photo_id", "replace_with", "revision"):
        assert not review.is_valid({**swap, field: 0})
    assert not review.is_valid({**swap, "dest_dir": "out"})
    assert review.is_valid({**base, "action": "export", "dest_dir": "out", "revision": 2})
