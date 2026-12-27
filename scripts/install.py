"""FlashGaze 本地工具的隔离安装和离线自检。只在明确安装时调用 pip。"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import venv
from importlib import import_module
from pathlib import Path
from typing import Any

PACKAGES = {
    "PIL": ("Pillow>=10.0,<14", (10, 0), (14, 0)),
    "numpy": ("numpy>=1.24,<2.3", (1, 24), (2, 3)),
    "cv2": ("opencv-python-headless>=4.8,<6", (4, 8), (6, 0)),
}
EXTRA = "pillow-heif>=0.15,<2"


def default_home() -> Path:
    return (
        Path.home().resolve()
        / ".flashgaze"
        / "envs"
        / f"local-{sys.version_info.major}{sys.version_info.minor}"
    )


def interpreter(home: Path) -> Path:
    return home / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


def check() -> dict[str, Any]:
    found: dict[str, str | None] = {}
    missing = []
    for module, (requirement, lower, upper) in PACKAGES.items():
        try:
            version = str(import_module(module).__version__)
            found[module] = version
            current = tuple(int(x) for x in version.split(".")[:2])
            if not lower <= current < upper:
                missing.append(requirement)
        except (ImportError, OSError, ValueError, AttributeError, RuntimeError):
            missing.append(requirement)
            found[module] = None
    try:
        import_module("pillow_heif")
    except (ImportError, RuntimeError, OSError):
        heic = False
    else:
        heic = True
    return {
        "ready": not missing and sys.version_info >= (3, 10),
        "python": sys.executable,
        "packages": found,
        "missing": missing,
        "heic": heic,
        "vision": "harness",
        "local_model_required": False,
        "api_key_required": False,
    }


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description="安装 FlashGaze 图片处理依赖或离线检查当前环境")
    p.add_argument("--check", action="store_true", help="检查当前 Python，不安装或联网")
    p.add_argument("--env", type=Path, default=default_home(), help="隔离环境路径")
    p.add_argument("--heic", action="store_true", help="同时支持 HEIC 与 HEIF")
    p.add_argument("--offline", type=Path, help="只从指定的本地 wheel 目录安装")
    args = p.parse_args()
    if sys.version_info < (3, 10):  # noqa: UP036 — 安装前用户可能尚未满足最低版本
        p.error("FlashGaze 需要 Python 3.10 或更高版本")
    if args.check:
        report = check()
        print(json.dumps(report, ensure_ascii=False))
        return 0 if report["ready"] and (not args.heic or report["heic"]) else 1
    home = args.env.expanduser().absolute()
    python = interpreter(home)
    if home.resolve() != home or (home.exists() and not home.is_dir()):
        p.error("安装路径必须为普通目录")
    if home.exists() and any(home.iterdir()) and not (home / "pyvenv.cfg").is_file():
        p.error("请使用空目录或已有的隔离环境")
    if not python.is_file():
        venv.EnvBuilder(with_pip=True, clear=False).create(home)
    options = (
        ["--no-index", "--find-links", str(args.offline.resolve(strict=True))]
        if args.offline
        else []
    )
    deps = [spec[0] for spec in PACKAGES.values()]
    if args.heic:
        deps.append(EXTRA)
    subprocess.run(
        [
            str(python),
            "-I",
            "-m",
            "pip",
            "--disable-pip-version-check",
            "install",
            "--only-binary=:all:",
            *options,
            *deps,
        ],
        check=True,
    )
    return subprocess.call(
        [
            str(python),
            "-I",
            str(Path(__file__).resolve()),
            "--check",
            *(["--heic"] if args.heic else []),
        ]
    )


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, subprocess.CalledProcessError) as exc:
        sys.exit(f"安装未完成。可使用 --offline 指向本地 wheel 目录。{exc}")
