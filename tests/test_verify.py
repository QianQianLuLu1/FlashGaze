"""门禁必须验证实际执行的快照集合，不能只看 pytest 退出码。"""

from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

from tools import verify


def _case(name: str, result: str = "") -> str:
    return f'<testcase classname="tests.test_governance_baseline" name="{name}">{result}</testcase>'


@pytest.mark.parametrize("result", ["<skipped/>", "<error/>", "<failure/>"])
def test_snapshot_must_have_run_successfully(tmp_path: Path, result: str) -> None:
    xml = tmp_path / "junit.xml"
    xml.write_text(
        "<testsuite>" + _case("test_mcp_schema_snapshot", result) + "</testsuite>", encoding="utf-8"
    )
    with pytest.raises(ValueError, match="test_mcp_schema_snapshot"):
        verify.check_snapshots(xml, full=False)


def test_full_gate_rejects_skipped_xlsx_and_duplicate_cases(tmp_path: Path) -> None:
    xml = tmp_path / "junit.xml"
    names = [
        "test_cli_score_json_snapshot",
        "test_cli_score_csv_snapshot",
        "test_cli_score_xlsx_snapshot",
        "test_cli_cleanup_dry_run_snapshot",
        "test_mcp_responses_snapshot",
        "test_mcp_schema_snapshot",
        "test_webui_report_snapshot",
        "test_mcp_tool_states_snapshot",
    ]
    cases = [_case(name) for name in names]
    for xlsx in ("", cases[0], _case(names[2], "<skipped/>"), cases[2] * 2):
        doc = "".join([*cases[:2], xlsx, *cases[3:]])
        xml.write_text(f"<testsuite>{doc}</testsuite>", encoding="utf-8")
        with pytest.raises(ValueError):
            verify.check_snapshots(xml, full=True)
    xml.write_text("<testsuite>" + "".join(cases) + "</testsuite>", encoding="utf-8")
    assert verify.check_snapshots(xml, full=True) == 8
    with pytest.raises(ValueError):
        verify.check_snapshots(xml, full=False)


def test_fast_gate_requires_schema_even_when_other_tests_pass(tmp_path: Path) -> None:
    xml = tmp_path / "junit.xml"
    other = '<testcase classname="tests.other" name="test_mcp_schema_snapshot"/>'
    xml.write_text(f"<testsuite>{other}</testsuite>", encoding="utf-8")
    with pytest.raises(ValueError, match="test_mcp_schema_snapshot"):
        verify.check_snapshots(xml, full=False)
    schema = _case("test_mcp_schema_snapshot")
    xml.write_text(f"<testsuite>{other}{schema}</testsuite>", encoding="utf-8")
    assert verify.check_snapshots(xml, full=False) == 1


def test_previous_junit_cannot_replace_missing_output(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    xml = tmp_path / "junit.xml"
    xml.write_text(f"<testsuite>{_case('test_mcp_schema_snapshot')}</testsuite>", encoding="utf-8")
    monkeypatch.setattr(verify, "_run", lambda *args: None)
    assert verify.main(["--ci", "fast", "--junitxml", str(xml)]) != 0


@pytest.mark.parametrize("fail_at", [None, 1, 2])
def test_full_profile_requires_two_successes_without_retry(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, fail_at: int | None
) -> None:
    calls: list[list[str]] = []

    def run(command: list[str], **kwargs: object) -> None:
        assert kwargs["check"] is True
        calls.append(command)
        if len(calls) == fail_at:
            raise subprocess.CalledProcessError(3, command)
        report = next(arg for arg in command if arg.startswith("--junitxml="))
        cases = "".join(_case(name) for name in verify.SNAPSHOTS)
        Path(report.split("=", 1)[1]).write_text(
            f"<testsuite>{cases}</testsuite>", encoding="utf-8"
        )

    monkeypatch.setattr(subprocess, "run", run)
    rc = verify.main(["--ci", "full", "--junitxml", str(tmp_path / "junit.xml")])
    assert rc == (3 if fail_at else 0)
    assert len(calls) == (fail_at or 2)
    assert "--cov=flashgaze" in calls[0] and "tests/" in calls[0]
    if len(calls) == 2:
        assert "golden" in calls[1] and "--cov=flashgaze" not in calls[1]


def test_local_verification_checks_both_target_platforms(monkeypatch: pytest.MonkeyPatch) -> None:
    commands: list[tuple[str, ...]] = []
    monkeypatch.setattr(verify, "_run", lambda *args: commands.append(args))
    monkeypatch.setattr(verify, "_tests", lambda *args, **kw: None)
    assert verify.main([]) == 0
    assert ("tools.coverage_policy", "--check") in commands
    assert ("tools.sync_docs", "--check") in commands
    for args in [("mypy",), ("mypy", "--platform", "linux"), ("mypy", "--platform", "win32")]:
        assert commands.count(args) == 1
