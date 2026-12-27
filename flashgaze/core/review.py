"""照片目录中的复选记录。CLI、MCP 和网页始终使用同一份已保存的决策。"""

from __future__ import annotations

import hashlib
import json
import math
import os
import re
import stat
import uuid
from collections.abc import Iterable, Iterator, Mapping
from contextlib import ExitStack, contextmanager
from dataclasses import asdict, dataclass, field, replace
from datetime import date
from pathlib import Path, PureWindowsPath
from tempfile import TemporaryDirectory, gettempdir
from typing import Any

from flashgaze.core.annotations import check_match, validate_vision
from flashgaze.core.exporter import Exporter, ExportOutcome
from flashgaze.core.preferences import update_preferences
from flashgaze.core.presets import arrange
from flashgaze.core.response import response
from flashgaze.core.smart_selection import numbered
from flashgaze.defaults import (
    CONTENT_TAGS,
    DEFAULT_EXPORT_DIR,
    PRESETS,
    REVIEW_ACTIONS,
    REVIEW_FOLDER,
    SCORE_TASK_ID_PATTERN,
    SUPPORTED_EXTENSIONS,
)
from flashgaze.models.schemas import Config, ExitCode, ImageScore, SelectionScore
from flashgaze.utils.atomic_write import atomic_write_text
from flashgaze.utils.jsonl_log import sha256_file
from flashgaze.utils.paths import is_within_resolved
from flashgaze.utils.writer_lock import LOCK_NAME, writer_lock

_FILENAME = "review.json"


class ReviewError(ValueError):
    """不合法或已过时的复选请求。"""


@dataclass(frozen=True)
class _Decision:
    photo_id: int
    selected: bool
    deduped: bool
    manual: str

    @classmethod
    def capture(cls, photo: SelectionScore) -> _Decision:
        return cls(photo.photo_id, photo.selected, photo.deduped, photo.manual)


@dataclass
class Review:
    review_id: str
    revision: int
    scores: list[SelectionScore]
    digests: dict[int, str] = field(repr=False)
    export: ExportOutcome | None = None
    destination: Path | None = None
    undo: list[_Decision] = field(default_factory=list, repr=False)
    preference_key: str = field(
        default_factory=lambda: hashlib.sha256(uuid.uuid4().bytes).hexdigest(), repr=False
    )
    preferences: dict[str, Any] | None = None

    @property
    def metadata(self) -> dict[str, Any]:
        info: dict[str, Any] = {"review_id": self.review_id, "revision": self.revision}
        if self.undo:
            info["can_undo"] = True
        missing = [row.photo_id for row in self.scores if row.unavailable]
        if missing:
            info["unavailable_ids"] = missing
        return info

    def report(self) -> dict[str, Any]:
        data = Exporter.build_report(list(self.scores), export=self.export)
        data["summary"]["review"] = self.metadata
        if self.preferences is not None:
            data["summary"]["preferences"] = self.preferences
        failed = bool(self.export and self.export.failures)
        return response(
            summary=data["summary"],
            images=data["images"],
            details={"dest_dir": str(self.destination), "mode": "copy"}
            if self.destination
            else None,
            status="partial" if failed else "success",
            code=ExitCode.EXPORT_ERROR if failed else ExitCode.SUCCESS,
            message="部分照片复制失败" if failed else None,
        )


def _root(workspace: Path, review_id: str) -> Path:
    if (
        not re.fullmatch(SCORE_TASK_ID_PATTERN, review_id)
        or PureWindowsPath(review_id).is_reserved()
    ):
        raise ReviewError("复选 ID 仅允许 1–64 位英文字母、数字、下划线或连字符，禁止保留名")
    root = workspace / REVIEW_FOLDER / review_id
    if not workspace.is_dir() or root.resolve() != root:
        raise ReviewError("复选目录不可用或包含路径重定向")
    for p in (root / _FILENAME, root / LOCK_NAME):
        try:
            info = p.lstat()
        except FileNotFoundError:
            continue
        if not stat.S_ISREG(info.st_mode) or info.st_nlink > 1:
            raise ReviewError("复选记录不可使用链接或特殊文件")
    return root


def _cleanup_prefix(workspace: Path) -> str:
    name = os.fsencode(os.path.normcase(str(workspace)))
    return "flashgaze-cleanup-" + hashlib.sha256(name).hexdigest()[:32] + "-"


def guard_cleanup(workspace: Path, locks: ExitStack) -> None:
    """在枚举已有名单之前声明清理范围，防止另一进程随后新建名单并保留原图。"""
    marker = Path(locks.enter_context(TemporaryDirectory(prefix=_cleanup_prefix(workspace))))
    if locks.enter_context(writer_lock(marker)) is None:
        raise ReviewError("无法锁定清理范围")


def _check_cleanup(workspace: Path) -> None:
    # 只核对本相册及祖先的临时锁。进程中断后即使残留目录，也不会误判为正在清理。
    prefixes = tuple(_cleanup_prefix(p) for p in (workspace, *workspace.parents))
    temp = Path(gettempdir()).resolve()
    with os.scandir(temp) as entries:
        for entry in entries:
            if not entry.name.startswith(prefixes):
                continue
            marker = temp / entry.name
            try:
                if marker.resolve() != marker or not stat.S_ISREG(
                    (marker / LOCK_NAME).lstat().st_mode
                ):
                    raise ReviewError("清理锁不可用")
                with writer_lock(marker, probe=True) as lock:
                    if lock is None:
                        raise ReviewError("相册正在清理，请结束后刷新照片再复选")
            except FileNotFoundError:
                continue


def check_new_review(directory: str | Path, review_id: str) -> None:
    """预检和实际创建均不允许覆盖同名记录。真正写入前在锁内再次验证。"""
    root = _root(Path(directory).resolve(), review_id)
    if (root / _FILENAME).exists():
        raise ReviewError("复选 ID 已存在，请打开原名单或使用新的 ID")


def _source(ws: Path, relative: str, *, allow_missing: bool = False) -> Path:
    rel = Path(relative)
    if (
        rel.anchor
        or not rel.parts
        or any(part.startswith(".") or ":" in part for part in rel.parts)
        or rel.suffix.lower() not in SUPPORTED_EXTENSIONS
    ):
        raise ReviewError("复选照片路径无效")
    path = ws / rel
    if path.resolve() != path or (not path.is_file() and (not allow_missing or path.exists())):
        raise ReviewError(f"原图已变化、缺失或路径重定向，请重新评分：{rel}")
    return path


def _digest(data: dict[str, Any]) -> str:
    raw = json.dumps(data, ensure_ascii=False, sort_keys=True, allow_nan=False)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def _save(ws: Path, root: Path, review: Review) -> None:
    images = []
    for score in review.scores:
        item = asdict(score)
        item["path"] = Path(score.path).relative_to(ws).as_posix()
        item["sha256"] = review.digests[score.photo_id]
        images.append(item)
    data = {
        "format": 1,
        "review_id": review.review_id,
        "revision": review.revision,
        "images": images,
        "undo": [asdict(d) for d in review.undo],
        "preference_key": review.preference_key,
    }
    data["checksum"] = _digest(data)
    atomic_write_text(root / _FILENAME, json.dumps(data, ensure_ascii=False), mode=0o600)


def create_review(
    directory: str | Path,
    review_id: str,
    scored: list[ImageScore],
    config: Config,
    *,
    expected: Mapping[str, str] | None = None,
) -> Review:
    """只持久化照片级报告和相对路径，不写配置、密钥或头像。"""
    ws = Path(directory).resolve()
    check_new_review(ws, review_id)
    _check_cleanup(ws)
    if not scored:
        raise ReviewError("没有可复选的照片")
    root = _root(ws, review_id)
    root.mkdir(parents=True, mode=0o700, exist_ok=True)
    with writer_lock(root) as lock:
        if lock is None:
            raise ReviewError("复选名单正在写入，请稍后重试")
        check_new_review(ws, review_id)
        if all(isinstance(r, SelectionScore) for r in scored):
            rows = [replace(r) for r in scored if isinstance(r, SelectionScore)]
        else:
            rows = numbered(scored, config)
            for r in rows:
                r.selection_reason = (
                    "无法评分" if r.error else ("自动入选" if r.selected else "未入选")
                )
        digests = {}
        for r in rows:
            rel = Path(r.path).absolute().relative_to(ws)
            path = _source(ws, rel.as_posix())
            digest = sha256_file(path)
            if digest is None:
                raise ReviewError(f"原图不可读取：{rel}")
            if expected is not None and expected.get(str(path)) != digest:
                raise ReviewError(f"准备名单时原图已变化，请重新扫描：{rel}")
            r.path, r.file = str(path), path.name
            # 解码器错误可能含绝对路径或服务响应，跨会话只保留故障类别。
            if r.error:
                r.error = "图片无法评分"
            if r.vlm_error:
                r.vlm_error = "视觉模型未完成评分"
            digests[r.photo_id] = digest
        result = Review(review_id, 1, rows, digests)
        if any(r.manual == "keep" for r in rows):
            _check_cleanup(ws)
        _save(ws, root, result)
        return result


def _validate_row(row: SelectionScore) -> None:
    """旧版缺失字段由 SelectionScore 补默认值，已有字段须能安全参与复选和预览。"""
    if (
        any(
            type(v) is not bool
            for v in (row.selected, row.deduped, row.automatic_selected, row.automatic_deduped)
        )
        or (row.selected and (row.error or row.deduped))
        or (row.automatic_selected and (row.error or row.automatic_deduped))
        or row.manual not in ("", "keep", "exclude")
        or (row.manual and (row.manual == "keep") != row.selected)
        or any(
            not isinstance(items, list) or not all(isinstance(s, str) for s in items)
            for items in (row.tags, row.people, row.defects)
        )
        or not set(row.tags) <= set(CONTENT_TAGS)
        or row.tag_source not in ("", "clip", "vlm", "fallback", "harness")
        or not isinstance(row.vision, dict)
        or not isinstance(row.query_checks, dict)
        or len(row.query_checks) > 24
        or any(
            not re.fullmatch("[0-9a-f]{64}", key)
            or not isinstance(record, dict)
            or check_match(record) != record
            for key, record in row.query_checks.items()
        )
        or type(row.recommendation_order) is not int
        or row.recommendation_order < 0
        or (row.vision and validate_vision(row.vision) != row.vision)
        or (
            row.captured_at is not None
            and (type(row.captured_at) not in (int, float) or not math.isfinite(row.captured_at))
        )
        or not isinstance(row.capture_date, str)
        or (
            row.capture_date
            and date.fromisoformat(row.capture_date).isoformat() != row.capture_date
        )
        or row.preset not in ("", *PRESETS)
        or type(row.presentation_order) is not int
        or row.presentation_order < 0
        or (row.presentation_order and not (row.selected and row.preset))
        or not isinstance(row.crop_box, list)
        or not isinstance(row.mean_rgb, list)
        or type(row.preference_adjustment) not in (int, float)
        or not -5 <= row.preference_adjustment <= 5
        or type(row.preset_fit) not in (int, float)
        or not 0 <= row.preset_fit <= 1
    ):
        raise ValueError
    if row.crop_box:
        left, top, right, bottom = row.crop_box
        if not (
            row.preset
            and all(type(v) in (int, float) for v in row.crop_box)
            and 0 <= left < right <= 1
            and 0 <= top < bottom <= 1
        ):
            raise ValueError
    if row.mean_rgb and (
        len(row.mean_rgb) != 3 or any(type(c) is not int or not 0 <= c <= 255 for c in row.mean_rgb)
    ):
        raise ValueError


def _load(ws: Path, root: Path, review_id: str) -> Review:
    try:
        data = json.loads((root / _FILENAME).read_text(encoding="utf-8"))
        if (
            data.pop("checksum") != _digest(data)
            or data["format"] != 1
            or data["review_id"] != review_id
            or not data["images"]
            or type(data["revision"]) is not int
            or data["revision"] < 1
        ):
            raise ValueError
        rows: list[SelectionScore] = []
        digests: dict[int, str] = {}
        seen: set[Path] = set()
        for n, item in enumerate(data["images"], 1):
            path = _source(ws, item["path"], allow_missing=True)
            if (
                path in seen
                or type(item["photo_id"]) is not int
                or item["photo_id"] != n
                or item["file"] != path.name
            ):
                raise ValueError
            seen.add(path)
            digests[n] = item.pop("sha256")
            item.update(path=str(path), file=path.name, unavailable=not path.is_file())
            row = SelectionScore(**item)
            _validate_row(row)
            if not re.fullmatch("[0-9a-f]{64}", digests[n]) or (
                rows and rows[0].preset != row.preset
            ):
                raise ValueError
            rows.append(row)
        if rows[0].preset:
            size = sum(row.selected for row in rows)
            if rows[0].preset == "grid9":
                size = min(9, size)
            orders = sorted(row.presentation_order for row in rows if row.presentation_order)
            if orders != list(range(1, size + 1)):
                raise ValueError
        undo = [_Decision(**d) for d in data.get("undo", [])]
        if any(
            type(d.photo_id) is not int
            or not 1 <= d.photo_id <= len(rows)
            or type(d.selected) is not bool
            or type(d.deduped) is not bool
            or d.manual not in ("", "keep", "exclude")
            or (d.manual and d.selected != (d.manual == "keep"))
            or (d.selected and (rows[d.photo_id - 1].error or d.deduped))
            for d in undo
        ) or len({d.photo_id for d in undo}) != len(undo):
            raise ValueError
        key = data.get("preference_key")
        if key is None:
            key = _digest({"id": review_id, "sources": list(digests.values())})
        if not re.fullmatch("[a-f0-9]{64}", key):
            raise ValueError
        return Review(review_id, data["revision"], rows, digests, undo=undo, preference_key=key)
    except FileNotFoundError as exc:
        raise ReviewError("没有找到复选记录，请核对目录及 ID") from exc
    except ReviewError:
        raise
    except (AttributeError, TypeError, KeyError, ValueError, OverflowError) as exc:
        raise ReviewError("复选记录损坏或版本不兼容，请重新评分") from exc


def protected_photos(
    workspace: Path, paths: Iterable[str], locks: ExitStack, *, expected: Review | None = None
) -> dict[Path, list[str]]:
    """只查本次扫描涉及的相册。持有每份名单的读锁，直至清理结束。"""
    albums: set[Path] = {workspace}
    for directory in {Path(filename).parent for filename in paths}:
        parent = directory.resolve()
        if not parent.is_relative_to(workspace):
            continue
        while parent not in albums:
            albums.add(parent)
            parent = parent.parent

    protected: dict[Path, list[str]] = {}
    matched = expected is None
    for album in sorted(albums):
        folder = album / REVIEW_FOLDER
        try:
            info = folder.lstat()
        except FileNotFoundError:
            continue
        if not stat.S_ISDIR(info.st_mode) or folder.resolve() != folder:
            raise ReviewError(f"复选目录不安全：{folder}")
        for entry in sorted(folder.iterdir()):
            if entry.name in (".DS_Store", "desktop.ini", "Thumbs.db") and entry.is_file():
                continue
            root = _root(album, entry.name)
            if not root.is_dir() or not (root / LOCK_NAME).is_file():
                raise ReviewError(f"复选记录不完整：{root}")
            label = (album.relative_to(workspace) / entry.name).as_posix()
            if locks.enter_context(writer_lock(root, probe=True)) is None:
                raise ReviewError(f"复选名单正在写入：{label}")
            try:
                review = _load(album, root, entry.name)
            except ReviewError as exc:
                raise ReviewError(f"{label}：{exc}") from exc
            if expected is not None and album == workspace and entry.name == expected.review_id:
                matched = (
                    review.revision == expected.revision
                    and review.digests == expected.digests
                    and review.preference_key == expected.preference_key
                    and [(r.path, r.selected) for r in review.scores]
                    == [(r.path, r.selected) for r in expected.scores]
                )
            for row in review.scores:
                if row.manual == "keep":
                    protected.setdefault(Path(row.path), []).append(label)
    if not matched:
        raise ReviewError("复选名单已变化，请重新预览")
    return protected


def verify_photo(review: Review, row: SelectionScore) -> None:
    path = Path(row.path)
    if (
        path.resolve() != path
        or not path.is_file()
        or sha256_file(path) != review.digests[row.photo_id]
    ):
        raise ReviewError(f"原图已变化，请重新评分：#{row.photo_id} {row.file}")


def _edit(review: Review, action: str, photo_id: int | None, replace_with: int | None) -> None:
    def photo(number: int | None) -> SelectionScore:
        if type(number) is not int or not 1 <= number <= len(review.scores):
            raise ReviewError("照片编号不存在")
        row = review.scores[number - 1]
        if row.error:
            raise ReviewError("损坏或无法评分的照片不可入选")
        if not (action == "exclude" and row.unavailable):
            verify_photo(review, row)
        return row

    if action == "undo":
        if not review.undo:
            raise ReviewError("没有可撤销的修改")
        for decision in review.undo:
            row = review.scores[decision.photo_id - 1]
            if decision.selected:
                verify_photo(review, row)
            row.selected, row.deduped, row.manual = (
                decision.selected,
                decision.deduped,
                decision.manual,
            )
        review.undo = []
        return
    if action == "reset":
        for row in review.scores:
            row.selected, row.deduped = row.automatic_selected, row.automatic_deduped
            row.manual = ""
        return
    current = photo(photo_id)
    if action == "swap":
        other = photo(replace_with)
        if not current.selected or other.selected:
            raise ReviewError("换片需要一张已选照片和一张未入选照片")
        other.selected, other.deduped, other.manual = True, False, "keep"
    current.selected = action == "keep"
    current.manual = "keep" if current.selected else "exclude"
    current.deduped = current.automatic_deduped and not current.selected


def _copy(ws: Path, review: Review, dest_dir: str | None, *, check: bool) -> None:
    if dest_dir is not None and not dest_dir.strip():
        raise ReviewError("导出目录不能为空")
    dest = (ws / (dest_dir or DEFAULT_EXPORT_DIR)).absolute()
    if (
        dest.resolve() != dest
        or dest == ws
        or not is_within_resolved(dest, ws)
        or any(part.startswith(".") for part in dest.relative_to(ws).parts)
        or (dest.exists() and not dest.is_dir())
    ):
        raise ReviewError("导出目录须为照片目录内的普通子目录")
    if not any(r.selected for r in review.scores):
        raise ReviewError("没有入选照片")
    if check:
        return
    for row in review.scores:
        if row.selected:
            verify_photo(review, row)
    exporter = Exporter(Config(directory=str(ws), no_vlm=True, export=True, move=False))
    expected = {row.path: review.digests[row.photo_id] for row in review.scores if row.selected}
    copied = exporter.export_images(list(review.scores), str(dest), expected_hashes=expected)
    review.export = ExportOutcome(exporter.last_expected, copied, exporter.last_failures)
    review.destination = dest


@contextmanager
def locked_review(
    directory: str | Path,
    review_id: str,
    revision: int | None,
    *,
    write: bool = False,
    exclusive: bool = False,
    require_revision: bool = False,
) -> Iterator[Review]:
    """版本检查与宿主批量更新共用复选写锁。异常时不提交任何更改。"""
    ws = Path(directory).resolve()
    root = _root(ws, review_id)
    if not (root / _FILENAME).is_file() or not (root / LOCK_NAME).is_file():
        raise ReviewError("复选记录不存在或不完整")
    with writer_lock(root, probe=not (write or exclusive)) as lock:
        if lock is None:
            raise ReviewError("复选名单正在写入，请稍后重试")
        result = _load(ws, root, review_id)
        if (write or require_revision or revision is not None) and (
            type(revision) is not int or revision != result.revision
        ):
            raise ReviewError(f"请刷新复选名单并提交当前版本号 {result.revision}")
        yield result
        if write:
            _check_cleanup(ws)
            for row in result.scores:
                _validate_row(row)
            result.revision += 1
            _save(ws, root, result)


def run_review(
    directory: str | Path,
    review_id: str,
    action: str = "show",
    *,
    photo_id: int | None = None,
    replace_with: int | None = None,
    revision: int | None = None,
    dest_dir: str | None = None,
    check: bool = False,
) -> Review:
    """在同一把锁内校验版本、应用一次操作并原子保存。预检不写入。"""
    if action not in REVIEW_ACTIONS:
        raise ReviewError("不支持的复选操作")
    if (
        (action in ("keep", "exclude", "swap")) != (photo_id is not None)
        or (action == "swap") != (replace_with is not None)
        or (action != "export" and dest_dir is not None)
    ):
        raise ReviewError("复选操作与照片编号、替换编号或导出目录不匹配")
    ws = Path(directory).resolve()
    with locked_review(
        ws,
        review_id,
        revision,
        write=not check and action not in ("show", "export", "learn"),
        exclusive=not check and action in ("export", "learn"),
        require_revision=action != "show",
    ) as result:
        if action == "export":
            _copy(ws, result, dest_dir, check=check)
        elif action == "learn":
            for row in result.scores:
                if row.manual and not row.unavailable:
                    verify_photo(result, row)
            result.preferences = update_preferences(
                "learn", contribution=(result.preference_key, result.scores), check=check
            )
        elif action != "show":
            if action in ("keep", "swap", "undo"):
                _check_cleanup(ws)
            before = [_Decision.capture(row) for row in result.scores]
            _edit(result, action, photo_id, replace_with)
            arrange(result.scores)
            if not check and action != "undo":
                changes = [
                    d
                    for d, row in zip(before, result.scores, strict=True)
                    if d != _Decision.capture(row)
                ]
                if changes:
                    result.undo = changes
        return result


def review_response(args: Mapping[str, Any], *, check: bool = False) -> dict[str, Any]:
    """把复选请求转换为 CLI 和 MCP 共用的六字段响应。"""
    from flashgaze.core.preflight import check_environment, failure

    try:
        result = run_review(
            args["directory"],
            args["review_id"],
            args.get("action", "show"),
            photo_id=args.get("photo_id"),
            replace_with=args.get("replace_with"),
            revision=args.get("revision"),
            dest_dir=args.get("dest_dir"),
            check=check,
        )
        if check:
            return check_environment(deferred=["review_revision", "source_integrity"])
        return result.report()
    except (ValueError, RuntimeError) as exc:
        return failure(ExitCode.PARAM_ERROR, str(exc))
    except OSError as exc:
        return failure(ExitCode.EXPORT_ERROR, f"无法读写复选文件：{exc}")
