"""Plan and apply GitHub changes from a manifest (SPEC 5).

brain_setup.py plan  --manifest brain-manifest.md [--json] [--archive SLUG]
brain_setup.py apply --manifest brain-manifest.md --plan-hash HASH
                     [--set-base-permission none] [--archive SLUG]

`plan` changes nothing. `apply` runs only the plan whose hash it is given.
All GitHub calls use the gh CLI and the person's own login.
"""

import argparse
import base64
import datetime
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import brain_manifest as bm
import yaml

TEMPLATE = Path(__file__).resolve().parent.parent / "templates" / "bundle"
DATE = "@@SETUP-DATE@@"        # filled in when written, so the plan hash ignores the day
SCOPES = ("admin:org", "repo", "workflow")
MANIFEST, STATE = "brain-manifest.md", "setup-bundles.json"
REVIEW_READY = False           # review: required is locked until its Team org tests pass
ACTIONS_APP = 15368            # the GitHub Actions app
MAIN_RULES, CI_RULES = "brain: main", "brain: ci files"
SETTINGS = {
    "allow_squash_merge": True, "allow_merge_commit": False, "allow_rebase_merge": False,
    "squash_merge_commit_title": "PR_TITLE", "squash_merge_commit_message": "PR_BODY",
    "delete_branch_on_merge": True,
}
RULESETS = {
    MAIN_RULES: {
        "name": MAIN_RULES, "target": "branch", "enforcement": "active",
        "bypass_actors": [{"actor_type": "Integration", "actor_id": ACTIONS_APP,
                           "bypass_mode": "always"}],
        "conditions": {"ref_name": {"include": ["refs/heads/main"], "exclude": []}},
        "rules": [
            {"type": "deletion"},
            {"type": "non_fast_forward"},
            {"type": "pull_request", "parameters": {
                "required_approving_review_count": 1, "require_code_owner_review": True,
                "dismiss_stale_reviews_on_push": True, "require_last_push_approval": False,
                "required_review_thread_resolution": False, "allowed_merge_methods": ["squash"]}},
            {"type": "required_status_checks", "parameters": {
                "strict_required_status_checks_policy": False,
                "required_status_checks": [
                    {"context": "brain-check", "integration_id": ACTIONS_APP}]}},
        ],
    },
    # Contributors can't push a workflow of their own, on any branch (DECISIONS O2).
    CI_RULES: {
        "name": CI_RULES, "target": "push", "enforcement": "active",
        "bypass_actors": [{"actor_type": "OrganizationAdmin", "actor_id": 1,
                           "bypass_mode": "always"}],
        "rules": [{"type": "file_path_restriction", "parameters": {
            "restricted_file_paths": [".github", ".github/*", ".github/**/*"]}}],
    },
}


class Stop(Exception):
    pass


def scrub(text):
    return re.sub(r"(gh[a-z]_|github_pat_)[A-Za-z0-9_]{10,}", "[hidden]", text)


def low(names):
    return {n.lower() for n in names}


class GitHub:
    def __init__(self, log):
        self.log, self.scopes = log, ""

    def note(self, **entry):
        line = json.dumps({"at": datetime.datetime.now().isoformat(timespec="seconds"), **entry})
        with open(self.log, "a", encoding="utf-8") as out:
            out.write(scrub(line) + "\n")

    def call(self, method, path, body=None, missing=()):
        """One API call. Returns the data, or None for a status in `missing`."""
        command = ["gh", "api", "-i", "--method", method,
                   "-H", "X-GitHub-Api-Version: 2022-11-28", path]
        if body is not None:
            command += ["--input", "-"]
        try:
            done = subprocess.run(command, input=None if body is None else json.dumps(body),
                                  capture_output=True, text=True, encoding="utf-8")
        except OSError:
            raise Stop("The GitHub command line tool (gh) isn't installed.") from None
        head, _, text = done.stdout.replace("\r\n", "\n").partition("\n\n")
        found = re.match(r"HTTP/\S+ (\d+)", head)
        status = int(found.group(1)) if found else 0
        self.note(method=method, path=path, body=body, status=status, result=text[:2000])
        if not found:
            raise Stop(f"gh couldn't reach GitHub: {scrub(done.stderr.strip())}")
        scopes = re.search(r"^x-oauth-scopes:[ \t]*(.*)$", head, re.I | re.M)
        if scopes:
            self.scopes = scopes.group(1)
        if status in missing:
            return None
        if status >= 400:
            raise Stop(f"GitHub refused {method} {path} ({status}): {scrub(text.strip()[:300])}")
        return json.loads(text) if text.strip() else {}

    def get(self, path, missing=(404,)):
        return self.call("GET", path, missing=missing)

    def pages(self, path, key=None):
        found, page = [], 1
        while True:
            mark = "&" if "?" in path else "?"
            data = self.call("GET", f"{path}{mark}per_page=100&page={page}")
            part = data[key] if key else data
            found += part
            if len(part) < 100:
                return found
            page += 1

    def git(self, *args, cwd=None, check=True):
        command = ["git", "-c", "credential.helper=", "-c", "credential.helper=!gh auth git-credential",
                   "-c", f"core.hooksPath={os.devnull}", "-c", "commit.gpgsign=false",
                   "-c", "core.autocrlf=false", *args]
        done = subprocess.run(command, cwd=cwd, capture_output=True, text=True, errors="replace",
                              env=dict(os.environ, GIT_TERMINAL_PROMPT="0"))
        words = list(args)
        while words[0] == "-c":
            words = words[2:]
        self.note(git=words[:2], cwd=str(cwd or ""), status=done.returncode,
                  result=done.stderr[:500])
        if check and done.returncode:
            raise Stop(f"git {args[0]} failed: {scrub(done.stderr.strip()[:300])}")
        return done


# Rendering

def render(text, values):
    """Fill {{name}} as plain text and {{name_yaml}} as a quoted YAML string."""
    def fill(match):
        key = match.group(1)
        if key.endswith("_yaml"):
            return json.dumps(values[key[:-5]], ensure_ascii=False)
        return values[key]
    return re.sub(r"\{\{(\w+)\}\}", fill, text)


def render_bundle(bundle):
    values = {k: bundle[k] for k in ("slug", "title", "description", "owner", "review",
                                     "review_every")}
    values["code_owners"] = " ".join(f"@{who}" for who in bm.code_owners(bundle))
    values["date"] = DATE
    files = {}
    for path in sorted(TEMPLATE.rglob("*")):
        name = path.relative_to(TEMPLATE).as_posix()
        if path.is_file() and "__pycache__" not in name and path.name != ".DS_Store":
            text = path.read_text(encoding="utf-8")
            if name.endswith(".tmpl"):
                name, text = name[:-5], render(text, values)
            files[name] = text
    return files


def front_page(text):
    """(fields, body) of a bundle's memory.md. Fields are {} when they can't be read."""
    found = re.match(r"---\n(.*?)^---\n(.*)\Z", text or "", re.DOTALL | re.MULTILINE)
    if not found:
        return {}, None
    try:
        fields = yaml.safe_load(found.group(1))
    except yaml.YAMLError:
        fields = None
    return (fields if isinstance(fields, dict) else {}), found.group(2)


def version(text):
    found = re.fullmatch(r"\s*(\d+)\.(\d+)\.(\d+)\s*", text or "")
    return tuple(int(n) for n in found.groups()) if found else (0, 0, 0)


def same_rules(live, want):
    """GitHub adds fields of its own, so compare only what we set."""
    def actors(rules):
        return sorted((a["actor_type"], a["actor_id"] if a["actor_type"] == "Integration" else 0,
                       a["bypass_mode"]) for a in rules.get("bypass_actors") or [])

    def holds(have, need):
        if isinstance(need, dict):
            return isinstance(have, dict) and all(k in have and holds(have[k], v)
                                                  for k, v in need.items())
        if isinstance(need, list):
            return (isinstance(have, list) and len(have) == len(need)
                    and all(any(holds(h, n) for h in have) for n in need))
        return have == need
    rest = {k: v for k, v in want.items() if k not in ("bypass_actors", "rules")}
    return (actors(live) == actors(want) and holds(live, rest)
            and all(any(holds(rule, need) for rule in live.get("rules") or [])
                    for need in want["rules"]))


# Plan

# Order of work. Protection goes up before access is given; access is taken before it is given.
BASE, ADMIN, REPO, RULES_OFF, FILES, RULES_ON, NARROW, GRANT, ARCHIVE, RECORD = range(10)


class Planner:
    def __init__(self, gh, path, archive=()):
        self.gh, self.path, self.archive = gh, Path(path), list(archive)
        self.lines, self.stops, self.notes, self.ops = [], [], [], []
        self.org = self.plan_name = None
        self.links = []

    def line(self, tag, bundle, text):
        self.lines.append({"tag": tag, "bundle": bundle, "text": text})

    def op(self, phase, what, **args):
        self.ops.append([phase, what, args])

    def build(self):
        try:
            self._build()
        except Stop as problem:
            self.stops.append(str(problem))
        # Every write must have a line the admin can read.
        shown = {x["bundle"] for x in self.lines if x["tag"] not in ("keep", "warn")}
        for _, what, args in self.ops:
            where = self._bundle_of(what, args)
            if not self.stops and where not in shown:
                self.stops.append(f"A change ({what}) isn't in the plan. This is a fault in /setup. "
                                  "Nothing was changed.")
        tags = ("widen", "narrow", "warn", "create", "change", "keep")
        order = {None: -2, "admin": -1}
        for item in self.lines:
            order.setdefault(item["bundle"], len(order))
        self.lines.sort(key=lambda x: (x["tag"] != "widen", order[x["bundle"]],
                                       tags.index(x["tag"])))
        self.ops.sort(key=lambda op: op[0])
        return self

    @staticmethod
    def _bundle_of(what, args):
        """Which group of lines an operation belongs to."""
        if what == "base":
            return None
        name = args.get("repo") or args.get("name") or args.get("team") or "brain-admin"
        if "team" in args or what == "team":
            name = re.sub(r"-(readers|contributors)\Z", "", args.get("team") or args["name"])
            if args.get("repo"):
                name = args["repo"]
        return name[len("brain-"):]

    @property
    def hash(self):
        if self.stops:
            return None
        what = json.dumps([self.org, self.lines, self.ops], sort_keys=True)
        return hashlib.sha256(what.encode()).hexdigest()

    def text(self):
        out, last = [], object()
        for item in self.lines:
            first = item["tag"] == "widen"
            group = "Widens access" if first else (
                {None: "Organization", "admin": "brain-admin"}.get(item["bundle"])
                or f"brain-{item['bundle']}")
            if group != last:
                out += ([""] if out else []) + [group]
                last = group
            where = f"brain-{item['bundle']}: " if first and item["bundle"] else ""
            out.append(f"  [{item['tag']}] {where}{item['text']}")
        return "\n".join(out)

    def _build(self):
        checked = bm.load(self.path)
        if not checked["ok"]:
            self.stops += checked["errors"]
            return
        m = self.manifest = checked["normalised_manifest"]
        self.notes += checked["warnings"] + checked["changes"]
        self._check_person_and_org(m)
        self._check_handles(m)
        required = [b["title"] for b in m["bundles"] if b["review"] == "required"]
        if required and not REVIEW_READY:
            self.stops.append(
                f"These bundles require review: {', '.join(required)}. That isn't available yet. "
                "To go on, switch them to review: none in the manifest. Then anyone who may change "
                "them can do so with nobody approving.")
        elif required and not self.paid:
            self.stops.append(
                f"These bundles require review: {', '.join(required)}. This organization is on "
                f"GitHub's {self.plan_name or 'unknown'} plan, which can't enforce it on private "
                "repositories. Either upgrade the organization to GitHub Team, or switch these "
                "bundles to review: none in the manifest.")
        if self.stops:
            return
        self._base_permission()
        managed = self._admin_repo(m)
        for bundle in m["bundles"]:
            self._bundle(m, bundle)
        self._removed(managed, {b["slug"] for b in m["bundles"]})
        self._notes()

    def _check_person_and_org(self, m):
        self.me = self.gh.call("GET", "user")
        have = {s.strip() for s in self.gh.scopes.split(",")}
        missing = [s for s in SCOPES if s not in have]
        if missing:
            raise Stop("Your GitHub login needs more permission. Run: gh auth refresh -h "
                       f"github.com -s {','.join(missing)}")
        if self.me["login"].lower() != m["admin"]["github"].lower():
            raise Stop(f"You are logged in as {self.me['login']}, but the manifest says the admin "
                       f"is {m['admin']['github']}.")
        data = self.gh.get(f"orgs/{m['github_org']}")
        if data is None:
            raise Stop(f"There is no GitHub organization called {m['github_org']} that you can see.")
        self.org, self.data = data["login"], data
        mine = self.gh.get(f"orgs/{self.org}/memberships/{self.me['login']}") or {}
        if mine.get("role") != "admin" or mine.get("state") != "active":
            raise Stop(f"You need to be an owner of the {self.org} organization.")
        self.plan_name = (data.get("plan") or {}).get("name")
        self.paid = self.plan_name not in (None, "free")
        self.admins = low(u["login"] for u in self.gh.pages(f"orgs/{self.org}/members?role=admin"))
        self.joined = low(u["login"] for u in self.gh.pages(f"orgs/{self.org}/members"))

    def _check_handles(self, m):
        for who in bm.everyone(m):
            found = self.gh.get(f"users/{who}")
            if not found or found.get("type") != "User":
                self.stops.append(f"There is no person on GitHub called {who}.")

    def _base_permission(self):
        self.base = self.data.get("default_repository_permission")
        if self.base == "none":
            return
        if self.base is None:
            raise Stop("GitHub didn't say what the organization's base permission is.")
        ours = {"brain-admin", *(f"brain-{b['slug']}" for b in self.manifest["bundles"])}
        others = sorted(r["name"] for r in self.gh.pages(f"orgs/{self.org}/repos")
                        if r["name"] not in ours)
        people = sorted(self.joined - self.admins)
        self.line("narrow", None,
                  f"Set the organization's base permission from {self.base} to none. Today every "
                  "member can open every repository, so bundles wouldn't be private. This covers "
                  "every repository in the organization, not only bundles. Members keep only the "
                  "access they were given directly or through a team. Other repositories: "
                  + (", ".join(others) or "none") + ". Members who aren't owners: "
                  + (", ".join(people) or "none") + ".")
        self.op(BASE, "base")

    def _repo(self, name):
        data = self.gh.get(f"repos/{self.org}/{name}")
        if data is None:
            return None
        if data["full_name"].lower() != f"{self.org}/{name}".lower():
            raise Stop(f"{name} was renamed or moved to {data['full_name']}. Rename it back first.")
        if not data["private"]:
            raise Stop(f"{name} is public. Make it private on GitHub, and check who saw it.")
        if data["archived"]:
            raise Stop(f"{name} is archived. Unarchive it on GitHub first.")
        return data

    def _file(self, repo, path):
        data = self.gh.get(f"repos/{self.org}/{repo}/contents/{path}")
        if not isinstance(data, dict) or data.get("type") != "file":
            return None
        return base64.b64decode(data["content"]).decode("utf-8", "replace")

    def _empty(self, repo):
        return self.gh.get(f"repos/{self.org}/{repo}/commits?per_page=1", missing=(409,)) is None

    def _strangers(self, repo, bundle):
        """Access that isn't from the bundle's own teams."""
        base = f"repos/{self.org}/{repo}"
        for person in self.gh.pages(f"{base}/collaborators?affiliation=direct"):
            if person["login"].lower() not in self.admins:
                self.line("narrow", bundle, f"Remove the access {person['login']} was given by hand.")
                self.op(NARROW, "drop_person", repo=repo, who=person["login"])
        for invite in self.gh.pages(f"{base}/invitations"):
            who = (invite.get("invitee") or {}).get("login") or "someone"
            self.line("narrow", bundle, f"Cancel the invitation {who} was given by hand.")
            self.op(NARROW, "drop_invite", repo=repo, id=invite["id"])
        teams = {t["slug"]: t["permission"] for t in self.gh.pages(f"{base}/teams")}
        ours = {f"{repo}-readers", f"{repo}-contributors"} if bundle != "admin" else set()
        for team in sorted(set(teams) - ours):
            self.line("narrow", bundle, f"Take this repository away from the team {team}.")
            self.op(NARROW, "drop_team", repo=repo, team=team)
        return teams

    def _admin_repo(self, m):
        repo, text = "brain-admin", self.path.read_text(encoding="utf-8")
        live, managed, recorded = self._repo(repo), [], None
        start = len(self.lines)
        if live is None:
            self.line("create", "admin", "Create the private repository brain-admin. Only "
                                         "organization owners can open it.")
            self.op(ADMIN, "repo", name=repo, description="Brain manifest and setup history.")
        else:
            state = self._file(repo, STATE)
            if state is None and not self._empty(repo):
                raise Stop("brain-admin already exists and wasn't made by /setup.")
            if state is not None:
                try:
                    managed = json.loads(state)["bundles"]
                    if not all(isinstance(s, str) and bm.SLUG.match(s) for s in managed):
                        raise ValueError
                except (ValueError, KeyError, TypeError):
                    raise Stop(f"{STATE} in brain-admin can't be read. Restore it from its "
                               "history on GitHub.") from None
            recorded = self._file(repo, MANIFEST)
            self._strangers(repo, "admin")
        slugs = sorted(set(managed) | {b["slug"] for b in m["bundles"]})
        if slugs != sorted(managed):
            self.line("change", "admin", "Add to its list of bundles: "
                      + ", ".join(s for s in slugs if s not in managed) + ".")
            self.op(ADMIN, "state", bundles=slugs)
        if recorded != text:
            self.line("change", "admin", "Record this manifest in brain-admin.")
            self.op(RECORD, "record", text=text)
        if len(self.lines) == start:
            self.line("keep", "admin", "Nothing to change.")
        return managed

    def _bundle(self, m, bundle):
        slug, repo = bundle["slug"], f"brain-{bundle['slug']}"
        start = len(self.lines)
        live = self._repo(repo)
        self.links.append(f"https://github.com/{self.org}/{repo}")
        files = render_bundle(bundle)
        scaffolded, rules, teams = False, {}, {}
        if live is None:
            self.line("create", slug, f"Create the private repository {repo} for {bundle['title']}.")
            self.op(REPO, "repo", name=repo, description=bundle["description"])
        else:
            scaffolded = self._file(repo, ".github/brain/VERSION") is not None
            if not scaffolded and not self._empty(repo):
                raise Stop(f"{repo} already exists and wasn't made by /setup. Rename it, or use "
                           "another slug.")
            want = {**SETTINGS, "description": bundle["description"]}
            wrong = {k: v for k, v in want.items() if live.get(k) != v}
            if live.get("allow_forking"):
                wrong["allow_forking"] = False
            if wrong:
                self.line("change", slug, "Set on the repository: " + ", ".join(sorted(wrong)) + ".")
                self.op(REPO, "settings", repo=repo, settings=wrong)
            if live.get("default_branch") != "main" and scaffolded:
                raise Stop(f"{repo}: the default branch must be main.")
            teams = self._strangers(repo, slug)
            if self.paid:
                for item in self.gh.pages(f"repos/{self.org}/{repo}/rulesets?includes_parents=false"):
                    if item["name"] in RULESETS:
                        rules[item["name"]] = self.gh.get(
                            f"repos/{self.org}/{repo}/rulesets/{item['id']}")
        required = bundle["review"] == "required"
        gated = rules.get(MAIN_RULES, {}).get("enforcement") == "active"
        if required and scaffolded:
            self._hidden_workflows(repo, gated)
        owners = low(bm.code_owners(bundle))
        if not scaffolded:
            self.line("create", slug, "Add the starting files.")
            self.op(FILES, "scaffold", repo=repo, files=files)
        else:
            found = self._changed_files(repo, slug, bundle, files)
            if found and gated and required:
                owners = self._pull_request(repo, slug, found, files)
            elif found:
                self.op(FILES, "commit", repo=repo, files=found)
            elif gated and required:
                owners = self._code_owners(files[".github/CODEOWNERS"])
        self._rules(repo, slug, bundle, rules, required)
        self._access(m, bundle, repo, teams, owners, required and gated and scaffolded)
        if all(x["tag"] == "warn" for x in self.lines[start:]):
            self.line("keep", slug, "Nothing to change.")

    def _hidden_workflows(self, repo, gated):
        """A contributor's own workflow could get past the gate (DECISIONS O2)."""
        listed = self.gh.get(f"repos/{self.org}/{repo}/contents/.github/workflows") or []
        extra = sorted(x["name"] for x in listed if x["name"] != "brain.yml")
        if extra:
            raise Stop(f"{repo} has workflows /setup didn't put there: {', '.join(extra)}. They "
                       "could get past review. Remove them first.")
        if gated:
            return
        with tempfile.TemporaryDirectory() as tmp:
            self.gh.git("clone", "--quiet", "--mirror", self._url(repo), tmp)

            def tree(ref):
                return self.gh.git("rev-parse", "--verify", "--quiet", f"{ref}:.github",
                                   cwd=tmp, check=False).stdout.strip()
            refs = self.gh.git("for-each-ref", "--format=%(refname)", "refs/heads", "refs/tags",
                               cwd=tmp).stdout.split()
            odd = [r for r in refs if tree(r) not in ("", tree("refs/heads/main"))]
        if odd:
            raise Stop(f"Before review can be turned on for {repo}, remove these branches or tags. "
                       "Their .github files differ from main's and could get past review: "
                       + ", ".join(odd))

    def _changed_files(self, repo, slug, bundle, files):
        found = {}
        have = {name: self._file(repo, name) for name in files
                if name.startswith(".github/") or name in ("memory.md", "CLAUDE.md")}
        ci = {n: t for n, t in files.items() if n.startswith((".github/brain/", ".github/workflows/"))}
        old, new = have[".github/brain/VERSION"], files[".github/brain/VERSION"]
        if version(old) > version(new):
            self.line("warn", slug, f"Its CI files ({old.strip()}) are newer than this plugin "
                                    f"({new.strip()}). Update the plugin. Nothing was changed.")
        else:
            wrong = {n: t for n, t in ci.items() if have[n] != t}
            if wrong:
                found.update(wrong)
                self.line("change", slug,
                          f"update CI files from {old.strip()} to {new.strip()}."
                          if version(old) < version(new) else "Restore CI files that were edited.")
        name = ".github/CODEOWNERS"
        if have[name] != files[name]:
            found[name] = files[name]
            self.line("change", slug, "Name the code owners: "
                      + ", ".join(bm.code_owners(bundle)) + ".")
        fields, body = front_page(have["memory.md"])
        keys = ("title", "description", "owner", "review", "review_every")
        changed = [k for k in keys if fields.get(k) != bundle[k]]
        if changed or have["CLAUDE.md"] is None:
            found["CLAUDE.md"] = files["CLAUDE.md"]
        if changed:
            page = files["memory.md"]
            if body is not None:         # keep what the owner wrote under the fields
                page = page[:len(page) - len(front_page(page)[1])] + body
            found["memory.md"] = page
            self.line("change", slug, "Update the front page (memory.md) and CLAUDE.md: "
                      + ", ".join(changed) + ".")
        elif "CLAUDE.md" in found:
            self.line("change", slug, "Restore CLAUDE.md.")
        return found

    @staticmethod
    def _code_owners(text):
        found = re.search(r"^\*[ \t]+(.+)$", text or "", re.M)
        return low(w[1:] for w in found.group(1).split() if w.startswith("@")) if found else set()

    def _pull_request(self, repo, slug, found, files):
        """Deliver files through review. Returns who main's CODEOWNERS names today."""
        now = self._code_owners(self._file(repo, ".github/CODEOWNERS"))
        then = self._code_owners(files[".github/CODEOWNERS"])
        if now and not now & then:
            raise Stop(f"{repo}: the owner and the deputy can't both change in one go, because "
                       "nobody who is left could approve it. Change them one at a time.")
        digest = hashlib.sha256(json.dumps(found, sort_keys=True).encode()).hexdigest()[:12]
        pulls = self.gh.pages(f"repos/{self.org}/{repo}/pulls?state=open")
        waiting = [p for p in pulls if p["head"]["ref"].startswith(f"setup/{digest}-")]
        self.lines = [x for x in self.lines if not (
            waiting and x["bundle"] == slug and x["tag"] == "change"
            and x["text"].startswith(("update CI", "Restore C", "Name the", "Update the")))]
        if waiting:
            self.line("warn", slug, "File changes are waiting for approval: "
                                    + waiting[0]["html_url"])
        else:
            self.line("change", slug, "The file changes go in a pull request, for a code owner "
                                      "to approve.")
            self.op(FILES, "pull", repo=repo, files=found, branch=f"setup/{digest}")
        return now

    def _rules(self, repo, slug, bundle, rules, required):
        active = [n for n, r in rules.items() if r.get("enforcement") != "disabled"]
        if not required:
            if active:
                self.line("widen", slug, "Turn review off. Contributors will be able to change "
                                         f"{bundle['title']} with nobody approving. The rules are "
                                         "kept, switched off.")
                for name in sorted(active):
                    self.op(RULES_OFF, "rules_off", repo=repo, id=rules[name]["id"])
            return
        wrong = [n for n in RULESETS if n not in rules or not same_rules(rules[n], RULESETS[n])]
        if wrong:
            self.line("change", slug,
                      "Turn review on: changes to main need approval by the owner or the deputy, "
                      "and only organization owners can change .github files."
                      if not active else "Restore the review rules.")
            for name in wrong:
                self.op(RULES_ON, "rules_on", repo=repo, name=name,
                        id=rules.get(name, {}).get("id"))

    def _access(self, m, bundle, repo, teams, owners, through_review):
        slug = bundle["slug"]
        want = {f: set(bm.members(m, bundle, f)) for f in ("readers", "contributors")}
        named = {o for o in bm.code_owners(bundle)}
        kept = set()
        push = f"{repo}-contributors"
        live_push = {u["login"] for u in self._team_people(push, "members")}
        if bundle["review"] == "required":
            me = self.me["login"].lower()

            def can(who):
                return who in self.joined and (who in low(want["contributors"]) or who in self.admins)
            if through_review and owners != low(named):
                if not any(can(o) and o != me for o in owners):
                    kept = {p for p in live_push if p.lower() in owners and p.lower() != me
                            and p.lower() in self.joined}
                    if not kept:
                        raise Stop(f"{repo}: nobody could approve the change of code owners.")
                    self.line("warn", slug, f"{', '.join(sorted(kept))} keeps Write until the "
                                            "change of code owners is approved, because nobody "
                                            "else could approve it.")
            if not any(can(o) for o in owners) and not kept:
                held = want["contributors"] - named
                if held:
                    self.line("warn", slug, "No code owner has joined yet, so nothing would be "
                              f"reviewed. Waiting to give Write to: {', '.join(sorted(held))}. "
                              "Run /setup again once the owner or the deputy has accepted.")
                want["contributors"] &= named
        want["contributors"] |= kept
        verbs = {"readers": ("read", "pull"), "contributors": ("change", "push")}
        for field, (verb, permission) in verbs.items():
            self._team(bundle, repo, f"{repo}-{field}", want[field], verb, permission, teams)

    def _team_people(self, team, kind):
        path = f"orgs/{self.org}/teams/{team}"
        return self.gh.pages(f"{path}/{kind}") if self.gh.get(path) else []

    def _team(self, bundle, repo, team, want, verb, permission, teams):
        slug, title = bundle["slug"], bundle["title"]
        path = f"orgs/{self.org}/teams/{team}"
        live = self.gh.get(path)
        have, invited = {}, {}
        if live is None:
            self.line("create", slug, f"Create the hidden team {team}.")
            self.op(GRANT, "team", name=team, keep_me=self.me["login"].lower() in low(want))
        else:
            have = {u["login"].lower(): u["login"] for u in self.gh.pages(f"{path}/members")}
            invited = {u["login"].lower(): u["login"] for u in self.gh.pages(f"{path}/invitations")
                       if u.get("login")}
            nested = False
            for child in self.gh.pages(f"{path}/teams"):
                nested = True
                self.line("warn", slug, f"The team {child['slug']} sits under {team}, so its members "
                                        f"can {verb} {title} too. Move it on GitHub.")
            if live.get("parent"):
                nested = True
                self.line("warn", slug, f"{team} sits under the team {live['parent']['slug']}, so "
                                        "it gets that team's access, and other members can see "
                                        "it. Move it on GitHub.")
            if live.get("privacy") != "secret" and not nested:     # GitHub refuses if nested
                self.line("narrow", slug, f"Hide the team {team} from members who aren't in it.")
                self.op(NARROW, "team_privacy", team=team)
        drop = {k: v for k, v in {**have, **invited}.items() if k not in low(want)}
        for who in sorted(drop.values()):
            self.line("narrow", slug, f"{who} can no longer {verb} {title}" + (
                " (still can, as an organization owner)." if who.lower() in self.admins else "."))
            self.op(NARROW, "leave", team=team, who=who)
        now = teams.get(team)
        if now not in (None, permission) and permission == "pull":
            self.line("narrow", slug, f"Lower the team {team} from {now} to read.")
        elif now not in (None, permission, "pull", "triage"):
            self.line("narrow", slug, f"Lower the team {team} from {now} to write.")
        elif now != permission and live is not None:
            who = sorted(v for k, v in have.items() if k in low(want))
            self.line("widen", slug, f"Give the team {team} back its access: "
                                     f"{', '.join(who) or 'no members yet'} can {verb} {title}.")
        add = sorted(w for w in want if w.lower() not in have and w.lower() not in invited)
        if add:
            self.line("widen", slug, f"{', '.join(add)} can {verb} {title}."
                      + "".join(f" {w} will be invited to the organization."
                                for w in add if w.lower() not in self.joined))
        for who in sorted(v for k, v in invited.items() if k in low(want)):
            self.line("warn", slug, f"Waiting for {who} to accept the invitation ({verb}).")
        if now != permission:
            lower = now not in (None, "pull", "triage")
            self.op(NARROW if lower else GRANT, "team_repo", team=team, repo=repo,
                    permission=permission)
        for who in add:
            self.op(GRANT, "join", team=team, who=who)

    def _removed(self, managed, current):
        for slug in self.archive:
            if slug in current or slug not in managed:
                raise Stop(f"Can't archive {slug}: it is still in the manifest, or /setup didn't "
                           "make it.")
        for slug in sorted(set(managed) - current):
            repo = self.gh.get(f"repos/{self.org}/brain-{slug}")
            if repo is None:
                self.notes.append(f"brain-{slug} is no longer in the manifest or on GitHub.")
            elif repo["archived"]:
                self.notes.append(f"brain-{slug} is archived. Its readers can still read it.")
            elif slug in self.archive:
                self.line("change", slug, "Archive it. It becomes read-only; nothing is deleted "
                                          "and its readers can still read it.")
                self.op(ARCHIVE, "archive", repo=f"brain-{slug}")
            else:
                self.line("warn", slug, "no longer in manifest. Nothing was changed: the people "
                                        "who had access still have it.")

    def _notes(self):
        self.notes.append("Organization owners can always read and change every bundle: "
                          + ", ".join(sorted(self.admins)) + ".")
        for app in self.gh.pages(f"orgs/{self.org}/installations", key="installations"):
            if app["repository_selection"] == "all":
                power = sorted(k for k, v in (app.get("permissions") or {}).items()
                               if v == "write" and k in ("contents", "workflows", "administration"))
                self.notes.append(f"The app {app['app_slug']} reaches every repository, including "
                                  "new bundles" + (f", and can write {', '.join(power)}" if power
                                                   else "") + ".")

    def _url(self, repo):
        return f"https://github.com/{self.org}/{repo}.git"


# Apply

class Runner:
    def __init__(self, gh, plan):
        self.gh, self.plan, self.org = gh, plan, plan.org
        self.today = datetime.date.today().isoformat()

    def run(self):
        for _, what, args in self.plan.ops:
            getattr(self, what)(**args)

    def base(self):
        self.gh.call("PATCH", f"orgs/{self.org}", {"default_repository_permission": "none"})

    def repo(self, name, description):
        self.gh.call("POST", f"orgs/{self.org}/repos", {
            "name": name, "private": True, "auto_init": False, "description": description, **SETTINGS})

    def settings(self, repo, settings):
        self.gh.call("PATCH", f"repos/{self.org}/{repo}", settings)

    def state(self, bundles):
        self.push("brain-admin", {STATE: json.dumps({"bundles": bundles}, indent=2) + "\n"},
                  "setup: list the bundles")

    def record(self, text):
        self.push("brain-admin", {MANIFEST: text}, "setup: apply the manifest\n\n" + self.plan.text())

    def scaffold(self, repo, files):
        self.push(repo, files, "Set up bundle")

    def commit(self, repo, files):
        self.push(repo, files, "setup: update bundle files")

    def pull(self, repo, files, branch):
        branch += datetime.datetime.now(datetime.timezone.utc).strftime("-%Y%m%d%H%M%S")
        self.push(repo, files, "setup: update bundle files", branch)
        self.gh.call("POST", f"repos/{self.org}/{repo}/pulls", {
            "title": "setup: update bundle files", "head": branch, "base": "main",
            "body": "Made by /setup. Files: " + ", ".join(sorted(files))})

    def push(self, repo, files, message, branch="main"):
        me = self.plan.me
        who = ["-c", f"user.name={me.get('name') or me['login']}",
               "-c", f"user.email={me['id']}+{me['login']}@users.noreply.github.com"]
        for attempt in range(3):
            with tempfile.TemporaryDirectory() as tmp:
                self.gh.git("clone", "--quiet", self.plan._url(repo), tmp)
                if self.gh.git("rev-parse", "--verify", "--quiet", "HEAD", cwd=tmp,
                               check=False).returncode:
                    self.gh.git("symbolic-ref", "HEAD", "refs/heads/main", cwd=tmp)
                for name, text in files.items():
                    target = Path(tmp) / name
                    for part in [target, *target.parents]:
                        if part == Path(tmp):
                            break
                        if part.is_symlink():
                            part.unlink()
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(text.replace(DATE, self.today).encode("utf-8"))
                self.gh.git("add", "--force", "--", *files, cwd=tmp)
                if not self.gh.git("status", "--porcelain", cwd=tmp).stdout.strip():
                    return
                self.gh.git(*who, "commit", "--quiet", "-m", message, cwd=tmp)
                done = self.gh.git("push", "--quiet", "origin", f"HEAD:refs/heads/{branch}",
                                   cwd=tmp, check=False)
            if done.returncode == 0:
                return
            # The index workflow may have pushed first. Start again from the newest main.
            if not re.search(r"non-fast-forward|fetch first|cannot lock ref", done.stderr):
                break
        raise Stop(f"couldn't push to {repo}: {scrub(done.stderr.strip()[:300])}")

    def rules_off(self, repo, id):
        self.gh.call("PUT", f"repos/{self.org}/{repo}/rulesets/{id}", {"enforcement": "disabled"})

    def rules_on(self, repo, name, id):
        where = f"repos/{self.org}/{repo}/rulesets"
        self.gh.call(*(("PUT", f"{where}/{id}") if id else ("POST", where)), RULESETS[name])

    def drop_person(self, repo, who):
        self.gh.call("DELETE", f"repos/{self.org}/{repo}/collaborators/{who}")

    def drop_invite(self, repo, id):
        self.gh.call("DELETE", f"repos/{self.org}/{repo}/invitations/{id}")

    def drop_team(self, repo, team):
        self.gh.call("DELETE", f"orgs/{self.org}/teams/{team}/repos/{self.org}/{repo}")

    def leave(self, team, who):
        self.gh.call("DELETE", f"orgs/{self.org}/teams/{team}/memberships/{who}")

    def team(self, name, keep_me):
        self.gh.call("POST", f"orgs/{self.org}/teams", {"name": name, "privacy": "secret"})
        if not keep_me:          # GitHub adds whoever creates a team
            self.leave(name, self.plan.me["login"])

    def team_privacy(self, team):
        self.gh.call("PATCH", f"orgs/{self.org}/teams/{team}", {"privacy": "secret"})

    def team_repo(self, team, repo, permission):
        self.gh.call("PUT", f"orgs/{self.org}/teams/{team}/repos/{self.org}/{repo}",
                     {"permission": permission})

    def join(self, team, who):
        self.gh.call("PUT", f"orgs/{self.org}/teams/{team}/memberships/{who}", {"role": "member"})

    def archive(self, repo):
        self.gh.call("PATCH", f"repos/{self.org}/{repo}", {"archived": True})


def main(argv=None):
    parser = argparse.ArgumentParser(description="Plan and apply a Brain on GitHub.")
    parser.add_argument("command", choices=["plan", "apply"])
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--plan-hash")
    parser.add_argument("--archive", action="append", default=[], metavar="SLUG")
    parser.add_argument("--set-base-permission", choices=["none"])
    args = parser.parse_args(argv)
    if args.command == "apply" and not args.plan_hash:
        print("apply needs --plan-hash, from the plan the admin approved.", file=sys.stderr)
        return 2
    folder = Path(args.manifest).resolve().parent
    if not Path(args.manifest).is_file():
        print(f"There is no file called {args.manifest}.", file=sys.stderr)
        return 2
    if not shutil.which("git"):
        print("git isn't installed.", file=sys.stderr)
        return 2
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    gh = GitHub(folder / f"setup-log-{stamp}.jsonl")
    plan = Planner(gh, args.manifest, args.archive).build()

    if args.command == "plan" and args.json:
        print(json.dumps({"ok": not plan.stops, "org": plan.org, "plan": plan.plan_name,
                          "stops": plan.stops, "lines": plan.lines, "notes": plan.notes,
                          "hash": plan.hash}, indent=2, ensure_ascii=False))
        return 2 if plan.stops else 0
    if plan.stops:
        print("Stopped. Nothing was changed.\n")
        for problem in plan.stops:
            print(f"- {problem}")
        return 2
    if args.command == "plan":
        print(f"Plan for {plan.org} (GitHub {plan.plan_name} plan)\n\n{plan.text()}\n")
        for note in plan.notes:
            print(f"Note: {note}")
        print(f"\nPlan hash: {plan.hash}")
        return 0

    if args.plan_hash != plan.hash:
        print("The plan has changed since it was approved. Nothing was changed. Run plan again.")
        return 2
    if any(what == "base" for _, what, _ in plan.ops) and args.set_base_permission != "none":
        print("This plan changes the base permission for the whole organization. Nothing was "
              "changed. If the admin agrees, add: --set-base-permission none")
        return 2
    try:
        Runner(gh, plan).run()
    except Stop as problem:
        print(f"Stopped part-way: {problem}\nRun plan again. It picks up where this stopped.")
        return 2
    print("Done.\n")
    for link in plan.links:
        print(link)
    print("\nCheck in GitHub that the Claude connector app covers each of these repositories. "
          "New ones may have to be added by hand. Don't add brain-admin: only you need it.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
