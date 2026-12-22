"""按需导入可选依赖，隔离导入期间的标准流并按进程去重告警。

guard_import 将导入时的 SystemExit 转换为 ImportError。lazy_import 对
ImportError 返回调用方指定的降级值，其他异常继续向上传播。延迟加载
避免 spawn 工作进程启动时重复初始化可选包，见 docs/agent-context/pitfalls.md §3.13。
"""

from __future__ import annotations

import contextlib
import importlib
import io
import logging
import sys
from collections.abc import Iterator
from threading import RLock
from types import ModuleType

# 键控告警去重集合：每进程每键仅一次
_WARNED_KEYS: set[str] = set()
_IMPORT_LOCK = RLock()


@contextlib.contextmanager
def guard_import(module_name: str) -> Iterator[None]:
    """隔离可选包导入的标准流，把上游退出转换为可由调用方处理的 ImportError。

    CPython 的 quit() 会在抛 SystemExit 前关闭 sys.stdin，若 MCP 正在读管道就
    会等待输入锁。导入时提供独立空流，避免触及真实管道。并发探测按顺序恢复
    进程标准流，嵌套导入可重入。显式导入语句保留静态类型及缺包错误。
    """
    with (
        _IMPORT_LOCK,
        contextlib.redirect_stdout(io.StringIO()),
        contextlib.redirect_stderr(io.StringIO()),
    ):
        original = sys.stdin
        try:
            sys.stdin = io.StringIO()
            yield
        except SystemExit as exc:
            raise ImportError(f"{module_name} 在导入时退出", name=module_name) from exc
        finally:
            sys.stdin = original


def lazy_import(
    module_name: str,
    *,
    feature: str | None = None,
    degrade: object = None,
) -> object:
    """惰性导入可选依赖，缺失时返回降级值（None / 0 / False 由调用方指定）。

    只兜 ``ImportError`` 与 ``SystemExit``（缺依赖/上游 quit()）；导入期间的
    stdout/stderr 输出被静默吞掉（防 CLI JSON 头部污染）；模块内真实缺陷
    （ValueError 等）向上传播，不扩大兜底面。

    Args:
        module_name: 完整可导入模块名（如 ``"face_recognition"``）。
        feature: 省略时静默，传入时按功能描述告警（如 ``"人像专项评分"``）。
        degrade: 缺失时的返回值（语义由调用方决定：None / 0 / False）。

    Returns:
        导入成功的模块对象，或 ``degrade`` 降级值。
    """
    try:
        with guard_import(module_name):
            return importlib.import_module(module_name)
    except ImportError:
        if feature is not None:
            warn_once(
                f"optional:{module_name}",
                "可选依赖 %s 缺失，%s 已降级（不影响批处理）: %s 不可用",
                module_name,
                feature,
                module_name,
            )
        return degrade


def warn_once(key: str, message: str, *args: object) -> None:
    """键控每进程一次的 WARNING 告警（避免「每批次一次」抑制逻辑散落）。

    Args:
        key: 告警去重键（约定形态 ``"optional:<module>"``）。
        message: logging 风格格式串。
        *args: 格式串参数。

    Returns:
        None。第二次同键调用静默跳过（不重复打日志）。
    """
    with _IMPORT_LOCK:
        if key in _WARNED_KEYS:
            return
        _WARNED_KEYS.add(key)
    logging.getLogger("flashgaze").warning(message, *args)


def reset_warned_keys_for_tests() -> None:
    """清空键控告警集合（仅供测试 setUp 使用，生产代码禁止调用）。"""
    _WARNED_KEYS.clear()


def import_optional_or_none(module_name: str, *, feature: str | None = None) -> ModuleType | None:
    """类型化便捷封装：导入成功返回模块、缺失返回 None。

    供需要真实模块类型（而非降级值 0/False）的调用方使用；
    行为与 ``lazy_import(module_name, feature=feature, degrade=None)``
    完全一致。
    """
    module = lazy_import(module_name, feature=feature, degrade=None)
    return module if isinstance(module, ModuleType) else None
