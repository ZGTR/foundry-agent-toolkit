#!/usr/bin/env python3
"""Link the agents and skills a repository declares from their home repositories.

A product repository holds no copy of a shared agent or skill (owner decisions D-06.1 to D-06.4,
29 November 2026). It commits `.claude/team.lock.json`, and a session-start hook runs this script,
which links what the lock names from sibling checkouts of the home repositories. The links are
git-ignored. A missing home checkout prints one warning and the script exits 0, so a session
always starts.

    python3 scripts/link_team.py [REPO_ROOT] [--strict]

Lock format (`<scope>/.claude/team.lock.json`; the repository root and every `apps/*` directory
may hold one):

    {"schema": "foundry-team-lock/v1",
     "homes": {"engineering": "foundry-agent-toolkit", "design": "foundry-design"},
     "agents": ["eng-review", "design-visual-check"],
     "skills": ["eng-loop"]}

`homes` maps a home id to the directory name of its checkout (default: the id's own repository,
or the environment variable named in HOMES). A name is found in whichever declared home holds it.
Old names stay resolvable: a symlink inside the home that points at the new name is linked too.
The design skills (`design-*`) keep their own linker, scripts/link-skills.mjs in foundry-design,
which runs when the scope has a `.claude/design-skills.lock.json`.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

SCHEMA = "foundry-team-lock/v1"
LOCK = ".claude/team.lock.json"


@dataclass(frozen=True)
class Home:
    repo: str
    env: str
    agents: str
    skills: str | None


HOMES = {
    "engineering": Home("foundry-agent-toolkit", "FOUNDRY_AGENT_TOOLKIT_ROOT", "agents", "skills"),
    "design": Home("foundry-design", "FOUNDRY_DESIGN_ROOT", "skills/agent/agents", None),
    "growth": Home("foundry-marketer-and-salesperson", "FOUNDRY_MARKETER_ROOT", "agents", "skills"),
    "research": Home("foundry-research", "FOUNDRY_RESEARCH_ROOT", "agents", "skills"),
}
SKIP_DIRS = {"node_modules", ".git", ".build", "dist"}


class Report:
    def __init__(self) -> None:
        self.linked = 0
        self.unchanged = 0
        self.warnings: list[str] = []

    def warn(self, message: str) -> None:
        self.warnings.append(message)


def find_locks(root: Path) -> list[Path]:
    """The repository's lock plus one per apps/* directory."""
    found = [root / LOCK] if (root / LOCK).is_file() else []
    apps = root / "apps"
    if apps.is_dir():
        found += sorted(p for p in apps.glob(f"*/{LOCK}") if p.is_file())
    return found


def resolve_home(root: Path, home_id: str, dirname: str | None) -> Path | None:
    spec = HOMES[home_id]
    candidates = []
    if os.environ.get(spec.env):
        candidates.append(Path(os.environ[spec.env]))
    candidates.append(root.parent / (dirname or spec.repo))
    return next((c for c in candidates if c.is_dir()), None)


def point(dest: Path, target: Path, report: Report, scope: Path) -> None:
    """Make dest a symlink to target; never replace a real file or directory."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.is_symlink():
        if os.readlink(dest) == str(target) and dest.exists():
            report.unchanged += 1
            return
        dest.unlink()
    elif dest.exists():
        report.warn(
            f"{dest.relative_to(scope)} is a real file or directory in the way; "
            "delete the committed copy (a name with a home must be linked, not copied)"
        )
        return
    dest.symlink_to(target)
    report.linked += 1


def aliases_of(directory: Path, name: str) -> list[Path]:
    """Symlinks inside the home that point at `name` (the old names for one release)."""
    if not directory.is_dir():
        return []
    return sorted(
        p
        for p in directory.iterdir()
        if p.is_symlink() and os.path.basename(os.readlink(p)) == name
    )


def link_one(kind: str, name: str, homes: dict[str, Path], scope: Path, report: Report) -> None:
    for home_id, root in homes.items():
        spec = HOMES[home_id]
        if kind == "agents":
            directory, suffix = root / spec.agents, ".md"
        elif spec.skills:
            directory, suffix = root / spec.skills, ""
        else:
            continue
        source = directory / f"{name}{suffix}"
        if not source.exists():
            continue
        if kind == "agents":
            dests = [scope / ".claude" / "agents"]
        else:
            dests = [scope / ".claude" / "skills"]
            if (scope / ".agents").exists() or (scope / ".codex").exists():
                dests.append(scope / ".agents" / "skills")
        for dest_dir in dests:
            for src in [source, *aliases_of(directory, f"{name}{suffix}")]:
                point(dest_dir / src.name, src, report, scope)
        return
    report.warn(f"{kind[:-1]} {name!r} is in none of the declared homes {sorted(homes)}")


def run_design_linker(scope: Path, design: Path, report: Report) -> None:
    script = design / "scripts" / "link-skills.mjs"
    if not (scope / ".claude" / "design-skills.lock.json").is_file() or not script.is_file():
        return
    try:
        result = subprocess.run(  # noqa: S603
            ["node", str(script), str(scope)], capture_output=True, text=True, timeout=120
        )
    except (OSError, subprocess.SubprocessError) as error:
        report.warn(f"design skills not linked ({error}); run: node {script} {scope}")
        return
    if result.returncode != 0:
        report.warn(f"design skills: link-skills.mjs failed: {result.stderr.strip()[:200]}")


def link_scope(root: Path, lock_file: Path, report: Report) -> None:
    scope = lock_file.parent.parent
    lock = json.loads(lock_file.read_text(encoding="utf-8"))
    if lock.get("schema") != SCHEMA:
        report.warn(f"{lock_file.relative_to(root)}: schema is not {SCHEMA}")
        return
    homes: dict[str, Path] = {}
    for home_id, dirname in lock.get("homes", {}).items():
        if home_id not in HOMES:
            report.warn(f"{lock_file.relative_to(root)}: unknown home {home_id!r}")
            continue
        found = resolve_home(root, home_id, dirname)
        if found is None:
            report.warn(
                f"no {dirname or HOMES[home_id].repo} checkout next to {root.name} "
                f"(clone it or set {HOMES[home_id].env}); its roles and skills are not linked"
            )
        else:
            homes[home_id] = found
    if homes:
        for kind in ("agents", "skills"):
            for name in lock.get(kind, []):
                link_one(kind, name, homes, scope, report)
    if "design" in homes:
        run_design_linker(scope, homes["design"], report)


def main(argv: list[str]) -> int:
    strict = "--strict" in argv
    args = [a for a in argv if not a.startswith("--")]
    root = Path(args[0] if args else ".").resolve()
    report = Report()
    for lock_file in find_locks(root):
        link_scope(root, lock_file, report)
    for message in report.warnings:
        print(f"team-links: WARNING {message}", file=sys.stderr)
    print(f"team-links: {report.linked} linked, {report.unchanged} unchanged")
    return 1 if strict and report.warnings else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
