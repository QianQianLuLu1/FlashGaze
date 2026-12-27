"""CLI 与 MCP 共用的离线诊断。只给建议，不替调用方重试或确认破坏性操作。"""

from __future__ import annotations

from importlib import util
from pathlib import Path
from typing import Any

from flashgaze.core.response import response
from flashgaze.defaults import ENV_API_KEY
from flashgaze.models.schemas import Config, ExitCode
from flashgaze.utils.net_guard import check_api_base

_REQUIRED = ("cv2", "numpy", "PIL", "requests", "json5", "tqdm")
# 键为 pyproject.toml 的 extra，值为可直接探测的顶层模块。禁止导入用户插件。
_EXTRAS = {
    "mcp": "mcp",
    "gui": "gradio",
    "vlm-multi": "litellm",
    "dedup": "imagededup",
    "portrait": "face_recognition",
    "exif": "piexif",
    "xlsx": "openpyxl",
    "heic": "pillow_heif",
}

# 仅列明可判定的失败原因。retryable 指原样自动重试，尤其不能代替人工确认。
NEXT_ACTIONS = {
    "invalid_arguments": "correct_arguments",
    "missing_api_key": "configure_api_key_or_disable_vlm",
    "invalid_config": "check_configuration",
    "no_images": "check_image_paths_and_formats",
    "missing_dependency": "install_missing_dependency",
    "force_required": "review_dry_run_and_confirm_fingerprint",
    "confirm_required": "review_dry_run_and_confirm_fingerprint",
    "restore_failure": "review_failed_records_before_restore",
    "internal_error": "inspect_logs",
}


def advice(kind: str) -> dict[str, Any]:
    return {"kind": kind, "retryable": False, "next_action": NEXT_ACTIONS[kind]}


def failure(code: ExitCode, message: str, kind: str = "invalid_arguments") -> dict[str, Any]:
    return response(status="error", code=code, message=message, details=advice(kind))


def _capabilities() -> dict[str, bool]:
    # 组件可发现并不保证其动态库、模型加载或实际图片解码成功。
    checks = {name: util.find_spec(name) is not None for name in _REQUIRED}
    checks.update({key: util.find_spec(name) is not None for key, name in _EXTRAS.items()})
    checks["classification"] = all(
        util.find_spec(m) is not None for m in ("onnxruntime", "tokenizers")
    )
    checks["clip_model"] = False
    checks["cv-enhanced"] = False
    if all(checks[name] for name in _REQUIRED):
        from flashgaze.core import cv_engine as cv
        from flashgaze.core.classification import model_files

        checks["clip_model"] = all(f.is_file() for f in model_files())

        # _resolve_model_pair 在显式允许下载时会联网。这里只查看本地文件。
        checks["cv-enhanced"] = cv._BRISQUE_API is not None and bool(
            cv._existing_model_pair(cv._BRISQUE_MODEL_DIR)
            or cv._existing_model_pair(cv._BRISQUE_CACHE_DIR)
        )
    return checks


def check_environment(
    config: Config | None = None,
    *,
    images: list[str] | None = None,
    deferred: list[str] | None = None,
    warnings: list[str] | None = None,
    check_vlm: bool = True,
    cli_outputs: bool = False,
) -> dict[str, Any]:
    """只检查所选操作的前提。None 表示不涉及评分配置或图片扫描。"""
    checks = _capabilities()
    pending = list(deferred or ())
    alerts = list(warnings or ())
    details: dict[str, Any] = {"checks": checks, "warnings": alerts, "deferred": pending}
    report = response(summary={"total": len(images)} if images is not None else {}, details=details)

    def reject(code: ExitCode, message: str, kind: str) -> dict[str, Any]:
        result = failure(code, message, kind)
        result["details"].update(details)
        return result

    missing = [name for name in _REQUIRED if not checks[name]]
    if missing:
        return reject(
            ExitCode.CONFIG_ERROR, f"缺少基础依赖 {', '.join(missing)}", "missing_dependency"
        )
    if images == []:
        return reject(ExitCode.NO_IMAGES, "目录无效或无支持图片", "no_images")
    if config is None:
        return report

    # 只输出非敏感的有效选项，可观察到 build_config 对越界值的回退或钳制。
    details["effective"] = {
        "top": config.top,
        "threshold": config.threshold,
        "workers": config.workers,
        "no_vlm": config.no_vlm,
        "vlm_provider": config.vlm_provider,
        "scene": config.scene,
    }
    if config.selection_mode:
        details["effective"].update(smart_select=config.smart_select, fill_top=True)
    if config.curation:
        details["effective"].update(
            balance=config.balance,
            classify=config.classify,
            group_people=config.group_people,
            detect_defects=config.detect_defects,
            personalize=config.personalize,
            preset=config.preset,
        )
    if check_vlm and not config.no_vlm:
        from flashgaze.core.vlm_client import _validate_api_base_static

        if "api_key_stdin" not in pending:
            checks["api_key"] = bool(config.api_key)
            if not config.api_key:
                return reject(
                    ExitCode.CONFIG_ERROR, f"未配置 {ENV_API_KEY}，也可禁用 VLM", "missing_api_key"
                )
        try:
            _validate_api_base_static(config.api_base)
        except (TypeError, ValueError, AttributeError):
            return reject(ExitCode.CONFIG_ERROR, "VLM 端点格式无效", "invalid_config")
        verdict = check_api_base(
            config.api_base,
            provider=config.vlm_provider,
            allow_private_targets=config.allow_private_targets,
            allowlist=config.api_base_allowlist,
            allow_untrusted=config.allow_untrusted_api_base,
        )
        if not verdict.trusted:
            alerts.append("api_base")
        pending.append("vlm_request")
    if config.enable_plugins:
        pending.append("plugins")
    for extra, enabled in (
        ("cv-enhanced", config.enable_noise),
        ("dedup", config.dedup and not config.selection_mode),
        ("portrait", config.enable_portrait or config.smart_select),
        ("classification", config.classify and config.no_vlm),
        ("clip_model", config.classify and config.no_vlm),
        ("heic", any(Path(p).suffix.lower() in {".heic", ".heif"} for p in images or ())),
    ):
        if enabled and not checks[extra]:
            alerts.append(extra)
    if cli_outputs:
        for extra, enabled in (("exif", config.exif), ("xlsx", config.output_xlsx)):
            if enabled and not checks[extra]:
                return reject(ExitCode.CONFIG_ERROR, f"缺少可选依赖 {extra}", "missing_dependency")
    return report
