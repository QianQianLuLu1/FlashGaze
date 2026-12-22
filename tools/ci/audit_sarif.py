"""Convert one pip-audit JSON report and its exit status to SARIF 2.1.0."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


def _canonical(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def _regions() -> dict[str, dict[str, int]]:
    """Index this repository's one-requirement-per-line [project] dependencies."""
    project = Path(__file__).resolve().parents[2] / "pyproject.toml"
    regions: dict[str, dict[str, int]] = {}
    in_project = False
    for number, line in enumerate(project.read_text(encoding="utf-8").splitlines(), 1):
        if line.startswith("["):
            in_project = line.strip() == "[project]"
        if not in_project:
            continue
        if not regions:
            match = re.match(r"^\s*(dependencies)\s*=\s*\[", line)
            name = ""  # Anchor for installed packages with no direct declaration.
        else:
            if line.lstrip().startswith("]"):
                break
            match = re.match(r"""^\s*["']([\w.-]+)""", line)
            if not match:
                continue
            name = _canonical(match[1])
        if match:
            regions[name] = {
                "startLine": number,
                "endLine": number,
                "startColumn": match.start(1) + 1,
                "endColumn": match.end(1) + 1,
            }
    if not regions:
        raise ValueError("cannot locate [project] dependencies in pyproject.toml")
    return regions


def _text(value: object, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"missing or invalid {field}")
    return value


def _strings(value: object, field: str) -> list[str]:
    if not isinstance(value, list):
        raise TypeError(f"invalid {field} list")
    return [_text(item, field) for item in value]


def convert(report: object, exit_code: int) -> dict[str, object]:
    if not isinstance(report, dict) or not isinstance(report.get("dependencies"), list):
        raise TypeError("missing dependencies list")
    regions = _regions()
    rules = {}
    results = []
    audited = skipped = 0
    for dep in report["dependencies"]:
        if not isinstance(dep, dict):
            raise TypeError("invalid dependency")
        name = _canonical(_text(dep.get("name"), "name"))
        if "skip_reason" in dep:
            _text(dep["skip_reason"], "skip_reason")
            if dep.get("vulns"):
                raise ValueError(f"skipped package {name} has findings")
            skipped += 1
            continue
        version = _text(dep.get("version"), "version")
        if not isinstance(dep.get("vulns"), list):
            raise TypeError(f"missing or invalid vulns list for {name}")
        audited += 1
        location = {
            "artifactLocation": {"uri": "pyproject.toml"},
            "region": regions.get(name, regions[""]),
        }
        for vuln in dep["vulns"]:
            if not isinstance(vuln, dict):
                raise TypeError(f"invalid vulnerability for {name}")
            advisory = _text(vuln.get("id"), "id")
            aliases = _strings(vuln.get("aliases", []), "aliases")
            fixes = _strings(vuln.get("fix_versions"), "fix_versions")
            rule = f"pip-audit/{name}/{advisory}"
            message = f"{name} {version} is affected by {advisory}."
            description = vuln.get("description")
            if not isinstance(description, str) or not description.strip() or description == "N/A":
                description = message
            remedy = (
                f"Fixed versions include {', '.join(fixes)}."
                if fixes
                else "No fixed version was reported. Review the advisory for mitigations."
            )
            # Code Scanning uses both descriptions and the plain-text help in its alert UI.
            rules[rule] = {
                "id": rule,
                "shortDescription": {"text": f"{name} {advisory}"[:1024]},
                "fullDescription": {"text": description.strip()[:1024]},
                "help": {"text": remedy},
                "properties": {"tags": ["security"]},
            }
            if aliases:
                message += f" Also tracked as {', '.join(sorted(aliases))}."
            message += f" {remedy}"
            if name not in regions:
                message += " Found in the installed environment without a direct declaration."
            results.append(
                {
                    "ruleId": rule,
                    "message": {"text": message},
                    "locations": [{"physicalLocation": location}],
                }
            )
    # pip-audit also exits 1 on execution errors. Only a matching report establishes findings.
    expected_exit = 1 if results else 0
    if not audited or exit_code != expected_exit:
        raise ValueError(
            f"audit exit {exit_code} with {audited} packages and {len(results)} findings"
        )
    run = {
        "tool": {"driver": {"name": "pip-audit", "rules": list(rules.values())}},
        "properties": {"audited": audited, "skipped": skipped},
        "results": results,
    }
    return {
        "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
        "version": "2.1.0",
        "runs": [run],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="directory containing pip-audit.json")
    parser.add_argument("--exit-code", required=True, type=int, help="pip-audit process exit code")
    args = parser.parse_args()
    directory: Path = args.directory
    source = directory / "pip-audit.json"
    output = directory / "pip-audit.sarif"
    try:
        output.unlink(missing_ok=True)
        sarif = convert(json.loads(source.read_text(encoding="utf-8")), args.exit_code)
        pending = output.with_suffix(".sarif.tmp")
        pending.write_text(json.dumps(sarif, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        pending.replace(output)
    except (OSError, TypeError, ValueError) as exc:
        print(f"pip-audit SARIF conversion failed: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
