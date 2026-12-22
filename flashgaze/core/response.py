"""CLI 预检和 MCP 工具的六字段响应。仅组装数据，由入口决定状态与排版。"""

from __future__ import annotations

from typing import Any

from flashgaze.models.schemas import ExitCode


def response(
    *,
    status: str = "success",
    code: int = ExitCode.SUCCESS,
    message: str | None = None,
    summary: dict[str, Any] | None = None,
    images: list[dict[str, Any]] | None = None,
    details: dict[str, Any] | None = None,
    batch: bool = False,
) -> dict[str, Any]:
    """保留既有字段顺序。批量评分沿用 Exporter 报告前四个字段。"""
    payload: dict[str, Any] = {"status": status, "code": int(code)}
    if not batch:
        payload["message"] = message
    payload["summary"] = summary if summary is not None else {}
    payload["images"] = images
    if batch:
        payload["message"] = message
    payload["details"] = details
    return payload
