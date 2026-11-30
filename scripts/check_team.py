#!/usr/bin/env python3
"""Fail when a repository holds a copy of an agent or skill that has a home, or uses a persona name.

    python3 scripts/check_team.py REPO... [--homes DIR]... [--index FILE] [--exclude NAME]...

Two rules (plan 06, T6.7):

  a) duplicate     an agent or skill file in a product repository whose name (file name or
                   frontmatter `name:`) is the name or an alias of one that has a home. The
                   repository links it from the home instead (scripts/link_team.py).
  b) persona-id    a persona first name (Atlas, Spark, Bridge, Apex, Flint, Maverick, Scout,
                   Referee) used as an agent id: a real agent file, a frontmatter `name:`, or a
                   `subagent_type`. A symlink alias, an alias map and history folders are allowed.

The names with a home come from `agents/team-index.json` in this repository (rewrite it with
`--write-index HOME...`) plus any checkout passed as `--homes`. A repository that is itself a
home is not checked for rule (a).
"""

from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

PERSONAS = ("atlas", "spark", "bridge", "apex", "flint", "maverick", "scout", "referee")
HISTORY = {
    "node_modules", ".git", ".build", "dist", ".beads", "history", "runs",
    "archive", "raw", "investigations", "test_runs", ".venv", "venv",
}  # fmt: skip
TEXT_SUFFIXES = {".md", ".json", ".yml", ".yaml", ".py", ".ts", ".tsx", ".mjs", ".js"}
INDEX = Path(__file__).resolve().parent.parent / "agents" / "team-index.json"
HOME_REPOS = {
    "foundry-agent-toolkit",
    "foundry-design",
    "foundry-marketer-and-salesperson",
    "foundry-research",
}
HOME_LAYOUT = (("agents", "skills"), ("skills/agent/agents", None))
SUBAGENT = re.compile(
    r"subagent_type[\"']?\s*[:=]\s*[\"']?(" + "|".join(PERSONAS) + r")\b", re.IGNORECASE
)
FRONT_NAME = re.compile(r"^name:\s*[\"']?([^\"'\n]+?)[\"']?\s*$", re.MULTILINE)


def walk(root: Path, exclude: set[str]):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in HISTORY and d not in exclude]
        for name in filenames:
            yield Path(dirpath) / name


def frontmatter_name(path: Path) -> str | None:
    try:
        head = path.read_text(encoding="utf-8", errors="replace")[:2000]
    except OSError:
        return None
    if not head.startswith("---"):
        return None
    block = head.split("---", 2)[1] if head.count("---") >= 2 else head
    match = FRONT_NAME.search(block)
    return match.group(1).strip() if match else None


def scan_home(home: Path) -> dict[str, set[str]]:
    """Agent and skill names (with the aliases that point at them) a home repository holds."""
    names: dict[str, set[str]] = {"agents": set(), "skills": set()}
    for agents_dir, skills_dir in HOME_LAYOUT:
        agents = home / agents_dir
        if agents.is_dir():
            names["agents"] |= {p.stem for p in agents.glob("*.md") if p.name != "README.md"}
        if skills_dir and (home / skills_dir).is_dir():
            names["skills"] |= {p.name for p in (home / skills_dir).iterdir() if p.is_dir()}
    return names


def load_names(index: Path, homes: list[Path]) -> dict[str, set[str]]:
    names: dict[str, set[str]] = {"agents": set(), "skills": set()}
    if index.is_file():
        data = json.loads(index.read_text(encoding="utf-8"))
        for kind in names:
            names[kind] |= set(data.get(kind, []))
    for home in homes:
        found = scan_home(home)
        for kind in names:
            names[kind] |= found[kind]
    return names


def is_home(repo: Path) -> bool:
    return repo.name in HOME_REPOS


def check_repo(repo: Path, names: dict[str, set[str]], exclude: set[str]) -> list[str]:
    findings: list[str] = []
    home = is_home(repo)
    for path in walk(repo, exclude):
        rel = path.relative_to(repo)
        parts = rel.parts
        is_agent = path.suffix == ".md" and "agents" in parts[:-1]
        is_skill = path.name == "SKILL.md" and "skills" in parts[:-2]
        if is_agent:
            stem = path.stem.lower()
            declared = (frontmatter_name(path) or "").lower() if not path.is_symlink() else ""
            if not path.is_symlink() and (stem in PERSONAS or declared in PERSONAS):
                findings.append(
                    f"{rel}: persona-id: {stem or declared} is a persona name, not an agent id"
                )
            if (
                not home
                and not path.is_symlink()
                and (stem in names["agents"] or declared in names["agents"])
            ):
                findings.append(f"{rel}: duplicate: agent {declared or stem} has a home; link it")
        if is_skill and not home:
            skill = path.parent.name
            declared = (frontmatter_name(path) or "").lower()
            if skill in names["skills"] or declared in names["skills"]:
                findings.append(f"{rel}: duplicate: skill {declared or skill} has a home; link it")
        if path.suffix in TEXT_SUFFIXES and not path.is_symlink():
            try:
                text = path.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            match = SUBAGENT.search(text)
            if match:
                findings.append(f"{rel}: persona-id: subagent_type {match.group(1)}")
    return findings


def write_index(homes: list[Path], index: Path) -> None:
    names: dict[str, set[str]] = {"agents": set(), "skills": set()}
    for home in homes:
        found = scan_home(home)
        for kind in names:
            names[kind] |= found[kind]
    data = {"schema": "foundry-team-index/v1", **{k: sorted(v) for k, v in names.items()}}
    index.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def main(argv: list[str]) -> int:
    repos: list[Path] = []
    homes: list[Path] = []
    exclude: set[str] = set()
    index = INDEX
    write_to: Path | None = None
    it = iter(argv)
    for arg in it:
        if arg == "--homes":
            homes.append(Path(next(it)))
        elif arg == "--index":
            index = Path(next(it))
        elif arg == "--exclude":
            exclude.add(next(it))
        elif arg == "--write-index":
            write_to = index
        else:
            repos.append(Path(arg))
    if write_to:
        write_index(repos, write_to)
        print(f"check-team: wrote {write_to}")
        return 0
    names = load_names(index, homes)
    failed = 0
    for repo in repos:
        findings = check_repo(repo.resolve(), names, exclude)
        for finding in findings:
            print(f"check-team: {repo.name}: {finding}")
        print(
            f"check-team: {repo.name}: {'FAIL' if findings else 'ok'} ({len(findings)} finding(s))"
        )
        failed += bool(findings)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
