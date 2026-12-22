"""清理和 EXIF 写回共用的 JSONL 追加、时间戳、文件摘要与路径工具。

记录字段和告警由调用方决定。append_jsonl 写入遇到 OSError 返回 False，
JSON 序列化错误向上传播。sha256_file 读取失败返回 None。
"""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

_CHUNK = 1 << 20  # 1MB 分块读取（与 cleanup._sha256_file 现状一致）


def append_jsonl(path: Path, record: dict[str, Any]) -> bool:
    """把一条记录以 JSONL 形式追加落盘（mkdir + open("a") + 单行写）。

    Args:
        path: 目标文件路径（父目录不存在时自动创建）。
        record: 须可被 ``json.dumps(ensure_ascii=False)`` 序列化的记录
            （字段 schema 由调用方决定，本函数不校验字段集合）。

    Returns:
        落盘成功 True；``OSError``（权限/磁盘满等）返回 False。
        ``json.dumps`` 的 ``TypeError`` 向上传播（数据缺陷不兜底）。
        open 失败不产生半行（首行即整行写入失败，文件内容不受影响）。
    """
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
    except OSError:
        return False
    return True


def utc_stamp() -> str:
    """UTC 时间戳（``%Y%m%dT%H%M%SZ``；Windows 文件名安全——不允许 ``:``）。"""
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def sha256_file(path: Path, chunk: int = _CHUNK) -> str | None:
    """计算文件 SHA256（1MB 分块流式）；读取失败返回 None（best-effort）。

    与 ``cleanup._sha256_file`` 逐字同语义：告警由调用方负责。
    """
    digest = hashlib.sha256()
    try:
        with path.open("rb") as f:
            for block in iter(lambda: f.read(chunk), b""):
                digest.update(block)
    except OSError:
        return None
    return digest.hexdigest()


def unique_path(target: Path) -> Path:
    """已存在时追加 ``.1`` / ``.2`` … 序号，绝不覆盖既有文件。

    收敛 ``cleanup._recycle_target`` 的防覆盖语义（回收站落点）；无 IO 副作用
    （仅 exists 探测，与现状一致——窗口期竞争由调用方的删除/改名协议兜底）。
    """
    if not target.exists():
        return target
    i = 1
    while True:
        candidate = target.with_name(f"{target.name}.{i}")
        if not candidate.exists():
            return candidate
        i += 1
