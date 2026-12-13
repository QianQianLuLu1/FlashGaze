"""CLI 可恢复评分。单写者持锁，按扫描顺序将每一张的结果和进度一起提交。"""

from __future__ import annotations

import errno
import hashlib
import json
import os
import re
import sqlite3
import stat
import sys
import time
from collections import Counter
from collections.abc import Iterator
from contextlib import closing, contextmanager
from dataclasses import asdict, dataclass, fields
from pathlib import Path, PureWindowsPath
from tempfile import TemporaryDirectory
from typing import Any, BinaryIO

from flashgaze import __version__
from flashgaze.core.cv_engine import BrisqueIntegrityError
from flashgaze.core.exporter import Exporter
from flashgaze.core.pipeline import ProgressCallback, TaskScorer, prepare, summary_extras
from flashgaze.defaults import SCORE_TASK_DIR_NAME, SCORE_TASK_ID_PATTERN
from flashgaze.models.schemas import Config, ImageScore
from flashgaze.utils.atomic_write import atomic_write_text
from flashgaze.utils.image_io import max_image_pixels
from flashgaze.utils.jsonl_log import sha256_file
from flashgaze.utils.paths import is_within_resolved, resolve_within

_FORMAT = 1
_DATABASE = "task.sqlite3"
_LOCK = "writer.lock"


class TaskConflict(Exception):
    """任务标识、状态、输入或配置与请求不匹配。"""


class TaskConfigError(Exception):
    """任务无法装配评分器。"""


class TaskScoringError(Exception):
    """任务评分或全量后处理异常。"""


class NoTaskImages(Exception):
    """新任务没有可处理的图片。"""


def _task_dir(workspace: Path, task: str) -> Path:
    if not re.fullmatch(SCORE_TASK_ID_PATTERN, task) or PureWindowsPath(task).is_reserved():
        raise TaskConflict("任务 ID 仅允许 1–64 位英文字母、数字、下划线、连字符，禁止保留名")
    root = workspace / SCORE_TASK_DIR_NAME / task
    resolved = resolve_within(root, workspace)
    if resolved != root or not is_within_resolved(resolved, workspace):
        raise TaskConflict("任务目录含路径重定向或越出工作空间")
    # SQLite 的同名辅助文件也必须留在任务目录；不得跟随预置链接写入其他文件。
    for name in (
        _LOCK,
        _DATABASE,
        *(_DATABASE + s for s in ("-journal", "-wal", "-shm")),
        "report.json",
    ):
        # -journal 在每次提交后消失，避免多次 stat 之间的竞态。
        try:
            info = (root / name).lstat()
        except FileNotFoundError:
            continue
        if not stat.S_ISREG(info.st_mode) or info.st_nlink > 1:
            raise TaskConflict(f"任务文件路径不安全: {name}")
    return root


@contextmanager
def _writer_lock(root: Path, *, probe: bool = False) -> Iterator[BinaryIO | None]:
    """进程退出时由系统释放。查询只探测锁，避免依据残留 PID 猜测存活状态。"""
    with (root / _LOCK).open("rb" if probe else "a+b") as stream:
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


def _digest(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _fingerprint(config: Config, images: list[str], task: str) -> str:
    # 浅取最终装配值；MappingProxyType 不支持 asdict 的递归 deepcopy。
    options = {
        f.name: getattr(config, f.name)
        for f in fields(config)
        if f.name not in {"api_key", "verbose", "workers", "output_json", "directory"}
    }
    options["weights"] = dict(config.weights)
    if config.plugin_dir:
        options["plugin_dir"] = str(Path(config.plugin_dir).resolve())
    hashes = []
    for path in images:
        digest = sha256_file(Path(path))
        if digest is None:
            raise OSError(f"无法读取输入图片: {path}")
        hashes.append((path, digest))
    data = [
        __version__,
        task,
        str(Path(config.directory).resolve()),
        max_image_pixels(),
        options,
        hashes,
    ]
    return _digest(json.dumps(data, sort_keys=True, ensure_ascii=False))


def _create(path: Path, fingerprint: str, images: list[str]) -> None:
    # 只发布已经完成初始化的数据库。初始化时中断可沿用原 ID 重试。
    with TemporaryDirectory(dir=path.parent) as tmp:
        staged = Path(tmp) / _DATABASE
        with closing(sqlite3.connect(staged)) as db, db:
            db.execute(f"PRAGMA user_version = {_FORMAT}")
            db.execute(
                "CREATE TABLE task (fingerprint TEXT, paths TEXT, state TEXT, completed INTEGER, "
                "pending INTEGER, report TEXT, report_hash TEXT)"
            )
            db.execute(
                "INSERT INTO task VALUES (?, ?, 'running', 0, NULL, NULL, NULL)",
                (fingerprint, json.dumps(images, ensure_ascii=False)),
            )
            db.execute("CREATE TABLE units (idx INTEGER PRIMARY KEY, data TEXT, checksum TEXT)")
        os.replace(staged, path)


@dataclass
class _Unit:
    score: ImageScore
    elapsed_ms: int
    stats: dict[str, int]
    outcome: bool | None


def _commit(db: sqlite3.Connection, index: int, unit: _Unit) -> None:
    data = json.dumps(asdict(unit), ensure_ascii=False, allow_nan=False)
    with db:
        db.execute("INSERT INTO units VALUES (?, ?, ?)", (index, data, _digest(data)))
        db.execute("UPDATE task SET completed=?, pending=NULL", (index,))


def _load(db: sqlite3.Connection) -> tuple[sqlite3.Row, list[str], list[_Unit]]:
    """同一个读事务内校验连续前缀。记录缺失、损坏一律拒绝，不能视为待评分。"""
    db.row_factory = sqlite3.Row
    with db:
        db.execute("BEGIN")
        if db.execute("PRAGMA user_version").fetchone()[0] != _FORMAT:
            raise OSError("无法读取此版本的评分任务")
        row = db.execute("SELECT * FROM task").fetchone()
        if row is None:
            raise OSError("任务清单缺失")
        units = []
        try:
            images = json.loads(row["paths"])
            if (
                not isinstance(images, list)
                or not images
                or not all(isinstance(p, str) for p in images)
            ):
                raise ValueError
            for index, (idx, data, checksum) in enumerate(
                db.execute("SELECT idx, data, checksum FROM units ORDER BY idx"), 1
            ):
                if index != idx or not isinstance(data, str) or checksum != _digest(data):
                    raise ValueError
                record = json.loads(data)
                score = ImageScore(**record.pop("score"))
                if score.path != images[index - 1] or score.file != Path(score.path).name:
                    raise ValueError
                units.append(_Unit(score=score, **record))
            if row["completed"] != len(units) or row["state"] not in {
                "running",
                "paused",
                "failed",
                "completed",
            }:
                raise ValueError
            if row["pending"] is not None and not (row["pending"] == len(units) + 1 <= len(images)):
                raise ValueError
            report = row["report"]
            if report is not None:
                if (
                    len(units) != len(images)
                    or not isinstance(report, str)
                    or _digest(report) != row["report_hash"]
                ):
                    raise ValueError
            elif row["state"] == "completed":
                raise ValueError
        except (IndexError, KeyError, TypeError, ValueError, AttributeError) as exc:
            raise OSError("评分任务记录损坏或不完整，已停止") from exc
    return row, images, units


def _status(task: str, state: str, total: int, units: list[_Unit]) -> dict[str, Any]:
    return {
        "task": task,
        "state": state,
        "total": total,
        "completed": len(units),
        "errors": sum(bool(u.score.error) for u in units),
        "vlm_degraded": sum(bool(u.score.vlm_error) for u in units),
    }


def task_database(directory: str, task: str, *, query: bool) -> Path:
    """校验任务路径，预检只读文件元数据，避免打开 SQLite 触发崩溃恢复。"""
    root = _task_dir(Path(directory).resolve(), task)
    if query and not (root / _LOCK).is_file():
        raise TaskConflict("任务不存在")
    return root / _DATABASE


def read_task(directory: str, task: str, *, result: bool) -> dict[str, Any]:
    """只读查询不扫描、不加载 Config 或评分器。未完成时不发布局部入选标记。"""
    path = task_database(directory, task, query=True)
    root = path.parent
    if not path.exists():
        with _writer_lock(root, probe=True) as lock:
            if lock is None:
                return _status(task, "running", 0, [])
            if (root / _LOCK).stat().st_size:
                raise OSError("任务数据库缺失")
        raise TaskConflict("任务尚未初始化")
    # 强杀可能遗留热回滚日志，SQLite 须先回滚未提交页。禁止建库及业务写入。
    mode = "rw" if (root / (_DATABASE + "-journal")).exists() else "ro"
    with closing(sqlite3.connect(path.as_uri() + "?mode=" + mode, uri=True)) as db:
        db.execute("PRAGMA query_only=ON")
        row, images, units = _load(db)
    state = row["state"]
    if state == "completed" and result:
        report: dict[str, Any] = json.loads(row["report"])
        return report
    if state == "running" or row["pending"] is not None:
        with _writer_lock(root, probe=True) as lock:
            if lock is None:
                state = "running"
            else:
                state = "uncertain" if row["pending"] is not None else "interrupted"
    status = _status(task, state, len(images), units)
    if state == "uncertain":
        status["uncertain_index"] = row["pending"]
    if result:
        status["images"] = [
            {k: v for k, v in asdict(u.score).items() if k not in {"selected", "deduped"}}
            for u in units
        ]
    return status


def _final_report(scorer: TaskScorer, config: Config, units: list[_Unit]) -> str:
    scored = [unit.score for unit in units]
    stats: Counter[str] = Counter()
    for unit in units:
        stats.update(unit.stats)
    scorer.finalize(scored)
    report = Exporter.build_report(
        scored,
        elapsed_ms=sum(unit.elapsed_ms for unit in units),
        phase1_stats=dict(stats),
        **(summary_extras(config) or {}),
    )
    return Exporter.dump_report_text(report)


def _execute(
    db: sqlite3.Connection,
    config: Config,
    images: list[str],
    units: list[_Unit],
    budget: float | None,
    progress_callback: ProgressCallback,
) -> str | None:
    try:
        scorer = TaskScorer(config)
    except BrisqueIntegrityError:
        raise
    except Exception as exc:
        raise TaskConfigError(str(exc)) from exc
    for unit in units:
        scorer.replay(unit.outcome)
    # Python 3.10–3.12 的 Windows monotonic 分辨率约 16ms，短预算使用高精度单调钟。
    start = time.perf_counter()
    for index in range(len(units) + 1, len(images) + 1):
        # 在进入可能收费的单图调用前持久化意图。即使落盘失败或进程被强杀，
        # 下次也不会把这张图误判为从未尝试过。
        if scorer.uses_vlm:
            with db:
                db.execute("UPDATE task SET pending=?", (index,))
        path = images[index - 1]
        try:
            unit = _Unit(*scorer.score(path))
        except BrisqueIntegrityError:
            raise
        except Exception as exc:
            raise TaskScoringError(str(exc)) from exc
        if unit.score.path != path:
            raise TaskScoringError("评分结果路径与任务清单不符")
        _commit(db, index, unit)
        units.append(unit)
        progress_callback(index, len(images))
        # 单图 score_paths 会重置串行看门狗预算。首次挂起即交还控制权，
        # 由进程退出回收挂起线程，避免在同一进程反复泄漏。
        expired = budget is not None and time.perf_counter() - start >= budget
        if index < len(images) and (expired or unit.stats.get("timed_out", 0)):
            return None
    try:
        return _final_report(scorer, config, units)
    except Exception as exc:
        raise TaskScoringError(str(exc)) from exc


def run_task(
    config: Config,
    task: str,
    *,
    budget: float | None,
    retry_uncertain: int | None,
    progress_callback: ProgressCallback,
) -> dict[str, Any]:
    """同名任务校验通过才续跑。一次仅允许一个进程写入，查询可同时进行。"""
    workspace = Path(config.directory).resolve()
    root = _task_dir(workspace, task)
    if not workspace.is_dir():
        raise NoTaskImages(config.directory)
    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    path = root / _DATABASE
    with _writer_lock(root) as lock:
        if lock is None:
            raise TaskConflict("该任务正在执行")
        initialized = os.fstat(lock.fileno()).st_size > 0
        if not path.exists() and (initialized or (root / "report.json").exists()):
            raise OSError("任务数据库缺失")
        images = prepare(config.directory, config).images
        if not images and not path.exists():
            raise NoTaskImages(config.directory)
        fingerprint = _fingerprint(config, images, task)
        if not path.exists():
            if retry_uncertain is not None:
                raise TaskConflict("新任务没有待确认单元")
            if not config.no_vlm and not config.api_key:
                raise TaskConfigError("未配置 API Key")
            _create(path, fingerprint, images)
        # 锁文件只存初始化标记。部分任务的数据库丢失时禁止从头计费。
        if not initialized:
            lock.write(b"1")
            lock.flush()
            os.fsync(lock.fileno())
        with closing(sqlite3.connect(path.as_uri() + "?mode=rw", uri=True)) as db:
            row, paths, units = _load(db)
            if fingerprint != row["fingerprint"] or images != paths:
                raise TaskConflict("输入图片或评分配置与任务不一致，请恢复原输入和配置或使用新 ID")
            if row["pending"] != retry_uncertain:
                if row["pending"] is not None:
                    raise TaskConflict(
                        f"第 {row['pending']} 张的 VLM 请求可能已计费，确认风险后可使用 "
                        f"--task-retry-uncertain {row['pending']}"
                    )
                raise TaskConflict("该任务没有待确认单元")
            if row["state"] == "completed":
                return _status(task, "completed", len(images), units)
            if not config.no_vlm and not config.api_key and row["report"] is None:
                raise TaskConfigError("未配置 API Key")
            with db:
                db.execute("UPDATE task SET state='running'")
            try:
                text = row["report"]
                if text is None:
                    text = _execute(db, config, images, units, budget, progress_callback)
                    if text is None:
                        with db:
                            db.execute("UPDATE task SET state='paused'")
                        return _status(task, "paused", len(images), units)
                    # 汇总成功后先保存报告，文件发布失败重试时无需再跑插件。
                    with db:
                        db.execute("UPDATE task SET report=?, report_hash=?", (text, _digest(text)))
                atomic_write_text(root / "report.json", text, mode=0o600)
                with db:
                    db.execute("UPDATE task SET state='completed'")
            except Exception:
                with db:
                    db.execute("UPDATE task SET state='failed'")
                raise
            return _status(task, "completed", len(images), units)
