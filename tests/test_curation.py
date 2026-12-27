"""组选、分类与使用场景的公开评分行为。"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest
from PIL import Image

from flashgaze.cli.entry import main
from flashgaze.core.smart_selection import Frame, apply_selection
from flashgaze.models.schemas import ImageScore, SelectionScore
from flashgaze.utils.config import build_config


def test_balance_only_prefers_underrepresented_dates_within_five_points() -> None:
    cfg = build_config(".", balance="date", top=3, threshold=80)
    assert cfg.smart_select and cfg.no_vlm
    scores: list[ImageScore] = [
        ImageScore(f"{i}.png", f"{i}.png", 80, 80, None, 0, value)
        for i, value in enumerate((98, 95, 94, 90, 87, 79))
    ]
    days = ("01", "01", "01", "02", "03", "04")
    frames = {
        s.path: Frame(i, bytes([35 * i]) * 432, 1.0, None, None, f"2025-06-{days[i]}")
        for i, s in enumerate(scores)
    }
    apply_selection(scores, cfg, frames)
    assert [s.score for s in scores if s.selected] == [98, 95, 90]
    assert isinstance(scores[3], SelectionScore) and "日期" in scores[3].selection_reason


@pytest.mark.parametrize("metadata", [False, True])
def test_large_near_tied_album_ranks_each_photo_only_once(
    metadata: bool, monkeypatch: pytest.MonkeyPatch
) -> None:
    from flashgaze.core import selection
    from flashgaze.core.presets import rank_key

    calls = 0

    def rank(photo: SelectionScore) -> float:
        nonlocal calls
        calls += 1
        return rank_key(photo)

    rows = [
        SelectionScore(
            f"{i:04}.png",
            f"{i:04}.png",
            90,
            80,
            None,
            0,
            98 - (i % 3),
            photo_id=i + 1,
            capture_date=f"2026-04-{1 + i % 3:02}" if metadata else "",
        )
        for i in range(600)
    ]
    monkeypatch.setattr(selection, "rank_key", rank)
    selection.mark_selected(list(reversed(rows)), build_config(".", top=60, balance="date"))
    chosen = [r for r in rows if r.selected]
    expected = rows[:60] if metadata else rows[:180:3]
    assert chosen == expected
    assert calls <= len(rows)


def test_balance_combines_dates_scenes_and_people_without_crossing_quality_floor() -> None:
    from flashgaze.core.selection import mark_selected

    rows = [
        SelectionScore(
            f"{i}.png",
            f"{i}.png",
            80,
            80,
            None,
            0,
            quality,
            photo_id=i + 1,
            capture_date=day,
            people=people,
            tags=tags,
        )
        for i, (quality, day, people, tags) in enumerate(
            [
                (99, "2026-06-01", ["人物 1"], ["人像"]),
                (97, "2026-06-01", ["人物 1"], ["人像"]),
                (95, "2026-06-01", ["人物 1", "人物 2"], ["人像", "建筑"]),
                (94, "2026-06-02", ["人物 1"], ["人像"]),
                (91, "2026-06-03", ["人物 3"], ["风景"]),
            ]
        )
    ]
    mark_selected(list(rows), build_config(".", balance="people,date,scene", top=3))
    assert [r.score for r in rows if r.selected] == [99, 95, 94]
    assert "场景" in rows[2].selection_reason and "人物" in rows[2].selection_reason
    assert "日期" in rows[3].selection_reason


def test_cli_balance_reads_camera_day_and_ignores_file_time(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    for index, colour in enumerate(("red", "green", "blue")):
        exif = Image.Exif()
        if index:
            exif[36867] = f"2025:06:0{index} 00:02:00"
            exif[36881] = "+08:00"
        Image.new("RGB", (80, 100), colour).save(tmp_path / f"{index}.png", exif=exif)
    args = ["score", str(tmp_path), "--balance", "date", "--workers", "1", "--json"]
    assert main(args) == 0
    result = json.loads(capsys.readouterr().out)
    assert {r["file"]: r["capture_date"] for r in result["images"]} == {
        "0.png": "",
        "1.png": "2025-06-01",
        "2.png": "2025-06-02",
    }
    assert result["summary"]["selection"]["dates"] == {"2025-06-01": 1, "2025-06-02": 1}
    assert main([*args, "--balance", "unknown"]) != 0


def test_offline_classification_falls_back_without_models(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    from flashgaze.core.vlm_client import VLMClient

    monkeypatch.setattr(Path, "home", classmethod(lambda cls: tmp_path))
    monkeypatch.setenv("FLASHGAZE_API_KEY", "unused")
    monkeypatch.setattr(VLMClient, "judge", lambda *a, **k: pytest.fail("unexpected network"))
    Image.new("RGB", (65, 99), "gray").save(tmp_path / "photo.png")
    assert main([str(tmp_path), "--classify", "--workers", "1", "--json"]) == 0
    result = json.loads(capsys.readouterr().out)
    row = result["images"][0]
    assert row["selected"] and row["tags"] == ["其他"] and not row["vlm_applied"]
    assert "分类" in row["analysis_warning"]
    assert result["summary"]["selection"]["tags"] == {"其他": 1}


def test_online_classification_reuses_the_scoring_request(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    from flashgaze.core.vlm_client import VLMClient

    sent = []

    def send(self: VLMClient, payload: dict[str, Any]) -> dict[str, Any]:
        sent.append(payload["messages"][0]["content"][0]["text"])
        text = json.dumps(
            {"adjustment": 1, "reason": "逆光", "tags": ["人像", "建筑", "人像", "bad"]}
        )
        return {"choices": [{"message": {"content": text}}]}

    monkeypatch.setattr(VLMClient, "_post_with_retry", send)
    Image.new("RGB", (80, 100), "green").save(tmp_path / "day.png")
    args = [
        str(tmp_path),
        "--balance",
        "scene",
        "--enable-vlm",
        "--api-key",
        "local-test",
        "--workers",
        "1",
        "--json",
        "--task",
        "labels",
    ]
    assert main(args) == 0
    result = json.loads(capsys.readouterr().out)
    assert len(sent) == 1 and "tags" in sent[0]
    assert result["state"] == "completed"
    assert main([str(tmp_path), "--task-result", "labels"]) == 0
    row = json.loads(capsys.readouterr().out)["images"][0]
    assert row["tags"] == ["人像", "建筑"] and row["tag_source"] == "vlm"
    assert len(sent) == 1


def test_defect_hints_are_optional_and_do_not_reduce_scores(tmp_path: Path) -> None:
    from PIL import ImageDraw

    from flashgaze.core.factory import make_scorer

    image = Image.new("RGB", (720, 480), "#101010")
    draw = ImageDraw.Draw(image)
    draw.polygon([(0, 0), (720, 0), (720, 210), (0, 290)], fill="white")
    draw.rectangle([0, 302, 260, 445], fill="black")
    image.save(tmp_path / "tilted.png")
    files = [str(tmp_path / "tilted.png")]
    normal = make_scorer(build_config(".", smart_select=True, workers=1)).score_paths(files)[0]
    checked = make_scorer(build_config(".", detect_defects=True, workers=1)).score_paths(files)[0]
    assert isinstance(checked, SelectionScore)
    assert checked.score == normal.score and checked.selected
    assert {"疑似地平线倾斜", "高光溢出", "暗部细节丢失"} <= set(checked.defects)
    assert isinstance(normal, SelectionScore) and not normal.defects


def test_anonymous_people_are_album_local_and_no_descriptors_are_saved(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    import numpy as np

    from flashgaze.core import portrait_engine

    class Model:
        @staticmethod
        def face_locations(*args: Any, **kwargs: Any) -> list[tuple[int, ...]]:
            return [(16, 65, 83, 8), (10, 150, 85, 87)]

        @staticmethod
        def face_landmarks(*args: Any, **kwargs: Any) -> list[dict[str, Any]]:
            return [{}, {}]

        @staticmethod
        def face_encodings(rgb: Any, *args: Any, **kwargs: Any) -> list[Any]:
            return [np.full(128, 0.1234567), np.full(128, 0.2 if rgb[0, 0, 0] > 100 else 0.3)]

    monkeypatch.setattr(portrait_engine, "face_recognition", Model)
    for name in ("red", "blue"):
        Image.new("RGB", (180, 120), name).save(tmp_path / f"{name}.png")
    opts = [str(tmp_path), "--workers", "1", "--json", "--balance", "people", "--review-id", "trip"]
    assert main(opts) == 0
    raw = capsys.readouterr().out
    report = json.loads(raw)
    a, b = [set(r["people"]) for r in report["images"]]
    assert len(a & b) == 1 and len(a | b) == 3
    assert sorted(report["summary"]["selection"]["people"].values()) == [1, 1, 2]
    assert "0.1234567" not in raw + (tmp_path / ".flashgaze_reviews/trip/review.json").read_text(
        "utf-8"
    )
    assert "vectors" not in raw
    assert main([str(tmp_path), "--workers", "1", "--json", "--smart-select"]) == 0
    assert all(not r["people"] for r in json.loads(capsys.readouterr().out)["images"])


@pytest.mark.parametrize(
    ("name", "ratio"), [("avatar", 1.0), ("phone-wallpaper", 9 / 16), ("desktop-wallpaper", 16 / 9)]
)
def test_preset_crop_keeps_full_original_when_exported(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    name: str,
    ratio: float,
) -> None:
    path = tmp_path / "photo.png"
    Image.new("RGB", (500, 300), "green").save(path)
    original = path.read_bytes()
    assert main([str(tmp_path), "--preset", name, "--export", "--workers", "1", "--json"]) == 0
    row = json.loads(capsys.readouterr().out)["images"][0]
    left, top, right, bottom = row["crop_box"]
    assert 0 <= left < right <= 1 and 0 <= top < bottom <= 1
    assert ((right - left) * 500) / ((bottom - top) * 300) == pytest.approx(ratio, abs=0.0001)
    assert row["presentation_order"] == 1 and row["preset"] == name
    assert path.read_bytes() == (tmp_path / "精选" / path.name).read_bytes() == original


def test_grid_limits_picks_and_reflows_after_manual_edit(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    from flashgaze.core.review import run_review

    for i in range(12):
        Image.new("RGB", (120, 80), (20 * i, 140, 100)).save(tmp_path / f"{i}.png")
    args = [str(tmp_path), "--preset", "grid9", "--workers", "1", "--json", "--review-id", "grid"]
    assert main(args) == 0
    result = json.loads(capsys.readouterr().out)
    layout = result["summary"]["selection"]["presentation"]
    assert len(set(layout)) == result["summary"]["selected"] == 9
    assert sorted(r["presentation_order"] for r in result["images"] if r["selected"]) == list(
        range(1, 10)
    )
    updated = run_review(tmp_path, "grid", "exclude", photo_id=layout[4], revision=1)
    current = updated.report()["summary"]["selection"]["presentation"]
    assert len(current) == 8 and layout[4] not in current
    undo = run_review(tmp_path, "grid", "undo", revision=2)
    assert undo.report()["summary"]["selection"]["presentation"] == layout


def test_mcp_curation_preview_undo_protection_and_export(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    pytest.importorskip("mcp")
    from flashgaze import mcp_server as server

    monkeypatch.setenv("FLASHGAZE_MCP_ALLOWED_ROOTS", str(tmp_path))
    monkeypatch.setattr(Path, "home", classmethod(lambda cls: tmp_path / "user"))
    for i, color in enumerate(("red", "green", "blue")):
        Image.new("RGB", (110, 100), color).save(tmp_path / f"{i}.png")
    options = {"directory": str(tmp_path), "review_id": "picks"}
    features: dict[str, Any] = {
        "balance": "date,people",
        "classify": True,
        "detect_defects": True,
        "preset": "avatar",
        "personalize": True,
        "workers": 1,
        "top": 1,
    }
    args = {**options, **features}
    checked = json.loads(server.check_invocation("score_images", args))
    assert checked["code"] == 0 and checked["details"]["effective"]["preset"] == "avatar"
    report = json.loads(server.score_images(**args))
    assert report["summary"]["selected"] == 1
    other = next(r for r in report["images"] if not r["selected"])
    change = json.loads(
        server.review_selection(**options, action="keep", photo_id=other["photo_id"], revision=1)
    )
    assert change["summary"]["review"]["can_undo"]
    cleanup = json.loads(
        server.cleanup_workspace_images(str(tmp_path), no_vlm=True, threshold=100, workers=1)
    )
    assert cleanup["details"]["protected_files"][0]["file"] == other["file"]
    assert (
        json.loads(server.check_invocation("manage_preferences", {"action": "pause"}))["code"] == 0
    )
    assert not (tmp_path / "user").exists()
    assert json.loads(server.review_selection(**options, action="learn", revision=2))["code"] == 0
    assert json.loads(server.manage_preferences("show"))["summary"]["preferences"]["samples"] == 1
    assert json.loads(server.review_selection(**options, action="undo", revision=2))["code"] == 0
    assert json.loads(server.manage_preferences("clear"))["summary"]["preferences"]["samples"] == 0
    assert (
        json.loads(server.export_selected_images(str(tmp_path), move=True, **features))["code"] == 1
    )
    assert not (tmp_path / "精选").exists()


def test_local_clip_batches_use_one_session_filter_labels_and_handle_one_failed_image(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from types import SimpleNamespace

    import numpy as np

    from flashgaze.core import classification
    from flashgaze.defaults import CONTENT_TAGS

    monkeypatch.setattr(Path, "home", classmethod(lambda cls: tmp_path))
    tokenizer, text_model, vision_model = classification.model_files()
    vision_model.parent.mkdir(parents=True)
    quantized = vision_model.with_name("vision_model_quantized.onnx")
    for file in (tokenizer, text_model, vision_model, quantized):
        file.touch()
    assert classification.model_files() == (tokenizer, text_model, quantized)
    paths = []
    seen = []

    class Tokenizer:
        @staticmethod
        def from_file(path: str) -> Tokenizer:
            paths.append(Path(path))
            return Tokenizer()

        def enable_padding(self, **kwargs: Any) -> None:
            assert kwargs["length"] == 77

        def encode_batch(self, prompts: list[str]) -> list[Any]:
            assert len(prompts) == len(CONTENT_TAGS)
            return [SimpleNamespace(ids=[5] * 77, attention_mask=[1] * 77) for _ in prompts]

    class Session:
        def __init__(self, path: str, **kwargs: Any):
            paths.append(Path(path))
            assert kwargs["providers"] == ["CPUExecutionProvider"]
            self.text = Path(path) == text_model

        def get_inputs(self) -> list[Any]:
            return [SimpleNamespace(name="input_ids"), SimpleNamespace(name="attention_mask")]

        def run(self, names: list[str], feed: dict[str, Any]) -> list[Any]:
            if self.text:
                assert names == ["text_embeds"]
                assert feed["input_ids"].shape == (len(CONTENT_TAGS), 77)
                assert feed["attention_mask"].dtype == np.int64
                return [np.eye(len(CONTENT_TAGS), 8)]
            assert names == ["image_embeds"]
            pixels = feed["pixel_values"]
            assert pixels.shape == (1, 3, 224, 224) and pixels.dtype == np.float32
            assert pixels[0, 0, 100, 100] > 1 and pixels[0, 2, 100, 100] < -1
            seen.append(names)
            if len(seen) == 1:
                raise ValueError("this photo failed")
            if len(seen) == 2:
                return [np.array([[0, 0, 0.99, 1, 0, 0, 0, 0]])]
            return [np.array([[0, 0, 0, 0, 0, 0, 0, 1]])]

    modules = {
        "onnxruntime": SimpleNamespace(SessionOptions=SimpleNamespace, InferenceSession=Session),
        "tokenizers": SimpleNamespace(Tokenizer=Tokenizer),
    }
    monkeypatch.setattr(classification, "import_optional_or_none", modules.get)
    path = tmp_path / "image.png"
    Image.new("RGB", (40, 90), "red").save(path)
    rows = [SelectionScore(path.name, str(path), 80, 90, None, 0, 83) for _ in range(5)]
    rows[0].face_count = 1
    rows[3].tags, rows[3].tag_source = ["风景"], "vlm"
    rows[4].error = "broken"
    classification.classify_batch(rows)
    assert paths == [tokenizer, text_model, quantized]
    assert len(seen) == 3
    assert rows[0].tag_source == "fallback" and rows[0].tags == ["人像"]
    assert "分类失败" in rows[0].analysis_warning
    assert rows[1].tag_source == "clip" and rows[1].tags == ["建筑", "美食"]
    assert rows[2].tag_source == "clip" and rows[2].tags == ["其他"]
    assert rows[3].tag_source == "vlm" and rows[3].tags == ["风景"]
    assert not rows[4].tags


def test_cut_off_subject_and_clutter_are_only_reported_as_hints() -> None:
    import numpy as np

    from flashgaze.core.photo_quality import inspect_photo

    color = np.random.default_rng(42).integers(0, 256, (300, 360, 3), dtype=np.uint8)
    bounds = (0.0, 0.25, 0.6, 0.75)
    subject, hints = inspect_photo(color, bounds, True)
    assert subject == bounds and {"疑似主体截断", "背景可能杂乱"} <= set(hints)
    assert inspect_photo(color, bounds, False) == (bounds, ())


def test_avatar_respects_zero_face_sharpness_and_off_centre_subject() -> None:
    from flashgaze.core.presets import prepare_preset

    row = SelectionScore(
        "a.jpg", "a.jpg", 95, 65, None, 0, 80, face_count=1, face_sharpness=0, preset="avatar"
    )
    prepare_preset(row, 2.0, (0.72, 0.3, 0.96, 0.6), b"")
    assert row.crop_box == [0.5, 0.0, 1.0, 1.0]
    assert row.preset_fit == pytest.approx(0.35 * 0.5 + 0.4)
    prepare_preset(row, 2.0, (0.1, 0.3, 0.96, 0.6), b"")
    assert "截断" in row.crop_warning


def test_face_locations_are_clipped_to_image_before_grouping(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from types import SimpleNamespace

    import numpy as np

    from flashgaze.core import portrait_engine

    model = SimpleNamespace(
        face_locations=lambda *a, **k: [(-9, 105, 53, -4), (30, 20, 29, 21)],
        face_landmarks=lambda *a, **k: [{}],
        face_encodings=lambda *a, **k: [np.zeros(128)],
    )
    monkeypatch.setattr(portrait_engine, "face_recognition", model)
    image = np.zeros((100, 100, 3), dtype=np.uint8)
    hints = portrait_engine.analyze_portrait(image, group_people=True)
    assert hints.face_count == 1 and hints.bounds == (0.0, 0.0, 1.0, 0.53)
    assert len(hints.vectors) == 1
