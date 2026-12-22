"""黄金快照的正反向对照。"""

from __future__ import annotations

import codecs
import json
from pathlib import Path
from typing import Any

import pytest

from flashgaze.core.cleanup import pending_fingerprint
from tests import golden_compare as golden


@pytest.fixture(scope="session")
def fixtures_dir() -> None:
    """轻量对照无需实际图片，覆盖 conftest 的自动生成 fixture。"""


def _baseline(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, name: str, value: object) -> Path:
    monkeypatch.setattr(golden, "GOLDEN_DIR", tmp_path)
    path = tmp_path / name
    text = json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    path.write_text(text, encoding="utf-8")
    return path


def _image(path: str) -> dict[str, Any]:
    return {
        "file": "a.jpg",
        "path": path,
        "error": f"图片解码失败: cannot identify image file {path!r}",
        "score": 12.5,
        "selected": False,
    }


@pytest.mark.parametrize(
    ("stored", "root", "actual"),
    [
        (r"<WS>\a.jpg", "/private/临时 dir", "/private/临时 dir/a.jpg"),
        ("<WS>/a.jpg", r"C:\Users\A'B", r"C:\Users\A'B\a.jpg"),
    ],
)
def test_golden_compare_is_separator_agnostic(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, stored: str, root: str, actual: str
) -> None:
    name = "score_json.txt"
    _baseline(tmp_path, monkeypatch, name, {"summary": {}, "images": [_image(stored)]})
    for elapsed in (0, 17):
        data = {"summary": {"elapsed_ms": elapsed}, "images": [_image(actual)]}
        golden.compare_golden(name, data, root)
    changed = _image(actual.replace("a.jpg", "b.jpg"))
    with pytest.raises(AssertionError, match="黄金快照不一致"):
        golden.compare_golden(name, {"summary": {"elapsed_ms": 0}, "images": [changed]}, root)


@pytest.mark.parametrize(
    ("key", "expected", "actual"),
    [
        ("message", r"a\b", "a/b"),
        ("message", "a\nb", "a/nb"),
        ("path", r"<WS>\a.jpg", "/ws//a.jpg"),
        ("file", r"a\b", "a/b"),
        ("score", 12.5, 12.51),
        ("selected", False, 0),
    ],
)
def test_only_real_path_separators_are_variable(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, key: str, expected: object, actual: object
) -> None:
    name = "score_json.txt"
    stored = {"path": r"<WS>\a.jpg", "error": None, key: expected}
    image = {"path": "/ws/a.jpg", "error": None, key: actual}
    _baseline(tmp_path, monkeypatch, name, {"summary": {}, "images": [stored]})
    with pytest.raises(AssertionError, match="黄金快照不一致"):
        golden.compare_golden(name, {"summary": {"elapsed_ms": 1}, "images": [image]}, "/ws")


def test_schema_and_missing_snapshot_are_read_only(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    name = "mcp_schema.json"
    path = _baseline(tmp_path, monkeypatch, name, {"default": r"<WS>\a"})
    before = path.read_bytes()
    monkeypatch.setenv("REGEN_GOLDEN", "1")
    with pytest.raises(AssertionError, match="黄金快照不一致"):
        golden.compare_golden(name, {"default": "<WS>/a"})
    assert path.read_bytes() == before
    with pytest.raises(FileNotFoundError):
        golden.compare_golden("missing.json", {})
    assert not (tmp_path / "missing.json").exists()


@pytest.mark.parametrize("elapsed", [False, -1, 1.0, None, "1"])
def test_elapsed_is_a_nonnegative_integer(elapsed: object) -> None:
    with pytest.raises(AssertionError, match="elapsed_ms"):
        golden.compare_golden("score_json.txt", {"summary": {"elapsed_ms": elapsed}})


def test_mcp_only_score_time_varies() -> None:
    name = "mcp_responses.json"

    def response() -> dict[str, Any]:
        data: dict[str, Any] = json.loads((golden.GOLDEN_DIR / name).read_text(encoding="utf-8"))
        data["cleanup_blocked"]["summary"]["fingerprint"] = pending_fingerprint([])
        data["score_images_success"]["summary"]["elapsed_ms"] = 37
        return data

    golden.compare_golden(name, response(), "<WS>")
    for state, field, value in [
        ("cleanup_blocked", "elapsed_ms", 1),
        ("cleanup_blocked", "fingerprint", "deadbeef0000"),
        ("export_partial", "fingerprint", "unexpected"),
        ("score_images_success", "elapsed_ms", True),
    ]:
        data = response()
        data[state]["summary"][field] = value
        with pytest.raises(AssertionError):
            golden.compare_golden(name, data, "<WS>")
    data = response()
    del data["score_images_success"]["summary"]["elapsed_ms"]
    with pytest.raises(KeyError, match="elapsed_ms"):
        golden.compare_golden(name, data, "<WS>")
    data = response()
    data["cleanup_blocked"]["message"] = "confirm_fingerprint=deadbeef0000"
    with pytest.raises(AssertionError, match="指纹回显不符"):
        golden.compare_golden(name, data, "<WS>")


def test_fingerprint_uses_nonempty_pending_paths(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    name = "cleanup_dry_run.json"

    def report(root: str) -> dict[str, Any]:
        path = root + "/a.jpg"
        return {
            "summary": {"workspace": root, "mode": "dry_run"},
            "pending_delete": [{"path": path, "resolved_path": path, "error": None}],
            "kept": [],
            "unevaluated": [],
        }

    _baseline(tmp_path, monkeypatch, name, report("<WS>"))
    root = tmp_path.as_posix()
    data = report(root)
    data["summary"].update(elapsed_ms=1, fingerprint=pending_fingerprint([tmp_path / "a.jpg"]))
    golden.compare_golden(name, data, root)
    data = report(root)
    data["summary"].update(elapsed_ms=1, fingerprint=pending_fingerprint([]))
    with pytest.raises(AssertionError, match="待删清单指纹不符"):
        golden.compare_golden(name, data, root)


def test_csv_raw_bytes_and_columns(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(golden, "GOLDEN_DIR", tmp_path)
    name = "score_manifest.csv"
    (tmp_path / name).write_bytes(b"file,path,error,score\na.jpg,<WS>\\a.jpg,,1\n")
    body = b"file,path,error,score\r\na.jpg,/ws/a.jpg,,1\r\n"
    raw = codecs.BOM_UTF8 + body
    golden.compare_golden(name, raw, "/ws")
    for changed in [
        body,
        raw.replace(b"\r\n", b"\n"),
        raw.replace(b"\r\n", b"\r\r\n", 1),
        raw.rstrip(),
        raw.replace(b",1", b",2"),
    ]:
        with pytest.raises(AssertionError):
            golden.compare_golden(name, changed, "/ws")


def test_xlsx_non_path_cells_are_strict(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    header = ["file", "path", "error", "vlm_reason"]
    name = "score_manifest_xlsx.json"
    _baseline(tmp_path, monkeypatch, name, [header, ["a.jpg", "<WS>/a.jpg", None, r"a\b"]])
    golden.compare_golden(name, [header, ["a.jpg", r"C:\ws\a.jpg", None, r"a\b"]], r"C:\ws")
    with pytest.raises(AssertionError, match="黄金快照不一致"):
        golden.compare_golden(name, [header, ["a.jpg", r"C:\ws\a.jpg", None, "a/b"]], r"C:\ws")


def test_raw_report_shape_cannot_be_hidden_by_reserialization() -> None:
    pretty = '{\n  "x": "中文"\n}'
    assert golden.read_report(pretty + "\n", cli=True) == {"x": "中文"}
    assert golden.read_report('{"x": "中文"}', compact=True) == {"x": "中文"}
    for bad in [pretty, '{"x": "中文"}\n', '{"x": 1, "x": 2}\n', pretty + "\n\n"]:
        with pytest.raises(AssertionError, match="JSON 报告"):
            golden.read_report(bad, cli=True)


def test_incomplete_inputs_are_never_regenerated(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(golden, "FIXTURES_DIR", tmp_path)
    with pytest.raises(ValueError, match="输入清单不符"):
        golden.fixture_digest()
    assert not list(tmp_path.iterdir())


def test_extended_mcp_snapshot_validates_raw_values(tmp_path: Path) -> None:
    name = "mcp_tool_states.json"
    root = tmp_path.as_posix()
    fp = pending_fingerprint([tmp_path / "gray.jpg"])

    def reports() -> dict[str, Any]:
        data: dict[str, Any] = json.loads(
            (golden.GOLDEN_DIR / name)
            .read_text(encoding="utf-8")
            .replace("<FP>", fp)
            .replace("<WS>", root)
        )
        for tool in ("score_images", "score_uploaded_images"):
            data[f"{tool}.success"]["summary"]["elapsed_ms"] = 17
        for status in ("success", "partial", "blocked"):
            data[f"cleanup_workspace_images.{status}"]["summary"]["fingerprint"] = fp
        return data

    golden.compare_golden(name, reports(), root)
    for case, field, value in [
        ("score_uploaded_images.success", "elapsed_ms", True),
        ("cleanup_workspace_images.success", "fingerprint", pending_fingerprint([])),
        ("cleanup_workspace_images.partial", "elapsed_ms", 2),
        ("restore_workspace_images.success", "manifest", "/outside/file"),
        ("check_invocation.blocked", "confirm_required", False),
    ]:
        data = reports()
        data[case]["summary"][field] = value
        with pytest.raises(AssertionError):
            golden.compare_golden(name, data, root)
    for location in ("message", "details"):
        data = reports()
        blocked = data["cleanup_workspace_images.blocked"]
        if location == "message":
            blocked["message"] = blocked["message"].replace(fp, "deadbeef0000")
        else:
            lines = blocked["details"]["blocked_files"]
            lines[0] = lines[0].replace(fp, "deadbeef0000")
        with pytest.raises(AssertionError):
            golden.compare_golden(name, data, root)
