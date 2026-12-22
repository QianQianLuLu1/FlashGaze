"""路径包含性/越界判定的纯函数原语（A4 治理，语义单一真源）。

收敛此前散落在 cleanup / entry / runner / mcp_server / image_io 的 7+ 处
「resolve + relative_to」同义实现（方案 §1.4 A4）。

职责边界（方案 §2.3 第 6 条）：本模块只返回**事实**（解析结果 / bool / Path | None），
不抛业务异常、不写日志、不 sys.exit、不记录 skipped/blocked——拒绝/跳过/告警/退出码
四类语义由调用方显式决定并逐字保留现状。安全护栏（TOCTOU 双 stat、symlink lstat、
删除前 stat.S_ISREG 校验等）不在本模块，保持各调用方就地。

等价性契约（test_paths.py 钉住）：
- ``is_within`` 与 ``core.cleanup.is_within_directory`` 逐字同语义：
  ``path.resolve().relative_to(root.resolve())``，``ValueError → False``，
  ``OSError`` 向上传播（与既有实现一致，不扩大兜底面）；
- ``resolve_within`` 与 ``cli.entry._safe_output_path`` 的解析段同语义：
  相对路径以 base 为基准解析、绝对路径直接 resolve；
- ``is_within_resolved`` 与 ``is_within`` 对已 resolve 输入等价（热路径零额外
  resolve——image_io._is_excluded 每候选图 × 每排除目录一次判定的性能红线）。

utils 分层纪律：禁止 import flashgaze.core（test_import_direction.py 断言）；
仅依赖标准库。
"""

from __future__ import annotations

from collections.abc import Iterable
from pathlib import Path


def resolve_within(raw: str | Path, base: str | Path) -> Path:
    """解析输出/目标路径：相对路径以 base 为基准，绝对路径直接规范化。

    与 ``cli.entry._safe_output_path`` 的解析段逐字同语义（该函数在此基础上
    保留 ``UnsafeOutputPathError`` 抛出语义，属入口层职责，不迁移）。
    越界检查由调用方组合 ``is_within`` 决定。

    Args:
        raw: 原始路径（相对或绝对）。
        base: 基准目录（相对路径以此为根解析）。

    Returns:
        解析后的绝对路径（始终 resolve，含符号链接解引用）。
    """
    base_resolved = Path(base).resolve()
    candidate = Path(raw)
    if not candidate.is_absolute():
        candidate = base_resolved / candidate
    return candidate.resolve()


def is_within(path: str | Path, root: str | Path) -> bool:
    """path 是否严格位于 root 内（含 root 自身；防 ``../`` 与符号链接逃逸）。

    与 ``core.cleanup.is_within_directory`` 逐字同语义：
    ``path.resolve().relative_to(root.resolve())`` 成功即 True，``ValueError``
    （越界）即 False；``OSError`` 不捕获向上传播（与既有实现一致）。
    """
    try:
        return is_within_resolved(Path(path).resolve(), Path(root).resolve())
    except ValueError:
        return False


def is_within_any(path: str | Path, roots: Iterable[str | Path]) -> bool:
    """path 是否落在任一 root 内（短路：命中即返回，不再解析其余 root）。"""
    target = Path(path).resolve()
    for root in roots:
        try:
            if is_within_resolved(target, Path(root).resolve()):
                return True
        except ValueError:
            continue
    return False


def is_within_resolved(resolved: Path, resolved_root: Path) -> bool:
    """已 resolve 输入的零开销判定（扫描热路径专用）。

    前置条件（调用方纪律，见 tasks.md §0.4）：两侧均已 ``resolve()``。
    等价性：对已 resolve 的输入，结果与 ``is_within`` 完全一致
    （``test_paths.py::test_is_within_resolved_equivalence`` 钉住）。
    """
    try:
        resolved.relative_to(resolved_root)
        return True
    except ValueError:
        return False


def safe_output_path(raw: str | Path | None, base: str | Path) -> Path | None:
    """解析输出路径并做越界判定，越界/未提供时返回 None（纯判定版）。

    与 ``cli.entry._safe_output_path`` 的区别：后者越界抛
    ``UnsafeOutputPathError``（入口层错误语义，保留原地不迁移）；本函数把
    同一判定下沉为「Path | None」事实，供不抛异常的调用方（runner / mcp）
    组合使用。raw 为空 / None 时返回 None（与入口层 ``if not raw`` 分支
    同语义）。
    """
    if not raw:
        return None
    resolved = resolve_within(raw, base)
    return resolved if is_within_resolved(resolved, Path(base).resolve()) else None
