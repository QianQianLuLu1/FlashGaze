"""utils/jsonl_log.py 落盘原语单测（P1-2.8，三类场景 + 等价性契约）。

失败分支的「只读目录 → False」在 Windows 上对目录级 ACL 不可靠
（AGENTS.md §3.9：只读目标语义分平台、须互为反向 skipif）——改用
mock 注入 OSError 验证返回值语义，平台差异交 CI 12 腿兜底。
"""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any
from unittest.mock import patch

import pytest

from flashgaze.core.cleanup import _sha256_file as cleanup_sha256_file
from flashgaze.utils.jsonl_log import append_jsonl, sha256_file, unique_path, utc_stamp

_UTC_RE = re.compile(r"^\d{8}T\d{6}Z$")


# ── 正常场景 ───────────────────────────────────────────


def test_append_jsonl_two_records_parseable(tmp_path: Path) -> None:
    """追加两条记录：逐行可解析、顺序保留、UTF-8 无 BOM。"""
    target = tmp_path / "audit" / "manifest.jsonl"
    first = {"ts": "2026a", "pid": 1, "path": "x"}
    second = {"ts": "2026b", "pid": 1, "path": "y"}
    assert append_jsonl(target, first) is True
    assert append_jsonl(target, second) is True
    lines = target.read_text(encoding="utf-8").splitlines()
    assert [json.loads(line) for line in lines] == [first, second]
    assert not target.read_bytes().startswith(b"\xef\xbb\xbf")


def test_append_jsonl_parent_autocreated(tmp_path: Path) -> None:
    """父目录不存在时自动创建（深层级）。"""
    target = tmp_path / "deep" / "nested" / "dir" / "log.jsonl"
    assert append_jsonl(target, {"k": "v"}) is True
    assert target.exists()


def test_utc_stamp_format() -> None:
    """UTC 时间戳匹配 ^\\d{8}T\\d{6}Z$（Windows 文件名安全，无冒号）。"""
    stamp = utc_stamp()
    assert _UTC_RE.match(stamp) is not None
    assert ":" not in stamp


def test_sha256_file_known_content(tmp_path: Path) -> None:
    """已知内容的哈希：与 hashlib 直算逐字一致。"""
    target = tmp_path / "data.bin"
    payload = b"flashgaze" * 300_000  # > 1MB，跨分块
    target.write_bytes(payload)
    expected = hashlib.sha256(payload).hexdigest()
    assert sha256_file(target) == expected


def test_unique_path_no_conflict(tmp_path: Path) -> None:
    """目标不存在：原样返回。"""
    target = tmp_path / "img.jpg"
    assert unique_path(target) == target


# ── 边界场景 ───────────────────────────────────────────


def test_unique_path_conflict_appends_suffixes(tmp_path: Path) -> None:
    """冲突追加 .1/.2：既有文件零覆盖、序号取首个空闲位。"""
    target = tmp_path / "img.jpg"
    target.write_bytes(b"a")
    (tmp_path / "img.jpg.1").write_bytes(b"b")
    # .1 被占 → 直取 .2（首个空闲名）
    assert unique_path(target) == tmp_path / "img.jpg.2"
    # 首个空闲位也可跳号（.1 占用后新起 .2）
    (tmp_path / "img.jpg.2").write_bytes(b"c")
    assert unique_path(target) == tmp_path / "img.jpg.3"


def test_append_jsonl_unicode_preserved(tmp_path: Path) -> None:
    """非 ASCII 字段 ensure_ascii=False 保留原字符（CR-10 数据兼容）。"""
    target = tmp_path / "u.jsonl"
    record = {"路径": "精选/图.jpg", "备注": "删除审计"}
    assert append_jsonl(target, record) is True
    text = target.read_text(encoding="utf-8")
    assert "精选/图.jpg" in text
    assert json.loads(text)["路径"] == "精选/图.jpg"


# ── 失败/降级场景 ──────────────────────────────────────


def test_sha256_file_missing_returns_none(tmp_path: Path) -> None:
    """不存在路径 → None（best-effort，不抛）。"""
    assert sha256_file(tmp_path / "ghost.bin") is None


def test_sha256_file_oserror_returns_none(tmp_path: Path) -> None:
    """读期 OSError（如权限）→ None：与现状同语义（告警留调用方）。"""
    target = tmp_path / "locked.bin"
    target.write_bytes(b"data")
    with patch.object(Path, "open", side_effect=OSError("locked")):
        assert sha256_file(target) is None


def test_append_jsonl_oserror_returns_false(tmp_path: Path) -> None:
    """写期 OSError → False（不抛、不半行）；失败标志与告警留调用方。"""
    target = tmp_path / "audit.jsonl"
    with patch.object(Path, "open", side_effect=OSError("disk full")):
        assert append_jsonl(target, {"k": 1}) is False
    assert not target.exists()


def test_append_jsonl_typeerror_propagates(tmp_path: Path) -> None:
    """不可序列化对象（TypeError）向上传播——数据缺陷不兜底。"""

    class NotSerializable:
        pass

    with pytest.raises(TypeError):
        append_jsonl(tmp_path / "x.jsonl", {"obj": NotSerializable()})


# ── 等价性契约（治理委托的行为基线）────────────────────


def test_sha256_equivalence_with_cleanup(tmp_path: Path) -> None:
    """sha256_file 与 cleanup._sha256_file 同文件同输出（含失败路径）。"""
    target = tmp_path / "eq.bin"
    target.write_bytes(b"equivalence payload" * 50_000)
    assert sha256_file(target) == cleanup_sha256_file(target)
    ghost = tmp_path / "ghost.bin"
    assert sha256_file(ghost) == cleanup_sha256_file(ghost) is None


def test_append_jsonl_bytes_shape_matches_cleanup_append(tmp_path: Path) -> None:
    """append_jsonl 产物与 cleanup._DeleteAudit._append 落盘形态逐字节一致。

    （同 record、同空目录起点 → 两文件内容 diff 为零。）
    """
    from flashgaze.core.cleanup import _DeleteAudit

    record: dict[str, Any] = {
        "ts": "2026-12-12T00:00:00",
        "pid": 123,
        "path": "a.jpg",
        "sha256": "abc",
        "size": 10,
        "score": 80.0,
        "mode": "recycle",
    }
    mine_dir = tmp_path / "mine"
    mine_dir.mkdir()
    assert append_jsonl(mine_dir / "m.jsonl", dict(record)) is True

    theirs_dir = tmp_path / "theirs"
    theirs_dir.mkdir()
    audit = _DeleteAudit(theirs_dir / "m.jsonl", theirs_dir)
    audit._append(record)  # type: ignore[private-usage]  # 现状实现即等价性基准

    assert (mine_dir / "m.jsonl").read_bytes() == (theirs_dir / "m.jsonl").read_bytes()
