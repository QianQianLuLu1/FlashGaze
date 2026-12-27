"""端到端验证宿主协议、版本和原图边界。无需模型或服务。"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path
from typing import Any
from unittest.mock import patch

import pytest
from PIL import Image

from flashgaze.cli.harness import execute, main, parser
from flashgaze.core import album
from flashgaze.core.annotations import DIMENSIONS
from flashgaze.core.deliver import SIZES, organize, render
from flashgaze.core.review import ReviewError, run_review
from flashgaze.defaults import SCORE_TASK_DIR_NAME
from flashgaze.models.schemas import REVIEW_ONLY_FIELDS
from flashgaze.utils.jsonl_log import sha256_file
from tools.package_skill import build


@pytest.fixture
def photos(tmp_path: Path) -> Path:
    ws = tmp_path.resolve() / "旅行 A"
    ws.mkdir()
    for i in range(12):
        exif = Image.Exif()
        exif[36867] = f"2026:12:{i % 3 + 1:02d} {i:02d}:02:05"
        exif[270] = "not for export"
        exif[274] = 6
        Image.new("RGB", (140, 90), (25 + 17 * i, 185 - i, 30 * i % 255)).save(
            ws / f"图 {i}.png", exif=exif
        )
    shutil.copyfile(ws / "图 4.png", ws / "副本.png")
    (ws / "损坏.jpg").write_bytes(b"invalid")
    return ws


def call(ws: Path, action: str, *args: str, data: dict[str, Any] | None = None) -> dict[str, Any]:
    cmd = [action, str(ws), "-r", "trip", *args]
    if data is not None:
        cmd.extend(["--data", json.dumps(data, ensure_ascii=False)])
    return execute(parser().parse_args(cmd))


def note(n: int) -> dict[str, Any]:
    return {
        "id": n,
        "caption": f"海边，白色衣服，场景 {n}",
        "tags": ["风景", "沙滩"],
        "styles": ["暖色调"],
        "ratings": dict.fromkeys(DIMENSIONS, 8),
        "reason": "色彩和谐",
        "focus": [0.4, 0.6],
        "edits": ["试着压低高光。"],
        "event": "海滨散步",
    }


def test_separate_skill_archive_runs_without_models_and_respects_host_choice(
    tmp_path: Path,
    photos: Path,
) -> None:
    first = build(tmp_path / "one")
    assert first.read_bytes() == build(tmp_path / "two").read_bytes()
    with zipfile.ZipFile(first) as archive:
        assert all(
            f.startswith("flashgaze/") and (f.endswith((".py", ".md")) or f == "flashgaze/LICENSE")
            for f in archive.namelist()
        )
        assert not any(
            s in f
            for f in archive.namelist()
            for s in (
                "brisque",
                "vlm_client",
                "portrait_engine",
                "classification",
                "cv_engine",
                ".venv",
                "api_key",
            )
        )
        assert b"https://" not in archive.read("flashgaze/scripts/flashgaze/defaults.py")
        assert b"qwen" not in archive.read("flashgaze/scripts/flashgaze/defaults.py")
        runtime = b"\n".join(
            archive.read(name)
            for name in archive.namelist()
            if name.startswith("flashgaze/scripts/flashgaze/")
        )
        for token in (
            b"api_key",
            b"api_base",
            b"DEFAULT_MODEL",
            b"VLMResult",
            b"https://",
            b"http://",
        ):
            assert token not in runtime
        archive.extractall(tmp_path / "unpack")
    entry = tmp_path / "unpack" / "flashgaze" / "scripts" / "fg.py"
    env = {
        **os.environ,
        "FLASHGAZE_API_KEY": "should-never-be-used",
        "FLASHGAZE_BRISQUE_ALLOW_DOWNLOAD": "1",
        "FLASHGAZE_CONFIG_FILE": str(tmp_path / "missing-settings.json"),
    }
    # 独立进程只从打包结果导入本地工具，无法请求网络或悄悄使用主程序模型。
    probe = """
import runpy,sys
def guard(event,args):
    if event.startswith('socket.') or event=='subprocess.Popen':
        raise AssertionError(event)
sys.addaudithook(guard)
sys.argv=sys.argv[1:]
runpy.run_path(sys.argv[0],run_name="__main__")
"""
    result = subprocess.run(
        [
            sys.executable,
            "-I",
            "-c",
            probe,
            str(entry),
            "prepare",
            str(photos),
            "-r",
            "fresh",
            "--top",
            "4",
        ],
        cwd=tmp_path,
        env=env,
        check=True,
        capture_output=True,
        encoding="utf-8",
    )
    data = json.loads(result.stdout)
    assert data["summary"]["selected"] == 4 and not data["summary"]["analyzed"]
    assert all(i["aesthetic"] is None and i["observations"] is None for i in data["images"])
    assert not (photos / "精选").exists()


def test_prepare_resume_matches_uninterrupted_run(photos: Path) -> None:
    originals = {p: sha256_file(p) for p in photos.iterdir()}
    expected = album.prepare(photos, "reference", top=4)
    path = photos / SCORE_TASK_DIR_NAME / ".local-trip" / "metrics.jsonl"
    with patch.object(album, "_score", wraps=album._score) as scorer:
        steps = []
        for _ in range(8):
            result = call(photos, "prepare", "--top", "4", "--max-new", "3")["summary"]
            if result["state"] == "ready":
                break
            assert result["state"] == "paused" and result["total"] == len(originals)
            assert path.is_file()
            steps.append(result["completed"])
        assert result["state"] == "ready" and len(steps) >= 3
        assert steps == sorted(set(steps)) and steps[0] == 3
        assert scorer.call_count == len(set(originals.values()))
    assert run_review(photos, "trip").scores == expected.scores
    assert not path.exists()
    assert {p: sha256_file(p) for p in originals} == originals


def test_prepare_recomputes_changes_and_ignores_torn_checkpoint(photos: Path) -> None:
    with patch.object(album, "_score", wraps=album._score) as scorer:
        assert call(photos, "prepare", "--max-new", "5")["summary"]["state"] == "paused"
        processed = [Path(c.args[0]) for c in scorer.call_args_list]
    path = photos / SCORE_TASK_DIR_NAME / ".local-trip" / "metrics.jsonl"
    lines = path.read_bytes().splitlines()
    path.write_bytes(b"\n".join(lines[:-1]) + b"\ncorrupted and truncated")
    Image.new("RGB", (200, 120), "#135EFF").save(processed[0])
    with patch.object(album, "_score", wraps=album._score) as resumed:
        assert call(photos, "prepare")["summary"]["state"] == "ready"
        recomputed = {Path(c.args[0]) for c in resumed.call_args_list}
        assert {processed[0], processed[-1]} <= recomputed
        assert not recomputed.intersection(processed[1:-1])
    assert not path.exists()
    assert run_review(photos, "trip").scores == album.prepare(photos, "recheck").scores


def test_checkpoint_stops_before_linked_file(photos: Path) -> None:
    with pytest.raises(ValueError, match="max-new"):
        call(photos, "prepare", "--max-new", "0")
    path = photos / SCORE_TASK_DIR_NAME / ".local-trip" / "metrics.jsonl"
    path.parent.mkdir(parents=True)
    original = photos / "图 0.png"
    before = sha256_file(original)
    try:
        path.hardlink_to(original)
    except OSError:
        pytest.skip("文件系统不支持硬链接")
    with pytest.raises(ValueError, match="链接"):
        call(photos, "prepare", "--max-new", "2")
    assert before == sha256_file(original)


def test_review_search_resume_and_refresh(photos: Path) -> None:
    first = call(photos, "prepare", "--top", "5")
    assert first["summary"]["total"] == 14 and first["summary"]["pending"] == 13
    assert call(photos, "preview")["summary"]["ids"] == call(photos, "preview")["summary"]["ids"]
    page = call(photos, "preview", "--scope", "all")["summary"]
    assert len(page["ids"]) == 12 and page["remaining"] == 1
    with Image.open(page["path"]) as thumb:
        assert not thumb.getexif()
    num = page["ids"][0]
    req = {"batch": page["batch"], "items": [note(num)]}
    saved = call(photos, "annotate", "-v", "1", data=req)
    assert saved["summary"]["review"]["revision"] == 2
    with pytest.raises(ReviewError, match="版本号"):
        call(photos, "annotate", "-v", "1", data=req)
    with pytest.raises(ValueError, match="过期"):
        call(photos, "annotate", "-v", "2", data=req)
    pending = call(photos, "preview", "--scope", "all")["summary"]
    assert num not in pending["ids"] and pending["remaining"] == 0
    detail = call(photos, "preview", "--ids", str(num), "--detail")["summary"]
    assert detail["ids"] == [num]
    hits = call(
        photos,
        "search",
        "--query",
        "海边 白色",
        data={"any": ["暖色调", "白衣"], "exclude": ["室内"]},
    )
    assert [r["id"] for r in hits["images"]] == [num]
    assert hits["images"][0]["aesthetic"] == 80
    assert hits["images"][0]["edit_tips"][0] == "试着压低高光。"
    assert hits["summary"]["pending"] == 12
    review = run_review(photos, "trip")
    original = Path(review.scores[num - 1].path)
    old = original.read_bytes()
    original.write_bytes(b"new")
    assert not call(photos, "search", "--query", "海边")["images"]
    with pytest.raises(ReviewError, match="已变化"):
        call(photos, "annotate", "-v", "2", data={"batch": detail["batch"], "items": [note(num)]})
    new_review = album.prepare(photos, "refresh", reuse="trip")
    assert not next(r for r in new_review.scores if r.path == str(original)).vision
    original.write_bytes(old)
    reused = album.prepare(photos, "reused", reuse="trip")
    assert next(r for r in reused.scores if r.path == str(original)).vision["reason"] == "色彩和谐"


@pytest.mark.parametrize(
    "bad",
    [
        {"id": 2, "caption": "简短", "selected": True},
        {"id": 2, "caption": "简短", "path": "../misdirect.jpg"},
        {"id": 2, "caption": "简短", "focus": [-1, 2]},
        {"id": 2, "caption": "简短", "faces": True},
        {"id": 2, "caption": "简短", "eyes": "open"},
        {"id": 2, "caption": "简短", "ratings": {"impact": 9}},
        {
            "id": 2,
            "caption": "简短",
            "ratings": dict.fromkeys(DIMENSIONS, float("nan")),
            "reason": "好",
        },
        {"id": 2, "caption": "a" * 301},
        {"id": 3, "caption": "简短"},
        {"id": 1, "caption": "简短"},
    ],
)
def test_invalid_observations_are_atomic(photos: Path, bad: dict[str, Any]) -> None:
    call(photos, "prepare")
    page = call(photos, "preview", "--ids", "1,2")["summary"]
    with pytest.raises(ValueError):
        call(photos, "annotate", "-v", "1", data={"batch": page["batch"], "items": [note(1), bad]})
    loaded = run_review(photos, "trip")
    assert loaded.revision == 1 and not any(r.vision for r in loaded.scores)


def test_semantic_query_independent_of_caption_and_other_queries(photos: Path) -> None:
    call(photos, "prepare")
    sheet = call(photos, "preview", "--ids", "1")["summary"]
    call(photos, "annotate", "-v", "1", data={"batch": sheet["batch"], "items": [note(1)]})
    query = "湖边有半轮太阳吗"
    assert not call(photos, "search", "--query", "太阳")["images"]
    sheet = call(photos, "preview", "--scope", "all", "--query", query, "--limit", "3")["summary"]
    assert sheet["ids"] == [1, 2, 3]
    data = {
        "batch": sheet["batch"],
        "query": query,
        "items": [
            {"id": n, "match": flag, "evidence": "检查了山脊和天空"}
            for n, flag in enumerate([True, False, None], 1)
        ],
    }
    with pytest.raises(ValueError, match="过期"):
        call(photos, "annotate", "-v", "2", data={**data, "query": "其他问题"})
    call(photos, "annotate", "-v", "2", data=data)
    found = call(photos, "search", "--verified", "--query", query)
    assert [r["id"] for r in found["images"]] == [1]
    assert found["images"][0]["observations"]["caption"].startswith("海边")
    report = run_review(photos, "trip").report()
    assert all(not (REVIEW_ONLY_FIELDS & entry.keys()) for entry in report["images"])
    assert "检查了山脊和天空" not in json.dumps(report, ensure_ascii=False)
    stats = found["summary"]["verification"]
    assert (stats["confirmed"], stats["rejected"], stats["uncertain_ids"], stats["pending"]) == (
        1,
        1,
        [3],
        10,
    )
    assert call(photos, "preview", "--scope", "all", "--query", query)["summary"]["ids"][0] == 4
    assert (
        call(photos, "search", "--verified", "--query", "别的条件")["summary"]["verification"][
            "pending"
        ]
        == 13
    )


def test_replaced_source_cannot_stall_whole_album_search(photos: Path) -> None:
    review = album.prepare(photos, "trip")
    Path(review.scores[0].path).write_bytes(b"replaced")
    page = call(photos, "preview", "--scope", "all", "--query", "有太阳")["summary"]
    assert page["ids"] == list(range(2, 14))
    assert 1 in page["invalid_ids"] and page["remaining"] == 0
    with pytest.raises(ReviewError, match="变化"):
        call(photos, "preview", "--ids", "1")
    payload = {
        "batch": page["batch"],
        "query": "有太阳",
        "items": [{"id": i, "match": False, "evidence": "纯色"} for i in page["ids"]],
    }
    call(photos, "annotate", "-v", "1", data=payload)
    assert call(photos, "preview", "--scope", "all", "--query", "有太阳")["summary"]["ids"] == []
    stats = call(photos, "search", "--verified", "--query", "有太阳")["summary"]
    assert stats["invalid_ids"] == [1, 14]
    assert stats["verification"]["rejected"] == 12 and not stats["verification"]["pending"]


def test_saved_order_matches_review_preview_and_delivery(photos: Path) -> None:
    call(photos, "prepare", "--top", "3")
    sheet = call(photos, "preview", "--ids", "1,2,3")["summary"]
    items = [{**note(n), "ratings": dict.fromkeys(DIMENSIONS, 3 * n)} for n in [1, 2, 3]]
    call(photos, "annotate", "-v", "1", data={"batch": sheet["batch"], "items": items})
    result = call(photos, "select", "-v", "2", data={"mode": "aesthetic"})
    order = result["summary"]["ordered_ids"]
    assert order == [3, 2, 1]
    assert [r["id"] for r in call(photos, "review")["images"]] == order
    assert (
        call(photos, "preview", "--include-analyzed", "--scope", "selected")["summary"]["ids"]
        == order
    )
    assert (
        call(photos, "render", "-v", "3", "--preset", "instagram")["summary"]["ordered_ids"]
        == order
    )
    assert call(photos, "render", "-v", "3", "--preset", "avatar")["summary"]["ordered_ids"] == [3]


def test_cli_errors_and_input_file(photos: Path, capsys: pytest.CaptureFixture[str]) -> None:
    call(photos, "prepare")
    assert (
        main(["select", str(photos), "-r", "trip", "-v", "1", "--data", '{"top":4,"top":3}']) == 1
    )
    assert "重复" in json.loads(capsys.readouterr().out)["message"]
    data = photos / "规则.json"
    data.write_text('{"top":3,"prefer":["冷色调"]}', "utf-8-sig")
    assert main(["select", str(photos), "-r", "trip", "-v", "1", "-i", str(data)]) == 0
    assert json.loads(capsys.readouterr().out)["summary"]["selected"] == 3
    assert main(["review", str(photos), "-r", "trip", "--action", "keep", "--photo-id", "5"]) == 1
    assert json.loads(capsys.readouterr().out)["status"] == "error"


def test_cross_entry_review_cleanup_and_restore(photos: Path) -> None:
    call(photos, "prepare", "--top", "1")
    old = run_review(photos, "trip", "swap", photo_id=1, replace_with=2, revision=1)
    assert old.revision == 2
    assert call(photos, "review")["images"][0]["id"] == 2
    undone = call(photos, "review", "--action", "undo", "-v", "2")
    assert undone["images"][0]["id"] == 1
    call(photos, "review", "--action", "export", "-v", "3")
    assert len(list((photos / "精选").glob("*.png"))) == 1
    with pytest.raises(ValueError, match="入选"):
        call(photos, "cleanup", "-v", "3", "--ids", "1")
    other = album.prepare(photos, "other", top=1)
    assert len(other.scores) == 14
    run_review(photos, "other", "keep", revision=1, photo_id=2)
    args = ("-v", "3", "--ids", "2,3")
    before = call(photos, "cleanup", *args)
    assert before["details"]["pending_ids"] == [3] and before["details"]["protected_ids"] == [2]
    src = Path(old.scores[2].path)
    digest = sha256_file(src)
    assert (
        call(photos, "cleanup", *args, "--apply", "--confirm", "bad")["code"] != 0 and src.is_file()
    )
    done = call(photos, "cleanup", *args, "--apply", "--confirm", before["summary"]["fingerprint"])
    assert done["details"]["recycled_ids"] == [3] and not src.exists()
    assert Path(old.scores[1].path).exists()
    options = ["restore", str(photos), "--manifest", done["summary"]["delete_manifest"]]
    assert not execute(parser().parse_args(options))["code"] and not src.exists()
    manifest = Path(done["summary"]["delete_manifest"])
    trash = Path(json.loads(manifest.read_text("utf-8"))["trash_path"])
    recycled = trash.read_bytes()
    trash.write_bytes(b"changed")
    blocked = execute(parser().parse_args([*options, "--apply"]))
    assert blocked["details"]["failed"][0]["kind"] == "changed" and not src.exists()
    trash.write_bytes(recycled)
    assert not execute(parser().parse_args([*options, "--apply"]))["code"]
    assert sha256_file(src) == digest


@pytest.mark.parametrize("preset", SIZES)
def test_preview_and_final_share_crops(photos: Path, preset: str) -> None:
    before = {p: sha256_file(p) for p in photos.iterdir()}
    review = album.prepare(photos, "trip", top=9)
    preview = render(photos, review, preset)
    assert Path(preview["preview"]).is_file() and not (photos / "精选").exists()
    result = render(photos, review, preset, apply=True)
    assert result["ordered_ids"] == preview["ordered_ids"]
    assert result["crops"] == preview["crops"]
    for path in result["files"]:
        with Image.open(path) as im:
            assert im.size == SIZES[preset] and not im.getexif()
    if preset in ("wechat", "grid9"):
        with Image.open(result["collage"]) as im:
            assert im.size == (3240, 3240) and not im.getexif()
        assert len(result["files"]) == 9
        assert result["ordered_ids"][4] == next(r.photo_id for r in review.scores if r.selected)
    assert {p: sha256_file(p) for p in before} == before


def test_custom_crops_dedicated_outputs_and_scope(photos: Path) -> None:
    review = album.prepare(photos, "trip", top=2)
    args = ("--preset", "instagram", "-v", "1", "--ratio", "3:4", "--ids", "2,1", "--apply")
    first = call(photos, "render", *args)["summary"]
    second = call(photos, "render", *args)["summary"]
    assert first["size"] == [1080, 1440] and first["files"] != second["files"]
    assert first["ordered_ids"] == [2, 1] and Path(first["files"][0]).exists()
    with pytest.raises(ValueError):
        render(photos, review, "grid9", ratio="2:3")
    with pytest.raises(ValueError):
        render(photos, review, "avatar", requested=[3])
    assert render(photos, review, "grid9")["empty_slots"] == 7
    with pytest.raises(ReviewError):
        call(photos, "render", "-v", "2", "--preset", "avatar", "--apply")
    with pytest.raises(ReviewError):
        call(photos, "organize", "-v", "2", "--apply")


def test_organize_is_copy_only_and_treats_tags_as_data(photos: Path) -> None:
    review = album.prepare(photos, "trip", top=2)
    review.scores[0].vision = {"caption": "测试", "event": "../../escape", "styles": ["CON"]}
    plan = organize(photos, review)
    assert not (photos / "精选").exists()
    assert plan["count"] == 13
    assert len(organize(photos, review, by="date", scope="selected")["plan"]) == 2
    assert organize(photos, review, by="style")["plan"][0]["album"] == "未分类"
    result = organize(photos, review, apply=True)
    assert result["plan"] == plan["plan"]
    for item in result["plan"]:
        copy = Path(result["directory"]) / item["album"] / item["name"]
        assert copy.resolve().is_relative_to(photos / "精选")
        assert sha256_file(copy) == review.digests[item["id"]]
    assert not (photos.parent / "escape").exists()
    Path(review.scores[0].path).write_bytes(b"changed")
    with pytest.raises(ReviewError):
        organize(photos, review, apply=True)
    with pytest.raises(ReviewError):
        render(photos, review, "avatar", apply=True)
