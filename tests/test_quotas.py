"""数量、重叠标签与人工决定的契约。"""

from __future__ import annotations

import itertools
import random
from pathlib import Path
from typing import Any

import pytest

from flashgaze.core.annotations import DIMENSIONS
from flashgaze.core.preferences import update_preferences
from flashgaze.core.quotas import Quota, _solve, choose
from flashgaze.core.review import Review, _edit
from flashgaze.models.schemas import SelectionScore


def sample() -> Review:
    rows = []
    for i, (day, tags, style, grade) in enumerate(
        [
            (1, ["风景", "海边"], "冷色调", 6),
            (1, ["合照", "海边"], "暖色调", 7),
            (2, ["风景"], "冷色调", 8),
            (3, ["风景", "合照"], "暖色调", 9),
            (1, ["美食"], "胶片", 7),
            (2, ["合照"], "复古", 6),
        ],
        1,
    ):
        rows.append(
            SelectionScore(
                f"{i}.png",
                f"{i}.png",
                90,
                90,
                None,
                0,
                100 - 5 * i,
                photo_id=i,
                group_id=i,
                capture_date=f"2026-09-{day:02d}",
                selection_target=3,
                vision={
                    "caption": "实测描述",
                    "tags": tags,
                    "styles": [style],
                    "ratings": dict.fromkeys(DIMENSIONS, grade),
                    "reason": "测试",
                },
            )
        )
    return Review("trip", 1, rows, {})


def test_quota_crosses_axes_and_policy_does_not_change_raw_score() -> None:
    review = sample()
    old = [r.score for r in review.scores]
    result = choose(
        review, {"per_day": 1, "quotas": [{"tag": "风景", "ratio": 0.5}, {"tag": "合照", "min": 2}]}
    )
    assert set(result["ordered_ids"]) == {2, 3, 4}
    assert not result["warnings"]
    assert result["quotas"][-2]["min"] == 2
    assert choose(review, {"mode": "aesthetic", "top": 1})["ordered_ids"] == [4]
    assert choose(review, {"mode": "technical", "top": 1})["ordered_ids"] == [1]
    assert choose(review, {"prefer": ["胶片"], "avoid": ["暖色调"], "eligible": [5, 6]})[
        "ordered_ids"
    ] == [5]
    assert old == [r.score for r in review.scores]


def test_required_keep_exclusion_and_reset_have_distinct_automatic_results() -> None:
    review = sample()
    result = choose(
        review,
        {
            "top": 1,
            "mode": "technical",
            "keep": [5, 6],
            "exclude": [1],
            "threshold": 85,
            "quotas": [{"tag": "美食", "max": 0}],
        },
    )
    assert result["ordered_ids"] == [5, 6]
    assert len(result["warnings"]) >= 3
    _edit(review, "reset", None, None)
    assert [r.photo_id for r in review.scores if r.selected] == [1]
    assert not any(r.manual for r in review.scores)


def test_quality_floor_duplicates_eyes_and_missing_evidence() -> None:
    review = sample()
    a, b = review.scores[:2]
    b.group_id = a.group_id
    a.eye_state, b.eye_state = "closed", "open"
    a.face_count = b.face_count = 2
    assert choose(review, {"top": 1, "mode": "technical"})["ordered_ids"] == [2]
    b.eye_state = "unknown"
    assert choose(review, {"top": 1, "mode": "technical"})["ordered_ids"] == [1]
    for r in review.scores:
        r.vision = {}
        r.capture_date = ""
    limited = choose(
        review, {"top": 5, "threshold": 90, "per_day": 2, "quotas": [{"tag": "沙滩", "min": 2}]}
    )
    assert limited["shortfall"] == 4 and limited["quotas"][0]["actual"] == 0
    assert any("尚未看图" in w for w in limited["warnings"])
    assert any("拍摄日期" in w for w in limited["warnings"])


@pytest.mark.parametrize(
    "bad",
    [
        {"mode": "other"},
        {"top": True},
        {"top": -1},
        {"threshold": 101},
        {"threshold": float("nan")},
        {"keep": [2], "exclude": [2]},
        {"keep": [21]},
        {"eligible": [0]},
        {"exclude": [3, 3]},
        {"per_day": "1"},
        {"personalize": 1},
        {"prefer": "暖色调"},
        {"quotes": []},
        {"quotas": [{"tag": "海边", "ratio": 1.1}]},
        {"quotas": [{"date": "2020-02-30", "min": 1}]},
        {"quotas": [{"tag": "海边", "min": 3, "max": 2}]},
        {"quotas": [{"tag": "海边", "count": 3, "min": 1}]},
        {"quotas": [{"tag": "海边", "date": "2026-09-01", "min": 1}]},
        {"quotas": [{}]},
    ],
)
def test_invalid_rules(bad: dict[str, Any]) -> None:
    with pytest.raises(ValueError):
        choose(sample(), bad)


def test_small_quota_solver_matches_exhaustive_feasibility() -> None:
    rng = random.Random(53)
    for _ in range(80):
        rows = sample().scores
        for row in rows:
            row.group_id = rng.randint(1, 5)
        quota = [
            Quota("tag", name, rng.randint(0, 2), rng.choice([2, 3, None]))
            for name in ("海边", "合照", "风景", "暖色调")
        ]
        top = rng.randint(1, 4)
        selected, bounded = _solve(rows, [], top, quota)
        assert not bounded

        def cost(group: tuple[SelectionScore, ...], rules: list[Quota] = quota) -> tuple[int, int]:
            missing = 0
            for q in rules:
                count = sum(q.applies(r) for r in group)
                if q.high is not None and count > q.high:
                    return 999, 0
                missing += max(0, q.low - count)
            return missing, -len(group)

        valid = [
            part
            for n in range(top + 1)
            for part in itertools.combinations(rows, n)
            if len({r.group_id for r in part}) == len(part)
        ]
        actual = tuple(r for r in rows if r.photo_id in selected)
        assert actual in valid
        assert cost(actual) == min(cost(part) for part in valid)


def test_preference_style_whitelist_and_no_implicit_learning(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(Path, "home", classmethod(lambda cls: tmp_path))
    review = sample()
    assert update_preferences("show")["samples"] == 0
    rows = [review.scores[0], review.scores[1]]
    rows[0].manual, rows[1].manual = "keep", "exclude"
    rows[0].vision["styles"].append("私人名称")
    update_preferences("learn", contribution=(review.preference_key, rows * 10))
    assert update_preferences("show")["active"]
    assert "私人名称" not in (tmp_path / ".flashgaze/preferences/preferences.json").read_text(
        "utf8"
    )
    result = sample()
    choose(result, {"personalize": True})
    assert result.scores[0].preference_adjustment > 0 and result.scores[1].preference_adjustment < 0
    update_preferences("pause")
    choose(result, {"personalize": True})
    assert not any(r.preference_adjustment for r in result.scores)
    assert "已暂停" in result.scores[0].analysis_warning
    result.scores[0].analysis_warning += "；需要复核"
    choose(result, {"personalize": False})
    assert result.scores[0].analysis_warning == "需要复核"
    assert update_preferences("clear")["samples"] == 0
