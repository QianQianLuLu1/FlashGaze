"""FlashGaze 可选模块健康度判定脚本（纯标准库，无第三方依赖）。

输入：
  - coverage.xml  (pytest-cov 输出，cobertura 格式)
  - junit.xml     (pytest --junitxml 输出，可选；缺失时无法证明测试通过)
  - history.json  (gh-pages 上的历史快照，可选；首次显式传 []，损坏时拒绝覆盖)
  - --run-id / --pytest-outcome (夜间运行编号和 pytest 步骤真实 outcome)
  - --config      (可选 JSON，覆盖默认阈值和模块负责人)

输出（写入 --out-dir 目录，供 workflow 消费）：
  - snapshot.json   本次快照（时间戳 + 各模块覆盖率）
  - benchmark.json  github-action-benchmark 兼容格式（每模块 coverage 为 metric）
  - decision.json   判定结果与动作（decision / actions / issue_text / valid）
  - history.json    追加本快照后的历史（落地 gh-pages）

判定规则（默认阈值，见 DEFAULT_CONFIG）：
  R1 绝对下限 warning：判定集内任一模块 line 覆盖率 < ABS_WARN(60%)
  R2 连续劣化 warning：含本次的 N_DROP(3) 个夜间快照内，同一模块每步下降 >= DROP_PP(5) 个百分点
  R3 持续失败 warning：同一测试 nodeid 在 K_FAIL(3) 个连续运行中失败
  R4 临界 critical：判定集内任一模块 < CRIT_LINE(50%)，或 R2/R3 触发后未修复再持续 M_UNFIXED(2) 快照
  R5 恢复 recovered：含本次的连续 2 次有效采样中，判定集全 >= 70%，有实际执行、pytest 通过且无告警

  R1/R2/R4/R5 的「模块」指 JUDGED_MODULES（= coverage_policy 中设逐模块下限的 3 个）；
  其余 2 个可选模块仍进 snapshot / benchmark.json / Issue 表格，但只观测不判死。R3 不设模块范围。

退出码：critical 返回 **2**（供调用方区分级别）。调用方若把「非零」一律当崩溃，
就会让 critical 分支的后续动作（写锁 / 建 Issue）整条被跳过 —— 见
.github/workflows/extras-health.yml 的 Evaluate health 步骤。

纯逻辑（parse_* / evaluate / load_history / render_*）与 I/O 分离，便于本地单测。

勿加 shebang：本文件在版本库里是 mode 644（不可执行），加上 `#!/usr/bin/env python3` 会让
Linux 腿的 `ruff check` 报 EXE001，而 Windows 无 exec 位语义、本地怎么跑都测不出来。调用方
一律是 `python tools/extras_health.py …`（见 .github/workflows/extras-health.yml）。
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, field
from datetime import datetime, timezone
from itertools import pairwise
from pathlib import Path
from xml.etree import ElementTree as ET

# 同时支持 python tools/extras_health.py 和 history reader 的包导入。
if __package__:
    from . import coverage_policy as policy
else:
    import coverage_policy as policy

MODULES = list(policy.MODULE_PATHS)
JUDGED_MODULES = policy.JUDGED_MODULES
DEFAULT_CONFIG = policy.HEALTH_RULES
DEFAULT_OWNER = "QianQianLuLu1"
# 用模块点号名覆盖默认负责人，例如 {"flashgaze.webui.app": "username"}。
MODULE_OWNERS: dict[str, str] = {}
MODULE_PATH_PREFIX = {
    name: path.removeprefix("flashgaze/").removesuffix(".py")
    for name, path in policy.MODULE_PATHS.items()
}

_BRANCH_RE = re.compile(r"\((\d+)/(\d+)\)")  # 解析 condition-coverage="50% (1/2)"


# ── 解析层 ────────────────────────────────────────────────────────────────
def parse_coverage(xml_path: Path) -> dict[str, dict]:
    """从 cobertura coverage.xml 解析每个可选模块的 line/branch 覆盖率。

    coverage.py 生成的 cobertura 格式要点：
      - <source> 为包根（flashgaze）；<class filename> 相对该根，如 "mcp_server/__init__.py"；
      - package 的 name 通常为 "."；故按 filename 路径前缀匹配 MODULE_PATH_PREFIX；
      - 分支覆盖率写在 <line condition-coverage="50% (1/2)">，需解析括号里的 (覆盖/总数)。

    返回 {module: {...}}；未出现在报告中（被 omit 或源码缺失）的模块 line_pct=None。
    """
    result: dict[str, dict] = {}
    for mod in MODULES:
        result[mod] = {
            "line_pct": None,
            "branch_pct": None,
            "line_total": 0,
            "line_covered": 0,
            "branch_total": 0,
            "branch_covered": 0,
            "present": False,
        }

    try:
        _collect_coverage(ET.parse(xml_path).getroot(), result)
    except (ET.ParseError, ValueError, OSError, LookupError) as e:
        # LOW-6: coverage.xml 存在但格式损坏时不得裸崩——按"无数据"处理
        # （各模块 present=False，判定规则自然降级），stderr 告警提示上游修复。
        print(f"[extras_health] coverage.xml 解析失败，按无数据处理: {e}", file=sys.stderr)
        return result
    for entry in result.values():
        if entry["line_total"] > 0:
            entry["line_pct"] = round(entry["line_covered"] / entry["line_total"] * 100, 2)
        if entry["branch_total"] > 0:
            entry["branch_pct"] = round(entry["branch_covered"] / entry["branch_total"] * 100, 2)
    return result


def _collect_coverage(root: ET.Element, result: dict[str, dict]) -> None:
    if root.tag != "coverage":
        raise ValueError("缺少 coverage 根元素")
    for cls in root.iter("class"):
        filename = (cls.get("filename") or "").replace("\\", "/").removeprefix("flashgaze/")
        if not filename:
            continue
        match = next(
            (
                m
                for m, prefix in MODULE_PATH_PREFIX.items()
                if filename == f"{prefix}.py" or filename.startswith(f"{prefix}/")
            ),
            None,
        )
        if match is None:
            continue
        lines = cls.find("lines")
        # 不写 `lines or []`：ElementTree 元素的真值判定已弃用（未来版本恒为 True，会让
        # 空 <lines> 与缺失 <lines> 分不开），且每次解析都会在 stderr 抛一条
        # DeprecationWarning —— 夜间治理线的日志噪声本身就难归因（见 AGENTS.md §4.6）。
        line_nodes = [] if lines is None else lines.findall("line")
        hits = [int(ln.attrib["hits"]) for ln in line_nodes]
        if any(n < 0 for n in hits):
            raise ValueError("覆盖次数不能为负")
        br_total = br_cov = 0
        for ln in cls.iter("line"):
            cond = ln.get("condition-coverage")
            if cond:
                m = _BRANCH_RE.search(cond)
                if m:
                    if int(m.group(1)) > int(m.group(2)):
                        raise ValueError("覆盖分支数超过总数")
                    br_cov += int(m.group(1))
                    br_total += int(m.group(2))
        entry = result[match]
        entry["present"] = True
        entry["line_total"] += len(hits)
        entry["line_covered"] += sum(n > 0 for n in hits)
        entry["branch_total"] += br_total
        entry["branch_covered"] += br_cov


def parse_junit(xml_path: Path) -> tuple[list[str], bool]:
    """提取失败用例。缺报告、未执行或计数矛盾时不能把空失败列表当成全部通过。"""
    try:
        root = ET.parse(xml_path).getroot()
        if root.tag not in {"testsuites", "testsuite"}:
            raise ValueError("缺少 testsuite(s) 根元素")
        for suite in root.iter():
            if suite.tag not in {"testsuites", "testsuite"}:
                continue
            cases = list(suite.iter("testcase"))
            counts = {"tests": len(cases)}
            for tag, attr in (("failure", "failures"), ("error", "errors"), ("skipped", "skipped")):
                counts[attr] = sum(tc.find(tag) is not None for tc in cases)
            for attr, expected in counts.items():
                if attr in suite.attrib and int(suite.attrib[attr]) != expected:
                    raise ValueError(f"{attr} 计数与用例不符")

        executed = 0
        failures = []
        for tc in root.iter("testcase"):
            name = tc.get("name", "").strip()
            if not name:
                raise ValueError("用例缺少名称")
            failed = tc.find("failure") is not None or tc.find("error") is not None
            if tc.find("skipped") is not None:
                if failed:
                    raise ValueError("跳过的用例同时报告失败")
                continue
            executed += 1
            if failed:
                failures.append(f"{tc.get('classname', '')}::{name}")
        if not executed:
            raise ValueError("没有实际执行的用例")
        return list(dict.fromkeys(failures)), True
    except (ET.ParseError, ValueError, OSError, LookupError) as e:
        print(f"[extras_health] junit.xml 无效，本轮不能用于连续判定: {e}", file=sys.stderr)
        return [], False


def _valid_sample(sample: dict) -> bool:
    """单次断言失败仍为有效观测。pytest 失败却没有失败记录等情况无法证明运行完整。"""
    outcome = "failure" if sample["failures"] else "success"
    return (
        sample["coverage_valid"] and sample["junit_valid"] and sample["pytest_outcome"] == outcome
    )


def _check_percentages(values: object) -> None:
    if not isinstance(values, dict) or not values or not values.keys() <= set(MODULES):
        raise ValueError("未知的模块或缺少覆盖率数据")
    for value in values.values():
        if value is not None and (type(value) not in (int, float) or not 0 <= value <= 100):
            raise ValueError("覆盖率应为空或 0 到 100 的数字")


def _validate_snapshot(sample: dict) -> None:
    _check_percentages(sample.get("modules"))
    failures = sample.get("failures")
    if not isinstance(failures, list) or any(not isinstance(f, str) or not f for f in failures):
        raise ValueError("failures 必须是用例名列表")
    if "schema_version" not in sample:
        # 旧快照保留供展示，不能作为新规则的有效观测。
        if sample.keys() - {"modules", "branch", "failures", "timestamp"}:
            raise ValueError("缺少 schema_version")
        if "branch" in sample:
            _check_percentages(sample["branch"])
        return
    if sample["schema_version"] != 2 or set(sample["modules"]) != set(MODULES):
        raise ValueError("未知的快照版本或模块集合不全")
    _check_percentages(sample.get("branch"))
    timestamp = sample.get("timestamp")
    if not isinstance(timestamp, str) or datetime.fromisoformat(timestamp).tzinfo is None:
        raise ValueError("缺少带时区的快照时间")
    if sample.get("decision") not in ("ok", "warning", "critical", "recovered"):
        raise ValueError("无效的 decision")
    if "pytest_outcome" not in sample or sample["pytest_outcome"] not in (
        "success",
        "failure",
        None,
    ):
        raise ValueError("无效的 pytest_outcome")
    if "run_id" not in sample or (
        sample["run_id"] is not None and not _is_run_id(sample["run_id"])
    ):
        raise ValueError("无效的 run_id")
    if any(type(sample.get(k)) is not bool for k in ("valid", "junit_valid", "coverage_valid")):
        raise ValueError("缺少有效性标记")
    complete = all(sample["modules"][m] is not None for m in JUDGED_MODULES)
    if sample["coverage_valid"] != complete or sample["valid"] != _valid_sample(sample):
        raise ValueError("有效性标记与采样数据矛盾")
    alerts = sample.get("active_alerts")
    if not isinstance(alerts, list) or (alerts and not sample["valid"]):
        raise ValueError("无效的 active_alerts")
    for alert in alerts:
        if not isinstance(alert, dict) or alert.get("rule") not in ("R2", "R3"):
            raise ValueError("无效的连续告警规则")
        targets = JUDGED_MODULES if alert["rule"] == "R2" else failures
        if (
            alert.get("target") not in targets
            or type(alert.get("streak")) is not int
            or alert["streak"] < 1
        ):
            raise ValueError("无效的连续告警对象或次数")


def _is_run_id(value: object) -> bool:
    return isinstance(value, str) and bool(re.fullmatch(r"[1-9][0-9]*", value))


def fresh_run(history: list[dict], run_id: str) -> bool:
    """重跑沿用 GitHub run_id，只接受严格更新的运行。"""
    if not _is_run_id(run_id):
        raise ValueError("run_id 须为正整数字符串")
    return all(not row.get("run_id") or int(row["run_id"]) < int(run_id) for row in history)


def load_history(history_path: Path) -> list[dict]:
    """仅明确的空列表允许从头累积。读取或格式错误必须在生成任何产物前中止。"""
    data = json.loads(history_path.read_text(encoding="utf-8"))
    if not isinstance(data, list) or any(not isinstance(row, dict) for row in data):
        raise ValueError("history.json 必须是快照数组")
    last_id = 0
    previous = {}
    for index, sample in enumerate(data):
        try:
            _validate_snapshot(sample)
        except ValueError as exc:
            raise ValueError(f"history.json 第 {index + 1} 条无效，{exc}") from exc
        current = {}
        for alert in sample.get("active_alerts", []):
            key = (alert["rule"], alert["target"])
            if key in current or alert["streak"] != previous.get(key, 0) + 1:
                raise ValueError(f"history.json 第 {index + 1} 条告警计数不连续")
            current[key] = alert["streak"]
        previous = current
        run_id = sample.get("run_id")
        if run_id is not None:
            if int(run_id) <= last_id:
                raise ValueError(f"history.json 含重复或乱序的 run_id {run_id}")
            last_id = int(run_id)
    return data


# ── 判定层 ────────────────────────────────────────────────────────────────
@dataclass
class Decision:
    decision: str  # "ok" | "warning" | "critical" | "recovered"
    level: str  # 与 decision 同义的人类可读级别
    actions: dict = field(
        default_factory=dict
    )  # {create_issue, write_lock, clear_lock, close_issue}
    warnings: list[dict] = field(default_factory=list)  # 触发的规则明细
    criticals: list[dict] = field(default_factory=list)
    assignees: list[str] = field(default_factory=list)
    issue_text: str = ""
    snapshot: dict = field(default_factory=dict)


def _assignees(alerts: list[dict], overrides: object) -> list[str]:
    """仅从受信任的模块配置取 GitHub 用户名。R3 的测试名不能成为用户名。"""
    owners = dict(MODULE_OWNERS)
    if isinstance(overrides, dict):
        owners.update(overrides)
    else:
        print("[extras_health] module_owners 必须为对象，使用默认配置", file=sys.stderr)
    logins: dict[str, str] = {}
    for alert in alerts:
        module = alert["module"]
        owner = owners.get(module, DEFAULT_OWNER) if module in MODULES else DEFAULT_OWNER
        if (
            not isinstance(owner, str)
            or not re.fullmatch(r"[a-zA-Z0-9](?:-?[a-zA-Z0-9]){0,38}", owner)
            or len(owner) > 39
        ):
            print(
                f"[extras_health] module_owners 中 {module} 的用户名无效，使用默认负责人",
                file=sys.stderr,
            )
            owner = DEFAULT_OWNER
        logins.setdefault(owner.casefold(), owner)
    return list(logins.values())


def evaluate(
    modules: dict[str, dict],
    failures: list[str],
    history: list[dict],
    cfg: dict,
    *,
    run_id: str | None = None,
    pytest_outcome: str | None = None,
    junit_valid: bool = False,
) -> Decision:
    """核心判定：输入本次模块覆盖率、失败用例、历史快照，输出 Decision。"""
    ts = datetime.now(timezone.utc).isoformat()
    snapshot = {
        "schema_version": 2,
        "run_id": run_id,
        "timestamp": ts,
        "modules": {m: modules[m]["line_pct"] for m in MODULES},
        "branch": {m: modules[m]["branch_pct"] for m in MODULES},
        "failures": failures,
        "pytest_outcome": pytest_outcome,
        "coverage_valid": all(modules[m]["line_pct"] is not None for m in JUDGED_MODULES),
        "junit_valid": junit_valid,
        "active_alerts": [],
    }
    snapshot["valid"] = _valid_sample(snapshot)

    warnings: list[dict] = []
    criticals: list[dict] = []

    present = {
        m: modules[m]["line_pct"] for m in JUDGED_MODULES if modules[m]["line_pct"] is not None
    }

    # R1：绝对下限（仅对判定集中有覆盖率数据的模块判定）
    for m, pct in present.items():
        if pct < cfg["abs_warn"]:
            warnings.append(
                {
                    "rule": "R1",
                    "module": m,
                    "value": pct,
                    "threshold": cfg["abs_warn"],
                    "msg": f"{m} 覆盖率 {pct}% 低于下限 {cfg['abs_warn']}%",
                }
            )

    # R4（临界绝对下限）
    for m, pct in present.items():
        if pct < cfg["crit_line"]:
            criticals.append(
                {
                    "rule": "R4",
                    "module": m,
                    "value": pct,
                    "threshold": cfg["crit_line"],
                    "msg": f"{m} 覆盖率 {pct}% 低于临界值 {cfg['crit_line']}%",
                }
            )

    # 连续窗口包含当次。任何无效或旧格式的采样均中断窗口，不能跳过再拼接。
    def window(size: int) -> list[dict]:
        tail = [*history[-size:], snapshot][-size:]
        return tail if len(tail) == size and all(s.get("valid") for s in tail) else []

    drops = window(cfg["n_drop"])
    if drops:
        for module in JUDGED_MODULES:
            seq = [sample["modules"][module] for sample in drops]
            if all(round(a - b, 2) >= cfg["drop_pp"] for a, b in pairwise(seq)):
                warnings.append(
                    {
                        "rule": "R2",
                        "module": module,
                        "seq": seq,
                        "msg": f"{module} 连续 {len(seq)} 个快照下降（{seq}），累计降 {round(seq[0] - seq[-1], 2)}pp",
                    }
                )

    failed = window(cfg["k_fail"])
    if failed:
        common = set.intersection(*(set(s["failures"]) for s in failed))
        for nodeid in sorted(common):
            warnings.append(
                {
                    "rule": "R3",
                    "module": nodeid.split("::")[0],
                    "nodeid": nodeid,
                    "msg": f"用例 {nodeid} 连续 {cfg['k_fail']} 次运行失败",
                }
            )

    # R4 持续升级：只延续上轮仍然活跃的同一条告警，不同模块、用例或 R1 不能拼接。
    previous = history[-1].get("active_alerts", []) if history else []
    streaks = {(a["rule"], a["target"]): a["streak"] for a in previous}
    for warning in warnings:
        rule = warning["rule"]
        if rule not in ("R2", "R3"):
            continue
        target = warning.get("nodeid", warning["module"])
        lag = streaks.get((rule, target), 0)
        snapshot["active_alerts"].append({"rule": rule, "target": target, "streak": lag + 1})
        if lag >= cfg["m_unfixed"]:
            criticals.append(
                {
                    "rule": "R4",
                    "source_rule": rule,
                    "module": warning["module"],
                    "target": target,
                    "lag": lag,
                    "msg": f"{target} 触发 {rule} 后又持续 {lag} 个快照，达到临界条件",
                }
            )

    decision = "ok"
    actions: dict = {
        "create_issue": False,
        "write_lock": False,
        "clear_lock": False,
        "close_issue": False,
    }

    if criticals:
        decision = "critical"
        actions["write_lock"] = True
        actions["create_issue"] = True
    elif warnings:
        decision = "warning"
        actions["create_issue"] = True
    else:
        # R5 只统计告警结束后的健康样本。即使覆盖率仍高于 70%，R2 也可能已触发临界。
        clean = window(cfg["recover_clean"])
        if clean and all(
            s["pytest_outcome"] == "success"
            and s.get("decision") not in ("warning", "critical")
            and not s["failures"]
            and all(s["modules"][m] >= cfg["recover_line"] for m in JUDGED_MODULES)
            for s in clean
        ):
            decision = "recovered"
            actions["clear_lock"] = True
            actions["close_issue"] = True

    snapshot["decision"] = decision

    issue_text = _render_issue(decision, warnings, criticals, snapshot)
    return Decision(
        decision=decision,
        level=decision,
        actions=actions,
        warnings=warnings,
        criticals=criticals,
        assignees=_assignees(warnings + criticals, cfg.get("module_owners", {})),
        issue_text=issue_text,
        snapshot=snapshot,
    )


def _render_issue(
    decision: str, warnings: list[dict], criticals: list[dict], snapshot: dict
) -> str:
    """生成 Issue / 评论 Markdown 文本。"""
    emoji = {"ok": "✅", "warning": "⚠️", "critical": "🚨", "recovered": "🟢"}.get(decision, "•")
    lines = [f"## {emoji} 可选模块健康度 — {decision.upper()}", ""]
    lines.append(f"快照时间（UTC）：{snapshot['timestamp']}")
    if not snapshot["valid"]:
        lines.append("本次采样不完整或报告与测试状态不符，已中断连续判定。")
    lines.append("")
    lines.append("### 各模块 line 覆盖率")
    for m in MODULES:
        pct = snapshot["modules"].get(m)
        # 判定集外的模块显式标注，避免读 Issue 的人把「没告警」当成「没数据/没问题」。
        note = "" if m in JUDGED_MODULES else "（观测项，不参与 R1/R2/R4/R5 判定）"
        lines.append(f"- `{m}`: {pct if pct is not None else 'n/a'}%{note}")
    if snapshot["failures"]:
        lines.append("")
        lines.append(f"### 失败用例（{len(snapshot['failures'])}）")
        for f in snapshot["failures"][:20]:
            lines.append(f"- `{f}`")
    if criticals:
        lines.append("")
        lines.append("### 🚨 临界触发")
        for c in criticals:
            lines.append(f"- [{c['rule']}] {c['msg']}")
    if warnings:
        lines.append("")
        lines.append("### ⚠️ 告警触发")
        for w in warnings:
            lines.append(f"- [{w['rule']}] {w['msg']}")
    lines.append("")
    lines.append(
        "> 由 `.github/workflows/extras-health.yml` 自动生成。详见 `docs/extras-governance.md`。"
    )
    return "\n".join(lines)


# ── 渲染层（gh-pages 趋势图）──────────────────────────────────────────────
def render_benchmark(snapshot: dict, out_path: Path) -> None:
    """生成 github-action-benchmark 兼容的 benchmark.json。

    每个模块一条记录；metric 为覆盖率百分比（默认 higher_is_better，故用覆盖率本身）。
    """
    entries = []
    ts = snapshot["timestamp"]
    for m in MODULES:
        pct = snapshot["modules"].get(m)
        if pct is None:
            continue
        entries.append(
            {
                "name": m,
                "unit": "%",
                "value": pct,
                "range": "RANGE",
                "extra": ts,
            }
        )
    out_path.write_text(json.dumps(entries, ensure_ascii=False, indent=2), encoding="utf-8")


def write_outputs(out_dir: Path, decision: Decision, history: list[dict]) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "snapshot.json").write_text(
        json.dumps(decision.snapshot, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (out_dir / "decision.json").write_text(
        json.dumps(
            {
                "decision": decision.decision,
                "run_id": decision.snapshot["run_id"],
                "valid": decision.snapshot["valid"],
                "level": decision.level,
                "actions": decision.actions,
                "warnings": decision.warnings,
                "criticals": decision.criticals,
                "assignees": decision.assignees,
                "issue_text": decision.issue_text,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    render_benchmark(decision.snapshot, out_dir / "benchmark.json")
    # 历史追加本快照
    history.append(decision.snapshot)
    (out_dir / "history.json").write_text(
        json.dumps(history, ensure_ascii=False, indent=2), encoding="utf-8"
    )


# ── 入口 ──────────────────────────────────────────────────────────────────
def _health_config(path: Path | None) -> dict:
    """只使用可计算的规则。损坏或类型错误的配置不能阻断告警。"""
    if path is None:
        return dict(DEFAULT_CONFIG)
    try:
        settings = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(settings, dict):
            raise TypeError("配置必须为 JSON 对象")
        cfg = {**DEFAULT_CONFIG, **settings}
        for key, minimum in (("n_drop", 2), ("k_fail", 1), ("m_unfixed", 0), ("recover_clean", 1)):
            if type(cfg[key]) is not int or cfg[key] < minimum:
                raise ValueError(f"{key} 须为不小于 {minimum} 的整数")
        for key in ("abs_warn", "crit_line", "recover_line", "drop_pp"):
            if type(cfg[key]) not in (int, float) or not 0 <= cfg[key] <= 100:
                raise ValueError(f"{key} 须在 0 到 100 之间")
        return cfg
    except (TypeError, ValueError, OSError) as exc:
        print(f"[extras_health] --config 无效，使用内置默认值: {exc}", file=sys.stderr)
        return dict(DEFAULT_CONFIG)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="FlashGaze extras health evaluator")
    parser.add_argument("--coverage", required=True, type=Path, help="coverage.xml 路径")
    parser.add_argument("--junit", required=False, type=Path, help="junit.xml 路径（可选）")
    parser.add_argument(
        "--history", required=False, type=Path, help="历史 history.json 路径（可选）"
    )
    parser.add_argument("--out-dir", required=True, type=Path, help="输出目录")
    parser.add_argument("--run-id", help="GitHub Actions 运行编号")
    parser.add_argument(
        "--pytest-outcome", choices=("success", "failure"), help="pytest 步骤的 outcome"
    )
    parser.add_argument(
        "--config", required=False, type=Path, help="阈值与模块负责人 JSON（可选，覆盖默认）"
    )
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        # argparse 默认的用法错误码 2 在本工作流专指 critical。
        return 1 if exc.code else 0

    try:
        history = load_history(args.history) if args.history else []
        if args.run_id is not None and not fresh_run(history, args.run_id):
            raise ValueError(f"run_id 重复或过旧，拒绝追加 {args.run_id}")
    except (OSError, ValueError) as exc:
        print(f"[extras_health] history.json 校验失败，未追加本次快照: {exc}", file=sys.stderr)
        return 1

    cfg = _health_config(args.config)
    modules = parse_coverage(args.coverage)
    failures, junit_valid = parse_junit(args.junit) if args.junit else ([], False)
    decision = evaluate(
        modules,
        failures,
        history,
        cfg,
        run_id=args.run_id,
        pytest_outcome=args.pytest_outcome,
        junit_valid=junit_valid,
    )
    write_outputs(args.out_dir, decision, history)

    print(
        f"[extras_health] decision={decision.decision} "
        f"valid={decision.snapshot['valid']} "
        f"warn={len(decision.warnings)} crit={len(decision.criticals)} "
        f"actions={decision.actions}"
    )
    # 退出码：critical=2（供 workflow 区分告警级别，不影响非阻塞语义）
    return 2 if decision.decision == "critical" else 0


if __name__ == "__main__":
    sys.exit(main())
