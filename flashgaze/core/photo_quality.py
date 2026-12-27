"""只产生可复核的构图与曝光提示，完全不参与评分。"""

from __future__ import annotations

import math

import cv2
import numpy as np
import numpy.typing as npt

from flashgaze.utils.image_io import downscale_if_needed

Box = tuple[float, float, float, float]


def subject_box(gray: npt.NDArray[np.uint8]) -> Box | None:
    """对比边缘背景颜色，寻找占画面主要部分的连通区域。"""
    h, w = gray.shape
    border = np.concatenate([gray[0], gray[-1], gray[:, 0], gray[:, -1]])
    delta = np.abs(gray.astype(np.float32) - np.median(border))
    mask = (delta > max(32.0, float(np.percentile(delta, 70)) * 0.8)).astype(np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    _, _, stats, _ = cv2.connectedComponentsWithStats(mask)
    if len(stats) <= 1:
        return None
    x, y, width, height, area = map(int, stats[1 + np.argmax(stats[1:, 4])])
    if not 0.04 <= area / (w * h) <= 0.72 or width * height > 0.85 * w * h:
        return None
    return x / w, y / h, (x + width) / w, (y + height) / h


def _tilt(edges: npt.NDArray[np.uint8]) -> bool:
    h, w = edges.shape
    if min(h, w) < 80:
        return False
    lines = cv2.HoughLinesP(
        edges,
        1,
        np.pi / 360,
        threshold=max(35, w // 6),
        minLineLength=round(0.45 * w),
        maxLineGap=max(3, w // 28),
    )
    if lines is None:
        return False
    # 只检查横跨画面中部、接近水平的长直线。竖线或对角线不作地平线处理。
    candidates = []
    for x0, y0, x1, y1 in lines.reshape(-1, 4):
        angle = math.degrees(math.atan2(abs(int(y1 - y0)), abs(int(x1 - x0))))
        if angle <= 14 and 0.15 * h < (y0 + y1) / 2 < 0.85 * h:
            candidates.append((abs(int(x1 - x0)), angle))
    return bool(candidates and max(candidates)[1] >= 2.5)


def inspect_photo(
    color: npt.NDArray[np.uint8], faces: Box | None, detect_defects: bool
) -> tuple[Box | None, tuple[str, ...]]:
    gray = np.asarray(
        cv2.cvtColor(downscale_if_needed(color, 768), cv2.COLOR_BGR2GRAY), dtype=np.uint8
    )
    subject = faces or subject_box(gray)
    if not detect_defects:
        return subject, ()
    hints = []
    if np.mean(gray >= 252) >= 0.05:
        hints.append("高光溢出")
    if np.mean(gray <= 3) >= 0.05:
        hints.append("暗部细节丢失")
    edges = np.asarray(cv2.Canny(cv2.GaussianBlur(gray, (3, 3), 0), 60, 140), dtype=np.uint8)
    if _tilt(edges):
        hints.append("疑似地平线倾斜")
    h, w = gray.shape
    background = np.ones((h, w), dtype=bool)
    if subject:
        left, top, right, bottom = subject
        touching = sum(z <= 0.01 for z in (left, top, 1 - right, 1 - bottom))
        if touching and (faces or touching <= 2):
            hints.append("疑似主体截断")
        background[int(top * h) : math.ceil(bottom * h), int(left * w) : math.ceil(right * w)] = (
            False
        )
    else:
        background[h // 5 : 4 * h // 5, w // 5 : 4 * w // 5] = False
    if background.mean() > 0.12 and np.mean(edges[background] > 0) >= 0.14:
        hints.append("背景可能杂乱")
    return subject, tuple(hints)
