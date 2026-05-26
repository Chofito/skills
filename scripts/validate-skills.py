#!/usr/bin/env python3
"""Validate the repository's Agent Skills structure.

This script intentionally uses only the Python standard library so it can run in
local shells and CI without dependency installation.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path


NAME_RE = re.compile(r"^[a-z0-9](?:[a-z0-9-]{0,62}[a-z0-9])?$")


@dataclass
class Check:
    status: str
    message: str


@dataclass
class SkillReport:
    name: str
    path: Path
    checks: list[Check]


@dataclass
class RepoReport:
    name: str
    checks: list[Check]


def strip_quotes(value: str) -> str:
    if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
        return value[1:-1]
    return value


def parse_frontmatter(lines: list[str]) -> dict[str, object]:
    data: dict[str, object] = {}
    i = 0
    while i < len(lines):
        line = lines[i]
        if not line.strip() or line.startswith(" "):
            i += 1
            continue

        if ":" not in line:
            i += 1
            continue

        key, raw_value = line.split(":", 1)
        key = key.strip()
        raw_value = raw_value.strip()

        if raw_value in {">", "|"}:
            i += 1
            chunks: list[str] = []
            while i < len(lines) and (lines[i].startswith(" ") or not lines[i].strip()):
                if lines[i].strip():
                    chunks.append(lines[i].strip())
                i += 1
            data[key] = " ".join(chunks)
            continue

        if raw_value == "":
            i += 1
            nested: dict[str, str] = {}
            while i < len(lines) and lines[i].startswith("  "):
                nested_line = lines[i].strip()
                if nested_line and ":" in nested_line:
                    nested_key, nested_value = nested_line.split(":", 1)
                    nested[nested_key.strip()] = strip_quotes(nested_value.strip())
                i += 1
            data[key] = nested
            continue

        data[key] = strip_quotes(raw_value)
        i += 1

    return data


def load_skill_frontmatter(skill_file: Path) -> tuple[dict[str, object] | None, str | None]:
    text = skill_file.read_text(encoding="utf-8")
    lines = text.splitlines()
    if not lines or lines[0] != "---":
        return None, "missing opening YAML frontmatter delimiter"

    try:
        end = lines[1:].index("---") + 1
    except ValueError:
        return None, "missing closing YAML frontmatter delimiter"

    return parse_frontmatter(lines[1:end]), None


def check_openai_yaml(path: Path, repo: Path) -> list[Check]:
    checks: list[Check] = []
    text = path.read_text(encoding="utf-8")
    label = relative(path, repo)
    required = [
        "interface:",
        "display_name:",
        "short_description:",
        "default_prompt:",
    ]
    for marker in required:
        if marker not in text:
            checks.append(Check("error", f"{label}: missing `{marker}`"))
        else:
            checks.append(Check("ok", f"{label}: has `{marker}`"))
    if "$" not in text:
        checks.append(Check("error", f"{label}: default_prompt should mention the skill as `$skill-name`"))
    else:
        checks.append(Check("ok", f"{label}: default_prompt mentions `$skill-name`"))
    return checks


def check_evals(path: Path, repo: Path) -> list[Check]:
    checks: list[Check] = []
    label = relative(path, repo)
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return [Check("error", f"{label}: invalid JSON: {exc}")]

    checks.append(Check("ok", f"{label}: valid JSON"))

    evals = payload.get("evals")
    if not isinstance(evals, list) or len(evals) < 3:
        checks.append(Check("error", f"{label}: expected at least 3 eval cases"))
        return checks

    checks.append(Check("ok", f"{label}: has {len(evals)} eval case(s)"))

    for index, case in enumerate(evals, start=1):
        if not isinstance(case, dict):
            checks.append(Check("error", f"{label}: eval #{index} must be an object"))
            continue
        for key in ("id", "prompt", "expected"):
            if not isinstance(case.get(key), str) or not case[key].strip():
                checks.append(Check("error", f"{label}: eval #{index} missing non-empty `{key}`"))
        if all(isinstance(case.get(key), str) and case[key].strip() for key in ("id", "prompt", "expected")):
            checks.append(Check("ok", f"{label}: eval #{index} `{case['id']}` has id, prompt, expected"))

    return checks


def check_json_file(path: Path, repo: Path) -> Check:
    label = relative(path, repo)
    try:
        json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return Check("error", f"{label}: invalid JSON: {exc}")
    return Check("ok", f"{label}: valid JSON")


def has_errors(reports: list[SkillReport | RepoReport]) -> bool:
    return any(check.status == "error" for report in reports for check in report.checks)


def relative(path: Path, repo: Path) -> str:
    try:
        return str(path.relative_to(repo))
    except ValueError:
        return str(path)


def validate(repo: Path) -> int:
    skills_dir = repo / "skills"
    reports: list[SkillReport | RepoReport] = []
    repo_checks: list[Check] = []

    if not skills_dir.is_dir():
        repo_checks.append(Check("error", "missing skills/ directory"))
        return report([RepoReport("Repository", repo_checks)])

    repo_checks.append(Check("ok", "skills/ directory exists"))

    names: dict[str, Path] = {}
    skill_dirs = sorted(path for path in skills_dir.iterdir() if path.is_dir())
    if not skill_dirs:
        repo_checks.append(Check("error", "skills/ contains no skill directories"))
    else:
        repo_checks.append(Check("ok", f"found {len(skill_dirs)} skill directorie(s)"))

    for skill_dir in skill_dirs:
        checks: list[Check] = []
        skill_file = skill_dir / "SKILL.md"
        if not skill_file.is_file():
            checks.append(Check("error", f"{relative(skill_dir, repo)}: missing SKILL.md"))
            reports.append(SkillReport(skill_dir.name, skill_dir, checks))
            continue

        checks.append(Check("ok", f"{relative(skill_file, repo)} exists"))
        meta, error = load_skill_frontmatter(skill_file)
        if error:
            checks.append(Check("error", f"{relative(skill_file, repo)}: {error}"))
            reports.append(SkillReport(skill_dir.name, skill_dir, checks))
            continue

        checks.append(Check("ok", f"{relative(skill_file, repo)} has YAML frontmatter"))
        assert meta is not None

        name = meta.get("name")
        description = meta.get("description")
        license_name = meta.get("license")

        if not isinstance(name, str) or not name:
            checks.append(Check("error", f"{relative(skill_file, repo)}: missing non-empty `name`"))
        elif not NAME_RE.match(name) or "--" in name:
            checks.append(Check("error", f"{relative(skill_file, repo)}: invalid skill name `{name}`"))
        elif name != skill_dir.name:
            checks.append(Check("error", f"{relative(skill_file, repo)}: name `{name}` does not match folder `{skill_dir.name}`"))
        elif name in names:
            checks.append(Check("error", f"{relative(skill_file, repo)}: duplicate skill name `{name}` also in {relative(names[name], repo)}"))
        else:
            names[name] = skill_file
            checks.append(Check("ok", f"name `{name}` is valid and matches folder"))

        if not isinstance(description, str) or not description.strip():
            checks.append(Check("error", f"{relative(skill_file, repo)}: missing non-empty `description`"))
        elif len(description) > 1024:
            checks.append(Check("error", f"{relative(skill_file, repo)}: description exceeds 1024 characters ({len(description)})"))
        else:
            checks.append(Check("ok", f"description present ({len(description)} chars)"))

        if license_name != "MIT":
            checks.append(Check("error", f"{relative(skill_file, repo)}: expected `license: MIT`"))
        else:
            checks.append(Check("ok", "license is MIT"))

        metadata = meta.get("metadata")
        if not isinstance(metadata, dict) or not metadata.get("version"):
            checks.append(Check("warn", f"{relative(skill_file, repo)}: metadata.version is recommended"))
        else:
            checks.append(Check("ok", f"metadata.version is {metadata['version']}"))

        openai_yaml = skill_dir / "agents" / "openai.yaml"
        if openai_yaml.exists():
            checks.append(Check("ok", f"{relative(openai_yaml, repo)} exists"))
            checks.extend(check_openai_yaml(openai_yaml, repo))
        else:
            checks.append(Check("warn", f"{relative(skill_dir, repo)}: missing agents/openai.yaml for Codex metadata"))

        evals_json = skill_dir / "evals" / "evals.json"
        if evals_json.exists():
            checks.append(Check("ok", f"{relative(evals_json, repo)} exists"))
            checks.extend(check_evals(evals_json, repo))
        else:
            checks.append(Check("warn", f"{relative(skill_dir, repo)}: missing evals/evals.json"))

        reports.append(SkillReport(skill_dir.name, skill_dir, checks))

    for manifest in [
        repo / ".claude-plugin" / "plugin.json",
        repo / ".claude-plugin" / "marketplace.json",
        repo / ".codex-plugin" / "plugin.json",
    ]:
        if manifest.exists():
            repo_checks.append(Check("ok", f"{relative(manifest, repo)} exists"))
            repo_checks.append(check_json_file(manifest, repo))
        else:
            repo_checks.append(Check("warn", f"{relative(manifest, repo)}: missing"))

    license_file = repo / "LICENSE"
    if not license_file.exists():
        repo_checks.append(Check("error", "missing LICENSE"))
    elif "MIT License" not in license_file.read_text(encoding="utf-8"):
        repo_checks.append(Check("error", "LICENSE does not look like MIT text"))
    else:
        repo_checks.append(Check("ok", "LICENSE contains MIT License text"))

    reports.append(RepoReport("Repository", repo_checks))
    return report(reports)


def report(reports: list[SkillReport | RepoReport]) -> int:
    total_checks = 0
    errors = 0
    warnings = 0

    for current in reports:
        print(f"\n== {current.name} ==")
        for check in current.checks:
            total_checks += 1
            if check.status == "error":
                errors += 1
                marker = "ERROR"
            elif check.status == "warn":
                warnings += 1
                marker = "WARN "
            else:
                marker = "OK   "
            print(f"{marker}: {check.message}")

    print("\nSummary")
    print(f"- Checks: {total_checks}")
    print(f"- Warnings: {warnings}")
    print(f"- Errors: {errors}")

    if has_errors(reports):
        print("\nFAILED")
        return 1

    print("\nAll skills validated.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate Agent Skills in this repository.")
    parser.add_argument(
        "repo",
        nargs="?",
        default=".",
        help="Repository root to validate. Defaults to the current directory.",
    )
    args = parser.parse_args()
    return validate(Path(args.repo).resolve())


if __name__ == "__main__":
    sys.exit(main())
