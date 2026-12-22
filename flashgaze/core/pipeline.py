"""评分编排单一真源（A2/A3 治理）：目录评分的「扫描 → 评分」编排收敛。

收敛此前散落在 MCP ``score_images`` / CLI ``_cmd_score`` / WebUI ``run_scoring``
三入口的近乎逐字编排段（方案 §1.4 A2/A3）：

- ``prepare``：resolve workspace + ``iter_images(exclude_dirs=exclusion_dirs(...))``
  （C-01：扫描排除导出副本目录与 EXIF 备份目录）；
- ``score_prepared``：``make_scorer`` + ``score_paths`` + 评分段计时 +
  ``phase1_stats`` 副本；
- ``TaskScorer``：可恢复任务逐图评分、熔断回放与全量入选；
- ``summary_extras``：``vlm_sampling`` 回显（键集合冻结 CR-6）。

职责边界（spec §6.4 / design §2.5）：
- **纯编排、零业务拒绝**——不校验目录存在性（空 images 合法值，由调用方
  决定 NO_IMAGES / CONFIG_ERROR 等错误语义）、不校验 VLM key、不校验 top
  边界；空图/缺 key 的拒绝文案与错误码逐字留在三入口薄壳；
- **零异常映射/零 print/零 sys.exit**——评分异常（含
  ``BrisqueIntegrityError``、构造期 ValueError）向上抛出**不包装**，
  「异常 → 码」分支按错误语义留入口层（CLI 的构造期/评分期二分映射、
  MCP 的六字段收敛、WebUI 的元组文案均保留在各自入口）；
- **不在 spawn worker 导入链上**——本模块由清理、任务和入口层导入，
  worker 按 ``module+qualname`` 重导入的 ``hybrid_scorer``
  不触及本模块（§3.13 导入预算红线）；
- ``build_config`` 装配链零触碰（CR-9：ScoringOptions → to_config_kwargs
  三条硬约束不经过本模块）。

依赖方向：core 内下层（factory.make_scorer /
utils.image_io / models / core.vlm_client 的纯函数）。
"""

from __future__ import annotations

import time
from collections.abc import Callable
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Any

from flashgaze.core.factory import make_scorer
from flashgaze.core.hybrid_scorer import HybridScorer
from flashgaze.core.selection import mark_selected
from flashgaze.core.vlm_client import sampling_params_for_config
from flashgaze.models.schemas import Config, ImageScore
from flashgaze.utils.image_io import iter_images

# 进度回调签名：与 HybridScorer.score_paths 的 progress_callback 同构
ProgressCallback = Callable[[int, int], None]


@dataclass(frozen=True)
class PreparedBatch:
    """一次目录评分的扫描产物（frozen：防调用方中途改写字段造成口径漂移）。

    Attributes:
        workspace: 解析后的工作目录绝对路径（exclude 排除与 ws 判定的基准）。
        config: 装配后的 Config（编排全程唯一配置来源）。
        images: 扫描产出的图片绝对路径列表（**空列表合法**——是否拒绝由
            调用方决定，本模块不做业务拒绝）。
    """

    workspace: Path
    config: Config = field(repr=False)
    images: list[str] = field(default_factory=list)


def exclusion_dirs(config: Config, ws: Path) -> set[Path]:
    """返回目录扫描时应排除的目录集合（导出副本目录 + EXIF 备份目录）。

    与 `run_cleanup` / `cleanup_workspace_images` 的排除约定保持单一真源，供
    score / export / cleanup 三入口统一调用，避免把 `./精选` 副本或 `.flashgaze_backup`
    备份图重新扫描、评分并污染统计或生成重复导出文件（C-01）。

    ws 须为已 resolve 的 workspace 路径。相对 `export_dir` 解析到 ws 自身
    （导出目录本就位于 workspace 内，不受调用时的 CWD 影响）；绝对路径则按
    原值 resolve。backup 为 ws/".flashgaze_backup"（os.walk 内隐藏目录跳过已
    覆盖，但显式传入解析后的绝对路径可让 `iter_images` 的 relative_to 比对更健壮）。
    排除基于解析后的绝对路径比较，由 `iter_images` 内部 `relative_to` 完成。
    """
    export_dir = Path(config.export_dir)
    export_dir = (
        (ws / export_dir).resolve() if not export_dir.is_absolute() else export_dir.resolve()
    )
    backup_dir = (ws / ".flashgaze_backup").resolve()
    return {export_dir, backup_dir}


def prepare(directory: str, config: Config, *, extra_exclude: Path | None = None) -> PreparedBatch:
    """扫描目录产出 PreparedBatch（resolve + iter_images + C-01 排除）。

    不校验目录存在性（不存在时 ``iter_images`` 返回空迭代器，空 images
    是合法值）；不拒绝空图集（调用方决定错误语义）。

    Args:
        directory: 待扫描目录（config.directory 同源）。
        config: 装配后的 Config。
        extra_exclude: 除原有导出与备份目录外，本次导出的实际目标目录。

    Returns:
        PreparedBatch（workspace 已 resolve；images 为绝对路径字符串列表）。
    """
    ws = Path(directory).resolve()
    excluded = exclusion_dirs(config, ws)
    if extra_exclude is not None:
        excluded.add(extra_exclude.resolve())
    images = list(iter_images(str(ws), exclude_dirs=excluded))
    return PreparedBatch(workspace=ws, images=images, config=config)


def score_prepared(
    batch: PreparedBatch,
    *,
    progress_callback: ProgressCallback | None = None,
    scorer: HybridScorer | None = None,
    scorer_factory: Callable[[Config], HybridScorer] | None = None,
) -> tuple[list[ImageScore], int, dict[str, int]]:
    """对已扫描批次执行评分，返回 (scored, elapsed_ms, phase1_stats)。

    评分异常向上抛出**不包装**（含 BrisqueIntegrityError 供应链信号与
    构造期 ValueError——「异常 → 码」语义留入口层）；elapsed_ms 为
    **评分段口径**（默认含 make_scorer 构造时间，直至 score_paths 返回）；
    phase1_stats 返回副本，复用评分器时下一次调用不会重置旧结果。

    Args:
        batch: ``prepare`` 的产物。
        progress_callback: 透传给 ``score_paths`` 的进度回调（可 None）。
        scorer: 可复用按 batch.config 装配的评分器，共享批级 VLM 客户端。
        scorer_factory: 未复用时的构造函数，允许入口区分构造与评分错误。

    Returns:
        (scored, elapsed_ms, phase1_stats) 三元组。
    """
    start = time.monotonic()
    if scorer is None:
        scorer = (scorer_factory or make_scorer)(batch.config)
    scored = scorer.score_paths(batch.images, progress_callback=progress_callback)
    elapsed_ms = int((time.monotonic() - start) * 1000)
    return scored, elapsed_ms, dict(scorer.phase1_stats)


class TaskScorer:
    """单写者按扫描顺序逐图执行，持久化和中断策略留给任务入口。"""

    def __init__(self, config: Config) -> None:
        self._config = config
        # 单图阶段只产出原始分。插件的批级生命周期及跨图去重留到全量收尾。
        single = replace(config, workers=1, dedup=False, enable_plugins=False)
        self._batch = PreparedBatch(Path(config.directory).resolve(), single)
        self._scorer = make_scorer(single)

    @property
    def uses_vlm(self) -> bool:
        """当前单元是否可能请求 VLM（CV 失败、编码失败仍可跳过）。"""
        client = self._scorer.vlm_client
        return client is not None and not client._is_breaker_open()

    def score(self, path: str) -> tuple[ImageScore, int, dict[str, int], bool | None]:
        """返回原始评分、耗时、看门狗统计和本图对熔断器贡献的样本。"""
        client = self._scorer.vlm_client
        # 单图串行且 score_paths 返回时已收回 VLM 线程，前后计数差只属于本图。
        # 预检失败也可能带 vlm_error，只有客户端实际计入的结果才可回放。
        total = client._breaker_total if client else 0
        failures = client._breaker_failures if client else 0
        batch = replace(self._batch, images=[path])
        (result,), elapsed, stats = score_prepared(batch, scorer=self._scorer)
        result.selected = result.deduped = False
        outcome = None
        if client is not None and client._breaker_total > total:
            outcome = client._breaker_failures == failures
        return result, elapsed, stats, outcome

    def replay(self, outcome: bool | None) -> None:
        """按已提交顺序恢复连续失败及失败率计数，不重发请求。"""
        client = self._scorer.vlm_client
        if client is not None and outcome is not None:
            client._record_vlm_outcome(outcome)

    def finalize(self, scored: list[ImageScore]) -> None:
        """对扫描原序的全量原始分执行 score_paths 的批级后处理。"""
        if self._config.enable_plugins:
            self._scorer._run_plugins(scored)
        scored.sort(key=lambda s: (-s.score, s.path))
        mark_selected(scored, self._config)
        if self._config.dedup:
            self._scorer.deduplicator.mark_duplicates(scored, encodings=None)


def summary_extras(config: Config) -> dict[str, Any] | None:
    """VLM 采样参数回显（summary.vlm_sampling 小节，键集合冻结 CR-6）。

    Returns:
        ``{"vlm_sampling": {...}}``（VLM 启用时）或 ``None``（未启用时
        extra 不并入，报告结构与既有契约一致）。
    """
    sampling = sampling_params_for_config(config)
    return {"vlm_sampling": sampling} if sampling is not None else None
