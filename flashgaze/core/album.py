"""本地相册与宿主之间只交换编号、预览和经过校验的结构化观察。"""

from __future__ import annotations

import hashlib
import math
import re
from collections.abc import Iterable
from pathlib import Path
from typing import Any

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from flashgaze.core.annotations import (
    aesthetic,
    check_match,
    edit_tips,
    labels,
    short_text,
    validate_vision,
    words,
)
from flashgaze.core.checkpoints import PendingBatch, checkpoint
from flashgaze.core.presets import arrange
from flashgaze.core.review import (
    Review,
    ReviewError,
    check_new_review,
    create_review,
    run_review,
    verify_photo,
)
from flashgaze.core.smart_selection import Frame, apply_selection, frame_for
from flashgaze.core.technical import TechnicalMetrics
from flashgaze.defaults import (
    CONTENT_TAGS,
    DEFAULT_EXPORT_DIR,
    DEFAULT_TOP,
    DOWNSCALE_THRESHOLD,
    REVIEW_FOLDER,
)
from flashgaze.models.schemas import Config, ImageScore, SelectionScore
from flashgaze.utils.image_io import ImageReadError, decode_bgr, downscale_if_needed, iter_images
from flashgaze.utils.jsonl_log import sha256_file


def photo(review: Review, number: int) -> SelectionScore:
    if type(number) is not int or not 1 <= number <= len(review.scores):
        raise ValueError(f"无效照片编号 {number}")
    return review.scores[number - 1]


def ids(value: object, *, maximum: int | None = None) -> list[int]:
    if not isinstance(value, list) or any(type(i) is not int or i < 1 for i in value):
        raise ValueError("照片编号须为正整数数组")
    if len(value) != len(set(value)) or (maximum is not None and len(value) > maximum):
        raise ValueError("照片编号不能重复或超出批次上限")
    return value


def _score(path: str, metrics: TechnicalMetrics) -> tuple[ImageScore, Frame | None]:
    row = ImageScore(Path(path).name, path, 0, 0, None, 0, 0)
    try:
        original = decode_bgr(path)
        gray = downscale_if_needed(
            np.asarray(cv2.cvtColor(original, cv2.COLOR_BGR2GRAY), dtype=np.uint8),
            DOWNSCALE_THRESHOLD,
        )
        pixels = downscale_if_needed(original, DOWNSCALE_THRESHOLD)
        row.sharpness = metrics.compute_sharpness(path, gray)
        row.exposure = metrics.compute_exposure(path, gray)
        row.composition = metrics.compute_composition(path, pixels)
        row.color = metrics.compute_color_richness(path, pixels)
        row.score = round((row.sharpness + row.exposure) / 2, 2)
        return row, frame_for(path, pixels, "local:defects")
    except (ImageReadError, OSError, ArithmeticError, ValueError, cv2.error):
        row.error = "图片无法评分"
        return row, None


def _record(row: SelectionScore, observation: dict[str, Any]) -> None:
    row.vision = observation
    row.face_count = observation.get("faces", 0)
    row.eye_state = observation.get("eyes", "unknown")
    row.tags = []
    row.tags = [k for k in CONTENT_TAGS if k in labels(row)]
    row.tag_source = "harness"


def prepare(
    ws: Path,
    review_id: str,
    *,
    top: int = DEFAULT_TOP,
    threshold: float | None = None,
    reuse: str | None = None,
    max_new: int | None = None,
) -> Review:
    """创建有稳定编号的复选名单。复用只认原图内容，从不跨相册套用人工决定。"""
    check_new_review(ws, review_id)
    if type(top) is not int or top < 1 or (threshold is not None and not 0 <= threshold <= 100):
        raise ValueError("top 必须为正整数，threshold 为 0–100")
    notes: dict[str, dict[str, Any]] = {}
    queries: dict[str, dict[str, dict[str, Any]]] = {}
    if reuse:
        old = run_review(ws, reuse)
        notes = {old.digests[r.photo_id]: r.vision for r in old.scores if r.vision}
        queries = {old.digests[r.photo_id]: r.query_checks for r in old.scores if r.query_checks}
    cfg = Config(str(ws), top=top, threshold=threshold, no_vlm=True, smart_select=True)
    metrics = TechnicalMetrics()
    rows: list[ImageScore] = []
    frames: dict[str, Frame] = {}
    digests: dict[str, str] = {}
    if max_new is not None and (type(max_new) is not int or max_new < 1):
        raise ValueError("max-new 须为正整数")
    paths = [
        path
        for path in iter_images(str(ws), exclude_dirs={(ws / DEFAULT_EXPORT_DIR).resolve()})
        if Path(path).is_relative_to(ws) and Path(path).is_file()
    ]
    if not paths:
        raise ValueError("目录中没有支持的图片")
    with checkpoint(ws, review_id, max_new is not None or len(paths) >= 100) as cache:
        new = 0
        for path in paths:
            digest = sha256_file(Path(path))
            if not digest:
                raise ValueError(f"文件无法读取：{Path(path).name}")
            digests[path] = digest
            cached = cache.read(digest, path)
            if cached is None:
                if max_new is not None and new >= max_new:
                    raise PendingBatch(len(rows), len(paths))
                score, frame = _score(path, metrics)
                cache.remember(digest, score, frame)
                new += 1
            else:
                score, frame = cached
            if frame is not None:
                frames[path] = frame
            rows.append(score)
        apply_selection(rows, cfg, frames)
        for r in rows:
            if isinstance(r, SelectionScore) and not r.error:
                if r.path in frames:
                    r.captured_at = frames[r.path].captured
                if digests[r.path] in notes:
                    _record(r, notes[digests[r.path]])
                r.query_checks = queries.get(digests[r.path], {}).copy()
        return create_review(ws, review_id, rows, cfg, expected=digests)


def inspect_sources(review: Review) -> list[int]:
    """缺失或替换的原件不可复用标签，原件恢复后可重新打开旧名单。"""
    changed: list[int] = []
    for row in review.scores:
        try:
            verify_photo(review, row)
        except (OSError, ReviewError):
            row.unavailable = True
            changed.append(row.photo_id)
    return changed


def describe(row: SelectionScore) -> dict[str, Any]:
    item: dict[str, Any] = {
        "id": row.photo_id,
        "file": row.file,
        "group": row.group_id,
        "selected": row.selected,
        "manual": row.manual,
    }
    if row.unavailable or row.error:
        return {**item, "error": "原图缺失或已变化" if row.unavailable else row.error}
    return {
        **item,
        "technical": row.score,
        "sharpness": row.sharpness,
        "exposure": row.exposure,
        "date": row.capture_date,
        "aesthetic": aesthetic(row),
        "reason": (
            {"keep": "手动保留", "exclude": "手动排除"}.get(row.manual)
            or (
                "根据条件递补入选"
                if row.selected and not row.automatic_selected
                else row.selection_reason
            )
        ),
        "analysis_warning": row.analysis_warning,
        "defects": row.defects,
        "observations": row.vision or None,
        "edit_tips": edit_tips(row),
        "preference_adjustment": row.preference_adjustment,
    }


def coverage(review: Review) -> dict[str, Any]:
    valid = [r for r in review.scores if not r.error and not r.unavailable]
    observed = sum(bool(r.vision) for r in valid)
    return {
        "total": len(review.scores),
        "readable": len(valid),
        "analyzed": observed,
        "pending": len(valid) - observed,
        "rated": sum(aesthetic(r) is not None for r in valid),
        "invalid_ids": [r.photo_id for r in review.scores if r.error or r.unavailable],
        "selected": sum(r.selected for r in valid),
    }


def candidates(review: Review, scope: str) -> list[SelectionScore]:
    valid = [r for r in review.scores if not r.unavailable and not r.error]
    if scope == "all":
        return valid
    # 照片编号在复选中保持不变，展示顺序沿用最近一次 select 的推荐。
    valid.sort(key=lambda r: (not r.recommendation_order, r.recommendation_order, r.photo_id))
    if scope == "selected":
        return [r for r in valid if r.selected]
    if scope != "candidates":
        raise ValueError("仅支持 candidates、selected 或 all")
    top = review.scores[0].selection_target or DEFAULT_TOP
    primary = [r for r in valid if r.selected]
    pool = [
        r
        for r in valid
        if not r.selected
        and not r.deduped
        and r.manual != "exclude"
        and (r.selection_threshold is None or r.score >= r.selection_threshold)
    ]
    return primary + pool[: max(0, max(12, 2 * top) - len(primary))]


def _query_key(query: str) -> str:
    return hashlib.sha256(short_text(query, 300).encode()).hexdigest()


def _ticket(review: Review, batch: list[int], query_key: str = "") -> str:
    text = ",".join(map(str, batch))
    key = "|".join(
        [
            review.preference_key,
            review.review_id,
            str(review.revision),
            text,
            query_key,
            *(review.digests[i] for i in batch),
        ]
    )
    return text + "." + hashlib.sha256(key.encode()).hexdigest()[:20]


def preview(
    ws: Path,
    review: Review,
    *,
    scope: str = "candidates",
    requested: list[int] | None = None,
    pending: bool = True,
    offset: int = 0,
    limit: int = 12,
    detail: bool = False,
    query: str = "",
) -> dict[str, Any]:
    """只为请求的编号解码。缩略图不含 EXIF 和文件名，单张细看仍为降采样预览。"""
    if not 1 <= limit <= 12 or offset < 0:
        raise ValueError("每批 1–12 张，offset 不得小于 0")
    query_key = _query_key(query) if query else ""
    if requested:
        batch = [photo(review, n) for n in ids(requested, maximum=12)]
        if any(r.error or r.unavailable for r in batch):
            raise ValueError("请求的照片中有损坏或缺失项")
        pool = batch
    else:
        pool = [
            r
            for r in candidates(review, scope)
            if not pending or (query_key not in r.query_checks if query_key else not r.vision)
        ]
        batch = []
        for candidate in pool[offset:]:
            try:
                verify_photo(review, candidate)
            except (OSError, ReviewError):
                candidate.unavailable = True
                continue
            batch.append(candidate)
            if len(batch) == limit:
                break
    if detail and len(batch) != 1:
        raise ValueError("细看模式一次只能指定一张照片")
    if not batch:
        return {"batch": None, "path": None, "ids": [], "remaining": 0}
    numbers = [r.photo_id for r in batch]
    ticket = _ticket(review, numbers, query_key)
    side = 1600 if detail else 360
    cols = min(4, math.ceil(math.sqrt(len(batch))))
    canvas = Image.new("RGB", (cols * side, math.ceil(len(batch) / cols) * (side + 38)), "#172127")
    draw = ImageDraw.Draw(canvas)
    try:
        font = ImageFont.load_default(size=23)
    except TypeError:  # Pillow 10.0 的内置字体只有固定尺寸
        font = ImageFont.load_default()
    for i, r in enumerate(batch):
        if requested:
            verify_photo(review, r)
        pixels = downscale_if_needed(decode_bgr(r.path), side - 6)
        verify_photo(review, r)
        tile = Image.fromarray(pixels[:, :, ::-1])
        x, y = (i % cols) * side, (i // cols) * (side + 38)
        canvas.paste(tile, (x + (side - tile.width) // 2, y + (side - tile.height) // 2))
        draw.text(
            (x + side // 2, y + side + 16), f"#{r.photo_id}", font=font, anchor="mm", fill="white"
        )
    name = "detail" if detail else "sheet"
    return {
        "batch": ticket,
        "ids": numbers,
        "path": str(save_preview(ws, review, f"{name}-{ticket.split('.')[-1]}", canvas)),
        "remaining": max(0, sum(not r.unavailable for r in pool) - offset - len(batch)),
    }


def save_preview(ws: Path, review: Review, key: str, image: Image.Image) -> Path:
    """在受保护的隐藏目录中原子写出可重建预览。"""
    from io import BytesIO

    from flashgaze.utils.atomic_write import atomic_write_bytes

    directory = ws / REVIEW_FOLDER / review.review_id / "previews"
    if directory.resolve() != directory or not re.fullmatch("[a-z0-9-]+", key):
        raise ValueError("预览目录或名称无效")
    directory.mkdir(mode=0o700, exist_ok=True)
    target = directory / f"{key}.jpg"
    if (
        target.is_symlink()
        or target.resolve() != target
        or (target.exists() and (not target.is_file() or target.stat().st_nlink != 1))
    ):
        raise ValueError("预览目标不能重定向")
    data = BytesIO()
    image.save(data, "JPEG", quality=92)
    atomic_write_bytes(target, data.getvalue(), mode=0o600)
    return target


def annotate(review: Review, payload: dict[str, Any]) -> list[int]:
    if set(payload) - {"query"} != {"batch", "items"} or not isinstance(payload["batch"], str):
        raise ValueError("需要 preview 返回的 batch 和 items 数组")
    query_key = _query_key(payload["query"]) if "query" in payload else ""
    token = payload["batch"]
    if not re.fullmatch(r"\d+(,\d+){0,11}\.[0-9a-f]{20}", token):
        raise ValueError("批次凭据无效")
    batch = ids([int(i) for i in token.split(".")[0].split(",")], maximum=12)
    if any(n not in review.digests for n in batch) or token != _ticket(review, batch, query_key):
        raise ValueError("预览已过期或不属于当前相册，请刷新后再分析")
    items = payload["items"]
    if not isinstance(items, list) or not 1 <= len(items) <= len(batch):
        raise ValueError("items 须为本批次内的非空数组")
    updates: dict[int, dict[str, Any]] = {}
    for entry in items:
        if not isinstance(entry, dict) or type(entry.get("id")) is not int:
            raise ValueError("每条观察需要整数 id")
        n = entry["id"]
        if n not in batch or n in updates:
            raise ValueError("照片编号重复或超出本次预览")
        row = photo(review, n)
        if row.error:
            raise ValueError("无法分析损坏照片")
        verify_photo(review, row)
        fields = {k: v for k, v in entry.items() if k != "id"}
        updates[n] = check_match(fields) if query_key else validate_vision(fields)
    for n, note in updates.items():
        row = photo(review, n)
        if query_key:
            row.query_checks.pop(query_key, None)
            if len(row.query_checks) >= 24:
                del row.query_checks[next(iter(row.query_checks))]
            row.query_checks[query_key] = note
        else:
            _record(row, note)
    arrange(review.scores)
    return list(updates)


def verified(review: Review, query: str) -> tuple[list[SelectionScore], dict[str, Any]]:
    """逐图核实与关键词索引分开计数。不可把未核实和不确定项视作反例。"""
    key = _query_key(query)
    pending: list[int] = []
    uncertain: list[int] = []
    matches: list[SelectionScore] = []
    evidence = {}
    rejected = 0
    for row in candidates(review, "all"):
        record = row.query_checks.get(key)
        if record is None:
            pending.append(row.photo_id)
        elif record["match"] is None:
            uncertain.append(row.photo_id)
            evidence[str(row.photo_id)] = record["evidence"]
        elif record["match"]:
            matches.append(row)
            evidence[str(row.photo_id)] = record["evidence"]
        else:
            rejected += 1
    return matches, {
        "pending": len(pending),
        "uncertain_ids": uncertain,
        "confirmed": len(matches),
        "rejected": rejected,
        "evidence": evidence,
    }


def _contains(row: SelectionScore, terms: Iterable[str]) -> list[bool]:
    texts = [
        row.file,
        row.capture_date,
        *labels(row),
        *row.people,
        row.vision.get("caption", ""),
        row.vision.get("event", ""),
    ]
    return [any(term.casefold() in s.casefold() for s in texts) for term in terms]


def search(review: Review, query: str, filters: dict[str, Any]) -> list[SelectionScore]:
    """宿主解析自然语言，本地只检索确有依据的描述、标签和元数据。"""
    if filters.keys() - {"all", "any", "exclude", "date", "ids"}:
        raise ValueError("搜图支持 all、any、exclude、date、ids")
    required = words(filters.get("all", []))
    if query:
        required += words([s for s in re.split(r"[\s,，、]+", query) if s])
    some, avoid = words(filters.get("any", [])), words(filters.get("exclude", []))
    day = filters.get("date", "")
    if not isinstance(day, str) or (day and not re.fullmatch(r"\d{4}(-\d\d){0,2}", day)):
        raise ValueError("日期应为 YYYY、YYYY-MM 或 YYYY-MM-DD")
    choices = set(ids(filters["ids"])) if "ids" in filters else None
    if choices is not None:
        for number in choices:
            photo(review, number)
    result = []
    for row in candidates(review, "all"):
        if choices is not None and row.photo_id not in choices:
            continue
        if day and not row.capture_date.startswith(day):
            continue
        if required and not all(_contains(row, required)):
            continue
        if some and not any(_contains(row, some)):
            continue
        if avoid and (not row.vision or any(_contains(row, avoid))):
            continue
        result.append(row)
    return result
