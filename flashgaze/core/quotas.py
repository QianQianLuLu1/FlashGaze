"""按用户指定的配额选片。所有排名只作用于本次选择，永不改技术分。"""

from __future__ import annotations

import math
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date
from typing import Any

from flashgaze.core.album import ids, photo
from flashgaze.core.annotations import aesthetic, labels, short_text, words
from flashgaze.core.preferences import personalize, reset_preference
from flashgaze.core.presets import arrange
from flashgaze.core.review import Review
from flashgaze.defaults import DEFAULT_TOP
from flashgaze.models.schemas import SelectionScore

_RULES = {
    "top",
    "threshold",
    "mode",
    "keep",
    "exclude",
    "eligible",
    "per_day",
    "quotas",
    "prefer",
    "avoid",
    "personalize",
}


@dataclass(frozen=True)
class Quota:
    axis: str
    name: str
    low: int
    high: int | None

    def applies(self, row: SelectionScore) -> bool:
        if self.axis == "date":
            return self.name == row.capture_date
        return self.name in labels(row)


def integer(value: object, minimum: int = 0) -> int:
    if type(value) is not int or not minimum <= value <= 1_000_000:
        raise ValueError(f"需要 {minimum} 到 1000000 的整数")
    return value


def _quotas(
    rules: dict[str, Any],
    rows: list[SelectionScore],
    top: int,
    eligible: set[int],
) -> list[Quota]:
    per_day = integer(rules.get("per_day", 0))
    days = sorted(
        {r.capture_date for r in rows if r.capture_date and not r.error and r.photo_id in eligible}
    )
    quotas = [Quota("date", day, per_day, None) for day in days] if per_day else []
    extra = rules.get("quotas", [])
    if not isinstance(extra, list) or len(extra) > 64:
        raise ValueError("quotas 应为最多 64 条规则的数组")
    for spec in extra:
        if not isinstance(spec, dict) or spec.keys() - {
            "tag",
            "date",
            "min",
            "max",
            "count",
            "ratio",
        }:
            raise ValueError("配额仅支持 tag 或 date 及 min、max、count、ratio")
        if ("tag" in spec) == ("date" in spec) or len(spec) < 2:
            raise ValueError("每条配额需指定一个 tag 或 date 以及数量限制")
        axis = "tag" if "tag" in spec else "date"
        name = short_text(spec[axis], 48)
        if axis == "date" and date.fromisoformat(name).isoformat() != name:
            raise ValueError("日期需要 YYYY-MM-DD")
        if "count" in spec and len(spec) != 2:
            raise ValueError("精确数量 count 不能同时指定 min、max 或 ratio")
        low = integer(spec.get("count", spec.get("min", 0)))
        high = (
            integer(spec.get("count", spec.get("max")))
            if "count" in spec or "max" in spec
            else None
        )
        if "ratio" in spec:
            ratio = spec["ratio"]
            if type(ratio) not in (int, float) or not 0 <= ratio <= 1:
                raise ValueError("ratio 为 0–1 的最低占比")
            low = max(low, math.ceil(top * ratio - 1e-9))
        if high is not None and high < low:
            raise ValueError("配额上限不能低于下限")
        quotas.append(Quota(axis, name, low, high))
    return quotas


def _rank(row: SelectionScore, mode: str, prefer: set[str], avoid: set[str]) -> float:
    tech, quality = row.score, aesthetic(row)
    # 未读图没有审美评价。综合排序给它中性位置，审美优先时排在已评价图之后。
    if mode == "balanced":
        rank = 0.55 * tech + 0.45 * (quality if quality is not None else 50)
    elif mode == "aesthetic":
        rank = 0.15 * tech + 0.85 * (quality if quality is not None else -100)
    else:
        rank = tech
    values = labels(row)
    return rank + row.preference_adjustment + 10 * (len(values & prefer) - len(values & avoid))


def _solve(
    order: list[SelectionScore],
    fixed: list[SelectionScore],
    top: int,
    quotas: list[Quota],
) -> tuple[set[int], bool]:
    """先按排名补位，配额不足时优先填缺。复杂重叠用按组的有界动态规划消除贪心误差。"""
    fixed_groups = {r.group_id for r in fixed}
    pool = [r for r in order if r.group_id not in fixed_groups]
    slots = max(0, top - len(fixed))
    hits = {
        r.photo_id: tuple(i for i, rule in enumerate(quotas) if rule.applies(r))
        for r in [*fixed, *pool]
    }
    initial = Counter(i for r in fixed for i in hits[r.photo_id])
    ranks = {r.photo_id: len(pool) - n for n, r in enumerate(pool)}

    def allowed(n: int, counts: Counter[int]) -> bool:
        for i in hits[n]:
            high = quotas[i].high
            if high is not None and counts[i] >= high:
                return False
        return True

    def prefer_rank(first: list[SelectionScore]) -> tuple[set[int], Counter[int]]:
        picked: set[int] = set()
        groups: set[int] = set()
        counts = initial.copy()
        for row in first:
            if len(picked) >= slots:
                break
            n = row.photo_id
            if row.group_id not in groups and allowed(n, counts):
                groups.add(row.group_id)
                counts.update(hits[n])
                picked.add(n)
        return picked, counts

    def missing(counts: Counter[int]) -> int:
        return sum(max(0, q.low - counts[i]) for i, q in enumerate(quotas))

    selected, actual = prefer_rank(pool)
    if not quotas or slots == 0 or (len(selected) == slots and not missing(actual)):
        return selected, False

    # 先让尽可能多的不同条件受益。无论是否有解都返回一份遵守上限的候选。
    groups: set[int] = set()
    first: list[SelectionScore] = []
    counts = initial.copy()
    while len(first) < slots and missing(counts):
        best = None
        gain = 0
        for row in pool:
            if row.group_id in groups or not allowed(row.photo_id, counts):
                continue
            benefit = sum(counts[i] < quotas[i].low for i in hits[row.photo_id])
            if benefit > gain:
                best, gain = row, benefit
        if best is None:
            break
        first.append(best)
        counts.update(hits[best.photo_id])
        groups.add(best.group_id)
    candidate, current = prefer_rank(first + pool)
    if (missing(current), -len(candidate)) < (missing(actual), -len(selected)):
        selected, actual = candidate, current
    if len(selected) == slots and not missing(actual):
        return selected, False

    # 一个近重复组可以有多种标签组合，但相同组合只需保留排名最高的照片。
    choices: dict[int, dict[tuple[int, ...], int]] = defaultdict(dict)
    for row in pool:
        choices[row.group_id].setdefault(hits[row.photo_id], row.photo_id)
    if (
        slots >= len(choices)
        and all(len(g) == 1 for g in choices.values())
        and all(q.high is None for q in quotas)
    ):
        return selected, False

    # 状态只记已用名额与仍影响决策的计数。触及资源上限时显式报告尚未穷尽的组合。
    if len(quotas) > 48 or slots > 500:
        return selected, True
    start = tuple(initial[i] for i in range(len(quotas)))
    states: dict[tuple[int, ...], tuple[int, tuple[int, ...]]] = {(0, *start): (0, ())}
    work = 0
    for group in choices.values():
        more = states.copy()
        for key, (value, picked) in states.items():
            if key[0] >= slots:
                continue
            for affected, number in group.items():
                work += 1
                if work > 400_000 or len(more) > 16_000:
                    return selected, True
                update = list(key)
                update[0] += 1
                for i in affected:
                    limit = quotas[i].high
                    if limit is not None and update[i + 1] >= limit:
                        break
                    if limit is not None or update[i + 1] < quotas[i].low:
                        update[i + 1] += 1
                else:
                    k = tuple(update)
                    score = value + ranks[number]
                    if k not in more or score > more[k][0]:
                        more[k] = (score, (*picked, number))
        states = more
    winner = min(
        states,
        key=lambda k: (
            sum(max(0, q.low - k[i + 1]) for i, q in enumerate(quotas)),
            -k[0],
            -states[k][0],
        ),
    )
    return set(states[winner][1]), False


def choose(review: Review, rules: dict[str, Any]) -> dict[str, Any]:
    """保留人工决定，重复筛选不会把旧的自动决定当作用户偏好。"""
    rows = review.scores
    if rules.keys() - _RULES:
        raise ValueError(f"未知规则：{', '.join(sorted(rules.keys() - _RULES))}")
    top = integer(rules.get("top", rows[0].selection_target or DEFAULT_TOP), 1)
    floor = rules.get("threshold", rows[0].selection_threshold)
    if floor is not None and (type(floor) not in (int, float) or not 0 <= floor <= 100):
        raise ValueError("threshold 需在 0–100 之间")
    mode = rules.get("mode", "balanced")
    if mode not in ("technical", "balanced", "aesthetic"):
        raise ValueError("mode 应为 technical、balanced 或 aesthetic")
    if type(rules.get("personalize", False)) is not bool:
        raise ValueError("personalize 需要布尔值")
    prefer, avoid = set(words(rules.get("prefer", []))), set(words(rules.get("avoid", [])))
    keep = set(ids(rules.get("keep", [])))
    exclude = set(ids(rules.get("exclude", [])))
    eligible = set(ids(rules["eligible"])) if "eligible" in rules else {r.photo_id for r in rows}
    if keep & exclude:
        raise ValueError("同一编号不能同时保留和排除")
    for n in keep | exclude | eligible:
        photo(review, n)
    for r in rows:
        if r.photo_id in keep:
            r.manual = "keep"
        elif r.photo_id in exclude:
            r.manual = "exclude"
        if r.manual == "keep" and (r.unavailable or r.error):
            raise ValueError(f"手动保留的 #{r.photo_id} 已变化或损坏，先核对原图")
        reset_preference(r)
        r.selection_reason = ""
    if rules.get("personalize"):
        personalize(rows)
    quotas = _quotas(rules, rows, top, eligible)
    fixed = [r for r in rows if r.manual == "keep"]
    automatic_pool = [
        r
        for r in rows
        if r.photo_id in eligible
        and not r.error
        and not r.unavailable
        and (floor is None or r.score >= floor)
    ]
    rank = {r.photo_id: _rank(r, mode, prefer, avoid) for r in [*automatic_pool, *fixed]}
    # 同组、同人数、相近清晰度才用睁眼提示替换，未知不视作睁眼。
    by_group: dict[tuple[int, int], list[SelectionScore]] = defaultdict(list)
    for r in automatic_pool:
        if r.face_count:
            by_group[r.group_id, r.face_count].append(r)
    for peers in by_group.values():
        for r in peers:
            if r.eye_state != "closed":
                continue
            alternatives = [
                p
                for p in peers
                if p.eye_state == "open"
                and p.score >= r.score - 10
                and p.sharpness >= r.sharpness * 0.65
            ]
            if alternatives:
                rank[r.photo_id] = min(
                    rank[r.photo_id], max(rank[p.photo_id] for p in alternatives) - 0.01
                )
    order = sorted(automatic_pool, key=lambda r: (-rank[r.photo_id], -r.score, r.photo_id))
    pool = [r for r in order if not r.manual]
    picked, bounded = _solve(pool, fixed, top, quotas)
    # 人工保留可能突破最低分、目标或组上限。reset 必须恢复完整的自动方案。
    automatic = (
        _solve(order, [], top, quotas)[0] if len(pool) != len(order) or fixed else picked.copy()
    )
    picked.update(r.photo_id for r in fixed)
    chosen = sorted(
        [r for r in rows if r.photo_id in picked], key=lambda r: (-rank[r.photo_id], r.photo_id)
    )
    groups = {r.group_id: r.photo_id for r in chosen}
    auto_groups = {r.group_id: r.photo_id for r in order if r.photo_id in automatic}
    positions = {n: i for i, n in enumerate(sorted(rank, key=lambda n: (-rank[n], n)), 1)}
    for r in rows:
        r.recommendation_order = positions.get(r.photo_id, 0)
        r.selected = r.photo_id in picked
        r.deduped = not r.selected and r.group_id in groups
        r.selection_target, r.selection_threshold = top, floor
        r.automatic_selected = r.photo_id in automatic
        r.automatic_deduped = not r.automatic_selected and r.group_id in auto_groups
        if r.error or r.unavailable:
            reason = "原图不可用"
        elif r.automatic_selected:
            reason = "、".join(q.name for q in quotas if q.applies(r)) or "按推荐顺序入选"
        elif r.automatic_deduped:
            reason = f"同组备选，推荐 #{auto_groups[r.group_id]}"
        elif floor is not None and r.score < floor:
            reason = "低于最低分"
        else:
            reason = "未满足筛选范围或超出名额"
        r.selection_reason = reason + r.selection_reason
    arrange(rows)
    review.undo.clear()
    results = []
    warnings = []
    for q in quotas:
        found = sum(q.applies(r) for r in chosen)
        if found < q.low:
            warnings.append(f"{q.name} 还差 {q.low - found} 张")
        if q.high is not None and found > q.high:
            warnings.append(f"手动保留使 {q.name} 超出上限 {found - q.high} 张")
        results.append({q.axis: q.name, "min": q.low, "max": q.high, "actual": found})
    if rules.get("per_day") and not any(q.axis == "date" for q in quotas):
        warnings.append("没有可用的拍摄日期，无法执行每日配额")
    if len(chosen) > top:
        warnings.append("手动保留数量超过目标，已保留全部指定照片")
    if len(chosen) < top:
        warnings.append("达标且不同组的候选不足，或受上限与排除条件限制")
    if any(floor is not None and r.score < floor for r in fixed):
        warnings.append("人工指定保留了低于最低分的照片")
    if bounded:
        warnings.append("配额组合过多，已返回当前方案，尚未验证是否有更优组合")
    if any(not r.vision for r in pool) and (
        prefer or avoid or any(q.axis == "tag" for q in quotas)
    ):
        warnings.append("部分照片尚未看图，内容配额只统计已知标签")
    if mode != "technical" and not any(aesthetic(r) is not None for r in pool):
        warnings.append("暂无审美评价，自动推荐沿用技术排序")
    return {
        "target": top,
        "shortfall": max(0, top - len(chosen)),
        "ordered_ids": [r.photo_id for r in chosen],
        "quotas": results,
        "warnings": list(dict.fromkeys(warnings)),
    }
