"""轻量去重与连拍择优。只在当前批次保留缩略特征，不保存图像或关键点。"""

from __future__ import annotations

from collections import Counter, defaultdict, deque
from collections.abc import Iterator, Mapping
from dataclasses import dataclass, fields
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import cv2
import numpy as np
import numpy.typing as npt
from PIL import Image

from flashgaze.core.presets import arrange, describe_preset, prepare_preset
from flashgaze.core.selection import mark_selected
from flashgaze.defaults import DEFAULT_DEDUP_THRESHOLD, DEFAULT_TOP
from flashgaze.models.schemas import Config, ImageScore, PortraitHints, SelectionScore, TaggedScore

_BURST_SECONDS = 2.0


@dataclass(frozen=True)
class Frame:
    signature: int
    thumb: bytes
    aspect: float
    captured: float | None
    hints: PortraitHints | None = None
    capture_date: str = ""
    subject: tuple[float, float, float, float] | None = None
    defects: tuple[str, ...] = ()


def _captured(path: str) -> tuple[float | None, str]:
    """只使用拍摄时间，忽略文件复制/修改时间。兼容嵌套 EXIF 与顶层标签。"""
    try:
        with Image.open(path) as image:
            exif = image.getexif()
            detail = exif.get_ifd(34665) if 34665 in exif else exif
            raw = detail.get(36867, exif.get(36867))
            if not raw:
                return None, ""
            # OffsetTimeOriginal 与 SubSecTimeOriginal 可能位于外层 IFD。
            zone = str(detail.get(36881, exif.get(36881, ""))).strip(" \x00") or "+00:00"
            date = datetime.strptime(str(raw).strip(" \x00") + zone, "%Y:%m:%d %H:%M:%S%z")
            sub = str(detail.get(37521, exif.get(37521, ""))).strip(" \x00")
            seconds = (date - datetime(1970, 1, 1, tzinfo=timezone.utc)).total_seconds()
            return seconds + (
                float("0." + sub[:6]) if sub.isdigit() else 0
            ), date.date().isoformat()
    except Exception:  # noqa: BLE001 — 不同格式的损坏 EXIF 只影响连拍时间判断
        return None, ""


def frame_for(path: str, color: npt.NDArray[np.uint8], mode: str) -> Frame:
    """在 CV 工作进程中复用已经校正方向的 BGR 像素。"""
    small = cv2.resize(color, (32, 32), interpolation=cv2.INTER_AREA)
    gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY).astype(np.float32)
    block = cv2.dct(gray)[:8, :8].astype(np.float32).flatten()
    # 直流项只反映整体亮度；另用彩色缩略图排除同形不同色及平色误合并。
    bits = np.packbits(block > np.median(block[1:]))
    signature = int.from_bytes(bits.tobytes(), "big")
    thumb = cv2.resize(small, (12, 12), interpolation=cv2.INTER_AREA).tobytes()
    features = mode.split(":")
    smart = "smart" in features
    hints = None
    if smart:
        from flashgaze.core.portrait_engine import analyze_portrait

        hints = analyze_portrait(color, group_people="people" in features)
    captured, day = _captured(path) if smart or "local" in features else (None, "")
    subject = hints.bounds if hints else None
    defects: tuple[str, ...] = ()
    if "defects" in features or "layout" in features:
        from flashgaze.core.photo_quality import inspect_photo

        try:
            subject, defects = inspect_photo(color, subject, "defects" in features)
        except (cv2.error, ValueError, ArithmeticError):
            defects = ("图像分析未完成，请复核",)
    return Frame(
        signature, thumb, color.shape[1] / color.shape[0], captured, hints, day, subject, defects
    )


def try_frame(path: str, color: npt.NDArray[np.uint8], mode: str) -> Frame | None:
    """额外分析失败时保留已完成的 CV 评分，报告提示用户复核。"""
    try:
        return frame_for(path, color, mode)
    except Exception:  # noqa: BLE001 — 分组特征失败不可丢弃可评分的照片
        return None


def _buckets(frame: Frame) -> Iterator[tuple[int, int]]:
    # 汉明距离 <= 3 时四个 16 位块至少有一个完全相等。
    for shift in (0, 16, 32, 48):
        yield shift, (frame.signature >> shift) & 0xFFFF


def _similar(a: Frame, b: Frame, distance: int, burst: bool) -> bool:
    if abs(a.aspect / b.aspect - 1) > 0.04:
        return False
    if (a.signature ^ b.signature).bit_count() > (distance if burst else min(3, distance)):
        return False
    diff = cv2.norm(np.frombuffer(a.thumb, np.uint8), np.frombuffer(b.thumb, np.uint8), cv2.NORM_L1)
    return bool(diff / len(a.thumb) <= (22 if burst else 4))


def _groups(
    rows: list[SelectionScore], frames: dict[int, Frame], distance: int
) -> list[list[SelectionScore]]:
    """按时间确定组首。始终与组首比较，避免连续相似的照片串成跨场景大组。"""
    groups: list[list[SelectionScore]] = []
    buckets: dict[tuple[int, int], list[int]] = defaultdict(list)
    recent: deque[tuple[float, int]] = deque()

    def order(row: SelectionScore) -> tuple[float, str]:
        frame = frames.get(row.photo_id)
        at = frame.captured if frame else None
        return (at if at is not None else float("inf"), row.path)

    for row in sorted(rows, key=order):
        if row.error:
            continue
        current = frames.get(row.photo_id)
        if current is None:
            groups.append([row])
            continue
        now = current.captured
        if now is not None:
            while recent and now - recent[0][0] > _BURST_SECONDS:
                recent.popleft()
        nearby = {idx for _, idx in recent} if now is not None else set()
        candidates = nearby.copy()
        for key in _buckets(current):
            candidates.update(buckets[key])
        for idx in sorted(candidates):
            first = groups[idx][0]
            burst = idx in nearby and Path(row.path).parent == Path(first.path).parent
            if _similar(current, frames[first.photo_id], distance, burst):
                groups[idx].append(row)
                break
        else:
            idx = len(groups)
            groups.append([row])
            for key in _buckets(current):
                buckets[key].append(idx)
            if now is not None:
                recent.append((now, idx))
    return groups


def numbered(scores: list[ImageScore], config: Config) -> list[SelectionScore]:
    """编号仅由评分和完整路径产生，与扫描、并发完成顺序无关。"""
    rows = []
    target = config.top if config.top and config.top > 0 else DEFAULT_TOP
    threshold_only = config.threshold is not None and not config.selection_mode
    for index, s in enumerate(sorted(scores, key=lambda x: (-x.score, x.path)), 1):
        row = SelectionScore(
            **{f.name: getattr(s, f.name) for f in fields(ImageScore)},
            photo_id=index,
            group_id=index,
            selection_mode=config.selection_mode,
            preset=config.preset,
            selection_target=None if threshold_only else target,
            selection_threshold=config.threshold,
            automatic_selected=s.selected,
            automatic_deduped=s.deduped,
            tags=list(s.vlm_tags) if isinstance(s, TaggedScore) else [],
            tag_source="vlm" if isinstance(s, TaggedScore) else "",
        )
        rows.append(row)
    return rows


def _choose(group: list[SelectionScore], config: Config) -> tuple[SelectionScore, str]:
    """仅在同组且检测人数相同时比较眼睛状态，不拉低单图或整组的分数。"""
    eligible = [r for r in group if config.threshold is None or r.score >= config.threshold]
    pool = eligible or group
    best = min(pool, key=lambda r: (-r.score, r.path))
    if len(group) == 1:
        return best, "独立照片"
    if not config.smart_select:
        return best, "组内综合分最高"

    # 限制质量差距，避免用严重失焦、曝光不佳或漏检人物的照片替换。
    peers = [
        r
        for r in pool
        if r is best
        or (
            r.face_count == best.face_count
            and r.score >= best.score - 10
            and r.sharpness >= best.sharpness * 0.65
            and (
                best.face_sharpness is None
                or (r.face_sharpness is not None and r.face_sharpness >= best.face_sharpness * 0.65)
            )
        )
    ]
    open_eyes = [r for r in peers if r.eye_state == "open"]
    prefer_open = bool(open_eyes and any(r.closed_faces for r in peers))
    if prefer_open:
        peers = open_eyes
    if all(r.face_sharpness is not None for r in peers):
        winner = min(peers, key=lambda r: (-(r.face_sharpness or 0), -r.score, r.path))
    else:
        winner = min(peers, key=lambda r: (-r.sharpness, -r.score, r.path))
    if prefer_open:
        return winner, "同组优先睁眼照"
    if winner is not best:
        return winner, "同组人脸更清晰" if winner.face_count else "同组画面更清晰"
    return winner, "组内综合分最高"


def apply_selection(
    scores: list[ImageScore], config: Config, encodings: Mapping[str, object]
) -> None:
    """对全批统一分组、排名、补足。任务收尾和预评分合并也走同一入口。"""
    rows = numbered(scores, config)
    frames: dict[int, Frame] = {}
    for row in rows:
        row.deduped = False
        if row.error:
            row.selection_reason = "无法评分"
            continue
        frame = encodings.get(row.path)
        if isinstance(frame, Frame):
            frames[row.photo_id] = frame
            row.capture_date = frame.capture_date
            row.defects = list(frame.defects)
            if frame.hints is not None:
                hints = frame.hints
                row.analysis_warning = hints.warning
                if not hints.warning:
                    row.face_count = hints.face_count
                    row.face_sharpness = hints.sharpness
                    row.eye_state = hints.state
                    row.closed_faces = hints.closed
                    row.expression = hints.expression
            if row.preset:
                prepare_preset(row, frame.aspect, frame.subject, frame.thumb)
        else:
            row.analysis_warning = "无法判断相似度，按独立照片处理"
    if config.group_people:
        from flashgaze.core.portrait_engine import AlbumPeople

        album = AlbumPeople()
        for row in sorted(rows, key=lambda r: r.path):
            frame = frames.get(row.photo_id)
            if frame is None or frame.hints is None:
                continue
            row.people = album.match(frame.hints.vectors)
            if len(row.people) < frame.hints.face_count:
                row.analysis_warning = "部分人脸未能分组，请人工复核"
    if config.classify:
        from flashgaze.core.classification import classify_batch

        classify_batch(rows)
    distance = config.dedup_threshold
    groups = _groups(rows, frames, DEFAULT_DEDUP_THRESHOLD if distance is None else distance)
    for group in groups:
        winner, reason = _choose(group, config)
        for member in group:
            member.group_id = winner.photo_id
            member.deduped = member is not winner
            if member.deduped:
                member.selection_reason = f"同组备选，推荐 #{winner.photo_id}"
            else:
                member.selection_reason = reason
            if config.smart_select and member.face_count and member.eye_state != "open":
                cue = (
                    f"{member.closed_faces} 人疑似闭眼" if member.closed_faces else "眼睛状态不确定"
                )
                member.selection_reason += f"，{cue}，请复核"
    scores[:] = rows
    if config.personalize:
        from flashgaze.core.preferences import personalize

        personalize(rows)
    mark_selected(scores, config)
    arrange(rows)
    for row in rows:
        if row.preset and not row.error:
            row.selection_reason += "，" + describe_preset(row)
        row.automatic_selected = row.selected
        row.automatic_deduped = row.deduped
        if not row.selected and not row.deduped and not row.error:
            below = config.threshold is not None and row.score < config.threshold
            row.selection_reason += "，低于最低分" if below else "，超出名额"


def selection_summary(scores: list[ImageScore]) -> dict[str, Any]:
    """保持普通报告不变；智能报告说明未选满的原因及分析降级。"""
    if not scores or not isinstance(scores[0], SelectionScore):
        return {}
    first = scores[0]
    rows = [r for r in scores if isinstance(r, SelectionScore)]
    alternates = sum(r.automatic_deduped for r in rows)
    missing = max(0, (first.selection_target or 0) - sum(r.selected for r in rows))
    warnings = sorted({r.analysis_warning for r in rows if r.analysis_warning})
    return {
        "selection": {
            "mode": first.selection_mode or "review",
            "preset": first.preset,
            "presentation": [
                r.photo_id
                for r in sorted(rows, key=lambda r: r.presentation_order)
                if r.presentation_order
            ],
            "target": first.selection_target,
            "threshold": first.selection_threshold,
            "alternates": alternates,
            "suspected_closed": sum(r.closed_faces > 0 for r in rows),
            "shortfall": missing,
            "shortfall_reason": (
                "已按人工复选保留" if any(r.manual for r in rows) else "符合条件的独立照片不足"
            )
            if missing
            else "",
            "warnings": warnings,
            "tags": dict(Counter(tag for r in rows for tag in r.tags)),
            "people": dict(Counter(person for r in rows for person in r.people)),
            "defects": dict(Counter(hint for r in rows for hint in r.defects)),
            "dates": dict(
                sorted(
                    Counter(r.capture_date for r in rows if r.selected and r.capture_date).items()
                )
            ),
        }
    }
