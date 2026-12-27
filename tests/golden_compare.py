"""治理快照只读比对。仅处理已核对过的路径字段和运行时测量值。"""

from __future__ import annotations

import codecs
import csv
import difflib
import hashlib
import io
import json
from pathlib import Path
from typing import Any

from tests import REPO_ROOT

GOLDEN_DIR = REPO_ROOT / "tests" / "golden"
FIXTURES_DIR = GOLDEN_DIR.parent / "fixtures"


def fixture_files() -> list[Path]:
    """与已冻结的评分清单核对输入文件名，缺失、多出或替换成链接都不能补生成。"""
    report = json.loads((GOLDEN_DIR / "score_json.txt").read_text(encoding="utf-8"))
    expected = sorted(item["file"] for item in report["images"])
    files = sorted(FIXTURES_DIR.iterdir(), key=lambda p: p.name)
    actual = [p.name for p in files]
    if len(expected) != 27 or actual != expected:
        diff = sorted(set(expected) ^ set(actual))
        raise ValueError(f"黄金快照输入清单不符，共 {len(actual)} 项，差异 {diff}")
    for path in files:
        if not path.is_file() or path.is_symlink():
            raise ValueError(f"黄金快照输入必须为普通文件: {path}")
    return files


def fixture_digest() -> str:
    """按文件名顺序绑定名称与原始字节，供各平台的治理入口输出同一口径的摘要。"""
    digest = hashlib.sha256()
    for path in fixture_files():
        digest.update(path.name.encode() + b"\0" + hashlib.sha256(path.read_bytes()).digest())
    return digest.hexdigest()


def read_report(raw: str, *, cli: bool = False, compact: bool = False) -> dict[str, Any]:
    """在排序生成快照前，先锁定原报告的排版、转义和 CLI 行尾。"""
    data = json.loads(raw)
    assert isinstance(data, dict)
    text = json.dumps(data, ensure_ascii=False, indent=None if compact else 2)
    assert raw == text + ("\n" if cli else ""), "JSON 报告文本形态改变"
    return data


def _path(path: str, root: str) -> str:
    # 保留多余分隔符、相对段、大小写等差异。工作区前缀必须在完整目录边界结束。
    assert path.startswith((root + "/", root + "\\")), f"路径不在预期工作区内: {path!r}"
    return "<WS>" + path[len(root) :].replace("\\", "/")


def _image_path(path: str, error: str | None, root: str) -> tuple[str, str | None]:
    """PIL 错误末尾以 repr 引用同一图片，不能把文案中的其他反斜杠当成路径。"""
    normalized = _path(path, root)
    if error and "cannot identify image file " in error:
        assert error.endswith(repr(path)), f"解码错误所引路径与图片不符: {error!r}"
        error = error.removesuffix(repr(path)) + repr(normalized)
    return normalized, error


def _normalize_rows(rows: list[list[Any]], root: str) -> None:
    header = rows[0]
    path, error = header.index("path"), header.index("error")
    for row in rows[1:]:
        assert len(row) == len(header), "清单列数不一致"
        row[path], row[error] = _image_path(row[path], row[error], root)


def _render_csv(rows: list[list[Any]], newline: str) -> str:
    buf = io.StringIO(newline="")
    csv.writer(buf, lineterminator=newline).writerows(rows)
    return buf.getvalue()


def _csv(text: str, root: str, newline: str) -> str:
    rows = list(csv.reader(io.StringIO(text, newline=""), strict=True))
    # 先校验落盘字节，再投影成仓库中无 BOM、LF 行尾的文本快照。
    assert _render_csv(rows, newline) == text, "CSV 行尾或引号契约改变"
    _normalize_rows(rows, root)
    return _render_csv(rows, "\n")


def _normalize_tool_states(data: dict[str, Any], root: str) -> None:
    for state in ("success", "partial"):
        export = data[f"export_selected_images.{state}"]["details"]
        export["dest_dir"] = _path(export["dest_dir"], root)
        for item in export.get("failures", []):
            item["path"] = _path(item["path"], root)
        restore = data[f"restore_workspace_images.{state}"]
        summary = restore["summary"]
        summary["manifest"] = _path(summary["manifest"], root)
        for item in restore["details"]["restored"]:
            for key in ("original_path", "trash_path"):
                item[key] = _path(item[key], root)

    for state in ("success", "blocked", "partial"):
        cleanup = data[f"cleanup_workspace_images.{state}"]
        assert cleanup["summary"]["workspace"] == root
        cleanup["summary"]["workspace"] = "<WS>"
        details = cleanup["details"]
        for item in details.get("delete_failures", []):
            item["path"] = _path(item["path"], root)
        for index, line in enumerate(details["blocked_files"]):
            # 仅替换已知的单个临时文件路径，保留其后的错误文案。
            prefix = next(
                (
                    root + sep + "gray.jpg"
                    for sep in ("/", "\\")
                    if line.startswith(root + sep + "gray.jpg (")
                ),
                None,
            )
            assert prefix, f"被拦截的路径错误: {line}"
            details["blocked_files"][index] = _path(prefix, root) + line[len(prefix) :]


def _normalize_report(name: str, data: dict[str, Any], root: str) -> None:
    if name == "mcp_tool_states.json":
        _normalize_tool_states(data, root)
        groups = [
            data[f"{tool}.success"]["images"]
            for tool in (
                "score_images",
                "score_single_image",
                "score_uploaded_images",
                "review_selection",
            )
        ]
    elif name in {"score_json.txt", "webui_report.json"}:
        groups = [data["images"]]
    elif name == "cleanup_dry_run.json":
        assert data["summary"]["workspace"] == root
        data["summary"]["workspace"] = "<WS>"
        groups = [data["kept"], data["unevaluated"], data["pending_delete"]]
    elif name == "mcp_responses.json":
        blocked = data["cleanup_blocked"]
        assert blocked["summary"]["workspace"] == root
        blocked["summary"]["workspace"] = "<WS>"
        details = blocked["details"]
        groups = [
            data["score_images_success"]["images"],
            details["kept_images"],
            details["unevaluated_files"],
        ]
        export = data["export_partial"]["details"]
        export["dest_dir"] = _path(export["dest_dir"], root)
    else:
        assert name == "mcp_schema.json", f"未知快照: {name}"
        return
    for group in groups:
        for image in group:
            image["path"], image["error"] = _image_path(image["path"], image["error"], root)
            if "resolved_path" in image:
                image["resolved_path"] = _path(image["resolved_path"], root)


def _check_elapsed(summary: dict[str, Any]) -> None:
    elapsed = summary.pop("elapsed_ms")
    assert type(elapsed) is int and elapsed >= 0, f"无效的 summary.elapsed_ms: {elapsed!r}"


def _check_runtime(name: str, data: dict[str, Any]) -> None:
    """真实计时只能为非负整数。清理指纹先用未归一的原路径重算再移出快照。"""
    from flashgaze.core.cleanup import pending_fingerprint

    if name == "mcp_schema.json":
        return
    if name == "mcp_tool_states.json":
        for tool in ("score_images", "score_uploaded_images"):
            _check_elapsed(data[f"{tool}.success"]["summary"])
        # 此工作区只有 gray.jpg，分数低于 100。三条路径必须绑定同一非空候选集。
        for state in ("success", "blocked", "partial"):
            cleanup = data[f"cleanup_workspace_images.{state}"]
            summary = cleanup["summary"]
            expected = pending_fingerprint([Path(summary["workspace"]) / "gray.jpg"])
            assert summary.pop("fingerprint") == expected, "清理指纹不符"
            if state == "blocked":
                blocked = cleanup["details"]["blocked_files"]
                assert f"confirm_fingerprint={expected}" in cleanup["message"], "消息指纹不符"
                assert len(blocked) == 1 and f"--confirm-fingerprint {expected}" in blocked[0]
                cleanup["message"] = cleanup["message"].replace(expected, "<FP>")
                blocked[0] = blocked[0].replace(expected, "<FP>")
        return
    if name == "mcp_responses.json":
        summary = data["score_images_success"]["summary"]
        blocked = data["cleanup_blocked"]
        # 这批输入全部可评分图均入选，拦截报文仍须回显空集指纹。
        assert blocked["summary"]["to_delete"] == 0
        fingerprint = blocked["summary"].pop("fingerprint")
        assert fingerprint == pending_fingerprint([]), "MCP 清理指纹不符"
        assert f"confirm_fingerprint={fingerprint}" in blocked["message"], "MCP 清理指纹回显不符"
    else:
        summary = data["summary"]
        if name == "cleanup_dry_run.json":
            assert summary["mode"] == "dry_run"
            paths = [item["path"] for item in data["pending_delete"]]
            assert summary.pop("fingerprint") == pending_fingerprint(paths), "待删清单指纹不符"
    _check_elapsed(summary)
    if name == "mcp_responses.json":
        # 原快照中成功评分的耗时以 0 占位，cleanup_blocked 的固定 0 则必须原样比对。
        summary["elapsed_ms"] = 0


def _json(data: Any) -> str:
    return json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def compare_golden(name: str, actual: Any, root: str = "") -> None:
    """仅收取新生成的数据，原地处理后与只读基线比对。丢失或损坏的基线直接报错。"""
    baseline = (GOLDEN_DIR / name).read_text(encoding="utf-8")
    if name == "score_manifest.csv":
        assert actual.startswith(codecs.BOM_UTF8), "CSV 缺 utf-8-sig BOM"
        content = _csv(actual.decode("utf-8-sig"), root, "\r\n")
        expected = _csv(baseline, "<WS>", "\n")
    else:
        stored = json.loads(baseline)
        assert _json(stored) == baseline, f"黄金快照 JSON 形态改变: {name}"
        if name == "score_manifest_xlsx.json":
            _normalize_rows(actual, root)
            _normalize_rows(stored, "<WS>")
        else:
            _check_runtime(name, actual)
            _normalize_report(name, actual, root)
            _normalize_report(name, stored, "<WS>")
        content, expected = _json(actual), _json(stored)
    if content != expected:
        diff = difflib.unified_diff(expected.splitlines(), content.splitlines(), lineterm="")
        raise AssertionError(f"黄金快照不一致: {name}\n" + "\n".join(list(diff)[:30]))
