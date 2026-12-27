"""高分图预览组件辅助：把 ScoringResult 转成 Gradio Gallery 所需格式。"""

from __future__ import annotations

from flashgaze.models.schemas import ImageScore, SelectionScore
from flashgaze.webui.runner import ScoringResult


def build_gallery_items(
    result: ScoringResult | None,
    *,
    only_selected: bool = False,
    min_score: float | None = None,
    limit: int | None = None,
    keyword: str = "",
    category: str = "",
    person: str = "",
) -> list[tuple[str, str]]:
    """把评分结果转成 (path, caption) 列表，供 gr.Gallery 直接消费。

    - only_selected: 仅展示入选图
    - min_score: 仅展示分数 >= 该值的图
    - limit: 最多展示多少张（已按分数降序，截取前 N 张）
    """
    if not result or not result.scored:
        return []

    items: list[tuple[str, str]] = []
    kw = keyword.strip().lower() if keyword else ""
    for s in result.scored:
        if s.error or (isinstance(s, SelectionScore) and s.unavailable):
            continue
        if only_selected and not s.selected:
            continue
        if min_score is not None and s.score < min_score:
            continue
        if kw and not _matches(s, kw):
            continue
        if not _group_match(s, category, person):
            continue
        items.append((s.path, _caption(s)))
        if limit and len(items) >= limit:
            break
    return items


def _caption(s: ImageScore) -> str:
    """单图说明文字：分数 + 入选标记 + VLM 理由。"""
    parts = [f"{s.file}", f"分数 {s.score:.2f}"]
    if isinstance(s, SelectionScore):
        parts.insert(0, f"#{s.photo_id}")
        parts.append(s.selection_reason)
        parts.extend([*s.tags, *s.people, *s.defects])
        if s.crop_warning:
            parts.append(s.crop_warning)
        if s.expression:
            parts.append(s.expression)
        if s.manual:
            parts.append("手动保留" if s.manual == "keep" else "手动排除")
    if s.selected:
        parts.append("★入选")
    if s.vlm_reason:
        parts.append(s.vlm_reason)
    if s.deduped:
        parts.append("去重")
    return " | ".join(parts)


def _group_match(photo: ImageScore, category: str, person: str) -> bool:
    name = (person or "").strip()
    if name.isdigit():
        name = "人物 " + name
    if (
        category
        and category != "全部"
        and (not isinstance(photo, SelectionScore) or category not in photo.tags)
    ):
        return False
    return not name or (isinstance(photo, SelectionScore) and name in photo.people)


def _matches(photo: ImageScore, kw: str) -> bool:
    if isinstance(photo, SelectionScore):
        if kw.startswith("#") and kw[1:].isdigit():
            return kw == f"#{photo.photo_id}"
        if kw in photo.selection_reason.lower() or kw in photo.expression.lower():
            return True
        if (
            any(kw in label.lower() for label in [*photo.tags, *photo.defects, photo.capture_date])
            or kw in photo.people
        ):
            return True
    return kw in photo.file.lower() or kw in (photo.vlm_reason or "").lower()


def filter_rows(
    result: ScoringResult | None,
    *,
    only_selected: bool = False,
    min_score: float | None = None,
    keyword: str = "",
    category: str = "",
    person: str = "",
) -> list[list[object]]:
    """按条件筛选表格行。返回与 ScoringResult.to_rows 同结构的子集。"""
    if not result:
        return []
    rows: list[list[object]] = []
    kw = keyword.strip().lower() if keyword else ""
    for s in result.scored:
        if only_selected and not s.selected:
            continue
        if min_score is not None and s.score < min_score:
            continue
        if kw and not _matches(s, kw):
            continue
        if not _group_match(s, category, person):
            continue
        rows.append(_row_for(s))
    return rows


def _row_for(s: ImageScore) -> list[object]:
    """展示行，复用 ImageScore.to_display_row()（C-09 单一来源，
    与 ScoringResult.to_rows 同结构，不再各自硬编码取值）。"""
    return s.to_display_row()
