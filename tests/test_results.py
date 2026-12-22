"""utils/results.py 占位工厂单测（P1-2.4，三类场景 + 等价性契约）。

等价性断言钉住治理委托前的行为基线：工厂产物与 hybrid_scorer 现状内联
构造逐字段一致（P2 接入前先锁行为）。
"""

from __future__ import annotations

import dataclasses

import pytest

from flashgaze.models.schemas import CVResult, PortraitResult
from flashgaze.utils.results import (
    cv_error_placeholder,
    empty_portrait_result,
    worker_error_result,
)

# ── 正常场景 ───────────────────────────────────────────


def test_cv_error_placeholder_fields() -> None:
    """工厂产物字段逐项断言：sharpness/exposure 归零、error 透传、增强维度 None。"""
    result = cv_error_placeholder("阶段1超时(>120s)")
    assert result.sharpness == 0.0
    assert result.exposure == 0.0
    assert result.error == "阶段1超时(>120s)"
    assert result.composition is None
    assert result.noise is None
    assert result.color is None


def test_empty_portrait_result_fields() -> None:
    """人像空占位：face_count=0、无 error、其余默认。"""
    result = empty_portrait_result()
    assert result.face_count == 0
    assert result.error is None
    assert result.face_sharpness is None
    assert result.portrait_bonus == 0.0
    failed = empty_portrait_result(error="检测失败")
    assert failed == dataclasses.replace(result, error="检测失败")


def test_worker_error_result_pair() -> None:
    """worker 失败二元组：CV 带「评分异常: 」前缀 + 人像空占位。"""
    cv, portrait = worker_error_result("boom")
    assert isinstance(cv, CVResult)
    assert isinstance(portrait, PortraitResult)
    assert cv.error == "评分异常: boom"
    assert portrait.face_count == 0


# ── 边界场景 ───────────────────────────────────────────


@pytest.mark.parametrize("error", ["", "x", "很长的" * 200])
def test_cv_error_placeholder_no_text_munging(error: str) -> None:
    """文案零处理：空串/超长文案原样透传（工厂不做截断——文案是行为契约）。"""
    assert cv_error_placeholder(error).error == error


def test_worker_error_result_empty_reason() -> None:
    """空 reason 仍拼接前缀（与现状 f"评分异常: {…}" 形态逐字一致）。"""
    cv, _ = worker_error_result("")
    assert cv.error == "评分异常: "


def test_results_are_frozen() -> None:
    """frozen dataclass 语义：占位对象不可变（可复现性契约）。"""
    cv = cv_error_placeholder("e")
    portrait = empty_portrait_result()
    with pytest.raises(dataclasses.FrozenInstanceError):
        cv.error = "changed"  # type: ignore[misc]
    with pytest.raises(dataclasses.FrozenInstanceError):
        portrait.face_count = 3  # type: ignore[misc]


# ── 失败/降级场景 ──────────────────────────────────────


def test_no_io_no_exception_paths() -> None:
    """纯构造无异常路径：三工厂对任意合法 str 均不抛（零 IO 承诺的冒烟）。"""
    for error in ("a", "评分异常: nested", "多\n行\n文\n案"):
        cv = cv_error_placeholder(error)
        pair = worker_error_result(error)
        assert cv.error == error
        assert pair[0].error == f"评分异常: {error}"


# ── 等价性契约（治理委托的行为基线）────────────────────


def test_equivalence_with_inline_construction() -> None:
    """工厂产物与 hybrid_scorer 现状内联构造逐字段一致（dataclass eq）。"""
    error = "评分异常: RuntimeError('x')"
    expected_cv = CVResult(sharpness=0.0, exposure=0.0, error=error)
    expected_portrait = PortraitResult(face_count=0)
    assert cv_error_placeholder(error) == expected_cv
    assert empty_portrait_result() == expected_portrait
    cv, portrait = worker_error_result("x")
    assert cv == dataclasses.replace(expected_cv, error="评分异常: x")
    assert portrait == expected_portrait
