"""在服务器内存中生成预览，输入只接受当前评分结果中的编号。"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import cv2
import numpy as np
import numpy.typing as npt

from flashgaze.core.review import verify_photo
from flashgaze.models.schemas import SelectionScore
from flashgaze.utils.image_io import ImageReadError, load_image_color
from flashgaze.webui.runner import ScoringResult

Pixels = npt.NDArray[np.uint8]


def _ordered(result: ScoringResult | None) -> list[SelectionScore]:
    if result is None:
        return []
    return sorted(
        (
            row
            for row in result.scored
            if isinstance(row, SelectionScore) and row.selected and row.presentation_order
        ),
        key=lambda row: row.presentation_order,
    )


def _load(result: ScoringResult, row: SelectionScore, size: int) -> tuple[Pixels, Pixels] | None:
    if row.unavailable or not row.crop_box:
        return None
    try:
        if result.review:
            verify_photo(result.review, row)
        path = Path(row.path)
        if path != path.resolve() or not path.is_relative_to(
            Path(result.config.directory).resolve()
        ):
            return None
        original = load_image_color(row.path, size)[:, :, ::-1].copy()
        h, w = original.shape[:2]
        left, top, right, bottom = row.crop_box
        x, y = round(left * w), round(top * h)
        x2, y2 = max(x + 1, round(right * w)), max(y + 1, round(bottom * h))
        crop = original[y:y2, x:x2].copy()
        if not crop.size:
            return None
        marked = original // 3
        marked[y:y2, x:x2] = crop
        cv2.rectangle(marked, (x, y), (x2 - 1, y2 - 1), (255, 255, 255), max(1, size // 400))
        return marked, crop
    except (ImageReadError, OSError, ValueError, RuntimeError, cv2.error):
        return None


def crop_preview(result: ScoringResult | None, number: str | None) -> tuple[Any, Any, str]:
    rows = _ordered(result)
    if not rows or result is None:
        return None, None, ""
    photo = next((r for r in rows if str(r.photo_id) == number), rows[0])
    rendered = _load(result, photo, 1024)
    note = f"#{photo.photo_id} · {photo.file} · 仅预览，导出完整原图"
    if photo.crop_warning:
        note += f"。{photo.crop_warning}"
    if rendered is None:
        note += "。原图缺失、已变化或无法预览"
    marked, crop = rendered or (None, None)
    if photo.preset != "grid9":
        return marked, crop, note
    canvas = np.full((780, 780, 3), 242, dtype=np.uint8)
    skipped = 0
    for row in rows[:9]:
        tile = rendered if row is photo else _load(result, row, 600)
        if tile is None:
            skipped += 1
            continue
        i, j = divmod(row.presentation_order - 1, 3)
        y, x = i * 260 + 2, j * 260 + 2
        canvas[y : y + 256, x : x + 256] = cv2.resize(
            tile[1], (256, 256), interpolation=cv2.INTER_AREA
        )
    if skipped:
        note += f"。{skipped} 张无法预览"
    if sum(s.selected for s in result.scored) > 9:
        note += "。九宫格仅预览前 9 张，导出包含全部手动入选照片"
    return marked, canvas, note


def preset_preview(result: ScoringResult | None) -> tuple[Any, ...]:
    import gradio as gr

    rows = _ordered(result)
    choices = [
        (f"{r.presentation_order} · #{r.photo_id} · {r.file}", str(r.photo_id)) for r in rows
    ]
    first = choices[0][1] if rows else None
    return (
        gr.update(visible=bool(rows)),
        gr.update(choices=choices, value=first),
        *crop_preview(result, first),
    )
