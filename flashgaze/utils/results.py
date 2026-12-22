"""构造 CV 评分失败和无人脸检测结果的占位对象。

调用方提供错误消息并负责装配 ImageScore。工作进程异常统一加上
“评分异常”前缀，相关行为见 tests/test_results.py。
"""

from __future__ import annotations

from flashgaze.models.schemas import CVResult, PortraitResult

# 工作进程错误消息与 hybrid_scorer 使用相同的前缀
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
