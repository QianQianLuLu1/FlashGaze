"""对眼睛和嘴部检测只替换可选库的检测输出，实际运行本地分组、排名与报告。"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
from PIL import Image

from flashgaze.core import portrait_engine
from flashgaze.core.exporter import Exporter
from flashgaze.core.factory import make_scorer
from flashgaze.utils.config import build_config

Face = dict[str, list[tuple[int, int]]]


def _face(gap: int, *, smile: bool = False) -> Face:
    eye = [(0, 5), (5, 5), (15, 5), (20, 5), (15, 5 + gap), (5, 5 + gap)]
    top = [(0, 20)] * 12
    bottom = [(0, 20)] * 12
    y = 16 if smile else 20
    top[0], top[6] = (0, y), (30, y)
    top[9], bottom[9] = (15, 20), (15, 26)
    return {"left_eye": eye, "right_eye": eye, "top_lip": top, "bottom_lip": bottom}


def _run(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    faces: list[list[Face]] | None,
    *,
    threshold: float | None = None,
) -> dict[str, Any]:
    class Model:
        @staticmethod
        def face_locations(*args: Any, **kwargs: Any) -> list[tuple[int, ...]]:
            assert faces is not None
            return [(10, 100, 100, 10)] * len(faces[0])

        @staticmethod
        def face_landmarks(*args: Any, **kwargs: Any) -> list[Face]:
            assert faces is not None
            return faces.pop(0)

    monkeypatch.setattr(portrait_engine, "face_recognition", Model if faces is not None else None)
    count = len(faces) if faces else 1
    paths = []
    for name in ("a", "b")[:count]:
        path = tmp_path / f"{name}.png"
        Image.new("RGB", (180, 120), (120, 120, 120)).save(path)
        paths.append(str(path))
    config = build_config(str(tmp_path), smart_select=True, top=1, workers=1, threshold=threshold)
    return Exporter.build_report(make_scorer(config).score_paths(paths))


def test_open_group_replaces_closed_but_smile_not_required(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    result = _run(tmp_path, monkeypatch, [[_face(1, smile=True), _face(7)], [_face(7), _face(7)]])
    a, b = result["images"]
    assert a["eye_state"] == "suspected_closed" and a["closed_faces"] == 1
    assert "嘴角上扬" in a["expression"] and "张嘴" in a["expression"]
    assert b["face_count"] == 2 and b["eye_state"] == "open"
    assert b["selected"] and a["deduped"] and "睁眼" in b["selection_reason"]
    assert a["score"] == b["score"] and a["group_id"] == b["photo_id"]
    assert result["summary"]["selection"]["suspected_closed"] == 1


@pytest.mark.parametrize(
    ("face", "state"),
    [
        (_face(1), "suspected_closed"),
        (_face(4), "unknown"),
        (_face(8), "open"),
        ({}, "unknown"),
        ({"left_eye": _face(1)["left_eye"], "right_eye": _face(8)["right_eye"]}, "unknown"),
    ],
)
def test_single_uncertain_and_closed_are_not_removed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, face: Face, state: str
) -> None:
    photo = _run(tmp_path, monkeypatch, [[face]])["images"][0]
    assert photo["selected"] and photo["eye_state"] == state
    if state != "open":
        assert "复核" in photo["selection_reason"]


def test_no_model_is_explained_without_changing_score(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    report = _run(tmp_path, monkeypatch, None)
    image = report["images"][0]
    assert image["analysis_warning"] and "portrait" in image["analysis_warning"]
    assert image["selected"] and image["error"] is None
    assert image["analysis_warning"] in report["summary"]["selection"]["warnings"]


def test_closed_group_keeps_best_and_respects_minimum(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    both = [[_face(1)], [_face(1)]]
    report = _run(tmp_path, monkeypatch, both)
    assert report["images"][0]["selected"]
    assert "复核" in report["images"][0]["selection_reason"]
    filtered = _run(tmp_path, monkeypatch, [[_face(1)], [_face(9)]], threshold=95)
    assert filtered["summary"]["selected"] == 0


def test_weak_hog_pattern_does_not_override_eye_hint(monkeypatch: pytest.MonkeyPatch) -> None:
    from types import SimpleNamespace

    import numpy as np

    def rect(x: int) -> Any:
        return SimpleNamespace(
            top=lambda: 5, right=lambda: x + 88, bottom=lambda: 93, left=lambda: x
        )

    def detect(*args: object) -> tuple[list[Any], list[float], list[int]]:
        return [rect(5), rect(105)], [1.15, 0.04], [0, 3]

    def landmarks(
        rgb: Any, face_locations: list[tuple[int, int, int, int]], model: str
    ) -> list[Face]:
        return [_face(7 if loc[3] == 5 else 1) for loc in face_locations]

    model = SimpleNamespace(
        api=SimpleNamespace(face_detector=SimpleNamespace(run=detect)),
        face_locations=lambda *args, **kwargs: [(5, 93, 93, 5), (5, 193, 93, 105)],
        face_landmarks=landmarks,
    )
    monkeypatch.setattr(portrait_engine, "face_recognition", model)
    photo = portrait_engine.analyze_portrait(np.zeros((120, 210, 3), np.uint8))
    assert photo.face_count == 1 and photo.state == "open" and photo.closed == 0


@pytest.mark.parametrize(
    ("faces", "face_quality", "picture_quality", "score", "winner"),
    [
        (2, 80.0, 80.0, 78.0, 2),
        (1, 88.0, 88.0, 79.0, 1),
        (2, 10.0, 90.0, 78.0, 1),
        (2, 80.0, 40.0, 76.0, 1),
        (2, 80.0, 80.0, 69.0, 1),
        (2, 80.0, 80.0, 74.0, 1),
    ],
)
def test_open_alternative_must_be_comparable_and_meet_minimum(
    faces: int, face_quality: float, picture_quality: float, score: float, winner: int
) -> None:
    from flashgaze.core.smart_selection import Frame, apply_selection
    from flashgaze.models.schemas import PortraitHints
    from tests.factories import make_scores

    rows = make_scores(2)
    rows[1].score = score
    rows[1].sharpness = picture_quality
    signals = [
        PortraitHints(2, 80.0, "suspected_closed", 1),
        PortraitHints(faces, face_quality, "open"),
    ]
    frames = {
        row.path: Frame(123, bytes(432), 1.0, None, hint)
        for row, hint in zip(rows, signals, strict=True)
    }
    apply_selection(rows, build_config(".", smart_select=True, threshold=75, top=1), frames)
    assert [
        row["photo_id"] for row in Exporter.build_report(rows)["images"] if row["selected"]
    ] == [winner]
