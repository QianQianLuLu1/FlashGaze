"""三入口契约测试门控（F-02 + A12 旋钮契约声明式校验）。

以 `knobs_for(entry)` 为唯一契约源，断言 CLI / WebUI / MCP 三入口各自暴露的
评分旋钮集合等于 `knobs_for(entry)`。任一入口漏接或多接旋钮，测试即失败
（漏接旋钮 = 构建失败；多接 = 未声明的配置面漂移）。

MCP 入口的「缺旋钮」单向断言见 tests/test_mcp_server.py::
TestAllMcpToolsExposeMcpKnobs；本文件补 A12 双向差集断言
（多接检测 + 白名单声明）。
"""

from __future__ import annotations

import argparse
import inspect
from typing import Any

import pytest

from flashgaze.cli.contract import build_contract
from flashgaze.cli.parser import CLIParser
from flashgaze.models.options import (
    ENTRY_CLI,
    ENTRY_MCP,
    ENTRY_WEBUI,
    knobs_for,
)

# 只排除已知的非评分参数。子解析器没有顶层 command，但注册了 help 和 version。
_CLI_COMMON = {
    "directory",
    "config_file",
    "api_key_file",
    "output_json",
    "output_path",
    "force",
    "verbose",
    "help",
    "version",
}
_CLI_NON_SCORING = {
    "score": _CLI_COMMON
    | {
        "review_id",
        "enable_vlm",
        "task",
        "task_status",
        "task_result",
        "task_budget",
        "task_retry_uncertain",
        "output_csv",
        "csv_output_path",
        "output_xlsx",
        "xlsx_output_path",
        "export",
        "export_dir",
        "move",
        "exif",
        "no_exif_backup",
    },
    "cleanup": _CLI_COMMON | {"dry_run", "apply", "confirm_fingerprint", "no_recycle"},
}


_CURATION = {"balance", "classify", "detect_defects", "group_people", "personalize", "preset"}


def _assert_cli_knobs(command: str) -> None:
    # properties 直接来自 argparse 注册的 dest，含默认不写入 Namespace 的选项。
    # test_invocation_contract 另行逐字段核对它与真实解析器的对应关系。
    schema = build_contract()["cli"]["commands"][command]["inputSchema"]
    provided = set(schema["properties"]) - _CLI_NON_SCORING[command]
    expected = knobs_for(ENTRY_CLI)
    if command == "cleanup":
        expected -= {"enable_plugins", "plugin_dir"} | _CURATION
    missing = sorted(expected - provided)
    unexpected = sorted(provided - expected)
    assert not missing and not unexpected, (
        f"{command} 缺少评分参数 {missing}，出现未声明参数 {unexpected}"
    )


@pytest.mark.parametrize("command", ["score", "cleanup"])
def test_cli_exposes_exactly_cli_knobs(command: str) -> None:
    _assert_cli_knobs(command)


@pytest.mark.parametrize("command", ["score", "cleanup"])
@pytest.mark.parametrize(
    ("remove_weights", "add_extra"),
    [
        pytest.param(True, False, id="remove"),
        pytest.param(False, True, id="add"),
        pytest.param(True, True, id="replace"),
    ],
)
def test_cli_rejects_registration_drift(
    monkeypatch: pytest.MonkeyPatch, command: str, remove_weights: bool, add_extra: bool
) -> None:
    """在 argparse 注册时引入偏差，先用真实解析确认反例生效。"""
    register = argparse.ArgumentParser.add_argument

    def altered(
        parser: argparse.ArgumentParser, *flags: str, **kwargs: Any
    ) -> argparse.Action | None:
        if "--weights" in flags and parser.prog.endswith(f" {command}"):
            if add_extra:
                # 未传时不出现在 Namespace 中，单查默认解析结果会漏检。
                register(parser, "--extra-knob", action="store_true", default=argparse.SUPPRESS)
            if remove_weights:
                return None
        return register(parser, *flags, **kwargs)

    monkeypatch.setattr(argparse.ArgumentParser, "add_argument", altered)
    argv = [command, "."]
    if add_extra:
        argv.append("--extra-knob")
    fields = vars(CLIParser().parse_namespace(argv))
    assert ("weights" not in fields) is remove_weights
    assert ("extra_knob" in fields) is add_extra
    with pytest.raises(AssertionError) as exc:
        _assert_cli_knobs(command)
    message = str(exc.value)
    assert command in message
    assert ("weights" in message) is remove_weights
    assert ("extra_knob" in message) is add_extra


@pytest.mark.parametrize("command", ["score", "cleanup"])
def test_cli_weights_json(command: str) -> None:
    config = CLIParser().parse([command, ".", "--weights", '{"sharpness":3,"exposure":1}'])
    assert config.weights == {"sharpness": 0.75, "exposure": 0.25}


def test_webui_exposes_exactly_webui_knobs() -> None:
    """WebUI 表单适配器（_options_from_inputs）产出的旋钮必须等于 knobs_for(webui)。"""
    pytest.importorskip("gradio")
    from flashgaze.webui.app import _options_from_inputs

    expected = set(knobs_for(ENTRY_WEBUI))
    # 全部传真值，确保 knob 集合（而非被 None 折叠的子集）完整暴露
    opts = _options_from_inputs(
        True,
        True,
        "auto",
        True,
        True,
        True,
        True,
        True,
        True,
        True,
        8,
        "qwen",
        2,
        "k",
        "b",
        "m",
        {"sharpness": 0.5},
    )
    exposed = set(opts.to_config_kwargs().keys())
    assert exposed == expected


# ── A12：MCP 工具双向差集（多接检测 + 白名单声明）─────────────

# 作用对象与非评分旋钮的声明式白名单（params - knobs 的合法残差）：
# 工具各自的作用对象参数（directory/workspace/image_path/image_paths/dest_dir）
# 与操作语义参数（move/dry_run/scored/trust_scored/force/confirm_fingerprint/recycle）
# 不属于评分旋钮，逐工具显式声明；新增非旋钮形参必须同步本白名单（否则判红）。
# scored 旋钮子集豁免：score_single_image 刻意不暴露 top/threshold/workers/dedup
# （单图模式无批量语义，见其 docstring「单图模式无 top/threshold/workers/dedup」）。
_MCP_TOOL_DECL: dict[str, tuple[set[str], set[str]]] = {
    "score_images": (set(), {"directory", "review_id"}),
    "score_single_image": (
        {"dedup", "threshold", "top", "workers", "fill_top", "smart_select"} | _CURATION,
        {"image_path"},
    ),
    "score_uploaded_images": (set(), {"image_paths"}),
    "export_selected_images": (set(), {"directory", "dest_dir", "move", "scored", "trust_scored"}),
    "review_selection": (
        set(knobs_for(ENTRY_MCP)),
        {"directory", "review_id", "action", "photo_id", "replace_with", "revision", "dest_dir"},
    ),
    "restore_workspace_images": (set(knobs_for(ENTRY_MCP)), {"manifest", "dry_run"}),
    "check_invocation": (set(knobs_for(ENTRY_MCP)), {"tool", "arguments"}),
    "manage_preferences": (set(knobs_for(ENTRY_MCP)), {"action"}),
    "cleanup_workspace_images": (
        _CURATION,
        {
            "workspace",
            "dry_run",
            "scored",
            "trust_scored",
            "force",
            "confirm_fingerprint",
            "recycle",
        },
    ),
}

_MCP_TOOLS_PARAM = (
    ("score_images", "flashgaze.mcp_server", "score_images"),
    ("score_single_image", "flashgaze.mcp_server", "score_single_image"),
    ("export_selected_images", "flashgaze.mcp_server", "export_selected_images"),
    ("score_uploaded_images", "flashgaze.mcp_server", "score_uploaded_images"),
    ("cleanup_workspace_images", "flashgaze.mcp_server", "cleanup_workspace_images"),
    ("review_selection", "flashgaze.mcp_server", "review_selection"),
    ("manage_preferences", "flashgaze.mcp_server", "manage_preferences"),
    ("restore_workspace_images", "flashgaze.mcp_server", "restore_workspace_images"),
    ("check_invocation", "flashgaze.mcp_server", "check_invocation"),
)


@pytest.mark.parametrize(
    ("tool_name", "module_name", "fn_name"),
    _MCP_TOOLS_PARAM,
)
def test_mcp_tool_params_exact_knobs_plus_whitelist(
    tool_name: str, module_name: str, fn_name: str
) -> None:
    """A12 双向差集：MCP 工具形参 == (knobs_for(mcp) - 豁免) ∪ 白名单。

    漏接与多接均判红。knobs_for(ENTRY_MCP) 是唯一数据源（options.py 的
    entries 声明，只读反射）；每工具的旋钮子集豁免（如 score_single_image
    的批量旋钮）与作用对象白名单逐工具显式声明。FastMCP 的 JSON Schema
    即 inspect.signature 的产物——本断言与 test_governance_baseline.py
    的 Schema 快照互为纵深（快照锁字节，本断言锁语义）。
    """
    pytest.importorskip("mcp")
    import importlib

    fn = getattr(importlib.import_module(module_name), fn_name)
    params = set(inspect.signature(fn).parameters)
    knob_exemptions, whitelist = _MCP_TOOL_DECL[tool_name]
    knobs = set(knobs_for(ENTRY_MCP)) - knob_exemptions

    missing = knobs - params
    assert not missing, f"{tool_name} 签名缺少声明的 MCP 旋钮: {sorted(missing)}"

    unexpected = params - knobs - whitelist
    assert not unexpected, (
        f"{tool_name} 签名出现未声明形参（既非评分旋钮也非白名单作用对象）: "
        f"{sorted(unexpected)}——若为新增非旋钮参数，请同步 _MCP_TOOL_DECL"
    )
