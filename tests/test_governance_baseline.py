"""八份只读治理快照。七条实图用例按平台分流，签名在所有主矩阵环境核对。"""

from __future__ import annotations

import inspect
import json
import os
import shutil
from contextlib import closing
from pathlib import Path
from typing import Any

import pytest
from PIL import Image

from flashgaze.cli.entry import main
from flashgaze.defaults import ENV_MCP_ALLOWED_ROOTS, MAX_IMAGE_PIXELS
from flashgaze.models.schemas import ImageScore
from tests.factories import make_score, write_json
from tests.golden_compare import compare_golden, fixture_files, read_report

pytestmark = pytest.mark.golden


@pytest.fixture(scope="session")
def fixtures_dir() -> list[Path]:
    """覆盖 conftest 的自动生成 fixture，只允许使用已入库的原始图片。"""
    return fixture_files()


@pytest.fixture(scope="module")
def golden_ws(tmp_path_factory: pytest.TempPathFactory, fixtures_dir: list[Path]) -> Path:
    ws = tmp_path_factory.mktemp("golden_ws").resolve()
    for src in fixtures_dir:
        shutil.copy2(src, ws / src.name)
    return ws


@pytest.fixture(autouse=True)
def _clean_env(monkeypatch: pytest.MonkeyPatch) -> None:
    for key in tuple(os.environ):
        if key.startswith("FLASHGAZE_"):
            monkeypatch.delenv(key)
    # image_io 在导入时已读取像素上限，仅删除环境变量无法恢复 Pillow 的全局值。
    monkeypatch.setattr(Image, "MAX_IMAGE_PIXELS", MAX_IMAGE_PIXELS)


def _run_cli(args: list[str], capsys: pytest.CaptureFixture[str]) -> str:
    rc = main(args)
    captured = capsys.readouterr()
    assert rc == 0, f"CLI 退出码 {rc} 非 0，stderr: {captured.err}"
    return captured.out


@pytest.mark.golden_cv
def test_cli_score_json_snapshot(golden_ws: Path, capsys: pytest.CaptureFixture[str]) -> None:
    ws = str(golden_ws)
    out = _run_cli([ws, "--top", "30", "--json", "--no-vlm"], capsys)
    compare_golden("score_json.txt", read_report(out, cli=True), ws)


@pytest.mark.golden_cv
def test_cli_score_csv_snapshot(golden_ws: Path, capsys: pytest.CaptureFixture[str]) -> None:
    ws = str(golden_ws)
    _run_cli([ws, "--top", "30", "--csv", "--no-vlm"], capsys)
    compare_golden("score_manifest.csv", (golden_ws / "flashgaze_result.csv").read_bytes(), ws)


@pytest.mark.golden_cv
def test_cli_score_xlsx_snapshot(golden_ws: Path, capsys: pytest.CaptureFixture[str]) -> None:
    import openpyxl

    ws = str(golden_ws)
    _run_cli([ws, "--top", "30", "--xlsx", "--no-vlm"], capsys)
    path = golden_ws / "flashgaze_result.xlsx"
    with closing(openpyxl.load_workbook(path, read_only=True, data_only=True)) as workbook:
        rows = [
            list(row) for sheet in workbook.worksheets for row in sheet.iter_rows(values_only=True)
        ]
    compare_golden("score_manifest_xlsx.json", rows, ws)


@pytest.mark.golden_cv
def test_cli_cleanup_dry_run_snapshot(golden_ws: Path, capsys: pytest.CaptureFixture[str]) -> None:
    ws = str(golden_ws)
    out = _run_cli(["cleanup", ws, "--dry-run", "--json", "--no-vlm"], capsys)
    compare_golden("cleanup_dry_run.json", read_report(out, cli=True), ws)


class _FakeScorer:
    """确定性评分桩：按路径排序注入 50.0 + i 分数，前 top 张 selected。

    mock 形态与 HybridScorer 对外契约对齐（score_paths 返回已排序已入选的
    list[ImageScore]，phase1_stats 为 dict[str, int]）。
    """

    def __init__(self, fail: Exception | None = None, top: int = 30) -> None:
        self.phase1_stats: dict[str, int] = {}
        self._fail = fail
        self._top = top

    def score_paths(self, images: list[str], progress_callback: object = None) -> list[ImageScore]:
        # progress_callback 形参与 HybridScorer 对外契约对齐（pipeline 薄壳化后
        # score_prepared 显式传该 keyword，桩签名必须兼容；桩忽略进度事件）
        if self._fail is not None:
            raise self._fail
        scored: list[ImageScore] = []
        for i, path in enumerate(sorted(images)):
            scored.append(
                make_score(
                    file=Path(path).name,
                    path=path,
                    score=50.0 + i,
                    selected=i < self._top,
                )
            )
        return scored


class _FakeExporter:
    """导出桩：last_failures 非空触发 M-13 partial 分支。"""

    def __init__(self, config: object) -> None:
        del config
        self.last_failures = [{"file": "x.jpg", "path": "/x.jpg", "error": "simulated"}]
        self.last_expected = 1

    def export_images(self, scored: list[ImageScore], dest_dir: str) -> int:
        del scored, dest_dir
        return 0


def _mcp_four_states(ws: Path, monkeypatch: pytest.MonkeyPatch) -> dict[str, dict[str, Any]]:
    """验证 MCP 工具四态响应（成功 / 失败 / blocked / partial）。

    blocked 场景用 ``force=True + 错误 confirm_fingerprint``（两步确认护栏，
    一张不删）；partial 场景用 FakeExporter 的 last_failures（M-13）。
    """
    import flashgaze.core.pipeline as pipeline_mod
    import flashgaze.mcp_server as mcp_mod

    # P3 薄壳化后 score_images 的评分走 core.pipeline（编排单一真源），
    # mock 点跟随实现下沉（golden 内容不受影响——FakeScorer 输出确定性分数）
    monkeypatch.setattr(pipeline_mod, "make_scorer", lambda config: _FakeScorer(top=30))
    responses: dict[str, dict[str, Any]] = {}

    # a. 成功：score_images（no_vlm 绕开 key 校验）
    raw = mcp_mod.score_images(str(ws), no_vlm=True)
    responses["score_images_success"] = read_report(raw)

    # b. 失败 code=4：评分异常
    monkeypatch.setattr(
        pipeline_mod, "make_scorer", lambda config: _FakeScorer(fail=RuntimeError("boom"))
    )
    raw = mcp_mod.score_images(str(ws), no_vlm=True)
    responses["score_images_error"] = read_report(raw, compact=True)

    # c. 清理从 core.cleanup 取得真实评分，force + 错误指纹触发拦截，一张不删。
    raw = mcp_mod.cleanup_workspace_images(
        str(ws),
        dry_run=False,
        force=True,
        confirm_fingerprint="deadbeef0000",
        no_vlm=True,
    )
    responses["cleanup_blocked"] = read_report(raw, compact=True)

    # d. 部分失败 partial：导出部分失败（M-13）
    # （export 的评分段 P3 薄壳化后同样走 pipeline——mock 点统一为 pipeline_mod）
    monkeypatch.setattr(pipeline_mod, "make_scorer", lambda config: _FakeScorer(top=30))
    monkeypatch.setattr(mcp_mod, "Exporter", _FakeExporter)
    raw = mcp_mod.export_selected_images(str(ws), no_vlm=True)
    responses["export_partial"] = read_report(raw, compact=True)
    return responses


@pytest.mark.golden_cv
def test_mcp_responses_snapshot(golden_ws: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """MCP 六字段四态响应（status/code/message/summary/images/details 键集合）。"""
    monkeypatch.setenv(ENV_MCP_ALLOWED_ROOTS, str(golden_ws))
    responses = _mcp_four_states(golden_ws, monkeypatch)
    # 六字段契约：每态响应的键集合必须恰为六字段（CR-2）
    for name, payload in responses.items():
        assert set(payload) == {"status", "code", "message", "summary", "images", "details"}, (
            f"{name} 响应键集合偏离六字段契约: {sorted(payload)}"
        )
    # 状态语义断言
    assert responses["score_images_success"]["status"] == "success"
    assert responses["score_images_error"]["status"] == "error"
    assert responses["score_images_error"]["code"] == 4
    assert responses["cleanup_blocked"]["status"] == "blocked"
    assert responses["export_partial"]["status"] == "partial"
    assert responses["export_partial"]["code"] == 5

    compare_golden("mcp_responses.json", responses, str(golden_ws))


_MCP_TOOLS = (
    "score_images",
    "score_single_image",
    "export_selected_images",
    "score_uploaded_images",
    "cleanup_workspace_images",
    "restore_workspace_images",
    "review_selection",
    "manage_preferences",
    "check_invocation",
)


def test_mcp_schema_snapshot() -> None:
    """inspect.signature 序列化工具签名（形参名/默认值/注解，CR-2 冻结）。

    注解因 ``from __future__ import annotations`` 全为字符串字面量，跨 Python
    版本（3.10–3.13）稳定；``repr(default)`` 同样确定。FastMCP 以
    inspect.signature 反射生成 JSON Schema，故本快照 diff 为零 == 对外 Schema
    diff 为零。
    """
    import flashgaze.mcp_server as mcp_mod

    assert {tool.name for tool in mcp_mod.mcp._tool_manager.list_tools()} == set(_MCP_TOOLS)
    schema: dict[str, dict[str, dict[str, str]]] = {}
    for tool in _MCP_TOOLS:
        fn = getattr(mcp_mod, tool)
        sig = inspect.signature(fn)
        params: dict[str, dict[str, str]] = {}
        for name, param in sig.parameters.items():
            params[name] = {
                "annotation": str(param.annotation),
                "default": repr(param.default),
                "kind": str(param.kind),
            }
        schema[tool] = params
    compare_golden("mcp_schema.json", schema)


@pytest.mark.golden_cv
def test_webui_report_snapshot(tmp_path: Path, golden_ws: Path) -> None:
    from flashgaze.models.options import ScoringOptions
    from flashgaze.webui.runner import build_json_text, export_manifest, run_scoring

    for name in ("colorful.jpg", "gray.jpg"):
        shutil.copy2(golden_ws / name, tmp_path)
    code, message, result = run_scoring(
        str(tmp_path), options=ScoringOptions(no_vlm=True, workers=1, top=1)
    )
    assert code == 0 and result is not None, message
    preview = read_report(build_json_text(result))
    assert list(preview) == ["status", "code", "summary", "images"]
    output = tmp_path / "report.json"
    ok, message = export_manifest(result, "json", str(output))
    assert ok, message
    download = read_report(output.read_text(encoding="utf-8"))
    # 下载文件没有运行计时，其他字段须与预览逐项相同。
    assert "elapsed_ms" not in download["summary"]
    download["summary"]["elapsed_ms"] = preview["summary"]["elapsed_ms"]
    assert download == preview
    compare_golden("webui_report.json", preview, str(tmp_path))


def _mcp_tool_states(ws: Path, monkeypatch: pytest.MonkeyPatch) -> dict[str, dict[str, Any]]:
    """通过已注册工具的真实入口覆盖可达状态，所有写操作都局限于临时副本。"""
    from flashgaze import mcp_server as server
    from flashgaze.core import cleanup, preflight

    directory = str(ws)
    image = ws / "gray.jpg"
    monkeypatch.setenv(ENV_MCP_ALLOWED_ROOTS, directory)
    # 不同 CI 腿安装的 extras 不同，固定探测结果，保留所有检查项及报告键。
    checks = preflight._capabilities()
    assert all(type(value) is bool for value in checks.values())
    monkeypatch.setattr(preflight, "_capabilities", lambda: dict.fromkeys(checks, True))
    monkeypatch.setattr(Path, "home", classmethod(lambda cls: ws / ".user"))
    raw = {
        "manage_preferences.success": server.manage_preferences("show"),
        "manage_preferences.error": server.manage_preferences("bad"),
        "score_images.success": server.score_images(directory, no_vlm=True, workers=1),
        "score_images.error": server.score_images(directory, top=0),
        "score_single_image.success": server.score_single_image(str(image), no_vlm=True),
        "score_single_image.error": server.score_single_image(str(image)),
        "score_uploaded_images.success": server.score_uploaded_images(
            [str(image)], no_vlm=True, workers=1
        ),
        "score_uploaded_images.error": server.score_uploaded_images([]),
        "check_invocation.success": server.check_invocation(
            "score_images", {"directory": directory, "no_vlm": True, "workers": 1}
        ),
        "check_invocation.error": server.check_invocation("missing", {}),
        "check_invocation.blocked": server.check_invocation(
            "cleanup_workspace_images",
            {"workspace": directory, "no_vlm": True, "workers": 1, "dry_run": False, "force": True},
        ),
        "cleanup_workspace_images.error": server.cleanup_workspace_images(directory, top=0),
        "export_selected_images.error": server.export_selected_images(directory, dest_dir=""),
        "restore_workspace_images.error": server.restore_workspace_images(str(image)),
    }

    review_args = {"directory": directory, "review_id": "golden"}
    first = server.score_images(directory, review_id="golden", fill_top=True, workers=1)
    assert json.loads(first)["summary"]["review"]["revision"] == 1
    raw["review_selection.success"] = server.review_selection(**review_args)
    raw["review_selection.error"] = server.review_selection(
        **review_args, action="reset", revision=2
    )

    def clean(*, dry_run: bool = True, force: bool = False) -> str:
        raw_cleanup = server.cleanup_workspace_images(
            directory, no_vlm=True, workers=1, threshold=100, dry_run=dry_run, force=force
        )

        assert isinstance(raw_cleanup, str)
        return raw_cleanup

    def fail_recycle(batch: Path, rel: Path) -> Path:
        raise OSError("device busy")

    raw["cleanup_workspace_images.success"] = clean()
    with monkeypatch.context() as patch:
        patch.setattr(cleanup, "_recycle_target", fail_recycle)
        raw["cleanup_workspace_images.blocked"] = clean(dry_run=False, force=True)
        raw["cleanup_workspace_images.partial"] = clean(dry_run=False)
    assert image.is_file()
    (ws / "occupied").touch()
    raw["export_selected_images.partial"] = server.export_selected_images(
        directory, dest_dir="occupied", no_vlm=True, workers=1
    )
    raw["export_selected_images.success"] = server.export_selected_images(
        directory, dest_dir="picks", no_vlm=True, workers=1
    )
    assert (ws / "picks" / image.name).read_bytes() == image.read_bytes()

    trash = ws / ".flashgaze_deleted" / "old.jpg"
    trash.parent.mkdir()
    shutil.copy2(image, trash)
    manifest = ws / ".flashgaze_deleted_test.jsonl"
    record = {
        "workspace": directory,
        "original_path": str(ws / "old.jpg"),
        "trash_path": str(trash),
    }
    write_json(manifest, record)
    raw["restore_workspace_images.success"] = server.restore_workspace_images(str(manifest))
    manifest.write_text(manifest.read_text(encoding="utf-8") + "\n{}", encoding="utf-8")
    raw["restore_workspace_images.partial"] = server.restore_workspace_images(str(manifest))
    assert trash.is_file() and not (ws / "old.jpg").exists()

    expected = {f"{tool}.{status}" for tool in _MCP_TOOLS for status in ("success", "error")}
    expected.update(
        {
            "export_selected_images.partial",
            "cleanup_workspace_images.partial",
            "restore_workspace_images.partial",
            "cleanup_workspace_images.blocked",
            "check_invocation.blocked",
        }
    )
    assert raw.keys() == expected
    responses = {}
    for case, text in raw.items():
        tool, status = case.split(".")
        report = read_report(text, compact=status != "success")
        assert report["status"] == status, case
        fields = ["status", "code", "message", "summary", "images", "details"]
        if status == "success" and tool in {"score_images", "score_uploaded_images"}:
            fields.insert(4, fields.pop(2))
        assert list(report) == fields, case
        responses[case] = report
    return responses


@pytest.mark.golden_cv
def test_mcp_tool_states_snapshot(
    tmp_path: Path, golden_ws: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    shutil.copy2(golden_ws / "gray.jpg", tmp_path)
    compare_golden("mcp_tool_states.json", _mcp_tool_states(tmp_path, monkeypatch), str(tmp_path))
