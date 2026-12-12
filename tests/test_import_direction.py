"""依赖方向契约测试（P0 基线固化的分层断言）。

用纯标准库 ``ast`` 解析 ``flashgaze/**/*.py`` 构建 import 有向图（**不 import 被检模块**，
与 ``test_coverage_gate_contract.py`` 同一纪律），锁定分层架构（AGENTS.md §6 / 方案 §1.1）：

- ① ``flashgaze/utils/*`` 不得 import ``flashgaze.core.*`` 及更高层（cli / mcp_server / webui）；
- ② ``flashgaze/models/*`` 不得 import utils / plugins / core / 入口层；
- ③ ``flashgaze/core/*`` 不得 import 入口层（cli / mcp_server / webui）；
- ④ ``flashgaze/defaults.py`` 不得 import 任何 ``flashgaze.*``（常量单一真源，全层级最低层）；
- ⑤ import 图必须无环（DFS 三色标记）。

分层序（低 → 高）：``defaults``(0) → ``models``(1) → ``utils``(2) → ``plugins``(3) →
``core``(4) → 入口层 ``cli`` / ``mcp_server`` / ``webui``(5)。``flashgaze/__init__.py``
（仅 ``__version__``）视为层级 0；``flashgaze/__main__.py`` 是入口（层级 5）。
``flashgaze.plugins`` 被 ``core/hybrid_scorer`` 导入（插件装配），故列在 core 之下。

覆盖范围：``ast.walk`` 遍历**全部**节点，函数体内的延迟导入（如
``hybrid_scorer`` 的 ``from flashgaze.core import portrait_engine``）与
``if TYPE_CHECKING:`` 块内的类型导入一律计入——新增模块（``utils/paths`` 等）经
``rglob`` 遍历机制自动纳入断言，无需修改本测试。

``from X import y`` 的目标解析结合文件系统判定 ``y`` 是否为子模块（存在
``X/y.py`` 或 ``X/y/__init__.py`` 时记边 ``X.y``，否则折叠为 ``X``——导入模块成员
不构成新的模块依赖）。相对导入按 ``level`` 与文件所在目录解析锚包。

任何分层重构（如 P1 抽取 ``utils/paths``）若引入违例，失败信息会列出
违例文件与行号；修改分层规则本身须同步本文件与 AGENTS.md §6。
"""

from __future__ import annotations

import ast
from dataclasses import dataclass
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
PKG_ROOT = REPO_ROOT / "flashgaze"

# 分层序（低 → 高）；None 表示按模块名前缀逐级判定。
_LAYER_BY_PARTS: dict[tuple[str, ...], int] = {
    ("defaults",): 0,
    ("models",): 1,
    ("utils",): 2,
    ("plugins",): 3,
    ("core",): 4,
    ("cli",): 5,
    ("webui",): 5,
}
_TOP_LEVEL_MODULES: dict[str, int] = {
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


def _module_name(py: Path) -> str:
    """文件 → 模块名（``__init__.py`` 归属其所在包）。"""
    rel = py.relative_to(PKG_ROOT.parent)
    parts = list(rel.with_suffix("").parts)
    if parts[-1] == "__init__":
        parts = parts[:-1]
    return ".".join(parts)


def _is_package(module: str) -> bool:
    """模块名对应的包目录是否存在（``flashgaze.core`` → ``flashgaze/core/``）。"""
    rel = module[len("flashgaze") :].lstrip(".").split(".") if module != "flashgaze" else []
    return (PKG_ROOT.joinpath(*rel) / "__init__.py").exists() if rel else True


def _has_submodule(module: str, name: str) -> bool:
    """``from module import name`` 中的 name 是否为模块/子包（文件系统判定）。"""
    rel = module[len("flashgaze") :].lstrip(".").split(".") if module != "flashgaze" else []
    base = PKG_ROOT.joinpath(*rel)
    return (base / f"{name}.py").exists() or (base / name / "__init__.py").exists()


def _resolve_anchor(py: Path, level: int) -> list[str]:
    """相对导入锚包（相对 PKG_ROOT 的目录 parts）。

    统一公式：锚 = 文件所在目录 parts 去掉末尾 ``level-1`` 个。
    （非 ``__init__`` 文件 ``from . import x`` 的 ``.`` 指父包；
    ``__init__.py`` 里 ``from . import x`` 的 ``.`` 指包自身——两者同公式。）
    """
    rel_parts = list(py.relative_to(PKG_ROOT).parent.parts)
    keep = len(rel_parts) - (level - 1)
    if keep < 0:
        return rel_parts  # 越界相对导入交给运行时报错；静态图按最大收缩处理
    return rel_parts[:keep]


def _edges_of(py: Path) -> list[ImportEdge]:
    """解析单文件的全部 flashgaze 内部 import 边。"""
    source = _module_name(py)
    tree = ast.parse(py.read_text(encoding="utf-8"), filename=str(py))
    edges: list[ImportEdge] = []

    def add(target: str, lineno: int) -> None:
        if target.startswith("flashgaze") and target != source:
            edges.append(ImportEdge(source, py, target, lineno))

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                add(alias.name, node.lineno)
        elif isinstance(node, ast.ImportFrom):
            if node.level and node.level > 0:
                anchor_parts = _resolve_anchor(py, node.level)
                anchor = "flashgaze" + (("." + ".".join(anchor_parts)) if anchor_parts else "")
                if node.module:
                    add(f"{anchor}.{node.module}", node.lineno)
                else:
                    for alias in node.names:
                        if _has_submodule(anchor, alias.name):
                            add(f"{anchor}.{alias.name}", node.lineno)
                        else:
                            add(anchor, node.lineno)
            elif node.module:
                module = node.module
                if module == "flashgaze":
                    for alias in node.names:
                        if _has_submodule("flashgaze", alias.name):
                            add(f"flashgaze.{alias.name}", node.lineno)
                        else:
                            add("flashgaze", node.lineno)
                else:
                    add(module, node.lineno)
    return edges


def _all_edges() -> list[ImportEdge]:
    """全包 import 边（rglob 自动纳入新增模块）。"""
    edges: list[ImportEdge] = []
    for py in sorted(PKG_ROOT.rglob("*.py")):
        if "__pycache__" in py.parts:
            continue
        edges.extend(_edges_of(py))
    return edges


def _layer_of(module: str) -> int:
    """模块名 → 层级序（``flashgaze`` 裸包与 ``flashgaze.defaults`` 最低）。"""
    if module == "flashgaze":
        return 0
    rest = module[len("flashgaze.") :]
    parts = tuple(rest.split("."))
    if len(parts) == 1:
        return _TOP_LEVEL_MODULES.get(parts[0], 0)
    return _LAYER_BY_PARTS.get(parts[:1], -1)


def _format_edge(edge: ImportEdge) -> str:
    rel = edge.source_file.relative_to(REPO_ROOT)
    return f"{rel}:{edge.lineno}  {edge.source} -> {edge.target}"


def test_utils_do_not_import_core() -> None:
    """① utils 层禁止依赖 core 与入口层（utils 是无状态工具底座）。"""
    violations = [
        edge for edge in _all_edges() if _layer_of(edge.source) == 2 and _layer_of(edge.target) > 2
    ]
    assert not violations, "utils 层出现向上依赖（core / 入口层）：\n" + "\n".join(
        _format_edge(e) for e in violations
    )


def test_models_do_not_import_upper_layers() -> None:
    """② models 层禁止依赖 utils / plugins / core / 入口层。"""
    violations = [
        edge for edge in _all_edges() if _layer_of(edge.source) == 1 and _layer_of(edge.target) > 1
    ]
    assert not violations, "models 层出现向上依赖：\n" + "\n".join(
        _format_edge(e) for e in violations
    )


def test_core_do_not_import_entry_layers() -> None:
    """③ core 层禁止依赖入口层（cli / mcp_server / webui）。"""
    violations = [
        edge for edge in _all_edges() if _layer_of(edge.source) == 4 and _layer_of(edge.target) > 4
    ]
    assert not violations, "core 层出现入口层依赖：\n" + "\n".join(
        _format_edge(e) for e in violations
    )


def test_defaults_has_no_internal_imports() -> None:
    """④ defaults.py 是常量单一真源，禁止 import 任何 flashgaze.* 模块。"""
    edges = [edge for edge in _all_edges() if edge.source == "flashgaze.defaults"]
    assert not edges, "flashgaze/defaults.py 出现包内依赖（违背常量单一真源）：\n" + "\n".join(
        _format_edge(e) for e in edges
    )


def test_import_graph_is_acyclic() -> None:
    """⑤ import 图无环（DFS 三色标记，回边即违例）。"""
    adjacency: dict[str, list[ImportEdge]] = {}
    for edge in _all_edges():
        adjacency.setdefault(edge.source, []).append(edge)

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
                pytest.fail("import 依赖图出现环：\n" + "\n".join(_format_edge(e) for e in cycle))


def test_graph_is_built_from_source_tree() -> None:
    """遍历机制自检：图必须覆盖生产包全部 .py 文件（新增模块自动纳入）。"""
    py_files = [py for py in PKG_ROOT.rglob("*.py") if "__pycache__" not in py.parts]
    assert len(py_files) >= 30, f"import 图源文件数量异常：{len(py_files)}"
    sources = {edge.source for edge in _all_edges()}
    for py in py_files:
        module = _module_name(py)
        assert module in sources or _edges_of(py) == [], (
            f"{py.relative_to(REPO_ROOT)} 未被纳入 import 图"
        )
