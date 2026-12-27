"""用途推荐与预览坐标。所有坐标基于 EXIF 方向校正后的原图，取值 0–1。"""

from __future__ import annotations

import math

from flashgaze.models.schemas import SelectionScore

RATIOS = {"avatar": 1.0, "grid9": 1.0, "phone-wallpaper": 9 / 16, "desktop-wallpaper": 16 / 9}
_LABELS = {
    "avatar": "头像",
    "grid9": "九宫格",
    "phone-wallpaper": "手机壁纸",
    "desktop-wallpaper": "电脑壁纸",
}


def crop_geometry(
    aspect: float,
    ratio: float,
    subject: tuple[float, float, float, float] | None = None,
    focus: tuple[float, float] | None = None,
) -> list[float]:
    """网页、宿主预览和成品共用方向校正后的归一化坐标。"""
    width, height = min(1.0, ratio / aspect), min(1.0, aspect / ratio)
    cx, cy = 0.5, 0.5
    if focus:
        cx, cy = focus
    elif subject:
        left, top, right, bottom = subject
        cx, cy = (left + right) / 2, (top + bottom) / 2
    x = min(1 - width, max(0.0, cx - width / 2))
    y = min(1 - height, max(0.0, cy - height / 2))
    return [round(v, 7) for v in (x, y, x + width, y + height)]


def prepare_preset(
    row: SelectionScore,
    aspect: float,
    subject: tuple[float, float, float, float] | None,
    thumb: bytes,
) -> None:
    """尽量保留完整主体，头像为头顶留白。宁可提示手动复核，也不改变原图。"""
    row.crop_warning = ""
    ratio = RATIOS[row.preset]
    width, height = min(1.0, ratio / aspect), min(1.0, aspect / ratio)
    row.crop_box = crop_geometry(aspect, ratio, subject)
    x, y = row.crop_box[:2]
    if subject:
        left, top, right, bottom = subject
    retained = width * height
    fit = retained
    if row.preset == "avatar":
        sharpness = row.face_sharpness if row.face_sharpness is not None else row.sharpness
        fit = 0.35 * retained + 0.25 * (sharpness / 100)
        if row.face_count == 1:
            fit += 0.4
        elif row.face_count > 1:
            row.crop_warning = "检测到多人，请确认头像主体"
        else:
            row.crop_warning = "未确认人脸，请检查头像构图"
    if subject and (
        left < x - 1e-6 or right > x + width + 1e-6 or top < y - 1e-6 or bottom > y + height + 1e-6
    ):
        row.crop_warning = "裁切可能截断主体，请复核"
        fit *= 0.35
    row.preset_fit = round(fit, 4)
    if row.preset == "grid9":
        # 只存一组平均色值，用于换片后重新安排相邻照片。
        row.mean_rgb = [round(sum(thumb[c::3]) / (len(thumb) // 3)) for c in (2, 1, 0)]


def _color_distance(a: SelectionScore, b: SelectionScore) -> float:
    return math.dist(a.mean_rgb, b.mean_rgb) if a.mean_rgb and b.mean_rgb else 0.0


def rank_key(row: SelectionScore) -> float:
    return row.score + row.preference_adjustment + 5 * row.preset_fit


def arrange(rows: list[SelectionScore]) -> None:
    """仅更新展示次序，稳定编号、人工决定和导出范围均不变。"""
    if not rows or not rows[0].preset:
        return
    for row in rows:
        row.presentation_order = 0
    selected = sorted((r for r in rows if r.selected), key=lambda r: (-rank_key(r), r.photo_id))
    if rows[0].preset == "grid9" and selected:
        # 满九张时将主图置中。其余位置从中心向外，优先协调邻接颜色并交替内容。
        chosen = selected[:9]
        slots = [4, 1, 3, 5, 7, 0, 2, 6, 8] if len(chosen) == 9 else list(range(len(chosen)))
        placed: dict[int, SelectionScore] = {}
        for slot in slots:
            neighbors = [
                r for k, r in placed.items() if abs(slot // 3 - k // 3) + abs(slot % 3 - k % 3) == 1
            ]

            def cost(
                candidate: SelectionScore, neighbors: list[SelectionScore] = neighbors
            ) -> float:
                return sum(
                    _color_distance(candidate, n)
                    + 50 * bool(set(candidate.tags) & set(n.tags) - {"其他"})
                    for n in neighbors
                )

            item = min(chosen, key=cost)
            placed[slot] = item
            chosen.remove(item)
        selected = [placed[k] for k in sorted(placed)]
    for order, row in enumerate(selected, 1):
        row.presentation_order = order


def describe_preset(row: SelectionScore) -> str:
    return (
        f"{_LABELS[row.preset]}裁切保留 {100 * (row.crop_box[2] - row.crop_box[0]) * (row.crop_box[3] - row.crop_box[1]):.0f}%"
        if row.crop_box
        else "暂时无法预览裁切"
    )
