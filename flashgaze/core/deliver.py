"""生成分享副本和事件相册。所有输出均在相册内，绝不改写已存在的文件。"""

from __future__ import annotations

import hashlib
import math
import re
from dataclasses import replace
from pathlib import Path, PureWindowsPath
from typing import Any

from PIL import Image

from flashgaze.core.album import ids, photo, save_preview
from flashgaze.core.exporter import _copy_reviewed
from flashgaze.core.photo_quality import inspect_photo
from flashgaze.core.presets import arrange, crop_geometry
from flashgaze.core.review import Review, verify_photo
from flashgaze.defaults import DEFAULT_EXPORT_DIR
from flashgaze.models.schemas import SelectionScore
from flashgaze.utils.image_io import decode_bgr, downscale_if_needed

SIZES = {
    "avatar": (1080, 1080),
    "phone-wallpaper": (1080, 1920),
    "desktop-wallpaper": (1920, 1080),
    "grid9": (1080, 1080),
    "wechat": (1080, 1080),
    "xiaohongshu": (1080, 1440),
    "douyin": (1080, 1920),
    "instagram": (1080, 1350),
}
GRIDS = ("wechat", "grid9")


def _size(preset: str, ratio: str | None) -> tuple[int, int]:
    if preset not in SIZES:
        raise ValueError("不支持的用途预设")
    if not ratio:
        return SIZES[preset]
    if not re.fullmatch(r"[1-9]\d{0,3}:[1-9]\d{0,3}", ratio):
        raise ValueError("比例需要正整数，例如 3:4")
    width, height = map(int, ratio.split(":"))
    if not 0.25 <= width / height <= 4:
        raise ValueError("比例需在 1:4 至 4:1 之间")
    if preset in GRIDS and width != height:
        raise ValueError("九宫格需使用正方形")
    factor = 1080 / min(width, height)
    return round(factor * width), round(factor * height)


def _new_folder(ws: Path, category: str, key: str) -> Path:
    root = ws / DEFAULT_EXPORT_DIR / category
    for part in (root.parent, root):
        if part.resolve() != part or part.is_symlink():
            raise ValueError("输出目录不可重定向")
        part.mkdir(mode=0o700, exist_ok=True)
    for number in range(1, 10_001):
        part = root / (key if number == 1 else f"{key}-{number}")
        try:
            part.mkdir(mode=0o700)
        except FileExistsError:
            continue
        if part.resolve() != part or not part.is_relative_to(ws):
            raise ValueError("输出目录无效")
        return part
    raise ValueError("输出目录重名过多，请检查已有成品")


def _tile(
    review: Review,
    row: SelectionScore,
    size: tuple[int, int],
    preset: str,
) -> tuple[Image.Image, list[float], str]:
    verify_photo(review, row)
    pixels = decode_bgr(row.path)
    verify_photo(review, row)
    h, w = pixels.shape[:2]
    focus = row.vision.get("focus")
    small = downscale_if_needed(pixels, 768)
    subject, _ = inspect_photo(small, None, False)
    ratio = size[0] / size[1]
    if row.crop_box and row.preset == preset and not focus and size == SIZES[preset]:
        box = row.crop_box
    else:
        box = crop_geometry(w / h, ratio, subject, (focus[0], focus[1]) if focus else None)
    l, t, right, bottom = box
    x = min(w - 1, round(l * w))
    y = min(h - 1, round(t * h))
    cut = pixels[y : max(y + 1, round(bottom * h)), x : max(x + 1, round(right * w))]
    # 从无元数据的 RGB 像素生成文件，避免 EXIF、GPS、缩略图或 XMP 随分享图泄漏。
    tile = Image.fromarray(cut[:, :, ::-1]).resize(size, Image.Resampling.LANCZOS)
    warning = ""
    if subject and (l > subject[0] or t > subject[1] or right < subject[2] or bottom < subject[3]):
        warning = "裁切可能截断主体，请查看预览"
    elif preset == "avatar" and row.face_count != 1:
        warning = "未确认单一人脸，请核对主体"
    if cut.shape[1] < size[0] or cut.shape[0] < size[1]:
        warning = "；".join(filter(None, [warning, "原图分辨率较低，成品已放大"]))
    return tile, box, warning


def _sheet(tiles: list[Image.Image], grid: bool, full: bool = False) -> Image.Image:
    cols = 3 if grid else min(4, math.ceil(math.sqrt(len(tiles))))
    lines = 3 if grid else math.ceil(len(tiles) / cols)
    w, h = tiles[0].size
    if not full:
        scale = min(1.0, 1440 / max(w * cols, h * lines))
        w, h = round(w * scale), round(h * scale)
    result = Image.new("RGB", (cols * w, lines * h), "#f2f2f2")
    for i, tile in enumerate(tiles):
        block = tile if full else tile.resize((w, h), Image.Resampling.LANCZOS)
        result.paste(block, (i % cols * w, i // cols * h))
    return result


def _save_jpeg(folder: Path, name: str, image: Image.Image) -> str:
    if folder.resolve() != folder:
        raise ValueError("输出目录已变化")
    path = folder / name
    with path.open("xb") as stream:
        image.save(stream, "JPEG", quality=94, subsampling=0)
    return str(path)


def render(
    ws: Path,
    review: Review,
    preset: str,
    *,
    requested: list[int] | None = None,
    ratio: str | None = None,
    apply: bool = False,
) -> dict[str, Any]:
    """显式顺序优先。九宫格复用色彩布局，主图居中，缺额留空。"""
    size = _size(preset, ratio)
    grid = preset in GRIDS
    limit = 9 if grid else 12
    ranked = [r for r in review.scores if r.selected]
    if any(r.recommendation_order for r in ranked):
        ranked.sort(key=lambda r: (not r.recommendation_order, r.recommendation_order, r.photo_id))
    else:
        ranked.sort(key=lambda r: (not r.presentation_order, r.presentation_order, r.photo_id))
    if requested:
        rows = [photo(review, number) for number in ids(requested, maximum=limit)]
    else:
        take = 1 if preset in ("avatar", "phone-wallpaper", "desktop-wallpaper") else limit
        rows = ranked[:take]
    if not rows or any(not r.selected or r.error or r.unavailable for r in rows):
        raise ValueError("请选择已入选且可读取的照片")
    crops: dict[int, tuple[Image.Image, list[float], str]] = {}
    for row in rows:
        crops[row.photo_id] = _tile(review, row, size, preset)
    if (
        grid
        and not requested
        and not all(
            r.preset == "grid9" and r.presentation_order and not r.recommendation_order
            for r in rows
        )
    ):
        layout = []
        for index, row in enumerate(rows):
            rgb = list(crops[row.photo_id][0].resize((1, 1), Image.Resampling.BOX).tobytes())
            layout.append(
                replace(
                    row,
                    preset="grid9",
                    mean_rgb=rgb,
                    score=float(100 - index),
                    preference_adjustment=0,
                    preset_fit=0,
                )
            )
        arrange(layout)
        rows = sorted(layout, key=lambda r: r.presentation_order)
    order = [r.photo_id for r in rows]
    tiles = [crops[n][0] for n in order]
    summary: dict[str, Any] = {
        "preset": preset,
        "size": list(size),
        "ordered_ids": order,
        "crops": [{"id": n, "box": crops[n][1], "warning": crops[n][2]} for n in order],
        "skipped_selected": len(ranked) - len(rows),
        "empty_slots": 9 - len(rows) if grid else 0,
        "apply": apply,
        "files": [],
    }
    if not apply:
        fingerprint = hashlib.sha256(
            str((review.revision, preset, size, order)).encode()
        ).hexdigest()[:16]
        summary["preview"] = str(
            save_preview(ws, review, f"crop-{fingerprint}", _sheet(tiles, grid))
        )
        return summary
    output = _new_folder(ws, "成品", f"{review.review_id}-{preset}-r{review.revision}")
    for i, (n, tile) in enumerate(zip(order, tiles, strict=True), 1):
        summary["files"].append(_save_jpeg(output, f"{i:02d}-{n}.jpg", tile))
    if grid:
        summary["collage"] = _save_jpeg(output, "grid.jpg", _sheet(tiles, True, True))
    return summary


def _component(label: str) -> str:
    cleaned = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", label).strip(" .")[:56].rstrip(". ")
    if not cleaned or PureWindowsPath(cleaned).is_reserved():
        return "未分类"
    return cleaned


def _groups(rows: list[SelectionScore], by: str) -> dict[int, str]:
    if by not in ("date", "tag", "style", "event"):
        raise ValueError("相册分类仅支持 date、tag、style 和 event")
    names: dict[int, str] = {}
    previous: float | None = None
    sequence = 0
    last_day = ""
    for r in sorted(
        rows,
        key=lambda r: (
            r.capture_date,
            r.captured_at if r.captured_at is not None else math.inf,
            r.photo_id,
        ),
    ):
        day = r.capture_date or "日期未知"
        if by == "date":
            group = day
        elif by == "tag":
            group = next(iter(r.vision.get("tags") or r.tags), "未分类")
        elif by == "style":
            group = next(iter(r.vision.get("styles", [])), "风格未知")
        elif r.vision.get("event"):
            group = r.vision["event"]
        elif not r.capture_date:
            group = "事件未知"
        else:
            if day != last_day:
                sequence = 1
            elif (
                r.captured_at is not None
                and previous is not None
                and r.captured_at - previous > 4 * 3600
            ):
                sequence += 1
            group = f"{day} 行程 {sequence:02d}"
            previous, last_day = r.captured_at, day
        names[r.photo_id] = _component(group)
    return names


def organize(
    ws: Path,
    review: Review,
    *,
    by: str = "event",
    scope: str = "all",
    apply: bool = False,
    requested: list[int] | None = None,
) -> dict[str, Any]:
    if scope not in ("selected", "all"):
        raise ValueError("按相册整理只能使用 all 或 selected 范围")
    rows = [r for r in review.scores if not r.error and (scope == "all" or r.selected)]
    if requested:
        chosen = set(ids(requested))
        rows = [r for r in rows if r.photo_id in chosen]
        if len(rows) != len(chosen):
            raise ValueError("待整理的照片不在指定范围内")
    if not rows:
        raise ValueError("没有可整理的照片")
    for row in rows:
        verify_photo(review, row)
    groups = _groups(rows, by)
    plan = [
        {"id": r.photo_id, "album": groups[r.photo_id], "name": f"{r.photo_id:05d}-{r.file}"}
        for r in rows
    ]
    result: dict[str, Any] = {
        "apply": apply,
        "by": by,
        "scope": scope,
        "plan": plan,
        "count": len(rows),
        "metadata": "保留原始文件和元数据",
    }
    if not apply:
        return result
    output = _new_folder(ws, "相册", f"{review.review_id}-{by}-r{review.revision}")
    result["directory"] = str(output)
    for row, item in zip(rows, plan, strict=True):
        dest = output / str(item["album"])
        if dest.resolve() != dest:
            raise ValueError("分类目标已重定向")
        dest.mkdir(mode=0o700, exist_ok=True)
        verify_photo(review, row)
        _copy_reviewed(Path(row.path), dest / str(item["name"]), review.digests[row.photo_id])
    return result
