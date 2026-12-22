"""覆盖率门禁契约测试（审查项 M-12 的防退化守卫）。

锁定下列文件里可被静默掏空或回退的关键契约，防止覆盖率门禁失去牙齿：

- ``.coveragerc``：主门禁 ``fail_under = 80`` 不得变更；omit 精确等于 3 个
  依赖缺失的可选模块——``mcp_server`` / ``webui.app`` 必须留在主门禁考核
  范围内（M-12 修复成果），核心模块不得被塞进 omit。
- ``.coveragerc-extras``：extras job 必须有硬门槛 ``fail_under >= 50``，
  且 source 覆盖全部 5 个可选模块（tools/extras_health.py 的 MODULES 与
  夜间 extras-health 任务依赖该 source 清单）。
- ``.github/workflows/ci.yml``：test job 安装 mcp/gui/exif/heic 轻量 extras
  （纳入主门禁的模块才能在主矩阵被真实度量）；extras 的 pytest 与覆盖率
  各自阻塞，安装后先检查人像模型包能否导入；
  覆盖率硬门禁步骤必须存在且无条件执行（不受 sentinel 锁条件化）；
  test job 必须逐腿产出 junit 并上传（否则产物只有 coverage.xml，腿挂了
  也查不出是失败/报错/未跑）；extras 投递给 Codecov 的 flag 名必须与
  ``codecov.yml`` 声明的 flags 逐字对齐（错配会让 carryforward 静默落空）。
- ``codecov.yml``：patch/core 强制状态不得再排除 mcp_server / webui.app。
- ``flashgaze/core/hybrid_scorer.py``：不得在**模块顶层**导入三个重可选依赖的宿主模块
  （deduplicator / portrait_engine / vlm_client）——spawn worker 按 module+qualname 重导入
  本模块，模块级导入等于让每个 worker 重付一遍 imagededup / face_recognition / litellm 的
  import，是 extras macOS 腿跑不进超时预算的根因（CI run 40174423841）。
- ``requirements-dev.txt``：coverage 引擎必须钉死单版本（不钉时 12 腿矩阵
  会因 requires-python 差异解析出两个版本，跨腿覆盖率不再是同一口径）；
  ruff / mypy / types-requests 同样钉死单版本（区间式会让 CI 与开发机各取
  一版，静态 job 变红时无法排除版本因素）；pytest 与 pytest-benchmark 同样
  钉死，且 pytest 不得钉在已知会打死 benchmark fixture 的版本上（区间式让
  nightly 在无人改代码时换掉测试引擎，见 pitfalls §3.14）。
- ``tests/**/*.py``：不得把补丁打到 **stdlib 模块的私有符号**（``_`` 开头的名字）上。
  私有符号的存在性随小版本变化，矩阵下限（3.10）之外的腿测不出这种依赖；
  且符号名作为 ``setattr`` 的字符串实参出现时 mypy 完全失明（``python_version=3.10``
  拦不住），只有真正跑在 3.10 上才判红（CI run 42188510332 的三条 py3.10 腿）。

改门槛、改 omit、改 CI 门禁结构时，必须同步更新本测试与 README
「覆盖率门禁」小节、docs/extras-governance.md 的口径。
"""

from __future__ import annotations

import ast
import configparser
import json
import os
import re
import shutil
import subprocess
import sys
import textwrap
from pathlib import Path

import pytest

from tests import REPO_ROOT
from tests.factories import write_json

MAIN_RC = REPO_ROOT / ".coveragerc"
EXTRAS_RC = REPO_ROOT / ".coveragerc-extras"
SETUP_ACTION = REPO_ROOT / ".github" / "actions" / "setup-flashgaze" / "action.yml"
CI_YML = REPO_ROOT / ".github" / "workflows" / "ci.yml"
CODECOV_YML = REPO_ROOT / "codecov.yml"
DEV_REQ = REPO_ROOT / "requirements-dev.txt"
WORKFLOWS_DIR = REPO_ROOT / ".github" / "workflows"
EXTRAS_HEALTH_YML = WORKFLOWS_DIR / "extras-health.yml"
BENCHMARK_YML = WORKFLOWS_DIR / "benchmark.yml"
RELEASE_YML = WORKFLOWS_DIR / "release.yml"
SECURITY_YML = WORKFLOWS_DIR / "security.yml"
HYBRID_SCORER_PY = REPO_ROOT / "flashgaze" / "core" / "hybrid_scorer.py"
TESTS_DIR = REPO_ROOT / "tests"

# rhysd/github-action-benchmark 没有这两个入参（该 action 唯一的 required 入参是
# output-file-path）。写了不会报错、只会被静默忽略，所以必须由契约测试钉住。
BENCHMARK_UNDECLARED_INPUTS: frozenset[str] = frozenset({"raw-data-file", "output-storage"})

# pytest 与 pytest-benchmark 的已知不兼容版本集合。来源是上游源码逐字比对，不是猜测：
# pytest 9.2.0 的 NodeId 重构（changelog PR #14758）删掉了**私有** ``_nodeid``
# （``_pytest/nodes.py``：9.1.1 命中 5 处、9.2.0 命中 0 处，条目明文只保证公开
# ``nodeid`` 兼容），而 pytest_benchmark/fixture.py:88 仍是 ``self.fullname =
# node._nodeid``，上游 issue #321 未关、修复 PR #323 未进任何 release（最新版仍是
# 5.3.0）。后果是 ``benchmark`` fixture 构造即抛 AttributeError → 每条基准用例
# setup 报错 → 退出码 1，CI run 40590781626 的 step 8 因此只用 1 秒（绿的两轮 20s）。
# 单靠「有没有 ==」拦不住下一轮：dependabot 会把 pytest 9.1.1→9.2.0 当 minor 提 PR，
# 而 ``pytest==9.2.0`` 同样满足「钉死单版本」。所以这里显式记住这个版本，
# 抬钉前必须先在一次性 venv 用合成探针复跑（见 requirements-dev.txt 的解除条件）。
# 范围限定：9.2.0 对 ``pytest tests/`` 实测无害（extras-health run 40598565970 带它全绿），
# 本集合只针对 benchmark 路径，不是「pytest 9.2.0 有毒」的判定。
PYTEST_BENCHMARK_INCOMPATIBLE: frozenset[str] = frozenset({"9.2.0"})

# 主门禁数值（单一来源 .coveragerc [report] fail_under；本次修复不改变它）。
MAIN_FAIL_UNDER = 80

# extras job 硬门槛：5 个可选模块的总覆盖率下限（与治理文档 R4 临界线一致）。
EXTRAS_OVERALL_FLOOR = 50

# extras job 逐模块硬下限（按 2026-09-06 本地实测行覆盖率 int(rate)-5 冻结：
# mcp_server 87.71% / webui.app 85.77% / xlsx_exporter 100%，取值溯源见
# docs/extras-governance.md §2.1；
# 上调/下调必须同步更新该小节与 README / extras-governance.md 口径。
# deduplicator/portrait_engine 本地缺 imagededup/face_recognition 无法实测，
# 不设逐模块下限，由总下限与夜间 R1/R4 治理兜底）。
PER_MODULE_FLOORS: dict[str, int] = {
    "flashgaze/mcp_server.py": 82,
    "flashgaze/webui/app.py": 80,
    "flashgaze/core/xlsx_exporter.py": 95,
}

# extras job 的超时预算下限。**40 不是实测需求，是刻意留的余量天花板**——历史两轮把这两个
# 概念混用过，代价是注释一直在替一个被证伪的数字辩护：
#   - run 40107357212：macOS 腿在 20 分钟上限被杀、进度 58%，据「同 628 条子集 ubuntu 97s
#     vs macOS 824s = 8.5 倍」线性外推整 job ≈31 分钟。
#   - run 40174423841（证伪）：抬到 40 后测试步独自跑到 2091s **仍未结束**，外推作废——
#     58% 停点非线性，后半程是真进程池用例，成本 = 池数 × worker 数 × worker 冷启动 import。
#   - run 40183752144 / 40186485850 / 40189037679（按需导入落地后的三轮实测）：macOS 测试步
#     380 / 375 / 505s、job 全程 661 / 681 / 882s，三轮全部正常跑完；ubuntu 测试步
#     302 / 382 / 384s——与修复前的 306s / 404s 同在一个区间，**无可测变化**。这不是遗漏而是
#     机理证据：Linux 默认 fork、worker 不重新导入本模块，这笔 import 税只在 spawn 平台
#     （macOS/Windows）存在。所以有效对照只有一组：macOS 由「≥881s 未完」「≥2091s 未完」两轮
#     被杀，变成三轮全部完成、最差 882s（14.7 分钟）；macOS/ubuntu = 0.98~1.31 倍，
#     与默认矩阵的 1.46 倍同带。三轮自身 ±35% 波动，因此不报单点值、只报区间。
# 所以 40 是给 extras 用例集合继续增长留的空间，不是欠账；改小必须重新取证，也不许为了
# 「让它别超时」只调预算不修根因（那正是 40174423841 那轮的做法，且它仍然红了）。
EXTRAS_JOB_TIMEOUT_MINUTES = 40

# 该实测结论所在的 CI run，注释里必须留这个引用（本仓库惯例：门禁数字与取证 run 绑定，
# 见 ci.yml / extras-health.yml 内的 run 40031692874、run 39986414762 等引用）。
EXTRAS_TIMEOUT_EVIDENCE_RUN = "40107357212"

# 上面那次「≈31 分钟」外推被证伪的 run：抬到 40 后 macOS 腿的测试步独自跑到 2091s 仍未结束。
# 58% 停点非线性（后半程集中真进程池用例，成本 = 池数 × worker 数 × worker 冷启动 import）。
# 该 run 号也必须留在注释里：删掉它，那条被推翻的外推就会重新被当成依据（CI run 40174423841）。
EXTRAS_TIMEOUT_FALSIFIED_RUN = "40174423841"

# 修复落地后的实测 run（macOS job 全程 661~882s，三轮里最差那轮）。三个 run 号必须同时挂在
# extras job 的注释里：只留「预算 40」而无实测出处，就是 40174423841 那一轮犯过的错。
EXTRAS_TIMEOUT_MEASURED_RUN = "40183752144"

# extras 总下限覆盖的模块清单（--include 逗号列表，防止 --cov=flashgaze 全包
# 数据稀释总下限信号）。
EXTRAS_INCLUDE_LIST = (
    "flashgaze/mcp_server.py,"
    "flashgaze/webui/app.py,"
    "flashgaze/core/xlsx_exporter.py,"
    "flashgaze/core/deduplicator.py,"
    "flashgaze/core/portrait_engine.py"
)

# 主门禁 omit 的精确合法集合（mcp_server / webui.app 已纳入主门禁，不得回退）。
MAIN_OMIT_ALLOWED = {
    "flashgaze/core/xlsx_exporter.py",
    "flashgaze/core/deduplicator.py",
    "flashgaze/core/portrait_engine.py",
}

# extras 配置 source 必须覆盖的 5 个可选模块（extras-health 夜间任务依赖）。
EXTRAS_SOURCE_MODULES = {
    "flashgaze.mcp_server",
    "flashgaze.webui.app",
    "flashgaze.core.xlsx_exporter",
    "flashgaze.core.deduplicator",
    "flashgaze.core.portrait_engine",
}

# 主 test 矩阵必须安装的轻量 extras（2026-09 扩围：webui/app、exif_writer
# 纳入主门禁后，其运行依赖也须进主矩阵，否则对应测试跳过、门禁失真；
# heic 使 HEIC 格式矩阵用例真实执行而非跳过）。
REQUIRED_TEST_EXTRAS = {"mcp", "gui", "exif", "heic"}


def _read_rc(path: Path) -> configparser.ConfigParser:
    parser = configparser.ConfigParser()
    parser.read(path, encoding="utf-8")
    return parser


def _read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _job_section(ci_text: str, job_key: str, next_job_key: str) -> str:
    """截取 ci.yml 中单个 job 的文本片段（左闭右开，锚点为整行匹配）。"""
    lines = ci_text.splitlines()
    start = next(i for i, ln in enumerate(lines) if ln.rstrip() == job_key)
    end = next(i for i, ln in enumerate(lines) if ln.rstrip() == next_job_key)
    assert start < end, f"ci.yml 片段定位失败：{job_key} .. {next_job_key}"
    return "\n".join(lines[start:end])


def _declared_codecov_flags(codecov_text: str) -> set[str]:
    """取 codecov.yml 顶层 flags: 块下声明的 flag 名（2 空格缩进的键）。"""
    lines = codecov_text.splitlines()
    start = next((i for i, ln in enumerate(lines) if ln.rstrip() == "flags:"), None)
    assert start is not None, "codecov.yml 没有顶层 flags: 声明块"
    declared: set[str] = set()
    for ln in lines[start + 1 :]:
        if ln.strip() and not ln.startswith("  "):
            break  # 出块（下一个顶层键）
        match = re.match(r"^  ([A-Za-z0-9_-]+):\s*$", ln)
        if match is not None:
            declared.add(match.group(1))
    return declared


# ── .coveragerc（主门禁）──────────────────────────────────────────────


def test_main_gate_fail_under_unchanged() -> None:
    """主门禁 80% 数值是既有契约，本次修复不得降低（也不允许悄悄调高掩盖问题）。"""
    fail_under = _read_rc(MAIN_RC).getint("report", "fail_under")
    assert fail_under == MAIN_FAIL_UNDER, (
        f".coveragerc [report] fail_under 应为 {MAIN_FAIL_UNDER}，实际 {fail_under}；"
        "调整主门槛必须同步更新本测试与 README 覆盖率门禁口径"
    )


def test_main_gate_omit_is_exactly_three_modules() -> None:
    """omit 精确等于 3 个依赖缺失模块（正常集合 + 双向反例共用本断言）。

    反例语义：mcp_server/webui.app 回到 omit = M-12 修复被回退；cleanup 等
    核心模块进入 omit = 主门禁被掏空。精确集合断言同时拦住两类回归。
    """
    omit_raw = _read_rc(MAIN_RC).get("run", "omit", fallback="")
    omit = {ln.strip() for ln in omit_raw.splitlines() if ln.strip()}
    assert omit == MAIN_OMIT_ALLOWED, (
        f".coveragerc omit 应精确为 {sorted(MAIN_OMIT_ALLOWED)}，实际 {sorted(omit)}；"
        "mcp_server/webui.app 不得回退进 omit，核心模块不得被排除出主门禁"
    )


# ── .coveragerc-extras（extras 硬门槛）───────────────────────────────


def test_extras_rc_has_hard_floor() -> None:
    """extras 配置必须有 fail_under>=50（M-12：杜绝「只报告不设门」）。"""
    parser = _read_rc(EXTRAS_RC)
    assert parser.has_option("report", "fail_under"), (
        ".coveragerc-extras 缺少 [report] fail_under —— extras job 回到了只报告不设门"
    )
    fail_under = parser.getint("report", "fail_under")
    assert fail_under >= EXTRAS_OVERALL_FLOOR, (
        f".coveragerc-extras fail_under={fail_under} 低于硬下限 {EXTRAS_OVERALL_FLOOR}"
    )


def test_extras_rc_source_covers_five_modules() -> None:
    """extras source 必须覆盖 5 个可选模块（tools/extras_health.py MODULES 依赖）。"""
    source_raw = _read_rc(EXTRAS_RC).get("run", "source", fallback="")
    source = {ln.strip() for ln in source_raw.splitlines() if ln.strip()}
    missing = EXTRAS_SOURCE_MODULES - source
    assert not missing, (
        f".coveragerc-extras source 缺少模块 {sorted(missing)}；"
        "夜间 extras-health（R1-R5）依赖 5 模块清单，收紧 source 前先改 tools/extras_health.py"
    )


# ── .github/workflows/ci.yml ─────────────────────────────────────────


def _bash() -> str:
    bash = shutil.which("bash")
    if sys.platform == "win32":
        git_bash = Path(os.environ.get("ProgramFiles", "C:/Program Files")) / "Git/bin/bash.exe"
        if git_bash.is_file():
            bash = str(git_bash)
    if not bash:
        pytest.skip("还原 Actions 的 shell: bash 需要 bash")
    return bash


def _setup_commands(profile: str, golden: str = "fast") -> list[str]:
    """重放动作的 Bash 步骤，拦截 python，绝不联网。"""
    bash = _bash()
    action = _read_text(SETUP_ACTION)
    assert "uses: actions/setup-python@v6" in action
    assert "python-version: ${{ inputs.python-version }}" in action
    assert "PROFILE: ${{ inputs.profile }}" in action
    assert "SNAPSHOTS: ${{ inputs.golden-profile }}" in action
    body = textwrap.dedent(action.split("      run: |\n", 1)[1])
    assert "${{" not in body, "禁止把 Actions 输入直接插入 shell"
    script = 'python() { printf "%s\\n" "$*"; }\n' + body
    result = subprocess.run(
        [bash, "--noprofile", "--norc", "-eo", "pipefail", "-c", script],
        env={**os.environ, "PROFILE": profile, "SNAPSHOTS": golden},
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    return result.stdout.splitlines()


def test_ci_test_job_installs_required_extras() -> None:
    """主矩阵真实安装四组轻量依赖，并且只在 full 腿安装 XLSX。"""
    job = _job_section(_read_text(CI_YML), "  test:", "  typecheck:")
    assert "golden-profile: ${{ env.GOLDEN_PROFILE }}" in job
    assert "--cov-config=.coveragerc-extras" not in job
    commands = _setup_commands("test")
    match = re.fullmatch(r"-m pip install -e \.\[([^]]+)\]", commands[1])
    assert match and set(match[1].split(",")) == REQUIRED_TEST_EXTRAS
    assert commands[2:] == ["-m pip install -r requirements-dev.txt"]
    assert _setup_commands("test", "full") == [*commands, "-m pip install -e .[xlsx]"]


_MATRIX_PYTHON = "${{ matrix.python-version }}"


@pytest.mark.parametrize(
    ("workflow", "job", "profile", "version"),
    [
        ("ci", "test", "test", _MATRIX_PYTHON),
        ("ci", "typecheck", "dev", "3.13"),
        ("ci", "lint", "lint", "3.13"),
        ("ci", "agents-md-integrity", "python-only", "3.13"),
        ("ci", "extras", "extras", _MATRIX_PYTHON),
        ("ci", "e2e", "e2e", "3.12"),
        ("ci", "e2e-webkit", "e2e", "3.12"),
        ("benchmark", "benchmark", "dev", "3.12"),
        ("extras-health", "collect", "extras", "3.12"),
        ("extras-health", "charts", "python-only", "3.12"),
        ("extras-health", "weekly-report", "python-only", "3.12"),
        ("security", "audit", "runtime", "3.13"),
        ("release", "preflight", "python-only", "3.12"),
        ("release", "build", "build", "3.12"),
        ("release", "verify", "dev", "3.12"),
    ],
)
def test_checkout_before_shared_setup(workflow: str, job: str, profile: str, version: str) -> None:
    source = _read_text(WORKFLOWS_DIR / f"{workflow}.yml")
    job_body = source.split(f"\n  {job}:\n", 1)[1]
    block = re.split(r"^  [\w-]+:\s*$", job_body, maxsplit=1, flags=re.MULTILINE)[0]
    action = "uses: ./.github/actions/setup-flashgaze"
    assert block.count(action) == 1 and block.index("uses: actions/checkout@") < block.index(action)
    assert "uses: actions/setup-python@" not in block
    setup = _step_block(block, "- name: Set up FlashGaze")
    assert "continue-on-error:" not in setup and "if:" not in setup
    assert f"profile: {profile}\n" in setup + "\n"
    assert f'python-version: "{version}"' in setup
    if job in ("charts", "weekly-report"):
        assert "use-pip-cache: 'false'" in setup
    if job == "typecheck":
        assert "python -m mypy\n" in block and "python -m mypy --platform win32" in block


def test_setup_environments_stay_isolated() -> None:
    upgrade = "-m pip install --upgrade pip"
    project = "-m pip install -e ."
    dev = "-m pip install -r requirements-dev.txt"
    assert _setup_commands("python-only") == []
    assert _setup_commands("runtime") == [upgrade, project]
    assert _setup_commands("dev") == [upgrade, project, dev]
    assert _setup_commands("build") == [upgrade, "-m pip install build twine"]
    assert _setup_commands("lint") == [upgrade, dev]
    assert _setup_commands("e2e") == [
        upgrade,
        project + "[gui,xlsx]",
        dev,
        "-m pip install -r requirements-e2e.txt",
    ]
    with pytest.raises(subprocess.CalledProcessError):
        _setup_commands("unsupported")


def test_release_attest_works_with_only_the_dist_artifact() -> None:
    """没有源码和依赖清单时，setup-python 不能根据清单计算缓存键。"""
    release = _read_text(RELEASE_YML)
    attest = _job_section(release, "  attest:", "  publish:")
    assert "needs: build" in attest and "uses: actions/download-artifact@" in attest
    assert "name: dist\n          path: dist" in attest
    assert "actions/checkout@" not in attest and "setup-flashgaze" not in attest
    assert "uses: actions/setup-python@v6" in attest and 'python-version: "3.12"' in attest
    assert not re.search(r"^\s*cache(?:-dependency-path)?:", attest, re.MULTILINE)
    assert "python -m venv /tmp/sbom-venv" in attest
    assert "/tmp/sbom-venv/bin/pip install dist/*.whl" in attest
    assert "cyclonedx-py environment /tmp/sbom-venv" in attest
    assert attest.count("subject-path: 'dist/*'") == 2
    assert "sbom-path: 'sbom/flashgaze.sbom.cdx.json'" in attest
    upload = _step_block(attest, "- name: Upload attestation artifact")
    for path in (
        "attestations/provenance.sigstore.json",
        "attestations/sbom.sigstore.json",
        "sbom/flashgaze.sbom.cdx.json",
    ):
        assert path in upload
    assert "if-no-files-found: error" in upload


def test_manual_release_verifies_and_attests_without_publishing() -> None:
    release = _read_text(RELEASE_YML)
    assert "  workflow_dispatch:" in release
    assert not re.search(r"^    if:", release.split("\n  publish:", 1)[0], re.MULTILINE)
    publish = _job_section(release, "  publish:", "  github-release:")
    assert "needs: [build, verify, attest]" in publish
    for job in (publish, release.split("\n  github-release:\n", 1)[1]):
        assert re.findall(r"^    if: (.+)$", job, re.MULTILINE) == ["github.event_name == 'push'"]


def test_security_upload_requires_conversion_and_permission_but_not_a_green_gate() -> None:
    security = _read_text(SECURITY_YML)
    assert "--format=sarif" not in security
    gate = _step_block(security, "- name: Audit installed dependencies (gate)")
    assert "if: always()" in gate and "continue-on-error:" not in gate
    assert "if: steps.audit_json.outcome == 'success'" in security
    for marker in ("Audit installed dependencies (JSON)", "Convert audit JSON to SARIF"):
        assert "continue-on-error: true" in _step_block(security, "- name: " + marker)
    dev = _step_block(security, "- name: Audit dev dependencies")
    assert "continue-on-error: true" in dev and "--strict -r requirements-dev.txt" in dev
    upload = _step_block(security, "- name: Upload SARIF to Code Scanning")
    assert "always() && steps.sarif.outcome == 'success'" in upload
    assert "github.event.pull_request.head.repo.full_name == github.repository" in upload
    assert "github/codeql-action/upload-sarif@v4" in upload and "continue-on-error: true" in upload
    assert "wait-for-processing: true" in upload and "category: pip-audit" in upload
    assert "sarif_file: ${{ runner.temp }}/pip-audit.sarif" in upload
    archive = _step_block(security, "- name: Upload audit artifacts")
    assert "if: always()" in archive and "name: pip-audit-report" in archive
    for suffix in (".json", ".log", ".sarif", ".txt", "-dev.txt"):
        assert "${{ runner.temp }}/pip-audit" + suffix in archive


def _audit_script(name: str) -> str:
    step = _step_block(_read_text(SECURITY_YML), "- name: " + name)
    return textwrap.dedent(step.split("run: |\n", 1)[1]) + "\n"


@pytest.mark.parametrize("name", ["Audit installed dependencies (JSON)", "Write audit summary"])
def test_audit_bash_variables_have_unambiguous_utf8_boundaries(name: str) -> None:
    """有些 runner 没装单字节 locale，也要拦住变量名吞掉 UTF-8 首字节的写法。"""
    unsafe = re.findall(r"\$[a-zA-Z_][a-zA-Z0-9_]*[^\x00-\x7f]", _audit_script(name))
    assert not unsafe, f"{name} 的变量紧邻非 ASCII 字符，请用花括号界定变量名: {unsafe}"


def _audit_summary(tmp_path: Path, env: dict[str, str]) -> str:
    script = _audit_script("Write audit summary")
    bash = [_bash(), "--noprofile", "--norc", "-e"]
    summary = tmp_path / "summary.md"
    subprocess.run(
        [*bash, "-c", script],
        env={**env, "GITHUB_STEP_SUMMARY": summary.as_posix()},
        check=True,
    )
    text = summary.read_text(encoding="utf-8")

    # CI #53：单字节区域设置下，Bash 可能把中文标点的首字节当作变量名的一部分。
    # 从 stdin 传原始 UTF-8，避开 Windows 的命令行转码。两次输出必须独立。
    other = tmp_path / "summary-latin1.md"
    subprocess.run(
        [*bash, "-s"],
        input=script.encode("utf-8"),
        cwd=tmp_path,
        env={
            **env,
            "LC_ALL": "en_US.ISO-8859-1",
            "RUNNER_TEMP": ".",
            "GITHUB_STEP_SUMMARY": other.name,
        },
        check=True,
    )
    assert other.read_text(encoding="utf-8") == text
    return text


def test_audit_summary_preserves_sarif_id_and_archive_failure(tmp_path: Path) -> None:
    text = _audit_summary(
        tmp_path,
        {
            **os.environ,
            "RUNNER_TEMP": tmp_path.as_posix(),
            "GATE": "success",
            "JSON_AUDIT": "success",
            "AUDIT_EXIT": "0",
            "SARIF": "success",
            "UPLOAD": "success",
            "SARIF_ID": "4217",
            "ARCHIVE": "failure",
        },
    )
    assert "SARIF ID 为 4217。" in text
    assert "归档 failure。" in text


@pytest.mark.parametrize(
    ("rc", "payload", "gate_rc", "diagnosis"),
    [
        (0, "clean", 0, "SARIF 已生成，无漏洞记录"),
        (1, "findings", 1, "SARIF 已生成，包含漏洞记录"),
        (1, "findings", 2, "SARIF 已生成，包含漏洞记录"),
        (1, "", 2, "未生成 SARIF"),
        (2, "clean", 0, "未生成 SARIF"),
        (0, "broken", 1, "SARIF 转换失败"),
    ],
)
def test_audit_workflow_keeps_text_gate_independent(
    tmp_path: Path, rc: int, payload: str, gate_rc: int, diagnosis: str
) -> None:
    """仅替换外部 pip-audit，重放 Bash、真实转换器、管道退出码和任务摘要。"""
    sample = tmp_path / "sample.json"
    if payload in {"clean", "findings"}:
        findings = [{"id": "PYSEC-2099-1", "fix_versions": []}] if payload == "findings" else []
        dep = {"name": "requests", "version": "1", "vulns": findings}
        write_json(sample, {"dependencies": [dep]})
    else:
        sample.write_text(payload, encoding="utf-8")
    output = tmp_path / "output"
    env = {
        **os.environ,
        "RUNNER_TEMP": tmp_path.as_posix(),
        "TEST_PYTHON": Path(sys.executable).as_posix(),
        "GITHUB_OUTPUT": output.as_posix(),
        "PIP_AUDIT_IGNORE": "one two",
        "RC": str(rc),
        "GATE_RC": str(gate_rc),
    }
    commands = """
    python() { "$TEST_PYTHON" "$@"; }
    pip-audit() {
        case "$*" in
            "--ignore-vuln one --ignore-vuln two --format=json")
                cat "$RUNNER_TEMP/sample.json"
                echo "scanner diagnostics" >&2
                return "$RC" ;;
            "--ignore-vuln one --ignore-vuln two")
                if [[ "$GATE_RC" == 1 ]]; then echo "Found 1 known vulnerability in 1 package"
                elif [[ "$GATE_RC" == 2 ]]; then echo "Execution failed" >&2
                else echo "No known vulnerabilities found"; fi
                return "$GATE_RC" ;;
            *) return 99 ;;
        esac
    }
    """

    def replay(name: str) -> subprocess.CompletedProcess[bytes]:
        return subprocess.run(
            [_bash(), "--noprofile", "--norc", "-e", "-c", commands + _audit_script(name)],
            cwd=REPO_ROOT,
            env=env,
            stdout=subprocess.PIPE,
            check=False,
        )

    scan = replay("Audit installed dependencies (JSON)")
    assert scan.returncode == int(rc > 1 or not payload)
    if scan.returncode:
        assert f"退出码 {rc}）" in scan.stdout.decode("utf-8")
    assert output.read_text().strip() == f"exit_code={rc}"
    assert "scanner diagnostics" in (tmp_path / "pip-audit.log").read_text()
    env["AUDIT_EXIT"] = str(rc)
    env["JSON_AUDIT"] = "failure" if scan.returncode else "success"
    env["SARIF"] = "skipped"
    if not scan.returncode:
        conversion = replay("Convert audit JSON to SARIF")
        env["SARIF"] = "failure" if conversion.returncode else "success"
    assert (tmp_path / "pip-audit.sarif").exists() == (payload in {"clean", "findings"} and rc < 2)
    assert replay("Audit installed dependencies (gate)").returncode == gate_rc
    env["GATE"] = "failure" if gate_rc else "success"
    env["UPLOAD"] = "failure" if env["SARIF"] == "success" else "skipped"
    env["ARCHIVE"] = "success"
    text = _audit_summary(tmp_path, env)
    assert diagnosis in text
    if scan.returncode:
        assert f"退出码 {rc}）" in text
    assert "归档 success。" in text
    assert ("文本门禁通过" in text) == (gate_rc == 0)
    assert ("文本门禁发现已知漏洞" in text) == (gate_rc == 1)
    assert ("未完成有效审计" in text) == (gate_rc == 2)
    assert ("上传或处理失败" in text) == (env["UPLOAD"] == "failure")
    assert ("Code Scanning 未上传" in text) == (env["UPLOAD"] == "skipped")


def test_governance_profiles_are_blocking_and_cover_all_three_systems() -> None:
    ci = _read_text(CI_YML)
    job = _job_section(ci, "  test:", "  typecheck:")
    assert "os: [ubuntu-latest, windows-latest, macos-latest]" in job
    assert 'python-version: ["3.10", "3.11", "3.12", "3.13"]' in job
    assert "GOLDEN_PROFILE: ${{ matrix.python-version == '3.12' && 'full' || 'fast' }}" in job
    run = _step_block(job, "- name: Run tests with coverage")
    assert "python -m tools.verify --ci ${{ env.GOLDEN_PROFILE }} --junitxml=junit.xml" in run
    assert "continue-on-error:" not in job and "if:" not in run
    assert "junit-golden.xml" in _step_block(job, "- name: Upload junit artifact")


def test_optional_jobs_do_not_collect_real_image_snapshots() -> None:
    for workflow, marker in (
        (_job_section(_read_text(CI_YML), "  extras:", "  e2e:"), "Run tests with coverage"),
        (_read_text(EXTRAS_HEALTH_YML), "Run extras tests with coverage + junit"),
    ):
        step = _step_block(workflow, f"- name: {marker}")
        assert '-m "not e2e and not golden_cv"' in step
    release = _step_block(_read_text(RELEASE_YML), "- name: Run fast test subset")
    assert '-m "not slow and not e2e and not golden"' in release


def test_ci_test_job_uploads_junit_per_leg() -> None:
    """test job 必须逐腿产出并上传 junit，且把本腿结果写进 job summary。

    coverage-* 产物只含 coverage.xml，因此「这条腿挂在哪一行」可查、但「为什么挂」
    不可查：2026-10-23 的 12 腿产物里 macos-py3.10 / windows-py3.10 有 6 行分支
    未覆盖，无法区分用例失败、fixture 报错还是根本没跑。反例护栏：junit 缺失/损坏
    时摘要步骤只发 notice 并以 0 退出——真正的门禁是 pytest 退出码，不让诊断步骤
    反过来制造第二条红。
    """
    test_job = _job_section(_read_text(CI_YML), "  test:", "  typecheck:")
    assert "--junitxml=junit.xml" in test_job, (
        "test job 的 pytest 步骤缺少 --junitxml：腿挂了也拿不到失败清单，只能靠猜"
    )
    assert "name: junit-${{ matrix.os }}-py${{ matrix.python-version }}" in test_job, (
        "junit 必须逐腿独立成产物（勿塞进 coverage-* 产物：那会破坏"
        "「coverage 产物只含 coverage.xml」这一跨腿比对前提）"
    )
    assert "- name: Summarize leg test outcome" in test_job, (
        "缺少逐腿结果摘要步骤：12 条腿的失败点不会出现在 job summary 上"
    )


def test_windows_summary_can_report_chinese_failures_from_both_rounds(tmp_path: Path) -> None:
    """#46 的第二个红灯来自 cp1252 编码摘要。用真实脚本和两份 JUnit 复现。"""
    step = _step_block(_read_text(CI_YML), "- name: Summarize leg test outcome")
    script = textwrap.dedent(step.split("<<'PY'\n", 1)[1].split("\n          PY", 1)[0])
    summary = tmp_path / "summary.md"
    for filename in ("junit.xml", "junit-golden.xml"):
        (tmp_path / filename).write_text(
            '<testsuite tests="1" failures="1"><testcase name="test_x">'
            f'<failure message="快照不一致 {filename}"/></testcase></testsuite>',
            encoding="utf-8",
        )
    result = subprocess.run(
        [sys.executable, "-c", script],
        env={**os.environ, "PYTHONIOENCODING": "cp1252", "GITHUB_STEP_SUMMARY": str(summary)},
        cwd=tmp_path,
        capture_output=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    for filename in ("junit.xml", "junit-golden.xml"):
        assert f"快照不一致 {filename}" in result.stdout.decode("utf-8")
    assert "2 tests, 2 failed" in summary.read_text(encoding="utf-8")


def test_ci_extras_blocks_test_and_coverage_failures() -> None:
    """CI #48 两个平台的 stdio 会话都失败，覆盖率达标仍让任务变绿。"""
    extras_job = _job_section(_read_text(CI_YML), "  extras:", "  e2e:")
    assert not re.search(r"^\s*continue-on-error:", extras_job, re.MULTILINE)
    step = _step_block(extras_job, "- name: Run tests with coverage")
    assert "python -m pytest tests/" in step and "--junitxml=junit.xml" in step
    assert "||" not in step and "if:" not in step


def test_extras_check_models_before_opening_stdio() -> None:
    """模型导入失败会使 face_recognition 调用 quit()，阻塞在 MCP 的 stdin 上。"""
    assert _setup_commands("extras") == [
        "-m pip install --upgrade pip",
        "-m pip install -r .github/requirements-extras.txt",
        "-c import face_recognition_models",
    ]
    requirements = _read_text(REPO_ROOT / ".github" / "requirements-extras.txt")
    assert "setuptools<82" in requirements.splitlines()


def test_ci_extras_job_has_unconditional_hard_floor_gate() -> None:
    """extras job 必须有无条件的覆盖率硬门禁步骤（总下限 + 逐模块下限）。"""
    ci_text = _read_text(CI_YML)
    extras_job = _job_section(ci_text, "  extras:", "  e2e:")
    marker = "- name: Coverage gate (hard floors)"
    assert marker in extras_job, (
        "ci.yml extras job 缺少 Coverage gate (hard floors) 步骤——extras 硬门禁被移除"
    )
    lines = extras_job.splitlines()
    gate_start = next(i for i, ln in enumerate(lines) if marker in ln)
    next_step = next(
        (i for i, ln in enumerate(lines[gate_start + 1 :], gate_start + 1) if "- name:" in ln),
        len(lines),
    )
    gate_block = "\n".join(lines[gate_start:next_step])
    # if: always() 是无条件执行的保障（即使 pytest 步骤失败/被取消也评估门禁），
    # 允许；其余条件（如 strict sentinel 条件化）意味着门禁可能被跳过，禁止。
    gate_conditions = re.findall(r"^\s*if:\s*(.+)$", gate_block, re.MULTILINE)
    conditional = [c for c in gate_conditions if c.strip() != "always()"]
    assert not conditional, (
        f"覆盖率硬门禁步骤被条件化执行（{conditional}，如仅 sentinel 锁存在时）——"
        "M-12 要求它无条件生效，锁机制只能做加严升级"
    )
    assert gate_conditions == ["always()"]
    assert "continue-on-error:" not in gate_block
    assert gate_block.strip().endswith("run: python -m tools.coverage_policy --gate")
    strict = _step_block(extras_job, "- name: Strict coverage gate")
    assert "if: needs.check-strict.outputs.strict == 'true'" in strict
    assert "run: python -m tools.coverage_policy --gate --strict" in strict
    assert "||" not in gate_block + strict


def test_frozen_coverage_policy() -> None:
    """在独立的验收数据上锁定下限。运行时只读 tools.coverage_policy。"""
    from tools import coverage_policy as policy

    assert policy.MAIN_FLOOR == MAIN_FAIL_UNDER
    assert policy.EXTRAS_FLOOR == EXTRAS_OVERALL_FLOOR
    assert policy.STRICT_FLOOR == 60
    assert policy.MODULE_FLOORS == PER_MODULE_FLOORS
    paths = EXTRAS_INCLUDE_LIST.split(",")
    assert list(policy.MODULE_PATHS.values()) == paths
    assert set(policy.MODULE_PATHS) == EXTRAS_SOURCE_MODULES
    assert set(policy.OMIT) == MAIN_OMIT_ALLOWED
    assert all((REPO_ROOT / path).is_file() for path in paths)
    report = _read_rc(EXTRAS_RC)["report"]
    assert report["include"].split() == paths
    assert policy.gates(strict=False) == [(EXTRAS_INCLUDE_LIST, 50), *PER_MODULE_FLOORS.items()]
    assert policy.gates(strict=True) == [(EXTRAS_INCLUDE_LIST, 60)]


@pytest.mark.parametrize(
    ("filename", "good", "bad"),
    [
        (".coveragerc", "fail_under = 80", "fail_under = 79"),
        (".coveragerc-extras", "webui/app.py", "webui/app.wrong"),
        ("codecov.yml", "!flashgaze/core/xlsx_exporter.py", "!flashgaze/core/xlsx_exporter/**"),
        ("docs/extras-governance.md", "**82**", "**11**"),
        ("docs/extras-governance.md", "70%", "40%"),
    ],
)
def test_policy_detects_drift(tmp_path: Path, filename: str, good: str, bad: str) -> None:
    from tools import coverage_policy as policy

    for relative in policy.OUTPUTS:
        path = tmp_path / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(REPO_ROOT / relative, path)
    assert policy.sync(tmp_path, write=False) == []
    changed = tmp_path / filename
    changed.write_text(_read_text(changed).replace(good, bad), encoding="utf-8")
    assert policy.sync(tmp_path, write=False) == [filename]
    assert bad in _read_text(changed)
    assert policy.sync(tmp_path, write=True) == [filename]
    assert policy.sync(tmp_path, write=False) == []
    if filename == "codecov.yml":
        for config in (CODECOV_YML, changed):
            data = config.read_bytes()
            assert data.decode("cp1252") == data.decode("utf-8")
        # 历史故障在手写注释里。同步工具不能在受管区之外静默留下解码错误。
        changed.write_text("# 配置\n" + _read_text(changed), encoding="utf-8")
        for write in (False, True):
            with pytest.raises(ValueError, match="codecov.yml"):
                policy.sync(tmp_path, write=write)


@pytest.mark.parametrize("data", ["missing", "empty", "corrupt", "partial", "low"])
def test_gate_fails_closed(tmp_path: Path, data: str) -> None:
    from coverage import CoverageData

    database = tmp_path / "coverage.db"
    if data in {"empty", "corrupt"}:
        database.write_bytes(b"" if data == "empty" else b"not coverage")
    if data in {"partial", "low"}:
        measured = CoverageData(basename=str(database))
        paths = EXTRAS_INCLUDE_LIST.split(",")
        if data == "partial":
            paths.pop()
        measured.add_arcs({str(REPO_ROOT / path): [(-1, 1), (1, -1)] for path in paths})
        measured.write()
    proc = subprocess.run(
        [sys.executable, "-m", "tools.coverage_policy", "--gate"],
        cwd=REPO_ROOT,
        env={**os.environ, "COVERAGE_FILE": str(database), "PYTHONUTF8": "1"},
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
        timeout=45,
    )
    assert "Traceback" not in proc.stderr
    if data == "low":
        assert proc.returncode == 2 and "coverage failure" in proc.stdout.lower()
    else:
        assert proc.returncode == 1 and "coverage policy:" in proc.stderr
        if data == "partial":
            assert "portrait_engine" in proc.stderr


# ── codecov.yml ──────────────────────────────────────────────────────


def test_codecov_core_patch_no_longer_excludes_mcp_and_app() -> None:
    """codecov patch/core 强制状态不得排除 mcp_server/webui.app（其余 3 模块保留排除）。"""
    codecov = _read_text(CODECOV_YML)
    core = codecov.split("      core:\n")[1].split("flags:")[0]
    paths = re.findall(r'^          - "([^"]+)"', core, re.MULTILINE)
    assert set(paths) == {"flashgaze/**", *("!" + path for path in MAIN_OMIT_ALLOWED)}
    assert "informational: false" in core and "target: 80%" in core


# ── Codecov flag 对齐（ci.yml 投递名 ↔ codecov.yml 声明名）─────────────


def _matrix_values(job: str, key: str) -> list[str]:
    match = re.search(rf"^        {key}: \[([^\]]+)\]", job, re.MULTILINE)
    assert match, f"缺少矩阵维度 {key}"
    return [value.strip(' "') for value in match[1].split(",")]


def test_codecov_uploads_match_all_coverage_artifacts() -> None:
    """按生产任务展开预期值，捕捉漏传、重复、主任务与 extras 混用或 flag 错配。"""
    ci = _read_text(CI_YML)
    main = _job_section(ci, "  test:", "  typecheck:")
    extras = _job_section(ci, "  extras:", "  e2e:")
    assert "  codecov:\n" in ci
    upload = ci.split("\n  codecov:\n")[1]
    flags = {"ubuntu-latest": "extras-ubuntu", "macos-latest": "extras-macos"}
    assert set(flags.values()) == _declared_codecov_flags(_read_text(CODECOV_YML))
    expected = []
    for producer, prefix in ((main, ""), (extras, "extras-")):
        step = _step_block(producer, "- name: Upload coverage artifact")
        pattern = "coverage-" + prefix + "${{ matrix.os }}-py${{ matrix.python-version }}"
        assert f"name: {pattern}" in step and "path: coverage.xml" in step
        for os_name in _matrix_values(producer, "os"):
            for version in _matrix_values(producer, "python-version"):
                expected.append((prefix + os_name, version, flags[os_name] if prefix else os_name))
    sources = _matrix_values(upload, "source")
    actual = [
        (source, version, source)
        for source in sources
        for version in _matrix_values(upload, "python-version")
    ]
    for row in re.findall(r"^          - (\{.+\})$", upload, re.MULTILINE):
        entry = json.loads(row)
        assert entry["source"] not in sources  # include 须新增独立行，不能覆盖 3.12 主矩阵
        actual.append((entry["source"], entry["python-version"], entry["flag"]))
    assert len(expected) == 14 and sorted(actual) == sorted(expected)
    assert "REPORT: coverage-${{ matrix.source }}-py${{ matrix.python-version }}" in upload
    assert "name: ${{ env.REPORT }}" in _step_block(upload, "- name: Download coverage artifact")
    send = _step_block(upload, "- name: Upload coverage to Codecov")
    assert "name: ${{ env.REPORT }}" in send
    assert "flags: ${{ matrix.flag || matrix.source }}" in send
    assert "files: ${{ runner.temp }}/report/coverage.xml" in send
    assert "disable_search: true" in send and "fail_ci_if_error: false" in send


def test_codecov_oidc_is_isolated_from_test_execution() -> None:
    ci = _read_text(CI_YML)
    assert "CODECOV_TOKEN" not in ci
    producers, upload = ci.split("\n  codecov:\n")
    assert "id-token:" not in producers and "codecov/codecov-action@" not in producers
    assert "needs: [test, extras]" in upload and "runs-on: ubuntu-latest" in upload
    assert "continue-on-error: true" in upload and "fail-fast: false" in upload
    assert "github.event.pull_request.head.repo.full_name == github.repository" in upload
    assert "github.actor != 'dependabot[bot]'" in upload
    assert "github.event.pull_request.user.login != 'dependabot[bot]'" in upload
    assert "permissions:\n      contents: read\n      id-token: write" in upload
    assert upload.count(": write") == 1 and "persist-credentials: false" in upload
    assert "use_oidc: true" in upload and "codecov/codecov-action@v5" in upload
    assert "actions/download-artifact@" in upload and "run-id:" not in upload
    assert "path: ${{ runner.temp }}/report" in upload
    assert "setup-flashgaze" not in upload and "python -m" not in upload


@pytest.mark.parametrize("data", [None, b"", b"<coverage/>"])
def test_codecov_requires_the_downloaded_xml(tmp_path: Path, data: bytes | None) -> None:
    """即使工作树已有同名文件，也必须使用同一次运行下载的独立产物。"""
    upload = _read_text(CI_YML).split("\n  codecov:\n")[1]
    step = _step_block(upload, "- name: Check coverage file")
    script = textwrap.dedent(step.split("run: |\n", 1)[1])
    (tmp_path / "coverage.xml").write_bytes(b"<old/>")
    folder = tmp_path / "report"
    folder.mkdir()
    if data is not None:
        (folder / "coverage.xml").write_bytes(data)
    result = subprocess.run(
        [_bash(), "--noprofile", "--norc", "-e", "-c", script],
        cwd=tmp_path,
        env={**os.environ, "RUNNER_TEMP": tmp_path.as_posix(), "REPORT": "coverage-test"},
        capture_output=True,
        check=False,
    )
    assert (result.returncode == 0) == bool(data)
    assert (b"::warning::coverage-test" in result.stdout) == (not data)
    assert upload.index("Download coverage artifact") < upload.index("Check coverage file")
    assert upload.index("Check coverage file") < upload.index("Upload coverage to Codecov")
    assert "if:" not in _step_block(upload, "- name: Upload coverage to Codecov")
    assert "CHECK: ${{ steps.check.outcome }}" in upload


# ── requirements-dev.txt（测量引擎口径）───────────────────────────────


def test_coverage_engine_is_pinned_to_single_version() -> None:
    """coverage 必须钉死单版本，避免 12 腿矩阵解析出两个测量引擎。

    回归实证：coverage 7.17.0（2026-10-22）起 requires-python >=3.11，未钉版时
    2026-10-23 那轮 12 份 coverage.xml 的 version 属性分裂成 7.16.2（py3.10 腿）
    与 7.17.0（其余腿），跨腿覆盖率不再同口径——差异无法区分「代码变了」还是
    「引擎变了」。反例：写成区间（>=…/<…）同样判红，因为 resolver 仍可能按
    requires-python 分腿选到不同版本。
    """
    entries = [
        ln.strip()
        for ln in _read_text(DEV_REQ).splitlines()
        if ln.strip() and not ln.strip().startswith("#")
    ]
    specs = [e for e in entries if re.match(r"^coverage(\[[^\]]*\])?[=<>!~]", e)]
    assert len(specs) == 1, (
        f"requirements-dev.txt 必须且只能有一条 coverage 声明，实际 {specs}；"
        "不钉版时 pytest-cov 的 coverage 由 resolver 按各腿 requires-python 选择"
    )
    assert "==" in specs[0], (
        f"coverage 必须钉死单版本（实际 {specs[0]}）；"
        "解除此约束的前提见该文件注释与 docs/agent-context/pitfalls.md"
    )


def test_static_analysis_tools_are_pinned_to_single_version() -> None:
    """ruff / mypy / types-requests 必须钉死单版本，让静态 job 的红灯可归因。

    回归实证：2026-10-23 CI 的 lint job 装 ruff 0.16.10、开发机装 0.16.4，两个静态
    job 同时红而本地全绿。事后查明根因是平台盲区而非版本（EXE001 要看文件 exec 位，
    NTFS 无该语义、本地 `ruff check --select EXE001` 恒不报；mypy 按运行平台解析
    typeshed 的 win32 分支，`_winapi.CreateJunction` 只在 Linux 视角报错），但区间式
    约束让「先怀疑版本」成了无法排除的第一步——钉版把这条归因成本一并消掉。
    反例：任一条改回区间（>=…/<…）即判红，resolver 仍会在 CI 与本地各选一版。
    """
    entries = [
        ln.strip()
        for ln in _read_text(DEV_REQ).splitlines()
        if ln.strip() and not ln.strip().startswith("#")
    ]
    for pkg in ("ruff", "mypy", "types-requests"):
        specs = [e for e in entries if re.match(rf"^{re.escape(pkg)}[=<>!~]", e)]
        assert len(specs) == 1, (
            f"requirements-dev.txt 必须且只能有一条 {pkg} 声明，实际 {specs}；"
            "不钉版时 CI 与开发机会由 resolver 各选一版，静态 job 红灯无法归因"
        )
        assert "==" in specs[0], (
            f"{pkg} 必须钉死单版本（实际 {specs[0]}）；"
            "升级走 dependabot 评审后改钉新单版本，解除前提见该文件注释与 pitfalls §3.8"
        )


def test_pytest_engine_is_pinned_out_of_known_bad_combination() -> None:
    """pytest / pytest-benchmark 必须钉死单版本，且钉住的版本不得是已知不兼容版。

    回归实证：区间式 ``pytest>=7.4.0,<10`` 让 nightly 自动吃到 2026-10-27T21:30:19Z
    刚发布的 pytest 9.2.0，25 分钟后 benchmark run 40590781626 的 step 8 用 1 秒判红
    （rc=1），而同一个 sha 的前两轮 nightly 都是绿的——红灯完全来自 resolver 换引擎。
    机制见 PYTEST_BENCHMARK_INCOMPATIBLE 注释：pytest 删私有 ``_nodeid``，
    pytest-benchmark 还在读它。

    反例有两条方向，缺一不可：
    - 改回区间式（``>=7.4.0,<10`` / ``>=4.0,<6``）→ 钉版断言判红；
    - 写 ``pytest==9.2.0`` → **只查 ``==`` 的守卫会照样放行并把 job 重新打红**，
      这条由已知不兼容集合拦下，也是本用例不是既有钉版用例复制品的凭证。
    删掉 requirements-dev.txt 注释里的取证 run 号或上游 issue 号同样判红——
    留下钉版而丢掉出处，下一轮就会把这条约束当成无来由的保守再改回去。
    """
    text = _read_text(DEV_REQ)
    entries = [
        ln.strip() for ln in text.splitlines() if ln.strip() and not ln.strip().startswith("#")
    ]
    pytest_specs = [e for e in entries if re.match(r"^pytest[=<>!~]", e)]
    assert len(pytest_specs) == 1, (
        f"requirements-dev.txt 必须且只能有一条 pytest 声明，实际 {pytest_specs}；"
        "区间式会让 nightly 在无人改代码时换掉测试引擎，红灯无从归因"
    )
    spec = pytest_specs[0]
    assert "==" in spec, (
        f"pytest 必须钉死单版本（实际 {spec}）；解除前提见该文件注释与 pitfalls §3.14"
    )
    pinned = re.match(r"^pytest==([^,\s;]+)", spec)
    assert pinned is not None, f"无法从 {spec} 解析出钉住的 pytest 版本号"
    assert pinned.group(1) not in PYTEST_BENCHMARK_INCOMPATIBLE, (
        f"pytest 钉在了已知会打死 benchmark fixture 的版本 {pinned.group(1)}："
        "pytest-benchmark 读私有 _nodeid 而 pytest 已删除它（CI run 40590781626）。"
        "抬钉前须在一次性 venv 重跑合成探针并覆盖四条 Python 腿，"
        f"解除后把 {pinned.group(1)} 移出 PYTEST_BENCHMARK_INCOMPATIBLE"
    )

    bench_specs = [e for e in entries if re.match(r"^pytest-benchmark[=<>!~]", e)]
    assert len(bench_specs) == 1, f"必须且只能有一条 pytest-benchmark 声明，实际 {bench_specs}"
    assert "==" in bench_specs[0], (
        f"pytest-benchmark 必须钉死单版本（实际 {bench_specs[0]}）：它是基准测量引擎，"
        "fullname 是 --benchmark-compare 与 gh-pages 趋势序列的 join key，"
        "版本漂移可能导致 PR 基准或历史趋势无法按用例匹配"
    )

    for token in ("40590781626", "#321"):
        assert token in text, (
            f"requirements-dev.txt 缺少取证出处 {token}：钉版注释必须自带因果链，"
            "否则下一轮会把这条约束当成没有来由的保守而改回区间式"
        )


# ── .github/workflows/extras-health.yml（夜间治理链路）──────────────────


def _step_with_blocks(text: str, action_contains: str) -> list[str]:
    """截取每个 ``uses: *<action_contains>*`` step 的 ``with:`` 入参文本块。

    纯行文本实现（不 import yaml）：PyYAML 未出现在 requirements-dev.txt / pyproject.toml，
    CI 各腿只靠传递依赖拿到它，不能把契约测试挂在它身上——与本文件既有的
    ``_read_text`` / ``_job_section`` / ``_declared_codecov_flags`` 同一范式。
    """
    lines = text.splitlines()
    blocks: list[str] = []
    for i, ln in enumerate(lines):
        stripped = ln.strip()
        if not stripped.startswith("uses:") or action_contains not in stripped:
            continue
        # 向后找紧跟的 with:，遇到下一个 step（"- " 开头）即停
        j = i + 1
        while j < len(lines) and lines[j].strip() != "with:":
            if lines[j].lstrip().startswith("- "):
                break
            j += 1
        assert j < len(lines) and lines[j].strip() == "with:", (
            f"{action_contains} 的 step 没有 with: 入参块，切片逻辑需复核"
        )
        with_indent = len(lines[j]) - len(lines[j].lstrip())
        collected: list[str] = []
        k = j + 1
        while k < len(lines):
            cur = lines[k]
            if cur.strip() and len(cur) - len(cur.lstrip()) <= with_indent:
                break
            collected.append(cur)
            k += 1
        blocks.append("\n".join(collected))
    return blocks


def _with_keys(block: str) -> set[str]:
    """取 with: 块里的入参键名（行首缩进层级的 ``key:``）。"""
    keys: set[str] = set()
    for ln in block.splitlines():
        if not ln.strip() or ln.lstrip().startswith("#"):
            continue
        match = re.match(r"^\s+([A-Za-z0-9_-]+):", ln)
        if match is not None:
            keys.add(match.group(1))
    return keys


def _benchmark_action_inputs_ok(block: str) -> bool:
    """benchmark action 的入参必须用合法名，且不含本仓库曾误用过的非法名。"""
    keys = _with_keys(block)
    return "output-file-path" in keys and not (keys & BENCHMARK_UNDECLARED_INPUTS)


def test_extras_health_benchmark_action_uses_declared_inputs() -> None:
    """extras-health 的 gh-pages 推送步骤必须用 action 真实存在的入参名。

    回归实证（CI run 40031692874，该 workflow 的首次运行）：runner 原文先报
    ``Unexpected input(s) 'output-storage', 'raw-data-file'``，再报
    ``Invalid value for 'output-file-path' input: ... is not a file``——因为
    ``rhysd/github-action-benchmark`` 根本没有 ``raw-data-file`` 这个入参，必填的
    ``output-file-path`` 于是回退成仓库目录。后果是趋势图从未落盘（gh-pages 存在，
    ``dev/extras-health/`` 404），而 CI 里只留下一条没有 annotation 的 step 失败。
    同仓库 benchmark.yml 用的是 ``output-file-path`` 且长期成功，是现成参照物。
    """
    blocks = _step_with_blocks(_read_text(EXTRAS_HEALTH_YML), "rhysd/github-action-benchmark")
    assert blocks, "extras-health.yml 里没有 benchmark action 步骤，切片逻辑需复核"
    for block in blocks:
        assert _benchmark_action_inputs_ok(block), (
            f"benchmark action 入参非法：缺 output-file-path 或含 {sorted(BENCHMARK_UNDECLARED_INPUTS)} "
            f"中的非法键，实际键为 {sorted(_with_keys(block))}；"
            "action 会静默忽略未知入参并把 output-file-path 回退成目录，趋势图永不落盘"
        )

    # 反例 1：删掉 output-file-path，谓词必须返回 False（否则守卫是恒真的假绿）。
    dropped = "\n".join(
        ln for ln in blocks[0].splitlines() if not ln.lstrip().startswith("output-file-path:")
    )
    assert not _benchmark_action_inputs_ok(dropped), (
        "去掉 output-file-path 后谓词仍为真——守卫形同虚设"
    )
    # 反例 2：把合法键改回曾经误用的 raw-data-file，同样必须被拦下。
    reverted = blocks[0].replace("output-file-path:", "raw-data-file:")
    assert not _benchmark_action_inputs_ok(reverted), (
        "改回 raw-data-file 后谓词仍为真——守卫形同虚设"
    )


def _github_output_offenders(name: str, text: str) -> list[str]:
    """找出「引号 heredoc 体内以 ``$VAR`` 形式引用 GITHUB_OUTPUT/GITHUB_ENV」的位置。

    引号定界符（``<<'PY'``）会让 bash **不做变量展开**，于是 Python 侧看到的
    ``"$GITHUB_OUTPUT"`` 是字面量文件名：写入成功、进程 0 退出、step 恒绿，而
    ``steps.<id>.outputs.*`` 永远为空。
    """
    offenders: list[str] = []
    lines = text.splitlines()
    for i, ln in enumerate(lines):
        match = re.search(r"<<-?\s*'([A-Za-z_][A-Za-z0-9_]*)'", ln)
        if match is None:
            continue
        delim = match.group(1)
        for offset, body_ln in enumerate(lines[i + 1 :], start=1):
            if body_ln.strip() == delim:
                break
            if re.search(r"\$GITHUB_(OUTPUT|ENV)\b", body_ln):
                offenders.append(f"{name}:{i + 1 + offset}: {body_ln.strip()}")
    return offenders


def test_no_workflow_writes_github_output_inside_quoted_heredoc() -> None:
    """workflow 里不得在引号 heredoc 中用 ``$GITHUB_OUTPUT`` 字面量写步骤输出。

    回归实证（extras-health.yml 的 Evaluate health 步骤）：
    ``python - <<'PY'`` 里写 ``open("$GITHUB_OUTPUT", "a")``，Python 打开的是字面叫
    ``$GITHUB_OUTPUT`` 的文件，进程 0 退出所以 collect job 恒绿；而
    ``steps.eval.outputs.{decision,write_lock,clear_lock,create_issue,close_issue}``
    永远为空 → 写/清 sentinel 锁、建/关 tracking Issue 四处步骤从未执行过一次，
    extras-governance.md §4 的 R4 熔断加严链路整条是死的。
    """
    offenders: list[str] = []
    for yml in sorted(WORKFLOWS_DIR.glob("*.yml")):
        offenders.extend(_github_output_offenders(yml.name, _read_text(yml)))
    assert not offenders, (
        f"引号 heredoc 里出现了不会展开的 $GITHUB_OUTPUT/$GITHUB_ENV：{offenders}；"
        '改用 os.environ["GITHUB_OUTPUT"]，或去掉定界符引号（但会把整段脚本暴露给 shell 展开）'
    )

    # 边界：块外直写 ``echo ... >> "$GITHUB_OUTPUT"`` 是合法写法，不得误伤。
    # 这几条断言同时排除「根本没扫到 run 块」的假绿——证明这些写法确实存在。
    for legit in (CI_YML, BENCHMARK_YML, RELEASE_YML):
        assert '"$GITHUB_OUTPUT"' in _read_text(legit), (
            f"{legit.name} 不再有块外直写 $GITHUB_OUTPUT 的写法，本用例的边界覆盖需复核"
        )

    # 反例：同一个字面量放进引号 heredoc 里必须被抓到。
    synthetic = (
        "        run: |\n"
        "          python - <<'PY'\n"
        '          open("$GITHUB_OUTPUT", "a")\n'
        "          PY\n"
    )
    assert _github_output_offenders("synthetic.yml", synthetic), (
        "谓词抓不到引号 heredoc 里的 $GITHUB_OUTPUT——守卫形同虚设"
    )
    # 反例的对称面：os.environ 写法（无 $）必须放行，否则守卫会误伤正确修复。
    fixed = (
        "        run: |\n"
        "          python - <<'PY'\n"
        '          open(os.environ["GITHUB_OUTPUT"], "a")\n'
        "          PY\n"
    )
    assert not _github_output_offenders("fixed.yml", fixed), (
        "os.environ 写法被误判——守卫会拦住正确修复"
    )


# ── tools/extras_health.py 判定集 ↔ ci.yml 逐模块 floor（夜间治理口径对齐）────


def test_extras_health_judged_modules_match_ci_floors() -> None:
    """测量缺依赖的降级路径不应令 portrait 等观测项误触 R4（run 40134963461）。"""
    from tools import coverage_policy as policy

    floored = {path[:-3].replace("/", ".") for path in PER_MODULE_FLOORS}
    assert set(policy.JUDGED_MODULES) == floored
    assert set(policy.MODULE_PATHS) - floored == {
        "flashgaze.core.deduplicator",
        "flashgaze.core.portrait_engine",
    }
    # 同时覆盖从 tools/ 直接执行与 python -m 两种入口。
    for cwd, module in [(REPO_ROOT, "tools.extras_health"), (REPO_ROOT / "tools", "extras_health")]:
        output = subprocess.check_output(
            [sys.executable, "-c", f"from {module} import JUDGED_MODULES; print(*JUDGED_MODULES)"],
            cwd=cwd,
            text=True,
        )
        assert set(output.split()) == floored


# ── extras-health.yml 的退出码管道 ────────────────────────────────────────

_RC2_GUARD_RE = re.compile(r'\[\s*"\$rc"\s*-ne\s+0\s*\]\s*&&\s*\[\s*"\$rc"\s*-ne\s+2\s*\]')


def _step_block(text: str, marker: str) -> str:
    """按 step 标记切出该步骤的文本（到下一个 `- name:` 为止）。"""
    lines = text.splitlines()
    start = next(i for i, ln in enumerate(lines) if marker in ln)
    end = next(
        (
            i
            for i, ln in enumerate(lines[start + 1 :], start + 1)
            if ln.strip().startswith("- name:")
        ),
        len(lines),
    )
    return "\n".join(lines[start:end])


def _tolerates_critical_only(block: str) -> bool:
    """步骤是否「只把 rc=2 当 critical 放行，其它非零码仍按失败退出」。"""
    if "continue-on-error" in block:
        return False  # 步级开关会连崩溃一起吞掉，那是第二个橡皮图章
    return "|| rc=$?" in block and _RC2_GUARD_RE.search(block) is not None


def test_extras_health_step_tolerates_critical_exit_code() -> None:
    """Evaluate health 步骤必须容忍 tools/extras_health.py 的 critical 退出码 2。

    回归实证（CI run 40134963461）：脚本按对外契约用 rc=2 表达 critical，runner 默认
    `bash -e {0}` 于是把步骤直接判红；写锁 / 建 Issue / 关 Issue 三处步骤都没有
    `if: always()`，整批 skipped——`dcf8c59` 刚把 heredoc 的 $GITHUB_OUTPUT 修通、
    R4 熔断链路仍被自己的退出码第二次掐断，且 nightly 每夜必红。
    """
    block = _step_block(_read_text(EXTRAS_HEALTH_YML), "- name: Evaluate health")
    assert _tolerates_critical_only(block), (
        "Evaluate health 未「只放行 rc=2」：既不能把 critical 当崩溃（熔断步骤会被跳过），"
        "也不能无条件 || true / continue-on-error（真崩溃就不红了）；"
        '需要 `|| rc=$?` 与 `[ "$rc" -ne 0 ] && [ "$rc" -ne 2 ]` 两段'
    )

    # 反例 1：把守护条件写成「rc 不等于 0 就失败」→ 应判红（回到 CI run 40134963461 的状态）。
    fatal_any = 'python x || rc=$?\nif [ "$rc" -ne 0 ]; then exit "$rc"; fi'
    assert not _tolerates_critical_only(fatal_any), "rc=2 被当崩溃时守卫仍放行——假绿"

    # 反例 2：无条件 || true（崩溃也被吞掉）→ 同样必须判红。
    swallow = "python x || true"
    assert not _tolerates_critical_only(swallow), "|| true 吞掉崩溃时守卫仍放行——假绿"

    # 反例 3：改回步级 continue-on-error → 判红。
    coe = _step_block(_read_text(EXTRAS_HEALTH_YML), "- name: Run extras tests with coverage")
    assert "continue-on-error" in coe, (
        "采集步骤的 continue-on-error: true 丢失——本用例的反例 3 依赖它作为对照存在"
    )
    assert not _tolerates_critical_only(coe), "带 continue-on-error 的步骤不该被认作已兜住 rc"


def test_ci_extras_job_timeout_covers_measured_macos_leg() -> None:
    """extras job 的超时预算不得低于 40 分钟——但 40 是**余量天花板**，不是实测需求。

    实测需求由 run 40183752144 / 40186485850 / 40189037679 三轮给出（macOS job 661~882s、
    测试步 375~505s，三轮全部跑完），前置两轮都只拿到下界：
    原 20 分钟会在 58% 进度处杀掉 macOS 腿。

    回归实证（CI run 40107357212）：`extras (macos-latest, py3.12)` 全程 20m28s、被 runner
    在 20 分钟上限处取消，随后 `if: always()` 的 Coverage gate 报「无覆盖率数据」——看着像
    门禁失败，其实是超时派生红。同 628 条用例子集 ubuntu 97s vs macOS 824s（8.5 倍），
    当时按线性外推得整 job ≈31 分钟。

    该外推已被 CI run 40174423841 证伪：抬到 40 后同一腿的测试步独自跑到 2091s 仍未结束。
    本用例因此既不宣称 40 等于需求、也不许把「再抬预算」当成修法——真正的修法在
    test_hybrid_scorer_keeps_heavy_optional_hosts_out_of_module_level 那一侧。
    """
    extras_job = _job_section(_read_text(CI_YML), "  extras:", "  e2e:")
    match = re.search(r"^    timeout-minutes:\s*(\d+)", extras_job, re.MULTILINE)
    assert match is not None, (
        "extras job 缺少 timeout-minutes：无上限会让卡死的腿长期占用 macOS runner"
    )
    value = int(match.group(1))
    assert value >= EXTRAS_JOB_TIMEOUT_MINUTES, (
        f"extras job timeout-minutes={value} 低于既定余量下限 {EXTRAS_JOB_TIMEOUT_MINUTES} 分钟；"
        "实测需求是 ≤15 分钟量级（三轮 661~882s），40 是给 extras 用例集合增长留的天花板，"
        "调小前须重新取证，不得为了「让它别看板上红」而回退"
    )
    # 门禁数字必须与取证 run 绑定（本仓库惯例），防止注释被删后数字失去出处。
    assert EXTRAS_TIMEOUT_EVIDENCE_RUN in extras_job, (
        f"extras job 注释缺少 CI run {EXTRAS_TIMEOUT_EVIDENCE_RUN} 引用："
        "timeout 数值会重新变成无出处的自选数字"
    )
    # 证伪记录同样要绑定：否则「58% 停点线性外推出 31 分钟」这套已被实测推翻的算法
    # 会重新伪装成依据，下一个人又会照着它把预算算小。
    assert EXTRAS_TIMEOUT_FALSIFIED_RUN in extras_job, (
        f"extras job 注释缺少证伪 run {EXTRAS_TIMEOUT_FALSIFIED_RUN} 引用："
        "被实测推翻的外推会重新被当成依据"
    )
    # 三个 run 号齐了才讲得清这个数字的来历：起点、证伪、实测。缺实测那一个，注释就退回到
    # 「40 是实测需求」这句被自己推翻的话上，下一个人会以为没有下调空间。
    assert EXTRAS_TIMEOUT_MEASURED_RUN in extras_job, (
        f"extras job 注释缺少实测 run {EXTRAS_TIMEOUT_MEASURED_RUN} 引用："
        "40 分钟会重新被误读成实测需求，而不是余量天花板"
    )


# ── spawn worker 的导入闭包 ───────────────────────────────────────────────

# 这三个宿主模块各自在**模块级**探测一个重可选依赖：deduplicator → imagededup、
# portrait_engine → face_recognition(dlib)、vlm_client → litellm。
HEAVY_OPTIONAL_HOSTS: tuple[str, ...] = ("deduplicator", "portrait_engine", "vlm_client")

# 只认出现在第 0 列的导入：`if TYPE_CHECKING:` 块内与函数体内的都带缩进，不执行、不进
# worker 冷启动闭包，因此不在此列。
_MODULE_LEVEL_HOST_IMPORT_RE = re.compile(
    r"from flashgaze\.core import [^\n]*\b(?:deduplicator|portrait_engine|vlm_client)"
    r"|from flashgaze\.core\.(?:deduplicator|portrait_engine|vlm_client) import"
    r"|^import flashgaze\.core\.(?:deduplicator|portrait_engine|vlm_client)"
)


def _module_level_host_imports(text: str) -> list[str]:
    """返回写在模块顶层（第 0 列）的重可选依赖宿主模块导入行。"""
    return [line for line in text.splitlines() if _MODULE_LEVEL_HOST_IMPORT_RE.match(line)]


def test_hybrid_scorer_keeps_heavy_optional_hosts_out_of_module_level() -> None:
    """hybrid_scorer 不得在模块顶层导入三个重可选依赖的宿主模块。

    回归实证（CI run 40174423841）：`extras (macos-latest, py3.12)` 的测试步跑到 2091s 仍未
    结束、被 40 分钟预算杀掉，而同一条命令在 ubuntu 只要 404s。差额不是 macOS 天生慢
    （默认矩阵同平台只差 1.46 倍），而是 spawn worker 按 module+qualname **重导入**本模块时，
    把模块级导入的 imagededup / face_recognition / litellm 又付了一遍，乘在「池数 × worker 数」
    上（tests/test_hybrid_scorer.py 一条用例即 10 次 score_batch × 4 worker = 40 次 spawn）。
    动态侧的等价凭证是 tests/test_worker_import_budget.py（假包 + 落盘哨兵）；本条是它失效时
    仍能指到具体行的静态兜底，且不需要起子进程。
    """
    text = _read_text(HYBRID_SCORER_PY)
    assert _module_level_host_imports(text) == [], (
        "hybrid_scorer 回到模块顶层导入重可选依赖宿主模块——spawn worker 冷启动会逐进程重付"
        " imagededup / face_recognition / litellm 的 import（extras macOS 腿超时的根因）。"
        "类型引用请放 `if TYPE_CHECKING:`，运行时导入请放函数体内。"
    )
    # 反向守卫：绿不能来自「三个模块整体不再被引用」（那等于把功能删了换时长）。
    assert "if TYPE_CHECKING:" in text, (
        "TYPE_CHECKING 块丢失——PortraitEngine / VLMClient 的类型引用会被迫回到运行时导入"
    )
    for host in HEAVY_OPTIONAL_HOSTS:
        assert f"from flashgaze.core.{host} import" in text, (
            f"{host} 在 hybrid_scorer 里的引用整体消失：本用例的绿来自功能被删，不是按需导入"
        )

    # 反例：改动前的形态（Deduplicator 写在第 0 列）必须被抓到。
    regression = (
        "from flashgaze.core.cv_engine import CVEngine\n"
        "from flashgaze.core.deduplicator import Deduplicator\n"
    )
    assert _module_level_host_imports(regression) == [
        "from flashgaze.core.deduplicator import Deduplicator"
    ], "反例未被识别——本守卫形同虚设"

    # 反例：函数体内的缩进导入是**合法**形态，不得误报（否则等于把修复本身判成违规）。
    allowed = (
        "    def __init__(self) -> None:\n"
        "        from flashgaze.core.deduplicator import Deduplicator\n"
    )
    assert _module_level_host_imports(allowed) == [], "把函数体内导入误判成模块级导入"


def _private_stdlib_patch_targets(source: str) -> list[str]:
    """列出「把补丁打到 stdlib 模块私有符号上」的位置，形如 ``3: subprocess._text_encoding``。

    只认**补丁目标**（``setattr`` / ``delattr`` 的第二实参，或 monkeypatch 的字符串形式），
    不认读取：``argparse._StoreTrueAction`` 这类 isinstance 用法是另一类、风险更低的问题，
    一并拦会把既有绿测试打成红。项目模块（``hs`` / ``cvm`` 等）的私有属性是合法测试桩，
    必须先按 import 根名与 ``sys.stdlib_module_names`` 取交集才能判定归属。
    """
    tree = ast.parse(source)
    bindings: dict[str, str] = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                bindings[alias.asname or alias.name.split(".")[0]] = alias.name.split(".")[0]
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            root = node.module.split(".")[0]
            for alias in node.names:
                bindings[alias.asname or alias.name] = root
    stdlib_names = {name for name, root in bindings.items() if root in sys.stdlib_module_names}

    offenders: list[str] = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call) or not node.args:
            continue
        func = node.func
        call_name = func.attr if isinstance(func, ast.Attribute) else getattr(func, "id", "")
        if call_name not in {"setattr", "delattr"}:
            continue
        target, *rest = node.args
        attr = rest[0] if rest else None
        if isinstance(target, ast.Name) and target.id in stdlib_names:
            if (
                isinstance(attr, ast.Constant)
                and isinstance(attr.value, str)
                and attr.value.startswith("_")
            ):
                offenders.append(f"{node.lineno}: {target.id}.{attr.value}")
            continue
        # 字符串形式（``monkeypatch.setattr("subprocess._text_encoding", ...)``）：mypy 对这一
        # 形态完全失明，必须在这里补上，否则守卫只挡住了我们看得见的那一半。
        if isinstance(target, ast.Constant) and isinstance(target.value, str):
            dotted = target.value
            head, _, tail = dotted.rpartition(".")
            if head.split(".")[0] in stdlib_names and tail.startswith("_"):
                offenders.append(f"{node.lineno}: {dotted}")
    return offenders


def test_no_test_patches_private_stdlib_api() -> None:
    """tests/ 不得把补丁打到 stdlib 模块的私有符号上。

    回归实证（CI run 42188510332 = ``687756c``）：`tests/test_ci_push_gh_pages.py` 用
    ``monkeypatch.setattr(subprocess, "_text_encoding", ...)`` 模拟非 UTF-8 runner，
    而 ``subprocess._text_encoding`` 是 **3.11 才有的私有函数**——三条 py3.10 腿
    （ubuntu / macos / windows）同时 ``AttributeError`` 判红，其余 9 条腿与 ruff/mypy 全绿。
    两个失明原因叠在一起：① 开发机与 9 条腿都在 3.11+，这是矩阵下限专属的缺陷；
    ② 符号名是 ``setattr`` 的字符串实参而非属性访问，``mypy --python-version 3.10`` 看不见。
    同族教训是 §3.9（`time.sleep(1e9)` 在 py3.10 Win/macOS 立即抛错）与 §3.14（上游 pytest
    9.2.0 删私有 ``_nodeid`` 打死 pytest-benchmark）——上一轮我们为别人删掉的私有符号买单，
    这一轮我们自己又造了一个。
    """
    test_files = sorted(TESTS_DIR.rglob("*.py"))
    # 扫描自身不能恒真：TESTS_DIR 写错会让 rglob 返回空清单，守卫就变成一盏永远绿的灯。
    # 44 = 实测值（tests/ 顶层 42 + tests/e2e 2），留 4 个的余量给文件合并，不给路径失效留活路。
    assert len(test_files) >= 40, f"只扫到 {len(test_files)} 个测试文件——TESTS_DIR 路径失效"

    offenders = [
        f"{path.relative_to(REPO_ROOT).as_posix()} → {hit}"
        for path in test_files
        for hit in _private_stdlib_patch_targets(path.read_text(encoding="utf-8"))
    ]
    assert offenders == [], (
        "测试把补丁打到了 stdlib 私有符号上：这类符号的存在性随小版本变化，"
        "只在矩阵最低版本腿上判红（开发机恒绿）。请改用公开入参或公开 API 表达同一契约"
        "（本轮的替代形态见 tests/test_ci_push_gh_pages.py 的 _run(encoding=...)）："
        f"{'; '.join(offenders)}"
    )

    # 反例一（对象形式）：改动前的形态必须被抓到，否则本守卫形同虚设。
    object_form = (
        "import subprocess\n"
        "def test_x(monkeypatch):\n"
        '    monkeypatch.setattr(subprocess, "_text_encoding", lambda *a: "cp1252")\n'
    )
    assert _private_stdlib_patch_targets(object_form) == ["3: subprocess._text_encoding"], (
        "反例未被识别——本守卫看不见 setattr(模块名, 私有符号) 这一形态"
    )

    # 反例二（字符串形式）：mypy 看不见的那一半，必须由本守卫兜住。
    string_form = (
        "import subprocess\n"
        "def test_x(monkeypatch):\n"
        '    monkeypatch.setattr("subprocess._text_encoding", lambda *a: "cp1252")\n'
    )
    assert _private_stdlib_patch_targets(string_form) == ["3: subprocess._text_encoding"], (
        "反例未被识别——monkeypatch 的字符串目标形态漏检"
    )

    # 误报对照：项目模块（flashgaze.core.hybrid_scorer 的别名 hs）的私有属性是仓库里
    # 大量存在的合法测试桩，把它判红等于把既有绿测试全打成红灯。
    allowed = (
        "import pytest\n"
        "def test_x(monkeypatch, hs):\n"
        '    monkeypatch.setattr(hs, "_evaluate_cv_and_portrait", lambda *a: None)\n'
    )
    assert _private_stdlib_patch_targets(allowed) == [], (
        "把项目模块的私有属性误判成 stdlib 私有符号——守卫范围过宽"
    )


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-v"]))
