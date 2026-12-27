"""文档一致性守门，覆盖 AGENTS.md、生成内容、插件目录及 LiteLLM 说明。

真源：flashgaze/core/vlm_client.py 的 `_post_with_retry` —— 所有 provider
（qwen/openai/anthropic/ollama）默认走内置 pin-IP 直连层，litellm 仅为
显式设置 `use_litellm=True` 时的可选后端；`litellm_not_installed`
错误码已从实现中移除（opt-in 且未安装时降级为 `retry_exhausted`）。
"""

from pathlib import Path

import pytest

from tests import REPO_ROOT
from tools import check_agents_md

# 已废弃的「LiteLLM 统一接入 / 非 qwen 需装 litellm」旧口径与已移除的错误码。
# 清单为带上下文的精确短语，避免误伤合法的 opt-in 后端表述（如「可选 LiteLLM 后端」）。
FORBIDDEN_SUBSTRINGS: dict[str, tuple[str, ...]] = {
    "docs/standalone.md": (
        "litellm_not_installed",
        "基于 LiteLLM 统一接入",
        "通过 LiteLLM 统一调用层",
        "经 LiteLLM 路由",
        "留空走 LiteLLM 默认",
        "（需 litellm",
    ),
    "README.md": (
        "litellm_not_installed",
        "Multi-VLM providers via LiteLLM",
        "多 VLM 提供商（LiteLLM",
    ),
}

# 「默认 pin-IP 直连、litellm 仅 opt-in 兜底」正确口径的关键锚点，防止被改回旧口径。
REQUIRED_SUBSTRINGS: dict[str, tuple[str, ...]] = {
    "docs/standalone.md": (
        "pin-IP 直连",
        "use_litellm",
        "内置 pin 直连层",
    ),
    "README.md": (
        "optional LiteLLM backend",
        "可选 opt-in 后端",
    ),
}


def _read_doc(doc_name: str) -> str:
    return (REPO_ROOT / doc_name).read_text(encoding="utf-8")


GUIDES = (
    "docs/agent-context/architecture.md",
    "docs/agent-context/pitfalls.md",
    "docs/agent-context/release.md",
)


@pytest.mark.parametrize(
    ("empty_section", "missing_doc"),
    [
        (None, None),
        ("3", None),
        ("6", None),
        *((None, guide) for guide in GUIDES),
        ("3", GUIDES[0]),
    ],
)
def test_agents_md_gate(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    empty_section: str | None,
    missing_doc: str | None,
) -> None:
    """空章和缺文档都应阻塞，并在同一次运行中报告两类问题。"""
    monkeypatch.setattr(check_agents_md, "find_repo_root", lambda: tmp_path)
    sections = []
    for num, title in check_agents_md.REQUIRED_SECTIONS:
        body = "  " if num == empty_section else "正文"
        sections.append(f"## {num}. {title}\n{body}\n")
        if num == "6":
            sections.append("## 6a. 其他说明\n此处不属于第六章。\n")
    (tmp_path / "AGENTS.md").write_text("\n".join(sections), encoding="utf-8")
    for doc in GUIDES:
        if doc == missing_doc:
            continue
        path = tmp_path / doc
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("正文", encoding="utf-8")

    rc = check_agents_md.main()
    output = capsys.readouterr().out
    assert rc == (1 if empty_section or missing_doc else 0)
    assert ("PASS" in output) == (rc == 0)
    if empty_section:
        assert f"## {empty_section}." in output
    if missing_doc:
        assert missing_doc in output


@pytest.mark.parametrize("doc_name", sorted(FORBIDDEN_SUBSTRINGS))
def test_docs_do_not_contain_deprecated_litellm_claims(doc_name: str) -> None:
    doc = _read_doc(doc_name)
    for needle in FORBIDDEN_SUBSTRINGS[doc_name]:
        assert needle not in doc, (
            f"{doc_name} 回归了已废弃的 LiteLLM 旧口径：发现 {needle!r}。"
            f"请以 flashgaze/core/vlm_client.py 的 _post_with_retry 路由为准"
            f"（默认 pin-IP 直连，litellm 仅 use_litellm=True 的 opt-in 后端；"
            f"litellm_not_installed 错误码已不存在，降级为 retry_exhausted）。"
        )


@pytest.mark.parametrize("doc_name", sorted(REQUIRED_SUBSTRINGS))
def test_docs_document_pinned_direct_connect_default(doc_name: str) -> None:
    doc = _read_doc(doc_name)
    for needle in REQUIRED_SUBSTRINGS[doc_name]:
        assert needle in doc, (
            f"{doc_name} 缺少「默认 pin-IP 直连」口径的关键描述：{needle!r}。"
            f"请对照 flashgaze/core/vlm_client.py 的 _post_with_retry / _post_pinned_requests。"
        )


def test_standalone_reference_is_current_and_self_contained() -> None:
    from flashgaze.cli.contract import build_contract
    from tools import sync_docs

    assert sync_docs.sync(REPO_ROOT, write=False) == []
    reference = _read_doc("docs/standalone.md")
    contract = build_contract()
    assert all(f"`{name}`" in reference for name in contract["environment"])
    for command in contract["cli"]["commands"].values():
        for spec in command["inputSchema"]["properties"].values():
            for flag in spec["x-flags"]:
                assert flag in reference
    assert 'pip install -e ".[mcp]"' in reference
    assert "默认关闭" in reference and "FLASHGAZE_USER_PLUGINS=1" in reference
    readme = _read_doc("README.md")
    for claim in (
        "自动发现内置与用户插件目录",
        "把 CLI 的全部参数映射",
        "mirrors every CLI parameter",
    ):
        assert claim not in readme


@pytest.mark.parametrize(
    ("heading", "default_off", "independent"),
    [
        ("Key Features", "off by default", None),
        ("Optional Features", "off by default", "independently"),
        ("核心特性", "默认关闭", None),
        ("可选功能", "默认关闭", "不依赖"),
    ],
    ids=["features-en", "options-en", "features-zh", "options-zh"],
)
def test_readme_plugin_opt_in(heading: str, default_off: str, independent: str | None) -> None:
    """逐节检查手写正文，其他语言或生成表格中的正确说明不能抵消错误。"""
    _, found, rest = _read_doc("README.md").partition(f"\n## {heading}\n")
    assert found, heading
    lines = [line for line in rest.split("\n## ", 1)[0].splitlines() if not line.startswith("|")]
    mentions = [line for line in lines if "~/.flashgaze/plugins" in line]
    assert mentions, heading
    for line in mentions:
        assert default_off in line and "FLASHGAZE_USER_PLUGINS=1" in line, line
    assert any("--enable-plugins" in line for line in lines)
    assert any("--plugin-dir" in line for line in lines)
    if independent:
        assert any("--plugin-dir" in line and independent in line for line in lines)
        commands = [line for line in lines if "flashgaze score " in line]
        for option in ("FLASHGAZE_USER_PLUGINS=1", "--plugin-dir"):
            assert any(option in cmd and "--enable-plugins" in cmd for cmd in commands), option


@pytest.mark.parametrize(
    ("name", "before", "after"),
    [
        ("docs/standalone.md", "| 8 |", "| 999 |"),
        ("docs/standalone.md", "`--enable-color`", "`--wrong-color`"),
        ("docs/standalone.md", 'pip install -e ".[mcp]"', 'pip install -e ".[unknown]"'),
        ("README.md", 'pip install -e ".[gui]"\nflashgaze-webui', "wrong_gui_install"),
        ("README.md", ".[gui,xlsx]", ".[gui,missing]"),
        ("README.md", "-e . -r requirements-dev.txt\npython -m pytest benchmarks/", "wrong_bench"),
        ("README.md", "`FLASHGAZE_WORKERS`", "`FLASHGAZE_THREADS`"),
        ("README.md", "Maximum VLM attempts per request", "Maximum VLM retries"),
        ("docs/standalone.md", "单次 VLM 请求的尝试次数上限", "单次 VLM 请求的重试次数"),
        ("README.md", "`--task-budget SECONDS`", "`--bad-budget`"),
        ("README.md", "| `7` |", "| `88` |"),
        ("使用指南.md", "pip install -e .", "pip install -e wrong"),
        ("AGENTS.md", ".[mcp,gui,exif,heic,xlsx]", ".[mcp]"),
    ],
)
def test_document_drift_is_rejected_and_repair_is_idempotent(
    tmp_path: Path, name: str, before: str, after: str
) -> None:
    from tools import sync_docs

    for filename in sync_docs.OUTPUTS:
        path = tmp_path / filename
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_text(_read_doc(filename), encoding="utf-8")
    broken = tmp_path / name
    original = _read_doc(name)
    assert before in original
    broken.write_text(original.replace(before, after), encoding="utf-8")
    assert sync_docs.sync(tmp_path, write=False) == [name]
    assert after in broken.read_text(encoding="utf-8")
    assert sync_docs.sync(tmp_path, write=True) == [name]
    assert sync_docs.sync(tmp_path, write=False) == []


def test_marker_loss_prevents_rewriting_surrounding_prose() -> None:
    from tools.managed_text import replace_block

    for doc in (
        "user notes",
        "<!-- BEGIN x -->",
        "<!-- END x --><!-- BEGIN x -->",
        "<!-- BEGIN x --><!-- BEGIN x --><!-- END x -->",
    ):
        with pytest.raises(ValueError, match="markers"):
            replace_block(doc, "x", "generated")


@pytest.mark.parametrize(
    ("filename", "reference"),
    [
        ("AGENTS.md", "README.md#cli-选项"),
        ("使用指南.md", "README.md#可选功能"),
        ("docs/agent-context/architecture.md", "../../README.md#cli-选项"),
        ("docs/agent-context/release.md", "../../README.md#发布流程"),
    ],
)
def test_documentation_points_to_live_reference(filename: str, reference: str) -> None:
    assert f"]({reference})" in _read_doc(filename)
    target, anchor = reference.split("#")
    readme = REPO_ROOT / filename
    headings = (readme.parent / target).read_text(encoding="utf-8").splitlines()
    assert anchor in {
        line.removeprefix("## ").lower().replace(" ", "-")
        for line in headings
        if line.startswith("## ")
    }


def test_portrait_import_documentation_describes_current_fallback() -> None:
    for filename in ("README.md", "docs/extras-governance.md"):
        text = _read_doc(filename)
        assert "缺少 `pkg_resources` 可能阻塞" not in text
        assert "人像评分不可用" in text
