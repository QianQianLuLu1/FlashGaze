"""FlashGaze MCP 服务。使用 python -m flashgaze.mcp_server 启动 stdio 服务。

提供目录、单图和上传路径列表评分、入选图片导出、工作空间清理、
按清单恢复及只读预检。调用契约见资源 flashgaze://contract。
"""

from __future__ import annotations

import inspect
import json
import os
from collections.abc import Callable, Mapping
from dataclasses import asdict, replace
from functools import wraps
from pathlib import Path
from typing import Any, ParamSpec, TypeVar

from mcp.server.fastmcp import FastMCP

from flashgaze.cli.contract import build_contract
from flashgaze.core.cleanup import (
    CleanupError,
    _resolve_scored,
    _validate_trusted_scores,
    classify_and_delete,
    is_within_directory,
    restore_from_manifest,
)
from flashgaze.core.exporter import Exporter
from flashgaze.core.factory import make_scorer
from flashgaze.core.pipeline import PreparedBatch, prepare, score_prepared, summary_extras
from flashgaze.core.preflight import advice, check_environment, failure
from flashgaze.core.response import response
from flashgaze.core.review import check_new_review, create_review, review_response
from flashgaze.defaults import (
    DEFAULT_EXPORT_DIR,
    DELETE_MANIFEST_PREFIX,
    ENV_API_KEY,
    ENV_MCP_ALLOWED_ROOTS,
    SUPPORTED_EXTENSIONS,
)
from flashgaze.models.options import ENTRY_MCP, ScoringOptions, knobs_for
from flashgaze.models.schemas import Config, ExitCode, ImageScore
from flashgaze.utils.config import build_config
from flashgaze.utils.logging import get_logger
from flashgaze.utils.paths import is_within, is_within_any, protected_output, resolve_within

mcp = FastMCP("flashgaze")

# 注意：下方 MCP 工具的形参名、顺序、默认值与类型注解属于对外契约——
# FastMCP 通过 inspect.signature 反射生成 JSON Schema 暴露给 Agent，
# 改动会让已接入的调用方失效，须同步 CHANGELOG。
# 工具签名保持扁平显式参数，内部统一转成 ScoringOptions 再装配 Config。


# ── 公共辅助 ──────────────────────────────────────────


_Params = ParamSpec("_Params")


def _batch_tool(fn: Callable[_Params, str]) -> Callable[_Params, str]:
    """保留批量工具的 bool = False 签名，同时区分省略与显式 False。"""
    signature = inspect.signature(fn)

    @wraps(fn)
    def invoke(*args: _Params.args, **kwargs: _Params.kwargs) -> str:
        # Python 直调也允许位置传参。先绑定再补 None，交给 ScoringOptions 继承配置。
        bound = signature.bind(*args, **kwargs)
        bound.arguments.setdefault("no_downscale", None)
        return fn(*bound.args, **bound.kwargs)

    mcp.add_tool(invoke)
    tool = mcp._tool_manager.get_tool(fn.__name__)
    assert tool is not None
    model = tool.fn_metadata.arg_model

    def model_dump_one_level(self: Any) -> dict[str, Any]:
        # FastMCP 在调用 invoke 前已填充默认值。预检也走此导出路径，须保留
        # dry_run 等操作参数的默认值，以及 scored 中的 ImageScore 对象。
        values: dict[str, Any] = model.model_dump_one_level(self)
        if "no_downscale" not in self.model_fields_set:
            values.pop("no_downscale", None)
        return values

    # 每个工具只扩展自己的动态入参模型，不改变 SDK 基类、字段校验或发现 Schema。
    tool.fn_metadata.arg_model = type(
        model.__name__,
        (model,),
        {"__module__": __name__, "model_dump_one_level": model_dump_one_level},
    )
    return invoke


def _config_from(directory: str, opts: ScoringOptions) -> Config:
    """MCP 参数作为 overrides 传给 build_config。

    未显式传参的字段为 None，build_config 内部跳过 None 值，
    自然回落到 env > file > default，保证 FLASHGAZE_WORKERS
    等环境变量在 MCP 模式生效。MCP 调用方未显式传参时，
    不强制覆盖，与 CLI 行为一致。
    """
    # FIX(#14-2): 上传评分模式（score_uploaded_images）刻意以 directory="" 调用，
    # 走「按显式路径评分、不扫描目录」的契约：build_config 对空目录不报错，仅作占位。
    # 显式落日志使其可被观测，并警示：切勿在此加 `if not directory: raise`，
    # 否则会与上传模式契约冲突（脆弱点已在 score_uploaded_images 注释中说明）。
    if not directory:
        get_logger().debug("MCP: directory 为空，走上传评分契约（按显式路径评分，不扫描目录）")
    return build_config(directory=directory, **opts.to_config_kwargs())


def _full_knobs(
    *,
    top: int | None,
    threshold: float | None,
    no_vlm: bool | None,
    enable_composition: bool | None,
    enable_noise: bool | None,
    enable_color: bool | None,
    enable_portrait: bool | None,
    dedup: bool | None,
    dedup_threshold: int | None,
    workers: int | None,
    vlm_provider: str | None,
    scene: str | None,
    no_downscale: bool,
) -> ScoringOptions:
    """旧批量旋钮构造签名，保留一个发版周期。"""
    return _tool_options(locals())


def _tool_options(arguments: Mapping[str, Any]) -> ScoringOptions:
    """预检和实际工具只读取 MCP 明确对外开放的旋钮，保留显式 False 和 0。"""
    return ScoringOptions(**{k: arguments[k] for k in knobs_for(ENTRY_MCP) if k in arguments})


def _tool_config(directory: str, arguments: Mapping[str, Any]) -> Config | str:
    """把五个工具的配置错误统一映射为参数错误，保留预检自己的脱敏策略。"""
    try:
        return _config_from(directory, _tool_options(arguments))
    except Exception as exc:  # noqa: BLE001 — 工具边界，配置失败仍返回六字段 JSON
        return _error(int(ExitCode.PARAM_ERROR), f"配置装配失败: {exc}")


_Result = TypeVar("_Result")


def _score_call(evaluate: Callable[[], _Result]) -> _Result | str:
    """评分器、插件或预评分校验失败均须对 MCP 调用方返回图片错误。"""
    try:
        return evaluate()
    except Exception as exc:  # noqa: BLE001 — 工具边界，含模型完整性异常
        return _error(int(ExitCode.IMAGE_ERROR), f"评分过程异常: {exc}")


def _error(
    code: int,
    message: str,
    summary: dict[str, Any] | None = None,
    details: dict[str, Any] | None = None,
    status: str = "error",
) -> str:
    """生成标准错误 JSON（六字段统一 Schema，缺失字段用 null/空容器占位）。

    `summary` / `details` 可选填充：清理护栏拦截（M-11）这类「部分结果仍需可读」
    的场景要带上完整统计与被拦文件清单，否则 Agent 无从排查。`status` 可显式
    传 `"blocked"`（非 0 码 + 语义化状态，区别于通用 `error`）；导出部分失败
    （M-13）传 `"partial"`——结果已部分落盘，但成功数与预期不符。
    """
    return _render_failure(
        response(status=status, code=code, message=message, summary=summary, details=details)
    )


def _render_failure(report: dict[str, Any]) -> str:
    """预检与实际调用复用同一份失败诊断及单行错误格式。"""
    return json.dumps(report, ensure_ascii=False)


def _success(
    summary: dict[str, Any],
    images: list[dict[str, Any]] | None = None,
    details: dict[str, Any] | None = None,
) -> str:
    """生成标准成功 JSON（六字段统一 Schema）。

    - summary: 必有，统计字段
    - images: 评分类工具返回数组；导出/清理返回 None
    - details: 工具特有字段（dest_dir/deleted_files 等），无则为 None
    """
    return Exporter.dump_report_text(response(summary=summary, images=images, details=details))


def _validate_vlm(config: Config) -> str | None:
    """检查 VLM 模式的前置条件。返回错误 JSON 或 None。"""
    if not config.no_vlm and not config.api_key:
        return _error(
            int(ExitCode.CONFIG_ERROR),
            f"未配置 {ENV_API_KEY} 环境变量",
            details=advice("missing_api_key"),
        )
    return None


# 别名：路径边界校验的唯一实现已迁至 core/cleanup.is_within_directory，
# 保留此名供既有单测（test_mcp_server.TestIsWithinDirectory）引用，避免逻辑分叉。
_is_within_directory = is_within_directory


def _filter_image_files(paths: list[str]) -> tuple[list[str], list[str]]:
    """从路径列表中筛出有效图片文件。返回 (有效图片, 被跳过的路径)。"""
    valid = []
    skipped = []
    for p in paths:
        pp = Path(p)
        if not pp.is_file():
            skipped.append(f"{p} (文件不存在)")
            continue
        if pp.suffix.lower() not in SUPPORTED_EXTENSIONS:
            skipped.append(f"{p} (不支持的格式)")
            continue
        valid.append(str(pp.resolve()))
    return valid, skipped


def _allowed_scan_roots() -> list[Path]:
    """H-12：读取允许扫描根（逗号分隔），未配置时回退为进程启动目录。

    目录评分、导出、上传与单图评分以及恢复清单共用此边界。
    清理工作空间可单独指定，预检会提示恢复范围。
    """
    raw = os.environ.get(ENV_MCP_ALLOWED_ROOTS, "")
    roots: list[Path] = []
    for part in raw.split(","):
        part = part.strip()
        if not part:
            continue
        root = Path(part).resolve()
        if root not in roots:
            roots.append(root)
    # 未配置时的兜底边界：把服务器启动目录当作默认 workspace（fail-closed）
    return roots or [Path.cwd()]


def _directory_source(directory: str) -> Path | dict[str, Any]:
    """先校验允许根，再检查目录存在性。扫描与导出都使用校验后的绝对路径。"""
    try:
        source = Path(directory).resolve()
        if is_within_any(source, _allowed_scan_roots()):
            if not source.is_dir():
                return failure(ExitCode.NO_IMAGES, "目录不存在", "no_images")
            return source
    except (OSError, RuntimeError, ValueError):
        # 无法解析时拒绝调用，响应中不回显路径、根列表或异常文本。
        return failure(ExitCode.PARAM_ERROR, f"无法校验源目录，请检查 {ENV_MCP_ALLOWED_ROOTS}")
    return failure(ExitCode.PARAM_ERROR, f"请提供 {ENV_MCP_ALLOWED_ROOTS} 允许根内的源目录")


def _reject_outside_roots(paths: list[str], roots: list[Path]) -> tuple[list[str], list[str]]:
    """H-12：路径包含性过滤。返回 (允许根内的原始路径, 被拒描述列表)。

    复用 utils.paths.is_within_any（resolve + relative_to，防 ../ 与符号链接
    逃逸，命中即短路）；拒绝发生在任何文件系统访问之前，越界路径不会被
    stat、解码或送 VLM。
    """
    accepted: list[str] = []
    skipped: list[str] = []
    for p in paths:
        if is_within_any(Path(p), roots):
            accepted.append(p)
        else:
            skipped.append(f"{p} (位于允许扫描根之外)")
            get_logger().warning("MCP: 拒绝允许扫描根之外的路径: %s", p)
    return accepted, skipped


def _single_input_error(image_path: str) -> tuple[ExitCode, str] | None:
    # H-12：边界校验先于存在性检查。
    p = Path(image_path)
    roots = _allowed_scan_roots()
    if not is_within_any(p, roots):
        get_logger().warning("MCP: 拒绝允许扫描根之外的路径: %s", image_path)
        return (
            ExitCode.PARAM_ERROR,
            (
                f"image_path {image_path} 位于允许扫描根之外，已拒绝。"
                f"当前允许扫描根: {', '.join(str(r) for r in roots)}"
                f"（可用环境变量 {ENV_MCP_ALLOWED_ROOTS} 配置）"
            ),
        )
    if not p.is_file():
        return ExitCode.NO_IMAGES, f"文件不存在: {image_path}"
    if p.suffix.lower() not in SUPPORTED_EXTENSIONS:
        return ExitCode.NO_IMAGES, f"不支持的图片格式: {p.suffix}"
    return None


def _upload_inputs(image_paths: list[str]) -> tuple[list[str], list[str], list[str]]:
    # H-12：先做允许根包含性过滤，再走格式过滤；越界路径在 stat 前即被拒。
    roots = _allowed_scan_roots()
    in_roots, rejected = _reject_outside_roots(image_paths, roots)
    valid, skipped = _filter_image_files(in_roots)
    return valid, rejected + skipped, [str(r) for r in roots] if rejected else []


def _export_destination(directory: str, dest_dir: str) -> Path:
    """M2：相对目录以工作区为基准，解析后禁止越界。"""
    if not dest_dir or not dest_dir.strip():
        raise ValueError("dest_dir 不能为空")
    ws = Path(directory).resolve()
    dest = resolve_within(dest_dir, ws)
    if protected_output(dest, directory=True):
        raise ValueError("dest_dir 不能位于复选或任务记录中")
    if not is_within(dest, ws):
        raise ValueError(f"dest_dir {dest} 位于工作目录 {ws} 之外（路径穿越风险，已拒绝）")
    return dest


def _prepare_export(directory: str, config: Config, dest: Path, move: bool) -> PreparedBatch:
    # 既要排除配置指定的副本目录和 EXIF 备份，也要排除本次操作的自定义目标目录。
    return prepare(directory, replace(config, export=True, move=move), extra_exclude=dest)


def _build_report(
    scored: list[ImageScore],
    elapsed_ms: int,
    extra: dict[str, Any] | None = None,
    details: dict[str, Any] | None = None,
    phase1_stats: dict[str, int] | None = None,
) -> str:
    """统一构造 JSON 报告字符串，复用 Exporter.build_report 静态方法并补齐六字段。

    phase1_stats：HybridScorer.phase1_stats；未传入或全零时报告中不出现
    phase1_timeout 小节（与既有响应契约一致）。
    """
    report = Exporter.build_report(scored, elapsed_ms=elapsed_ms, phase1_stats=phase1_stats)
    if extra:
        report["summary"].update(extra)
    return Exporter.dump_report_text(
        response(summary=report["summary"], images=report["images"], details=details, batch=True)
    )


def _score_batch(
    batch: PreparedBatch, details: dict[str, Any] | None = None, *, review_id: str | None = None
) -> str:
    """目录与上传评分共用评分、空结果检查和采样参数回显。"""
    if review_id is not None:
        try:
            check_new_review(batch.workspace, review_id)
        except (OSError, RuntimeError, ValueError) as exc:
            return _error(int(ExitCode.PARAM_ERROR), str(exc))
    result = _score_call(lambda: score_prepared(batch))
    if isinstance(result, str):
        return result
    scored, elapsed_ms, stats = result
    if not scored:
        return _error(int(ExitCode.NO_IMAGES), "评分结果为空")
    extras = summary_extras(batch.config) or {}
    if review_id is not None:
        try:
            review = create_review(batch.workspace, review_id, scored, batch.config)
        except (OSError, RuntimeError, ValueError) as exc:
            return _error(int(ExitCode.EXPORT_ERROR), str(exc))
        scored = list(review.scores)
        extras["review"] = review.metadata
    return _build_report(scored, elapsed_ms, extras, details, stats)


# ── MCP 工具：目录评分模式 ────────────────────────────


@_batch_tool
def score_images(
    directory: str,
    top: int | None = None,
    threshold: float | None = None,
    no_vlm: bool | None = None,
    enable_composition: bool | None = None,
    enable_noise: bool | None = None,
    enable_color: bool | None = None,
    enable_portrait: bool | None = None,
    dedup: bool | None = None,
    dedup_threshold: int | None = None,
    workers: int | None = None,
    vlm_provider: str | None = None,
    scene: str | None = None,
    no_downscale: bool = False,
    smart_select: bool | None = None,
    fill_top: bool | None = None,
    review_id: str | None = None,
    balance: str | None = None,
    classify: bool | None = None,
    detect_defects: bool | None = None,
    group_people: bool | None = None,
    personalize: bool | None = None,
    preset: str | None = None,
) -> str:
    """对目录下的图片进行批量评分（递归子目录），返回 JSON 格式的评分报告。

    Args:
        review_id: 可选，使用新的 ID 将复选名单保存在照片目录下，供 review_selection 调用
        directory: 图片所在目录，须位于 FLASHGAZE_MCP_ALLOWED_ROOTS 允许根内，默认根为服务器工作目录
        top: 选取前 N 张高分图（默认 30）
        threshold: 普通模式设置后忽略 top。smart_select 和 fill_top 将其用作最低分，top 仍为上限
        no_vlm: 禁用 VLM。智能选片和去重补足默认本地运行，普通模式沿用已有配置
        enable_composition: 是否启用构图评分（实验性，默认 False）
        enable_noise: 是否启用 BRISQUE 噪点评分（需 cv-enhanced 扩展，默认 False）
        enable_color: 是否启用色彩丰富度评分（默认 False）
        enable_portrait: 是否启用人像专项评分（需 face_recognition，默认 False）
        smart_select: 本地连拍择优、可选人像提示及去重后补足，threshold 为下限
        fill_top: 启用轻量去重，按排名补满 top，threshold 为下限
        balance: 质量接近时均衡日期、场景、人物，逗号分隔 date,scene,people
        classify: 可选本地 CLIP 内容标签，显式 no_vlm=False 时复用在线评分请求
        detect_defects: 提示疑似倾斜、截断、杂乱、曝光细节损失，不扣分
        group_people: 当前相册内匿名人物分组，仅在内存中处理特征
        personalize: 应用已确认的本机审美偏好，不自动学习
        preset: grid9 / avatar / phone-wallpaper / desktop-wallpaper，只复制完整原图
        dedup: 是否启用 PHash 图片去重（需 imagededup，默认 False）
        dedup_threshold: PHash 汉明距离阈值（默认 8，越小越严格）
        workers: CV 进程和 VLM 线程的并发数（默认 4）
        vlm_provider: VLM 提供商（qwen / openai / anthropic / ollama，默认 qwen；默认使用内置直连客户端，无需 LiteLLM）
        scene: 场景模式（auto / portrait / landscape / still_life，默认 auto 由 VLM 自行判断）
        no_downscale: 省略时继承配置。True 跳过 CV 的 2048 像素长边预缩放，其他尺寸限制仍然生效。

    Returns:
        JSON 字符串，包含 summary 和 images 数组。
    """
    if top is not None and top < 1:
        return _error(int(ExitCode.PARAM_ERROR), "top 必须 >= 1，禁止传 0（会清空整个工作空间）")

    source = _directory_source(directory)
    if not isinstance(source, Path):
        return _render_failure(source)
    directory = str(source)

    # 先构建 config 以解析导出副本目录（C-01），扫描阶段排除导出目录与 EXIF
    # 备份目录，避免把 ./精选 副本或 .flashgaze_backup 备份图重新评分、污染统计
    # （与 cleanup_workspace_images / run_cleanup 行为对齐）。
    # FIX(#3-6): 配置装配单独包 try——build_config 在此之前可能因非法数值
    # （如配置来源的 inf）等异常失败，裸抛会击穿六字段错误 JSON 契约。
    config = _tool_config(directory, locals())
    if isinstance(config, str):
        return config
    # A2/A3 治理：扫描编排委托 core.pipeline.prepare（C-01 排除语义单一真源）
    batch = prepare(directory, config)
    images = batch.images
    if not images:
        return _error(int(ExitCode.NO_IMAGES), "目录中无支持格式的图片")

    if err := _validate_vlm(config):
        return err

    return _score_batch(batch, review_id=review_id)


@mcp.tool()
def score_single_image(
    image_path: str,
    no_vlm: bool | None = None,
    enable_composition: bool | None = None,
    enable_noise: bool | None = None,
    enable_color: bool | None = None,
    enable_portrait: bool | None = None,
    dedup_threshold: int | None = None,
    vlm_provider: str | None = None,
    scene: str | None = None,
    no_downscale: bool | None = None,
) -> str:
    """对单张图片进行评分，返回该图的详细评分数据。

    仅允许读取「允许扫描根」内的图片（环境变量 FLASHGAZE_MCP_ALLOWED_ROOTS
    配置，逗号分隔多个根；未配置时默认仅限服务器启动目录），越界路径拒绝（code 1）。

    Args:
        image_path: 图片文件的绝对路径（必须位于允许扫描根内）
        no_vlm: 是否禁用 VLM 仅用 CV 评分（默认 False）
        enable_composition: 是否启用构图评分（实验性，默认 False）
        enable_noise: 是否启用 BRISQUE 噪点评分（需 cv-enhanced 扩展，默认 False）
        enable_color: 是否启用色彩丰富度评分（默认 False）
        enable_portrait: 是否启用人像专项评分（需 face_recognition，默认 False）
        dedup_threshold: PHash 汉明距离阈值（默认 8，单图模式仅用于配置一致性）
        vlm_provider: VLM 提供商（qwen / openai / anthropic / ollama，默认 qwen；默认使用内置直连客户端，无需 LiteLLM）
        scene: 场景模式（auto / portrait / landscape / still_life，默认 auto 由 VLM 自行判断）
        no_downscale: 省略或 None 时继承配置。True 跳过 CV 的 2048 像素长边预缩放，其他尺寸限制仍然生效。

    Returns:
        JSON 字符串，包含该图的 sharpness/exposure/score 等字段。
    """
    if invalid := _single_input_error(image_path):
        return _error(*invalid)

    # 单图模式无 top / threshold / workers / dedup，对应旋钮留空即可
    config = _tool_config(str(Path(image_path).parent), locals())
    if isinstance(config, str):
        return config

    if err := _validate_vlm(config):
        return err

    result = _score_call(lambda: make_scorer(config).score_one(image_path))
    if isinstance(result, str):
        return result

    # 单图模式：返回 images:[result] 单元素数组，summary.selected 恒为 0
    # （单图不判断入选，selected 字段无意义，调用方应依据 score 自行决策）
    return _success(
        summary={
            "total": 1,
            "selected": 0,
            "avg_score": result.score,
        },
        images=[asdict(result)],
    )


@_batch_tool
def export_selected_images(
    directory: str,
    top: int | None = None,
    threshold: float | None = None,
    no_vlm: bool | None = None,
    enable_composition: bool | None = None,
    enable_noise: bool | None = None,
    enable_color: bool | None = None,
    enable_portrait: bool | None = None,
    dedup: bool | None = None,
    dedup_threshold: int | None = None,
    dest_dir: str = DEFAULT_EXPORT_DIR,
    move: bool = False,
    workers: int | None = None,
    vlm_provider: str | None = None,
    scene: str | None = None,
    no_downscale: bool = False,
    scored: list[ImageScore] | None = None,
    trust_scored: bool = False,
    smart_select: bool | None = None,
    fill_top: bool | None = None,
    balance: str | None = None,
    classify: bool | None = None,
    detect_defects: bool | None = None,
    group_people: bool | None = None,
    personalize: bool | None = None,
    preset: str | None = None,
) -> str:
    """评分后自动将高分图复制或移动到目标目录（同名文件自动追加序号后缀）。

    Args:
        directory: 源图片目录，须位于 FLASHGAZE_MCP_ALLOWED_ROOTS 允许根内，默认根为服务器工作目录
        top: 选取前 N 张（默认 30）
        threshold: 普通模式设置后忽略 top。smart_select 和 fill_top 将其用作最低分，top 仍为上限
        no_vlm: 禁用 VLM。智能选片和去重补足默认本地运行，普通模式沿用已有配置
        enable_composition: 是否启用构图评分（实验性，默认 False）
        enable_noise: 是否启用 BRISQUE 噪点评分（需 cv-enhanced 扩展，默认 False）
        enable_color: 是否启用色彩丰富度评分（默认 False）
        enable_portrait: 是否启用人像专项评分（需 face_recognition，默认 False）
        smart_select: 本地连拍择优、可选人像提示及去重后补足，threshold 为下限
        fill_top: 启用轻量去重，按排名补满 top，threshold 为下限
        balance: 质量接近时均衡日期、场景、人物，逗号分隔 date,scene,people
        classify: 可选本地 CLIP 内容标签，显式 no_vlm=False 时复用在线评分请求
        detect_defects: 提示疑似倾斜、截断、杂乱、曝光细节损失，不扣分
        group_people: 当前相册内匿名人物分组，仅在内存中处理特征
        personalize: 应用已确认的本机审美偏好，不自动学习
        preset: grid9 / avatar / phone-wallpaper / desktop-wallpaper，只复制完整原图
        dedup: 是否启用 PHash 图片去重（需 imagededup，默认 False）
        dedup_threshold: PHash 汉明距离阈值（默认 8，越小越严格）
        dest_dir: 目标目录路径（默认 ./精选；相对路径以 directory 为基准解析，与 CLI --export-dir 一致）
        move: True 移动文件，False 复制文件（默认 False）
        scored: 可传入 score_images 返回的 images，默认仅复用损坏标记，分数重算。
        trust_scored: 显式信任预评分时复用有限且位于 [0,100] 的分数，补评新增图片，
            按当前 top/threshold 重选。来源见 summary.scored_source。
        workers: CV 进程和 VLM 线程的并发数
        vlm_provider: VLM 提供商（qwen / openai / anthropic / ollama，默认 qwen；默认使用内置直连客户端，无需 LiteLLM）
        scene: 场景模式（auto / portrait / landscape / still_life，默认 auto 由 VLM 自行判断）
        no_downscale: 省略时继承配置。True 跳过 CV 的 2048 像素长边预缩放，其他尺寸限制仍然生效。

    Returns:
        JSON 字符串，包含评分摘要和导出数量。零失败时 status="success"、
        code=0、summary.export_failed=0；存在未导出的入选图时 status="partial"、
        code=5（与 CLI 退出码 5 同义），summary 含 export_failed 计数，
        details.failures 给出逐项 {file, path, error} 明细。
    """
    source = _directory_source(directory)
    if not isinstance(source, Path):
        return _render_failure(source)
    directory = str(source)

    try:
        dest = _export_destination(directory, dest_dir)
    except ValueError as e:
        return _error(int(ExitCode.PARAM_ERROR), str(e))

    # export / move 属导出域，不进 ScoringOptions，仍由 replace 叠加
    base_config = _tool_config(directory, locals())
    if isinstance(base_config, str):
        return base_config
    if move and base_config.preset:
        return _error(int(ExitCode.PARAM_ERROR), "用途预设只支持复制完整原图")
    batch = _prepare_export(directory, base_config, dest, move)
    config = batch.config
    images = batch.images
    if not images:
        return _error(int(ExitCode.NO_IMAGES), "目录中无支持格式的图片")

    if err := _validate_vlm(config):
        return err

    source_info: dict[str, str] = {}
    if scored is None:
        result = _score_call(lambda: score_prepared(batch))
        if isinstance(result, str):
            return result
        scored, _, _ = result
    else:
        resolved = _score_call(
            lambda: _resolve_scored(images, scored, config, trust_scored=trust_scored)
        )
        if isinstance(resolved, str):
            return resolved
        scored, origin = resolved
        source_info["scored_source"] = origin

    if not scored:
        return _error(int(ExitCode.NO_IMAGES), "评分结果为空")

    try:
        exporter = Exporter(config)
        exported_count = exporter.export_images(scored, str(dest))
    except OSError as e:
        return _error(int(ExitCode.EXPORT_ERROR), f"导出失败: {e}")
    except Exception as e:  # noqa: BLE001 — 非 OSError 异常同样收敛为六字段错误响应（MED-2）：
        # 与其余 4 个工具的统一响应契约对齐，绝不向 MCP 框架裸抛非六字段结构。
        return _error(int(ExitCode.EXPORT_ERROR), f"导出过程异常: {e}")

    selected = [s for s in scored if s.selected]
    # H-9/M-13：返回值只给成功数——「声称入选 30 张、实际导出 12 张」此前仍以
    # status="success" / code=0 收场，Agent 不会重试也不会告警，用户拿到一份
    # 不完整的精选集却毫不知情。存在失败项时报非 0（code=5，与 CLI 退出码同义）
    # + status="partial"（复用 _error 既有 status 形参，与 M-11 "blocked" 同机制），
    # 六字段 Schema 与 summary/details 完整保留。
    if exporter.last_failures:
        return _error(
            int(ExitCode.EXPORT_ERROR),
            f"导出部分失败：{len(exporter.last_failures)}/{exporter.last_expected} "
            "张未导出（详见 details.failures）",
            summary={
                "total": len(scored),
                "selected": len(selected),
                "exported": exported_count,
                "export_failed": len(exporter.last_failures),
                **source_info,
            },
            details={
                "dest_dir": str(dest),
                "mode": "move" if move else "copy",
                "failures": exporter.last_failures,
            },
            status="partial",
        )
    return _success(
        summary={
            "total": len(scored),
            "selected": len(selected),
            "exported": exported_count,
            # 零失败也显式给 0（不是缺失）：Agent 可对两个 status 统一读取同一键
            "export_failed": 0,
            **source_info,
        },
        details={
            "dest_dir": str(dest),
            "mode": "move" if move else "copy",
        },
    )


# ── MCP 工具：上传评分模式 ────────────────────────────


@_batch_tool
def score_uploaded_images(
    image_paths: list[str],
    top: int | None = None,
    threshold: float | None = None,
    no_vlm: bool | None = None,
    enable_composition: bool | None = None,
    enable_noise: bool | None = None,
    enable_color: bool | None = None,
    enable_portrait: bool | None = None,
    dedup: bool | None = None,
    dedup_threshold: int | None = None,
    workers: int | None = None,
    vlm_provider: str | None = None,
    scene: str | None = None,
    no_downscale: bool = False,
    smart_select: bool | None = None,
    fill_top: bool | None = None,
    balance: str | None = None,
    classify: bool | None = None,
    detect_defects: bool | None = None,
    group_people: bool | None = None,
    personalize: bool | None = None,
    preset: str | None = None,
) -> str:
    """对上传的图片路径列表进行评分，返回 JSON 评分报告。

    适用于 AI Agent 收到用户上传的图片后，直接传入路径列表进行评分。
    不依赖目录结构，按给定的图片路径逐一评分。
    仅允许读取「允许扫描根」内的图片（环境变量 FLASHGAZE_MCP_ALLOWED_ROOTS
    配置，逗号分隔多个根；未配置时默认仅限服务器启动目录），越界路径列入 skipped。

    Args:
        image_paths: 图片文件路径列表（绝对路径，必须位于允许扫描根内）
        top: 选取前 N 张高分图（默认 30）
        threshold: 普通模式设置后忽略 top。smart_select 和 fill_top 将其用作最低分，top 仍为上限
        no_vlm: 禁用 VLM。智能选片和去重补足默认本地运行，普通模式沿用已有配置
        enable_composition: 是否启用构图评分（实验性，默认 False）
        enable_noise: 是否启用 BRISQUE 噪点评分（需 cv-enhanced 扩展，默认 False）
        enable_color: 是否启用色彩丰富度评分（默认 False）
        enable_portrait: 是否启用人像专项评分（需 face_recognition，默认 False）
        smart_select: 本地连拍择优、可选人像提示及去重后补足，threshold 为下限
        fill_top: 启用轻量去重，按排名补满 top，threshold 为下限
        balance: 质量接近时均衡日期、场景、人物，逗号分隔 date,scene,people
        classify: 可选本地 CLIP 内容标签，显式 no_vlm=False 时复用在线评分请求
        detect_defects: 提示疑似倾斜、截断、杂乱、曝光细节损失，不扣分
        group_people: 当前相册内匿名人物分组，仅在内存中处理特征
        personalize: 应用已确认的本机审美偏好，不自动学习
        preset: grid9 / avatar / phone-wallpaper / desktop-wallpaper，只复制完整原图
        dedup: 是否启用 PHash 图片去重（需 imagededup，默认 False）
        dedup_threshold: PHash 汉明距离阈值（默认 8，越小越严格）
        workers: CV 进程和 VLM 线程的并发数（默认 4）
        vlm_provider: VLM 提供商（qwen / openai / anthropic / ollama，默认 qwen；默认使用内置直连客户端，无需 LiteLLM）
        scene: 场景模式（auto / portrait / landscape / still_life，默认 auto 由 VLM 自行判断）
        no_downscale: 省略时继承配置。True 跳过 CV 的 2048 像素长边预缩放，其他尺寸限制仍然生效。

    Returns:
        JSON 字符串，包含 summary 和 images 数组。
        details.skipped 列出允许扫描根之外的路径、不存在的路径或不支持的格式。
        路径全部无效时仍返回该列表，code=3。
    """
    if not image_paths:
        return _error(int(ExitCode.PARAM_ERROR), "image_paths 为空，请提供至少一个图片路径")

    valid_images, skipped, rejected_roots = _upload_inputs(image_paths)

    if not valid_images:
        message = f"无有效图片文件。跳过: {'; '.join(skipped)}"
        if rejected_roots:
            message += (
                f"。允许扫描根: {', '.join(rejected_roots)}"
                f"（可用环境变量 {ENV_MCP_ALLOWED_ROOTS} 配置）"
            )
        return _error(int(ExitCode.NO_IMAGES), message, details={"skipped": skipped})

    # 上传模式按显式路径评分（见下方 score_paths），不依赖任何目录扫描，
    # 故 directory 留空。绝不能填首图父目录：那会让人误以为它决定评分范围，
    # 一旦将来有人据此改成 iter_images(config.directory)，就会漏掉其它目录的
    # 上传图、并误吞该目录下不属于本次上传的图。留空能让这种误用立刻暴露。
    config = _tool_config("", locals())
    if isinstance(config, str):
        return config

    if err := _validate_vlm(config):
        return err

    # 上传列表不扫描目录，workspace 仅为占位。
    batch = PreparedBatch(workspace=Path(""), config=config, images=valid_images)
    return _score_batch(batch, {"skipped": skipped})


# ── MCP 工具：工作空间清理模式 ────────────────────────


@_batch_tool
def cleanup_workspace_images(
    workspace: str,
    top: int | None = None,
    threshold: float | None = None,
    no_vlm: bool | None = None,
    enable_composition: bool | None = None,
    enable_noise: bool | None = None,
    enable_color: bool | None = None,
    enable_portrait: bool | None = None,
    dedup: bool | None = None,
    dedup_threshold: int | None = None,
    dry_run: bool = True,
    workers: int | None = None,
    vlm_provider: str | None = None,
    scene: str | None = None,
    no_downscale: bool = False,
    scored: list[ImageScore] | None = None,
    trust_scored: bool = False,
    force: bool = False,
    confirm_fingerprint: str | None = None,
    recycle: bool = True,
    smart_select: bool | None = None,
    fill_top: bool | None = None,
) -> str:
    """预览或移除工作空间内未入选的可评分图片。

    递归扫描工作空间，默认仅预览。核对清单后设 dry_run=False 执行，
    默认移入同卷回收站。损坏图保留在原处。启用去重时，重复图即使达到
    分数阈值或进入前 N 名，也可能成为清理候选，不会自动补足入选数量。
    执行前逐项检查路径边界、符号链接和文件类型。

    Args:
        workspace: 待清理的工作空间目录。
        top: 按分数取前 N 张入选，默认 30。
        threshold: 普通模式设置后忽略 top。smart_select 和 fill_top 将其用作最低分，top 仍为上限
        no_vlm: 禁用 VLM。智能选片和去重补足默认本地运行，普通模式沿用已有配置
        enable_composition: 是否启用构图评分（实验性，默认 False）
        enable_noise: 是否启用 BRISQUE 噪点评分（需 cv-enhanced 扩展，默认 False）
        enable_color: 是否启用色彩丰富度评分（默认 False）
        enable_portrait: 是否启用人像专项评分（需 face_recognition，默认 False）
        smart_select: 本地连拍择优、可选人像提示及去重后补足，threshold 为下限
        fill_top: 启用轻量去重，按排名补满 top，threshold 为下限
        dedup: 是否启用 PHash 图片去重（需 imagededup，默认 False）
        dedup_threshold: PHash 汉明距离阈值（默认 8，越小越严格）
        dry_run: 试运行模式，只报告将要删除哪些文件，不实际删除（默认 True）
        workers: CV 进程和 VLM 线程的并发数
        vlm_provider: VLM 提供商（qwen / openai / anthropic / ollama，默认 qwen；默认使用内置直连客户端，无需 LiteLLM）
        scene: 场景模式（auto / portrait / landscape / still_life，默认 auto 由 VLM 自行判断）
        no_downscale: 省略时继承配置。True 跳过 CV 的 2048 像素长边预缩放，其他尺寸限制仍然生效。
        scored: 预评分结果（ImageScore 列表，通常来自先前的 score_images 调用）。**默认
            不信任入参分数**：仅复用损坏标记（error 非 None 的图归入 unevaluated、不重
            解码），分数一律重算（C-09：防伪造预评分指定删除集合——伪造分数 + top=N
            即可让「除伪造高分外全部被删」）。显式传 trust_scored=True 才按路径索引
            复用入参分数、仅对磁盘新出现的图重算；此时 top/threshold 对**全部**图片
            （含复用项）统一生效：复用项的 selected 会按当前 top/threshold 重算，
            不再沿用评分报告中的旧标志，与"无 scored 时 top/threshold 生效"行为完全
            对称。为 None 时全量重算（默认）。
        trust_scored: 显式信任复用 scored 中的分数（默认 False）。传入分数须为有限值
            且落在 [0, 100]，任一违反整体拒绝执行（不静默钳制）；实际口径以
            summary.scored_source 透明标注（engine / caller / engine_with_caller_errors）。
        force: 显式确认开关（默认 False）。实际删除（dry_run=False）时，评分记录
            总数（含损坏图）达到 6 条（`CLEANUP_GUARD_MIN_SAMPLE`），且待删数占
            可评分图片数（不含损坏图）的比例超过 95% 时，护栏整批拦截、一张不删，
            全部候选进入 blocked_files 且 summary.force_required=True；确认无误后须
            **同时**传 force=True 与已核对的清单指纹 confirm_fingerprint 才会真正删除。
        confirm_fingerprint: 待删清单指纹（取自上一次 dry_run 报告的
            summary.fingerprint）。实际删除且 force=True 时必填，缺失或与当前待删清单不符
            → status="blocked"，一张不删。两步确认：先 dry_run 核对、后 force 放行。
        recycle: 默认 True，删除的图片同卷移入 workspace 内 .flashgaze_deleted/
            回收站（字节完整可恢复），并逐张落盘 .flashgaze_deleted_*.jsonl 审计
            清单（原路径/回收站路径/SHA256）。False 时直接删除，无法恢复。
            该选项本身不要求 force，比例护栏仍适用。两种模式均尝试写入审计清单。

    Returns:
        JSON 字符串，包含评分摘要和将要删除/已删除的文件列表。
        损坏图（评分 error）既不删除也不入选，归入 unevaluated_files，
        需用户手动处理。

        存在删除失败项（文件被占用 / 只读 / 跨卷）时不以成功收场：返回
        `status="partial"`、`code=5`（与 CLI `flashgaze cleanup` 的退出码同义），
        `summary.delete_failures` 给出未删除张数、`details.delete_failures` 给出
        逐项 `{path, reason}`；其余图照常处理。全部删除成功时 `status="success"`、
        `code=0`，且 `summary.delete_failures` 显式为 0。
    """
    if top is not None and top < 1:
        return _error(int(ExitCode.PARAM_ERROR), "top 必须 >= 1，禁止传 0（会清空整个工作空间）")

    ws = Path(workspace).resolve()

    if not ws.is_dir():
        return _error(int(ExitCode.NO_IMAGES), f"工作空间目录不存在: {workspace}")

    # FIX(#14-1): 与 CLI run_cleanup 对齐——先构建 config 以解析导出副本目录，
    # 并在扫描阶段排除导出副本目录与 EXIF 备份目录，避免把精选副本/备份图重新扫描、
    # 评分并纳入删除候选。此前 MCP 清理未排除这两类目录，与 CLI 安全约定不一致。
    # 排除逻辑统一走 exclusion_dirs 单一真源（相对 export_dir 解析到 ws、backup 做
    # resolve），与 score_images / export_selected_images / run_cleanup 行为一致。
    config = _tool_config(str(ws), locals())
    if isinstance(config, str):
        return config
    if config.curation:
        return _error(int(ExitCode.PARAM_ERROR), "清理不能使用高级选片设置，请关闭相应配置")

    # A2/A3 治理：扫描编排委托 core.pipeline.prepare（C-01 排除语义单一真源；
    # 后续 _resolve_scored / classify_and_delete 的清理链保持原地）
    images = prepare(str(ws), config).images
    if not images:
        return _error(int(ExitCode.NO_IMAGES), "工作空间中无支持格式的图片")

    if err := _validate_vlm(config):
        return err

    # 复用清理核心的 _resolve_scored（C-09 来源可信度分级）：scored 为 None 时全量
    # 重算；默认（trust_scored=False）仅复用损坏标记、分数一律重算；显式
    # trust_scored=True 才复用入参分数（校验 [0,100] 有限值，非法整体拒绝）。
    resolved = _score_call(
        lambda: _resolve_scored(images, scored, config, trust_scored=trust_scored)
    )
    if isinstance(resolved, str):
        return resolved
    scored, scored_source = resolved
    if not scored:
        return _error(int(ExitCode.NO_IMAGES), "评分结果为空")

    # 删除与安全校验逻辑委托给 core/cleanup（与 CLI 共用，护栏逐字保留）
    try:
        result = classify_and_delete(
            ws,
            scored,
            dry_run=dry_run,
            force=force,
            recycle=recycle,
            confirm_fingerprint=confirm_fingerprint,
        )
    except CleanupError as e:
        return _error(e.code, str(e))

    # C-09：实际口径透明标注（blocked/partial/success 分支均复制 summary，自动携带）
    result["summary"]["scored_source"] = scored_source

    deleted_files = [
        d["file"] for d in (result["deleted"] if not dry_run else result["pending_delete"])
    ]
    blocked_files = [f"{b['path']} ({b['reason']})" for b in result["blocked"]]
    details = {
        "kept_images": result["kept"],
        "deleted_files": deleted_files,
        "blocked_files": blocked_files,
        "unevaluated_files": result["unevaluated"],
        "protected_files": result.get("protected", []),
    }

    if result["summary"].get("review_error"):
        return _error(
            int(ExitCode.PARAM_ERROR),
            result["summary"]["review_error"],
            summary=result["summary"],
            details=details,
            status="blocked",
        )

    # M-11：删除护栏触发（待删比例超阈值且未显式 force）时一张未删，绝不能报
    # success——否则 Agent 会误判「已按要求清理」。返回非 0 码 + status="blocked"，
    # 与 CLI（`flashgaze cleanup` 护栏触发 → 退出码 1）的程序化约定对齐。
    # summary/details 原样保留，调用方仍可读 force_required 与完整拦截清单。
    if result["summary"].get("force_required"):
        return _error(
            int(ExitCode.PARAM_ERROR),
            "删除护栏已拦截：未删除任何文件。请核对 details.blocked_files，"
            "确认无误后先以 dry_run=True 取 summary.fingerprint 核对待删清单，"
            "再传 force=True 与 confirm_fingerprint 重新执行",
            summary=result["summary"],
            details={**details, **advice("force_required")},
            status="blocked",
        )

    # force 指纹强绑定（两步确认）：force=True 而指纹缺失/不符时同样一张未删，
    # 与 CLI（退出码 1）的 blocked 语义对齐，六字段 Schema 不变。
    if result["summary"].get("confirm_required"):
        return _error(
            int(ExitCode.PARAM_ERROR),
            "删除确认拦截：force=True 缺少已核对的清单指纹，未删除任何文件。"
            f"请先以 dry_run=True 核对待删清单，再传 force=True 与 "
            f"confirm_fingerprint={result['summary']['fingerprint']} 重新执行",
            summary=result["summary"],
            details={**details, **advice("confirm_required")},
            status="blocked",
        )

    # H-10：删除失败（文件被占用 / 只读 / 跨卷）此前一律以 status="success" / code=0
    # 收场——Agent 读到「清理已完成」并据此汇报，而低分图仍在磁盘上，唯一线索只有
    # details.blocked_files 里「路径 (删除失败: …)」的文本拼接，无任何程序化信号。
    # 现按 blocked[].kind 结构化判定（与 CLI 的 LOW-2 约定同源），复用 M-13 导出部分
    # 失败的响应形态：非 0 码 + status="partial" + summary.delete_failures 整数计数
    # + details.delete_failures 逐项明细。六字段 Schema、既有 summary/details 键与
    # blocked_files 文本格式零变化。判据保留 not dry_run 只为与 CLI 逐字同构：
    # classify_and_delete 在 dry_run 下只写 pending_list，结构上不产生该 kind。
    delete_failures = [
        {"path": b["path"], "reason": b.get("reason", "")}
        for b in result["blocked"]
        if b.get("kind") == "delete_failure"
    ]
    if not dry_run and delete_failures:
        failed_summary: dict[str, Any] = dict(result["summary"])
        failed_summary["delete_failures"] = len(delete_failures)
        failed_details: dict[str, Any] = dict(details)
        failed_details["delete_failures"] = delete_failures
        return _error(
            int(ExitCode.EXPORT_ERROR),
            f"删除部分失败：{len(delete_failures)} 张未删除（详见 details.delete_failures）",
            summary=failed_summary,
            details=failed_details,
            status="partial",
        )
    ok_summary: dict[str, Any] = dict(result["summary"])
    # 零失败也显式给 0（不是缺失）：Agent 可对 success / partial 统一读取同一键（M-13）
    ok_summary["delete_failures"] = 0
    return _success(summary=ok_summary, details=details)


def _restore_manifest_path(manifest: str) -> Path:
    """只接收允许根内的清理审计清单，在读取内容前检查边界与文件类型。"""
    path = Path(manifest)
    try:
        if (
            path.name.startswith(DELETE_MANIFEST_PREFIX)
            and path.suffix == ".jsonl"
            and is_within_any(path, _allowed_scan_roots())
            and path.absolute() == path.resolve()
            and path.is_file()
        ):
            return path.absolute()
    except (OSError, RuntimeError, ValueError) as e:
        raise CleanupError("无法校验删除审计清单路径") from e
    raise CleanupError(f"请提供 {ENV_MCP_ALLOWED_ROOTS} 允许根内的删除审计清单，禁止使用链接")


@mcp.tool()
def restore_workspace_images(manifest: str, dry_run: bool = True) -> str:
    """按 cleanup_workspace_images 的 summary.delete_manifest 从回收站恢复图片。

    默认只预览。确认后传 dry_run=False 才移动文件，不覆盖已有文件。清单须在
    FLASHGAZE_MCP_ALLOWED_ROOTS 允许根内。失败记录见 details.failed。
    """
    try:
        path = _restore_manifest_path(manifest)
        result = restore_from_manifest(path, dry_run=dry_run, trusted_workspace=path.parent)
    except CleanupError as e:
        return _error(int(ExitCode.PARAM_ERROR), str(e), details=advice("invalid_arguments"))
    except Exception:  # noqa: BLE001 — 与 CLI 一致，清单读取或恢复异常均收敛为 EXPORT_ERROR
        return _error(int(ExitCode.EXPORT_ERROR), "恢复阶段异常", details=advice("restore_failure"))
    details = {"restored": result["restored"], "failed": result["failed"]}
    if result["failed"]:
        return _error(
            int(ExitCode.EXPORT_ERROR),
            "存在未能恢复的记录，请检查 details.failed",
            summary=result["summary"],
            details={**details, **advice("restore_failure")},
            status="partial",
        )
    return _success(summary=result["summary"], details=details)


@mcp.resource("flashgaze://contract", mime_type="application/json")
def invocation_contract() -> str:
    """与 CLI --contract 相同的机器可读调用契约。具体工具入参见 tools/list。"""
    return Exporter.dump_report_text(build_contract())


def _check_scoring(tool: str, args: dict[str, Any]) -> dict[str, Any]:
    """只做实际工具在评分之前的读操作，复用其参数默认值、路径守卫与配置装配。"""
    options = _tool_options(args)
    deferred: list[str] = []
    warnings: list[str] = []
    if tool == "score_single_image":
        path = args["image_path"]
        if invalid := _single_input_error(path):
            if invalid[0] == ExitCode.NO_IMAGES:
                return failure(ExitCode.NO_IMAGES, "图片不存在或格式不支持", "no_images")
            return failure(ExitCode.PARAM_ERROR, "图片路径不在允许根内")
        config = _config_from(str(Path(path).parent), options)
        images = [path]
    elif tool == "score_uploaded_images":
        if not args["image_paths"]:
            return failure(ExitCode.PARAM_ERROR, "image_paths 不能为空")
        images, skipped, _ = _upload_inputs(args["image_paths"])
        if skipped:
            warnings.append("skipped")
        config = _config_from("", options)
    else:
        if tool in {"score_images", "cleanup_workspace_images"} and (
            options.top is not None and options.top < 1
        ):
            return failure(ExitCode.PARAM_ERROR, "top 必须 >= 1")
        if tool == "cleanup_workspace_images":
            directory = str(Path(args["workspace"]).resolve())
            if not Path(directory).is_dir():
                return failure(ExitCode.NO_IMAGES, "目录不存在", "no_images")
        else:
            source = _directory_source(args["directory"])
            if not isinstance(source, Path):
                return source
            directory = str(source)
        if tool == "score_images" and args.get("review_id") is not None:
            check_new_review(directory, args["review_id"])
            deferred.append("review_creation")
        config = _config_from(directory, options)
        if tool == "export_selected_images":
            try:
                dest = _export_destination(directory, args["dest_dir"])
            except ValueError:
                return failure(ExitCode.PARAM_ERROR, "dest_dir 须为工作空间内的非空路径")
            if dest.exists() and not dest.is_dir():
                return failure(ExitCode.EXPORT_ERROR, "dest_dir 已存在且不是目录")
            if config.preset and args["move"]:
                return failure(ExitCode.PARAM_ERROR, "用途预设只支持复制完整原图")
            batch = _prepare_export(directory, config, dest, args["move"])
            config = batch.config
            images = batch.images
        else:
            images = prepare(directory, config).images

    if tool == "cleanup_workspace_images":
        if config.curation:
            return failure(ExitCode.PARAM_ERROR, "清理不能使用高级选片设置，请关闭相应配置")
        if not args["recycle"]:
            warnings.append("no_recycle")
        elif not is_within_any(Path(args["workspace"]), _allowed_scan_roots()):
            # 既有清理允许独立指定工作空间，恢复清单须另满足允许根限制。
            warnings.append(ENV_MCP_ALLOWED_ROOTS)
        if not args["dry_run"]:
            deferred.append("fingerprint" if args["force"] else "force_required")
    report = check_environment(config, images=images, deferred=deferred, warnings=warnings)
    if report["code"] != ExitCode.SUCCESS:
        return report
    if args.get("trust_scored") and args.get("scored") is not None:
        try:
            _validate_trusted_scores(args["scored"])
        except ValueError:
            return failure(ExitCode.IMAGE_ERROR, "预评分须为 [0,100] 内的有限分数")
    if "fingerprint" in deferred and not (args["confirm_fingerprint"] or "").strip():
        report["status"] = "blocked"
        report["code"] = int(ExitCode.PARAM_ERROR)
        report["summary"]["confirm_required"] = True
        report["message"] = "实际 force 清理前请用 dry_run 核对清单并提供 confirm_fingerprint"
        report["details"].update(advice("confirm_required"))
    return report


def _review_request(arguments: Mapping[str, Any], *, check: bool) -> dict[str, Any]:
    source = _directory_source(arguments["directory"])
    if not isinstance(source, Path):
        return source
    return review_response({**arguments, "directory": str(source)}, check=check)


@mcp.tool()
def review_selection(
    directory: str,
    review_id: str,
    action: str = "show",
    photo_id: int | None = None,
    replace_with: int | None = None,
    revision: int | None = None,
    dest_dir: str | None = None,
) -> str:
    """查看或更新复选名单。show 返回稳定编号及 summary.review.revision。
    其余操作必须传当前 revision。keep/exclude 按 photo_id 保留或排除，
    swap 将已选 photo_id 换为 replace_with，reset 恢复自动推荐。undo 撤销最近一次修改。
    learn 仅在用户确认时更新本机偏好统计，重复提交替换已有贡献。
    export 只复制当前入选项到相册内的 dest_dir，默认精选，不移动或删除原图。
    """
    report = _review_request(locals(), check=False)
    return Exporter.dump_report_text(report) if not report["code"] else _render_failure(report)


@mcp.tool()
def manage_preferences(action: str) -> str:
    """查看 show、暂停 pause、恢复 resume 或清空 clear 本机偏好。仅在用户明确要求时修改。"""
    from flashgaze.core.preferences import preference_response

    report = preference_response(action)
    return Exporter.dump_report_text(report) if not report["code"] else _render_failure(report)


@mcp.tool()
def check_invocation(tool: str, arguments: dict[str, Any]) -> str:
    """只读预检指定工具参数、环境和路径，不评分、联网或写文件。

    tool 是目标工具名，arguments 为其参数对象。details.deferred 表示只能在运行时
    确认的条件。清理预检不会替代 dry_run 或生成放行指纹。
    """
    target = mcp._tool_manager.get_tool(tool)
    if target is None or tool == "check_invocation":
        return _error(
            int(ExitCode.PARAM_ERROR), "请选择已注册的业务工具", details=advice("invalid_arguments")
        )
    # 复用注册时的 FastMCP 入参模型，绝不调用目标函数。模型默认忽略额外字段，
    # 预检须指出此类拼写错误，且不能把包含用户数据的 ValidationError 原样返回。
    metadata = target.fn_metadata
    model = metadata.arg_model
    try:
        if arguments.keys() - model.model_fields.keys():
            raise ValueError
        parsed = model.model_validate(metadata.pre_parse_json(arguments))
        args = parsed.model_dump_one_level()
    except (TypeError, ValueError):
        return _error(
            int(ExitCode.PARAM_ERROR),
            "参数缺失、未声明或类型错误，请按 tools/list 的 inputSchema 修正",
            details=advice("invalid_arguments"),
        )
    try:
        if tool == "manage_preferences":
            from flashgaze.core.preferences import preference_response

            report = preference_response(args["action"], check=True)
        elif tool == "review_selection":
            report = _review_request(args, check=True)
        elif tool == "restore_workspace_images":
            _restore_manifest_path(args["manifest"])
            report = check_environment(deferred=["restore_records"])
        else:
            report = _check_scoring(tool, args)
    except CleanupError as e:
        report = failure(ExitCode.PARAM_ERROR, str(e))
    except (ValueError, OSError, RuntimeError):
        report = failure(ExitCode.PARAM_ERROR, "无法校验参数或装配配置", "invalid_config")
    except Exception:  # noqa: BLE001 — 不回显可能携带原始参数与敏感配置的异常文本
        report = failure(ExitCode.INTERNAL_ERROR, "预检失败", "internal_error")
    if report["code"] != ExitCode.SUCCESS:
        return _render_failure(report)
    return _success(report["summary"], details=report["details"])


if __name__ == "__main__":
    # Windows 中首次加载 imagededup/SciPy 的本地库可能与 stdio 读取相互等待。
    # 只在实际启动服务、建立管道读线程之前加载评分器会探测的两个宿主。
    # 仍由宿主处理缺包、quit() 和输出隔离。普通导入及 spawn 不经过此处。
    if os.name == "nt":
        from importlib import import_module

        import_module("flashgaze.core.deduplicator")
        import_module("flashgaze.core.portrait_engine")
    mcp.run()
