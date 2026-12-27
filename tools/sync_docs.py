"""Refresh bilingual reference tables and the standalone reference from the CLI contract."""

from __future__ import annotations

import argparse
import json
import re
import sys
from importlib import import_module
from pathlib import Path
from typing import Any

from flashgaze import defaults
from flashgaze.cli.contract import build_contract
from tools.managed_text import replace_block, sync_text

ROOT = Path(__file__).resolve().parents[1]
OUTPUTS = ("README.md", "docs/standalone.md", "使用指南.md", "AGENTS.md")
DEV_EXTRAS = ("mcp", "gui", "exif", "heic", "xlsx")
Copy = dict[str, dict[str, str]]


def _require_keys(label: str, expected: set[str], actual: set[str]) -> None:
    if expected != actual:
        raise ValueError(f"{label} keys differ: {sorted(expected ^ actual)}")


def _table(header: str, rows: list[str]) -> str:
    rule = "|---" * (header.count("|") - 1) + "|"
    return "\n".join([header, rule, *rows])


def _install(*extras: str) -> str:
    target = f'".[{",".join(extras)}]"' if extras else "."
    return "python -m pip install -e " + target


def _commands(*lines: str) -> str:
    return "\n".join(("```bash", *lines, "```"))


def _substitute_default(match: re.Match[str]) -> str:
    return str(getattr(defaults, match.group(1)))


def _command_tables(cli: dict[str, Any], copy: Copy, lang: str) -> dict[str, str]:
    commands = {k: v["inputSchema"]["properties"] for k, v in cli["commands"].items()}
    _require_keys(
        "commands", {"score", "cleanup", "restore", "review", "preferences"}, set(commands)
    )
    expected = {k for props in commands.values() for k in props}
    overrides = {k for k in copy if "." in k}
    _require_keys("options", expected | {"contract", "preflight"}, set(copy) - overrides)
    for override in overrides:
        command, key = override.split(".", 1)
        if key not in commands[command]:
            raise ValueError(f"Unknown option override: {override}")

    zh = lang == "zh"
    tables = {}
    for command, props in commands.items():
        rows: list[str] = []
        if command == "score":
            for mode in ("contract", "preflight"):
                rows.append(f"| `{cli[mode]}` | {copy[mode][lang]} |")
        for key, spec in props.items():
            override = f"{command}.{key}"
            if command == "cleanup" and key in commands["score"] and override not in copy:
                if commands["score"][key]["x-flags"] != spec["x-flags"]:
                    raise ValueError(f"shared flags changed for {key}")
                continue
            fields = copy[key]
            description = copy.get(override, fields)[lang]
            description = re.sub(r"\{([A-Z_]+)\}", _substitute_default, description)
            flags = spec["x-flags"]
            arg = fields.get("arg", "")
            if flags and bool(arg) == (spec["type"] == "boolean"):
                raise ValueError(f"argument arity changed for {command}.{key}")
            names = [f"`{(flag + ' ' + arg).strip()}`" for flag in flags]
            label = " / ".join(names) if flags else f"`{key.upper()}`"
            rows.append(f"| {label} | {description} |")
        header = "| 参数 | 说明 |" if zh else "| Argument | Description |"
        tables[command] = _table(header, rows)
    return tables


def _environment(specs: dict[str, Any], copy: Copy, lang: str) -> str:
    names = {key: getattr(defaults, key) for key in copy}
    _require_keys("environment", set(specs), set(names.values()))
    rows = []
    for key, name in names.items():
        default = specs[name]["default"]
        if isinstance(default, (tuple, list)):
            value = ", ".join(f"`{host}`" for host in default)
        elif default is None:
            value = "—"
        elif isinstance(default, str):
            value = f"`{default}`"
        else:
            value = f"`{json.dumps(default, ensure_ascii=False)}`"
        rows.append(f"| `{name}` | {copy[key][lang]} | {value} |")
    header = "| 变量 | 说明 | 默认值 |" if lang == "zh" else "| Variable | Description | Default |"
    return _table(header, rows)


def _codes(codes: dict[str, int], copy: Copy, lang: str, *, standalone: bool = False) -> str:
    _require_keys("exit codes", set(codes), set(copy))
    rows = []
    for key, value in codes.items():
        number = str(value) if standalone else f"`{value}`"
        rows.append(f"| {number} | {copy[key][lang]} |")
    return _table("| 码 | 含义 |" if lang == "zh" else "| Code | Meaning |", rows)


def _extras(copy: Copy, lang: str) -> str:
    rows = []
    for name, fields in copy.items():
        enable = fields["enable"] or ("按需启用" if lang == "zh" else "As needed")
        rows.append(f"| `{name}` | `{_install(name)}` | {enable} | {fields[lang]} |")
    header = (
        "| 扩展 | 安装 | 启用 | 功能 |"
        if lang == "zh"
        else "| Extra | Install | Enable | Purpose |"
    )
    return _table(header, rows)


def _check_packaging(copy: Copy) -> None:
    # Python 3.10 uses the TOML parser installed with coverage[toml].
    toml = import_module("tomllib" if sys.version_info >= (3, 11) else "tomli")
    project = toml.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    extras = project["optional-dependencies"]
    _require_keys("optional dependencies", set(extras), set(copy))
    missing = set(DEV_EXTRAS) - set(extras)
    if missing:
        raise ValueError(f"unknown development extras: {sorted(missing)}")
    combined = {
        req
        for name, deps in extras.items()
        if name not in {"mcp", "portrait", "all"}
        for req in deps
    }
    _require_keys("all extra", combined, set(extras["all"]))


def sync(root: Path, *, write: bool) -> list[str]:
    copy = json.loads((ROOT / "docs/reference.json").read_text(encoding="utf-8"))
    _check_packaging(copy["extras"])
    contract = build_contract()
    readme, standalone, guide, agents = OUTPUTS
    docs = {name: (root / name).read_text(encoding="utf-8") for name in OUTPUTS}
    dev_install = f"{_install()} -r requirements-dev.txt"
    dev = _commands(f"{_install(*DEV_EXTRAS)} -r requirements-dev.txt", "python -m tools.verify")
    examples = {
        "verify": dev,
        "launch": _commands(_install("gui"), "flashgaze-webui"),
        "browsers": _commands(
            f"{_install('gui', 'xlsx')} -r requirements-dev.txt -r requirements-e2e.txt",
            "python -m playwright install chromium firefox",
        ),
        "bench": _commands(
            dev_install,
            'python -m pytest benchmarks/ -m "not bench_full" --benchmark-disable-gc --benchmark-autosave',
        ),
        "typecheck": _commands(dev_install, "python -m mypy", "python -m mypy --platform win32"),
    }
    for lang in ("en", "zh"):
        blocks = _command_tables(contract["cli"], copy["cli"], lang)
        blocks["environment"] = _environment(contract["environment"], copy["environment"], lang)
        blocks["extras"] = _extras(copy["extras"], lang)
        blocks["install"] = _commands(
            "git clone https://github.com/QianQianLuLu1/FlashGaze.git", "cd FlashGaze", _install()
        )
        for filename in [readme, standalone] if lang == "zh" else [readme]:
            blocks["exit-codes"] = _codes(
                contract["exit_codes"], copy["exit_codes"], lang, standalone=filename == standalone
            )
            for key, body in blocks.items():
                docs[filename] = replace_block(docs[filename], f"{key}-{lang}", body)
        for key, body in examples.items():
            docs[readme] = replace_block(docs[readme], f"{key}-{lang}", body)
    docs[guide] = replace_block(
        docs[guide], "install", f"   ```bash\n   {_install()}\n   ```", prefix="   <!-- "
    )
    docs[agents] = replace_block(docs[agents], "verify", dev)
    return [name for name, text in docs.items() if sync_text(root / name, text, write=write)]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--write", action="store_true")
    args = parser.parse_args()
    try:
        drift = sync(ROOT, write=args.write)
        if drift and not args.write:
            raise ValueError(f"stale {', '.join(drift)}. Run python -m tools.sync_docs --write")
    except (OSError, KeyError, ValueError) as exc:
        print(f"reference: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
