"""可选依赖惰性导入与键控告警（A10 治理，导入纪律单一真源）。

收敛此前散落在 11 个模块的 try-import 守卫（方案 §1.4 A10）。模式统一为：
``importlib`` 动态导入 → ``ImportError`` / ``SystemExit`` 兜底 → 降级值返回，
**绝不中断批处理**。

设计要点（与项目既有陷阱对齐）：

1. **模块顶层零可选依赖 import**（spawn 导入预算红线，AGENTS.md §3.13）：
   本模块顶层仅标准库；目标模块经 ``importlib.import_module`` 在调用方
   期望的时机（装配期/使用期）才真正加载。
2. **SystemExit 兜底**（pitfalls §3.11）：上游包在 import 期 ``quit()``
   抛 ``SystemExit``（BaseException，不是 ImportError），只兜 ImportError
   会被穿透打死进程。
3. **stdout/stderr 静默**（pitfalls §3.11 订正）：上游 import 期的
   ``print()`` 会污染 CLI 子进程 stdout 头部，严格 ``json.loads(stdout)``
   的调用方全数解析失败——导入期间须 ``redirect_stdout/stderr`` 吞掉。
4. **模块内真实缺陷不扩大兜底**：``ValueError`` 等非 ImportError/SystemExit
   异常向上传播（0.3 错误处理规范——只兜「缺依赖」事实，不兜代码缺陷）。
5. ``warn_once`` 键控每进程一次：键控集合是 utils 层**唯一允许**的模块级
   可变状态（方案 §3.1 抽象规则 2 的显式例外）。

utils 分层纪律：仅标准库 + ``utils.logging``（同层）；不 import core；
不直接读 ``os.environ``。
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

# 键控告警去重集合：每进程每键仅一次（utils 层唯一允许的模块级可变状态）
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
