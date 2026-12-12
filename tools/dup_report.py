"""重复冗余代码治理的锚点计数报告工具（CI advisory，非硬门禁）。

对方案《FlashGaze_重复冗余代码治理可行性分析与实施方案.md》附录 A 的锚点做
可复现计数，供治理前后对比（P0 记录治理前值，各阶段闸门复跑对照）。

计数口径：
- 扫描范围：``flashgaze/`` + ``tests/`` + ``benchmarks/``（tools/ 排除——本工具
  自身会引入 ``json.dumps`` 等锚点干扰；方案 §1.2 锚点实测即生产+测试口径）。
- AST 锚点（结构级，抗重命名漂移）：``ScoringOptions(``、``_error(`` 首参魔数
  vs ``int(ExitCode.*)``、``.resolve()``、``json.dumps(``、``CVResult(sharpness=0.0``、
  ``PortraitResult(face_count=0)``。
- 语义实现数：入选算法实现（``_mark_selected`` / ``_reselect`` 函数体是否仅剩
  委托）、JSONL 追加写实现（函数内同时出现 ``open(..., "a")`` 与 ``json.dumps``）。
- 文本锚点：``noqa: BLE001``。
- 归一化滑动窗口：去注释、去空行、去缩进后按 8 / 12 行窗口做跨文件精确匹配，
  相邻窗口（同文件对、起点差 < 窗口长）合并为一组。

退出码恒 0（advisory：数值只进报告与日志，不阻塞合入）；输出 JSON 到
``--json`` 指定路径（默认 ``_dup_anchors.json``，gitignore 前缀 ``_``）与
stdout 人读表格（附录 A 对照形态）。

注意（AGENTS.md §3.8）：本文件**不加 shebang**——lint job 跑 ubuntu，
``EXE001`` 在 NTFS 恒不可见，CI 侧会误报。
"""

from __future__ import annotations

import argparse
import ast
import json
import re
import sys
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCAN_DIRS = ("flashgaze", "tests", "benchmarks")
DEFAULT_JSON = REPO_ROOT / "_dup_anchors.json"


@dataclass
class Anchors:
    """全部锚点计数（机器可读形态）。"""

    scoring_options_calls: int = 0
    error_magic_calls: int = 0
    error_exitcode_calls: int = 0
    resolve_calls: int = 0
    json_dumps_calls: int = 0
    cv_error_placeholders: int = 0
    portrait_placeholders: int = 0
    ble001_noql_comments: int = 0
    selection_implementations: int = 0
    jsonl_implementations: int = 0
    files_scanned: int = 0
    cross_file_dup_groups_8: int = 0
    cross_file_dup_groups_12: int = 0
    per_file: dict[str, dict[str, int]] = field(default_factory=dict)


def _iter_py_files() -> list[Path]:
    files: list[Path] = []
    for top in SCAN_DIRS:
        base = REPO_ROOT / top
        if not base.exists():
            continue
        files.extend(p for p in base.rglob("*.py") if "__pycache__" not in p.parts)
    return sorted(files)


def _call_name(node: ast.Call) -> str:
    """Call 节点的可读名（``json.dumps`` / ``obj.resolve`` / ``ScoringOptions``）。"""
    func = node.func
    if isinstance(func, ast.Name):
        return func.id
    if isinstance(func, ast.Attribute):
        base = (
            _call_name(func.value) if isinstance(func.value, ast.Call) else _attr_base(func.value)
        )
        return f"{base}.{func.attr}"
    return ""


def _attr_base(node: ast.AST) -> str:
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        return f"{_attr_base(node.value)}.{node.attr}"
    if isinstance(node, ast.Constant):
        return repr(node.value)
    return "?"


def _is_error_magic(node: ast.Call) -> bool:
    """``_error(1, ...)`` 首参为数字常量（A6 魔数口径）。"""
    if _call_name(node) != "_error":
        return False
    return (
        bool(node.args)
        and isinstance(node.args[0], ast.Constant)
        and isinstance(node.args[0].value, int)
    )


def _is_exitcode_ref(node: ast.Call) -> bool:
    """``int(ExitCode.X)`` 引用（A6 治理后形态）。"""
    if not (isinstance(node.func, ast.Name) and node.func.id == "int"):
        return False
    return (
        bool(node.args)
        and isinstance(node.args[0], ast.Attribute)
        and _attr_base(node.args[0]).startswith("ExitCode.")
    )


def _keyword_value(node: ast.Call, name: str) -> ast.AST | None:
    for kw in node.keywords:
        if kw.arg == name:
            return kw.value
    return None


def _is_cv_error_placeholder(node: ast.Call) -> bool:
    """``CVResult(sharpness=0.0, ...)`` 错误占位构造（A7 口径）。"""
    if _call_name(node) != "CVResult":
        return False
    val = _keyword_value(node, "sharpness")
    return isinstance(val, ast.Constant) and val.value == 0.0


def _is_portrait_placeholder(node: ast.Call) -> bool:
    """``PortraitResult(face_count=0, ...)`` 空占位构造（A7 口径）。"""
    if _call_name(node) != "PortraitResult":
        return False
    val = _keyword_value(node, "face_count")
    return isinstance(val, ast.Constant) and val.value == 0


def _function_is_thin_delegate(node: ast.FunctionDef | ast.AsyncFunctionDef) -> bool:
    """函数体是否仅剩委托（≤4 条语句且无 if/for/while 复合逻辑）。"""
    body = node.body
    if len(body) > 4:
        return False
    return not any(isinstance(stmt, (ast.If, ast.For, ast.While, ast.Try)) for stmt in body)


def _functions_with_jsonl_append(tree: ast.Module) -> list[str]:
    """函数内同时出现 ``open(..., "a")`` 与 ``json.dumps``（JSONL 追加写实现）。"""
    results: list[str] = []
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        has_append = False
        has_dumps = False
        for inner in ast.walk(node):
            if isinstance(inner, ast.Call):
                name = _call_name(inner)
                if name == "json.dumps":
                    has_dumps = True
                if name in ("open", ".open") or name.endswith(".open"):
                    mode = inner.args[0] if inner.args else None
                    if (
                        isinstance(mode, ast.Constant)
                        and isinstance(mode.value, str)
                        and "a" in mode.value
                    ):
                        has_append = True
        if has_append and has_dumps:
            results.append(node.name)
    return results


def count_file(py: Path) -> dict[str, int]:
    """单文件 AST + 文本锚点计数。"""
    text = py.read_text(encoding="utf-8")
    tree = ast.parse(text, filename=str(py))
    counts: dict[str, int] = {
        "scoring_options_calls": 0,
        "error_magic_calls": 0,
        "error_exitcode_calls": 0,
        "resolve_calls": 0,
        "json_dumps_calls": 0,
        "cv_error_placeholders": 0,
        "portrait_placeholders": 0,
        "ble001_noql_comments": 0,
        "selection_delegates": 0,
        "jsonl_impls": 0,
    }
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            name = _call_name(node)
            if name == "ScoringOptions":
                counts["scoring_options_calls"] += 1
            elif name.endswith(".resolve"):
                counts["resolve_calls"] += 1
            elif name == "json.dumps":
                counts["json_dumps_calls"] += 1
            if _is_error_magic(node):
                counts["error_magic_calls"] += 1
            if _is_exitcode_ref(node):
                counts["error_exitcode_calls"] += 1
            if _is_cv_error_placeholder(node):
                counts["cv_error_placeholders"] += 1
            if _is_portrait_placeholder(node):
                counts["portrait_placeholders"] += 1
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if node.name in ("_mark_selected", "_reselect") and _function_is_thin_delegate(node):
                counts["selection_delegates"] += 1
    counts["jsonl_impls"] = len(_functions_with_jsonl_append(tree))
    counts["ble001_noql_comments"] = len(re.findall(r"noqa: BLE001", text))
    return counts


def _normalized_lines(py: Path) -> list[str]:
    """归一化行序列：去注释、去空行、strip 缩进。"""
    text = py.read_text(encoding="utf-8")
    lines: list[str] = []
    for raw in text.splitlines():
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            continue
        lines.append(stripped)
    return lines


def cross_file_dup_groups(window: int) -> int:
    """归一化 ``window`` 行窗口的跨文件精确重复组数（相邻合并）。"""
    occurrence: dict[tuple[str, ...], set[Path]] = defaultdict(set)
    positions: dict[tuple[str, ...], list[tuple[Path, int]]] = defaultdict(list)
    for py in _iter_py_files():
        lines = _normalized_lines(py)
        for i in range(len(lines) - window + 1):
            key = tuple(lines[i : i + window])
            occurrence[key].add(py)
            positions[key].append((py, i))
    groups = 0
    for key, files in occurrence.items():
        if len(files) < 2:
            continue
        # 相邻窗口合并：同文件起点差 < window 视为同一段
        seen_starts: dict[Path, list[int]] = defaultdict(list)
        for py, start in positions[key]:
            seen_starts[py].append(start)
        merged = 0
        for py, starts in seen_starts.items():
            starts.sort()
            run_start = starts[0]
            for s in starts[1:]:
                if s - run_start >= window:
                    merged += 1
                    run_start = s
            merged += 1
        groups += 1 if merged >= 2 else 0
    return groups


def collect() -> Anchors:
    """全仓锚点计数（含机器可读 per-file 明细）。"""
    anchors = Anchors()
    selection_defs = 0
    for py in _iter_py_files():
        anchors.files_scanned += 1
        counts = count_file(py)
        rel = str(py.relative_to(REPO_ROOT)).replace("\\", "/")
        anchors.per_file[rel] = counts
        anchors.scoring_options_calls += counts["scoring_options_calls"]
        anchors.error_magic_calls += counts["error_magic_calls"]
        anchors.error_exitcode_calls += counts["error_exitcode_calls"]
        anchors.resolve_calls += counts["resolve_calls"]
        anchors.json_dumps_calls += counts["json_dumps_calls"]
        anchors.cv_error_placeholders += counts["cv_error_placeholders"]
        anchors.portrait_placeholders += counts["portrait_placeholders"]
        anchors.ble001_noql_comments += counts["ble001_noql_comments"]
        anchors.jsonl_implementations += counts["jsonl_impls"]
        # 入选算法实现数 = 定义数 - 已收敛为薄委托的数量
        text = py.read_text(encoding="utf-8")
        tree = ast.parse(text)
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name in (
                "_mark_selected",
                "_reselect",
            ):
                selection_defs += 1
    anchors.selection_implementations = max(
        selection_defs - sum(c["selection_delegates"] for c in anchors.per_file.values()), 0
    )
    anchors.cross_file_dup_groups_8 = cross_file_dup_groups(8)
    anchors.cross_file_dup_groups_12 = cross_file_dup_groups(12)
    return anchors


# 附录 A 对照行（治理前实测 → 治理后目标，来自方案附录 A）
_REPORT_ROWS: list[tuple[str, str, str]] = [
    ("8 行跨文件精确重复组", "cross_file_dup_groups_8", "≤6"),
    ("12 行跨文件精确重复组", "cross_file_dup_groups_12", "0"),
    ("路径包含性同义实现（人工核对项）", "_manual_path_judgements", "1 处"),
    ("ScoringOptions( 构造", "scoring_options_calls", "≤18"),
    ("CVResult(sharpness=0.0 占位", "cv_error_placeholders", "≤2"),
    ("PortraitResult(face_count=0) 占位", "portrait_placeholders", "≤3"),
    ("_error( 硬编码数字码", "error_magic_calls", "0"),
    (".resolve() 调用", "resolve_calls", "≤70"),
    ("noqa: BLE001", "ble001_noql_comments", "≤35"),
    ("json.dumps( 调用", "json_dumps_calls", "≤30"),
    ("入选算法实现", "selection_implementations", "1"),
    ("JSONL 追加日志实现", "jsonl_implementations", "1 套"),
]


def render_report(anchors: Anchors) -> str:
    """人读表格（附录 A 对照形态）。"""
    lines = [
        "FlashGaze 重复锚点计数报告（advisory）",
        f"扫描范围: {', '.join(SCAN_DIRS)}  |  文件数: {anchors.files_scanned}",
        "",
        f"{'锚点':<32}{'当前值':>10}{'目标值':>10}",
        "-" * 54,
    ]
    values = {
        row[1]: getattr(anchors, row[1]) for row in _REPORT_ROWS if not row[1].startswith("_")
    }
    for label, key, target in _REPORT_ROWS:
        current = str(values.get(key, "—")) if not key.startswith("_") else "7+ 处"
        lines.append(f"{label:<32}{current:>10}{target:>10}")
    lines.append("")
    lines.append(
        f"_error 魔数 {anchors.error_magic_calls} 次 / int(ExitCode.*) {anchors.error_exitcode_calls} 次"
    )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="重复冗余锚点计数（advisory，退出码恒 0）")
    parser.add_argument("--json", type=Path, default=DEFAULT_JSON, help="JSON 输出路径")
    args = parser.parse_args(argv)

    anchors = collect()
    payload = {
        "scoring_options_calls": anchors.scoring_options_calls,
        "error_magic_calls": anchors.error_magic_calls,
        "error_exitcode_calls": anchors.error_exitcode_calls,
        "resolve_calls": anchors.resolve_calls,
        "json_dumps_calls": anchors.json_dumps_calls,
        "cv_error_placeholders": anchors.cv_error_placeholders,
        "portrait_placeholders": anchors.portrait_placeholders,
        "ble001_noql_comments": anchors.ble001_noql_comments,
        "selection_implementations": anchors.selection_implementations,
        "jsonl_implementations": anchors.jsonl_implementations,
        "files_scanned": anchors.files_scanned,
        "cross_file_dup_groups_8": anchors.cross_file_dup_groups_8,
        "cross_file_dup_groups_12": anchors.cross_file_dup_groups_12,
        "per_file": anchors.per_file,
    }
    args.json.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(render_report(anchors))
    print(f"JSON 已写入: {args.json}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
