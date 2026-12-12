"""core/selection.py 入选算法单测（P2-3.2，全分支覆盖）。

分支矩阵（tasks.md §3.2）：threshold 命中/未命中、top 正常/None/<1（回退
下界保护）/top>len(valid)、含 error 项（不参与）、含 deduped 项（强制
不入选）、空列表/全 error 列表、排序稳定性（同分按 path）、原地修改且
返回同一引用。
"""

from __future__ import annotations

from pathlib import Path

import pytest

from flashgaze.core.selection import mark_selected
from flashgaze.models.schemas import Config, ImageScore
from tests.factories import make_config_direct, make_score


def _cfg(**overrides: object) -> Config:
    """测试 Config（默认模板 no_vlm=True/top=30，top/threshold 经 overrides）。"""
    return make_config_direct(**overrides)  # type: ignore[arg-type]


def _batch(entries: list[tuple[str, float]]) -> list[ImageScore]:
    """构造 (文件名, 分数) 批次（路径固定 /ws/<name>）。"""
    return [make_score(file=name, path=Path("/ws") / name, score=score) for name, score in entries]


def _names_selected(results: list[ImageScore]) -> set[str]:
    return {r.file for r in results if r.selected}


# ── threshold 分支 ─────────────────────────────────────


def test_threshold_selects_above_or_equal() -> None:
    """threshold=75：>=75 入选（边界值本身命中），<75 落选。"""
    scored = _batch([("a.jpg", 90.0), ("b.jpg", 75.0), ("c.jpg", 74.9)])
    mark_selected(scored, _cfg(threshold=75.0))
    assert _names_selected(scored) == {"a.jpg", "b.jpg"}


def test_threshold_misses_all() -> None:
    """全批低于 threshold：零入选。"""
    scored = _batch([("a.jpg", 10.0), ("b.jpg", 20.0)])
    mark_selected(scored, _cfg(threshold=80.0))
    assert _names_selected(scored) == set()


# ── top 分支 ───────────────────────────────────────────


def test_top_normal_selects_highest() -> None:
    """top=2：分数最高的两张入选（乱序输入验证排序）。"""
    scored = _batch([("low.jpg", 10.0), ("high.jpg", 90.0), ("mid.jpg", 50.0)])
    mark_selected(scored, _cfg(top=2))
    assert _names_selected(scored) == {"high.jpg", "mid.jpg"}


def test_top_none_falls_back_to_default_30() -> None:
    """top=None：退回 DEFAULT_TOP=30（绝不清空）。"""
    scored = _batch([(f"img{i:02d}.jpg", 100.0 - i) for i in range(35)])
    mark_selected(scored, _cfg(top=None))
    assert len(_names_selected(scored)) == 30


def test_top_below_1_falls_back_to_default() -> None:
    """top=0/<1：下界保护退回默认 30，禁止清空整批（清理模式删光防线）。"""
    scored = _batch([(f"img{i:02d}.jpg", 100.0 - i) for i in range(5)])
    mark_selected(scored, _cfg(top=0))
    assert len(_names_selected(scored)) == 5  # min(30, 5) = 5 全入选


def test_top_exceeds_len_selects_all() -> None:
    """top=100 > len(valid)=3：全入选（min 钳制）。"""
    scored = _batch([("a.jpg", 30.0), ("b.jpg", 20.0), ("c.jpg", 10.0)])
    mark_selected(scored, _cfg(top=100))
    assert len(_names_selected(scored)) == 3


# ── 排序稳定性（M-04 二级键）──────────────────────────


def test_tie_break_by_full_path() -> None:
    """同分按全路径升序：跨目录同名同分时确定性入选（与输入顺序无关）。"""
    forward = [
        make_score(file="dup.jpg", path="/b_dir/dup.jpg", score=80.0),
        make_score(file="dup.jpg", path="/a_dir/dup.jpg", score=80.0),
    ]
    mark_selected(forward, _cfg(top=1))
    assert [r.selected for r in forward] == [False, True]  # a_dir 路径小者入选

    backward = [
        make_score(file="dup.jpg", path="/a_dir/dup.jpg", score=80.0),
        make_score(file="dup.jpg", path="/b_dir/dup.jpg", score=80.0),
    ]
    mark_selected(backward, _cfg(top=1))
    assert [r.selected for r in backward] == [True, False]  # 与输入序无关


def test_top_picks_highest_score_regardless_of_input_order() -> None:
    """top=1 在乱序输入下选中最高分（排序后取前 N）。"""
    scored = _batch([("z.jpg", 5.0), ("a.jpg", 99.0), ("m.jpg", 50.0)])
    mark_selected(scored, _cfg(top=1))
    assert _names_selected(scored) == {"a.jpg"}


# ── error / deduped 交互 ───────────────────────────────


def test_error_items_not_participating() -> None:
    """error 项不参与 top-N（名额只给 valid 项），也不被置入选。"""
    scored = [
        make_score(file="good.jpg", path="/ws/good.jpg", score=50.0),
        make_score(file="bad.jpg", path="/ws/bad.jpg", score=99.0, error="解码失败"),
    ]
    mark_selected(scored, _cfg(top=1))
    # bad 虽 99 分但 error → 不占 top 名额；good 是唯一 valid → 入选
    assert _names_selected(scored) == {"good.jpg"}


def test_deduped_forced_unselected() -> None:
    """deduped=True 强制不入选（优先级高于 top）——top=2 时名额含 dup 亦被清。"""
    scored = [
        make_score(file="dup.jpg", path="/ws/dup.jpg", score=99.0, deduped=True),
        make_score(file="keep.jpg", path="/ws/keep.jpg", score=50.0),
    ]
    mark_selected(scored, _cfg(top=2))
    # 两项均进 top=2 名额；dup 被 deduped 强制清，仅 keep 留存
    assert _names_selected(scored) == {"keep.jpg"}


def test_deduped_counts_toward_top_quota() -> None:
    """deduped 项参与 top 名额计数（占位后又被覆盖——与 _reselect 现状一致）。"""
    scored = [
        make_score(file="dup.jpg", path="/ws/dup.jpg", score=99.0, deduped=True),
        make_score(file="a.jpg", path="/ws/a.jpg", score=80.0),
        make_score(file="b.jpg", path="/ws/b.jpg", score=70.0),
    ]
    mark_selected(scored, _cfg(top=1))
    # top=1 名额被 dup 占据后被清 → a/b 均落选（名额计数含 deduped 的现状语义）
    assert _names_selected(scored) == set()


def test_deduped_forced_unselected_under_threshold() -> None:
    """threshold 分支下 deduped 同样被强制清（末尾覆盖对两分支生效）。"""
    scored = [
        make_score(file="dup.jpg", path="/ws/dup.jpg", score=90.0, deduped=True),
        make_score(file="keep.jpg", path="/ws/keep.jpg", score=85.0),
    ]
    mark_selected(scored, _cfg(threshold=80.0))
    assert _names_selected(scored) == {"keep.jpg"}


# ── 边界：空列表 / 全 error ────────────────────────────


def test_empty_list_no_crash() -> None:
    """空列表：无异常、返回同一引用。"""
    scored: list[ImageScore] = []
    result = mark_selected(scored, _cfg(top=5))
    assert result is scored


def test_all_error_list_no_selection() -> None:
    """全 error 列表：valid 为空，零入选、无异常。"""
    scored = [
        make_score(file="bad.jpg", path="/ws/bad.jpg", score=50.0, error="e") for _ in range(3)
    ]
    mark_selected(scored, _cfg(top=2))
    assert _names_selected(scored) == set()


# ── 契约：原地修改 + 返回同一引用 ──────────────────────


def test_returns_same_list_reference() -> None:
    """返回值是同一列表引用（委托方 ``return mark_selected(...)`` 的前提）。"""
    scored = _batch([("a.jpg", 50.0)])
    assert mark_selected(scored, _cfg(top=1)) is scored


def test_only_selected_field_touched() -> None:
    """仅 selected 被修改：score/error/deduped/file/path 逐字段保持。"""
    before = _batch([("a.jpg", 88.0), ("b.jpg", 66.0)])
    snapshot = [(r.file, r.path, r.score, r.error, r.deduped) for r in before]
    mark_selected(before, _cfg(top=1))
    after = [(r.file, r.path, r.score, r.error, r.deduped) for r in before]
    assert snapshot == after


def test_overwrites_preexisting_selected_flags() -> None:
    """复用路径契约：既有 selected 标志被覆盖重算（_reselect 的核心动机）。"""
    scored = [
        make_score(file="a.jpg", path="/ws/a.jpg", score=10.0, selected=True),  # 旧标志入选
        make_score(file="b.jpg", path="/ws/b.jpg", score=90.0, selected=False),
    ]
    mark_selected(scored, _cfg(top=1))
    assert [r.selected for r in scored] == [False, True]  # 按当前分数重算


@pytest.mark.parametrize(
    ("knobs", "expected"),
    [
        ({"threshold": 70.0}, {"a.jpg", "b.jpg"}),
        ({"top": 1}, {"a.jpg"}),
        ({"top": 0}, {"a.jpg", "b.jpg", "c.jpg"}),  # 下界保护全入选
    ],
)
def test_parametrized_branch_matrix(knobs: dict[str, object], expected: set[str]) -> None:
    """参数化矩阵：threshold/top/top=0 三旋钮同批对照。"""
    scored = _batch([("a.jpg", 90.0), ("b.jpg", 70.0), ("c.jpg", 30.0)])
    mark_selected(scored, _cfg(**knobs))
    assert _names_selected(scored) == expected
