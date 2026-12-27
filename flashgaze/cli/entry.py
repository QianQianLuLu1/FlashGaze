"""CLI 主入口。

编排 CVEngine / VLMClient / HybridScorer / Exporter / cleanup，映射返回码。
stdout 只输出 JSON 数据（--json 或任务模式），日志一律走 stderr。

子命令：
- score   ：目录评分（默认，向后兼容 `flashgaze <目录>`）
- cleanup ：评分后原地删除低分图（默认 --dry-run，显式 --apply 才删除）
- restore ：按清理审计清单恢复回收站中的文件
- review  ：查看、编辑或复制已保存的编号名单

首参数 --contract 输出调用契约，--check 只读预检原命令。
"""

from __future__ import annotations

import argparse
import io
import logging
import os
import sys
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from typing import TYPE_CHECKING, Any

from flashgaze.cli.parser import CLIParser
from flashgaze.core.exporter import Exporter, ExportOutcome
from flashgaze.core.preflight import check_environment, failure
from flashgaze.defaults import DEFAULT_CSV_OUTPUT, DEFAULT_XLSX_OUTPUT, ENV_API_KEY
from flashgaze.models.schemas import Config, ExitCode, ImageScore
from flashgaze.utils.atomic_write import atomic_write_text, cleanup_stale_tmp
from flashgaze.utils.jsonl_log import utc_stamp
from flashgaze.utils.logging import get_logger, set_verbose
from flashgaze.utils.paths import is_within_resolved, protected_output, resolve_within

# 缺基础包时仍须能查询契约和诊断安装情况，不在模块加载时终止 CLI。
_IMPORT_ERROR: str | None = None
try:
    from flashgaze.cli.progress import make_progress_reporter
    from flashgaze.core.cleanup import CleanupError, restore_from_manifest, run_cleanup
    from flashgaze.core.cv_engine import BrisqueIntegrityError
    from flashgaze.core.factory import make_scorer
    from flashgaze.core.pipeline import prepare, score_prepared
    from flashgaze.core.review import check_new_review, create_review, review_response
    from flashgaze.core.vlm_client import sampling_params_for_config
except ImportError as exc:
    _IMPORT_ERROR = exc.name or "unknown"

if TYPE_CHECKING:
    # 仅类型检查期导入：piexif 属可选依赖，exif_writer 运行时须 lazy import（见 _cmd_score）
    from flashgaze.core.exif_writer import ExifWriteResult
    from flashgaze.core.hybrid_scorer import HybridScorer


def main(argv: list[str] | None = None) -> int:
    argv = argv if argv is not None else sys.argv[1:]
    logger = get_logger()

    # 仅识别首参数，保留 score 的隐式目录写法及子命令本身的解析规则。
    if argv and argv[0] in ("--contract", "--check"):
        return _inspect(argv, logger)

    # 参数解析（兼容垫片在 parser 内：无子命令的旧用法补成 score）
    try:
        clp = CLIParser()
        ns = clp.parse_namespace(argv)
    except SystemExit as e:
        # argparse 在 --version / --help 时 code=0，参数错误时 code=2
        return ExitCode.PARAM_ERROR if e.code else ExitCode.SUCCESS

    set_verbose(getattr(ns, "verbose", False))
    if _IMPORT_ERROR:
        return _reject(_missing_dependency(), logger, output_json=ns.output_json)

    command = ns.command or "score"
    try:
        if command == "preferences":
            from flashgaze.core.preferences import preference_response

            report = preference_response(ns.action)
            print(Exporter.dump_report_text(report))
            return int(report["code"])
        if command == "review":
            report = review_response(vars(ns))
            print(Exporter.dump_report_text(report))
            return int(report["code"])
        if command == "cleanup":
            return _cmd_cleanup(clp, ns, logger)
        if command == "restore":
            return _cmd_restore(clp, ns, logger)
        return _cmd_score(clp, ns, logger)
    except SystemExit as e:
        # 配置装配的范围校验（--top/--threshold）与 LOW-1 输出路径前置校验
        # （score 全部落盘点 / cleanup 报告路径）都可能 sys.exit(2)，此处统一收敛
        return ExitCode.PARAM_ERROR if e.code else ExitCode.SUCCESS
    except Exception as e:  # 最后防线：杜绝裸 traceback（H-8）
        # H-8：子命令未自行收敛的异常此前穿透 main() 直达解释器，进程以 traceback
        # 终结并返回 Python 默认的 1，与 PARAM_ERROR 数值重叠导致 Agent/CI 误判。
        # 此处统一转为单行结构化日志 + 专用退出码；堆栈降级到 DEBUG（--verbose 才
        # 展开），兼顾「无 traceback」与「可诊断」。SystemExit 属 BaseException，
        # 由上方分支处理，参数错误通道不受影响。
        logger.error("未预期的内部错误（%s）: %s", type(e).__name__, e)
        logger.debug("内部错误堆栈", exc_info=True)
        return ExitCode.INTERNAL_ERROR


def _reject(error: dict[str, Any], logger: logging.Logger, *, output_json: bool = False) -> int:
    logger.error(error["message"])
    if output_json:
        print(Exporter.dump_report_text(error))
    return int(error["code"])


def _missing_dependency(name: str | None = _IMPORT_ERROR) -> dict[str, Any]:
    return failure(
        ExitCode.CONFIG_ERROR, f"无法加载基础依赖 {name or 'unknown'}", "missing_dependency"
    )


def _inspect(argv: list[str], logger: logging.Logger) -> int:
    """只输出一份 JSON，绝不回显可能含密钥的 argparse 错误或原始异常。"""
    try:
        if argv == ["--contract"]:
            from flashgaze.cli.contract import build_contract

            report = build_contract()
        elif argv[0] == "--contract":
            report = failure(ExitCode.PARAM_ERROR, "--contract 不接受其他参数")
        elif len(argv) == 1:
            report = check_environment()
        else:
            report = _check_arguments(argv[1:], logger)
    except SystemExit as exc:
        report = (
            failure(ExitCode.PARAM_ERROR, "参数无效，请按 --contract 校验参数")
            if exc.code
            else check_environment()
        )
    except ImportError as exc:
        report = _missing_dependency(exc.name)
    except Exception:  # noqa: BLE001 — CLI 兜底，禁止把含敏感输入的异常带入检查报告
        report = failure(ExitCode.INTERNAL_ERROR, "调用契约或预检异常", "internal_error")
    print(Exporter.dump_report_text(report))
    return int(report.get("code", ExitCode.SUCCESS))


def _check_arguments(argv: list[str], logger: logging.Logger) -> dict[str, Any]:
    # get_logger 的 handler 在导入时已绑定 stderr。仅重定向流仍会回显原始
    # 文件名与配置值。预检只保留告警标记，无论解析是否成功都恢复正常日志。
    warned = False

    def capture_warning(record: logging.LogRecord) -> bool:
        nonlocal warned
        if record.levelno == logging.WARNING:
            warned = True
        return False

    logger.addFilter(capture_warning)
    try:
        # argparse 自行打印 --help / --version 或含原始参数的错误并退出。
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            clp = CLIParser()
            ns = clp.parse_namespace(argv)
            report = _check_command(clp, ns, logger)
    finally:
        logger.removeFilter(capture_warning)
    if warned:
        report["details"].setdefault("warnings", []).append("configuration")
    return report


def _check_command(
    clp: CLIParser, ns: argparse.Namespace, logger: logging.Logger
) -> dict[str, Any]:
    if _IMPORT_ERROR:
        return _missing_dependency()
    if ns.command == "review":
        return review_response(vars(ns), check=True)
    if ns.command == "preferences":
        from flashgaze.core.preferences import preference_response

        return preference_response(ns.action, check=True)
    if ns.command == "restore":
        try:
            result = restore_from_manifest(ns.manifest, dry_run=True)
        except CleanupError:
            return failure(ExitCode.PARAM_ERROR, "删除审计清单不存在")
        except Exception:  # noqa: BLE001 — 与 _cmd_restore 同一错误码，报告中不包含清单数据
            return failure(ExitCode.EXPORT_ERROR, "无法读取删除审计清单", "restore_failure")
        if result["failed"]:
            return failure(ExitCode.EXPORT_ERROR, "审计清单包含不可恢复项", "restore_failure")
        return check_environment()

    db: Path | None = None
    deferred = []
    if ns.command == "score":
        task = next((t for t in (ns.task, ns.task_status, ns.task_result) if t is not None), None)
        if task is not None:
            from flashgaze.core.score_task import TaskConflict, task_database

            try:
                db = task_database(ns.directory, task, query=ns.task is None)
            except TaskConflict as exc:
                return failure(ExitCode.PARAM_ERROR, str(exc))
            except OSError:
                return failure(ExitCode.EXPORT_ERROR, "无法检查任务路径", "invalid_config")
            deferred.append("task_state")
            if ns.task is None:
                return check_environment(deferred=deferred)

    config = _command_config(clp, ns, preflight=True)
    if isinstance(config, dict):
        return config
    if ns.api_key_file == "-":
        deferred.append("api_key_stdin")
    if ns.command == "cleanup":
        if error := _cleanup_guard(ns, config, logger, defer_key=ns.api_key_file == "-"):
            return error
        if ns.apply:
            deferred.append("fingerprint" if ns.force else "force_required")
    elif db is not None:
        # 已完成任务与只待发布报告的任务无需密钥，实际续跑由写锁内校验决定。
        if db.exists():
            return check_environment(config, deferred=deferred, check_vlm=False)
    elif error := _score_guard(ns, config, logger):
        return error
    images = prepare(ns.directory, config).images
    if images and db is not None and ns.task_retry_uncertain is not None:
        return failure(ExitCode.PARAM_ERROR, "新任务没有待确认单元")
    return check_environment(
        config,
        images=images,
        deferred=deferred,
        cli_outputs=ns.command == "score" and db is None,
    )


def _cmd_task(ns: argparse.Namespace, logger: logging.Logger, config: Config | None = None) -> int:
    """任务协议独立处理输出和退出码，普通评分无需导入任务存储。"""
    import sqlite3

    from flashgaze.core.score_task import (
        NoTaskImages,
        TaskConfigError,
        TaskConflict,
        TaskScoringError,
        read_task,
        run_task,
    )

    try:
        if config is None:
            result = ns.task_result is not None
            task = ns.task_result if result else ns.task_status
            report = read_task(ns.directory, task, result=result)
        else:
            reporter = make_progress_reporter(verbose=bool(ns.verbose))
            try:
                report = run_task(
                    config,
                    ns.task,
                    budget=ns.task_budget,
                    retry_uncertain=ns.task_retry_uncertain,
                    progress_callback=reporter.update,
                )
            finally:
                reporter.close()
        print(Exporter.dump_report_text(report))
    except TaskConflict as e:
        logger.error("任务请求无效: %s", e)
        return ExitCode.PARAM_ERROR
    except TaskConfigError as e:
        logger.error("任务配置失败: %s", e)
        return ExitCode.CONFIG_ERROR
    except NoTaskImages as e:
        logger.error("任务无支持图片: %s", e)
        return ExitCode.NO_IMAGES
    except BrisqueIntegrityError as e:
        logger.error("模型完整性校验失败: %s", e)
        return ExitCode.IMAGE_ERROR
    except TaskScoringError as e:
        logger.error("任务评分失败: %s", e)
        return ExitCode.IMAGE_ERROR
    except (OSError, sqlite3.Error) as e:
        logger.error("任务读写失败: %s", e)
        return ExitCode.EXPORT_ERROR
    return ExitCode.SUCCESS


def _missing_api_key() -> dict[str, Any]:
    return failure(
        ExitCode.CONFIG_ERROR,
        f"未配置 API Key，请设置 {ENV_API_KEY} 或传 --api-key",
        "missing_api_key",
    )


def _score_guard(
    ns: argparse.Namespace, config: Config, logger: logging.Logger
) -> dict[str, Any] | None:
    if ns.review_id is not None:
        if config.move or config.exif:
            return failure(ExitCode.PARAM_ERROR, "复选名单不能同时移动或改写原图")
        try:
            check_new_review(config.directory, ns.review_id)
        except (OSError, RuntimeError, ValueError) as exc:
            return failure(ExitCode.PARAM_ERROR, str(exc))
    # 输出路径未搭配对应开关 → 硬拒绝：三个落盘分支的启用条件只看开关字段
    # （output_json/output_csv/output_xlsx，见下方落盘点），路径旗标单独存在时
    # 本会静默丢弃并以退出码 0 结束——Agent 按退出码去读结果文件只会得到次生的
    # 「文件不存在」，用户以为已落盘，一次评分（含可能的 VLM 费用）白跑。
    # 判定源为装配后的 effective Config（与下游落盘 gate 逐字同源）：配置文件
    # 只给路径不给开关同样拦截，配置文件/CLI 启用开关则不误伤。放在扫描/评分
    # 之前：零 VLM 费用、零算力消耗（与 LOW-1 / H-2 同纪律）。
    if config.output_path and not config.output_json:
        return failure(
            ExitCode.PARAM_ERROR,
            "--output 需搭配 --json（仅提供路径不会启用 JSON 输出）；已中止，未进行评分",
        )
    if config.csv_output_path and not config.output_csv:
        return failure(
            ExitCode.PARAM_ERROR,
            "--csv-output 需搭配 --csv（仅提供路径不会启用 CSV 输出）；已中止，未进行评分",
        )
    if config.xlsx_output_path and not config.output_xlsx:
        return failure(
            ExitCode.PARAM_ERROR,
            "--xlsx-output 需搭配 --xlsx（仅提供路径不会启用 .xlsx 输出）；已中止，未进行评分",
        )
    # M-07：导出开关取最终值，目录检查保留命令行和两层配置文件的显式来源。
    if config.preset and (config.move or config.exif):
        return failure(ExitCode.PARAM_ERROR, "用途预设只复制完整原图，不能移动或写回 EXIF")
    if config.move and not config.export:
        return failure(
            ExitCode.PARAM_ERROR,
            "--move 需搭配 --export（单独提供不会启用导出，源文件不会被移动）；已中止，未进行评分",
        )
    if ns._export_dir_explicit and not config.export:
        return failure(
            ExitCode.PARAM_ERROR,
            "--export-dir 需搭配 --export（仅提供目录不会启用导出）；已中止，未进行评分",
        )
    # LOW-1: 全部输出路径的越界校验前置到评分之前——原先 export/csv/xlsx/json 的
    # 硬拒绝发生在 score_paths 之后，一次完整评分（VLM 费用 + 数分钟算力）白跑
    # 才报参数错误。越界在消耗任何资源前即以 PARAM_ERROR 退出。
    _prevalidate_output_paths(config, logger)

    # H-2：无回滚点的原地改写是显式危险操作——--exif 且关闭备份（CLI --no-exif-backup
    # 或配置文件 exif_backup: false，判定真源为 exif_backup）时必须加 --force 确认。
    # 与 cleanup 的 --force 护栏同语义。放在扫描/评分之前：与 LOW-1 同构，在消耗任何
    # 算力（VLM 费用 + 数分钟评分）之前先拒错，且绝不构造 ExifWriter（一张都不落笔）。
    if config.exif and not config.exif_backup and not getattr(ns, "force", False):
        return failure(
            ExitCode.PARAM_ERROR,
            "--exif --no-exif-backup 将原地改写原图且不留 .flashgaze_backup 回滚点；"
            "确认后请加 --force 显式放行，或去掉 --no-exif-backup 保留备份",
        )
    return None


def _command_config(
    clp: CLIParser, ns: argparse.Namespace, *, preflight: bool = False
) -> Config | dict[str, Any]:
    """预检不读 stdin，不回显敏感参数。参数检查的 SystemExit 交给入口处理。"""
    try:
        if preflight:
            return clp._config_from_ns(ns, read_stdin=False)
        return clp._config_from_ns(ns)
    except Exception as exc:  # noqa: BLE001 — 配置装配的所有非参数异常映射为 CONFIG_ERROR
        message = "配置装配失败" if preflight else f"配置装配失败: {exc}"
        return failure(ExitCode.CONFIG_ERROR, message, "invalid_config")


def _cmd_score(clp: CLIParser, ns: argparse.Namespace, logger: logging.Logger) -> int:
    """目录评分。查询已保存的任务时不装配评分配置或读取密钥。"""
    if ns.task_status is not None or ns.task_result is not None:
        return _cmd_task(ns, logger)
    config = _command_config(clp, ns)
    if isinstance(config, dict):
        return _reject(config, logger)
    if ns.task is not None:
        return _cmd_task(ns, logger, config)
    if error := _score_guard(ns, config, logger):
        return _reject(error, logger, output_json=ns.output_json)

    _cleanup_output_tmp(config, logger)

    # 一次性遍历目录图片列表（缓存复用，避免 entry 预检查 + score_batch 双重遍历）
    # C-01：与 cleanup 对齐，扫描时排除导出副本目录与 EXIF 备份目录，避免重复运行
    # 时把 ./精选 副本或 .flashgaze_backup 备份图重新评分并污染统计。
    # P3 治理：扫描编排委托 core.pipeline.prepare（C-01 排除语义单一真源）。
    # batch 具名保留（ws 供 EXIF 撤销日志落点消费同一工作目录）。
    batch = prepare(config.directory, config)
    ws = batch.workspace
    images = batch.images
    if not images:
        logger.error("目录无效或无支持图片: %s", config.directory)
        return ExitCode.NO_IMAGES

    # VLM 前置校验：未禁用 VLM 且缺 key 直接退出
    if not config.no_vlm and not config.api_key:
        return _reject(_missing_api_key(), logger, output_json=ns.output_json)

    # 评分（复用已缓存的图片列表；进度展示三档：终端进度条 / verbose 日志行 / 静默）
    # H-8：make_scorer 必须与 score_paths 同处一个收敛块——CVEngine.__init__ 在
    # --enable-noise 下会加载 BRISQUE 模型（可抛 BrisqueIntegrityError），VLMClient
    # 构造亦会因端点被 SSRF 拒绝等抛 ValueError。此前它在 try 之外，构造期异常穿透
    # main() 直达解释器：裸 traceback + Python 默认退出码 1，与 PARAM_ERROR 数值重叠，
    # 依赖 stderr 解析的 Agent/CI 完全无法处理。reporter 提到 try 之前构造，
    # 保证 finally 的 close() 在任何失败路径都可达（close 幂等）。
    reporter = make_progress_reporter(verbose=bool(getattr(ns, "verbose", False)))
    constructing = True

    def construct(cfg: Config) -> HybridScorer:
        nonlocal constructing
        scorer = make_scorer(cfg)
        constructing = False
        return scorer

    try:
        scored, elapsed_ms, phase1_stats = score_prepared(
            batch, progress_callback=reporter.update, scorer_factory=construct
        )
    except BrisqueIntegrityError as e:
        # 供应链信号（模型哈希不符）必须响亮失败，日志语义与 _cmd_cleanup 逐字一致
        # （M-05）。必须排在 Exception 之前：它是 RuntimeError 子类，后置会被通用
        # 分支抢先捕获、错标成「评分失败」。
        logger.error("模型完整性校验失败: %s", e)
        return ExitCode.IMAGE_ERROR
    except Exception as e:  # noqa: BLE001 — 评分/装配失败收敛为退出码，不向调用方裸抛
        if constructing:
            # 构造期失败 ≠ 评分失败：成因是配置/环境不可用（端点被拒、provider 非法、
            # 依赖缺失），与同文件「缺 API Key」「piexif 未安装」同族映射 CONFIG_ERROR，
            # 避免占用 README 标注为保留码的 IMAGE_ERROR。
            logger.error("评分器构造失败: %s", e)
            return ExitCode.CONFIG_ERROR
        logger.error("评分失败: %s", e)
        return ExitCode.IMAGE_ERROR
    finally:
        reporter.close()
    if not scored:
        logger.error("评分结果为空")
        return ExitCode.NO_IMAGES

    review_metadata = None
    if ns.review_id is not None:
        try:
            review = create_review(ws, ns.review_id, scored, config)
        except (ValueError, OSError, RuntimeError) as exc:
            return _reject(
                failure(ExitCode.EXPORT_ERROR, str(exc)), logger, output_json=ns.output_json
            )
        scored = list(review.scores)
        review_metadata = review.metadata
        logger.info("复选名单 %s 已保存，版本 %d", review.review_id, review.revision)
    if config.selection_mode:
        from flashgaze.core.smart_selection import selection_summary

        selection = selection_summary(scored)["selection"]
        for warning in selection["warnings"]:
            logger.warning("%s", warning)
        if selection["shortfall"]:
            logger.info("%s，少选 %d 张", selection["shortfall_reason"], selection["shortfall"])

    # EXIF 元数据写入：评分完成后、导出之前
    exif_results = None
    exif_failed = 0
    if config.exif:
        try:
            from flashgaze.core.exif_writer import ExifWriter

            # exif_backup 为单一真源（CLI --no-exif-backup 已在 build_config 归一化）。
            # H-2：关闭备份时同步传入差异撤销日志落点（.flashgaze_undo/）——即便没有
            # .flashgaze_backup 字节级回滚点，也保留「写入前 SHA256 + 原 UserComment」
            # 的最小可回退信息；备份开启时传 None，不产生额外磁盘痕迹。
            writer = ExifWriter(
                preserve_original=config.exif_backup,
                undo_log=None if config.exif_backup else _exif_undo_log_path(ws),
            )
            results = writer.write_batch(scored)
            success = sum(1 for r in results if r.ok)
            exif_failed = len(results) - success
            logger.info("EXIF 写入: %d/%d 成功", success, len(results))
            if exif_failed:
                # H-2/M-15：失败必须响亮且程序化可见（退出码 7 + summary.exif_failed），
                # 不再仅以 INFO 一笔带过、退出码 0 谎报完全成功。
                logger.error(
                    "EXIF 写入失败 %d/%d 张（详见 JSON summary.exif.failures 与 summary.exif_failed）",
                    exif_failed,
                    len(results),
                )
            exif_results = results
        except ImportError:
            logger.error('piexif 未安装，请运行 pip install -e ".[exif]"')
            return ExitCode.CONFIG_ERROR

    # 导出与清单
    exporter = Exporter(config)
    # H-9：导出部分失败的判定状态。「exported + len(failures) != 入选数」等式不作
    # 主判据——自定义 Exporter 的返回值口径可能与入选数不同（如按 scored 全量计数），
    # 等式会把这类成功场景误判为失败；以「存在本应导出却没导出的图」为准。
    export_failed = 0
    export_outcome: ExportOutcome | None = None
    if config.export:
        # 越界导出目录与 --output/--csv/--xlsx 统一硬拒绝：原 M2 决策（可信用户仅
        # warning 放行）与 FIX(#12-4) 的输出路径防护双强度不一致，路径同样可能来自
        # 不可信配置/上游脚本，现统一拒绝；破坏性变更已在 CHANGELOG [未发布] 声明。
        # N-1: 相对 export_dir 统一以 workspace 为基准解析，校验结果即落盘路径
        # （与 exclusion_dirs 的排除基准同源）——原先 export_images 收原始相对值、
        # 按落盘时 CWD 解析，CWD≠workspace 时导出会悄悄落到 workspace 之外。
        try:
            export_path = _safe_output_path(config.export_dir, config.directory, directory=True)
        except UnsafeOutputPathError as e:
            logger.error("拒绝越界导出目录: %s", e)
            sys.exit(2)
        # 防御：export_dir 为空串时 _safe_output_path 返回 None，回退原值保持旧行为
        dest = str(export_path) if export_path is not None else config.export_dir
        try:
            exported = exporter.export_images(scored, dest)
            logger.info("导出 %d 张至 %s", exported, config.export_dir)
        except OSError as e:
            logger.error("导出失败: %s", e)
            return ExitCode.EXPORT_ERROR
        # H-9：返回值只给成功数，无法区分「入选 3 张全成」与「入选 30 张只成 3 张」。
        # last_failures 非空即存在本应导出却没导出的图（磁盘满 / 权限不足 / 源文件
        # 被外部删除 / 导出目标是普通文件），此前一律以退出码 0 收场。
        export_outcome = ExportOutcome(
            expected=exporter.last_expected,
            exported=exported,
            failures=exporter.last_failures,
        )
        if exporter.last_failures:
            export_failed = len(exporter.last_failures)
            logger.error(
                "导出部分失败：%d/%d 张未导出（详见 JSON summary.export_failed 与 "
                "summary.export.failures）",
                export_failed,
                exporter.last_expected,
            )
        elif exported != exporter.last_expected:
            # 计数不一致但无失败记录：仅告警，不进退出码（见上方判据说明）。
            logger.warning(
                "导出数 %d 与预期入选数 %d 不一致（无失败记录）", exported, exporter.last_expected
            )

    # JSON 走 stdout（供 Agent 消费）
    if config.output_json:
        try:
            _emit_json(
                exporter,
                scored,
                elapsed_ms,
                config,
                exif_results=exif_results,
                export=export_outcome,
                phase1_stats=phase1_stats,
                vlm_sampling=sampling_params_for_config(config),
                review_metadata=review_metadata,
            )
        except OSError as e:
            logger.error("JSON 输出失败: %s", e)
            return ExitCode.EXPORT_ERROR

    if config.output_csv:
        try:
            csv_path = _safe_output_path(
                config.csv_output_path or DEFAULT_CSV_OUTPUT, config.directory
            )
        except UnsafeOutputPathError as e:
            logger.error("拒绝越界 CSV 输出路径: %s", e)
            sys.exit(2)
        try:
            exporter.write_manifest(scored, "csv", str(csv_path))
        except OSError as e:
            logger.error("CSV 输出失败: %s", e)
            return ExitCode.EXPORT_ERROR

    # XLSX 清单：lazy import，未装 openpyxl 时明确报错退出
    if config.output_xlsx:
        try:
            xlsx_path = _safe_output_path(
                config.xlsx_output_path or DEFAULT_XLSX_OUTPUT, config.directory
            )
        except UnsafeOutputPathError as e:
            logger.error("拒绝越界 XLSX 输出路径: %s", e)
            sys.exit(2)
        try:
            from flashgaze.core.xlsx_exporter import XlsxExporter

            XlsxExporter().write(scored, str(xlsx_path))
            logger.info("XLSX 清单已写入 %s", xlsx_path)
        except ImportError:
            logger.error('openpyxl 未安装，请运行 pip install -e ".[xlsx]"')
            return ExitCode.CONFIG_ERROR
        except OSError as e:
            logger.error("XLSX 输出失败: %s", e)
            return ExitCode.EXPORT_ERROR

    logger.info("完成: %d 张图，耗时 %d ms", len(scored), elapsed_ms)
    # H-9：导出存在失败项时不再以 SUCCESS 收场——JSON/清单已照常产出（结果可观测
    # 优先于提前中止），由退出码 5 让 CI/Agent 程序化感知「声称导出 30 张、实际 12 张」。
    # 导出是用户显式要求的主产物，故优先于下方的 EXIF 失败（7）表达；两类失败都已
    # 各自打了 ERROR 日志，退出码只取其一不影响可观测性。
    if export_failed:
        return ExitCode.EXPORT_ERROR
    # H-2/M-15：EXIF 存在失败项时不再以 SUCCESS 收场——导出/清单已照常产出
    # （结果可观测优先于提前中止），由独立退出码 7 让 CI/Agent 程序化感知。
    if exif_failed:
        return ExitCode.EXIF_ERROR
    return ExitCode.SUCCESS


def _cleanup_guard(
    ns: argparse.Namespace, config: Config, logger: logging.Logger, *, defer_key: bool = False
) -> dict[str, Any] | None:
    # cleanup 报告落盘的启用条件以命名空间为源（与 _render_cleanup_report 逐字
    # 一致）：--output 单独存在时报告会被静默丢弃、退出码由删除结果决定，Agent
    # 无法感知报告从未产出。在 run_cleanup 之前拒绝，零评分算力、零删除副作用
    # （与下方 LOW-1(cleanup) / H-2 同纪律；不基于 config 判定的原因见下）。
    if getattr(ns, "output_path", None) and not getattr(ns, "output_json", False):
        return failure(
            ExitCode.PARAM_ERROR,
            "--output 需搭配 --json（cleanup 报告仅在 --json 下落盘）；已中止，未执行清理",
        )

    # LOW-1(cleanup): 报告输出路径越界校验前置到 run_cleanup 之前——原校验只在
    # _render_cleanup_report 内部，评分（VLM 费用/数分钟算力）乃至 --apply 实删
    # 全部完成后才 sys.exit(2)，退出码 PARAM_ERROR 与「删除已成功」矛盾，且 JSON
    # 模式下报告只写文件不打印 stdout，唯一的机器可读结果记录随之丢失。与 score
    # 的 LOW-1 对齐：先拒错、后干活；判定以 ns 为源，启用条件与
    # _render_cleanup_report 逐字一致（不整体复用 _prevalidate_output_paths：
    # 它基于 config，会把配置文件里 cleanup 不消费的 export/csv/xlsx 路径也拿去
    # 校验，对原本可运行的 cleanup 造成误拒）。
    if getattr(ns, "output_json", False):
        try:
            _safe_output_path(getattr(ns, "output_path", None), ns.directory)
        except UnsafeOutputPathError as e:
            logger.error("拒绝越界报告输出路径: %s", e)
            sys.exit(2)

    # top>=1 护栏：禁止 0 或负值清空整个工作空间（CONFIG_ERROR/PARAM_ERROR 约定）
    if config.top < 1:
        return failure(ExitCode.PARAM_ERROR, "top 必须 >= 1，禁止传 0（会清空整个工作空间）")

    # VLM 前置校验：未禁用 VLM 且缺 key 直接退出
    if not config.no_vlm and not config.api_key and not defer_key:
        return _missing_api_key()

    # 不可逆删除防护（两步确认）：--force 必须与「已人工核对过的 dry_run 清单指纹」
    # 同行，--no-recycle（无回收站 = 无回滚点）同样属危险操作。与 H-2
    # （--exif --no-exif-backup 须 --force）同款纪律：**在评分之前先拒错**，
    # 不在必然被拦截的输入上白烧评分算力（VLM 费用 + 数分钟）。
    if ns.force and not ns.confirm_fingerprint:
        return failure(
            ExitCode.PARAM_ERROR,
            "--force 必须配合 --confirm-fingerprint <指纹>：请先执行 dry_run 核对待删清单，"
            "再从报告 summary.fingerprint 取指纹回填",
            "confirm_required",
        )
    if ns.no_recycle and not ns.force:
        return failure(
            ExitCode.PARAM_ERROR,
            "--no-recycle 直接删除且不进回收站（无回滚点），须配合 --force 显式确认",
            "force_required",
        )
    return None


def _cmd_cleanup(clp: CLIParser, ns: argparse.Namespace, logger: logging.Logger) -> int:
    """工作空间清理：评分后原地删除低分图（默认 dry_run）。"""
    config = _command_config(clp, ns)
    if isinstance(config, dict):
        return _reject(config, logger)
    if error := _cleanup_guard(ns, config, logger):
        return _reject(
            error, logger, output_json=ns.output_json and error["code"] == ExitCode.CONFIG_ERROR
        )

    dry_run = not ns.apply
    try:
        result = run_cleanup(
            ns.directory,
            config,
            dry_run=dry_run,
            force=ns.force,
            recycle=not ns.no_recycle,
            confirm_fingerprint=ns.confirm_fingerprint,
        )
    except CleanupError as e:
        logger.error(str(e))
        return ExitCode.NO_IMAGES
    except BrisqueIntegrityError as e:
        # 供应链信号（模型哈希不符）必须响亮失败，保留图片处理错误码可见性。
        # 必须排在 RuntimeError 之前：BrisqueIntegrityError 是其子类，
        # 后捕获会被错标成「评分失败」日志（退出码相同，仅日志语义错位）。
        logger.error("模型完整性校验失败: %s", e)
        return ExitCode.IMAGE_ERROR
    except RuntimeError as e:
        # run_cleanup 把评分阶段异常统一包装为 RuntimeError("评分过程异常: ...")
        # FIX(#12-3): 仅评分阶段错误沿用「评分失败」标签与 IMAGE_ERROR，
        # 不再把分类/删除阶段的真实故障也错标为「评分失败」。
        logger.error("评分失败: %s", e)
        return ExitCode.IMAGE_ERROR
    except Exception as e:  # noqa: BLE001 — 入口兜底：清理阶段异常单独收敛为 EXPORT_ERROR（FIX #12-3）
        # FIX(#12-3): 评分之外的意外（分类/删除阶段或基础设施异常）单独标签，
        # 映射导出/IO 类错误码，调用方可区分「评分失败」与「清理/删除失败」。
        logger.error("清理阶段异常: %s", e)
        return ExitCode.EXPORT_ERROR

    _render_cleanup_report(result, ns, dry_run)
    if result["summary"].get("review_error"):
        logger.error(result["summary"]["review_error"])
        return ExitCode.PARAM_ERROR

    # FIX(#sec-threshold): 护栏拦截时一张未删，返回参数错误码让脚本/Agent 可程序化
    # 识别（与 top<1 的既有处理一致），并提示补齐 --force 的正确做法。
    if result["summary"].get("force_required"):
        logger.error(
            "删除护栏已拦截：待删比例超过 95%，未删除任何文件。"
            "请核对上方待删列表，确认无误后先 dry_run 取指纹，"
            "再加 --force --confirm-fingerprint <指纹> 重新执行"
        )
        return ExitCode.PARAM_ERROR

    # force 指纹强绑定：指纹缺失/不符时一张未删，返回参数错误码让脚本/Agent
    # 程序化识别（与上方 force_required 同族），并给出当前清单指纹供回填。
    if result["summary"].get("confirm_required"):
        logger.error(
            "删除确认拦截：--confirm-fingerprint 缺失或与当前待删清单不符，未删除任何文件。"
            "请先执行 dry_run 核对待删列表，再加 --force --confirm-fingerprint %s 重新执行",
            result["summary"]["fingerprint"],
        )
        return ExitCode.PARAM_ERROR

    # 退出码：实际删除模式下若有"删除失败"类拦截，映射为 EXPORT_ERROR；
    # 路径/类型类安全拦截（dry_run 或实际）视为已安全处理，仍 SUCCESS。
    # LOW-2: 用 blocked 项的结构化 kind 字段判定，不再与 reason 文案前缀强耦合
    # （文案改动曾会静默破坏退出码语义；kind 由 classify_and_delete 统一写入）。
    has_delete_failure = any(b.get("kind") == "delete_failure" for b in result["blocked"])
    if not dry_run and has_delete_failure:
        return ExitCode.EXPORT_ERROR
    return ExitCode.SUCCESS


def _cmd_restore(clp: CLIParser, ns: argparse.Namespace, logger: logging.Logger) -> int:
    """删除恢复：按审计清单把回收站文件搬回原路径（删除不可逆防护的回滚闭环）。"""
    del clp  # restore 不消费评分配置，仅为与其它子命令同构的签名占位

    try:
        result = restore_from_manifest(ns.manifest, dry_run=bool(getattr(ns, "dry_run", False)))
    except CleanupError as e:
        return _reject(failure(ExitCode.PARAM_ERROR, str(e)), logger, output_json=ns.output_json)
    except Exception as e:  # noqa: BLE001 — 入口兜底：恢复阶段异常统一收敛为 EXPORT_ERROR
        logger.error("恢复阶段异常: %s", e)
        if ns.output_json:
            error = failure(ExitCode.EXPORT_ERROR, "恢复阶段异常", "restore_failure")
            print(Exporter.dump_report_text(error))
        return ExitCode.EXPORT_ERROR

    if ns.output_json:
        print(Exporter.dump_report_text(result))
    else:
        _print_restore_report(result)
    if result["failed"]:
        logger.error("存在 %d 条未能恢复的记录，详见上方清单", result["summary"]["failed"])
        return ExitCode.EXPORT_ERROR
    return ExitCode.SUCCESS


def _print_restore_report(result: dict[str, Any]) -> None:
    s = result["summary"]
    dry_run = s["mode"] == "dry_run"
    mode_label = "试运行（不移动）" if dry_run else "实际恢复"
    print("=== FlashGaze 删除恢复 ===")
    print(f"模式: {mode_label}")
    print(f"审计清单: {s['manifest']}")
    stat_line = (
        f"记录总数 {s['total']} | {'可恢复' if dry_run else '已恢复'} "
        f"{s['pending'] if dry_run else s['restored']} | 失败 {s['failed']}"
    )
    print(stat_line)
    for r in result["restored"]:
        print(f"  → {r['original_path']}")
    for f in result["failed"]:
        print(f"  ✗ {f['path']} ({f['reason']})")


def _render_cleanup_report(result: dict[str, Any], ns: argparse.Namespace, dry_run: bool) -> None:
    """渲染清理报告：--json 输出结构化结果，否则输出人类可读报告。"""
    if getattr(ns, "output_json", False):
        text = Exporter.dump_report_text(result)
        try:
            out_path = _safe_output_path(getattr(ns, "output_path", None), ns.directory)
        except UnsafeOutputPathError as e:
            # 纵深防御：越界校验已前置到 _cmd_cleanup（LOW-1(cleanup)），正常 CLI 流
            # 不会再走到这里；保留以防绕过入口的直接调用与未来改动破坏前置顺序。
            get_logger().error("拒绝越界报告输出路径: %s", e)
            sys.exit(2)
        if out_path is not None:
            try:
                atomic_write_text(out_path, text)
            except OSError as e:
                # 兜底：报告落盘失败（权限/磁盘满等）时降级打印到 stdout，保证已删除
                # 结果的机器可读记录永不丢失；退出码仍由删除结果决定，不因写盘失败
                # 谎报失败（与 score 的 JSON 输出 OSError → EXPORT_ERROR 不同：此处
                # 评分/删除已发生，数据降级可达比失败码更重要）。
                get_logger().warning("清理报告写入 %s 失败，降级输出到 stdout: %s", out_path, e)
                print(text)
        else:
            print(text)
        return

    s = result["summary"]
    mode_label = "试运行（不删除）" if dry_run else "实际删除"
    stat_line = (
        f"评分总数 {s['total']} | 入选(保留) {s['selected']} | "
        f"待删除/已删 {s['to_delete']} | 损坏图 {s['unevaluated']} | 拦截 {s['blocked']}"
    )
    lines = [
        "=== FlashGaze 工作空间清理 ===",
        f"模式: {mode_label}",
        f"工作空间: {s['workspace']}",
        stat_line,
    ]

    # 评分口径行：部分 VLM 失败降级会使批内删除决策置信度不均一，显式提示。
    # vlm_error 非空 = "VLM 已尝试但失败"（含熔断跳过）；--no-vlm 时两计数均为 0，不输出。
    vlm_applied = s.get("vlm_applied", 0)
    vlm_degraded = s.get("vlm_degraded", 0)
    if vlm_degraded > 0:
        if vlm_applied == 0:
            caliber_line = (
                f"评分口径: 本批 VLM 全部失败/已熔断（{vlm_degraded} 张），删除决策全部基于纯 CV 分"
            )
        else:
            caliber_line = (
                f"评分口径: {vlm_applied} 张含 VLM 补偿 | {vlm_degraded} 张降级为纯 CV"
                "（VLM 失败/熔断，删除决策置信度较低）"
            )
        lines.append(caliber_line)

    if dry_run:
        lines.append("")
        lines.append(f"待删除（--apply 后才会真正删除）: {s['to_delete']} 张")
        for d in result["pending_delete"]:
            marker = "  [纯CV]" if d.get("vlm_error") else ""
            lines.append(f"  - {d['file']}  ({d['path']}){marker}")
    else:
        lines.append("")
        lines.append(f"已删除: {s['deleted']} 张")
        for d in result["deleted"]:
            marker = "  [纯CV]" if d.get("vlm_error") else ""
            lines.append(f"  - {d['file']}{marker}")

    if result.get("protected"):
        lines.append(f"复选保护（跳过清理）: {s['protected']} 张")
        for item in result["protected"]:
            lines.append(f"  ✓ {item['path']}  {item['reason']}（{', '.join(item['reviews'])}）")
    if result["blocked"]:
        lines.append("")
        lines.append(f"已拦截（未删除）: {s['blocked']} 张")
        for b in result["blocked"]:
            lines.append(f"  - {b['path']} ({b['reason']})")

    if result["unevaluated"]:
        lines.append("")
        lines.append(f"损坏图（需手动处理）: {s['unevaluated']} 张")
        for u in result["unevaluated"]:
            lines.append(f"  - {u['file']} ({u.get('error')})")

    print("\n".join(lines))


def _prevalidate_output_paths(config: Config, logger: logging.Logger) -> None:
    """评分前统一校验全部输出路径的 workspace 包含性（LOW-1）。

    与下游各落盘点的启用条件逐字一致（export 仅在 --export 时、output_path 仅在
    --json 且提供了 --output 时校验），越界即 sys.exit(2)（经 main 的 SystemExit
    映射为 PARAM_ERROR）。下游落盘点保留既有校验作为纵深防御，此处前置只为
    「先拒错、后干活」；两侧判定逻辑同源（_safe_output_path），不会出现一边放行
    一边拒绝的分叉。
    """
    checks: list[tuple[str, str | None, bool]] = []
    if config.export:
        checks.append(("导出目录", config.export_dir, True))
    if config.output_json and config.output_path:
        checks.append(("JSON 输出路径", config.output_path, False))
    if config.output_csv:
        checks.append(("CSV 输出路径", config.csv_output_path or DEFAULT_CSV_OUTPUT, False))
    if config.output_xlsx:
        checks.append(("XLSX 输出路径", config.xlsx_output_path or DEFAULT_XLSX_OUTPUT, False))
    for label, raw, directory in checks:
        try:
            _safe_output_path(raw, config.directory, directory=directory)
        except UnsafeOutputPathError as e:
            logger.error("拒绝越界%s: %s", label, e)
            sys.exit(2)


def _cleanup_output_tmp(config: Config, logger: logging.Logger) -> None:
    """清理上次异常退出遗留的原子写临时文件。

    只扫本次真正会写入的目录，避免误删无关目录下的隐藏文件。
    清理失败不应阻断评分主流程，故所有异常都在 cleanup_stale_tmp 内吞掉。
    """
    dirs = set()
    # 先经 _safe_output_path 校验，越界则跳过该目录（越界写由下游调用点硬性拒绝），
    # 避免清理逻辑扫描 workspace 之外的目录。
    candidates: list[tuple[str | None, str | Path]] = []
    if config.output_json and config.output_path:
        candidates.append((config.output_path, config.directory))
    if config.output_csv:
        candidates.append((config.csv_output_path or DEFAULT_CSV_OUTPUT, config.directory))
    if config.output_xlsx:
        candidates.append((config.xlsx_output_path or DEFAULT_XLSX_OUTPUT, config.directory))
    for raw, workspace in candidates:
        try:
            safe = _safe_output_path(raw, workspace)
        except UnsafeOutputPathError:
            continue
        if safe is not None:
            dirs.add(safe.parent)
    for d in dirs:
        removed = cleanup_stale_tmp(d)
        if removed:
            logger.info("清理残留临时文件 %d 个于 %s", removed, d)


def _exif_undo_log_path(ws: Path) -> Path:
    """H-2：返回本次运行的差异撤销日志落点 <ws>/.flashgaze_undo/exif_undo_<UTC>_<pid>.jsonl。

    放隐藏目录 .flashgaze_undo/：iter_images 整体跳过以 . 开头的目录，不会污染
    下次扫描/清理；.jsonl 非图片后缀，cleanup 亦不触碰。文件名带 UTC 时间戳与
    pid，同工作空间多次运行互不覆盖，历史记录可留档审计。
    （A8/A9 治理：时间戳格式经 utils.jsonl_log.utc_stamp 单一真源，格式逐字一致。）
    """
    return ws / ".flashgaze_undo" / f"exif_undo_{utc_stamp()}_{os.getpid()}.jsonl"


class UnsafeOutputPathError(Exception):
    """输出路径越出允许根目录（workspace），存在路径穿越/越界覆盖风险。"""


def _safe_output_path(
    raw: str | None, workspace: str | Path, *, directory: bool = False
) -> Path | None:
    """规范化输出路径并做 workspace 包含性校验（默认拒绝越界）。

    允许根目录为 workspace（被扫描/清理的目录）：相对路径解析基准为 workspace，
    仅允许写入 workspace 及其子目录；`..` 逃逸或 workspace 之外的绝对路径一律
    拒绝（路径穿越防护）。原先仅 warning 后继续写文件属空操作防护，现已改为硬拒绝。

    返回 None 表示未提供输出路径（仅打印到 stdout）。越界抛 UnsafeOutputPathError，
    由调用方 sys.exit(2) 收敛为 ExitCode.PARAM_ERROR。
    """
    if not raw:
        return None
    base = Path(workspace).resolve()
    # 相对路径以 workspace 为基准解析（默认输出文件名随之落在被操作目录内）；
    # 绝对路径直接规范化。两者最终都须落在 base 之内，否则视为路径穿越。
    # 解析与包含性判定已下沉 utils.paths 原语；UnsafeOutputPathError 的抛出
    # 语义（入口层错误契约，sys.exit(2) → PARAM_ERROR）保留在本函数（design
    # §2.2.3：本函数不是纯别名，不废弃）。
    p = resolve_within(raw, base)
    if not is_within_resolved(p, base):
        # FIX(#12-4): 原仅 warning 后返回原路径，防护形同空操作；CLI 的
        # --output/--csv/--json/--xlsx 可越出工作区写任意可写路径（尤其路径来自
        # 不可信的配置文件/上游 agent 脚本时）。现改为越界即拒绝，杜绝越界覆盖。
        raise UnsafeOutputPathError(
            f"输出路径 {p} 位于工作目录 {base} 之外（路径穿越风险，已拒绝）"
        )
    if protected_output(p, directory=directory):
        raise UnsafeOutputPathError("输出路径与图片、任务或复选记录冲突，请另选位置")
    return p


def _emit_json(
    exporter: Exporter,
    scored: list[ImageScore],
    elapsed_ms: int,
    config: Config,
    exif_results: list[ExifWriteResult] | None = None,
    export: ExportOutcome | None = None,
    phase1_stats: dict[str, int] | None = None,
    vlm_sampling: dict[str, Any] | None = None,
    review_metadata: dict[str, Any] | None = None,
) -> None:
    """输出 JSON：始终打印到 stdout，若有 output_path 则原子写入文件。stdout 仅含 JSON。

    export：本次导出的结果汇总（H-9）；未启用 --export 时为 None，报告中不出现
    export 小节（与既有报告结构一致）。
    phase1_stats：HybridScorer.phase1_stats；未传入或全零时报告中不出现
    phase1_timeout 小节（与既有报告结构一致）。
    vlm_sampling：VLM 实际生效采样参数（sampling_params_for_config 的返回）；
    VLM 未启用（--no-vlm / 缺 api_key）时为 None，报告中不出现 vlm_sampling 小节。
    """
    data = exporter.build_report(
        scored,
        elapsed_ms,
        exif_results=exif_results,
        export=export,
        phase1_stats=phase1_stats,
        vlm_sampling=vlm_sampling,
    )
    if review_metadata:
        data["summary"]["review"] = review_metadata
    text = exporter.dump_report_text(data)
    if config.output_path:
        try:
            out_path = _safe_output_path(config.output_path, config.directory)
        except UnsafeOutputPathError as e:
            get_logger().error("拒绝越界 JSON 输出路径: %s", e)
            sys.exit(2)
        if out_path is not None:
            atomic_write_text(out_path, text)
    print(text)


if __name__ == "__main__":  # pragma: no cover — 直跑守卫；正式入口是 flashgaze/__main__.py
    sys.exit(main())
