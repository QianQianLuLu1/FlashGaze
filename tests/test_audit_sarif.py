"""pip-audit 2.x JSON 到 GitHub Code Scanning 的离线契约。"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

from tests import REPO_ROOT
from tests.factories import write_json


def _convert(directory: Path, rc: int) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "tools.ci.audit_sarif", str(directory), "--exit-code", str(rc)],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )


def test_no_findings_emits_a_real_analysis_and_counts_skips(tmp_path: Path) -> None:
    deps = [
        {"name": "pillow", "version": "12.0.0", "vulns": []},
        {"name": "flashgaze", "skip_reason": "local project"},
    ]
    write_json(tmp_path / "pip-audit.json", {"dependencies": deps, "fixes": []})
    proc = _convert(tmp_path, 0)
    assert proc.returncode == 0, proc.stderr
    sarif = json.loads((tmp_path / "pip-audit.sarif").read_text(encoding="utf-8"))
    assert sarif["version"] == "2.1.0" and sarif["$schema"].endswith("sarif-2.1.0.json")
    (run,) = sarif["runs"]
    assert run["tool"]["driver"]["name"] == "pip-audit"
    assert run["results"] == []
    assert run["properties"] == {"audited": 1, "skipped": 1}


def test_findings_keep_their_package_advisory_and_source_location(tmp_path: Path) -> None:
    first = {
        "id": "PYSEC-2099-1",
        "aliases": ["CVE-2099-0001"],
        "fix_versions": ["8", "9"],
        "description": "Example advisory. " * 100,
    }
    second = {"id": "PYSEC-2099-2", "fix_versions": []}
    deps = [
        {"name": "OpenCV_Python_Headless", "version": "7.1", "vulns": [first, second]},
        {"name": "indirect", "version": "6.0", "vulns": [first]},
    ]
    write_json(tmp_path / "pip-audit.json", {"dependencies": deps, "fixes": []})
    proc = _convert(tmp_path, 1)
    assert proc.returncode == 0, proc.stderr
    sarif = json.loads((tmp_path / "pip-audit.sarif").read_text(encoding="utf-8"))
    (run,) = sarif["runs"]
    descriptors = run["tool"]["driver"]["rules"]
    rules = [rule["id"] for rule in descriptors]
    assert len(set(rules)) == len(rules) == len(run["results"]) == 3
    # GitHub 对规则描述和帮助的要求比通用 SARIF Schema 更严格。
    for rule in descriptors:
        for key in ("shortDescription", "fullDescription", "help"):
            assert 0 < len(rule[key]["text"]) <= 1024
    assert descriptors[0]["fullDescription"]["text"].startswith("Example advisory.")
    assert "8, 9" in descriptors[0]["help"]["text"]
    assert "PYSEC-2099-2" in descriptors[1]["fullDescription"]["text"]
    main, other, indirect = run["results"]
    assert [r["ruleId"] for r in run["results"]] == rules
    assert all(
        value in main["message"]["text"]
        for value in ("opencv-python-headless", "7.1", "PYSEC-2099-1", "CVE-2099-0001", "8, 9")
    )
    assert "PYSEC-2099-2" in other["message"]["text"]
    assert "indirect" in indirect["message"]["text"] and "6.0" in indirect["message"]["text"]
    lines = (REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8").splitlines()
    for result, token in (
        (main, "opencv-python-headless"),
        (other, "opencv-python-headless"),
        (indirect, "dependencies"),
    ):
        (location,) = result["locations"]
        physical = location["physicalLocation"]
        assert physical["artifactLocation"]["uri"] == "pyproject.toml"
        region = physical["region"]
        assert region["startLine"] == region["endLine"]
        line = lines[region["startLine"] - 1]
        assert line[region["startColumn"] - 1 : region["endColumn"] - 1] == token


@pytest.mark.parametrize(
    ("rc", "payload"),
    [
        (1, None),
        (1, '{"dependencies":'),
        (0, "{}"),
        (0, '{"dependencies": []}'),
        (0, '{"dependencies": [{"name":"local","skip_reason":"editable"}]}'),
        (0, '{"dependencies": [{"name":"p","version":"1","vulns":{}}]}'),
        (0, '{"dependencies": [{"name":"p","vulns":[]}]}'),
        (1, '{"dependencies": [{"name":"p","version":"1","vulns":[]}]}'),
        (2, '{"dependencies": [{"name":"p","version":"1","vulns":[]}]}'),
    ],
)
def test_unusable_audit_cannot_publish_an_empty_or_stale_result(
    tmp_path: Path, rc: int, payload: str | None
) -> None:
    output = tmp_path / "pip-audit.sarif"
    output.write_text("previous run", encoding="utf-8")
    if payload is not None:
        (tmp_path / "pip-audit.json").write_text(payload, encoding="utf-8")
    proc = _convert(tmp_path, rc)
    assert proc.returncode != 0 and "conversion failed" in proc.stderr
    assert not output.exists()


@pytest.mark.parametrize(
    ("rc", "vuln"),
    [
        (0, {"id": "PYSEC-2099-1", "fix_versions": []}),
        (1, {"id": "", "fix_versions": []}),
        (1, {"id": "PYSEC-2099-1", "fix_versions": "2.0"}),
        (1, {"id": "PYSEC-2099-1", "fix_versions": [], "aliases": [None]}),
        (1, {}),
    ],
)
def test_inconsistent_or_invalid_vulnerability_is_rejected(
    tmp_path: Path, rc: int, vuln: dict[str, object]
) -> None:
    deps = [{"name": "example", "version": "1", "vulns": [vuln]}]
    write_json(tmp_path / "pip-audit.json", {"dependencies": deps})
    proc = _convert(tmp_path, rc)
    assert proc.returncode != 0 and "conversion failed" in proc.stderr
    assert not (tmp_path / "pip-audit.sarif").exists()
