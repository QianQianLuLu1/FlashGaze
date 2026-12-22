"""utils/optional.py 惰性导入守卫单测（P1-2.5，三类场景）。

失败分支用注入式 fake 模块（临时目录加入 sys.path）复刻上游陷阱：
import 期 ``quit()``（SystemExit，pitfalls §3.11）与 import 期 ``print()``
（stdout 头部污染，§3.11 订正）。
"""

from __future__ import annotations

import sys
from collections.abc import Iterator
from pathlib import Path
from types import ModuleType

import pytest

from flashgaze.utils.optional import (
    import_optional_or_none,
    lazy_import,
    reset_warned_keys_for_tests,
    warn_once,
)
from tests import REPO_ROOT


@pytest.fixture(autouse=True)
def _clean_warned_keys() -> Iterator[None]:
    """每用例前后清空键控集合（warn_once 的去重状态隔离）。"""
    reset_warned_keys_for_tests()
    yield
    reset_warned_keys_for_tests()


@pytest.fixture()
def fake_pkg(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Path]:
    """构造可注入 fake 模块的临时包目录并加入 sys.path（用后即除）。"""
    monkeypatch.syspath_prepend(str(tmp_path))
    yield tmp_path
    for name in list(sys.modules):
        if name.startswith("_fake_optional_mod_"):
            sys.modules.pop(name, None)


# ── 正常场景 ───────────────────────────────────────────


def test_lazy_import_stdlib_module() -> None:
    """导入标准库模块成功：返回真实模块对象。"""
    module = lazy_import("json", feature="测试")
    assert isinstance(module, ModuleType)
    assert hasattr(module, "dumps")


def test_import_optional_or_none_returns_module() -> None:
    """类型化封装：成功返回 ModuleType、缺失返回 None。"""
    assert import_optional_or_none("json", feature="测试") is not None
    assert import_optional_or_none("_no_such_module_zzz", feature="测试") is None


def test_warn_once_emits_then_silences(caplog: pytest.LogCaptureFixture) -> None:
    """同键第一次打 WARNING、第二次静默（assert 日志计数）。"""
    with caplog.at_level("WARNING", logger="flashgaze"):
        warn_once("optional:t", "消息 %s", "arg")
        warn_once("optional:t", "消息 %s", "arg")
    records = [r for r in caplog.records if "消息" in r.getMessage()]
    assert len(records) == 1
    assert "arg" in records[0].getMessage()


def test_warn_once_distinct_keys_both_emitted(caplog: pytest.LogCaptureFixture) -> None:
    """不同键各自告警一次（去重按键，不按全局）。"""
    with caplog.at_level("WARNING", logger="flashgaze"):
        warn_once("optional:a", "消息A")
        warn_once("optional:b", "消息B")
    assert len([r for r in caplog.records if "消息" in r.getMessage()]) == 2


# ── 失败/降级场景 ──────────────────────────────────────


@pytest.mark.parametrize("degrade", [None, 0, False])
def test_missing_module_returns_degrade(degrade: object, caplog: pytest.LogCaptureFixture) -> None:
    """不存在的模块名 → degrade 值 + 告警一次。"""
    with caplog.at_level("WARNING", logger="flashgaze"):
        result = lazy_import("_no_such_module_zzz", feature="功能X", degrade=degrade)
    assert result is degrade
    warned = [r for r in caplog.records if "功能X" in r.getMessage()]
    assert len(warned) == 1


def test_systemexit_during_import_is_caught(fake_pkg: Path) -> None:
    """上游 import 期 quit()（SystemExit 非 ImportError）被兜住 → degrade。"""
    (fake_pkg / "_fake_optional_mod_quit.py").write_text("quit()\n", encoding="utf-8")
    result = lazy_import("_fake_optional_mod_quit", feature="功能Y", degrade="degraded")
    assert result == "degraded"


def test_print_during_import_is_swallowed(
    fake_pkg: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """上游 import 期 print() 被 redirect 吞掉：stdout 零污染（CLI JSON 头部契约）。"""
    (fake_pkg / "_fake_optional_mod_print.py").write_text(
        'print("POLLUTION-HEAD")\nX = 1\n', encoding="utf-8"
    )
    module = lazy_import("_fake_optional_mod_print", feature="功能Z")
    assert isinstance(module, ModuleType)
    assert module.X == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == ""


def test_real_defect_propagates_uncaught(fake_pkg: Path) -> None:
    """模块内真实缺陷（ValueError）向上传播，不扩大兜底面。"""
    (fake_pkg / "_fake_optional_mod_defect.py").write_text(
        "raise ValueError('real bug')\n", encoding="utf-8"
    )
    with pytest.raises(ValueError, match="real bug"):
        lazy_import("_fake_optional_mod_defect", feature="功能W")


@pytest.mark.parametrize(
    "dependency",
    [
        "imagededup",
        "litellm",
        "pillow_heif",
        "openpyxl",
        "piexif",
        "gradio",
    ],
)
def test_optional_import_exit_respects_consumer_policy(tmp_path: Path, dependency: str) -> None:
    """缺失探测静默，HEIC 只告警一次，显式输出保持 ImportError 通道。"""
    import subprocess

    (tmp_path / (dependency + ".py")).write_text(
        "print('BAD-IMPORT')\nraise SystemExit(17)\n", encoding="utf-8"
    )
    actions = {
        "imagededup": "from flashgaze.core.deduplicator import Deduplicator\nassert not Deduplicator().available",
        "gradio": "from flashgaze.webui import is_available\nassert not is_available()",
        "litellm": (
            "from flashgaze.core.vlm_client import VLMClient\n"
            "client=VLMClient(api_key='k',api_base='http://x',model='test',use_litellm=True)\n"
            "assert client._call_litellm({}) is None"
        ),
        "pillow_heif": (
            "from flashgaze.utils.image_io import _ensure_heif_support\n"
            "_ensure_heif_support()\n_ensure_heif_support()"
        ),
    }
    if dependency in ("openpyxl", "piexif"):
        module = "xlsx_exporter" if dependency == "openpyxl" else "exif_writer"
        action = f"try:\n    import flashgaze.core.{module}\nexcept ImportError:\n    pass\nelse:\n    raise AssertionError"
    else:
        action = actions[dependency]
    code = f"import sys\nsys.path.insert(0, {str(tmp_path)!r})\n{action}\nprint('survived')"
    child = subprocess.run(
        [sys.executable, "-X", "utf8", "-c", code],
        cwd=REPO_ROOT,
        capture_output=True,
        encoding="utf-8",
        timeout=60,
        check=False,
    )
    assert child.returncode == 0, child.stderr
    assert child.stdout.strip() == "survived"
    assert child.stderr.count("检测到 HEIC/HEIF 文件") == (1 if dependency == "pillow_heif" else 0)
