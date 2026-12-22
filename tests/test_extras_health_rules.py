"""tools/extras_health.py 的判定契约（该脚本此前零单测，R1-R5 全靠读代码）。

用例统一**子进程真实调用** `python tools/extras_health.py …`，与
`.github/workflows/extras-health.yml` 的 Evaluate health 步骤逐字同构：断言既看
`health_out/decision.json`，也看**退出码**——critical=2 是这个脚本对外的第二份契约，
而 CI run 40134963461 正是被「步骤把非零一律当崩溃」打红的（critical 分支的写锁 /
建 Issue 四处步骤因此一次也没执行过）。

输入数字取自 CI run 40107357212 的真实产物 coverage.xml（ubuntu extras 腿，逐模块
line 覆盖/总数）：mcp_server 207/236、webui/app 217/253、xlsx_exporter 46/46、
deduplicator 72/86、portrait_engine 20/42。用真实数据是为了让「portrait 47.62% 落在
判定集外 → 不再判死」这条口径变更有据可查，而不是拿编造的数字自证。
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any
from xml.etree import ElementTree as ET

import pytest

from tests import REPO_ROOT
from tests.factories import write_json

SCRIPT = REPO_ROOT / "tools" / "extras_health.py"

# CI 实测的（覆盖行数, 总行数），键为 coverage.xml 里相对包根的 filename。
CI_REAL: dict[str, tuple[int, int]] = {
    "mcp_server.py": (207, 236),
    "webui/app.py": (217, 253),
    "core/xlsx_exporter.py": (46, 46),
    "core/deduplicator.py": (72, 86),
    "core/portrait_engine.py": (20, 42),
}


# 快照/历史里的键是模块点号名（extras_health 的 MODULES），与 coverage.xml 的 filename 是
# 两套标识；混用会让用例对着永远不存在的键自证（本文件第一版就踩过一次）。
MODULE_NAMES = (
    "flashgaze.mcp_server",
    "flashgaze.webui.app",
    "flashgaze.core.xlsx_exporter",
    "flashgaze.core.deduplicator",
    "flashgaze.core.portrait_engine",
)


def _write_coverage(
    tmp_path: Path, stats: dict[str, tuple[int, int]], name: str = "coverage.xml"
) -> Path:
    """按（覆盖行数, 总行数）造最小 cobertura 文档；extras_health 只读 class/filename/line。"""
    coverage = ET.Element("coverage", {"version": "7.16.2"})
    packages = ET.SubElement(coverage, "packages")
    package = ET.SubElement(packages, "package", {"name": "."})
    classes = ET.SubElement(package, "classes")
    for filename, (covered, total) in stats.items():
        cls = ET.SubElement(
            classes,
            "class",
            {"filename": filename, "line-rate": f"{covered / total:.4f}"},
        )
        lines = ET.SubElement(cls, "lines")
        for i in range(total):
            ET.SubElement(
                lines, "line", {"number": str(i + 1), "hits": "1" if i < covered else "0"}
            )
    path = tmp_path / name
    ET.ElementTree(coverage).write(path, encoding="utf-8", xml_declaration=True)
    return path


def _invoke(
    tmp_path: Path,
    coverage: Path,
    *options: str,
) -> subprocess.CompletedProcess[str]:
    out_dir = tmp_path / "health_out"
    cmd = [sys.executable, str(SCRIPT), "--coverage", str(coverage), "--out-dir", str(out_dir)]
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    return subprocess.run(
        [*cmd, *options],
        cwd=REPO_ROOT,
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
        timeout=120,
    )


def _run(
    tmp_path: Path, coverage: Path, *options: str
) -> tuple[subprocess.CompletedProcess[str], dict[str, Any], dict[str, Any]]:
    proc = _invoke(tmp_path, coverage, *options)
    assert proc.returncode in (0, 2), proc.stderr
    out_dir = tmp_path / "health_out"
    assert (out_dir / "decision.json").exists(), proc.stderr
    decision: dict[str, Any] = json.loads((out_dir / "decision.json").read_text(encoding="utf-8"))
    snapshot: dict[str, Any] = json.loads((out_dir / "snapshot.json").read_text(encoding="utf-8"))
    assert proc.returncode == (2 if decision["decision"] == "critical" else 0), proc.stderr
    return proc, decision, snapshot


def _stats_with(filename: str, covered: int, total: int) -> dict[str, tuple[int, int]]:
    stats = dict(CI_REAL)
    stats[filename] = (covered, total)
    return stats


def test_ci_real_numbers_no_longer_bail_out_critical(tmp_path: Path) -> None:
    """主用例（口径变更的正例）：CI 真实数字下判定为 ok 且不加锁。

    修复前失效证据：CI run 40134963461 用同一份 coverage.xml 判出 decision=critical、
    actions.write_lock=true、退出码 2（criticals 里唯一一条 R4 是 portrait_engine 47.62%）。
    """
    proc, decision, snapshot = _run(tmp_path, _write_coverage(tmp_path, CI_REAL))

    assert decision["decision"] == "ok", decision
    assert decision["assignees"] == []
    assert decision["criticals"] == [] and decision["warnings"] == [], decision
    assert decision["actions"]["write_lock"] is False, "判定 ok 却仍要写锁：会把锁真的推进 main"
    assert decision["actions"]["create_issue"] is False, decision
    assert proc.returncode == 0, f"ok 必须是 0 退出：rc={proc.returncode} stderr={proc.stderr!r}"
    # 观测性不得丢失：dedup / portrait 仍进快照与 Issue 表格，只是不参与判定。
    assert snapshot["modules"]["flashgaze.core.portrait_engine"] == 47.62
    assert "观测项" in decision["issue_text"], "Issue 表格须标明只观测的模块，免被读成没数据"


def test_judged_module_below_crit_line_is_critical(tmp_path: Path) -> None:
    """反例护栏（守卫非恒真）：同一条 45% 落在判定集内必须判死。

    把 mcp_server 压到 18/40 = 45%（低于 R4 的 50）→ decision=critical、退出码 **2**、
    write_lock=true。与主用例互为反向：限定判定集不等于「一律放行」。
    """
    coverage = _write_coverage(tmp_path, _stats_with("mcp_server.py", 18, 40))
    proc, decision, _ = _run(tmp_path, coverage)

    assert decision["decision"] == "critical", decision
    assert decision["assignees"] == ["QianQianLuLu1"]
    assert [c["module"] for c in decision["criticals"]] == ["flashgaze.mcp_server"], decision
    assert decision["actions"]["write_lock"] is True, decision
    assert proc.returncode == 2, f"critical 的对外契约是退出码 2：实际 {proc.returncode}"


def test_same_low_value_outside_judged_set_stays_ok(tmp_path: Path) -> None:
    """判定集外的模块即便低于 50% 也只观测（把上面那条的数值原样搬到 portrait_engine 上）。"""
    stats = dict(CI_REAL)
    stats["core/portrait_engine.py"] = (18, 40)  # 45%，与上面的 critical 用例同数值
    proc, decision, snapshot = _run(tmp_path, _write_coverage(tmp_path, stats))

    assert decision["decision"] == "ok", decision
    assert proc.returncode == 0, decision
    assert snapshot["modules"]["flashgaze.core.portrait_engine"] == 45.0


def test_judged_module_between_50_and_60_warns_without_lock(tmp_path: Path) -> None:
    """边界：判定集内 55% → R1 warning（建 Issue）但不写锁、退出码 0。

    钉住「限定判定集」没有顺带改掉 R1/R4 的两级语义：warning 与 critical 仍分得开。
    """
    coverage = _write_coverage(tmp_path, _stats_with("webui/app.py", 22, 40))
    proc, decision, _ = _run(tmp_path, coverage)

    assert decision["decision"] == "warning", decision
    assert {w["rule"] for w in decision["warnings"]} == {"R1"}, decision
    assert decision["actions"]["create_issue"] is True, decision
    assert decision["actions"]["write_lock"] is False, "warning 不得加锁（R4 才加）"
    assert proc.returncode == 0, decision


def _night(
    tmp_path: Path,
    *,
    stats: dict[str, tuple[int, int]] | None = None,
    failure: str = "",
    junit: str | None = None,
    outcome: str | None = None,
) -> dict[str, Any]:
    """把上轮真实 history.json 原样传给下一轮，包括无效采样。"""
    history = tmp_path / "health_out/history.json"
    if not history.exists():
        history.parent.mkdir(exist_ok=True)
        history.write_text("[]", encoding="utf-8")
    before = json.loads(history.read_text(encoding="utf-8"))
    run_id = str(len(before) + 1)
    if junit is None:
        child = "<failure/>" if failure else ""
        junit = (
            f'<testsuites><testsuite tests="1" failures="{int(bool(failure))}">'
            f'<testcase classname="tests.mod" name="{failure or "sample"}">{child}</testcase>'
            "</testsuite></testsuites>"
        )
    report = tmp_path / f"{run_id}.xml"
    if junit:
        report.write_text(junit, encoding="utf-8")
    _, decision, snapshot = _run(
        tmp_path,
        _write_coverage(tmp_path, CI_REAL if stats is None else stats),
        "--history",
        str(history),
        "--run-id",
        run_id,
        "--junit",
        str(report),
        "--pytest-outcome",
        outcome or ("failure" if failure else "success"),
    )
    assert json.loads(history.read_text(encoding="utf-8")) == [*before, snapshot]
    assert decision["run_id"] == snapshot["run_id"] == run_id
    assert decision["decision"] == snapshot["decision"]
    assert decision["valid"] == snapshot["valid"]
    return decision


def test_history_drop_triggers_r2_inside_judged_set_only(tmp_path: Path) -> None:
    """三次夜间采样含本次。两个模块同步每次下降恰好 5pp，只触发判定集内模块。"""
    results = []
    for pct in (85, 80, 75, 70, 65):
        stats = _stats_with("mcp_server.py", pct, 100)
        stats["core/portrait_engine.py"] = (pct, 100)
        results.append(_night(tmp_path, stats=stats))
    assert not results[1]["warnings"]
    assert [d["decision"] for d in results[2:]] == ["warning", "warning", "critical"]
    assert [(w["rule"], w["module"]) for w in results[2]["warnings"]] == [
        ("R2", "flashgaze.mcp_server")
    ]
    assert results[2]["warnings"][0]["seq"] == [85, 80, 75]
    assert results[-1]["actions"]["write_lock"]
    assert not _night(tmp_path)["warnings"]  # 覆盖率回升就解除连续下降告警


def test_persistent_failure_escalates_and_two_clean_runs_recover(tmp_path: Path) -> None:
    results = [_night(tmp_path, failure="one") for _ in range(5)]
    assert [r["decision"] for r in results] == ["ok", "ok", "warning", "warning", "critical"]
    assert results[2]["assignees"] == ["QianQianLuLu1"]
    assert results[2]["warnings"][0]["rule"] == "R3"
    assert results[2]["warnings"][0]["nodeid"] == "tests.mod::one"
    assert results[4]["criticals"][0]["rule"] == "R4"
    assert results[4]["actions"]["write_lock"]
    assert not _night(tmp_path)["actions"]["clear_lock"]
    # 观测项 portrait 仍为 47.62%，不能阻止 R5。
    recovered = _night(tmp_path)
    assert recovered["decision"] == "recovered"
    assert recovered["assignees"] == []
    assert recovered["actions"]["clear_lock"] and recovered["actions"]["close_issue"]


def test_r2_critical_above_recovery_floor_is_not_a_clean_sample(tmp_path: Path) -> None:
    for pct in (100, 95, 90, 85, 80):
        decision = _night(tmp_path, stats=_stats_with("mcp_server.py", pct, 100))
    assert decision["decision"] == "critical"
    assert not _night(tmp_path)["actions"]["clear_lock"]
    assert _night(tmp_path)["actions"]["clear_lock"]


def test_alerts_cannot_accumulate_across_targets_or_rules(tmp_path: Path) -> None:
    """连续的 R1、已消失的 R2 和另一用例的 R3 均不能帮新 R3 升级。"""
    for pct, failure in zip((85, 80, 75, 75, 75, 75), ("one",) * 3 + ("two",) * 3, strict=True):
        stats = _stats_with("mcp_server.py", pct, 100)
        stats["webui/app.py"] = (55, 100)
        decision = _night(tmp_path, stats=stats, failure=failure)
        assert decision["decision"] == "warning"
        assert not decision["actions"]["write_lock"]
    assert [w["rule"] for w in decision["warnings"]] == ["R1", "R3"]
    assert decision["warnings"][-1]["nodeid"] == "tests.mod::two"


def test_invalid_sample_breaks_failure_streak(tmp_path: Path) -> None:
    for _ in range(2):
        _night(tmp_path, failure="one")
    invalid = _night(tmp_path, stats={}, failure="one")
    assert not invalid["valid"]
    assert not _night(tmp_path, failure="one")["warnings"]


@pytest.mark.parametrize(
    ("junit", "outcome", "missing_module"),
    [
        ("", "success", False),
        ("<broken", "success", False),
        ("<testsuite tests='0'/>", "success", False),
        ("<testsuite><testcase name='a'><skipped/></testcase></testsuite>", "success", False),
        ("<testsuite failures='1'><testcase name='a'/></testsuite>", "success", False),
        (None, "failure", False),
        (None, "success", True),
    ],
)
def test_unknown_data_never_clears_lock(
    tmp_path: Path, junit: str | None, outcome: str, missing_module: bool
) -> None:
    _night(tmp_path)
    stats = dict(CI_REAL)
    if missing_module:
        del stats["webui/app.py"]
    invalid = _night(tmp_path, stats=stats, junit=junit, outcome=outcome)
    assert not invalid["valid"]
    assert not invalid["actions"]["clear_lock"]
    assert not _night(tmp_path)["actions"]["clear_lock"]


def test_legacy_history_alone_is_not_proof_of_recovery(tmp_path: Path) -> None:
    history = tmp_path / "health_out/history.json"
    history.parent.mkdir()
    legacy = {"modules": dict.fromkeys(MODULE_NAMES, 90), "failures": []}
    write_json(history, [legacy] * 2)
    assert not _night(tmp_path)["actions"]["clear_lock"]
    assert _night(tmp_path)["actions"]["clear_lock"]


@pytest.mark.parametrize(
    "text",
    [None, "{", "{}", "[null]", "[{}]", '[{"modules":{"flashgaze.mcp_server":101},"failures":[]}]'],
)
def test_bad_history_does_not_restart_or_overwrite(tmp_path: Path, text: str | None) -> None:
    history = tmp_path / "health_out/history.json"
    history.parent.mkdir()
    if text is not None:
        history.write_text(text, encoding="utf-8")
    proc = _invoke(tmp_path, _write_coverage(tmp_path, CI_REAL), "--history", str(history))
    assert proc.returncode == 1 and "history" in proc.stderr
    assert (history.read_text(encoding="utf-8") if history.exists() else None) == text
    assert not (history.parent / "decision.json").exists()


def test_replayed_run_is_rejected_without_second_sample(tmp_path: Path) -> None:
    _night(tmp_path)
    history = tmp_path / "health_out/history.json"
    before = history.read_bytes()
    proc = _invoke(
        tmp_path, _write_coverage(tmp_path, CI_REAL), "--history", str(history), "--run-id", "1"
    )
    assert proc.returncode == 1 and "run_id" in proc.stderr
    assert history.read_bytes() == before


def test_older_run_id_cannot_be_appended(tmp_path: Path) -> None:
    _night(tmp_path)
    history = tmp_path / "health_out/history.json"
    snapshots = json.loads(history.read_text(encoding="utf-8"))
    snapshots[0]["run_id"] = "10"
    write_json(history, snapshots)
    before = history.read_bytes()
    proc = _invoke(
        tmp_path, _write_coverage(tmp_path, CI_REAL), "--history", str(history), "--run-id", "9"
    )
    assert proc.returncode == 1 and "run_id" in proc.stderr
    assert history.read_bytes() == before


def test_corrupted_streak_cannot_trigger_a_lock(tmp_path: Path) -> None:
    for _ in range(3):
        _night(tmp_path, failure="one")
    history = tmp_path / "health_out/history.json"
    snapshots = json.loads(history.read_text(encoding="utf-8"))
    snapshots[-1]["active_alerts"][0]["streak"] = 3
    write_json(history, snapshots)
    before = history.read_bytes()
    result = _invoke(tmp_path, _write_coverage(tmp_path, CI_REAL), "--history", str(history))
    assert result.returncode == 1 and "history" in result.stderr
    assert before == history.read_bytes()


def test_junit_error_counts_and_nested_totals_must_match(tmp_path: Path) -> None:
    result = _night(
        tmp_path,
        junit='<testsuites errors="1"><testsuite><testcase name="a"/></testsuite></testsuites>',
    )
    assert not result["valid"]
    failed = _night(
        tmp_path,
        junit='<testsuite errors="1"><testcase classname="tests.x" name="a"><error/></testcase></testsuite>',
        outcome="failure",
    )
    assert failed["valid"]


def test_missing_or_damaged_coverage_degrades_without_red(tmp_path: Path) -> None:
    """边界（不加第二条红源）：coverage.xml 缺失或损坏 → 无数据 → ok + 退出码 0。

    这是既有 LOW-6 优雅降级的回归位：extras 腿挂掉时，夜间治理线不能反过来再判红一次。
    """
    proc, decision, _ = _run(tmp_path, tmp_path / "not_written.xml")
    assert decision["decision"] == "ok", decision
    assert proc.returncode == 0, decision

    broken = tmp_path / "broken.xml"
    broken.write_text("<coverage><truncated", encoding="utf-8")
    proc2, decision2, _ = _run(tmp_path, broken)
    assert decision2["decision"] == "ok", decision2
    assert proc2.returncode == 0, proc2.stderr
    assert "[extras_health]" in proc2.stderr and "coverage.xml" in proc2.stderr, proc2.stderr

    broken.write_text(
        '<coverage><class filename="mcp_server.py"><lines><line/></lines></class></coverage>',
        encoding="utf-8",
    )
    _, decision3, _ = _run(tmp_path, broken)
    assert not decision3["valid"] and not decision3["actions"]["clear_lock"]


def test_owner_overrides_apply_to_affected_modules_only(tmp_path: Path) -> None:
    config = tmp_path / "config.json"
    owners = {
        "flashgaze.mcp_server": "Mcp-Team",
        "flashgaze.webui.app": "mcp-team",
        "flashgaze.core.deduplicator": "unused",
    }
    write_json(config, {"module_owners": owners})
    stats = _stats_with("mcp_server.py", 4, 10)
    stats["webui/app.py"] = (5, 10)
    _, decision, snapshot = _run(
        tmp_path, _write_coverage(tmp_path, stats), "--config", str(config)
    )
    assert decision["assignees"] == ["Mcp-Team"]
    assert "assignees" not in snapshot
    stats["core/xlsx_exporter.py"] = (5, 10)
    _, decision, _ = _run(tmp_path, _write_coverage(tmp_path, stats), "--config", str(config))
    assert decision["assignees"] == ["Mcp-Team", "QianQianLuLu1"]


@pytest.mark.parametrize("bad", ["team/name", "", 7, None])
def test_bad_owner_uses_default_and_preserves_critical(tmp_path: Path, bad: object) -> None:
    config = tmp_path / "owners.json"
    write_json(config, {"module_owners": {"flashgaze.mcp_server": bad}})
    coverage = _write_coverage(tmp_path, _stats_with("mcp_server.py", 4, 10))
    proc, decision, _ = _run(tmp_path, coverage, "--config", str(config))
    assert proc.returncode == 2 and "module_owners" in proc.stderr
    assert decision["assignees"] == ["QianQianLuLu1"]


@pytest.mark.parametrize("config_data", [None, "invalid", [], {"crit_line": "50"}, {"n_drop": 1}])
def test_malformed_health_config_keeps_default_alert(tmp_path: Path, config_data: object) -> None:
    config = tmp_path / "health.json"
    write_json(config, config_data)
    coverage = _write_coverage(tmp_path, _stats_with("mcp_server.py", 4, 10))
    proc, decision, _ = _run(tmp_path, coverage, "--config", str(config))
    assert proc.returncode == 2 and "--config" in proc.stderr
    assert decision["assignees"] == ["QianQianLuLu1"]
    assert decision["actions"]["write_lock"] is True


def test_health_owner_and_threshold_overrides_work_together(tmp_path: Path) -> None:
    config = tmp_path / "health.json"
    write_json(config, {"module_owners": {"flashgaze.mcp_server": "Mcp-Team"}, "crit_line": 55})
    coverage = _write_coverage(tmp_path, _stats_with("mcp_server.py", 52, 100))
    proc, decision, _ = _run(tmp_path, coverage, "--config", str(config))
    assert proc.returncode == 2 and decision["assignees"] == ["Mcp-Team"]
