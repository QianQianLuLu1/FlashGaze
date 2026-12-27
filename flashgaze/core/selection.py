"""评分和清理共用的入选规则。

按分数降序、路径升序排列可评分项的临时列表。threshold 优先于 top，
top 缺失或小于 1 时回退到默认值。已标记的重复图仍占前 N 名中的位置，
最后取消其入选标记。新版模式先过滤副本及低于门槛的照片，再按名额入选。清理只考虑未入选
且没有评分错误的图片。两条调用路径的对照见 tests/test_selection_contract.py。
"""

from __future__ import annotations

from collections import Counter
from heapq import heappop, heappush

from flashgaze.core.presets import rank_key
from flashgaze.defaults import DEFAULT_TOP
from flashgaze.models.schemas import Config, ImageScore, SelectionScore

_Group = tuple[tuple[str, tuple[str, ...]], ...]


def _balanced(rows: list[SelectionScore], axes: str, limit: int) -> None:
    """按原始分移动五分窗口。相同日期、场景与人物组合只需比较组内第一张。"""
    if not rows:
        return
    if len(rows) <= limit:
        for row in rows:
            row.selected = True
        return
    names = {"date": "日期", "scene": "场景", "people": "人物"}
    requested = axes.split(",") if axes else []
    if rows[0].preset == "grid9" and "scene" not in requested:
        requested.append("scene")

    def labels(row: SelectionScore, key: str) -> tuple[str, ...]:
        if key == "date":
            return (row.capture_date,) if row.capture_date else ()
        if key == "scene":
            return tuple(sorted(tag for tag in row.tags if tag != "其他"))
        return tuple(sorted(row.people))

    varied = [k for k in requested if len({v for r in rows for v in labels(r, k)}) > 1]
    if not varied and not any(r.preset_fit or r.preference_adjustment for r in rows):
        for row in rows[:limit]:
            row.selected = True
        return

    counts: Counter[tuple[str, str]] = Counter()
    candidates: dict[_Group, list[tuple[float, int]]] = {}

    def group(row: SelectionScore) -> _Group:
        return tuple((k, values) for k in varied if (values := labels(row, k)))

    def novelty(key: str, values: tuple[str, ...]) -> float:
        return 1 / (1 + min(counts[key, v] for v in values))

    def priority(g: _Group) -> tuple[float, float, int]:
        # 负号将最小堆中的首项还原为最高分，平分时沿用原始分及路径顺序。
        rank, index = candidates[g][0]
        return sum(novelty(k, v) for k, v in g), -rank, -index

    first = end = 0
    for _ in range(limit):
        while rows[first].selected:
            first += 1
        best = rows[first]
        while end < len(rows) and rows[end].score >= best.score - 5:
            row = rows[end]
            heappush(candidates.setdefault(group(row), []), (-rank_key(row), end))
            end += 1
        chosen = max(candidates, key=priority)
        if priority(chosen)[0] > priority(group(best))[0]:
            baseline = {k: novelty(k, v) for k, v in group(best)}
            why = "、".join(names[k] for k, v in chosen if novelty(k, v) > baseline.get(k, 0))
            winner = rows[candidates[chosen][0][1]]
            winner.selection_reason += f"，分数接近时均衡覆盖{why}"
        _, index = heappop(candidates[chosen])
        rows[index].selected = True
        if not candidates[chosen]:
            del candidates[chosen]
        for k, values in chosen:
            counts.update((k, v) for v in values)


def mark_selected(results: list[ImageScore], config: Config) -> list[ImageScore]:
    """按 config 的 threshold/top 统一重算 selected（原地修改并返回同一引用）。

    Args:
        results: 评分结果列表（允许携带既有 selected 标志，将被覆盖重算）。
        config: 装配后的 Config（消费 ``threshold`` / ``top`` 两旋钮）。

    Returns:
        输入列表本身。原地更新入选标记，不改变列表顺序。
    """
    valid = [r for r in results if not r.error]
    valid.sort(key=lambda s: (-s.score, s.path))
    if config.selection_mode:
        remaining = config.top if config.top and config.top > 0 else DEFAULT_TOP
        for r in results:
            r.selected = False
        if (config.balance or config.preset) and all(isinstance(r, SelectionScore) for r in valid):
            _balanced(
                [
                    r
                    for r in valid
                    if isinstance(r, SelectionScore)
                    and not r.deduped
                    and (config.threshold is None or r.score >= config.threshold)
                ],
                config.balance,
                remaining,
            )
            return results
        if config.personalize:
            valid.sort(
                key=lambda r: (
                    -(r.score + (r.preference_adjustment if isinstance(r, SelectionScore) else 0))
                )
            )
        for r in valid:
            if r.deduped or (config.threshold is not None and r.score < config.threshold):
                continue
            r.selected = True
            remaining -= 1
            if not remaining:
                break
        return results
    if config.threshold is not None:
        for r in valid:
            r.selected = r.score >= config.threshold
    else:
        # top 必须 >=1，禁止 0/负数把整批标为未入选（清理模式会据此删光）
        top_n = (
            max(DEFAULT_TOP, 1)
            if config.top is None or config.top < 1
            else min(config.top, len(valid))
        )
        for r in valid[:top_n]:
            r.selected = True
        for r in valid[top_n:]:
            r.selected = False
    for r in results:
        if r.deduped:
            r.selected = False
    return results
