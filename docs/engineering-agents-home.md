# Engineering agents and skills: the one home

Owner decisions D-06.1 to D-06.4 (29 November 2026), release 2. Plan: `mshaker-foundry-services`
`docs/plans/2026-11-29-products-agents-learnings/06-agents-and-skills-one-naming.md`.

This repository holds the one canonical copy of the engineering agent cards (`agents/`) and the
engineering loop skill (`skills/eng-loop`). Product repositories link them; they do not copy them.
Design cards have their own home in `ZGTR/foundry-design` (`skills/agent/agents/`), product,
marketing and sales cards in `ZGTR/foundry-marketer-and-salesperson`, research cards in
`ZGTR/foundry-research`.

## Names and aliases

Every card is `<function>-<job>`. The old name stays for one release as a relative symlink to the new
card (`agents/eil-qa.md -> eng-qa.md`, `skills/eil -> eng-loop`). The linker links the old names too.

| Group | New id (old id) |
|---|---|
| Stages | `eng-scaffold` (eil-scaffolder), `eng-implement` (eil-implementer), `eng-qa` (eil-qa), `eng-merge` (eil-merger), `eng-plan-review` (eil-plan-reviewer), `eng-verify` (eil-verifier), `eng-learn` (eil-self-improver) |
| Consultants | `eng-python` (python-pro), `eng-flask` (flask-serverless-pro), `eng-mysql` (mysql-sqlalchemy-pro), `eng-react` (spec-react-specialist), `eng-typescript` (spec-typescript-pro), `eng-expo` (spec-expo-react-native-expert) |
| Utilities | `eng-review` (code-reviewer), `eng-simplify` (code-simplifier), `eng-debug` (debugger), `eng-run-tests` (test-runner), `eng-verify-app` (verify-app), `eng-security` (security-auditor), `eng-performance` (performance-engineer) |
| Skill | `eng-loop` (eil) |

`eil-planner` and `eil-tester` are not here: no repository holds them (they live only on the owner's machine).
`eil-visual-qa` moved to the design home as `design-visual-check`.

## What a card may contain

Only what is true in every repository. Stack facts, commands and incident notes go in the repository's
`.claude/team-overlay.md` (`apps/<app>/.claude/team-overlay.md` for an app), under a `## <card id>` heading.
Each card opens with a line telling the agent to read that section and the repository's AGENTS.md.

## Linking

A repository commits `.claude/team.lock.json` and the session-start hook `.claude/hooks/link-team.sh`:

```json
{"schema": "foundry-team-lock/v1",
 "homes": {"engineering": "foundry-agent-toolkit", "design": "foundry-design"},
 "agents": ["eng-review", "design-visual-check"],
 "skills": ["eng-loop"]}
```

`homes` maps a home id (`engineering`, `design`, `growth`, `research`) to the directory name of its checkout,
found next to the repository or through `FOUNDRY_AGENT_TOOLKIT_ROOT`, `FOUNDRY_DESIGN_ROOT`,
`FOUNDRY_MARKETER_ROOT` or `FOUNDRY_RESEARCH_ROOT`. `python3 scripts/link_team.py <repo>` links each named agent
into `.claude/agents/` and each skill into `.claude/skills/` (and `.agents/skills/`), with their old names,
and runs `link-skills.mjs` for the design skills. The links are git-ignored. A missing checkout warns and exits 0;
a real file in the way is left alone and reported. A root lock and one lock per `apps/*` directory are read.

## Checks

`python3 scripts/check_team.py <repo>...` fails on (a) a real agent or skill file in a repository that duplicates
one with a home, by name or alias, and (b) a persona first name (Atlas, Spark, Bridge, Apex, Flint, Maverick,
Scout, Referee) used as an agent id: a real agent file, a frontmatter `name:` or a `subagent_type`. Symlink
aliases, alias maps, graph root keys and history folders (`archive`, `runs`, `raw`, ...) are allowed.
`agents/team-index.json` lists the names with a home; rewrite it with
`python3 scripts/check_team.py --write-index . ../foundry-design ../foundry-marketer-and-salesperson ../foundry-research`
whenever a home gains an agent or skill. Tests: `tests/test_team.py`.
