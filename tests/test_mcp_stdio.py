"""使用真实 MCP stdio 会话验证从评分到恢复，无 CLI 业务调用。"""

from __future__ import annotations

import asyncio
import json
import shutil
import sys
from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

import pytest

pytest.importorskip("mcp")

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import get_default_environment, stdio_client
from mcp.types import TextContent, TextResourceContents

from flashgaze.cli.contract import build_contract
from flashgaze.defaults import DEFAULT_EXPORT_DIR, ENV_CONFIG_FILE, ENV_MCP_ALLOWED_ROOTS
from flashgaze.models.schemas import ExitCode
from flashgaze.utils.jsonl_log import sha256_file
from tests.factories import write_json

# CI #47 两个平台都在本会话前的最后一条用例后沉默了 30 分钟。
# 先在服务进程输出线程栈，再由客户端取消整个会话，给 stdio_client 留出回收时间。
_SESSION_TIMEOUT = 90


def test_mcp_stdio_roundtrip(photo_dir: str) -> None:
    """服务端只允许临时目录。真实回收、恢复均限定在测试照片副本内。"""
    asyncio.run(asyncio.wait_for(_roundtrip(Path(photo_dir).resolve()), timeout=_SESSION_TIMEOUT))


@asynccontextmanager
async def _tool_session(
    workspace: Path, config_file: Path | None = None
) -> AsyncIterator[Callable[..., Awaitable[dict[str, Any]]]]:
    script = f"""
import faulthandler
import runpy

faulthandler.dump_traceback_later({_SESSION_TIMEOUT - 10})
runpy.run_module("flashgaze.mcp_server", run_name="__main__", alter_sys=True)
"""
    # 旧版 SDK 将 env 作为完整环境传递，Windows 的 asyncio 启动需要 SYSTEMROOT。
    env = {**get_default_environment(), ENV_MCP_ALLOWED_ROOTS: str(workspace), "PYTHONUTF8": "1"}
    if config_file is not None:
        env[ENV_CONFIG_FILE] = str(config_file)
    server = StdioServerParameters(
        command=sys.executable,
        args=["-c", script],
        env=env,
    )
    async with stdio_client(server) as streams, ClientSession(*streams) as session:
        await session.initialize()
        contract = build_contract()
        response = await session.read_resource(contract["mcp"]["contract"])
        resource = response.contents[0]
        assert isinstance(resource, TextResourceContents)
        assert json.loads(resource.text) == json.loads(json.dumps(contract))
        tools = {t.name: t.inputSchema for t in (await session.list_tools()).tools}
        assert set(tools) == set(contract["mcp"]["tools"])
        for name, schema in tools.items():
            targets = contract["mcp"]["tools"][name]["input"]
            assert schema["required"] == ([targets] if isinstance(targets, str) else targets)
        assert tools["restore_workspace_images"]["properties"]["dry_run"]["default"] is True
        assert tools["export_selected_images"]["properties"]["trust_scored"]["default"] is False
        for name in (
            "score_images",
            "score_uploaded_images",
            "export_selected_images",
            "cleanup_workspace_images",
        ):
            field = tools[name]["properties"]["no_downscale"]
            assert field["type"] == "boolean" and field["default"] is False
        single = tools["score_single_image"]["properties"]["no_downscale"]
        assert single["default"] is None
        assert {item["type"] for item in single["anyOf"]} == {"boolean", "null"}

        async def call(name: str, **kwargs: Any) -> dict[str, Any]:
            result = await session.call_tool(name, kwargs)
            assert not result.isError, result.content
            text = result.content[0]
            assert isinstance(text, TextContent)
            data: dict[str, Any] = json.loads(text.text)
            assert set(data) == set(contract["mcp"]["fields"])
            assert data["code"] in contract["mcp"]["status"][data["status"]]
            return data

        yield call


def test_mcp_stdio_downscale(tmp_path: Path, fixtures_dir: Path) -> None:
    """在独立服务中核对 4K 图片与恰好达到降采样阈值的对照图片。"""
    for name in ("res_4k_landscape.jpg", "res_boundary_2048.jpg"):
        shutil.copy2(fixtures_dir / name, tmp_path)
    config = tmp_path / "settings.json"
    write_json(config, {"no_downscale": True})
    asyncio.run(asyncio.wait_for(_downscale(tmp_path, config), timeout=_SESSION_TIMEOUT))


async def _downscale(workspace: Path, config: Path) -> None:
    async with _tool_session(workspace, config) as call:

        async def scores(**options: bool) -> dict[str, float]:
            data = await call(
                "score_images", directory=str(workspace), workers=1, no_vlm=True, **options
            )
            assert data["code"] == 0 and data["summary"]["total"] == 2
            assert all(row["error"] is None for row in data["images"])
            return {row["file"]: row["score"] for row in data["images"]}

        original = await scores(no_downscale=True)
        reduced = await scores(no_downscale=False)
        large = "res_4k_landscape.jpg"
        assert original[large] != reduced[large]
        assert original["res_boundary_2048.jpg"] == reduced["res_boundary_2048.jpg"]
        assert await scores() == original

        path = str(workspace / large)
        single = await call("score_single_image", image_path=path, no_vlm=True)
        upload = await call("score_uploaded_images", image_paths=[path], workers=1, no_vlm=True)
        for report in (single, upload):
            assert report["code"] == 0
            assert report["images"][0]["score"] == original[large]

        # 用两种实测分数的中点划线，避免将特定 OpenCV 版本的数值写死。
        threshold = (original[large] + reduced[large]) / 2
        expected = sum(score >= threshold for score in original.values())
        args = {"workers": 1, "no_vlm": True, "threshold": threshold}
        export = await call("export_selected_images", directory=str(workspace), move=False, **args)
        assert export["code"] == 0 and export["summary"]["exported"] == expected
        preview = await call(
            "cleanup_workspace_images", workspace=str(workspace), dry_run=True, **args
        )
        assert preview["code"] == 0 and preview["summary"]["pending"] == len(original) - expected
        assert preview["summary"]["delete_manifest"] is None


async def _roundtrip(workspace: Path) -> None:
    contract = build_contract()
    async with _tool_session(workspace) as call:
        directory = str(workspace)
        for name in ("score_images", "export_selected_images"):
            outside = {"directory": str(workspace.parent / "outside"), "no_vlm": True}
            denied = await call(name, **outside)
            preview = await call("check_invocation", tool=name, arguments=outside)
            assert denied["code"] == preview["code"] == ExitCode.PARAM_ERROR
            assert (
                denied["details"]
                == preview["details"]
                == contract["diagnostics"]["invalid_arguments"]
            )
        before = {p.name: sha256_file(p) for p in workspace.iterdir()}
        missing = await call("score_images", directory=directory)
        assert missing["code"] == ExitCode.CONFIG_ERROR
        assert missing["details"] == contract["diagnostics"]["missing_api_key"]
        args = {"directory": directory, "top": 1, "workers": 1, "no_vlm": True}
        check = await call("check_invocation", tool="score_images", arguments=args)
        assert check["code"] == 0
        report = await call("score_images", **args)
        assert report["code"] == 0
        images = report["images"]
        selected = [s["file"] for s in images if s["selected"]]
        assert len(selected) == 1 and len(images) == 4
        reuse = dict(args, scored=images, trust_scored=True)
        export = await call("export_selected_images", **reuse)
        assert export["code"] == 0 and export["summary"]["scored_source"] == "caller"
        assert export["summary"]["exported"] == 1
        copy = workspace / DEFAULT_EXPORT_DIR / selected[0]
        assert copy.is_file() and sha256_file(copy) == before[selected[0]]

        reuse["workspace"] = reuse.pop("directory")
        preview = await call("cleanup_workspace_images", **reuse)
        assert preview["summary"]["pending"] == 2
        assert preview["summary"]["unevaluated"] == 1
        assert preview["summary"]["delete_manifest"] is None
        apply = dict(reuse, dry_run=False, force=True, confirm_fingerprint="stale")
        blocked = await call("cleanup_workspace_images", **apply)
        assert blocked["status"] == "blocked" and blocked["details"]["retryable"] is False
        assert all((workspace / name).is_file() for name in before)
        apply["confirm_fingerprint"] = preview["summary"]["fingerprint"]
        check = await call("check_invocation", tool="cleanup_workspace_images", arguments=apply)
        assert check["code"] == 0 and "fingerprint" in check["details"]["deferred"]
        assert all((workspace / name).is_file() for name in before)
        deleted = await call("cleanup_workspace_images", **apply)
        assert deleted["code"] == 0 and deleted["summary"]["deleted"] == 2
        assert not deleted["summary"]["audit_failed"]
        manifest = deleted["summary"]["delete_manifest"]
        assert Path(manifest).is_file()
        dry = await call("restore_workspace_images", manifest=manifest)
        assert dry["summary"]["pending"] == 2
        assert {p.name for p in workspace.glob("*.jpg")} == {selected[0], "corrupted.jpg"}
        restored = await call("restore_workspace_images", manifest=manifest, dry_run=False)
        assert restored["code"] == 0 and restored["summary"]["restored"] == 2
        assert {p.name: sha256_file(p) for p in workspace.glob("*.jpg")} == before
        assert sha256_file(copy) == before[selected[0]]
        repeated = await call("restore_workspace_images", manifest=manifest, dry_run=False)
        assert repeated["status"] == "partial" and repeated["code"] == ExitCode.EXPORT_ERROR
        assert {row["kind"] for row in repeated["details"]["failed"]} == {"target_exists"}


def test_mcp_stdio_smart_review(tmp_path: Path, fixtures_dir: Path) -> None:
    for name in ("duplicate_a.jpg", "duplicate_b.jpg", "gray.jpg"):
        shutil.copy2(fixtures_dir / name, tmp_path / name)
    asyncio.run(asyncio.wait_for(_review_session(tmp_path), timeout=_SESSION_TIMEOUT))


async def _review_session(workspace: Path) -> None:
    async with _tool_session(workspace) as call:
        args = {"directory": str(workspace), "review_id": "travel"}
        created = await call("score_images", workers=1, smart_select=True, top=2, **args)
        assert created["summary"]["review"]["revision"] == 1
        assert [r["photo_id"] for r in created["images"] if r["selected"]] == [1, 3]
        swap = {**args, "action": "swap", "photo_id": 1, "replace_with": 2, "revision": 1}
        checked = await call("check_invocation", tool="review_selection", arguments=swap)
        assert checked["code"] == 0
        changed = await call("review_selection", **swap)
        assert changed["summary"]["review"]["revision"] == 2
        assert (await call("review_selection", **swap))["code"] == ExitCode.PARAM_ERROR
        written = await call("review_selection", **args, action="export", revision=2)
        assert written["summary"]["export"]["exported"] == 2
        assert {p.name for p in (workspace / DEFAULT_EXPORT_DIR).iterdir()} == {
            "duplicate_b.jpg",
            "gray.jpg",
        }
