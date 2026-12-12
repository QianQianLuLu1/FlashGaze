"""评分编排单一真源（A2/A3 治理）：目录评分的「扫描 → 评分」编排收敛。

收敛此前散落在 MCP ``score_images`` / CLI ``_cmd_score`` / WebUI ``run_scoring``
三入口的近乎逐字编排段（方案 §1.4 A2/A3）：

- ``prepare``：resolve workspace + ``iter_images(exclude_dirs=exclusion_dirs(...))``
  （C-01：扫描排除导出副本目录与 EXIF 备份目录）；
- ``score_prepared``：``make_scorer`` + ``score_paths`` + 评分段计时 +
  ``phase1_stats`` 副本；
- ``summary_extras``：``vlm_sampling`` 回显（键集合冻结 CR-6）。

职责边界（spec §6.4 / design §2.5）：
- **纯编排、零业务拒绝**——不校验目录存在性（空 images 合法值，由调用方
  决定 NO_IMAGES / CONFIG_ERROR 等错误语义）、不校验 VLM key、不校验 top
  边界；空图/缺 key 的拒绝文案与错误码逐字留在三入口薄壳；
- **零异常映射/零 print/零 sys.exit**——评分异常（含
  ``BrisqueIntegrityError``、构造期 ValueError）向上抛出**不包装**，
  「异常 → 码」分支按错误语义留入口层（CLI 的构造期/评分期二分映射、
  MCP 的六字段收敛、WebUI 的元组文案均保留在各自入口）；
- **不在 spawn worker 导入链上**——本模块仅被入口层（mcp_server / cli /
  webui）导入，worker 按 ``module+qualname`` 重导入的 ``hybrid_scorer``
  不触及本模块（§3.13 导入预算红线）；
- ``build_config`` 装配链零触碰（CR-9：ScoringOptions → to_config_kwargs
  三条硬约束不经过本模块）。

依赖方向：core 内下层（cleanup.exclusion_dirs / factory.make_scorer /
utils.image_io / models / core.vlm_client 的纯函数）。
"""

from __future__ import annotations

import time
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from flashgaze.core.cleanup import exclusion_dirs
from flashgaze.core.factory import make_scorer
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


def prepare(directory: str, config: Config) -> PreparedBatch:
    """扫描目录产出 PreparedBatch（resolve + iter_images + C-01 排除）。

    不校验目录存在性（不存在时 ``iter_images`` 返回空迭代器，空 images
    是合法值）；不拒绝空图集（调用方决定错误语义）。

    Args:
        directory: 待扫描目录（config.directory 同源）。
        config: 装配后的 Config。

    Returns:
        PreparedBatch（workspace 已 resolve；images 为绝对路径字符串列表）。
    """
    ws = Path(directory).resolve()
    images = list(iter_images(str(ws), exclude_dirs=exclusion_dirs(config, ws)))
    return PreparedBatch(workspace=ws, images=images, config=config)


def score_prepared(
    batch: PreparedBatch,
    *,
    progress_callback: ProgressCallback | None = None,
) -> tuple[list[ImageScore], int, dict[str, int]]:
    """对已扫描批次执行评分，返回 (scored, elapsed_ms, phase1_stats)。

    评分异常向上抛出**不包装**（含 BrisqueIntegrityError 供应链信号与
    构造期 ValueError——「异常 → 码」语义留入口层）；elapsed_ms 为
    **评分段口径**（make_scooter 构造起至 score_paths 返回，与三入口
    现状计时起点一致）；phase1_stats 返回副本（调用方持有不影响 scorer
    内部状态，scorer 用后即弃）。

    Args:
        batch: ``prepare`` 的产物。
        progress_callback: 透传给 ``score_paths`` 的进度回调（可 None）。

    Returns:
        (scored, elapsed_ms, phase1_stats) 三元组。
    """
    start = time.time()
    scorer = make_scorer(batch.config)
    scored = scorer.score_paths(batch.images, progress_callback=progress_callback)
    elapsed_ms = int((time.time() - start) * 1000)
    return scored, elapsed_ms, dict(scorer.phase1_stats)


def summary_extras(config: Config) -> dict[str, Any] | None:
    """VLM 采样参数回显（summary.vlm_sampling 小节，键集合冻结 CR-6）。

    Returns:
        ``{"vlm_sampling": {...}}``（VLM 启用时）或 ``None``（未启用时
        extra 不并入，报告结构与既有契约一致）。
    """
    sampling = sampling_params_for_config(config)
    return {"vlm_sampling": sampling} if sampling is not None else None
