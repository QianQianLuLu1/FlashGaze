"""验证夜间历史从读取到推送再回读的链路。所有远端都是临时本地裸仓库。"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

from tests.test_ci_push_gh_pages import _commit, _git, _init_pair, _remote_advance, _run
from tests.test_extras_health_rules import CI_REAL, _invoke, _write_coverage

ROOT = Path(__file__).resolve().parents[1]
HISTORY = "dev/extras-health/history.json"


def _history(
    repo: Path, op: str, path: Path, run: int, *, check: bool = True
) -> subprocess.CompletedProcess[str]:
    return _run(
        [
            sys.executable,
            "-m",
            "tools.ci.health_history",
            op,
            "--repo",
            str(repo),
            "--file",
            str(path),
            "--run-id",
            str(run),
        ],
        ROOT,
        env={**os.environ, "PYTHONIOENCODING": "utf-8"},
        check=check,
    )


def _sample(root: Path, run: int) -> Path:
    junit = root / "junit.xml"
    junit.write_text(
        '<testsuite><testcase classname="suite" name="case"/></testsuite>', encoding="utf-8"
    )
    proc = _invoke(
        root,
        _write_coverage(root, CI_REAL),
        "--junit",
        str(junit),
        "--history",
        str(root / "history.json"),
        "--run-id",
        str(run),
        "--pytest-outcome",
        "success",
    )
    assert proc.returncode == 0, proc.stderr
    return root / "health_out" / "history.json"


def test_nightly_roundtrip_retries_and_concurrent_benchmark(tmp_path: Path) -> None:
    bare, pages = _init_pair(tmp_path)
    history = tmp_path / "history.json"
    assert _history(pages, "read", history, 100).stdout.strip() == "fresh=true"
    assert json.loads(history.read_text(encoding="utf-8")) == []
    first = _sample(tmp_path, 100)
    _remote_advance(tmp_path, bare, "concurrent chart")
    _history(pages, "publish", first, 100)
    assert _git(bare, "show", "gh-pages:dev/bench/remote.js") == "concurrent chart"
    sha = _git(bare, "rev-parse", "gh-pages")
    for run in (100, 99):
        assert _history(pages, "read", history, run).stdout.strip() == "fresh=false"
    assert _history(pages, "publish", first, 100, check=False).returncode != 0
    assert _git(bare, "rev-parse", "gh-pages") == sha
    assert _history(pages, "read", history, 101).stdout.strip() == "fresh=true"
    second = _sample(tmp_path, 101)
    _history(pages, "publish", second, 101)
    stored = json.loads(_git(bare, "show", "gh-pages:" + HISTORY))
    assert [s["run_id"] for s in stored] == ["100", "101"]
    assert stored[-1]["decision"] == "recovered"


def test_damaged_history_and_missing_checkout_never_bootstrap(tmp_path: Path) -> None:
    bare, pages = _init_pair(tmp_path)
    history = tmp_path / "history.json"
    _commit(pages, "broken", HISTORY)
    _git(pages, "push", "origin", "gh-pages")
    before = _git(bare, "rev-parse", "gh-pages")
    for repo in (pages, tmp_path / "not-checked-out"):
        p = _history(repo, "read", history, 102, check=False)
        assert p.returncode != 0 and not history.exists()
    assert _git(bare, "rev-parse", "gh-pages") == before


def test_history_refuses_to_replace_concurrent_writes(tmp_path: Path) -> None:
    bare, pages = _init_pair(tmp_path)
    _history(pages, "read", tmp_path / "history.json", 300)
    output = _sample(tmp_path, 300)
    assert _history(pages, "publish", output, 301, check=False).returncode != 0
    _remote_advance(tmp_path, bare, "another writer\n", HISTORY)
    assert _history(pages, "publish", output, 300, check=False).returncode != 0
    assert _git(bare, "show", "gh-pages:" + HISTORY) == "another writer"


def test_history_workflow_requires_nightly_persistence_before_actions() -> None:
    workflow = (ROOT / ".github/workflows/extras-health.yml").read_text(encoding="utf-8")
    collect, more = workflow.split("\n  charts:", 1)
    assert '|| echo "[]"' not in collect
    assert "tools.ci.health_history read" in collect
    assert "--pytest-outcome" in collect and "steps.tests.outcome" in collect
    assert "steps.history.outputs.fresh == 'true'" in collect
    assert "github.event.schedule == '17 19 * * *'" in collect
    assert "github.ref_name == github.event.repository.default_branch" in collect
    publish = collect.index("tools.ci.health_history publish")
    assert publish < collect.index("Publish sentinel state") < collect.index("extras-health.cjs")
    assert collect.count("steps.persist.outcome == 'success'") >= 2
    assert "needs.collect.outputs.published == 'true'" in more
    weekly = more.split("\n  weekly-report:", 1)[1]
    assert "inputs.force_report" in weekly and "tools.ci.health_history read" in weekly
    assert "publish" not in weekly and "needs: collect" not in weekly
