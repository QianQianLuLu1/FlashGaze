"""单一宿主入口。优先装载同一技能目录中的受控文件，不依赖 PATH 上的独立程序。"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path


def launch() -> int:
    here = Path(__file__).resolve().parent
    sys.path.insert(0, str(here))
    from install import check, default_home, interpreter

    if sys.version_info < (3, 10):  # noqa: UP036 — 无包管理器时也要给出可读提示
        sys.exit("请使用 Python 3.10 或更高版本")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    # 显式创建的隔离环境可从系统 Python 复用。调用方已激活的环境优先。
    home = default_home()
    py = interpreter(home)
    status = check()
    if (
        (sys.prefix == sys.base_prefix or not status["ready"])
        and Path(sys.prefix).resolve() != home
        and py.is_file()
        and (home / "pyvenv.cfg").is_file()
    ):
        return subprocess.call([str(py), "-I", str(Path(__file__).resolve()), *sys.argv[1:]])
    if sys.argv[1:] == ["--check"] or not status["ready"]:
        print(json.dumps(status, ensure_ascii=False))
        return 0 if status["ready"] else 1
    root = here if (here / "flashgaze").is_dir() else here.parent
    if not (root / "flashgaze" / "cli" / "harness.py").is_file():
        sys.exit("技能包不完整，请保留 scripts 目录中的全部工具")
    sys.path.insert(0, str(root))
    from flashgaze.cli.harness import main

    return main()


if __name__ == "__main__":
    sys.exit(launch())
