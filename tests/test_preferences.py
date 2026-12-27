"""手动确认之后才学习。覆盖跨相册生效、暂停、撤回与清空。"""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from PIL import Image

from flashgaze.cli.entry import main
from flashgaze.core.review import create_review, run_review
from flashgaze.core.smart_selection import apply_selection
from flashgaze.models.schemas import ImageScore, SelectionScore
from flashgaze.utils.config import build_config


def test_learning_preflight_rejects_empty_and_paused_without_writes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from flashgaze.core.preferences import update_preferences

    home = tmp_path / "private"
    monkeypatch.setattr(Path, "home", classmethod(lambda cls: home))
    path = tmp_path / "photo.png"
    Image.new("RGB", (16, 16), "green").save(path)
    row = ImageScore(path.name, str(path), 90, 60, None, 0, 70, selected=True)
    create_review(tmp_path, "trip", [row], build_config(str(tmp_path), no_vlm=True))
    for check in (True, False):
        with pytest.raises(ValueError, match="人工选择"):
            run_review(tmp_path, "trip", "learn", revision=1, check=check)
        assert not home.exists()
    run_review(tmp_path, "trip", "keep", photo_id=1, revision=1)
    run_review(tmp_path, "trip", "learn", revision=2, check=True)
    assert not home.exists()
    update_preferences("pause")
    for check in (True, False):
        with pytest.raises(ValueError, match="暂停"):
            run_review(tmp_path, "trip", "learn", revision=2, check=check)
    update_preferences("resume")
    run_review(tmp_path, "trip", "learn", revision=2)
    run_review(tmp_path, "trip", "undo", revision=2)
    run_review(tmp_path, "trip", "learn", revision=3, check=True)
    assert update_preferences("show")["samples"] == 1
    run_review(tmp_path, "trip", "learn", revision=3)
    assert update_preferences("show")["samples"] == 0


def test_opt_in_statistics_are_local_idempotent_and_can_be_paused_and_cleared(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    home = tmp_path / "private"
    monkeypatch.setattr(Path, "home", classmethod(lambda cls: home))
    photos = tmp_path / "private_album"
    photos.mkdir()
    scores: list[ImageScore] = []
    for i in range(20):
        path = photos / f"secret_{i}.png"
        Image.new("RGB", (12, 12), (i * 10, 100, 30)).save(path)
        scores.append(ImageScore(path.name, str(path), 90 if i < 10 else 10, 60, None, 0, 70))
    cfg = build_config(str(photos), top=1, no_vlm=True)
    review = create_review(photos, "private_list", scores, cfg)
    for row in review.scores[:19]:
        choice = "keep" if row.sharpness == 90 else "exclude"
        review = run_review(
            photos, "private_list", choice, photo_id=row.photo_id, revision=review.revision
        )
    assert not home.exists()

    def learn() -> int:
        return int(
            run_review(photos, "private_list", "learn", revision=review.revision).report()[
                "summary"
            ]["preferences"]["samples"]
        )

    def select() -> SelectionScore:
        candidates = [
            ImageScore("a.png", "a.png", 10, 60, None, 0, 71),
            ImageScore("b.png", "b.png", 95, 60, None, 0, 70),
        ]
        apply_selection(candidates, build_config(".", personalize=True, top=1), {})
        chosen = next(r for r in candidates if r.selected)
        assert isinstance(chosen, SelectionScore)
        return chosen

    assert learn() == 19 and select().file == "a.png"
    last = review.scores[-1]
    review = run_review(
        photos, "private_list", "exclude", photo_id=last.photo_id, revision=review.revision
    )
    assert learn() == learn() == 20
    selected = select()
    assert selected.file == "b.png" and selected.score == 70
    assert 0 < selected.preference_adjustment <= 5
    stored = next(home.rglob("preferences.json")).read_text("utf-8")
    assert not any(
        raw in stored for raw in ("private_list", "secret_", "private_album", "photo_id")
    )
    for action, expected in [
        ("show", "b.png"),
        ("pause", "a.png"),
        ("resume", "b.png"),
        ("clear", "a.png"),
    ]:
        assert main(["--check", "preferences", "--action", action]) == 0
        assert json.loads(capsys.readouterr().out)["code"] == 0
        assert main(["preferences", "--action", action]) == 0
        summary = json.loads(capsys.readouterr().out)["summary"]["preferences"]
        assert summary["samples"] == (0 if action == "clear" else 20)
        assert select().file == expected
