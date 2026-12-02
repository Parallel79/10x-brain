"""brain_setup.py plan and apply (SPEC 5), against fake_gh.py. No network."""

import contextlib
import io
import json
import os
import shlex
import shutil
import subprocess
import sys
from unittest import mock

import brain_manifest as bm
import brain_setup
import fake_gh
import pytest
import yaml
from helpers import ROOT, TEMPLATE, scaffold

ORG = "10x-test-co"
DEFAULT = yaml.safe_load(
    (ROOT / "tests/fixtures/manifests/valid.md").read_text().split("```yaml\n")[1].split("```")[0])


class Org:
    real_gh = False     # True runs the script and the fake gh as separate programs

    def __init__(self, tmp):
        self.tmp, self.m = tmp, json.loads(json.dumps(DEFAULT))
        (tmp / "bin").mkdir()
        gh = tmp / "bin/gh"
        gh.write_text(f"#!/bin/sh\nexec {shlex.quote(sys.executable)} -I -S "
                      f"{shlex.quote(str(ROOT / 'tests/fake_gh.py'))} \"$@\"\n")
        gh.chmod(0o755)
        (tmp / "gitconfig").write_text(
            f'[url "file://{tmp}/git/"]\n\tinsteadOf = https://github.com/{ORG}/\n'
            '[protocol "file"]\n\tallow = always\n')
        (tmp / "work").mkdir()
        self.env = dict(os.environ, FAKE_GH=str(tmp), GIT_CONFIG_SYSTEM=os.devnull,
                        GIT_CONFIG_GLOBAL=str(tmp / "gitconfig"),
                        PATH=f"{tmp / 'bin'}{os.pathsep}{os.environ['PATH']}")
        self.save({
            "user": "danalee", "scopes": "admin:org, gist, repo, workflow",
            "users": ["danalee", "samortiz", "kimpark", "newperson"],
            "org": {"login": ORG, "plan": {"name": "free"}, "default_repository_permission": "none"},
            "members": {"danalee": {"role": "admin", "state": "active"},
                        "samortiz": {"role": "member", "state": "active"},
                        "kimpark": {"role": "member", "state": "active"}},
            "installations": [], "repos": {}, "teams": {}, "calls": [], "unexpected": []})

    def state(self):
        return json.loads((self.tmp / "state.json").read_text())

    def save(self, state):
        (self.tmp / "state.json").write_text(json.dumps(state))

    def edit(self, change):
        s = self.state()
        change(s)
        self.save(s)

    def run(self, *args):
        path = self.tmp / "work/brain-manifest.md"
        path.write_text("# Manifest\n\n```yaml\n" + yaml.safe_dump(self.m, sort_keys=False) + "```\n")
        argv = [args[0], "--manifest", str(path), *args[1:]]
        if self.real_gh:
            return subprocess.run([sys.executable, str(ROOT / "scripts/brain_setup.py"), *argv],
                                  env=self.env, capture_output=True, text=True, cwd=self.tmp)
        out, err, real = io.StringIO(), io.StringIO(), subprocess.run

        def fake(command, **kw):
            if command[0] != "gh":
                return real(command, **kw)
            fake_gh.HOME = self.tmp
            code, text = fake_gh.handle(command[1:], kw.get("input"))
            return subprocess.CompletedProcess(command, code, text, "")
        with mock.patch.dict(os.environ, self.env), mock.patch("subprocess.run", fake), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = brain_setup.main(argv)
        return subprocess.CompletedProcess(argv, code, out.getvalue(), err.getvalue())

    def plan(self, *args):
        done = self.run("plan", "--json", *args)
        assert done.stdout.startswith("{"), done.stdout + done.stderr
        out = json.loads(done.stdout)
        assert done.returncode == (0 if out["ok"] else 2)
        return out

    def apply(self, *args, plan_args=()):
        plan = self.plan(*plan_args)
        assert plan["ok"], plan["stops"]
        done = self.run("apply", "--plan-hash", plan["hash"], *plan_args, *args)
        assert done.returncode == 0, done.stdout + done.stderr
        return done.stdout

    def lines(self, tag=None, bundle=None):
        return [x["text"] for x in self.plan()["lines"]
                if tag in (None, x["tag"]) and bundle in (None, x["bundle"])]

    def tags(self):
        return {x["tag"] for x in self.plan()["lines"]}

    def stops(self, *args):
        plan = self.plan(*args)
        assert not plan["ok"] and plan["hash"] is None
        return "\n".join(plan["stops"])

    def git(self, repo, *args):
        return subprocess.run(["git", "-C", str(self.tmp / "git" / f"{repo}.git"), *args],
                              check=True, capture_output=True, text=True).stdout

    def file(self, repo, path, ref="main"):
        return self.git(repo, "show", f"{ref}:{path}")

    def commit(self, repo, files, branch="main", new_branch=False):
        work = self.tmp / f"clone-{os.urandom(4).hex()}"
        subprocess.run(["git", "clone", "-q", str(self.tmp / "git" / f"{repo}.git"), str(work)],
                       check=True, capture_output=True)
        for name, text in files.items():
            (work / name).parent.mkdir(parents=True, exist_ok=True)
            (work / name).write_text(text)
        for cmd in (["add", "-A"], ["-c", "user.name=x", "-c", "user.email=x@example.co",
                                    "commit", "-qm", "x"], ["push", "-q", "origin", f"HEAD:{branch}"]):
            subprocess.run(["git", "-C", str(work), *cmd], check=True, capture_output=True)

    def calls(self):
        return self.state()["calls"]

    def clear(self):
        self.edit(lambda s: s.update(calls=[]))

    def team(self, slug):
        return sorted(self.state()["teams"][slug]["members"])

    def rules(self, repo):
        return {r["name"]: r for r in self.state()["repos"][repo]["rulesets"]}


@pytest.fixture
def org(tmp_path, monkeypatch):
    # Review mode is built but locked until the Team org tests pass.
    monkeypatch.setattr(brain_setup, "REVIEW_READY", True, raising=False)
    o = Org(tmp_path)
    yield o
    assert o.state()["unexpected"] == []
    for method, path, _ in o.calls():      # never delete a repo, team or ruleset
        if method == "DELETE":
            assert any(x in path for x in ("/memberships/", "/collaborators/", "/invitations/",
                                           "/repos/")) and not path.startswith(f"repos/{ORG}/x")
            assert "rulesets" not in path
            assert len(path.split("/")) >= 5


def built(org, cache, name):
    """Apply once, then copy the result for every test that starts from there."""
    kept = cache / name
    if not kept.exists():
        org.apply()
        org.clear()
        kept.mkdir()
        shutil.copytree(org.tmp / "git", kept / "git")
        shutil.copy(org.tmp / "state.json", kept)
    else:
        shutil.copytree(kept / "git", org.tmp / "git")
        shutil.copy(kept / "state.json", org.tmp)
    return org


@pytest.fixture(scope="module")
def cache(tmp_path_factory):
    return tmp_path_factory.mktemp("built")


@pytest.fixture
def done(org, cache):
    return built(org, cache, "free")


@pytest.fixture
def team_org(org):
    """Finance requires review: sam owns it, dana (the admin) is deputy, kim contributes."""
    org.edit(lambda s: s["org"].update(plan={"name": "team"}))
    org.m["bundles"][1].update(review="required", deputy="danalee",
                               contributors=["samortiz", "kimpark"])
    return org


@pytest.fixture
def team_done(team_org, cache):
    return built(team_org, cache, "team")


# Create

def test_create(org):
    plan = org.plan()
    assert org.calls() == []                         # plan changes nothing
    assert plan["lines"][0]["tag"] == "widen"
    out = org.apply()
    s = org.state()
    assert sorted(s["repos"]) == ["brain-admin", "brain-company", "brain-finance", "brain-operations"]
    for r in s["repos"].values():
        assert r["settings"]["private"] is True and not r["collaborators"]
    settings = s["repos"]["brain-finance"]["settings"]
    assert settings["allow_squash_merge"] and settings["delete_branch_on_merge"]
    assert not settings["allow_merge_commit"] and not settings["allow_rebase_merge"]
    assert settings["squash_merge_commit_title"] == "PR_TITLE"
    assert settings["description"] == "Pricing, budgets and contracts."
    assert s["repos"]["brain-finance"]["teams"] == {
        "brain-finance-readers": "pull", "brain-finance-contributors": "push"}
    assert s["repos"]["brain-admin"]["teams"] == {}
    assert org.team("brain-company-readers") == ["danalee", "kimpark", "samortiz"]
    assert org.team("brain-finance-contributors") == ["samortiz"]
    assert org.team("brain-operations-readers") == ["kimpark"]   # not its creator, the admin
    assert all(t["privacy"] == "secret" for t in s["teams"].values())
    assert "connector" in out and "https://github.com/10x-test-co/brain-finance" in out


def test_scaffold_matches_s2(done, tmp_path):
    values = {"slug": "finance", "title": "Finance: pricing & budgets",
              "description": "Pricing, budgets and contracts.", "owner": "samortiz",
              "code_owners": "@samortiz", "review": "none", "review_every": "3 months"}
    got = set(done.git("brain-finance", "ls-tree", "-r", "--name-only", "main").split())
    date = yaml.safe_load(done.file("brain-finance", "memory.md").split("---\n")[1])["generated"]["at"]
    want = tmp_path / "want"
    scaffold(want, {**values, "date": date})
    files = {str(p.relative_to(want)) for p in want.rglob("*") if p.is_file()}
    assert got == files
    for name in files:
        assert done.file("brain-finance", name) == (want / name).read_text(), name
    assert done.git("brain-finance", "rev-list", "--count", "main").strip() == "1"
    assert "users.noreply.github.com" in done.git("brain-finance", "log", "-1", "--format=%ae")


def test_admin_repo_holds_the_manifest_and_plan(done):
    assert bm.parse(done.file("brain-admin", "brain-manifest.md"))["github_org"] == ORG
    assert "brain-finance" in done.git("brain-admin", "log", "-1", "--format=%B")


def test_second_plan_only_keeps(done):
    assert done.tags() == {"keep"}
    done.apply()
    assert done.calls() == []


def test_access_is_granted_last(org):
    org.apply()
    calls = [f"{m} {p}" for m, p, _ in org.calls()]
    grant = min(i for i, c in enumerate(calls) if "/memberships/" in c or "/teams/" in c)
    assert max(i for i, c in enumerate(calls) if c == f"POST orgs/{ORG}/repos") < grant


@pytest.mark.parametrize("fail", [
    rf"POST orgs/{ORG}/teams", rf"PUT orgs/{ORG}/teams/brain-finance-readers/memberships/.*",
    rf"PUT orgs/{ORG}/teams/.*/repos/.*", rf"DELETE orgs/{ORG}/teams/.*"])
def test_interrupted_apply_resumes(org, fail):
    plan = org.plan()
    org.edit(lambda s: s.update(fail_on=fail))
    broken = org.run("apply", "--plan-hash", plan["hash"])
    assert broken.returncode == 2 and "plan again" in broken.stdout + broken.stderr
    org.edit(lambda s: s.update(fail_on=None))
    org.apply()
    assert org.tags() == {"keep"}


def test_empty_repo_left_by_an_interrupted_run_is_adopted(org):
    plan = org.plan()
    org.env["GIT_CONFIG_COUNT"] = "1"
    org.env["GIT_CONFIG_KEY_0"], org.env["GIT_CONFIG_VALUE_0"] = "protocol.allow", "never"
    org.run("apply", "--plan-hash", plan["hash"])
    for key in [k for k in org.env if k.startswith("GIT_CONFIG_") and k[-1].isdigit() or k == "GIT_CONFIG_COUNT"]:
        del org.env[key]
    org.apply()
    assert org.tags() == {"keep"}


def test_apply_ends_by_saying_which_repos_go_on_the_connector_app(org):
    """S7: the admin adds each bundle to the connector app, and leaves brain-admin off."""
    out = org.apply()
    tail = out.split("Done.", 1)[1]
    links = [x for x in tail.split() if x.startswith("https://github.com/")]
    assert links and not any(x.endswith("/brain-admin") for x in links)
    assert "Don't add brain-admin" in tail


# Hash

@pytest.mark.parametrize("args", [(), ("--plan-hash", "0" * 64)])
def test_apply_needs_the_right_hash(org, args):
    out = org.run("apply", *args)
    assert out.returncode == 2 and org.calls() == []


def test_apply_refuses_when_github_changed_since_the_plan(done):
    done.m["bundles"][2]["readers"].append("samortiz")
    plan = done.plan()
    done.edit(lambda s: s["teams"]["brain-company-readers"]["members"].remove("kimpark"))
    assert done.run("apply", "--plan-hash", plan["hash"]).returncode == 2 and done.calls() == []


def test_apply_refuses_when_the_manifest_changed_since_the_plan(done):
    plan = done.plan()
    done.m["bundles"][2]["readers"].append("samortiz")
    assert done.run("apply", "--plan-hash", plan["hash"]).returncode == 2 and done.calls() == []


def test_hash_is_stable_and_ignores_the_date(org, monkeypatch):
    assert org.plan()["hash"] == org.plan()["hash"]
    b = bm.validate(DEFAULT)["normalised_manifest"]["bundles"][0]
    assert brain_setup.DATE in brain_setup.render_bundle(b)["memory.md"]


# Every write is in the plan

def test_plan_names_each_new_team_and_the_bundle_list(org):
    text = org.plan()["lines"]
    made = " ".join(x["text"] for x in text if x["tag"] == "create" and x["bundle"] == "finance")
    assert "brain-finance-readers" in made and "brain-finance-contributors" in made
    admin = " ".join(x["text"] for x in text if x["bundle"] == "admin")
    assert "list of bundles: company, finance, operations" in admin


def test_a_keep_only_plan_writes_nothing(done):
    """The bundle list used to be rewritten with no line in the plan."""
    text = json.loads(done.file("brain-admin", "setup-bundles.json"))
    text["bundles"].remove("finance")
    done.commit("brain-admin", {"setup-bundles.json": json.dumps(text)})
    assert any("list of bundles: finance" in t for t in done.lines("change", "admin"))
    done.apply()
    assert done.tags() == {"keep"}


def test_plan_names_every_file_it_changes(done):
    done.m["bundles"][1]["title"] = "Money"
    before = done.git("brain-finance", "rev-parse", "main").strip()
    said = " ".join(done.lines("change", "finance"))
    done.apply()
    changed = done.git("brain-finance", "diff", "--name-only", before, "main").split()
    assert changed == ["CLAUDE.md", "memory.md"]
    assert "CLAUDE.md" in said and "memory.md" in said


@pytest.mark.parametrize("repo", ["brain-admin", "brain-company", "brain-finance", "brain-operations"])
def test_nothing_to_change_means_no_commit(done, repo):
    before = done.git(repo, "rev-parse", "main")
    done.apply()
    assert done.git(repo, "rev-parse", "main") == before and done.calls() == []


def test_a_write_without_a_line_stops_the_plan(done, monkeypatch):
    monkeypatch.setattr(brain_setup.Planner, "_notes",
                        lambda self: self.op(brain_setup.RECORD, "record", text="x"))
    assert "isn't in the plan" in done.stops()


# Widen and narrow

def test_widening_changes_only_that_bundle(done):
    done.m["bundles"][2]["readers"].append("samortiz")
    lines = done.plan()["lines"]
    assert lines[0]["tag"] == "widen" and lines[0]["bundle"] == "operations"
    assert "samortiz" in lines[0]["text"]
    assert {x["tag"] for x in lines if x["bundle"] in ("company", "finance")} == {"keep"}
    done.apply()
    assert [c[:2] for c in done.calls()] == [
        ["PUT", f"orgs/{ORG}/teams/brain-operations-readers/memberships/samortiz"]]
    assert done.tags() == {"keep"}


def test_narrowing(done):
    done.m["bundles"][0]["readers"] = ["danalee", "samortiz"]
    assert any("kimpark" in t for t in done.lines("narrow", "company"))
    assert "widen" not in done.tags()
    done.apply()
    assert done.team("brain-company-readers") == ["danalee", "samortiz"]
    assert done.state()["members"]["kimpark"]["state"] == "active"
    assert done.tags() == {"keep"}


def test_narrowing_happens_before_widening(done):
    done.m["bundles"][0]["readers"] = ["danalee", "samortiz"]
    done.m["bundles"][2]["readers"].append("samortiz")
    done.apply()
    assert [c[0] for c in done.calls()] == ["DELETE", "PUT"]


def test_narrowing_an_org_owner_says_they_still_have_access(done):
    done.m["bundles"][1]["readers"] = ["samortiz"]
    line, = done.lines("narrow", "finance")
    assert line == ("danalee can no longer read Finance: pricing & budgets "
                    "(still can, as an organization owner).")
    done.m["bundles"][0]["readers"] = ["danalee", "samortiz"]
    assert done.lines("narrow", "company") == ["kimpark can no longer read Company."]


def test_access_added_by_hand_is_taken_away(done):
    def change(s):
        r = s["repos"]["brain-finance"]
        r["collaborators"]["kimpark"] = "maintain"
        r["invitations"].append({"id": 9, "invitee": {"login": "newperson"}})
        s["teams"]["sales"] = {"privacy": "closed", "members": [], "invited": [], "children": []}
        r["teams"]["sales"] = "pull"
        r["teams"]["brain-finance-readers"] = "push"
        s["teams"]["brain-finance-contributors"]["members"].append("kimpark")
        s["repos"]["brain-admin"]["collaborators"]["kimpark"] = "read"
    done.edit(change)
    text = "\n".join(done.lines("narrow"))
    for word in ("kimpark", "newperson", "sales"):
        assert word in text
    done.apply()
    r = done.state()["repos"]["brain-finance"]
    assert r["collaborators"] == {} and r["invitations"] == []
    assert r["teams"] == {"brain-finance-readers": "pull", "brain-finance-contributors": "push"}
    assert done.team("brain-finance-contributors") == ["samortiz"]
    assert done.state()["repos"]["brain-admin"]["collaborators"] == {}
    assert "sales" in done.state()["teams"]
    assert done.tags() == {"keep"}


def test_drifted_settings_are_restored(done):
    done.edit(lambda s: s["repos"]["brain-finance"]["settings"].update(
        allow_merge_commit=True, allow_forking=True))
    assert done.lines("change", "finance")
    done.apply()
    settings = done.state()["repos"]["brain-finance"]["settings"]
    assert settings["allow_forking"] is False and settings["allow_merge_commit"] is False
    assert done.tags() == {"keep"}


def test_lost_team_permission_is_restored(done):
    done.edit(lambda s: s["repos"]["brain-finance"]["teams"].pop("brain-finance-readers"))
    assert done.lines("widen", "finance")
    done.apply()
    assert done.tags() == {"keep"}


def test_visible_teams_become_secret(done):
    done.edit(lambda s: [t.update(privacy="closed") for t in s["teams"].values()])
    assert len(done.lines("narrow", "finance")) == 2
    assert "brain-finance-readers" in "\n".join(done.lines("narrow", "finance"))
    assert done.tags() == {"keep", "narrow"}
    done.apply()
    assert [c[0] for c in done.calls()] == ["PATCH"] * 6
    assert all(t["privacy"] == "secret" for t in done.state()["teams"].values())
    assert done.tags() == {"keep"}


@pytest.mark.parametrize("nest, word", [({"children": ["interns"]}, "interns"),
                                        ({"parent": {"slug": "staff"}}, "staff")])
def test_nested_team_is_a_warning_and_is_never_made_secret(done, nest, word):
    done.edit(lambda s: s["teams"]["brain-finance-readers"].update(privacy="closed", **nest))
    text = "\n".join(done.lines("warn", "finance"))
    assert word in text and "members" in text
    done.apply()
    assert done.calls() == []
    done.edit(lambda s: s["teams"]["brain-finance-readers"].update(children=[], parent=None))
    assert done.lines("narrow", "finance")
    done.apply()
    assert done.tags() == {"keep"}


def test_owner_change_takes_the_old_owner_out(done):
    done.m["bundles"][2].update(owner="samortiz", readers=["samortiz"], contributors=["samortiz"])
    assert any("kimpark" in t for t in done.lines("narrow", "operations"))
    done.apply()
    assert done.team("brain-operations-contributors") == ["samortiz"]
    assert done.file("brain-operations", ".github/CODEOWNERS") == "* @samortiz\n"
    assert "owner: \"samortiz\"" in done.file("brain-operations", "memory.md")
    assert done.tags() == {"keep"}


# Invitations

def test_new_person_is_invited_and_stays_pending(done):
    done.m["people"].append({"name": "New Person", "github": "newperson"})
    done.m["bundles"][2]["readers"].append("newperson")
    assert any("newperson" in t for t in done.lines("widen"))
    done.apply()
    done.clear()
    assert done.tags() == {"keep", "warn"} and "newperson" in done.lines("warn")[0]
    done.apply()
    assert done.calls() == []
    done.m["bundles"][2]["readers"].remove("newperson")
    done.m["bundles"][0]["readers"] = ["danalee", "samortiz", "kimpark"]
    assert any("newperson" in t for t in done.lines("narrow"))
    done.apply()
    assert done.state()["teams"]["brain-operations-readers"]["invited"] == []


# Checks before anything

def test_review_ships_locked():
    source = (ROOT / "scripts/brain_setup.py").read_text()
    assert "\nREVIEW_READY = False" in source
    assert "environ.get" not in source               # no switch outside the code


@pytest.mark.parametrize("plan", ["free", "team", "enterprise"])
def test_lock_refuses_required_on_every_plan(team_org, monkeypatch, plan):
    monkeypatch.setattr(brain_setup, "REVIEW_READY", False)
    team_org.edit(lambda s: s["org"].update(plan={"name": plan}))
    text = team_org.stops()
    assert "Finance" in text and "review: none" in text and "upgrade" not in text.lower()
    out = team_org.run("apply", "--plan-hash", "0" * 64)
    assert out.returncode == 2 and team_org.calls() == []


def test_lock_holds_through_the_real_command_line(team_org):
    team_org.real_gh = True
    assert "isn't available yet" in team_org.stops()
    assert team_org.calls() == []


def test_lock_leaves_none_bundles_alone(org, monkeypatch):
    monkeypatch.setattr(brain_setup, "REVIEW_READY", False)
    org.apply()
    assert org.tags() == {"keep"}


def test_lock_never_turns_off_review_that_is_on(team_done, monkeypatch):
    monkeypatch.setattr(brain_setup, "REVIEW_READY", False)
    team_done.stops()
    assert {r["enforcement"] for r in team_done.rules("brain-finance").values()} == {"active"}


def test_free_plan_stops_on_required(team_org):
    team_org.edit(lambda s: s["org"].update(plan={"name": "free"}))
    text = team_org.stops()
    assert "Finance" in text and "upgrade" in text.lower() and "none" in text
    assert team_org.calls() == []


def test_unknown_plan_is_not_taken_for_paid(team_org):
    team_org.edit(lambda s: s["org"].update(plan={}))
    team_org.stops()


@pytest.mark.parametrize("scopes, missing", [
    ("repo, workflow, read:org", "admin:org"), ("repo, admin:org", "workflow"),
    ("admin:org, workflow", "repo"), ("", "admin:org,repo,workflow")])
def test_missing_scopes(org, scopes, missing):
    org.edit(lambda s: s.update(scopes=scopes))
    text = org.stops()
    assert f"gh auth refresh -h github.com -s {missing}" in text


def test_wrong_person_or_org(org):
    org.edit(lambda s: s["members"]["danalee"].update(role="member"))
    assert "owner" in org.stops()


def test_logged_in_as_someone_else(org):
    org.edit(lambda s: s.update(user="samortiz"))
    org.edit(lambda s: s["members"]["samortiz"].update(role="admin"))
    assert "danalee" in org.stops()


def test_unknown_org(org):
    org.m["github_org"] = "nowhere"
    org.stops()
    org.edit(lambda s: s.update(unexpected=[]))      # the fake knows one org only


def test_unknown_handle(org):
    org.m["people"].append({"name": "Typo", "github": "tpyo"})
    assert "tpyo" in org.stops()


def test_invalid_manifest(org):
    org.m["bundles"][0]["review"] = "maybe"
    assert "maybe" in org.stops()


def test_base_permission_needs_its_own_yes(org):
    def change(s):
        s["org"]["default_repository_permission"] = "read"
        for name in ("website", "brain-test"):        # a brain- name doesn't make it a bundle
            s["repos"][name] = {"settings": {"private": True, "archived": False}, "teams": {},
                                "collaborators": {}, "invitations": [], "rulesets": [], "pulls": []}
    org.edit(change)
    plan = org.plan()
    line = [x["text"] for x in plan["lines"] if x["tag"] == "narrow" and x["bundle"] is None][0]
    assert "Other repositories: brain-test, website." in line and "every repository" in line
    assert "Members who aren't owners: kimpark, samortiz." in line
    refused = org.run("apply", "--plan-hash", plan["hash"])
    assert refused.returncode == 2 and "--set-base-permission none" in refused.stdout + refused.stderr
    assert org.calls() == []
    org.apply("--set-base-permission", "none")
    assert org.calls()[0] == ["PATCH", f"orgs/{ORG}", {"default_repository_permission": "none"}]
    assert org.tags() == {"keep"}


def test_notes_say_who_can_always_read_and_which_apps_reach_everything(done):
    done.edit(lambda s: s.update(installations=[
        {"app_slug": "claude", "repository_selection": "all", "permissions": {"workflows": "write"}},
        {"app_slug": "small", "repository_selection": "selected", "permissions": {}}]))
    notes = "\n".join(done.plan()["notes"])
    assert "danalee" in notes and "claude" in notes and "small" not in notes
    assert done.tags() == {"keep"}


# Repos that already exist

def existing(org, name, **settings):
    org.edit(lambda s: s["repos"].update({name: {
        "settings": {"private": True, "archived": False, "default_branch": "main", **settings},
        "teams": {}, "collaborators": {}, "invitations": [], "rulesets": [], "pulls": []}}))
    subprocess.run(["git", "init", "-q", "--bare", "-b", "main",
                    str(org.tmp / "git" / f"{name}.git")], check=True)


def test_foreign_repo_stops(org):
    existing(org, "brain-finance")
    org.commit("brain-finance", {"README.md": "ours"})
    assert "brain-finance" in org.stops()


def test_foreign_admin_repo_stops(org):
    existing(org, "brain-admin")
    org.commit("brain-admin", {"README.md": "ours"})
    assert "brain-admin" in org.stops()


@pytest.mark.parametrize("change, word", [({"private": False}, "public"), ({"archived": True}, "archived")])
@pytest.mark.parametrize("repo", ["brain-finance", "brain-admin"])
def test_public_or_archived_repo_stops(done, repo, change, word):
    done.edit(lambda s: s["repos"][repo]["settings"].update(change))
    assert word in done.stops() and done.calls() == []


def test_renamed_repo_stops(done):
    done.edit(lambda s: s["repos"]["brain-finance"].update(moved_to=f"{ORG}/brain-money"))
    assert "brain-money" in done.stops()


def test_long_lists_are_read_to_the_end(done):
    def change(s):
        team = s["teams"]["brain-company-readers"]
        team["members"] = [f"old{n:03}" for n in range(250)] + team["members"]
    done.edit(change)
    gone = [t for t in done.lines("narrow", "company") if t.startswith("old")]
    assert len(gone) == 250 and "widen" not in done.tags()


def test_a_push_that_loses_a_race_starts_again_from_the_newest_main(done, monkeypatch):
    real, raced = brain_setup.GitHub.git, []

    def race(self, *args, **kw):
        if args[0] == "push" and not raced:
            raced.append(True)
            done.commit("brain-finance", {"memory/from-the-index-run.md": "kept"})
        return real(self, *args, **kw)
    age(done, "brain-finance")
    monkeypatch.setattr(brain_setup.GitHub, "git", race)
    done.apply()
    assert raced and done.file("brain-finance", "memory/from-the-index-run.md") == "kept"
    assert done.tags() == {"keep"}


def test_other_brain_repos_are_left_alone(done):
    existing(done, "brain-test")
    plan = done.plan()
    assert "brain-test" not in json.dumps(plan["lines"])


# Removed bundles

def test_removed_bundle_is_reported_every_time_and_never_touched(done):
    done.m["bundles"].pop()
    assert "no longer in manifest" in done.lines("warn")[0]
    done.apply()
    assert done.calls() == []
    assert "no longer in manifest" in done.lines("warn")[0]
    assert done.team("brain-operations-readers") == ["kimpark"]


def test_archive_is_explicit_and_hashed(done):
    done.m["bundles"].pop()
    plain, archived = done.plan(), done.plan("--archive", "operations")
    assert plain["hash"] != archived["hash"]
    assert done.run("apply", "--plan-hash", plain["hash"], "--archive", "operations").returncode == 2
    done.apply(plan_args=("--archive", "operations"))
    assert done.state()["repos"]["brain-operations"]["settings"]["archived"] is True
    assert [c[:2] for c in done.calls()] == [["PATCH", f"repos/{ORG}/brain-operations"]]
    assert done.tags() == {"keep"}


@pytest.mark.parametrize("slug", ["finance", "admin", "unheard-of"])
def test_archive_refuses(done, slug):
    existing(done, "brain-unheard-of")
    assert slug in done.stops("--archive", slug)


# Files in a bundle

def age(org, repo):
    org.commit(repo, {".github/brain/VERSION": "0.0.9\n", ".github/brain/brain_check.py": "old\n"})


def test_refresh_is_a_commit_on_none(done):
    age(done, "brain-finance")
    assert "update CI files" in done.lines("change", "finance")[0]
    done.apply()
    assert done.file("brain-finance", ".github/brain/brain_check.py") == \
        (TEMPLATE / ".github/brain/brain_check.py").read_text()
    assert done.state()["repos"]["brain-finance"]["pulls"] == []
    assert done.tags() == {"keep"}


def test_refresh_is_a_pull_request_on_required(team_done):
    age(team_done, "brain-finance")
    before = team_done.git("brain-finance", "rev-parse", "main")
    team_done.apply()
    assert team_done.git("brain-finance", "rev-parse", "main") == before
    pull, = team_done.state()["repos"]["brain-finance"]["pulls"]
    assert pull["head"]["ref"].startswith("setup/")
    assert team_done.file("brain-finance", ".github/brain/VERSION", pull["head"]["ref"]) == \
        (TEMPLATE / ".github/brain/VERSION").read_text()
    team_done.clear()
    assert "waiting" in "\n".join(team_done.lines("warn", "finance"))
    team_done.apply()
    assert team_done.calls() == []                   # no second pull request


def test_newer_files_are_left_alone(done):
    done.commit("brain-finance", {".github/brain/VERSION": "9.0.0\n"})
    assert "newer" in done.lines("warn", "finance")[0] and "change" not in done.tags()


def test_tampered_files_are_restored(done):
    done.commit("brain-finance", {".github/workflows/brain.yml": "on: push\n"})
    assert "change" in done.tags()
    done.apply()
    assert done.tags() == {"keep"}


def test_manifest_text_edit_keeps_the_owners_words(done):
    text = done.file("brain-finance", "memory.md")
    done.commit("brain-finance", {"memory.md": text + "\nOwner's own words.\n"})
    assert done.tags() == {"keep"}
    done.m["bundles"][1]["title"] = "Money"
    done.apply()
    new = done.file("brain-finance", "memory.md")
    assert "Owner's own words." in new and yaml.safe_load(new.split("---\n")[1])["title"] == "Money"
    assert done.file("brain-finance", "CLAUDE.md").startswith("# Money\n")
    assert done.tags() == {"keep"}


@pytest.mark.parametrize("front", ["", "no frontmatter", "---\n: [\n---\nbody\n"])
def test_broken_front_page_is_repaired(done, front):
    done.commit("brain-finance", {"memory.md": front})
    done.apply()
    assert done.tags() == {"keep"}


# Review

def test_required_bundle_gets_both_rulesets(team_done):
    rules = team_done.rules("brain-finance")
    main, ci = rules["brain: main"], rules["brain: ci files"]
    assert main["enforcement"] == ci["enforcement"] == "active"
    assert [(a["actor_type"], a["actor_id"]) for a in main["bypass_actors"]] == [("Integration", 15368)]
    by_type = {r["type"]: r.get("parameters") for r in main["rules"]}
    assert set(by_type) == {"deletion", "non_fast_forward", "pull_request", "required_status_checks"}
    pr = by_type["pull_request"]
    assert pr["required_approving_review_count"] == 1
    assert pr["require_code_owner_review"] and pr["dismiss_stale_reviews_on_push"]
    assert by_type["required_status_checks"]["required_status_checks"] == [
        {"context": "brain-check", "integration_id": 15368}]
    assert main["conditions"]["ref_name"] == {"include": ["refs/heads/main"], "exclude": []}
    assert ci["target"] == "push"
    assert [a["actor_type"] for a in ci["bypass_actors"]] == ["OrganizationAdmin"]
    assert ".github/**/*" in ci["rules"][0]["parameters"]["restricted_file_paths"]
    assert team_done.file("brain-finance", ".github/CODEOWNERS") == "* @samortiz @danalee\n"
    assert team_done.rules("brain-company") == {}
    assert team_done.tags() == {"keep"}


def test_gate_is_up_before_anyone_has_access(team_org):
    team_org.apply()
    calls = [f"{m} {p}" for m, p, _ in team_org.calls()]
    assert max(i for i, c in enumerate(calls) if "rulesets" in c) < \
        min(i for i, c in enumerate(calls) if "/teams/" in c)


@pytest.mark.parametrize("change", [
    lambda r: r["bypass_actors"].append({"actor_type": "RepositoryRole", "actor_id": 5, "bypass_mode": "always"}),
    lambda r: r.update(enforcement="disabled"),
    lambda r: r["rules"].pop(),
    lambda r: r["rules"][2]["parameters"].update(dismiss_stale_reviews_on_push=False),
    lambda r: r["conditions"]["ref_name"]["exclude"].append("refs/heads/main")])
def test_weakened_ruleset_is_restored(team_done, change):
    team_done.edit(lambda s: change(s["repos"]["brain-finance"]["rulesets"][0]))
    assert "keep" not in {x["tag"] for x in team_done.plan()["lines"] if x["bundle"] == "finance"}
    team_done.apply()
    assert team_done.tags() == {"keep"}


def test_weakened_ci_ruleset_is_restored(team_done):
    team_done.edit(lambda s: s["repos"]["brain-finance"]["rulesets"][1].update(enforcement="evaluate"))
    team_done.apply()
    assert team_done.tags() == {"keep"}


def test_none_to_required(team_org):
    want = dict(team_org.m["bundles"][1])
    team_org.m["bundles"][1].update(review="none")
    team_org.m["bundles"][1].pop("deputy")
    team_org.apply()
    team_org.m["bundles"][1] = want
    team_org.clear()
    assert team_org.lines("change", "finance")
    team_org.apply()
    assert team_org.state()["repos"]["brain-finance"]["pulls"] == []
    assert "@danalee" in team_org.file("brain-finance", ".github/CODEOWNERS")
    assert team_org.tags() == {"keep"}


@pytest.mark.parametrize("branch, files", [
    ("sneaky", {".github/workflows/evil.yml": "on: push\n"}),
    ("main", {".github/workflows/extra.yml": "on: push\n"})])
def test_turning_review_on_refuses_hidden_workflows(team_org, branch, files):
    want = dict(team_org.m["bundles"][1])
    team_org.m["bundles"][1].update(review="none")
    team_org.apply()
    team_org.commit("brain-finance", files, branch)
    team_org.m["bundles"][1] = want
    assert ("sneaky" if branch != "main" else "extra.yml") in team_org.stops()


def test_extra_workflow_on_a_required_bundle_stops(team_done):
    team_done.commit("brain-finance", {".github/workflows/extra.yml": "on: push\n"})
    assert "extra.yml" in team_done.stops()


def test_required_to_none_disables_and_keeps_the_rulesets(team_done):
    team_done.m["bundles"][1].update(review="none")
    first = team_done.plan()["lines"][0]
    assert first["tag"] == "widen" and first["bundle"] == "finance"
    team_done.apply()
    assert {r["enforcement"] for r in team_done.rules("brain-finance").values()} == {"disabled"}
    assert len(team_done.rules("brain-finance")) == 2
    assert "review: none" in team_done.file("brain-finance", "memory.md")
    assert team_done.tags() == {"keep"}


def test_contributors_wait_until_a_code_owner_has_joined(team_org):
    def change(s):
        s["members"].pop("samortiz")
        s["users"].append("pat")
        s["members"]["pat"] = {"role": "member", "state": "pending"}
    team_org.edit(change)
    team_org.m["people"].append({"name": "Pat", "github": "pat"})
    team_org.m["bundles"][1]["deputy"] = "pat"
    team_org.apply()
    assert "kimpark" not in team_org.team("brain-finance-contributors")
    assert "kimpark" in "\n".join(team_org.lines("warn", "finance"))

    def accept(s):
        s["members"]["samortiz"] = {"role": "member", "state": "active"}
        for t in s["teams"].values():
            if "samortiz" in t["invited"]:
                t["invited"].remove("samortiz")
                t["members"].append("samortiz")
    team_org.edit(accept)
    assert any("kimpark" in t for t in team_org.lines("widen", "finance"))
    team_org.apply()
    assert "kimpark" in team_org.team("brain-finance-contributors")


def test_contributors_lose_write_when_no_code_owner_is_left(team_org):
    team_org.m["people"].append({"name": "New", "github": "newperson"})
    team_org.m["bundles"][1]["deputy"] = "newperson"      # never accepts
    team_org.apply()
    assert "kimpark" in team_org.team("brain-finance-contributors")

    def leave(s):
        s["members"].pop("samortiz")
        for t in s["teams"].values():
            t["members"] = [m for m in t["members"] if m != "samortiz"]
    team_org.edit(leave)
    assert any("kimpark" in t for t in team_org.lines("narrow", "finance"))
    team_org.apply()
    assert "kimpark" not in team_org.team("brain-finance-contributors")


def test_required_owner_change_is_a_pull_request_and_waits_if_only_the_author_could_approve(team_done):
    team_done.m["bundles"][1].update(owner="kimpark", contributors=["kimpark"],
                                     readers=["kimpark", "danalee"])
    assert any("samortiz" in t and "until" in t for t in team_done.lines("warn", "finance"))
    team_done.apply()
    assert "samortiz" in team_done.team("brain-finance-contributors")
    pull, = team_done.state()["repos"]["brain-finance"]["pulls"]
    assert "@kimpark @danalee" in team_done.file("brain-finance", ".github/CODEOWNERS", pull["head"]["ref"])
    team_done.git("brain-finance", "update-ref", "refs/heads/main", f"refs/heads/{pull['head']['ref']}")
    team_done.edit(lambda s: s["repos"]["brain-finance"]["pulls"][0].update(state="closed"))
    assert any("samortiz" in t for t in team_done.lines("narrow", "finance"))
    team_done.apply()
    assert "samortiz" not in team_done.team("brain-finance-contributors")
    assert team_done.tags() == {"keep"}


def test_required_owner_change_is_immediate_if_the_deputy_can_approve(team_org):
    team_org.m["bundles"][1]["deputy"] = "kimpark"
    team_org.apply()
    team_org.m["bundles"][1].update(owner="danalee", contributors=["kimpark"], readers=["kimpark"])
    assert any("samortiz" in t for t in team_org.lines("narrow", "finance"))
    team_org.apply()
    assert "samortiz" not in team_org.team("brain-finance-contributors")


def test_changing_owner_and_deputy_together_is_refused(team_done):
    team_done.m["people"].append({"name": "New", "github": "newperson"})
    team_done.m["bundles"][1].update(owner="kimpark", deputy="newperson")
    assert "one at a time" in team_done.stops()


# Log and output

def test_log_is_next_to_the_manifest_and_holds_no_secrets(org):
    org.env["GH_TOKEN"] = "ghp_" + "a" * 36
    org.apply()
    logs = sorted((org.tmp / "work").glob("setup-log-*.jsonl"))
    assert logs
    text = "".join(p.read_text() for p in logs)
    assert "ghp_" not in text and "Oauth" not in text
    entries = [json.loads(x) for x in text.splitlines()]
    assert any(e.get("git", [""])[0] == "commit" for e in entries)
    assert any(e.get("path") == f"orgs/{ORG}/repos" and e["status"] == 201 for e in entries)


def test_scrub():
    assert "ghp_" not in brain_setup.scrub("x ghp_" + "a" * 36)
    assert "github_pat_" not in brain_setup.scrub("github_pat_" + "a" * 60)


def test_plain_plan_puts_widenings_first_and_ends_with_the_hash(org):
    out = org.run("plan").stdout
    assert out.index("[widen]") < out.index("[create]")
    assert out.strip().splitlines()[-1].startswith("Plan hash: ")


def test_through_the_real_command_line(org):
    org.real_gh = True
    org.apply()
    assert org.tags() == {"keep"}


def test_gh_missing(org):
    org.real_gh = True
    (org.tmp / "only-git").mkdir()
    (org.tmp / "only-git/git").symlink_to(shutil.which("git"))
    org.env["PATH"] = str(org.tmp / "only-git")
    done = org.run("plan")
    assert done.returncode == 2 and "(gh)" in done.stdout


def test_source_has_no_delete_for_repos_teams_or_rulesets():
    source = (ROOT / "scripts/brain_setup.py").read_text()
    for line in source.splitlines():
        if '"DELETE"' in line:
            assert any(x in line for x in ("memberships", "collaborators", "invitations", "/repos/{"))
