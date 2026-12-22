"""core/pipeline.py 编排单一真源单测。

mock ``make_scorer``（pipeline 命名空间注入）隔离真实评分引擎；
异常透传契约（不包装）、frozen 契约、空图合法值契约逐项钉住。
任务模式复用真实评分器，用请求桩与去重桩验证恢复前后的整批语义。
"""

from __future__ import annotations

import dataclasses
import shutil
import sys
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from flashgaze.core import deduplicator, pipeline
from flashgaze.core.factory import make_scorer
from flashgaze.core.pipeline import (
    PreparedBatch,
    prepare,
    score_prepared,
    summary_extras,
)
from flashgaze.core.vlm_client import BREAKER_MIN_SAMPLE, VLM_CIRCUIT_OPEN, VLMClient
from flashgaze.plugins.base import PluginScore, ScoringPlugin
from flashgaze.utils.config import build_config
from tests.factories import make_config_direct, make_score


@pytest.fixture()
def config(tmp_path: Path) -> Any:
    """纯 CV 配置（可复现）。"""
    return build_config(str(tmp_path), no_vlm=True)


class _FakeScorer:
    """评分桩：返回固定 scored 与 phase1_stats，可选抛异常。"""

    def __init__(self, scored: list[Any] | None = None, exc: Exception | None = None) -> None:
        self.phase1_stats: dict[str, int] = {"timed_out": 1}
        self._scored = scored if scored is not None else []
        self._exc = exc

    def score_paths(self, images: list[str], progress_callback: Any = None) -> list[Any]:
        if self._exc is not None:
            raise self._exc
        if progress_callback is not None:
            progress_callback(len(images), len(images))
        return self._scored


# ── 正常场景 ───────────────────────────────────────────


def test_prepare_three_fields(canonical_tmp: Path, config: Any, fixtures_dir: Path) -> None:
    """prepare 三字段：workspace 已 resolve、images 为扫描绝对路径、config 透传。"""
    for name in ("sharp.jpg", "blurry.jpg"):
        shutil.copy(fixtures_dir / name, canonical_tmp / name)
    batch = prepare(str(canonical_tmp), config)
    assert batch.workspace == canonical_tmp
    assert sorted(Path(p).name for p in batch.images) == ["blurry.jpg", "sharp.jpg"]
    assert batch.config is config


def test_prepare_excludes_export_and_backup_dirs(
    tmp_path: Path, config: Any, fixtures_dir: Path
) -> None:
    """C-01：./精选 与 .flashgaze_backup 内的图不进 images。"""
    shutil.copy(fixtures_dir / "sharp.jpg", tmp_path / "keep.jpg")
    export_dir = tmp_path / "精选"
    export_dir.mkdir()
    shutil.copy(fixtures_dir / "sharp.jpg", export_dir / "copy.jpg")
    backup_dir = tmp_path / ".flashgaze_backup"
    backup_dir.mkdir()
    shutil.copy(fixtures_dir / "sharp.jpg", backup_dir / "bak.jpg")
    batch = prepare(str(tmp_path), config)
    assert [Path(p).name for p in batch.images] == ["keep.jpg"]


def test_score_prepared_returns_triple(
    tmp_path: Path, config: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    """score_prepared 三元组：scored/elapsed_ms/phase1_stats 副本。"""
    scored = [make_score(file="a.jpg", path="/ws/a.jpg", score=90.0)]
    monkeypatch.setattr(
        "flashgaze.core.pipeline.make_scorer", lambda cfg: _FakeScorer(scored=scored)
    )
    batch = PreparedBatch(workspace=tmp_path, images=["/ws/a.jpg"], config=config)
    result, elapsed_ms, stats = score_prepared(batch)
    assert result == scored
    assert elapsed_ms >= 0
    assert stats == {"timed_out": 1}


def test_score_preured_stats_is_copy(
    tmp_path: Path, config: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    """phase1_stats 返回副本：调用方改写不影响（scorer 用后即弃的持有语义）。"""
    fake = _FakeScorer(scored=[])
    monkeypatch.setattr("flashgaze.core.pipeline.make_scorer", lambda cfg: fake)
    batch = PreparedBatch(workspace=tmp_path, images=[], config=config)
    _, _, stats = score_prepared(batch)
    stats["timed_out"] = 99
    assert fake.phase1_stats == {"timed_out": 1}


def test_score_prepared_progress_callback_passthrough(
    tmp_path: Path, config: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    """progress_callback 透传给 score_paths（WebUI 桥接凭证）。"""
    seen: list[tuple[int, int]] = []
    monkeypatch.setattr("flashgaze.core.pipeline.make_scorer", lambda cfg: _FakeScorer(scored=[]))
    batch = PreparedBatch(workspace=tmp_path, images=["/ws/a.jpg"], config=config)
    score_prepared(batch, progress_callback=lambda d, t: seen.append((d, t)))
    assert seen == [(1, 1)]


def test_summary_extras_with_vlm_enabled() -> None:
    """VLM 启用时返回 {"vlm_sampling": {...}}（键集合冻结）。"""
    config = build_config(".", no_vlm=False, api_key="k")
    extras = summary_extras(config)
    assert extras is not None
    assert set(extras) == {"vlm_sampling"}


def test_summary_extras_without_vlm(config: Any) -> None:
    """VLM 未启用时返回 None（extra 不并入报告，契约一致）。"""
    assert summary_extras(config) is None


# ── 边界场景 ───────────────────────────────────────────


def test_prepare_empty_dir_is_legal(config: Any, tmp_path: Path) -> None:
    """空目录：images==[] 不抛错（业务拒绝留调用方）。"""
    batch = prepare(str(tmp_path), config)
    assert batch.images == []


def test_prepare_nonexistent_dir_no_error(config: Any) -> None:
    """目录不存在：不校验存在性（iter_images 空迭代器语义）。"""
    batch = prepare("/nonexistent/path/zzz", config)
    assert batch.images == []


# ── 失败/降级场景 ──────────────────────────────────────


def test_score_preured_exception_propagates_unwrapped(
    tmp_path: Path, config: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    """评分异常透传不包装：类型与消息逐字保留（「异常→码」留入口层）。"""
    boom = RuntimeError("评分过程异常: boom")
    monkeypatch.setattr("flashgaze.core.pipeline.make_scorer", lambda cfg: _FakeScorer(exc=boom))
    batch = PreparedBatch(workspace=tmp_path, images=["/ws/a.jpg"], config=config)
    with pytest.raises(RuntimeError, match="评分过程异常: boom"):
        score_prepared(batch)


def test_score_preured_integrity_error_propagates(
    tmp_path: Path, config: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    """供应链信号（BrisqueIntegrityError）透传：入口层专属映射的前置条件。"""
    from flashgaze.core.cv_engine import BrisqueIntegrityError

    err = BrisqueIntegrityError("模型哈希不符")
    monkeypatch.setattr("flashgaze.core.pipeline.make_scorer", lambda cfg: _FakeScorer(exc=err))
    batch = PreparedBatch(workspace=tmp_path, images=[], config=config)
    with pytest.raises(BrisqueIntegrityError, match="模型哈希不符"):
        score_prepared(batch)


def test_prepared_batch_frozen(tmp_path: Path, config: Any) -> None:
    """frozen 契约：字段不可赋值（防调用方中途改写口径）。"""
    batch = PreparedBatch(workspace=tmp_path, images=[], config=config)
    with pytest.raises(dataclasses.FrozenInstanceError):
        batch.images = ["x"]  # type: ignore[misc]


def test_score_prepared_reuses_scorer(sharp_img: str, monkeypatch: pytest.MonkeyPatch) -> None:
    config = make_config_direct(workers=1)
    scorer = make_scorer(config)
    batch = PreparedBatch(Path(sharp_img).parent, config, [sharp_img])
    monkeypatch.setattr(pipeline, "make_scorer", lambda cfg: pytest.fail("重复装配"))
    seen: list[int] = []
    scores, _, stats = score_prepared(
        batch, scorer=scorer, progress_callback=lambda done, total: seen.append(done)
    )
    assert seen == [1]
    assert [s.path for s in scores] == [sharp_img]
    assert stats == scorer.phase1_stats and stats is not scorer.phase1_stats


@pytest.mark.parametrize("threshold", [None, 0.0])
def test_task_finalizes_like_full_batch(
    tmp_path: Path,
    gray_img: str,
    corrupted_img: str,
    monkeypatch: pytest.MonkeyPatch,
    threshold: float | None,
) -> None:
    """跨断点重复图占用 top 名额，插件按扫描顺序执行，阈值优先且坏图始终排除。"""
    for name in ("a.jpg", "b.jpg", "c.jpg"):
        shutil.copy(gray_img, tmp_path / name)
    shutil.copy(corrupted_img, tmp_path / "bad.jpg")
    config = make_config_direct(
        directory=str(tmp_path),
        workers=1,
        top=2,
        threshold=threshold,
        enable_plugins=True,
        dedup=True,
        dedup_threshold=3,
    )
    batch = prepare(config.directory, config)
    evaluated: list[str] = []
    encoded: list[str] = []
    distances: list[int] = []

    class Bonus(ScoringPlugin):
        def evaluate(self, img_path: str) -> PluginScore | None:
            evaluated.append(img_path)
            if Path(img_path).name == "c.jpg":
                return PluginScore("bonus", 10, 1)
            return None

    class FakePHash:
        def encode_image(self, path: str) -> str:
            encoded.append(path)
            return Path(path).name

        def find_duplicates(
            self, encoding_map: dict[str, str], max_distance_threshold: int
        ) -> dict[str, list[str]]:
            distances.append(max_distance_threshold)
            paths = {name: path for path, name in encoding_map.items()}
            return {paths["a.jpg"]: [paths["c.jpg"]]}

    monkeypatch.setattr("flashgaze.plugins.discover_plugins", lambda directory: [Bonus()])
    monkeypatch.setitem(sys.modules, "imagededup.methods", SimpleNamespace(PHash=FakePHash))
    monkeypatch.setattr(deduplicator, "_IMAGEDEDUP_AVAILABLE", True)
    monkeypatch.setattr(deduplicator, "PHash", FakePHash)
    expected, _, _ = score_prepared(batch)
    assert evaluated == batch.images
    evaluated.clear()
    encoded.clear()
    distances.clear()

    task_config = dataclasses.replace(config, workers=4)
    task = pipeline.TaskScorer(task_config)
    assert not task.uses_vlm
    scored = []
    for index, path in enumerate(batch.images):
        if index == 2:
            task = pipeline.TaskScorer(task_config)
        result, elapsed, stats, outcome = task.score(path)
        assert not result.selected and not result.deduped
        assert elapsed >= 0 and not any(stats.values())
        assert outcome is None
        scored.append(result)
    assert not evaluated and not encoded
    task.finalize(scored)
    assert scored == expected
    assert evaluated == batch.images
    assert sorted(encoded) == sorted(s.path for s in scored if not s.error)
    assert distances == [config.dedup_threshold]
    assert [s.file for s in scored if s.deduped] == ["a.jpg"]
    assert [s.file for s in scored if s.selected] == (
        ["c.jpg"] if threshold is None else ["c.jpg", "b.jpg"]
    )


def test_task_replays_only_vlm_samples(
    sharp_img: str, corrupted_img: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """恢复成功、失败及无请求的记录，临界点前后不重复请求。"""
    config = make_config_direct(
        no_vlm=False,
        api_key="k",
        api_base="http://127.0.0.1",
        vlm_provider="openai",
        vlm_seed=42,
        vlm_temperature=0.25,
        vlm_breaker_threshold=2,
    )
    calls: list[dict[str, Any]] = []

    def post(client: VLMClient, payload: dict[str, Any]) -> dict[str, Any] | None:
        calls.append(payload)
        if len(calls) == 2:
            return {"choices": [{"message": {"content": '{"adjustment": 2}'}}]}
        return None

    def fail_encode(path: str) -> str:
        raise ValueError("预检失败")

    monkeypatch.setattr(VLMClient, "_post_with_retry", post)
    task = pipeline.TaskScorer(config)
    outcomes = [task.score(path)[3] for path in (sharp_img, sharp_img, sharp_img, corrupted_img)]
    with monkeypatch.context() as context:
        context.setattr("flashgaze.core.vlm_client.encode_image_b64", fail_encode)
        failed, _, _, sample = task.score(sharp_img)
        assert failed.vlm_error == "预检失败"
        outcomes.append(sample)
    assert outcomes == [False, True, False, None, None]
    assert len(calls) == 3
    assert summary_extras(config) == {
        "vlm_sampling": {"provider": "openai", "seed": 42, "temperature": 0.25}
    }
    assert all((call["seed"], call["temperature"]) == (42, 0.25) for call in calls)

    resumed = pipeline.TaskScorer(config)
    for outcome in outcomes:
        resumed.replay(outcome)
    before = resumed.uses_vlm
    assert resumed.score(sharp_img)[3] is False
    assert before and not resumed.uses_vlm
    result, _, _, skipped = resumed.score(sharp_img)
    assert skipped is None and result.vlm_error == VLM_CIRCUIT_OPEN
    assert len(calls) == 4


def test_task_replays_failure_rate_boundary() -> None:
    config = make_config_direct(
        no_vlm=False,
        api_key="k",
        api_base="http://127.0.0.1",
        vlm_breaker_threshold=BREAKER_MIN_SAMPLE + 1,
    )
    resumed = pipeline.TaskScorer(config)
    for _ in range(BREAKER_MIN_SAMPLE - 1):
        resumed.replay(False)
    before = resumed.uses_vlm
    resumed.replay(False)
    assert before and not resumed.uses_vlm
