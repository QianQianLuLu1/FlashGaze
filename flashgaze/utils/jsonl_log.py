"""JSONL 追加写与文件名/哈希工具原语（A8/A9 治理，落盘行为单一真源）。

收敛 ``core/cleanup.py`` 的 ``_DeleteAudit._append`` / ``_sha256_file`` /
``_utc_stamp`` / ``_recycle_target`` 与 ``core/exif_writer.py`` 的
``_append_undo_log`` 等同义实现（方案 §1.4 A8/A9）。

职责边界（方案 §3.1）：
- ``append_jsonl`` 只做「mkdir + 追加写 + OSError → False」——**失败标志、
  每批次/每进程一次的告警抑制、首次成功 INFO 全部留调用方**（两处现状的
  抑制口径不同：cleanup 按实例、exif_writer 按进程，收敛为统一口径属行为
  变更，本期不做；design §2.5 决策）；
- **不定义记录字段 schema**（字段由 cleanup / exif_writer 各自决定，
  CR-10 数据兼容：旧清单仍可被 ``restore`` 读取）；
- ``json.dumps`` 的 ``TypeError``（不可序列化对象）向上传播（0.3 错误
  处理规范：数据缺陷不兜底）；
- ``sha256_file`` 与 ``cleanup._sha256_file`` 逐字同语义（1MB 分块流式、
  失败返回 None best-effort）；
- ``unique_path`` 仅收敛 ``_recycle_target`` 的「已存在追加 .1/.2…」语义；
  ``exporter._resolve_conflict_fast`` 与 ``exif_writer._bak_path`` 的格式
  契约不同（序号后缀格式 / pid+seq 命名），**保持就地不迁移**。

utils 分层纪律：仅标准库；不 import core；不做任何告警/日志输出。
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
