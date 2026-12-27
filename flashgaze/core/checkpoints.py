"""可中断的本地初筛。暂存技术指标，与宿主观察和最终复选名单分开。"""

from __future__ import annotations

import hashlib
import json
import math
import os
import stat
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Any, TextIO

from flashgaze import __version__
from flashgaze.core.smart_selection import Frame
from flashgaze.defaults import SCORE_TASK_DIR_NAME
from flashgaze.models.schemas import ImageScore
from flashgaze.utils.writer_lock import LOCK_NAME, writer_lock

_LIMIT = 4096


class PendingBatch(RuntimeError):
    def __init__(self, completed: int, total: int):
        super().__init__("本批已保存，重复同一命令继续")
        self.completed = completed
        self.total = total


def _state(score: ImageScore, frame: Frame | None) -> dict[str, Any]:
    if score.error or frame is None:
        return {"error": True}
    return {
        "metrics": [score.sharpness, score.exposure, score.composition, score.color],
        "signature": frame.signature,
        "thumb": frame.thumb.hex(),
        "aspect": frame.aspect,
        "captured": frame.captured,
        "date": frame.capture_date,
        "defects": list(frame.defects),
    }


def _number(n: Any) -> bool:
    return type(n) in (float, int) and math.isfinite(n)


def _restore(path: str, state: dict[str, Any]) -> tuple[ImageScore, Frame | None]:
    """不从缓存接收路径、编号、文件操作或最终入选状态。"""
    if state.get("error") is True:
        return ImageScore(Path(path).name, path, 0, 0, None, 0, 0, error="图片无法评分"), None
    values = state["metrics"]
    stamp, day = state["captured"], state["date"]
    thumb = bytes.fromhex(state["thumb"])
    if (
        not isinstance(values, list)
        or len(values) != 4
        or not all(_number(n) and 0 <= n <= 100 for n in values)
        or type(state["signature"]) is not int
        or not 0 <= state["signature"] < 2**64
        or len(thumb) != 432
        or not _number(state["aspect"])
        or state["aspect"] <= 0
        or stamp is not None
        and not _number(stamp)
        or not isinstance(day, str)
        or (day and date.fromisoformat(day).isoformat() != day)
        or not isinstance(state["defects"], list)
        or not all(isinstance(v, str) for v in state["defects"])
    ):
        raise ValueError("初筛缓存无效")
    sharp, exposure, composition, color = values
    row = ImageScore(
        Path(path).name,
        path,
        sharp,
        exposure,
        composition,
        0,
        round((sharp + exposure) / 2, 2),
        color=color,
    )
    return row, Frame(
        state["signature"],
        thumb,
        state["aspect"],
        stamp,
        capture_date=day,
        defects=tuple(state["defects"]),
    )


@dataclass
class Cache:
    stream: TextIO | None = None
    records: dict[str, dict[str, Any]] = field(default_factory=dict)

    def read(self, key: str, path: str) -> tuple[ImageScore, Frame | None] | None:
        if key in self.records:
            try:
                return _restore(path, self.records[key])
            except (AttributeError, KeyError, ValueError, TypeError, OverflowError):
                pass
        return None

    def remember(self, key: str, row: ImageScore, frame: Frame | None) -> None:
        if self.stream is None:
            return
        record = _state(row, frame)
        self.records[key] = record
        data = json.dumps([__version__, key, record], ensure_ascii=True, allow_nan=False)
        checksum = hashlib.sha256(data.encode()).hexdigest()
        self.stream.write(checksum + " " + data + "\n")
        self.stream.flush()


def _read(path: Path) -> dict[str, dict[str, Any]]:
    records = {}
    if path.is_file():
        with path.open("rb") as raw:
            while line := raw.readline(_LIMIT):
                try:
                    checksum, body = line.rstrip(b"\r\n").split(b" ", 1)
                    if hashlib.sha256(body).hexdigest().encode() != checksum:
                        continue
                    version, key, record = json.loads(body)
                    if version == __version__ and isinstance(key, str) and isinstance(record, dict):
                        records[key] = record
                except (ValueError, TypeError, RecursionError):
                    continue
    return records


@contextmanager
def checkpoint(ws: Path, review_id: str, active: bool) -> Iterator[Cache]:
    """调用者已通过 check_new_review 校验 ID。中断时保留已完整提交的行。"""
    root = ws / SCORE_TASK_DIR_NAME / f".local-{review_id}"
    path = root / "metrics.jsonl"
    if not active and not path.exists():
        yield Cache()
        return
    if root.resolve() != root:
        raise ValueError("初筛缓存目录不可重定向")
    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    for p in (path, root / LOCK_NAME):
        try:
            info = p.lstat()
        except FileNotFoundError:
            continue
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
            raise ValueError("初筛缓存文件不可链接或重定向")
    with writer_lock(root) as writer:
        if writer is None:
            raise ValueError("同一相册正在进行初筛，请稍后重试")
        records = _read(path)
        with open(
            path,
            "a",
            encoding="ascii",
            newline="\n",
            opener=lambda p, flags: os.open(p, flags, 0o600),
        ) as stream:
            # 单独换行可隔离上次断电被截断的最后一条。
            stream.write("\n")
            yield Cache(stream, records)
        # 只有整份名单成功原子提交后才移除该次缓存。
        path.unlink(missing_ok=True)
