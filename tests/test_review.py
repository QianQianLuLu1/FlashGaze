"""跨入口复选仓库。驱动完整生命周期，任何失败不得改原图或覆盖已保存的决定。"""

from __future__ import annotations

import json
import os
import shutil
from pathlib import Path
from typing import Any

import pytest

from flashgaze.core import pipeline
from flashgaze.utils.config import build_config


@pytest.fixture
def album(tmp_path: Path, fixtures_dir: Path) -> Path:
    for name in ("duplicate_a.jpg", "duplicate_b.jpg", "gray.jpg", "corrupted.jpg"):
        shutil.copy2(fixtures_dir / name, tmp_path / name)
    return tmp_path


def _start(ws: Path, review_id: str = "trip") -> Any:
    from flashgaze.core import review

    cfg = build_config(str(ws), fill_top=True, top=2, workers=1, api_key="secret-key")
    scores, _, _ = pipeline.score_prepared(pipeline.prepare(str(ws), cfg))
    return review.create_review(ws, review_id, scores, cfg)


def test_cleanup_protects_swap_across_albums_and_reopens_missing_alternates(album: Path) -> None:
    from flashgaze.core.cleanup import run_cleanup
    from flashgaze.core.review import run_review

    sub = album / "day"
    sub.mkdir()
    for path in album.glob("*.jpg"):
        shutil.copy2(path, sub / path.name)
    _start(sub)
    run_review(sub, "trip", "swap", photo_id=1, replace_with=2, revision=1)
    cfg = build_config(str(album), workers=1, no_vlm=True, threshold=100)
    preview = run_cleanup(album, cfg)
    kept = sub / "duplicate_b.jpg"
    assert str(kept) not in [r["path"] for r in preview["pending_delete"]]
    assert preview["summary"]["protected"] == 1
    assert preview["protected"][0]["reviews"] == ["day/trip"]
    assert preview["protected"][0]["path"] == str(kept)
    actual = run_cleanup(
        album, cfg, dry_run=False, force=True, confirm_fingerprint=preview["summary"]["fingerprint"]
    )
    assert actual["summary"]["deleted"] > 0 and kept.exists()
    assert not (sub / "duplicate_a.jpg").exists()
    reopened = run_review(sub, "trip")
    assert reopened.scores[0].unavailable and reopened.scores[1].manual == "keep"
    assert not reopened.scores[1].unavailable
    run_review(sub, "trip", "exclude", photo_id=3, revision=2)
    run_review(sub, "trip", "export", revision=3)
    assert (sub / "精选" / kept.name).read_bytes() == kept.read_bytes()


def test_review_persists_swap_rejects_stale_edits_and_exports_copies(album: Path) -> None:
    first = _start(album)
    from flashgaze.core.review import ReviewError, run_review

    original = {p: p.read_bytes() for p in album.glob("*.jpg")}
    assert first.revision == 1
    manifest = album / ".flashgaze_reviews" / "trip" / "review.json"
    text = manifest.read_text("utf-8")
    assert "secret-key" not in text and str(album.name) not in text
    changed = run_review(album, "trip", "swap", photo_id=1, replace_with=2, revision=1)
    assert changed.revision == 2
    again = run_review(album, "trip")
    assert [r.file for r in again.scores if r.selected] == ["duplicate_b.jpg", "gray.jpg"]
    assert not again.scores[1].deduped and again.scores[1].automatic_deduped
    for revision in (None, 1):
        with pytest.raises(ReviewError, match="版本"):
            run_review(album, "trip", "reset", revision=revision)
        with pytest.raises(ReviewError, match="版本"):
            run_review(album, "trip", "export", revision=revision)
    assert not (album / "精选").exists()
    result = run_review(album, "trip", "export", revision=2).report()
    assert result["summary"]["export"]["exported"] == 2
    assert {p.name for p in (album / "精选").iterdir()} == {"duplicate_b.jpg", "gray.jpg"}
    assert {p: p.read_bytes() for p in album.glob("*.jpg")} == original
    reset = run_review(album, "trip", "reset", revision=2)
    assert [r.photo_id for r in reset.scores if r.selected] == [1, 3]
    assert all(not r.manual for r in reset.scores)


def test_protection_union_and_fail_closed_when_locked_or_corrupt(album: Path) -> None:
    from flashgaze.core.cleanup import run_cleanup
    from flashgaze.core.review import run_review
    from flashgaze.utils.writer_lock import writer_lock

    cfg = build_config(str(album), workers=1, no_vlm=True, threshold=100)
    for name in ("a", "b"):
        _start(album, name)
        run_review(album, name, "keep", photo_id=2, revision=1)
    assert run_cleanup(album, cfg)["protected"][0]["reviews"] == ["a", "b"]
    run_review(album, "a", "exclude", photo_id=2, revision=2)
    preview = run_cleanup(album, cfg)
    assert preview["protected"][0]["reviews"] == ["b"]
    folder = album / ".flashgaze_reviews/b"
    with writer_lock(folder):
        result = run_cleanup(
            album,
            cfg,
            dry_run=False,
            force=True,
            confirm_fingerprint=preview["summary"]["fingerprint"],
        )
        assert result["summary"]["review_error"] and not result["deleted"]
    (folder / "review.json").write_text("broken", encoding="utf-8")
    assert run_cleanup(album, cfg, dry_run=False)["summary"]["review_error"]
    assert len(list(album.glob("*.jpg"))) == 4
    assert not (album / ".flashgaze_deleted").exists()


def test_new_manual_keep_cannot_race_a_cleanup_in_a_parent_album(
    album: Path, tmp_path_factory: pytest.TempPathFactory, monkeypatch: pytest.MonkeyPatch
) -> None:
    from flashgaze.core import cleanup, review

    nested = album / "day"
    nested.mkdir()
    other = tmp_path_factory.mktemp("independent_album")
    for target in (nested, other):
        for path in album.glob("*.jpg"):
            shutil.copyfile(path, target / path.name)
    config = build_config(str(album), workers=1, no_vlm=True, threshold=100)
    preview = cleanup.run_cleanup(album, config)
    assert preview["summary"]["protected"] == 0
    original = cleanup._apply_cleanup
    checks = []

    def after_reading_lists(*args: Any, **kwargs: Any) -> dict[str, Any]:
        with pytest.raises(review.ReviewError, match="清理"):
            _start(nested, "late")
            review.run_review(nested, "late", "keep", photo_id=2, revision=1)
        _start(other, "unrelated")
        review.run_review(other, "unrelated", "keep", photo_id=2, revision=1)
        checks.append(True)
        return original(*args, **kwargs)

    with monkeypatch.context() as scope:
        scope.setattr(cleanup, "_apply_cleanup", after_reading_lists)
        result = cleanup.run_cleanup(
            album, config, dry_run=False, force=True, confirm_fingerprint="stale"
        )
    assert checks and result["summary"]["confirm_required"]
    assert not result["deleted"]
    _start(nested, "after")
    review.run_review(nested, "after", "keep", photo_id=2, revision=1)
    assert cleanup.run_cleanup(album, config)["protected"][0]["reviews"] == ["day/after"]


def test_protection_covers_alternate_paths_and_new_manual_choices(album: Path) -> None:
    from flashgaze.core.cleanup import classify_and_delete, pending_fingerprint
    from flashgaze.core.review import run_review
    from flashgaze.models.schemas import ImageScore

    sub = album / "day"
    sub.mkdir()
    (sub / "unused").mkdir()
    for source in album.glob("*.jpg"):
        shutil.copyfile(source, sub / source.name)
    _start(sub)
    path = sub / "unused" / ".." / "duplicate_b.jpg"
    other = album / "gray.jpg"
    rows = [ImageScore(p.name, str(p), 40, 50, None, 0, 45) for p in (path, other)]
    first = classify_and_delete(album, rows)["summary"]["fingerprint"]
    run_review(sub, "trip", "keep", photo_id=2, revision=1)
    preview = classify_and_delete(album, rows)
    assert preview["protected"][0]["reviews"] == ["day/trip"]
    assert preview["summary"]["fingerprint"] == pending_fingerprint([other]) != first
    blocked = classify_and_delete(album, rows, dry_run=False, force=True, confirm_fingerprint=first)
    assert blocked["summary"]["confirm_required"] and not blocked["deleted"]
    assert path.is_file() and other.is_file()
    rows[0].selected = True
    report = classify_and_delete(album, rows)
    assert report["summary"]["protected"] == report["summary"]["selected"] == 1
    assert report["protected"][0]["selected"] is True
    assert report["summary"]["to_delete"] == 1


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("tags", "人像"),
        ("people", [{}]),
        ("crop_box", [0, 0, 1]),
        ("presentation_order", -2),
        ("mean_rgb", [0, 0, 999]),
        ("automatic_selected", "yes"),
        ("preset", "unknown"),
    ],
)
def test_invalid_review_data_blocks_edit_and_cleanup(album: Path, field: str, value: Any) -> None:
    from flashgaze.core.cleanup import classify_and_delete
    from flashgaze.core.review import ReviewError, _digest, run_review

    review = _start(album)
    path = album / ".flashgaze_reviews/trip/review.json"
    data = json.loads(path.read_text("utf-8"))
    data.pop("checksum")
    data["images"][0][field] = value
    data["checksum"] = _digest(data)
    path.write_text(json.dumps(data), "utf-8")
    with pytest.raises(ReviewError, match="损坏"):
        run_review(album, "trip", "reset", revision=1)
    result = classify_and_delete(album, list(review.scores), dry_run=False)
    assert result["summary"]["review_error"] and not result["deleted"]


def test_legacy_review_is_still_protected_and_editable(album: Path) -> None:
    from flashgaze.core.cleanup import run_cleanup
    from flashgaze.core.review import _digest, run_review

    _start(album)
    run_review(album, "trip", "swap", photo_id=1, replace_with=2, revision=1)
    path = album / ".flashgaze_reviews/trip/review.json"
    data = json.loads(path.read_text("utf-8"))
    for key in ("checksum", "undo", "preference_key"):
        data.pop(key)
    for row in data["images"]:
        for key in (
            "capture_date",
            "unavailable",
            "tags",
            "tag_source",
            "defects",
            "people",
            "preset",
            "crop_box",
            "crop_warning",
            "presentation_order",
            "mean_rgb",
            "preference_adjustment",
            "preset_fit",
        ):
            row.pop(key)
    data["checksum"] = _digest(data)
    path.write_text(json.dumps(data), "utf-8")
    config = build_config(str(album), workers=1, no_vlm=True, threshold=100)
    assert run_cleanup(album, config)["protected"][0]["file"] == "duplicate_b.jpg"
    assert not run_review(album, "trip").undo
    run_review(album, "trip", "exclude", photo_id=2, revision=2)
    assert not run_cleanup(album, config)["protected"]
    assert run_review(album, "trip", "undo", revision=3).scores[1].manual == "keep"


def test_undo_is_persistent_single_step_and_respects_versions(album: Path) -> None:
    from flashgaze.core.cleanup import run_cleanup
    from flashgaze.core.review import ReviewError, run_review

    _start(album)
    run_review(album, "trip", "swap", photo_id=1, replace_with=2, revision=1)
    run_review(album, "trip", "export", revision=2)
    run_review(album, "trip", "undo", revision=2, check=True)
    assert run_review(album, "trip").revision == 2
    restored = run_review(album, "trip", "undo", revision=2)
    assert restored.revision == 3
    assert [r.photo_id for r in restored.scores if r.selected] == [1, 3]
    assert restored.scores[1].deduped and not restored.scores[1].manual
    assert (album / "精选/duplicate_b.jpg").exists()
    cfg = build_config(str(album), workers=1, no_vlm=True, threshold=100)
    assert not run_cleanup(album, cfg)["protected"]
    with pytest.raises(ReviewError, match="撤销"):
        run_review(album, "trip", "undo", revision=3)
    run_review(album, "trip", "exclude", photo_id=3, revision=3)
    run_review(album, "trip", "keep", photo_id=2, revision=4)
    run_review(album, "trip", "reset", revision=5)
    with pytest.raises(ReviewError, match="版本"):
        run_review(album, "trip", "undo", revision=5)
    reset_undone = run_review(album, "trip", "undo", revision=6)
    assert [r.manual for r in reset_undone.scores] == ["", "keep", "exclude", ""]
    assert run_cleanup(album, cfg)["protected"][0]["file"] == "duplicate_b.jpg"


def test_exclude_does_not_refill_and_keep_overrides_automatic_choice(album: Path) -> None:
    _start(album)
    from flashgaze.core.review import ReviewError, run_review

    excluded = run_review(album, "trip", "exclude", photo_id=1, revision=1)
    assert [r.photo_id for r in excluded.scores if r.selected] == [3]
    kept = run_review(album, "trip", "keep", photo_id=2, revision=2)
    assert [r.photo_id for r in kept.scores if r.selected] == [2, 3]
    for invalid in (0, 4, 7):
        with pytest.raises(ReviewError):
            run_review(album, "trip", "keep", photo_id=invalid, revision=3)
    with pytest.raises(ReviewError):
        _start(album)
    assert run_review(album, "trip").revision == 3


def test_same_size_content_change_blocks_export_before_first_copy(album: Path) -> None:
    _start(album)
    from flashgaze.core.review import ReviewError, run_review

    path = album / "gray.jpg"
    stat = path.stat()
    data = path.read_bytes()
    path.write_bytes(data[:-1] + b"X")
    os.utime(path, ns=(stat.st_atime_ns, stat.st_mtime_ns))
    with pytest.raises(ReviewError, match="变化"):
        run_review(album, "trip", "export", revision=1)
    assert not (album / "精选").exists()


def test_invalid_paths_ids_and_tampered_records_are_rejected(album: Path) -> None:
    from flashgaze.core import review

    for unsafe in ("", "../x", "A/B", "CON", "x" * 65):
        with pytest.raises(review.ReviewError):
            _start(album, unsafe)
    assert not (album / ".flashgaze_reviews").exists()
    _start(album)
    with pytest.raises(review.ReviewError):
        review.run_review(album, "trip", "export", revision=1, dest_dir="../outside")
    path = album / ".flashgaze_reviews" / "trip" / "review.json"
    data = json.loads(path.read_text("utf-8"))
    data["images"][0]["path"] = "../outside.jpg"
    path.write_text(json.dumps(data), "utf-8")
    with pytest.raises(review.ReviewError):
        review.run_review(album, "trip", "export", revision=1)
    assert not (album / "精选").exists()


def test_review_check_is_read_only_and_rejects_bad_swap(album: Path) -> None:
    _start(album)
    from flashgaze.core.review import ReviewError, run_review

    before = {p: p.read_bytes() for p in album.rglob("*") if p.is_file()}
    run_review(album, "trip", "exclude", photo_id=1, revision=1, check=True)
    run_review(album, "trip", "export", revision=1, check=True)
    with pytest.raises(ReviewError):
        run_review(album, "trip", "swap", photo_id=1, replace_with=3, revision=1)
    assert {p: p.read_bytes() for p in album.rglob("*") if p.is_file()} == before
    assert not (album / "精选").exists()


def test_cli_preflight_create_resume_and_copy(
    album: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    from flashgaze.cli.entry import main

    args = [
        "score",
        str(album),
        "--top",
        "2",
        "--smart-select",
        "--review-id",
        "cli",
        "--workers",
        "1",
        "--json",
    ]
    assert main(["--check", *args]) == 0
    effective = json.loads(capsys.readouterr().out)["details"]["effective"]
    assert effective["smart_select"] and effective["no_vlm"]
    assert not (album / ".flashgaze_reviews").exists()
    assert main(args) == 0
    initial = json.loads(capsys.readouterr().out)
    assert initial["summary"]["review"] == {"review_id": "cli", "revision": 1}
    base = ["review", str(album), "--review-id", "cli", "--json"]
    swap = [*base, "--action", "swap", "--photo-id", "1", "--replace-with", "2", "--revision", "1"]
    assert main(["--check", *swap]) == 0
    _ = capsys.readouterr()
    assert main(swap) == 0
    after = json.loads(capsys.readouterr().out)
    assert after["summary"]["review"]["revision"] == 2
    assert main(swap) == 1
    assert json.loads(capsys.readouterr().out)["status"] == "error"
    assert main([*base, "--action", "export", "--revision", "2"]) == 0
    assert (album / "精选/duplicate_b.jpg").exists()
    assert not (album / "精选/duplicate_a.jpg").exists()
    assert main(["--check", *args]) == 1


def test_cli_task_smart_selection_and_legacy_contract(
    album: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    from flashgaze.cli.entry import main

    base = ["score", str(album), "--top", "2", "--workers", "1", "--json"]
    assert main([*base, "--no-vlm"]) == 0
    old = json.loads(capsys.readouterr().out)
    assert "photo_id" not in old["images"][0] and "selection" not in old["summary"]
    assert main([*base, "--fill-top", "--task", "batch1"]) == 0
    assert json.loads(capsys.readouterr().out)["state"] == "completed"
    assert main(["score", str(album), "--task-result", "batch1"]) == 0
    saved = json.loads(capsys.readouterr().out)
    assert [s["file"] for s in saved["images"] if s["selected"]] == ["duplicate_a.jpg", "gray.jpg"]


def test_mcp_and_cli_share_version_and_workspace(
    album: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    pytest.importorskip("mcp")
    from flashgaze import mcp_server as server
    from flashgaze.cli.entry import main

    monkeypatch.setenv("FLASHGAZE_MCP_ALLOWED_ROOTS", str(album))
    options = {"directory": str(album), "review_id": "mix"}
    checked = json.loads(server.check_invocation("score_images", {**options, "fill_top": True}))
    assert checked["code"] == 0 and not (album / ".flashgaze_reviews").exists()
    first = json.loads(
        server.score_images(str(album), review_id="mix", workers=1, fill_top=True, top=2)
    )
    assert first["summary"]["review"]["revision"] == 1
    assert (
        main(
            [
                "review",
                str(album),
                "--review-id",
                "mix",
                "--action",
                "exclude",
                "--photo-id",
                "3",
                "--revision",
                "1",
            ]
        )
        == 0
    )
    _ = capsys.readouterr()
    view = json.loads(server.review_selection(**options))
    assert view["summary"]["review"]["revision"] == 2 and view["summary"]["selected"] == 1
    request = {**options, "action": "swap", "photo_id": 1, "replace_with": 2, "revision": 2}
    assert json.loads(server.check_invocation("review_selection", request))["code"] == 0
    swapped = json.loads(server.review_selection(**request))
    assert swapped["summary"]["review"]["revision"] == 3
    assert [r["photo_id"] for r in swapped["images"] if r["selected"]] == [2]
    assert json.loads(server.review_selection(**options, action="export", revision=3))["code"] == 0
    assert {p.name for p in (album / "精选").iterdir()} == {"duplicate_b.jpg"}
    monkeypatch.setenv("FLASHGAZE_MCP_ALLOWED_ROOTS", str(album / "精选"))
    assert json.loads(server.review_selection(**options))["code"] == 1
    assert json.loads(server.check_invocation("review_selection", options))["code"] == 1


def test_review_never_runs_move_or_exif_during_creation(album: Path) -> None:
    from flashgaze.cli.entry import main

    for flags in (["--export", "--move"], ["--exif"]):
        assert main(["score", str(album), "--review-id", "safe", "--fill-top", *flags]) == 1
    assert not (album / ".flashgaze_reviews").exists()


def test_web_review_cross_client_stale_copy_and_report(album: Path) -> None:
    _start(album)
    from flashgaze.core.review import ReviewError, run_review
    from flashgaze.webui import runner

    with pytest.raises(ReviewError):
        runner.open_review(str(album), "trip", allowed_roots=[str(album / "other")])
    result = runner.open_review(str(album), "trip", allowed_roots=[str(album)])
    assert result.summary["review"]["revision"] == 1
    edited = runner.edit_review(result, "swap", 1, 2)
    assert run_review(album, "trip").scores[1].selected
    assert runner.export_to_dir(result, "old")[0] == 0 and not (album / "old").exists()
    assert runner.export_to_dir(edited, "move", move=True)[0] == 0
    assert runner.export_to_dir(edited, "picked")[0] == 2
    assert (album / "picked/duplicate_b.jpg").exists()
    manifest = album / "confirmed.json"
    assert runner.export_manifest(edited, "json", str(manifest))[0]
    report = json.loads(manifest.read_text("utf-8"))
    assert report["summary"]["review"]["revision"] == 2
    assert [r["photo_id"] for r in report["images"] if r["selected"]] == [2, 3]
    run_review(album, "trip", "reset", revision=2)
    assert not runner.export_manifest(edited, "json", str(manifest))[0]


def test_web_start_and_ordinary_score_have_separate_lifetimes(album: Path) -> None:
    from flashgaze.models.options import ScoringOptions
    from flashgaze.webui import runner

    code, _, result = runner.run_scoring(
        str(album), options=ScoringOptions(smart_select=True, workers=1)
    )
    assert code == 0 and result
    assert not (album / ".flashgaze_reviews").exists()
    reviewed = runner.start_review(result, "day1")
    assert "review" not in result.summary
    assert reviewed.summary["review"]["review_id"] == "day1"
    assert runner.open_review(str(album), "day1").scored == reviewed.scored


def test_csv_and_excel_show_number_final_selection_and_original_recommendation(album: Path) -> None:
    import csv

    from flashgaze.webui import runner

    _start(album)
    edited = runner.edit_review(runner.open_review(str(album), "trip"), "swap", 1, 2)
    csv_file = album / "chosen.csv"
    assert runner.export_manifest(edited, "csv", str(csv_file))[0]
    with csv_file.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    assert rows[1]["photo_id"] == "2" and rows[1]["group_id"] == "1"
    assert rows[1]["automatic_selected"] == "False" and rows[1]["selected"] == "True"
    assert rows[1]["manual"] == "keep" and "备选" in rows[1]["selection_reason"]
    assert rows[0]["manual"] == "exclude" and rows[0]["selected"] == "False"
    openpyxl = pytest.importorskip("openpyxl")
    xlsx = album / "chosen.xlsx"
    assert runner.export_manifest(edited, "xlsx", str(xlsx))[0]
    book = openpyxl.load_workbook(xlsx)
    header, _, new, *_ = list(book.active.values)
    assert list(header) == list(rows[0])
    assert new[header.index("selected")] is True
    assert new[header.index("automatic_selected")] is False
    assert new[header.index("photo_id")] == 2
    book.close()


@pytest.mark.parametrize(
    "path",
    ["gray.jpg", ".flashgaze_reviews/trip/review.json", ".flashgaze_reviews/trip/writer.lock"],
)
def test_report_cannot_replace_photo_or_review_files(album: Path, path: str) -> None:
    from flashgaze.cli.entry import main
    from flashgaze.webui import runner

    _start(album)
    before = (album / path).read_bytes()
    for command in ("score", "cleanup"):
        args = [command, str(album), "--fill-top", "--json", "--output", path, "--workers", "1"]
        assert main(["--check", *args]) == 1
        assert main(args) == 1
    current = runner.open_review(str(album), "trip")
    assert not runner.export_manifest(current, "json", path)[0]
    assert (album / path).read_bytes() == before


def test_review_writer_lock_blocks_other_clients(album: Path) -> None:
    from flashgaze.core.review import ReviewError, run_review
    from flashgaze.utils.writer_lock import writer_lock

    _start(album)
    with writer_lock(album / ".flashgaze_reviews" / "trip") as lock:
        assert lock is not None
        with pytest.raises(ReviewError, match="写入"):
            run_review(album, "trip", "exclude", photo_id=1, revision=1)
    assert run_review(album, "trip").revision == 1


def test_second_list_cannot_use_review_storage_as_export_dir(album: Path) -> None:
    from flashgaze.cli.entry import main
    from flashgaze.webui import runner

    _start(album)
    target = ".flashgaze_reviews/trip"
    args = ["score", str(album), "--fill-top", "--export", "--export-dir", target]
    assert main(["--check", *args]) == 1
    from flashgaze.models.options import ScoringOptions

    code, _, current = runner.run_scoring(
        str(album), options=ScoringOptions(no_vlm=True, workers=1)
    )
    assert code == 0 and current is not None
    assert runner.export_to_dir(current, target)[0] == 0
    assert not list((album / target).glob("*.jpg"))
    pytest.importorskip("mcp")
    from flashgaze.mcp_server import _export_destination

    with pytest.raises(ValueError):
        _export_destination(str(album), target)


def test_review_copy_respects_existing_files_in_case_insensitive_folders(album: Path) -> None:
    from flashgaze.core.review import run_review

    _start(album)
    dest = album / "精选"
    dest.mkdir()
    existing = dest / "GRAY.JPG"
    existing.write_bytes(b"previous output")
    result = run_review(album, "trip", "export", revision=1)
    assert existing.read_bytes() == b"previous output"
    assert result.export and result.export.exported == 2
    (target,) = (p for p in dest.iterdir() if p.name != "GRAY.JPG" and p.stem.startswith("gray"))
    assert target.read_bytes() == (album / "gray.jpg").read_bytes()


def test_new_file_during_review_export_is_never_overwritten(
    album: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from flashgaze.core.exporter import Exporter
    from flashgaze.core.review import run_review

    _start(album)
    dest = album / "精选"
    resolve = Exporter._resolve_conflict_fast

    def conflict(filename: str, existing: set[str]) -> str:
        name = resolve(filename, existing)
        if filename == "gray.jpg":
            (dest / name).write_bytes(b"from another copy")
        return name

    monkeypatch.setattr(Exporter, "_resolve_conflict_fast", staticmethod(conflict))
    result = run_review(album, "trip", "export", revision=1).report()
    assert (dest / "gray.jpg").read_bytes() == b"from another copy"
    assert result["status"] == "partial" and result["code"] == 5
    assert result["summary"]["export"]["exported"] == 1 and result["summary"]["export_failed"] == 1


def test_review_ordinary_threshold_has_no_fictitious_target(album: Path) -> None:
    from flashgaze.core.review import create_review, run_review

    cfg = build_config(str(album), threshold=0, workers=1, no_vlm=True)
    scored, _, _ = pipeline.score_prepared(pipeline.prepare(str(album), cfg))
    create_review(album, "all", scored, cfg)
    report = run_review(album, "all").report()
    assert report["summary"]["selected"] == 3
    stats = report["summary"]["selection"]
    assert stats["target"] is None and stats["shortfall"] == 0
    assert not stats["shortfall_reason"]


def test_change_after_precheck_cannot_leave_a_different_review_copy(
    album: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from flashgaze.core.exporter import Exporter
    from flashgaze.core.review import run_review

    _start(album)
    copy = Exporter.export_images

    def changed(self: Exporter, *args: Any, **kwargs: Any) -> int:
        (album / "gray.jpg").write_bytes(b"new content")
        return copy(self, *args, **kwargs)

    monkeypatch.setattr(Exporter, "export_images", changed)
    result = run_review(album, "trip", "export", revision=1).report()
    assert result["code"] == 5 and result["summary"]["export_failed"] == 1
    assert not (album / "精选/gray.jpg").exists()
    assert (album / "gray.jpg").read_bytes() == b"new content"
