"""检查仓库根目录的 AGENTS.md 及配套开发文档。

pre-commit 和 CI 都通过 python -m tools.check_agents_md 运行本检查。
检查 1 至 9 节的编号与非空正文，以及架构、排障和发布文档是否存在。
检查通过返回 0，缺失、无法读取或章节为空返回 1。仅依赖标准库。
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

# ── 必要章节清单（与 AGENTS.md 的 9 个章节一一对应）──────────────────────
REQUIRED_SECTIONS = [
    ("1", "项目概述"),
    ("2", "关键架构决策"),
    ("3", "已知陷阱"),
    ("4", "回归验证与排障"),
    ("5", "关键命令"),
    ("6", "关键文件路径"),
    ("7", "CI 门禁矩阵"),
    ("8", "发布流程语义"),
    ("9", "维护约定"),
]

# ── 作用域文档清单（从 AGENTS.md 拆分的详细文档）────────────────────────
SCOPED_DOCS = [
    "docs/agent-context/architecture.md",
    "docs/agent-context/pitfalls.md",
    "docs/agent-context/release.md",
]

# 章节标题正则：匹配 "## N. 标题" 或 "## N. 标题（副标题）"
SECTION_PATTERN = re.compile(r"^##\s+(\d+)\.\s+(.+?)(?:\s*（.*?）)?\s*$", re.MULTILINE)


def find_repo_root() -> Path:
    """查找仓库根目录（pyproject.toml 所在目录）。"""
    current = Path(__file__).parent.parent
    if (current / "pyproject.toml").exists():
        return current
    # 回退：向上查找
    for parent in current.parents:
        if (parent / "pyproject.toml").exists():
            return parent
    # 最终回退：当前目录
    return current


def check_agents_md_exists(repo_root: Path) -> tuple[bool, Path]:
    """检查 AGENTS.md 是否存在。"""
    agents_md = repo_root / "AGENTS.md"
    return agents_md.exists(), agents_md


def check_sections(content: str) -> list[tuple[str, str, bool]]:
    """检查必要章节是否存在。

    返回：[(编号, 标题, 是否存在), ...]
    """
    found_sections = {match.group(1): match.group(2) for match in SECTION_PATTERN.finditer(content)}
    results = []
    for num, expected_title in REQUIRED_SECTIONS:
        exists = num in found_sections
        results.append((num, expected_title, exists))
    return results


def check_section_content(content: str, section_num: str) -> bool:
    """检查指定章节是否有实质内容（非空）。

    简单启发式：章节标题后至少有 1 行非空内容（下一个 ## 之前）。
    """
    # 任何同级标题（包括 6a）都结束上一节，避免下一节的正文掩盖空节。
    pattern = re.compile(
        rf"^##[ \t]+{section_num}\.[ \t]+[^\n]+\n(.*?)(?=^##[ \t]+|\Z)",
        re.MULTILINE | re.DOTALL,
    )
    match = pattern.search(content)
    if not match:
        return False
    section_body = match.group(1).strip()
    # 至少 1 行非空内容
    return len(section_body.splitlines()) > 0


def main() -> int:
    """主入口。"""
    repo_root = find_repo_root()
    print(f"[check_agents_md] 仓库根目录: {repo_root}")

    # 1. 检查文件存在
    exists, agents_md = check_agents_md_exists(repo_root)
    if not exists:
        print(f"[check_agents_md] ERROR: AGENTS.md 不存在于 {agents_md}")
        print("[check_agents_md] 请检查仓库根目录中的开发指南 AGENTS.md")
        return 1

    print(f"[check_agents_md] OK: AGENTS.md 存在: {agents_md}")

    # 2. 读取内容
    try:
        content = agents_md.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as e:
        print(f"[check_agents_md] ERROR: 无法读取 AGENTS.md: {e}")
        return 1

    # 3. 检查必要章节
    section_results = check_sections(content)
    missing_sections = [(num, title) for num, title, exists in section_results if not exists]

    if missing_sections:
        print("[check_agents_md] ERROR: AGENTS.md 缺少必要章节:")
        for num, title in missing_sections:
            print(f"[check_agents_md]   - ## {num}. {title}")
        print("[check_agents_md] 修复: 补充缺失章节，确保 1-9 节完整")
    else:
        print("[check_agents_md] OK: 所有必要章节存在 (1-9 节)")

    # 4. 检查章节内容非空
    empty_sections = []
    for num, title, exists in section_results:
        if exists and not check_section_content(content, num):
            empty_sections.append((num, title))

    if empty_sections:
        print("[check_agents_md] ERROR: 以下章节内容为空:")
        for num, title in empty_sections:
            print(f"[check_agents_md]   - ## {num}. {title}")
    elif not missing_sections:
        print("[check_agents_md] OK: 所有章节有实质内容")

    # 5. 检查作用域文档存在
    missing_docs = []
    for doc_path in SCOPED_DOCS:
        full_path = repo_root / doc_path
        if not full_path.is_file():
            missing_docs.append(doc_path)

    if missing_docs:
        print("[check_agents_md] ERROR: 缺少作用域文档:")
        for doc_path in missing_docs:
            print(f"[check_agents_md]   - {doc_path}")
        print("[check_agents_md] 修复: 检查上述开发文档的路径及版本跟踪状态")
    else:
        print(f"[check_agents_md] OK: 所有作用域文档存在 ({len(SCOPED_DOCS)} 个)")

    if missing_sections or empty_sections or missing_docs:
        return 1
    print("[check_agents_md] PASS: AGENTS.md 完整性检查通过")
    return 0


if __name__ == "__main__":
    sys.exit(main())
