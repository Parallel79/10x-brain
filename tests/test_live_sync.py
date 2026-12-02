"""Live checks of what /sync, /save, /health-check and undo left on main (S5, S6). Read-only.

BRAIN_TEST_ORG=10x-test-co BRAIN_TEST_BUNDLES=finance,operations,company pytest -m live tests/test_live_sync.py

Optional: BRAIN_TEST_VERBATIM=tests/s5/sources/ops-meeting-transcript.md,... Each file must be
in every listed bundle's raw/, byte for byte.
"""

import json
import os
import re
import subprocess

import brain_check
import pytest
import yaml
from helpers import ROOT, mechanical_problems, split_frontmatter

TEST_ORGS = ("10x-test-co", "10x-test-co-team", "10x-e2e-test")
PREFIXES = ("sync: ", "undo: ", "save: ", "health-check: ")
# Faults the test operator pushed straight to main for S6 (tests/s6/seed_faults.py).
SEED = "seed: "
pytestmark = pytest.mark.live


def bundles():
    org, names = os.environ.get("BRAIN_TEST_ORG"), os.environ.get("BRAIN_TEST_BUNDLES")
    if not (org and names):
        return []
    assert org in TEST_ORGS, "live tests run only against the test orgs"
    return [(org, n.strip()) for n in names.split(",") if n.strip()]


def gh(*args):
    done = subprocess.run(["gh", *args], capture_output=True, text=True, check=True)
    return done.stdout


@pytest.fixture(scope="module", params=bundles() or [None], ids=lambda b: b and b[1])
def clone(request, tmp_path_factory):
    if request.param is None:
        pytest.skip("BRAIN_TEST_ORG and BRAIN_TEST_BUNDLES are not set")
    org, slug = request.param
    path = tmp_path_factory.mktemp(slug) / "repo"
    gh("repo", "clone", f"{org}/brain-{slug}", str(path), "--", "--quiet")
    return {"org": org, "repo": f"{org}/brain-{slug}", "path": path,
            "commits": brain_check.commits(path, "HEAD")}


def changes(clone):
    """Commits made by the skills, oldest first."""
    return [c for c in reversed(clone["commits"]) if c["subject"].startswith(PREFIXES)]


def test_there_is_something_to_check(clone):
    assert changes(clone), "no sync or undo changes on main yet"


def test_every_person_commit_on_main_is_a_skill_change(clone):
    # Only /setup's commits, the workflow's index commits, squash-merged skill changes and
    # the S6 seed commits.
    people = [c for c in clone["commits"] if not brain_check.is_bot(c)]
    first = people[-1]
    for commit in people[:-1]:
        assert commit["subject"].startswith(PREFIXES + ("setup: ", SEED)), \
            f"direct commit on main: {commit['subject']}"
    assert first["subject"] == "Set up bundle"


def test_each_change_is_one_squashed_pull_request_with_a_green_check(clone):
    for commit in changes(clone):
        assert len(commit["parents"].split()) == 1, commit["subject"]
        number = re.search(r"\(#(\d+)\)$", commit["subject"])
        assert number, f"no pull request number: {commit['subject']}"
        pr = json.loads(gh("pr", "view", number.group(1), "--repo", clone["repo"],
                           "--json", "state,mergeCommit,headRefOid,title"))
        assert pr["state"] == "MERGED" and pr["mergeCommit"]["oid"] == commit["hash"]
        runs = json.loads(gh("api", f"repos/{clone['repo']}/commits/{pr['headRefOid']}/check-runs"))
        checks = {r["name"]: r["conclusion"] for r in runs["check_runs"]}
        assert checks.get("brain-check") == "success", (commit["subject"], checks)


def test_each_change_keeps_raw_and_generated_files(clone):
    for commit in changes(clone):
        assert brain_check.raw_edits(commit["changes"]) == [], commit["subject"]
        touched = [p for _, p in commit["changes"]]
        assert not set(touched) & set(brain_check.GENERATED_FILES), commit["subject"]
        added_raw = [p for s, p in commit["changes"] if s == "A" and p.startswith("raw/")]
        limit = 1 if commit["subject"].startswith("sync: ") else 0
        assert len(added_raw) <= limit, (commit["subject"], added_raw)
        outside = [p for p in touched if not p.startswith(("raw/", "memory/"))]
        assert outside == [], (commit["subject"], outside)


def test_every_page_passes_the_checker(clone):
    errors = [f for f in brain_check.run_checks(clone["path"]) if f["severity"] == "error"]
    assert errors == []


def test_index_lists_every_page_once_the_workflow_has_run(clone):
    if not brain_check.is_bot(clone["commits"][0]):
        pytest.skip("the index workflow hasn't run on the newest change yet")
    index = (clone["path"] / "memory" / "index.md").read_text(encoding="utf-8")
    pages = sorted(p for p in brain_check.list_files(clone["path"]) if brain_check.is_page(p))
    for page in pages:
        assert f"]({page[len('memory/'):]})" in index, page


def test_sources_kept_byte_for_byte(clone):
    wanted = [p for p in os.environ.get("BRAIN_TEST_VERBATIM", "").split(",") if p]
    if not wanted:
        pytest.skip("BRAIN_TEST_VERBATIM is not set")
    raw = {p: (clone["path"] / p).read_bytes()
           for p in brain_check.list_files(clone["path"]) if p.startswith("raw/")}
    for name in wanted:
        source = (ROOT / name).read_bytes()
        # A paste in a chat carries no final newline (seen in S5), so only that may differ.
        kept = source in raw.values() or source.removesuffix(b"\n") in raw.values()
        assert kept, f"{name} is not in raw/ unchanged"


def show(clone, rev, path):
    done = subprocess.run(["git", "show", f"{rev}:{path}"], cwd=clone["path"],
                          capture_output=True, text=True)
    return done.stdout if done.returncode == 0 else None


def meta(text):
    block, _ = split_frontmatter(text or "")
    return yaml.safe_load(block[4:-5]) if block else None


def test_each_save_files_pages_from_the_conversation_or_from_pages(clone):
    for commit in changes(clone):
        if not commit["subject"].startswith("save: "):
            continue
        assert commit["changes"], commit["subject"]
        for status, path in commit["changes"]:
            assert status in "AM" and brain_check.is_page(path), (commit["subject"], path)
            page = meta(show(clone, commit["hash"], path))
            assert page["generated"]["by"] == "/save", (commit["subject"], path)
            if status == "M":
                assert page["origin"] == meta(show(clone, commit["hash"] + "^", path))["origin"]
            elif page["origin"] == "save":
                assert any(s.startswith("session:") for s in page["sources"]), path
            else:
                assert page["origin"] == "query" and len(page["sources"]) >= 2, path


def test_each_health_check_fix_is_mechanical(clone):
    for commit in changes(clone):
        if not commit["subject"].startswith("health-check: "):
            continue
        assert commit["changes"], commit["subject"]
        for status, path in commit["changes"]:
            assert status == "M" and brain_check.is_page(path), (commit["subject"], path)
            history = subprocess.run(
                ["git", "log", "--format=%H", commit["hash"] + "^", "--", path],
                cwd=clone["path"], capture_output=True, text=True, check=True).stdout.split()
            earlier = [split_frontmatter(show(clone, h, path) or "")[0] for h in history]
            problems = mechanical_problems(show(clone, commit["hash"] + "^", path),
                                           show(clone, commit["hash"], path),
                                           [m for m in earlier if m])
            assert problems == [], (commit["subject"], path, problems)


def test_every_page_is_plain_markdown_that_github_renders(clone):
    # Acceptance test 8: UTF-8 text any editor opens, and GitHub renders it, with the
    # frontmatter shown as a table rather than as raw text.
    files = brain_check.list_files(clone["path"])
    pages = ["memory.md"] + sorted(p for p in files if p.startswith("memory/") and p.endswith(".md"))
    for page in pages:
        text = (clone["path"] / page).read_bytes().decode("utf-8")
        html = gh("api", f"repos/{clone['repo']}/contents/{page}?ref=main",
                  "-H", "Accept: application/vnd.github.html")
        assert html.strip(), page
        if text.startswith("---\n"):
            assert "<table" in html and "type:" not in html, page
