"""utils/paths.py 路径包含性判定单测（P1-2.1，覆盖三类场景 + 等价性契约）。

等价性断言钉住治理委托前的行为基线：``is_within`` 与
``core.cleanup.is_within_directory`` 同输入同输出、``resolve_within`` 与
``cli.entry._safe_output_path`` 解析段同语义（后者抛异常的入口语义不在
本模块职责内，由 test_cli_main.py 既有用例守护）。

平台差异经 CI 12 腿兜底（AGENTS.md §3.8/§3.9 纪律：不在单测里模拟 OS，
Windows 盘符大小写行为仅做当前平台事实断言，不做跨平台假设）。
"""

from __future__ import annotations

import os
from pathlib import Path

import pytest

from flashgaze.core.cleanup import is_within_directory
from flashgaze.utils.paths import (
    is_within,
    is_within_any,
    is_within_resolved,
    resolve_within,
    safe_output_path,
)


@pytest.fixture()
def base(canonical_tmp: Path) -> Path:
    """已存在的基准目录（含一层子目录与一个普通文件）。"""
    sub = canonical_tmp / "sub"
    sub.mkdir()
    (sub / "img.jpg").write_bytes(b"\xff\xd8fake")
    return canonical_tmp


# ── 正常场景 ───────────────────────────────────────────


def test_is_within_relative_path_inside(base: Path) -> None:
    """base 内相对路径（含子目录）判定 True。"""
    assert is_within(base / "sub" / "img.jpg", base) is True


def test_is_within_absolute_path_inside(base: Path) -> None:
    """base 内绝对路径判定 True。"""
    assert is_within(str(base / "sub" / "img.jpg"), str(base)) is True


def test_is_within_root_equals_path(base: Path) -> None:
    """root 与 path 为同一目录时判定 True（含边界：根自身属于根内）。"""
    assert is_within(base, base) is True


def test_is_within_any_short_circuit(base: Path, tmp_path_factory: pytest.TempPathFactory) -> None:
    """多 root 命中任一即 True（含 str / Path 混合入参）。"""
    other = tmp_path_factory.mktemp("other_root")
    roots: list[str | Path] = [other, str(base)]
    assert is_within_any(base / "sub" / "img.jpg", roots) is True
    assert is_within_any(other, roots) is True


def test_is_within_any_miss_all(base: Path, tmp_path_factory: pytest.TempPathFactory) -> None:
    """全部 root 均未命中时 False。"""
    other = tmp_path_factory.mktemp("other_root")
    assert is_within_any(base / "img.jpg", [other]) is False


def test_resolve_within_relative_joins_base(base: Path) -> None:
    """相对路径以 base 为基准解析（与 entry._safe_output_path 解析段同语义）。"""
    assert resolve_within("out/result.json", base) == (base / "out" / "result.json")


def test_resolve_within_absolute_untouched(base: Path) -> None:
    """绝对路径直接规范化，不与 base 拼接。"""
    absolute = base / "sub" / "img.jpg"
    assert resolve_within(str(absolute), base) == absolute


def test_safe_output_path_inside(base: Path) -> None:
    """base 内的输出路径返回解析后的绝对路径。"""
    result = safe_output_path("result.json", base)
    assert result == (base / "result.json")


# ── 边界场景 ───────────────────────────────────────────


def test_is_within_parent_escape(base: Path) -> None:
    """``../`` 逃逸出 root 判定 False。"""
    assert is_within(base / ".." / "evil.jpg", base) is False


def test_is_within_absolute_outside(base: Path, tmp_path_factory: pytest.TempPathFactory) -> None:
    """root 之外的绝对路径判定 False。"""
    other = tmp_path_factory.mktemp("outside")
    assert is_within(other / "x.jpg", base) is False


def test_is_within_symlink_escape(base: Path) -> None:
    """符号链接解析后逃逸判定 False（resolve 解引用是既有语义）。

    跳过无 symlink 权限的平台（Windows 无 Developer Mode 时 os.symlink 抛
    OSError；pytest.skipif 而非 pragma，AGENTS.md §3.7 纪律）。
    """
    outside = base.parent / "outside_target"
    outside.mkdir(exist_ok=True)
    link = base / "escape_link"
    try:
        link.symlink_to(outside, target_is_directory=True)
    except (OSError, NotImplementedError):
        pytest.skip("当前环境不支持创建符号链接")
    assert is_within(link / "secret.jpg", base) is False


def test_is_within_windows_drive_letter_case(base: Path) -> None:
    """盘符大小写（c: vs C:）不影响判定——resolve 规范化后比较。"""
    # 用 os.name 而非 sys.platform：mypy 不对 os.name 做死分支分析，而
    # `sys.platform != "win32"` 在 `--platform linux` 下被判为恒真，
    # 其后的语句会触发 warn_unreachable（CHANGELOG「静态 job 平台盲区」同源）。
    if os.name != "nt" or str(base)[1:2] != ":":
        pytest.skip("仅在 Windows 盘符路径上验证")
    lower = str(base).replace(str(base)[0], str(base)[0].lower(), 1)
    assert is_within(Path(lower) / "sub" / "img.jpg", base) is True


def test_is_within_resolved_equivalence(base: Path) -> None:
    """零开销变体契约：对已 resolve 的输入与 is_within 完全等价。"""
    inside = (base / "sub" / "img.jpg").resolve()
    root_resolved = base.resolve()
    assert is_within_resolved(inside, root_resolved) is is_within(inside, base)
    outside = (base.parent / "x.jpg").resolve()
    assert is_within_resolved(outside, root_resolved) is is_within(outside, base)


# ── 失败/降级场景 ──────────────────────────────────────


def test_safe_output_path_escape_returns_none(base: Path) -> None:
    """越界输出路径返回 None（纯判定版不抛异常；入口层抛错语义留 entry）。"""
    assert safe_output_path("../escape.json", base) is None


def test_safe_output_path_absolute_outside_returns_none(
    base: Path, tmp_path_factory: pytest.TempPathFactory
) -> None:
    """root 之外的绝对输出路径返回 None。"""
    other = tmp_path_factory.mktemp("outside_out")
    assert safe_output_path(other / "out.json", base) is None


def test_safe_output_path_empty_returns_none(base: Path) -> None:
    """raw 为空 / None 时返回 None（与入口层 ``if not raw`` 分支同语义）。"""
    assert safe_output_path("", base) is None
    assert safe_output_path(None, base) is None


# ── 等价性契约（治理委托的行为基线）────────────────────


@pytest.mark.parametrize(
    ("candidate", "inside"),
    [
        ("sub/img.jpg", True),
        ("img_missing.jpg", True),  # 不存在也算「root 内」（resolve 非严格）
        ("../outside.jpg", False),
        (".", True),
    ],
)
def test_equivalence_with_cleanup_is_within_directory(
    base: Path, candidate: str, inside: bool
) -> None:
    """is_within 与 core.cleanup.is_within_directory 同输入同输出（逐字语义）。"""
    path = base / candidate
    assert is_within(path, base) == is_within_directory(path, base)
    assert is_within(path, base) is inside


def test_equivalence_nonexistent_path(base: Path, tmp_path_factory: pytest.TempPathFactory) -> None:
    """不存在的路径两侧同样一致（resolve(strict=False) 语义）。"""
    other = tmp_path_factory.mktemp("eq_outside")
    ghost_inside = base / "ghost" / "deep.jpg"
    ghost_outside = other / "ghost.jpg"
    assert is_within(ghost_inside, base) == is_within_directory(ghost_inside, base) is True
    assert is_within(ghost_outside, base) == is_within_directory(ghost_outside, base) is False


def test_all_roots_use_resolved_containment(base: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """单根与多根共用同一个判定。多根只比较至首次命中，扫描热路径不重复解析。"""
    checked: list[tuple[Path, Path]] = []

    def record(path: Path, root: Path) -> bool:
        checked.append((path, root))
        return is_within_resolved(path, root)

    target = base / "img.jpg"
    monkeypatch.setattr("flashgaze.utils.paths.is_within_resolved", record)
    assert is_within(base / "sub" / ".." / "img.jpg", base)
    assert is_within_any(target, [base / "sub", base, base.parent])
    assert checked == [(target, base), (target, base / "sub"), (target, base)]


def test_bad_root_is_not_a_match(base: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """单根拒绝不可解析的路径。多根继续检查余下目录。"""
    original = Path.resolve
    bad = base / "invalid"

    def resolve(self: Path, strict: bool = False) -> Path:
        if self == bad:
            raise ValueError("invalid path")
        return original(self, strict=strict)

    monkeypatch.setattr(Path, "resolve", resolve)
    assert not is_within(base, bad)
    assert not is_within(bad, base)
    assert is_within_any(base, [bad, base])


def test_oserror_propagates_uncaught(base: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """OSError 不被吞掉（与既有实现一致：ValueError 才转 False）。

    mock Path.resolve 抛 OSError，断言向上传播而非静默 False——
    安全判定失败必须显式失败，不能伪装成「不越界」。
    """
    from pathlib import Path as PathCls

    def broken_resolve(self: PathCls, strict: bool = False) -> Path:
        raise OSError("simulated resolve failure")

    monkeypatch.setattr(PathCls, "resolve", broken_resolve)
    with pytest.raises(OSError, match="simulated resolve failure"):
        is_within(base / "x.jpg", base)
