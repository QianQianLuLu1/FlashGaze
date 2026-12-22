"""解析生产包源码的静态导入图，检查分层和环，分层见 docs/agent-context/architecture.md §2.5。

每个源文件只解析一次。所有导入位置（含函数内、TYPE_CHECKING）都计入。
包与其子模块同层，from X import y 在 y 为子模块时指向 X.y，否则指向 X。
"""

from __future__ import annotations

import ast
import sys
from dataclasses import dataclass
from importlib.util import resolve_name
from pathlib import Path

import pytest

from tests import REPO_ROOT

PKG_ROOT = REPO_ROOT / "flashgaze"

_LAYERS = {
    "defaults": 0,
    "models": 1,
    "utils": 2,
    "plugins": 3,
    "core": 4,
    "cli": 5,
    "webui": 5,
    "mcp_server": 5,
    "__main__": 5,
}


@dataclass(frozen=True)
class ImportEdge:
    """一条 flashgaze 内部 import 依赖边（含定位信息）。"""

    source: str
    source_file: Path
    target: str
    lineno: int


Graph = dict[str, list[ImportEdge]]


def _module_name(py: Path, root: Path) -> str:
    parts = py.relative_to(root.parent).with_suffix("").parts
    return ".".join(parts[:-1] if parts[-1] == "__init__" else parts)


def _layer_of(module: str) -> int:
    if module == "flashgaze":
        return 0
    name = module.split(".", 2)[1]
    assert name in _LAYERS, f"未知层：{module}，请在 _LAYERS 中明确其依赖方向"
    return _LAYERS[name]


def _build_graph(root: Path) -> Graph:
    files = sorted(py for py in root.rglob("*.py") if "__pycache__" not in py.parts)
    assert files, f"未发现 Python 源文件：{root}"
    sources = {_module_name(py, root): py for py in files}
    assert len(sources) == len(files), f"同名包与模块：{root}"
    graph: Graph = {}
    for source, py in sources.items():
        _layer_of(source)  # 即使文件没有依赖边，也不能绕过分层登记。
        tree = ast.parse(py.read_text(encoding="utf-8"), filename=str(py))
        relative = py.relative_to(root.parent)
        package_name = source if py.name == "__init__.py" else source.rpartition(".")[0]
        graph[source] = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                targets = [alias.name for alias in node.names]
            elif isinstance(node, ast.ImportFrom):
                try:
                    base = resolve_name("." * node.level + (node.module or ""), package_name)
                except ImportError as exc:
                    raise AssertionError(f"{relative}:{node.lineno} 相对导入越界") from exc
                targets = []
                for alias in node.names:
                    child = f"{base}.{alias.name}"
                    targets.append(child if child in sources else base)
            else:
                continue
            # 同一条 from 导入多个普通成员时只保留一条模块依赖边。
            for target in dict.fromkeys(targets):
                if target.partition(".")[0] != "flashgaze":
                    continue
                assert target in sources, f"{relative}:{node.lineno} 缺少模块：{target}"
                graph[source].append(ImportEdge(source, relative, target, node.lineno))
    assert any(graph.values()), f"无内部依赖边：{root}"
    return graph


def _format_edge(edge: ImportEdge) -> str:
    return f"{edge.source_file.as_posix()}:{edge.lineno}  {edge.source} -> {edge.target}"


def _assert_directions(graph: Graph) -> None:
    violations = [
        _format_edge(edge)
        for source, edges in graph.items()
        for edge in edges
        if source == "flashgaze.defaults" or _layer_of(edge.target) > _layer_of(source)
    ]
    if violations:
        raise AssertionError("向上依赖或 defaults 引用了包内模块：\n" + "\n".join(violations))


def _assert_acyclic(adjacency: Graph) -> None:
    WHITE, GRAY, BLACK = 0, 1, 2
    color: dict[str, int] = {}

    def dfs(node: str, path: list[ImportEdge]) -> list[ImportEdge] | None:
        color[node] = GRAY
        for edge in adjacency.get(node, []):
            if color.get(edge.target, WHITE) == GRAY:
                return [*path, edge]
            if color.get(edge.target, WHITE) == WHITE:
                found = dfs(edge.target, [*path, edge])
                if found is not None:
                    return found
        color[node] = BLACK
        return None

    for node in sorted(adjacency):
        if color.get(node, WHITE) == WHITE:
            cycle = dfs(node, [])
            if cycle is not None:
                raise AssertionError(
                    "import 依赖图出现环：\n" + "\n".join(map(_format_edge, cycle))
                )


@pytest.fixture(scope="module")
def import_graph() -> Graph:
    graph = _build_graph(PKG_ROOT)
    assert len(graph) >= 30, f"import 图源文件数量异常：{len(graph)}"
    return graph


def test_import_direction(import_graph: Graph) -> None:
    _assert_directions(import_graph)


def test_import_graph_is_acyclic(import_graph: Graph) -> None:
    _assert_acyclic(import_graph)


@pytest.fixture
def package(tmp_path: Path) -> Path:
    """临时分层包，变异只发生在该目录内。"""
    root = tmp_path / "flashgaze"
    for package_name in ("", "models", "utils", "plugins", "core", "webui"):
        directory = root / package_name
        directory.mkdir()
        (directory / "__init__.py").touch()
    (root / "defaults.py").touch()
    (root / "core" / "engine.py").touch()
    return root


@pytest.mark.parametrize(
    ("source", "statement", "target"),
    [
        ("utils/a.py", "from flashgaze import core", "flashgaze.core"),
        ("models/a.py", "import flashgaze.utils as u", "flashgaze.utils"),
        ("core/a.py", "if TYPE_CHECKING: import flashgaze.webui", "flashgaze.webui"),
        ("plugins/__init__.py", "from ..core import engine as e", "flashgaze.core.engine"),
        ("utils/a.py", "def f(): from flashgaze.core import engine", "flashgaze.core.engine"),
        ("defaults.py", "from flashgaze import __version__", "flashgaze"),
    ],
)
def test_upward_import_is_rejected(package: Path, source: str, statement: str, target: str) -> None:
    path = package / source
    path.write_text("\n" + statement, encoding="utf-8")
    with pytest.raises(AssertionError, match="向上依赖") as error:
        _assert_directions(_build_graph(package))
    assert f"{source}:2 " in str(error.value)
    assert str(error.value).endswith(f"-> {target}")


def test_relative_cycle_is_rejected_but_external_lookalike_is_ignored(package: Path) -> None:
    engine = package / "core" / "engine.py"
    engine.write_text("import flashgaze_extra\nfrom . import peer", encoding="utf-8")
    peer = package / "core" / "peer.py"
    peer.write_text("from ..defaults import A, B", encoding="utf-8")
    graph = _build_graph(package)
    assert [e.target for e in graph["flashgaze.core.engine"]] == ["flashgaze.core.peer"]
    assert [e.target for e in graph["flashgaze.core.peer"]] == ["flashgaze.defaults"]
    _assert_directions(graph)
    _assert_acyclic(graph)
    peer.write_text("from . import engine", encoding="utf-8")
    with pytest.raises(AssertionError, match="依赖图出现环") as error:
        _assert_acyclic(_build_graph(package))
    assert "peer.py:1" in str(error.value)
    assert "engine.py:2" in str(error.value)


@pytest.mark.parametrize(
    ("source", "statement", "diagnosis"),
    [
        ("new_layer.py", "", "未知层"),
        ("core/engine.py", "import flashgaze.core.missing", "缺少模块"),
        ("defaults.py", "from .. import x", "相对导入越界"),
        ("defaults.py", "import os", "无内部依赖边"),
    ],
)
def test_unverifiable_graph_is_rejected(
    package: Path, source: str, statement: str, diagnosis: str
) -> None:
    (package / source).write_text(statement, encoding="utf-8")
    with pytest.raises(AssertionError, match=diagnosis):
        _build_graph(package)


def _eager_packages(source: str) -> set[str]:
    """模块体中条件分支、try 和类定义会在导入时执行，函数体则不会。"""
    found: set[str] = set()

    class EagerImports(ast.NodeVisitor):
        def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
            return

        def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
            return

        def visit_Import(self, node: ast.Import) -> None:
            found.update(alias.name.partition(".")[0] for alias in node.names)

        def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
            found.add((node.module or "").partition(".")[0] if not node.level else ".")

    EagerImports().visit(ast.parse(source))
    return found - sys.stdlib_module_names


def test_optional_guard_has_no_eager_third_party_imports() -> None:
    source = (PKG_ROOT / "utils" / "optional.py").read_text(encoding="utf-8")
    assert not _eager_packages(source)
    assert _eager_packages(
        "import os, numpy\ntry:\n    from cv2.quality import API\nexcept ImportError:\n    pass\n"
        "def run():\n    import gradio\n"
    ) == {"numpy", "cv2"}
