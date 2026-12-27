"""Build a reproducible, host-neutral skill from an explicit list of local tools."""

from __future__ import annotations

import argparse
import ast
import hashlib
import re
import zipfile
from pathlib import Path
from types import MappingProxyType

from flashgaze import __version__, defaults

ROOT = Path(__file__).resolve().parents[1]
SOURCES = (
    "__init__",
    "cli/__init__",
    "cli/harness",
    "models/__init__",
    "models/schemas",
    "core/__init__",
    "core/album",
    "core/annotations",
    "core/checkpoints",
    "core/cleanup",
    "core/deliver",
    "core/exporter",
    "core/photo_quality",
    "core/preferences",
    "core/presets",
    "core/quotas",
    "core/response",
    "core/review",
    "core/selection",
    "core/smart_selection",
    "core/technical",
    "utils/__init__",
    "utils/atomic_write",
    "utils/image_io",
    "utils/jsonl_log",
    "utils/logging",
    "utils/optional",
    "utils/paths",
    "utils/writer_lock",
)
COMMON = (
    "LICENSE",
    "SKILL.md",
    "scripts/install.py",
    "scripts/fg.py",
    "references/vision.md",
    "references/selection.md",
    "references/editing.md",
    "references/delivery.md",
)

# Keep the shared file and review formats. The Skill never builds the CLI's service config.
LOCAL_FIELDS = {
    "directory",
    "top",
    "threshold",
    "no_vlm",
    "dedup_threshold",
    "export",
    "move",
    "smart_select",
    "fill_top",
    "balance",
    "classify",
    "group_people",
    "personalize",
    "preset",
}
STANDALONE_ONLY = {
    "models/schemas": {"CVResult", "PortraitResult", "VLMResult"},
    "core/cleanup": {
        "make_scorer",
        "exclusion_dirs",
        "_score_or_raise",
        "_validate_trusted_scores",
        "_resolve_scored",
        "_reselect",
        "run_cleanup",
    },
    "core/exporter": {"write_manifest", "_write_json", "_write_csv"},
    "core/preferences": {"preference_response"},
    "core/review": {"review_response"},
    "core/smart_selection": {"try_frame"},
}


def _local_source(module: str, source: str) -> str:
    """Omit standalone entry points and optional imports. Retain the shared algorithms."""
    if module not in STANDALONE_ONLY:
        return source
    tree = ast.parse(source)
    omitted = STANDALONE_ONLY[module]
    found: set[str] = set()
    for node in ast.walk(tree):
        if not isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef)):
            continue
        if isinstance(node, ast.ClassDef) and node.name == "Config":
            node.body = [
                s
                for s in node.body
                if (
                    isinstance(s, ast.AnnAssign)
                    and isinstance(s.target, ast.Name)
                    and s.target.id in LOCAL_FIELDS
                )
                or (isinstance(s, ast.FunctionDef) and s.name == "selection_mode")
            ]
            if len(node.body) != len(LOCAL_FIELDS) + 1:
                raise ValueError("本地选片配置字段不完整")
            continue
        kept = []
        for stmt in node.body:
            if isinstance(stmt, (ast.ClassDef, ast.FunctionDef)) and stmt.name in omitted:
                found.add(stmt.name)
                continue
            if isinstance(stmt, ast.If) and not stmt.orelse:
                if isinstance(stmt.test, ast.Name) and stmt.test.id == "TYPE_CHECKING":
                    continue
                if module == "core/smart_selection" and ast.unparse(stmt.test) in {
                    "smart",
                    "config.classify",
                    "config.group_people",
                }:
                    continue
            kept.append(stmt)
        node.body = kept
    if omitted != found:
        raise ValueError(f"独立程序入口有改动，请更新打包清单：{module} {omitted - found}")
    return ast.unparse(tree) + "\n"


def _constants(names: set[str]) -> bytes:
    """Populate shared schema defaults without carrying service addresses or model choices."""
    lines = [
        '"""本地工具常量，由 tools.package_skill 从共享配置声明生成。"""',
        "from types import MappingProxyType",
        "",
    ]
    for name in sorted(names):
        if name.startswith(("DEFAULT_API_", "DEFAULT_MODEL", "DEFAULT_VLM_")):
            raise ValueError(f"技能包引用了推理配置：{name}")
        value = getattr(defaults, name)
        if isinstance(value, MappingProxyType):
            lines.append(f"{name} = MappingProxyType({dict(value)!r})")
        else:
            lines.append(f"{name} = {value!r}")
    return ("\n".join(lines) + "\n").encode()


def files() -> dict[str, bytes]:
    """Include only files needed at runtime. Never walk the repository or the local environment."""
    payload = {name: (ROOT / name).read_text("utf-8").encode() for name in COMMON}
    skill = payload["SKILL.md"].decode()
    if f'version: "{__version__}"' not in skill:
        raise ValueError("SKILL.md 版本与程序不一致")
    for ref in re.findall(r"\]\(((?:references|scripts)/[^)]+)\)", skill):
        if ref not in payload:
            raise ValueError(f"缺少技能引用：{ref}")
    names: set[str] = set()
    for module in SOURCES:
        source = f"flashgaze/{module}.py"
        data = _local_source(module, (ROOT / source).read_text("utf-8"))
        payload["scripts/" + source] = data.encode()
        for node in ast.walk(ast.parse(data)):
            if isinstance(node, ast.ImportFrom) and node.module == "flashgaze.defaults":
                names.update(alias.name for alias in node.names)
            if (
                isinstance(node, ast.Attribute)
                and isinstance(node.value, ast.Name)
                and node.value.id == "defaults"
            ):
                names.add(node.attr)
    payload["scripts/flashgaze/defaults.py"] = _constants(names)
    for name, content in payload.items():
        if name.endswith(".py"):
            tree = ast.parse(content, filename=name, feature_version=(3, 10))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    modules = [item.name for item in node.names]
                elif isinstance(node, ast.ImportFrom):
                    modules = [node.module or ""]
                else:
                    continue
                for item in modules:
                    if item.startswith("flashgaze."):
                        prefix = "scripts/" + item.replace(".", "/")
                        if prefix + ".py" not in payload and prefix + "/__init__.py" not in payload:
                            raise ValueError(f"{name} 引用了包外模块 {item}")
                if any(
                    item.split(".")[0]
                    in {
                        "requests",
                        "http",
                        "urllib",
                        "socket",
                        "litellm",
                        "onnxruntime",
                        "face_recognition",
                        "openai",
                        "anthropic",
                    }
                    for item in modules
                ):
                    raise ValueError(f"{name} 含网络或模型依赖")
    return payload


def build(directory: Path) -> Path:
    contents = files()
    directory.mkdir(parents=True, exist_ok=True)
    archive = directory / f"flashgaze-{__version__}.zip"
    with zipfile.ZipFile(archive, "w") as out:
        for name, data in sorted(contents.items()):
            info = zipfile.ZipInfo("flashgaze/" + name)
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            out.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    with zipfile.ZipFile(archive) as check:
        if check.testzip() is not None or len(check.namelist()) != len(contents):
            raise ValueError("技能包校验失败")
    return archive


def checksums(directory: Path) -> Path:
    """Consider only this version's user-facing deliverables."""
    target = directory / f"SHA256SUMS-{__version__}.txt"
    entries = []
    for file in sorted(directory.iterdir()):
        if (
            file.is_file()
            and file.name.lower().startswith(f"flashgaze-{__version__}")
            and file.suffix.lower() in (".zip", ".md", ".whl")
        ):
            entries.append(f"{hashlib.sha256(file.read_bytes()).hexdigest()}  {file.name}\n")
    target.write_text("".join(entries), encoding="utf-8", newline="\n")
    return target


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "dist")
    destination = parser.parse_args().out
    print(build(destination))
    print(checksums(destination))
