"""治理黄金快照基线测试（P0 行为裁判，后续所有阶段的判定依据）。

对 ``tests/fixtures/``（27 张可复现图，RNG_SEED 固定）执行固定的 CLI / MCP 命令
序列，归一化（剔除 ``summary.elapsed_ms``、fixtures 绝对路径 → ``<WS>``、
fingerprint 跨机器不稳定字段）后与 ``tests/golden/`` 下的黄金文件做**逐字节比对**：

1. ``score_json``     — ``flashgaze <ws> --top 30 --json --no-vlm`` 的 stdout JSON；
2. ``score_csv``      — ``--csv`` 落盘的 manifest（utf-8-sig + \\r\\n，路径列归一化）；
3. ``score_xlsx``     — ``--xlsx`` 落盘清单的单元格值（openpyxl 逐格，缺依赖 skip）；
4. ``cleanup_dry_run``— ``flashgaze cleanup <ws> --dry-run --json --no-vlm`` 的
   stdout JSON；``summary.fingerprint`` 不存 golden 值，改做**自洽断言**（测试内以
   ``pending_delete`` 真实路径集合重算 ``pending_fingerprint`` 比对报告值）；
5. ``mcp_responses``  — MCP 工具六字段四态响应（成功 / 失败 code=4 / 护栏拦截
   blocked / 部分失败 partial，mock ``make_scorer`` 注入确定性评分）；
6. ``mcp_schema``     — ``inspect.signature`` 序列化 MCP 工具的签名
   （FastMCP JSON Schema 的反射源；契约 CR-2 要求治理前后 diff 为零）。

归一化只在测试内部实现，不进生产包。golden 再生成入口：环境变量
``REGEN_GOLDEN=1`` 时写盘（仅 P0 基线固化使用；之后治理各阶段必须以既有
golden 为裁判，不允许再生成）。

in-process 调用 ``flashgaze.cli.entry.main([...])`` + ``capsys`` 捕获——stdout 仅
JSON、stderr 仅日志的分工契约（CR-7）由本测试同时守护。
"""

from __future__ import annotations

import inspect
import json
import os
import re
import shutil
import sys
from pathlib import Path
from typing import Any

import pytest

from flashgaze.cli.entry import main
from flashgaze.core.cleanup import pending_fingerprint
from flashgaze.models.schemas import ImageScore

TESTS_DIR = Path(__file__).resolve().parent
GOLDEN_DIR = TESTS_DIR / "golden"
FIXTURES_DIR = TESTS_DIR / "fixtures"

# 需要清除的环境变量：防止本机配置文件 / API key / 并发参数干扰确定性输出
_ENV_KEYS = ("FLASHGAZE_CONFIG_FILE", "FLASHGAZE_API_KEY", "FLASHGAZE_WORKERS")


def _regen_enabled() -> bool:
    return os.environ.get("REGEN_GOLDEN") == "1"


@pytest.fixture(scope="module")
def golden_ws(tmp_path_factory: pytest.TempPathFactory, fixtures_dir: Path) -> Path:
    """全量 fixtures 的临时工作区（module 级共享，避免 27 张图反复复制）。"""
    ws = tmp_path_factory.mktemp("golden_ws")
    for src in fixtures_dir.iterdir():
        if src.is_file():
            shutil.copy2(src, ws / src.name)
    return ws


def _clean_env(monkeypatch: pytest.MonkeyPatch) -> None:
    for key in _ENV_KEYS:
        monkeypatch.delenv(key, raising=False)


def _norm_text(text: str, ws: str) -> str:
    """单字符串归一化：普通单反斜杠形态 + repr 双反斜杠形态一并替换。"""
    ws_doubled = ws.replace("\\", "\\\\") if "\\" in ws else ws
    text = text.replace(ws, "<WS>")
    if ws_doubled != ws:
        text = text.replace(ws_doubled, "<WS>")
    return text


def _normalize(obj: Any, ws: str) -> Any:
    """递归归一化：fixtures 绝对路径 → <WS>（golden 跨机器/跨平台稳定的唯一变换）。

    error 文案中的路径是 ``repr`` 形态（反斜杠翻倍，如 PIL 的
    ``cannot identify image file 'C:\\\\Users\\\\...'``），须与普通单反斜杠
    形态一并替换，否则 tmp 目录编号（pytest-NN）会泄漏进 golden。
    """
    if isinstance(obj, str):
        return _norm_text(obj, ws)
    if isinstance(obj, list):
        return [_normalize(item, ws) for item in obj]
    if isinstance(obj, dict):
        return {key: _normalize(value, ws) for key, value in obj.items()}
    return obj


_SEP_RUN = re.compile(r"\\+")


def _canon_separators(text: str) -> str:
    """把路径分隔符归一为 ``/``：golden 在 Windows 生成（``\\``），POSIX 腿输出 ``/``。

    只抹平分隔符**形态**（1–2 个反斜杠 vs 1 个斜杠），不动数值、字段名、键序、行数
    与行尾——「冻结契约」的裁定对象（分数/入选/字段集合/文案）逐字不变。

    与 `_normalize` 的路径前缀归一互补：后者消掉机器相关的临时目录（``<WS>``），
    本函数消掉 OS 分隔符。二者缺一，POSIX 腿必红：golden 由 Windows 生成，CI run
    48959328497 里 8 条 ubuntu/macOS 腿（py3.10–3.13 × 2 OS）全部报 ``score_json.txt``
    / ``score_manifest.csv`` / ``cleanup_dry_run.json`` / ``mcp_responses.json``
    四份快照不一致，而唯一不含路径字段的 ``mcp_schema.json`` 在全部 12 腿皆绿。

    """
    return _SEP_RUN.sub("/", text)


def _golden_compare(name: str, content: str) -> None:
    """与 golden 文件逐字节比对（REGEN_GOLDEN=1 时写盘而非比对）。

    比对两侧都过分隔符归一：golden 存的是生成机的形态（反斜杠），被测输出跟随
    运行平台（POSIX 为斜杠）。归一在比对入口做、不入 golden 文件，因此 golden
    字节不变，也不需要 ``REGEN_GOLDEN``（P0 之后禁止重生成）。
    """
    golden = GOLDEN_DIR / name
    if _regen_enabled():
        GOLDEN_DIR.mkdir(parents=True, exist_ok=True)
        golden.write_text(content, encoding="utf-8", newline="\n")
        return
    assert golden.exists(), f"golden 文件缺失: {golden}（先以 REGEN_GOLDEN=1 生成）"
    expected = _canon_separators(golden.read_text(encoding="utf-8"))
    content = _canon_separators(content)
    if content != expected:
        import difflib

        diff = list(difflib.unified_diff(expected.splitlines(), content.splitlines(), lineterm=""))[
            :30
        ]
        pytest.fail(f"黄金快照不一致: {name}\n" + "\n".join(diff))


def _run_cli(args: list[str], capsys: pytest.CaptureFixture[str]) -> str:
    """in-process 调用 CLI main()，返回 stdout（stderr 分工契约由调用方断言）。"""
    rc = main(args)
    captured = capsys.readouterr()
    assert rc == 0, f"CLI 退出码 {rc} 非 0，stderr: {captured.err}"
    return captured.out


# ── ① stdout JSON 快照 ─────────────────────────────────


def test_cli_score_json_snapshot(
    golden_ws: Path,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """`--top 30 --json --no-vlm` 的 stdout JSON（剔除 elapsed_ms、路径归一化）。"""
    _clean_env(monkeypatch)
    ws = str(golden_ws.resolve())
    out = _run_cli([ws, "--top", "30", "--json", "--no-vlm"], capsys)
    data = json.loads(out)
    data["summary"].pop("elapsed_ms", None)
    data = _normalize(data, ws)
    content = json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    _golden_compare("score_json.txt", content)


# ── ② CSV manifest 快照 ─────────────────────────────────


def test_cli_score_csv_snapshot(
    golden_ws: Path,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """`--csv` 落盘 manifest（utf-8-sig 编码、路径归一化、行序稳定）。"""
    _clean_env(monkeypatch)
    ws = str(golden_ws.resolve())
    _run_cli([ws, "--top", "30", "--csv", "--no-vlm"], capsys)
    csv_path = golden_ws / "flashgaze_result.csv"
    assert csv_path.exists(), "CSV manifest 未落盘"
    text = csv_path.read_text(encoding="utf-8-sig")
    text = _norm_text(text, ws)
    # 路径列已归一化；行尾 \r\n 属 CSV 写盘契约，保留在 golden 中
    _golden_compare("score_manifest.csv", text)
    # 原始字节必须带 BOM（utf-8-sig 契约）
    raw = csv_path.read_bytes()
    assert raw.startswith(b"\xef\xbb\xbf"), "CSV 缺 utf-8-sig BOM"


# ── ③ XLSX manifest 快照 ────────────────────────────────


def test_cli_score_xlsx_snapshot(
    golden_ws: Path,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """`--xlsx` 落盘清单的单元格值（openpyxl 逐格比对；缺依赖则 skip）。"""
    openpyxl = pytest.importorskip("openpyxl")
    _clean_env(monkeypatch)
    ws = str(golden_ws.resolve())
    _run_cli([ws, "--top", "30", "--xlsx", "--no-vlm"], capsys)
    xlsx_path = golden_ws / "flashgaze_result.xlsx"
    assert xlsx_path.exists(), "XLSX manifest 未落盘"
    workbook = openpyxl.load_workbook(xlsx_path, read_only=True, data_only=True)
    rows: list[list[Any]] = []
    for sheet in workbook.worksheets:
        for row in sheet.iter_rows(values_only=True):
            rows.append([_normalize(cell, ws) for cell in row])
    workbook.close()
    content = json.dumps(rows, ensure_ascii=False, indent=2, sort_keys=False) + "\n"
    _golden_compare("score_manifest_xlsx.json", content)


# ── ④ cleanup dry-run 快照 + fingerprint 自洽 ──────────


def test_cli_cleanup_dry_run_snapshot(
    golden_ws: Path,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """`cleanup --dry-run --json --no-vlm`：fingerprint 自洽 + 归一化 golden 比对。

    治理铁律：cleanup 验证一律 dry-run（本测试不触碰任何真实删除路径）。
    fingerprint 只取决于待删路径集合，是「评分报告入选 == 清理删除集合」口径的
    信任锚——golden 不存其值（跨机器不稳定），由本测试以真实路径集合重算比对。
    """
    _clean_env(monkeypatch)
    ws = str(golden_ws.resolve())
    out = _run_cli(["cleanup", ws, "--dry-run", "--json", "--no-vlm"], capsys)
    data = json.loads(out)
    assert data["summary"]["mode"] == "dry_run", "必须是 dry_run 模式"
    fingerprint = data["summary"].pop("fingerprint", None)
    assert fingerprint is not None, "dry_run 报告缺少 summary.fingerprint"
    # 自洽断言：以报告的 pending_delete 真实路径重算指纹
    pending = data["pending_delete"]
    real_paths = [p.replace("<WS>", ws) if isinstance(p, str) else p for p in pending]
    expected_fp = pending_fingerprint(real_paths)
    assert fingerprint == expected_fp, (
        f"fingerprint 自洽失败: 报告值 {fingerprint} != 重算值 {expected_fp}"
    )
    data["summary"].pop("elapsed_ms", None)
    data = _normalize(data, ws)
    content = json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    _golden_compare("cleanup_dry_run.json", content)


# ── ⑤ MCP 六字段四态响应快照 ───────────────────────────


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
                ImageScore(
                    file=Path(path).name,
                    path=path,
                    sharpness=80.0,
                    exposure=1.0,
                    composition=None,
                    vlm_adjustment=0.0,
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
    """以确定性桩驱动 4 个工具的四态响应（成功 / 失败 / blocked / partial）。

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
    responses["score_images_success"] = json.loads(raw)

    # b. 失败 code=4：评分异常
    monkeypatch.setattr(
        pipeline_mod, "make_scorer", lambda config: _FakeScorer(fail=RuntimeError("boom"))
    )
    raw = mcp_mod.score_images(str(ws), no_vlm=True)
    responses["score_images_error"] = json.loads(raw)

    # c. 护栏拦截 blocked：force + 错误指纹（两步确认，一张不删）
    monkeypatch.setattr(mcp_mod, "make_scorer", lambda config: _FakeScorer(top=30))
    raw = mcp_mod.cleanup_workspace_images(
        str(ws),
        dry_run=False,
        force=True,
        confirm_fingerprint="deadbeef0000",
        no_vlm=True,
    )
    responses["cleanup_blocked"] = json.loads(raw)

    # d. 部分失败 partial：导出部分失败（M-13）
    # （export 的评分段 P3 薄壳化后同样走 pipeline——mock 点统一为 pipeline_mod）
    monkeypatch.setattr(pipeline_mod, "make_scorer", lambda config: _FakeScorer(top=30))
    monkeypatch.setattr(mcp_mod, "Exporter", _FakeExporter)
    raw = mcp_mod.export_selected_images(str(ws), no_vlm=True)
    responses["export_partial"] = json.loads(raw)
    return responses


def test_mcp_responses_snapshot(golden_ws: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """MCP 六字段四态响应（status/code/message/summary/images/details 键集合）。"""
    _clean_env(monkeypatch)
    ws = str(golden_ws.resolve())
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

    # 归一化：路径 → <WS>；fingerprint（路径相关，跨机器不稳定）从各 summary 剔除
    for payload in responses.values():
        summary = payload.get("summary") or {}
        if isinstance(summary, dict):
            summary.pop("fingerprint", None)
    normalized = _normalize(responses, ws)
    content = json.dumps(normalized, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    _golden_compare("mcp_responses.json", content)


# ── ⑥ MCP 工具 Schema 快照（FastMCP 反射源）───────────

_MCP_TOOLS = (
    "score_images",
    "score_single_image",
    "export_selected_images",
    "score_uploaded_images",
    "cleanup_workspace_images",
    "restore_workspace_images",
    "check_invocation",
)


def test_mcp_schema_snapshot() -> None:
    """inspect.signature 序列化工具签名（形参名/顺序/默认值/注解，CR-2 冻结）。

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
    content = json.dumps(schema, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    _golden_compare("mcp_schema.json", content)


# ── ⑦ 比对入口的分隔符归一（守卫非恒绿）────────────────


def test_golden_compare_is_separator_agnostic(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """golden（Windows 反斜杠）与 POSIX 输出（斜杠）等价；值不同仍必须判红。

    反向对照是这条用例的另一半：若归一化顺带吞掉了「值」的差异，第二条断言就会绿，
    那时快照不再具备裁判能力——所以 ``/b.jpg`` 对 ``/a.jpg`` 必须响亮失败。
    """
    monkeypatch.setattr(sys.modules[__name__], "GOLDEN_DIR", tmp_path)
    (tmp_path / "sep.txt").write_text('{"path": "<WS>\\\\a.jpg"}\n', encoding="utf-8")
    # POSIX 腿形态：同一路径、斜杠分隔 → 等价
    _golden_compare("sep.txt", '{"path": "<WS>/a.jpg"}\n')
    # 值不同 → 必须判红（守卫非恒绿）
    with pytest.raises(pytest.fail.Exception):
        _golden_compare("sep.txt", '{"path": "<WS>/b.jpg"}\n')
