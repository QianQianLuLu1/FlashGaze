"""新版选片应在组间选满目标，同时保持旧入口的默认行为。"""

from __future__ import annotations

import shutil
from pathlib import Path
from typing import Any

import pytest
from PIL import Image

from flashgaze.core.exporter import Exporter
from flashgaze.core.factory import make_scorer
from flashgaze.core.pipeline import TaskScorer
from flashgaze.core.selection import mark_selected
from flashgaze.utils.config import build_config
from tests.factories import make_scores


@pytest.mark.parametrize("option", ["fill_top", "smart_select"])
def test_fill_skips_duplicate_slots_and_honours_minimum(option: str) -> None:
    batch = make_scores(5)
    batch[1].deduped = True
    batch[2].error = "损坏"
    cfg = build_config(
        ".", top=2, smart_select=option == "smart_select", fill_top=option == "fill_top"
    )
    assert cfg.no_vlm
    mark_selected(batch, cfg)
    assert [i.file for i in batch if i.selected] == ["img_00.jpg", "img_03.jpg"]
    mark_selected(
        batch,
        build_config(
            ".",
            top=2,
            threshold=78,
            smart_select=option == "smart_select",
            fill_top=option == "fill_top",
        ),
    )
    assert [i.file for i in batch if i.selected] == ["img_00.jpg"]
    mark_selected(
        batch,
        build_config(
            ".",
            top=1,
            threshold=0,
            smart_select=option == "smart_select",
            fill_top=option == "fill_top",
        ),
    )
    assert [i.file for i in batch if i.selected] == ["img_00.jpg"]
    mark_selected(batch, build_config(".", top=2))
    assert [i.file for i in batch if i.selected] == ["img_00.jpg"]


@pytest.fixture
def sequence(tmp_path: Path, fixtures_dir: Path) -> list[str]:
    for name in ("duplicate_a.jpg", "duplicate_b.jpg", "gray.jpg", "corrupted.jpg"):
        shutil.copyfile(fixtures_dir / name, tmp_path / name)
    return [str(p) for p in sorted(tmp_path.iterdir(), reverse=True)]


@pytest.mark.parametrize("option", ["fill_top", "smart_select"])
def test_lightweight_dedup_keeps_backup_and_picks_next(sequence: list[str], option: str) -> None:
    config = build_config(
        ".", workers=1, top=2, smart_select=option == "smart_select", fill_top=option == "fill_top"
    )
    results = make_scorer(config).score_paths(sequence)
    assert [s.file for s in results if s.selected] == ["duplicate_a.jpg", "gray.jpg"]
    report = Exporter.build_report(results)
    a, b, gray, bad = report["images"]
    assert a["group_id"] == b["group_id"] != gray["group_id"]
    assert b["deduped"] and not b["selected"] and b["selection_reason"]
    assert bad["error"] and not bad["selected"]
    assert len({s["photo_id"] for s in report["images"]}) == 4
    assert report["summary"]["selection"]["shortfall"] == 0
    assert report["summary"]["selection"]["alternates"] == 1
    assert all(not s.vlm_applied for s in results)


def test_resumed_task_has_same_groups_and_shortfall(sequence: list[str]) -> None:
    cfg = build_config(".", workers=1, top=5, smart_select=True)
    scores = make_scorer(cfg).score_paths(sequence)
    task = TaskScorer(cfg)
    partial = [task.score(path)[0] for path in sequence]
    task.finalize(partial)
    assert Exporter.build_report(partial) == Exporter.build_report(scores)
    summary = Exporter.build_report(partial)["summary"]["selection"]
    assert summary["shortfall"] == 3 and summary["shortfall_reason"]


def test_flat_but_different_colours_are_distinct(tmp_path: Path) -> None:
    paths = []
    for colour in ("red", "green", "blue", "black", "white"):
        path = tmp_path / f"{colour}.png"
        Image.new("RGB", (64, 64), colour).save(path)
        paths.append(str(path))
    scores = make_scorer(build_config(".", smart_select=True, workers=1)).score_paths(paths)
    assert all(s.selected and not s.deduped for s in scores)
    assert Exporter.build_report(scores)["summary"]["selection"]["alternates"] == 0


def _burst_frame(path: Path, offset: int, time: str | None) -> str:
    exif = Image.Exif()
    if time is not None:
        exif[36867] = f"2026:12:11 10:00:{time}"
    img = Image.new("RGB", (192, 128), (85 + offset, 100 + offset, 125 + offset))
    img.paste((20 + offset, 60 + offset, 5 + offset), (40, 30, 163, 97))
    img.save(path, exif=exif)
    return str(path)


@pytest.mark.parametrize(
    ("second", "same_group"),
    [("02", True), ("03", False), (None, False), ("xx", False)],
)
def test_burst_needs_both_time_and_similarity(
    tmp_path: Path, second: str | None, same_group: bool
) -> None:
    paths = [
        _burst_frame(tmp_path / "a.png", 0, "00"),
        _burst_frame(tmp_path / "b.png", 12, second),
        _burst_frame(tmp_path / "c.png", 100, "01"),
    ]
    for option in ("smart_select", "fill_top"):
        results = make_scorer(
            build_config(
                ".", workers=1, smart_select=option == "smart_select", fill_top=option == "fill_top"
            )
        ).score_paths(paths)
        assert sum(i.selected for i in results) == (
            2 if same_group and option == "smart_select" else 3
        )


def test_duplicate_group_reproducible_across_workers(sequence: list[str]) -> None:
    one = make_scorer(build_config(".", workers=1, smart_select=True)).score_paths(sequence)
    pool = make_scorer(build_config(".", workers=2, smart_select=True)).score_paths(sequence[::-1])
    assert Exporter.build_report(one) == Exporter.build_report(pool)
    assert Exporter.build_report(pool)["summary"]["selection"]["alternates"] == 1


def test_trusted_merge_regroups_new_duplicate_and_uses_current_paths(
    tmp_path: Path, fixtures_dir: Path
) -> None:
    from flashgaze.core.cleanup import _resolve_scored

    originals = []
    for name in ("duplicate_a.jpg", "gray.jpg"):
        path = tmp_path / name
        shutil.copy2(fixtures_dir / name, path)
        originals.append(str(path))
    config = build_config(str(tmp_path), workers=1, fill_top=True, top=2)
    before = make_scorer(config).score_paths(originals)
    added = tmp_path / "duplicate_b.jpg"
    shutil.copy2(originals[0], added)
    final, origin = _resolve_scored([*originals, str(added)], before, config, trust_scored=True)
    assert origin == "caller"
    assert [r.file for r in final if r.selected] == ["duplicate_a.jpg", "gray.jpg"]
    assert [r.file for r in final if r.deduped] == ["duplicate_b.jpg"]


def test_contract_describes_selection_and_copy_only_review() -> None:
    from flashgaze.cli.contract import build_contract

    contract = build_contract()
    assert "photo_id" in contract["selection_image"]["required"]
    assert contract["mcp"]["tools"]["review_selection"]["export"] == "copy"
    assert (
        contract["cli"]["commands"]["review"]["inputSchema"]["properties"]["revision"]["minimum"]
        == 1
    )


def test_capture_timezone_and_subseconds_determine_burst(tmp_path: Path) -> None:
    paths = []
    for name, timestamp, zone, sub, offset in (
        ("a", "10:00:00", "+08:00", "050", 0),
        ("b", "03:00:02", "+01:00", "050", 10),
        ("c", "10:00:01", "+09:00", "000", 20),
        ("d", "10:00:02", "+08:00", "051", 30),
    ):
        path = tmp_path / f"{name}.png"
        _burst_frame(path, offset, None)
        with Image.open(path) as src:
            img = src.copy()
        exif = Image.Exif()
        exif[34665] = {36867: f"2026:12:11 {timestamp}", 36881: zone, 37521: sub}
        img.save(path, exif=exif)
        paths.append(str(path))
    batch = make_scorer(build_config(".", workers=1, smart_select=True)).score_paths(paths)
    groups = {s.file: getattr(s, "group_id", None) for s in batch}
    assert groups["a.png"] == groups["b.png"]
    assert len(set(groups.values())) == 3


def test_optional_frame_failure_does_not_discard_valid_cv_score(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from flashgaze.core import smart_selection

    path = _burst_frame(tmp_path / "usable.png", 0, "00")

    def fail(*args: object) -> None:
        raise ValueError("cannot extract features")

    monkeypatch.setattr(smart_selection, "frame_for", fail)
    result = make_scorer(build_config(".", workers=1, smart_select=True)).score_paths([path])
    assert not result[0].error and result[0].selected
    assert Exporter.build_report(result)["summary"]["selection"]["warnings"]


def test_task_reuses_completed_features_in_memory_without_decoding_twice(
    sequence: list[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    import collections

    calls: list[str] = []
    orig = Image.open

    def counted(path: str, *args: Any, **kwargs: Any) -> Image.Image:
        calls.append(str(path))
        return orig(path, *args, **kwargs)

    monkeypatch.setattr(Image, "open", counted)
    task = TaskScorer(build_config(".", workers=1, fill_top=True, top=2))
    rows = [task.score(path)[0] for path in sequence]
    before = collections.Counter(calls)
    assert all(before[path] >= 1 for path in sequence)
    task.finalize(rows)
    assert collections.Counter(calls) == before
    assert Exporter.build_report(rows)["summary"]["selection"]["alternates"] == 1


def test_untrusted_reuse_keeps_numbering_and_skips_corrupt_row(sequence: list[str]) -> None:
    from flashgaze.core.cleanup import _resolve_scored

    cfg = build_config(".", workers=1, fill_top=True, top=2)
    expected = make_scorer(cfg).score_paths(sequence)
    corrupt_first = sorted(sequence)
    result, source = _resolve_scored(corrupt_first, expected, cfg, trust_scored=False)
    assert source == "engine_with_caller_errors"
    assert Exporter.build_report(result) == Exporter.build_report(expected)


def test_missing_photo_during_reuse_is_not_selected(sequence: list[str]) -> None:
    from flashgaze.core.cleanup import _resolve_scored

    cfg = build_config(".", workers=1, fill_top=True, top=2)
    before = make_scorer(cfg).score_paths(sequence)
    path = next(Path(p) for p in sequence if p.endswith("duplicate_a.jpg"))
    path.unlink()
    result, _ = _resolve_scored(sequence, before, cfg, trust_scored=True)
    bad = next(r for r in result if r.file == path.name)
    assert bad.error and not bad.selected
    assert [r.file for r in result if r.selected] == ["duplicate_b.jpg", "gray.jpg"]
