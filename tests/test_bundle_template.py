"""templates/bundle/ (SPEC 6)."""

import re

import pytest
import yaml
from helpers import ROOT, TEMPLATE, VALUES, Repo, run, scaffold


@pytest.fixture
def bundle(tmp_path):
    repo = Repo(tmp_path / "b")
    scaffold(repo.path)
    return repo


def workflow():
    # BaseLoader keeps the "on" key as text.
    return yaml.load((TEMPLATE / ".github/workflows/brain.yml").read_text(), yaml.BaseLoader)


def steps(job):
    return workflow()["jobs"][job]["steps"]


def test_every_blank_is_filled(bundle):
    for path in bundle.path.rglob("*"):
        if path.is_file() and ".git/" not in str(path) and path.suffix != ".yml":
            assert "{{" not in path.read_text(encoding="utf-8"), path


def test_front_page_survives_awkward_text(bundle):
    meta = yaml.safe_load(bundle.read("memory.md").split("---\n")[1])
    assert meta["title"] == VALUES["title"]
    assert list(meta) == ["type", "title", "description", "owner", "review",
                          "review_every", "generated"]
    assert meta["generated"] == {"by": "/setup", "at": VALUES["date"]}


def test_codeowners(bundle):
    assert bundle.read(".github/CODEOWNERS").strip() == "* @danalee"


def test_fresh_bundle_checks_and_indexes(bundle):
    bundle.commit("Set up bundle")
    assert run("brain_check.py", "--all", cwd=bundle.path).returncode == 0
    assert run("brain_index.py", cwd=bundle.path).returncode == 0


def test_bundle_guide_has_no_procedures(bundle):
    text = bundle.read("CLAUDE.md")
    assert len(text.split()) < 200
    for word in ("/sync", "/query", "/save", "/health-check", "raw/", "memory/"):
        assert word in text


def test_workflow_triggers_and_permissions():
    flow = workflow()
    assert set(flow["on"]) == {"pull_request", "push"}
    assert flow["on"]["push"] == {"branches": ["main"]}
    assert flow["permissions"] == {"contents": "read"}
    assert "permissions" not in flow["jobs"]["brain-check"]
    index = flow["jobs"]["brain-index"]
    assert index["permissions"] == {"contents": "write"}
    assert index["concurrency"] == {"group": "brain-index", "cancel-in-progress": "false"}


@pytest.mark.parametrize("job", ["brain-check", "brain-index"])
def test_checkout_keeps_no_token_and_has_full_history(job):
    options = steps(job)[0]["with"]
    assert options["persist-credentials"] == "false" and options["fetch-depth"] == "0"


def test_only_the_index_step_gets_the_token():
    with_token = [(job, s["name"]) for job in ("brain-check", "brain-index")
                  for s in steps(job) if "token" in str(s.get("env", "")).lower()]
    assert with_token == [("brain-index", "Rebuild and push")]


def test_no_expressions_inside_shell():
    for job in ("brain-check", "brain-index"):
        assert not any("${{" in s.get("run", "") for s in steps(job))


def test_check_runs_the_base_copy_on_the_pull_request_head():
    assert "pull_request.head.sha" in steps("brain-check")[0]["with"]["ref"]
    text = str(steps("brain-check"))
    assert 'git show "$BASE:.github/brain/' in text
    assert "python .github/brain" not in text


def test_pyyaml_is_pinned_by_hash():
    line = (TEMPLATE / ".github/brain/requirements.txt").read_text()
    assert re.search(r"^pyyaml==6\.0\.3 --hash=sha256:[0-9a-f]{64}$", line, re.M)
    text = (TEMPLATE / ".github/workflows/brain.yml").read_text()
    assert text.count("--require-hashes --only-binary :all:") == 2


def test_conventions_skill_names_every_check_rule():
    skill = (ROOT / "skills/brain-conventions/SKILL.md").read_text(encoding="utf-8")
    source = (ROOT / "scripts/brain_check.py").read_text(encoding="utf-8")
    rules = set(re.findall(r'RULE_\w+ = "([a-z-]+)"', source))
    assert len(rules) >= 10
    assert all(f"`{rule}`" in skill for rule in rules)
