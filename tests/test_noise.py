"""CVEngine BRISQUE 噪点评分测试（M2）。

依赖 opencv-contrib-python 的 cv2.quality.QualityBRISQUE 模块 + 模型文件。
依赖缺失时 pytest.skip，不阻塞 CI。
"""

from __future__ import annotations

from pathlib import Path

import pytest

from flashgaze.core import cv_engine as cvm
from flashgaze.core.cv_engine import _BRISQUE_API, _BRISQUE_MODEL_DIR, CVEngine

# 模块级探测：依赖或模型缺失则跳过本文件全部测试
_HAS_BRISQUE = (
    _BRISQUE_API is not None
    and _BRISQUE_MODEL_DIR is not None
    and (_BRISQUE_MODEL_DIR / "brisque_model_live.yml").is_file()
    and (_BRISQUE_MODEL_DIR / "brisque_range_live.yml").is_file()
)
pytestmark = pytest.mark.skipif(
    not _HAS_BRISQUE,
    reason="BRISQUE 依赖（opencv-contrib-python）或模型文件缺失，跳过测试",
)


# ---------- 范围与类型 ----------


def test_noise_returns_float_in_range(sharp_img: str) -> None:
    """BRISQUE 噪点评分返回 0-100 的 float。

    必须传 enable_noise=True：模型只在该开关打开时于 __init__ 加载并缓存，
    关闭时 compute_noise 按设计返回 None（见 test_evaluate_without_noise_returns_none）。
    """
    score = CVEngine(enable_noise=True).compute_noise(sharp_img)
    assert score is not None
    assert isinstance(score, float)
    assert 0.0 <= score <= 100.0


# ---------- 可复现性 ----------


def test_noise_is_deterministic(sharp_img: str) -> None:
    """BRISQUE 10 次调用结果完全一致。"""
    engine = CVEngine(enable_noise=True)
    scores = [engine.compute_noise(sharp_img) for _ in range(10)]
    assert all(s is not None for s in scores)
    assert len(set(scores)) == 1, f"BRISQUE 分数不稳定: {scores}"


# ---------- evaluate 集成 ----------


def test_evaluate_without_noise_returns_none(sharp_img: str) -> None:
    """未启用噪点维度时，evaluate 的 noise 字段为 None。"""
    result = CVEngine(enable_noise=False).evaluate(sharp_img)
    assert result.error is None
    assert result.noise is None


def test_evaluate_with_noise_returns_score(sharp_img: str) -> None:
    """启用噪点维度时，evaluate 的 noise 字段非 None。"""
    result = CVEngine(enable_noise=True).evaluate(sharp_img)
    assert result.error is None
    assert result.noise is not None
    assert 0.0 <= result.noise <= 100.0


def test_evaluate_with_noise_does_not_affect_default(sharp_img: str) -> None:
    """enable_noise=False 时 evaluate 行为与未启用时完全一致。"""
    engine_off = CVEngine(enable_noise=False)
    engine_on = CVEngine(enable_noise=True)
    off_result = engine_off.evaluate(sharp_img)
    on_result = engine_on.evaluate(sharp_img)
    # 清晰度/曝光度/构图/error 必须一致
    assert off_result.sharpness == on_result.sharpness
    assert off_result.exposure == on_result.exposure
    assert off_result.composition == on_result.composition
    assert off_result.error == on_result.error


def test_brisque_model_in_unicode_directory(
    tmp_path: Path, sharp_img: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """OpenCV 在 Windows 上无法按 UTF-8 文件名打开打包模型。"""
    assert _BRISQUE_MODEL_DIR is not None
    folder = tmp_path / "安装位置" / "模型"
    folder.mkdir(parents=True)
    for name in cvm._BRISQUE_FILENAMES:
        (folder / name).write_bytes((_BRISQUE_MODEL_DIR / name).read_bytes())
    monkeypatch.setattr(cvm, "_BRISQUE_MODEL_DIR", folder)
    monkeypatch.setattr(cvm, "_BRISQUE_CACHE_DIR", tmp_path / "unavailable")
    monkeypatch.setattr(cvm, "_BRISQUE_FAILURE", None)
    engine = CVEngine(enable_noise=True)
    result = engine.compute_noise(sharp_img)
    assert result is not None and 0 <= result <= 100
    assert cvm._BRISQUE_FAILURE is None
    assert {p.name for p in folder.iterdir()} == set(cvm._BRISQUE_FILENAMES)

    # cwd 可以含非 ASCII 字符。将同一份模型以纯 ASCII 相对路径传给原生工厂，
    # 确认没有改变 SVM 或 range 的读取方式及最终分数。
    monkeypatch.chdir(folder)
    monkeypatch.setattr(cvm, "_BRISQUE_MODEL_DIR", Path("."))
    assert CVEngine(enable_noise=True).compute_noise(sharp_img) == result


def test_brisque_memory_rejects_oversized_model(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    model, ranges = (tmp_path / name for name in cvm._BRISQUE_FILENAMES)
    model.write_bytes(b"too large")
    monkeypatch.setattr(cvm, "_BRISQUE_MAX_BYTES", 8)
    with pytest.raises(ValueError, match="文件过大"):
        cvm._brisque_from_memory(_BRISQUE_API, model, ranges)
