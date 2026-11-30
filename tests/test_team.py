"""check_team.py and link_team.py (plan 06, T6.6 and T6.7), against fixture repositories."""

import importlib.util
import json
import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"


def load(name: str):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


check_team = load("check_team")
link_team = load("link_team")

CARD = "---\nname: {name}\ndescription: x\n---\n\nbody\n"


def write(path: Path, text: str = "x\n") -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


@pytest.fixture
def workspace(tmp_path: Path):
    """A workspace with an engineering home (one agent, one alias, one skill) and a product."""
    toolkit = tmp_path / "foundry-agent-toolkit"
    write(toolkit / "agents" / "eng-review.md", CARD.format(name="eng-review"))
    (toolkit / "agents" / "code-reviewer.md").symlink_to("eng-review.md")
    write(toolkit / "skills" / "eng-loop" / "SKILL.md", CARD.format(name="eng-loop"))
    (toolkit / "skills" / "eil").symlink_to("eng-loop")
    index = tmp_path / "index.json"
    index.write_text(json.dumps({"agents": [], "skills": []}), encoding="utf-8")
    product = tmp_path / "product"
    (product / ".claude").mkdir(parents=True)
    return tmp_path, toolkit, product, index


def run_check(product: Path, toolkit: Path, index: Path, capsys) -> tuple[int, str]:
    code = check_team.main([str(product), "--homes", str(toolkit), "--index", str(index)])
    return code, capsys.readouterr().out


# ---- check_team -----------------------------------------------------------------------------


def test_clean_repository_passes(workspace, capsys):
    _, toolkit, product, index = workspace
    write(product / ".claude" / "agents" / "repo-only.md", CARD.format(name="repo-only"))
    code, out = run_check(product, toolkit, index, capsys)
    assert code == 0, out


def test_copy_of_a_homed_agent_fails_positive_control(workspace, capsys):
    _, toolkit, product, index = workspace
    write(product / ".claude" / "agents" / "eng-review.md", CARD.format(name="eng-review"))
    code, out = run_check(product, toolkit, index, capsys)
    assert code == 1
    assert "duplicate: agent eng-review" in out


def test_copy_under_an_old_alias_fails(workspace, capsys):
    _, toolkit, product, index = workspace
    write(product / ".claude" / "agents" / "code-reviewer.md", CARD.format(name="code-reviewer"))
    code, out = run_check(product, toolkit, index, capsys)
    assert code == 1
    assert "code-reviewer" in out


def test_copy_with_a_different_file_name_fails_on_its_declared_name(workspace, capsys):
    _, toolkit, product, index = workspace
    write(product / "apps" / "a" / "agents" / "mine.md", CARD.format(name="eng-review"))
    code, out = run_check(product, toolkit, index, capsys)
    assert code == 1
    assert "apps/a/agents/mine.md" in out


def test_copy_of_a_homed_skill_fails_but_a_link_passes(workspace, capsys):
    _, toolkit, product, index = workspace
    skills = product / ".claude" / "skills"
    skills.mkdir()
    (skills / "eng-loop").symlink_to(toolkit / "skills" / "eng-loop")
    code, out = run_check(product, toolkit, index, capsys)
    assert code == 0, out
    write(product / "skills" / "eil" / "SKILL.md", CARD.format(name="eil"))
    code, out = run_check(product, toolkit, index, capsys)
    assert code == 1
    assert "duplicate: skill eil" in out


def test_persona_name_as_an_agent_id_fails(workspace, capsys):
    _, toolkit, product, index = workspace
    write(product / ".claude" / "agents" / "spark.md", CARD.format(name="spark"))
    code, out = run_check(product, toolkit, index, capsys)
    assert code == 1
    assert "persona-id" in out


def test_persona_in_frontmatter_and_subagent_type_fail(workspace, capsys):
    _, toolkit, product, index = workspace
    write(product / "agents" / "x.md", CARD.format(name="Atlas"))
    persona = "Scout"  # a variable, so this fixture is not itself a persona-id finding
    write(product / "pipeline.json", json.dumps({"subagent_type": persona}))
    code, out = run_check(product, toolkit, index, capsys)
    assert code == 1
    assert out.count("persona-id") == 2


def test_symlink_alias_graph_keys_and_history_are_allowed(workspace, capsys):
    _, toolkit, product, index = workspace
    agents = product / "agents"
    write(agents / "marketer.md", CARD.format(name="marketer"))
    (agents / "spark.md").symlink_to("marketer.md")
    write(product / "tests" / "roots.json", '{"roots": ["atlas", "spark", "bridge"]}')
    write(product / "docs" / "archive" / "agents" / "atlas.md", CARD.format(name="atlas"))
    write(product / "runs" / "agents" / "spark.md", CARD.format(name="spark"))
    code, out = run_check(product, toolkit, index, capsys)
    assert code == 0, out


def test_a_home_repository_may_hold_the_names(tmp_path, capsys):
    home = tmp_path / "foundry-agent-toolkit"
    write(home / "agents" / "eng-review.md", CARD.format(name="eng-review"))
    index = tmp_path / "index.json"
    index.write_text(json.dumps({"agents": ["eng-review"], "skills": []}), encoding="utf-8")
    code = check_team.main([str(home), "--index", str(index)])
    assert code == 0, capsys.readouterr().out


def test_write_index_lists_agents_aliases_and_skills(workspace):
    _, toolkit, _, _ = workspace
    target = toolkit / "idx.json"
    check_team.write_index([toolkit], target)
    data = json.loads(target.read_text(encoding="utf-8"))
    assert {"eng-review", "code-reviewer"} <= set(data["agents"])
    assert {"eng-loop", "eil"} <= set(data["skills"])


def test_committed_index_covers_the_agents_in_this_repository():
    root = SCRIPTS.parent
    data = json.loads((root / "agents" / "team-index.json").read_text(encoding="utf-8"))
    on_disk = {p.stem for p in (root / "agents").glob("*.md")}
    assert on_disk <= set(data["agents"])
    assert {p.name for p in (root / "skills").iterdir()} <= set(data["skills"])


# ---- link_team ------------------------------------------------------------------------------


def lock(product: Path, **fields) -> None:
    body = {"schema": "foundry-team-lock/v1", "homes": {"engineering": "foundry-agent-toolkit"}}
    body.update(fields)
    write(product / ".claude" / "team.lock.json", json.dumps(body))


def test_links_agent_skill_and_their_old_names(workspace):
    _, toolkit, product, _ = workspace
    lock(product, agents=["eng-review"], skills=["eng-loop"])
    assert link_team.main([str(product), "--strict"]) == 0
    agents = product / ".claude" / "agents"
    assert (agents / "eng-review.md").resolve() == (toolkit / "agents" / "eng-review.md").resolve()
    assert (agents / "code-reviewer.md").is_symlink()
    assert (product / ".claude" / "skills" / "eng-loop").is_symlink()
    assert (product / ".claude" / "skills" / "eil").is_symlink()
    # idempotent
    assert link_team.main([str(product), "--strict"]) == 0


def test_missing_home_warns_and_exits_zero(workspace, capsys):
    _, toolkit, product, _ = workspace
    lock(product, agents=["eng-review"], homes={"engineering": "no-such-checkout"})
    assert link_team.main([str(product)]) == 0
    assert "WARNING no no-such-checkout checkout" in capsys.readouterr().err
    assert not (product / ".claude" / "agents").exists()


def test_strict_fails_on_a_name_in_no_home_and_an_unknown_home(workspace, capsys):
    _, _, product, _ = workspace
    lock(product, agents=["nobody"], homes={"engineering": "foundry-agent-toolkit", "x": "y"})
    assert link_team.main([str(product), "--strict"]) == 1
    err = capsys.readouterr().err
    assert "'nobody' is in none of the declared homes" in err
    assert "unknown home 'x'" in err


def test_never_replaces_a_real_file(workspace, capsys):
    _, _, product, _ = workspace
    lock(product, agents=["eng-review"])
    real = write(product / ".claude" / "agents" / "eng-review.md", "mine\n")
    assert link_team.main([str(product)]) == 0
    assert real.read_text(encoding="utf-8") == "mine\n" and not real.is_symlink()
    assert "real file or directory in the way" in capsys.readouterr().err


def test_a_stale_link_is_repointed_and_apps_locks_are_found(workspace):
    _, toolkit, product, _ = workspace
    app = product / "apps" / "web"
    write(
        app / ".claude" / "team.lock.json",
        json.dumps(
            {
                "schema": "foundry-team-lock/v1",
                "homes": {"engineering": "foundry-agent-toolkit"},
                "agents": ["eng-review"],
            }
        ),
    )
    stale = app / ".claude" / "agents" / "eng-review.md"
    stale.parent.mkdir(parents=True)
    stale.symlink_to(product / "gone.md")
    assert link_team.main([str(product), "--strict"]) == 0
    assert stale.resolve() == (toolkit / "agents" / "eng-review.md").resolve()


def test_environment_variable_selects_the_home(workspace, monkeypatch, tmp_path):
    _, toolkit, product, _ = workspace
    elsewhere = tmp_path / "elsewhere"
    toolkit.rename(elsewhere)
    monkeypatch.setenv("FOUNDRY_AGENT_TOOLKIT_ROOT", str(elsewhere))
    lock(product, agents=["eng-review"])
    assert link_team.main([str(product), "--strict"]) == 0
    assert (product / ".claude" / "agents" / "eng-review.md").exists()
