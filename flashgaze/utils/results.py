"""CV / 人像评分的失败占位构造工厂（A7 占位部分，语义单一真源）。

收敛此前散落在 hybrid_scorer / cleanup / cli 的 `CVResult(sharpness=0.0,
exposure=0.0, error=...)` + `PortraitResult(face_count=0)` 组合构造
（实测 14 + 24 处，方案 §1.4 A7）。

职责边界（方案 §3.1）：**只做纯构造，零 IO**——不参与评分、不装配
``ImageScore``、不读盘；文案由调用方组装传入（文案是行为契约，
包括 `f"阶段1超时(>{PER_IMAGE_TIMEOUT_SEC}s)"` 等含常量插值的族），
工厂不做截断/改写。cleanup 的损坏图 `ImageScore` 预置占位与
`score_paths` 的"未提交CV评分"预置占位**不在本模块**（ImageScore 装配
属 core 职责）。

worker_error_result 的 CV 文案前缀固定 `"评分异常: "`——与
hybrid_scorer._score_one_thread / _score_one_subprocess 的现状逐字
一致（等价性契约由 tests/test_results.py 钉住）。

utils 分层纪律：仅依赖 models（utils → models 方向合法，
test_import_direction.py 断言）；不 import core。
"""

from __future__ import annotations

from flashgaze.models.schemas import CVResult, PortraitResult

# 与 hybrid_scorer 失败分支的现有文案逐字一致的前缀（行为契约，勿改）
_ERROR_PREFIX = "评分异常: "


def cv_error_placeholder(error: str) -> CVResult:
    """构造 CV 失败占位：``CVResult(sharpness=0.0, exposure=0.0, error=error)``。

    Args:
        error: 错误文案（调用方组装；工厂不改写、不截断）。

    Returns:
        frozen CVResult 占位（其余增强维度保持 None 默认，与现状一致）。
    """
    return CVResult(sharpness=0.0, exposure=0.0, error=error)


def empty_portrait_result(*, error: str | None = None) -> PortraitResult:
    """构造人像空占位：``PortraitResult(face_count=0)``（默认无 error）。

    用于关闭人像 / 人像未参与评分的路径——与
    ``PortraitEngine(enable=False).evaluate()`` 的空结果语义一致
    （hybrid_scorer 现状多处直接构造此形态）。
    """
    return PortraitResult(face_count=0, error=error)


def worker_error_result(reason: str) -> tuple[CVResult, PortraitResult]:
    """构造 worker 失败二元组：CV 占位带 ``"评分异常: "`` 前缀 + 人像空占位。

    与 ``hybrid_scorer._score_one_thread`` / ``_score_one_subprocess`` 超时/
    异常分支的返回组合逐字一致（P2 接入时的等价性依据）。

    Args:
        reason: 失败原因（将拼入 CV error 文案）。

    Returns:
        (CVResult, PortraitResult) 二元组——(kind, payload) 五态协议中
        error 态的载荷形态。
    """
    return cv_error_placeholder(f"{_ERROR_PREFIX}{reason}"), empty_portrait_result()
