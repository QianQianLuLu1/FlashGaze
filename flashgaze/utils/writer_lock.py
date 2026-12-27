"""任务与复选共用的跨进程锁。锁的上级目录须由调用者先校验。"""

from __future__ import annotations

import errno
import sys
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import BinaryIO

LOCK_NAME = "writer.lock"


@contextmanager
def writer_lock(root: Path, *, probe: bool = False) -> Iterator[BinaryIO | None]:
    """进程退出时由系统释放。查询只探测锁，避免依据残留 PID 猜测存活状态。"""
    with (root / LOCK_NAME).open("rb" if probe else "a+b") as stream:
        stream.seek(0)
        try:
            if sys.platform == "win32":
                import msvcrt

                msvcrt.locking(stream.fileno(), msvcrt.LK_NBRLCK if probe else msvcrt.LK_NBLCK, 1)
            else:
                import fcntl

                mode = fcntl.LOCK_SH if probe else fcntl.LOCK_EX
                fcntl.flock(stream.fileno(), mode | fcntl.LOCK_NB)
        except OSError as exc:
            if exc.errno not in (errno.EACCES, errno.EAGAIN, errno.EDEADLK):
                raise
            yield None
        else:
            yield stream
