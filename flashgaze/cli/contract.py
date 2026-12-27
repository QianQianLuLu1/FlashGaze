"""从实际参数声明和模型生成离线调用契约。生成过程不装配本机配置。"""

from __future__ import annotations

import argparse
from collections.abc import Mapping
from dataclasses import fields
from itertools import combinations
from typing import Any, get_args, get_origin, get_type_hints

from flashgaze import __version__, defaults
from flashgaze.cli.parser import _TASK_FORBIDDEN, _TASK_QUERY_ALLOWED, CLIParser
from flashgaze.core.preflight import NEXT_ACTIONS, advice
from flashgaze.models.options import ENTRY_CLI, ENTRY_MCP, knobs_for
from flashgaze.models.schemas import (
    MANIFEST_COLUMNS,
    REVIEW_ONLY_FIELDS,
    SELECTION_COLUMNS,
    Config,
    ExitCode,
    ImageScore,
    SelectionScore,
)
from flashgaze.utils.config import _BOOL_TRUE_LITERALS, _WEIGHT_KEYS_ALL, _WEIGHT_KEYS_REQUIRED

_SCHEMA = "https://json-schema.org/draft/2020-12/schema"
_TYPES = {str: "string", int: "integer", float: "number", bool: "boolean", type(None): "null"}
_FIELDS = ("status", "code", "message", "summary", "images", "details")


def _weights_schema() -> dict[str, Any]:
    return {
        "type": "object",
        "required": list(_WEIGHT_KEYS_REQUIRED),
        "properties": {key: {"type": "number", "minimum": 0} for key in _WEIGHT_KEYS_ALL},
        "anyOf": [
            {"required": [key], "properties": {key: {"exclusiveMinimum": 0}}}
            for key in _WEIGHT_KEYS_ALL
        ],
    }


def _property(action: argparse.Action) -> dict[str, Any]:
    # 输入对象只描述显式提供的参数。未指定选项的解析器默认值与配置默认值分列。
    field: dict[str, Any] = {"x-flags": action.option_strings, "x-parser-default": action.default}
    if action.nargs == 0:
        field.update(type="boolean", const=True)
    else:
        field["type"] = _TYPES[action.type] if isinstance(action.type, type) else "string"
    if action.choices is not None:
        field["enum"] = list(action.choices)
    if action.dest in ("task", "task_status", "task_result", "review_id"):
        field["pattern"] = f"^{defaults.SCORE_TASK_ID_PATTERN}$"
    if action.dest in ("top", "task_retry_uncertain", "revision", "photo_id", "replace_with"):
        field["minimum"] = 1
    if action.dest == "threshold":
        field.update(minimum=0, maximum=100)
    if action.dest == "balance":
        field["pattern"] = r"^(date|scene|people)(,(date|scene|people))*$"
    if action.dest == "task_budget":
        field["exclusiveMinimum"] = 0
    if action.dest == "api_key":
        field["writeOnly"] = True
    if action.dest == "weights":
        field["contentMediaType"] = "application/json"
        field["contentSchema"] = _weights_schema()
    return field


def _command(name: str, parser: argparse.ArgumentParser) -> dict[str, Any]:
    props = {a.dest: _property(a) for a in parser._actions}
    schema: dict[str, Any] = {
        "$schema": _SCHEMA,
        "type": "object",
        "additionalProperties": False,
        "anyOf": [
            {"required": [a.dest for a in parser._actions if a.required]},
            {"required": ["help"]},
            {"required": ["version"]},
        ],
        "properties": props,
    }
    rules: list[dict[str, Any]] = [
        {"not": {"required": [a.dest, b.dest]}}
        for group in parser._mutually_exclusive_groups
        for a, b in combinations(group._group_actions, 2)
    ]
    if "api_key_file" in props:
        rules.append({"not": {"required": ["api_key", "api_key_file"]}})
    if name == "score":
        rules.append({"not": {"required": ["enable_vlm", "no_vlm"]}})
        schema["dependentRequired"] = {"task_budget": ["task"], "task_retry_uncertain": ["task"]}
        # 查询时仅允许展示参数。false schema 表示只要该属性出现就拒绝。
        query = {"properties": {k: False for k in props if k not in _TASK_QUERY_ALLOWED}}
        schema["dependentSchemas"] = {
            "review_id": {"properties": {"move": False, "exif": False}},
            "preset": {"properties": {"move": False, "exif": False}},
            "task_status": query,
            "task_result": query,
            "task": {
                "properties": {**dict.fromkeys(_TASK_FORBIDDEN, False), "workers": {"const": 1}}
            },
        }
        # 这些开关也可能由配置文件提供，不能在未装配的参数对象上直接拒绝。
        schema["x-requires-effective"] = {
            "output_path": "output_json",
            "csv_output_path": "output_csv",
            "xlsx_output_path": "output_xlsx",
            "move": "export",
            "export_dir": "export",
        }
        schema["x-requires-force"] = {"exif": True, "exif_backup": False}
    if name == "review":
        for action in defaults.REVIEW_ACTIONS:
            required = [] if action == "show" else ["revision"]
            allowed = {"revision"}
            if action in ("keep", "exclude", "swap"):
                required.append("photo_id")
            if action == "swap":
                required.append("replace_with")
            if action == "export":
                allowed.add("dest_dir")
            forbidden = {"photo_id", "replace_with", "dest_dir"} - set(required) - allowed
            rules.append(
                {
                    "if": {
                        "properties": {"action": {"const": action}},
                        "required": [] if action == "show" else ["action"],
                    },
                    "then": {
                        "required": required,
                        "properties": dict.fromkeys(sorted(forbidden), False),
                    },
                }
            )
    if name == "cleanup":
        schema["dependentRequired"] = {
            "force": ["confirm_fingerprint"],
            "no_recycle": ["force"],
            "output_path": ["output_json"],
        }
        props["confirm_fingerprint"]["minLength"] = 1
    if rules:
        schema["allOf"] = rules
    return {"inputSchema": schema}


def _environment(config: Config) -> dict[str, Any]:
    # 仅 timeout 名称与 Config 字段不同。文件、插件、扫描与模型开关由各自模块消费。
    result: dict[str, Any] = {}
    special = {
        defaults.ENV_CONFIG_FILE: ("path", None),
        defaults.ENV_MCP_ALLOWED_ROOTS: ("comma_separated_paths", "cwd"),
        defaults.ENV_USER_PLUGINS: ("boolean", False),
        defaults.ENV_BRISQUE_ALLOW_DOWNLOAD: ("boolean", False),
        defaults.ENV_MAX_IMAGE_PIXELS: ("integer", defaults.MAX_IMAGE_PIXELS),
    }
    for key, name in vars(defaults).items():
        if not key.startswith("ENV_"):
            continue
        if name in special:
            encoding, default = special[name]
            result[name] = {"encoding": encoding, "default": default}
            if encoding == "boolean":
                result[name]["true_values"] = sorted(_BOOL_TRUE_LITERALS)
            continue
        dest = "timeout_sec" if name == defaults.ENV_TIMEOUT else key[4:].lower()
        value = getattr(config, dest)
        if dest == "dedup_threshold":
            value = defaults.DEFAULT_DEDUP_THRESHOLD
        if isinstance(value, Mapping):
            value = dict(value)
            encoding = "json"
        elif isinstance(value, tuple):
            encoding = "comma_separated_hosts"
        else:
            encoding = _TYPES[type(value)] if value is not None else "string"
        spec: dict[str, Any] = {"field": dest, "encoding": encoding, "default": value}
        if name == defaults.ENV_API_KEY:
            spec["sensitive"] = True
        if name in (defaults.ENV_ALLOW_PRIVATE_TARGETS, defaults.ENV_ALLOW_UNTRUSTED_API_BASE):
            spec.update(true_values=sorted(_BOOL_TRUE_LITERALS), false_is_unset=True)
        if name == defaults.ENV_WEIGHTS:
            spec["contentSchema"] = _weights_schema()
        if dest == "vlm_provider":
            spec["enum"] = list(defaults.SUPPORTED_VLM_PROVIDERS)
        if dest == "scene":
            spec["enum"] = list(defaults.SUPPORTED_SCENES)
        result[name] = spec
    return result


def _image_schema(model: type[ImageScore] = ImageScore) -> dict[str, Any]:
    properties: dict[str, Any] = {}
    for name, annotation in get_type_hints(model).items():
        if name in REVIEW_ONLY_FIELDS:
            continue
        args = get_args(annotation)
        if get_origin(annotation) is list:
            properties[name] = {"type": "array", "items": {"type": _TYPES[args[0]]}}
            continue
        properties[name] = {"type": [_TYPES[a] for a in args] if args else _TYPES[annotation]}
    properties["vlm_reason"]["maxLength"] = defaults.VLM_REASON_MAX_CHARS
    return {
        "$schema": _SCHEMA,
        "type": "object",
        "properties": properties,
        "required": list(properties),
    }


def _image_state(**conditions: Any) -> dict[str, Any]:
    """以标准 Schema 表达可观测字段条件，避免把「非空」当成字面量。"""
    return {
        "$schema": _SCHEMA,
        "type": "object",
        "required": list(conditions),
        "properties": {
            field: value if isinstance(value, dict) else {"const": value}
            for field, value in conditions.items()
        },
    }


def build_contract() -> dict[str, Any]:
    """相同版本下 CLI 与 MCP 资源返回同一对象，不依赖 MCP extra。"""
    parser = CLIParser().parser
    sub = next(a for a in parser._actions if isinstance(a, argparse._SubParsersAction))
    config = Config(directory="")
    commands = {name: _command(name, p) for name, p in sub.choices.items()}
    nonempty = {"type": "string", "minLength": 1}
    return {
        "contract_version": 1,
        "version": __version__,
        "cli": {
            "commands": commands,
            "default_command": "score",
            "contract": "--contract",
            "preflight": "--check",
            "stderr": ["logs", "progress", "usage_errors"],
            "stdout": {
                "help": "text",
                "version": "text",
                "score": {"default": "empty", "output_json": "json", "also_with_output_path": True},
                "cleanup": {
                    "default": "text",
                    "output_json": "json",
                    "output_path": "file",
                    "file_write_failure": "json",
                },
                "restore": {"default": "text", "output_json": "json", "dry_run": False},
                "review": "json",
                "preferences": "json",
                "task": "json",
                "--contract": "json",
                "--check": "json",
            },
            "report_code_is_process_exit_code": False,
            "report_possible_on_nonzero_exit": {
                "score": [
                    ExitCode.PARAM_ERROR,
                    ExitCode.EXPORT_ERROR,
                    ExitCode.CONFIG_ERROR,
                    ExitCode.EXIF_ERROR,
                ],
                "review": [ExitCode.PARAM_ERROR, ExitCode.EXPORT_ERROR, ExitCode.CONFIG_ERROR],
                "preferences": [ExitCode.PARAM_ERROR, ExitCode.EXPORT_ERROR, ExitCode.CONFIG_ERROR],
                "cleanup": [ExitCode.PARAM_ERROR, ExitCode.EXPORT_ERROR, ExitCode.CONFIG_ERROR],
                "restore": [ExitCode.PARAM_ERROR, ExitCode.EXPORT_ERROR, ExitCode.CONFIG_ERROR],
            },
            "report_fields": {
                "score": ["status", "code", "summary", "images"],
                "cleanup": [
                    "summary",
                    "pending_delete",
                    "protected",
                    "deleted",
                    "delete_audit",
                    "blocked",
                    "unevaluated",
                    "kept",
                ],
                "restore": ["summary", "restored", "failed"],
                "review": list(_FIELDS),
                "preferences": list(_FIELDS),
                "diagnostic": list(_FIELDS),
            },
            "score_partial_failures": {
                "summary.export_failed": ExitCode.EXPORT_ERROR,
                "summary.exif_failed": ExitCode.EXIF_ERROR,
            },
            "partial_failure_priority": [ExitCode.EXPORT_ERROR, ExitCode.EXIF_ERROR],
            "knobs": sorted(knobs_for(ENTRY_CLI)),
        },
        "mcp": {
            "inputSchema": "tools/list",
            "contract": "flashgaze://contract",
            "preflight": "check_invocation",
            "result": "json_string",
            "fields": list(_FIELDS),
            "status": {
                "success": [ExitCode.SUCCESS],
                "blocked": [ExitCode.PARAM_ERROR],
                "partial": [ExitCode.EXPORT_ERROR],
                "error": [
                    ExitCode.PARAM_ERROR,
                    ExitCode.NO_IMAGES,
                    ExitCode.IMAGE_ERROR,
                    ExitCode.EXPORT_ERROR,
                    ExitCode.CONFIG_ERROR,
                    ExitCode.INTERNAL_ERROR,
                ],
            },
            "knobs": sorted(knobs_for(ENTRY_MCP)),
            "tools": {
                "score_images": {
                    "input": "directory",
                    "allowed_roots": defaults.ENV_MCP_ALLOWED_ROOTS,
                },
                "score_uploaded_images": {"input": "image_paths", "skipped": "details.skipped"},
                "score_single_image": {"input": "image_path", "selected": 0},
                "export_selected_images": {
                    "input": "directory",
                    "allowed_roots": defaults.ENV_MCP_ALLOWED_ROOTS,
                    "dest_dir": defaults.DEFAULT_EXPORT_DIR,
                    "failed": "summary.export_failed",
                },
                "cleanup_workspace_images": {
                    "input": "workspace",
                    "dry_run": True,
                    "failed": "summary.delete_failures",
                    "restore_root_warning": defaults.ENV_MCP_ALLOWED_ROOTS,
                },
                "restore_workspace_images": {
                    "input": "manifest",
                    "dry_run": True,
                    "failed": "summary.failed",
                },
                "review_selection": {
                    "input": ["directory", "review_id"],
                    "actions": list(defaults.REVIEW_ACTIONS),
                    "allowed_roots": defaults.ENV_MCP_ALLOWED_ROOTS,
                    "export": "copy",
                    "requires_revision_except": "show",
                },
                "manage_preferences": {
                    "input": "action",
                    "actions": list(defaults.PREFERENCE_ACTIONS),
                },
                "check_invocation": {"input": ["tool", "arguments"]},
            },
            "reuse": {
                "scored": "images",
                "trust_scored": False,
                "requires_one_of": ["no_vlm", "api_key"],
                "reselect_by": ["threshold", "top", "deduped"],
                "scored_source": ["engine", "caller", "engine_with_caller_errors"],
            },
        },
        "exit_codes": {code.name: int(code) for code in ExitCode},
        "reserved_exit_codes": [ExitCode.API_FAILURE],
        "preflight": {
            "fields": list(_FIELDS),
            "capabilities": "details.checks",
            "effective_options": "details.effective",
            "warnings": "details.warnings",
            "unchecked_until_execution": "details.deferred",
            "executes_operation": False,
            "reads_stdin": False,
            "contacts_vlm": False,
        },
        "diagnostics": {kind: advice(kind) for kind in NEXT_ACTIONS},
        "environment": _environment(config),
        "config": {
            "precedence": [
                "arguments",
                "environment",
                "--config-file",
                defaults.ENV_CONFIG_FILE,
                "defaults",
            ],
            "defaults": {
                f.name: dict(config.weights) if f.name == "weights" else getattr(config, f.name)
                for f in fields(config)
                if f.name != "directory"
            },
            "extensions": list(defaults.SUPPORTED_EXTENSIONS),
            "threshold_overrides_top": True,
            "selection_modes": {
                "smart_select": "burst_best",
                "fill_top": "unique_top",
                "threshold_overrides_top": False,
                "local_default": True,
            },
        },
        "image": _image_schema(),
        "selection_image": _image_schema(SelectionScore),
        "manifest_columns": list(MANIFEST_COLUMNS),
        "selection_columns": list(SELECTION_COLUMNS),
        "degradation": {
            "image": {
                "image_error": _image_state(error=nonempty, selected=False),
                "vlm_disabled": _image_state(error=None, vlm_applied=False, vlm_error=""),
                "vlm_failed": _image_state(
                    error=None, vlm_applied=False, vlm_error=nonempty, vlm_adjustment=0
                ),
                "vlm_applied": _image_state(error=None, vlm_applied=True, vlm_error=""),
            },
            "cleanup_counts": ["summary.vlm_applied", "summary.vlm_degraded"],
            "phase1_timeout": "summary.phase1_timeout",
        },
        "cleanup": {
            "dry_run": True,
            "recycle": True,
            "guard": {
                "ratio_gt": defaults.CLEANUP_MAX_DELETE_RATIO,
                "denominator": "scoreable",
                "min_total": defaults.CLEANUP_GUARD_MIN_SAMPLE,
                "cli_min_total_option": "cleanup_guard_min_sample",
            },
            "preview": {"cli": "pending_delete", "mcp": "details.deleted_files"},
            "force": {
                "requires": "confirm_fingerprint",
                "cli_includes_preview": True,
                "mcp_includes_preview": False,
                "source": "summary.fingerprint",
                "review_required": True,
                "blocked": ["summary.force_required", "summary.confirm_required"],
            },
            "cli_no_recycle_requires_force": True,
            "mcp_recycle_false_requires_force": False,
            "restore": {
                "manifest": "summary.delete_manifest",
                "mcp_manifest_glob": f"{defaults.DELETE_MANIFEST_PREFIX}*.jsonl",
                "recycle_directory": defaults.CLEANUP_RECYCLE_DIR_NAME,
                "requires_recycle": True,
                "audit_failed": "summary.audit_failed",
                "mcp_allowed_roots": defaults.ENV_MCP_ALLOWED_ROOTS,
            },
        },
        "task": {
            "state": ["running", "paused", "interrupted", "failed", "uncertain", "completed"],
            "exit_zero_guarantees_completed": False,
            "completed_task_result": "score",
            "partial_images_omit": ["selected", "deduped"],
            "uncertain": {
                "retryable": False,
                "requires_confirmation": True,
                "task_retry_uncertain": "uncertain_index",
            },
        },
    }
