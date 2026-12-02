"""brain_check.py (SPEC 6.4, 6.7)."""

import json
import os

import pytest
from helpers import BOT, SAMPLE, Repo, page, run

PAGE_FAULTS = {
    "no-frontmatter": "frontmatter", "bad-yaml": "frontmatter", "bad-date": "frontmatter",
    "missing-title": "title", "title-not-text": "title",
    "long-description": "description", "no-sources": "sources",
    "missing-source": "sources", "bad-session": "sources",
    "escaping-source": "sources", "generated-source": "sources",
    "bad-origin": "origin", "query-from-raw": "origin",
    "bad-generated-by": "generated", "bad-generated-at": "generated",
    "bad-aliases": "aliases", "broken-link": "links", "absolute-link": "links",
    "outside-link": "links", "wiki-link": "links",
}


def check(cwd, *args):
    done = run("brain_check.py", *args, "--json", cwd=cwd)
    assert done.stdout, done.stderr
    data = json.loads(done.stdout)
    assert done.returncode == (0 if data["ok"] else 1)
    return data["findings"]


def found(findings):
    return {(f["severity"], f["file"], f["rule"]) for f in findings}


@pytest.fixture(scope="module")
def sample():
    return check(SAMPLE, "--all")


@pytest.mark.parametrize("name,rule", PAGE_FAULTS.items())
def test_seeded_fault(sample, name, rule):
    path = f"memory/faults/{name}.md"
    assert {(s, r) for s, f, r in found(sample) if f == path} == {("error", rule)}


def test_file_name_is_a_warning(sample):
    path = "memory/faults/Bad_Name.md"
    assert {x for x in found(sample) if x[1] == path} == {("warn", path, "filename")}


def test_nothing_else_is_reported(sample):
    expected = {f"memory/faults/{n}.md" for n in PAGE_FAULTS} | {"memory/faults/Bad_Name.md"}
    assert {f["file"] for f in sample} == expected


def test_findings_have_the_spec_shape(sample):
    assert all(set(f) == {"severity", "file", "rule", "message"} for f in sample)


@pytest.fixture
def repo(tmp_path):
    r = Repo(tmp_path / "r")
    r.commit("scaffold", {
        "raw/a.md": "a\n", "memory/one.md": page("One"),
        "memory/index.md": "# Index\n", "memory/log.md": "# Log\n"})
    r.base = r.git("rev-parse", "HEAD")
    r.git("checkout", "-q", "-b", "change")
    return r


def test_valid_change_passes(repo):
    repo.commit("sync: b", {"raw/b.md": "b\n",
                            "memory/two.md": page("Two", sources=["raw/b.md"], origin="sync")})
    assert check(repo.path, "--base", repo.base) == []


@pytest.mark.parametrize("edit", ["modify", "delete", "rename", "symlink"])
def test_raw_is_immutable(repo, edit):
    if edit == "modify":
        repo.commit("x", {"raw/a.md": "changed\n"})
    elif edit == "delete":
        repo.commit("x", delete=["raw/a.md"])
    elif edit == "rename":
        repo.git("mv", "raw/a.md", "raw/z.md")
        repo.commit("x")
    else:
        (repo.path / "raw/a.md").unlink()
        os.symlink("../memory/one.md", repo.path / "raw/a.md")
        repo.commit("x")
    assert ("error", "raw/a.md", "raw-immutable") in found(check(repo.path, "--base", repo.base))


@pytest.mark.parametrize("name", ["index", "log"])
def test_generated_files_are_off_limits(repo, name):
    repo.commit("x", {f"memory/{name}.md": "mine\n"})
    path = f"memory/{name}.md"
    assert found(check(repo.path, "--base", repo.base)) == {("error", path, "generated-file")}


def test_main_moving_on_is_not_blamed_on_the_change(repo):
    repo.commit("save: two", {"memory/two.md": page("Two")})
    repo.git("checkout", "-q", "main")
    tip = repo.commit("index: abc", {"memory/index.md": "new\n", "raw/new.md": "n\n"}, who=BOT)
    repo.git("checkout", "-q", "change")
    assert check(repo.path, "--base", tip) == []


def test_old_faults_on_other_pages_only_warn(repo):
    repo.git("checkout", "-q", "main")
    base = repo.commit("x", {"memory/old.md": "no frontmatter\n"})
    repo.git("checkout", "-q", "-b", "next")
    repo.commit("save: two", {"memory/two.md": page("Two")})
    assert found(check(repo.path, "--base", base)) == {("warn", "memory/old.md", "frontmatter")}


def test_deleting_a_linked_page_warns_on_the_page_that_links(repo):
    repo.git("checkout", "-q", "main")
    base = repo.commit("x", {"memory/two.md": page("Two", body="[One](one.md)")})
    repo.git("checkout", "-q", "-b", "next")
    repo.commit("undo: one", delete=["memory/one.md"])
    assert found(check(repo.path, "--base", base)) == {("warn", "memory/two.md", "links")}


def test_raw_size_limit(repo):
    repo.commit("x", {"raw/ok.bin": b"\0" * (25 * 1024 * 1024),
                      "raw/big.bin": b"\0" * (25 * 1024 * 1024 + 1)})
    assert found(check(repo.path, "--base", repo.base)) == {("error", "raw/big.bin", "raw-size")}


def test_symlinked_page_is_an_error_and_is_not_followed(repo):
    os.symlink("/etc/hosts", repo.path / "memory/link.md")
    repo.commit("x")
    assert found(check(repo.path, "--base", repo.base)) == {
        ("error", "memory/link.md", "frontmatter")}


def test_range_sees_an_edit_that_was_later_reverted(repo):
    repo.commit("x", {"raw/a.md": "changed\n"})
    repo.commit("y", {"raw/a.md": "a\n"})
    got = found(check(repo.path, "--raw-only", "--range", f"{repo.base}..HEAD"))
    assert got == {("error", "raw/a.md", "raw-immutable")}


def test_raw_only_ignores_pages(repo):
    repo.commit("x", {"memory/bad.md": "nope\n"})
    assert check(repo.path, "--raw-only", "--base", repo.base) == []


def test_range_allows_the_workflow_to_write_generated_files(repo):
    repo.commit("index: abc", {"memory/index.md": "new\n"}, who=BOT)
    assert check(repo.path, "--range", f"{repo.base}..HEAD") == []
    repo.commit("mine", {"memory/log.md": "new\n"})
    assert found(check(repo.path, "--range", f"{repo.base}..HEAD")) == {
        ("error", "memory/log.md", "generated-file")}


def test_links_with_spaces_titles_and_parentheses(repo):
    repo.commit("x", {
        "raw/my file (1).md": "x\n",
        "memory/two.md": page("Two", body="[a](<../raw/my file (1).md>) "
                              "[b](../raw/my%20file%20(1).md 'T') `[c](no.md)`\n\n[r]: one.md")})
    assert check(repo.path, "--base", repo.base) == []


def test_unknown_base_fails_closed(repo):
    done = run("brain_check.py", "--base", "f" * 40, cwd=repo.path)
    assert done.returncode == 2


def test_file_names_cannot_forge_workflow_commands(repo):
    repo.commit("x", {"memory/a\n::warning::x.md": "nope\n"})
    done = run("brain_check.py", "--base", repo.base, cwd=repo.path)
    assert done.returncode == 1
    assert not any(line.startswith("::") for line in done.stdout.splitlines())


def test_text_output_is_readable(repo):
    repo.commit("x", {"raw/a.md": "changed\n"})
    done = run("brain_check.py", "--base", repo.base, cwd=repo.path)
    assert done.stdout.startswith("error: raw/a.md: ")
