"""/save and /health-check (SPEC 7.5, 7.6): the skills keep the rules, and their examples pass the checker."""

import re

import brain_check
import helpers
from helpers import ROOT, mechanical_problems

SKILLS = ROOT / "skills"
SAVE = (SKILLS / "save" / "SKILL.md").read_text(encoding="utf-8")
HEALTH = (SKILLS / "health-check" / "SKILL.md").read_text(encoding="utf-8")
QUERY = (SKILLS / "query" / "SKILL.md").read_text(encoding="utf-8")


def fenced(text, lang):
    return re.findall(rf"^````{lang}\n(.*?)^````$", text, re.DOTALL | re.MULTILINE)


def body(text):
    return text.split("\n---\n", 1)[1]


def test_skills_are_built_and_short():
    for text in (SAVE, HEALTH):
        assert "not built yet" not in text
        assert text.startswith("---\nname: ")
        assert "Load the `brain-conventions` skill first" in text
        assert len(body(text).split()) < 3000


def test_save_keeps_its_rules():
    for words in ("**Never write to `raw/`.**",
                  "**Skip what a page already says.**",
                  "**One change per `/save`.**",
                  "`session:<today>`",
                  "Exactly the `memory/` pages the answer cited",
                  "before you read any page",
                  "`save/YYYY-MM-DD-<slug>`",
                  "`save: <short name>`",
                  "If that page has `origin: query`, don't add to it",
                  "Add nothing the pages don't say.",
                  "What you said is right.", "The page is right.", "Keep both.",
                  "the person answers each contradiction now",
                  "Write only what you showed.",
                  "squash-merge now without setting a commit title",
                  "Pages created:", "Pages changed:", "Contradictions:", "Skipped:"):
        assert words in SAVE, words


def test_save_examples_pass_the_checker(tmp_path):
    decision, answer = fenced(SAVE, "markdown")
    (tmp_path / "memory").mkdir()
    for name in ("prices-2027.md", "budget-2027.md"):
        (tmp_path / "memory" / name).write_text(helpers.page(name), encoding="utf-8")
    (tmp_path / "memory" / "staff-shoe-rental.md").write_text(decision, encoding="utf-8")
    (tmp_path / "memory" / "day-pass-2027.md").write_text(answer, encoding="utf-8")
    assert brain_check.run_checks(tmp_path) == []
    assert "origin: save" in decision and "session:2026-12-02" in decision
    assert "origin: query" in answer and "session:" not in answer


def test_query_hands_over_to_save():
    assert "load the `save` skill and follow it" in QUERY


def test_health_check_keeps_its_rules():
    for words in ("**Report first.**",
                  "**Never touch `raw/`, `memory/index.md`, `memory/log.md` or `memory.md`.**",
                  "Never add, delete, rename or move a page.",
                  "leaving out `health-check:` changes and the workflow's commits",
                  "`memory/skipped-sources.md` is never an orphan",
                  "no open pull request includes it",
                  "every line in `memory/log.md` marked **warn**",
                  "brain_check.py --all --json",
                  "apply \"The checks\" in the conventions to every page yourself",
                  "Broken.", "Needs the owner.", "Worth knowing.",
                  "Do you want me to make these fixes as one change?",
                  "every frontmatter line the page has now must also be in that old version",
                  "Never write a title, description, type or source yourself.",
                  "exactly one file in the bundle has the same file name",
                  "Never guess.",
                  "Leave `generated` as it is",
                  "Read each page you'll fix again, on the branch.",
                  "`health-check/YYYY-MM-DD`",
                  "squash-merge now without setting a commit title"):
        assert words in HEALTH, words


def test_health_check_names_only_known_read_tools_and_writes_after_a_yes():
    from test_sync_query_skills import CONNECTOR_TOOLS
    named = {n for n in re.findall(r"`([a-z_]+)`", HEALTH) if "_" in n}
    assert named - {"review_every"} == {"list_commits", "get_file_contents"}
    assert named - {"review_every"} <= CONNECTOR_TOOLS
    assert "Only after a yes." in HEALTH.split("## 6. Write and deliver", 1)[1]


PAGE = helpers.page("First aid", body="# First aid\n\nSee [Hours](opening-hours.md).")


def test_a_link_fix_is_mechanical():
    after = PAGE.replace("(opening-hours.md)", "(how-we-work/opening-hours.md)")
    assert mechanical_problems(PAGE, after) == []


def test_a_text_change_is_not_mechanical():
    after = PAGE.replace("See [Hours]", "Read [Hours]")
    assert mechanical_problems(PAGE, after) == ["text changed outside link targets"]


def test_restored_frontmatter_must_come_from_history():
    meta, text = helpers.split_frontmatter(PAGE)
    assert mechanical_problems(text, PAGE, earlier_frontmatter=[meta]) == []
    assert mechanical_problems(text, PAGE) == ["frontmatter changed to one no earlier version had"]
    invented = PAGE.replace('"A page."', '"Something new."')
    assert mechanical_problems(text, invented, earlier_frontmatter=[meta]) \
        == ["frontmatter changed to one no earlier version had"]


def load_seed():
    import importlib.util
    path = ROOT / "tests" / "s6" / "seed_faults.py"
    spec = importlib.util.spec_from_file_location("seed_faults", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def errors(root):
    return sorted((f["file"], f["rule"]) for f in brain_check.run_checks(root)
                  if f["severity"] == "error")


def test_s6_seeds_plant_exactly_the_mechanical_faults(tmp_path, monkeypatch):
    for role in ("AUTHOR", "COMMITTER"):
        monkeypatch.setenv(f"GIT_{role}_NAME", "Test Operator")
        monkeypatch.setenv(f"GIT_{role}_EMAIL", "operator@example.co")
    seed = load_seed()
    repo = helpers.Repo(tmp_path / "bundle")
    helpers.scaffold(repo.path)
    repo.commit("Set up bundle")

    seed.round1(repo.path)
    assert errors(repo.path) == [("memory/first-aid.md", "frontmatter"),
                                 ("memory/staff-handbook.md", "links")]
    dates = repo.git("log", "--format=%cs", "--", "memory/house-rules.md").split()
    assert dates == ["2026-04-15"]
    raw_edits = [c["subject"] for c in brain_check.commits(repo.path, "HEAD")
                 if brain_check.raw_edits(c["changes"])]
    assert raw_edits == ["seed: house rules email edited after it arrived"]

    # The fixes /health-check should make: mend one link, put one frontmatter back.
    handbook, aid = repo.read("memory/staff-handbook.md"), repo.read("memory/first-aid.md")
    fixed = {"memory/staff-handbook.md": handbook.replace("(opening-hours.md)",
                                                          "(how-we-work/opening-hours.md)"),
             "memory/first-aid.md": seed.FIRST_AID}
    meta, _ = helpers.split_frontmatter(seed.FIRST_AID)
    assert mechanical_problems(handbook, fixed["memory/staff-handbook.md"]) == []
    assert mechanical_problems(aid, seed.FIRST_AID, [meta]) == []
    repo.commit("health-check: mend 1 link, restore 1 frontmatter (#1)", fixed)
    assert errors(repo.path) == []

    seed.round2(repo.path)
    assert errors(repo.path) == [("memory/how-we-work/first-aid.md", "links"),
                                 ("memory/how-we-work/opening-hours.md", "description"),
                                 ("memory/how-we-work/opening-hours.md", "generated"),
                                 ("memory/how-we-work/opening-hours.md", "generated"),
                                 ("memory/staff-handbook.md", "links")]
