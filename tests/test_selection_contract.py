"""入选算法双路径等价契约测试（P2-3.3，A1 治理的防退化守卫）。

三层断言（tasks.md §3.3）：
1. 旧双实现一致性：同输入下 ``cleanup._reselect`` 与 ``hybrid_scorer
   ._mark_selected``（经排序前置的 score_paths 语义）产出同一 selected 集合
   ——委托前的行为基线；
2. 唯一实现等价：``core.selection.mark_selected`` 与 ``_reselect`` 同输入
   同输出（委托后由本断言钉住零漂移）；
3. 端到端口径：cleanup dry-run 的 ``pending_delete`` 文件名集合 == 评分
   报告 ``selected=False`` 且非损坏的文件名集合（「评分报告入选 == 清理
   删除集合」的信任锚，与黄金快照 fingerprint 自洽互为佐证）。

覆盖分支：threshold / top / top<1 / top>len / 含 error / 含 deduped。
"""

from __future__ import annotations

import shutil
from dataclasses import replace
from pathlib import Path

import pytest

from flashgaze.core.cleanup import _reselect, run_cleanup
from flashgaze.core.factory import make_scorer
from flashgaze.core.hybrid_scorer import HybridScorer
from flashgaze.core.selection import mark_selected
from flashgaze.models.schemas import Config, ImageScore
from flashgaze.utils.config import build_config
from flashgaze.utils.image_io import iter_images
from tests.factories import make_config_direct, make_score


def _cfg(**overrides: object) -> Config:
    return make_config_direct(**overrides)


def _clean_batch() -> list[ImageScore]:
    """scorer 调用时点的真实形态批次：含 error 项、**无 deduped 标志**。

    HybridScorer._mark_selected 的调用时点上 deduped 恒为初始 False
    （mark_duplicates 在其后执行）——双实现一致性断言须用该形态；
    deduped=True 的分歧语义（_reselect 末尾强制清 vs scorer 靠后置
    mark_duplicates）由 ② 的唯一实现等价断言单独锁定。
    """
    return [
        make_score(file="a.jpg", path="/ws/a.jpg", score=90.0),
        make_score(file="b.jpg", path="/ws/b.jpg", score=70.0),
        make_score(file="c.jpg", path="/ws/c.jpg", score=70.0),  # 与 b 同分（排序键路径）
        make_score(file="bad.jpg", path="/ws/bad.jpg", score=99.0, error="解码失败"),
        make_score(file="d.jpg", path="/ws/d.jpg", score=50.0),
    ]


def _mixed_batch() -> list[ImageScore]:
    """混合批次：_clean_batch 基础上叠加 deduped 标志（清理复用路径形态）。"""
    return [
        *_clean_batch()[:4],
        make_score(file="dup.jpg", path="/ws/dup.jpg", score=95.0, deduped=True),
        _clean_batch()[4],
    ]


def _snapshot(results: list[ImageScore]) -> dict[str, bool]:
    """file → selected 映射（顺序无关——两调用方的列表顺序语义不同：
    scorer 路径对全列表含 error 项排序、_reselect 不重排原列表；
    契约核心是入选集合语义而非顺序）。"""
    return {r.file: r.selected for r in results}


def _clone(batch: list[ImageScore]) -> list[ImageScore]:
    """深拷贝批次（等价性对照须互不干扰——ImageScore 是 frozen？否，selected 可变）。"""
    return [
        make_score(
            file=r.file,
            path=r.path,
            score=r.score,
            selected=r.selected,
            error=r.error,
            deduped=r.deduped,
        )
        for r in batch
    ]


def _scorer_mark(batch: list[ImageScore], config: Config) -> list[ImageScore]:
    """复刻 HybridScorer.score_paths 的「排序 → _mark_selected」调用链语义。

    score_paths 在 L1144 先排序（同键）再调 _mark_selected（不排序）；
    mark_duplicates 在其后执行——本处只锁 _mark_selected 及其前置排序。
    """
    results = _clone(batch)
    results.sort(key=lambda s: (-s.score, s.path))
    scorer = HybridScorer.__new__(HybridScorer)  # 仅借用方法，不触发 __init__ 装配
    scorer.config = config
    scorer._mark_selected(results)
    return results


@pytest.mark.parametrize(
    "knobs",
    [
        {"threshold": 70.0},
        {"threshold": 99.0},
        {"top": 1},
        {"top": 3},
        {"top": 0},  # <1 下界保护
        {"top": 100},  # > len(valid)
    ],
)
def test_legacy_dual_implementation_equivalence(knobs: dict[str, object]) -> None:
    """① 委托前基线：_reselect 与（排序前置的）_mark_selected 同输入同输出。

    输入取 scorer 调用时点形态（deduped 恒 False）——两条真实路径的
    消费场景在该形态下行为一致（含 deduped 标志的分歧属 A1 治理对象，
    由 ② 锁定统一后语义）。
    """
    config = _cfg(**knobs)
    via_reselect = _reselect(_clone(_clean_batch()), config)
    via_scorer = _scorer_mark(_clean_batch(), config)
    assert _snapshot(via_reselect) == _snapshot(via_scorer)


@pytest.mark.parametrize(
    "knobs",
    [
        {"threshold": 70.0},
        {"threshold": 99.0},
        {"top": 1},
        {"top": 3},
        {"top": 0},
        {"top": 100},
    ],
)
def test_mark_selected_equivalent_to_reselect(knobs: dict[str, object]) -> None:
    """② 唯一实现等价：mark_selected 与 _reselect 同输入同输出（零漂移锚）。"""
    config = _cfg(**knobs)
    via_reselect = _reselect(_clone(_mixed_batch()), config)
    via_unified = mark_selected(_clone(_mixed_batch()), config)
    assert _snapshot(via_reselect) == _snapshot(via_unified)


@pytest.mark.parametrize(
    "knobs",
    [
        {"threshold": 70.0},
        {"top": 2},
    ],
)
def test_scoring_path_end_to_end_equivalence(knobs: dict[str, object]) -> None:
    """③ 端到端：评分报告 selected 与 mark_selected 直接调用一致（scorer 路径接入凭证）。

    输入取 scorer 调用时点形态（deduped 恒 False——mark_duplicates 后置）。
    """
    config = _cfg(**knobs)
    via_scorer = _scorer_mark(_clean_batch(), config)
    via_unified = mark_selected(_clone(_clean_batch()), config)
    assert _snapshot(via_scorer) == _snapshot(via_unified)


def test_cleanup_dry_run_pending_matches_unselected(
    tmp_path: Path, fixtures_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """③ 端到端口径：cleanup dry-run 待删集合 == 评分未入选且非损坏集合。

    （fingerprint 自洽断言由黄金快照承担；本处锁文件名级口径。）
    """
    ws = tmp_path / "ws"
    ws.mkdir()
    names = ["a.jpg", "b.jpg", "c.jpg"]
    for n in names:
        shutil.copy(fixtures_dir / "sharp.jpg", ws / n)
    # a 高分入选、b/c 低分待删（cleanup 的 make_scorer 桩）
    scored = [
        make_score(file=n, path=ws / n, score=90.0 if n == "a.jpg" else 10.0, selected=n == "a.jpg")
        for n in names
    ]

    class _Scorer:
        def score_paths(self, images: list[str]) -> list[ImageScore]:
            return scored

    monkeypatch.setattr("flashgaze.core.cleanup.make_scorer", lambda cfg: _Scorer())
    config = build_config(str(ws), no_vlm=True, top=1)
    result = run_cleanup(str(ws), config, dry_run=True)

    # M-09 起 pending_delete 每条为 dict（path/resolved_path/...），按 path 取名
    pending = {Path(p["path"]).name for p in result["pending_delete"]}
    unselected_valid = {r.file for r in scored if not r.selected and not r.error}
    assert pending == unselected_valid == {"b.jpg", "c.jpg"}


@pytest.mark.parametrize(
    ("knobs", "count"),
    [({"top": 1}, 1), ({"top": 0}, 3), ({"top": 100}, 3), ({"threshold": 0.0, "top": 1}, 3)],
)
def test_scored_batch_matches_trusted_cleanup(
    photo_dir: str, knobs: dict[str, object], count: int
) -> None:
    """真实评分后复用分数。故意颠倒选中标志，清理必须重选并单列损坏图。"""
    config = _cfg(directory=photo_dir, workers=1, **knobs)
    files = list(iter_images(photo_dir))
    batch = make_scorer(config).score_paths(files)
    selected = {s.file for s in batch if s.selected}
    valid = {s.file for s in batch if not s.error}
    assert valid == {"sharp.jpg", "blurry.jpg", "dark.jpg"}
    assert selected <= valid and len(selected) == count

    prior = [replace(s, selected=not s.selected) if not s.error else s for s in reversed(batch)]
    result = run_cleanup(photo_dir, config, dry_run=True, scored=prior, trust_scored=True)
    assert result["summary"]["scored_source"] == "caller"
    assert {p["file"] for p in result["pending_delete"]} == valid - selected
    assert {p["file"] for p in result["unevaluated"]} == {"corrupted.jpg"}
    assert all(Path(p).is_file() for p in files)
