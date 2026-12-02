"""Stand-in for the gh CLI in tests (SPEC 9).

A small GitHub kept in $FAKE_GH/state.json, with bare git repos beside it.
Records every call, and fails on any call it doesn't know.
"""

import base64
import json
import os
import re
import subprocess
import sys
from functools import lru_cache
from pathlib import Path
from urllib.parse import parse_qsl, urlsplit

HOME = Path(os.environ.get("FAKE_GH", "."))


class Reply(Exception):
    def __init__(self, status, body=None):
        self.status, self.body = status, body


def git(repo, *args):
    return subprocess.run(["git", "-C", str(HOME / "git" / f"{repo}.git"), *args],
                          capture_output=True)


def main_sha(repo):
    loose = HOME / "git" / f"{repo}.git" / "refs/heads/main"
    return loose.read_text().strip() if loose.exists() else ""


@lru_cache(maxsize=None)
def look(repo, sha, file):
    """(type, content) of one path. A commit never changes, so remember the answer."""
    done = subprocess.run(["git", "-C", str(HOME / "git" / f"{repo}.git"), "cat-file", "--batch"],
                          input=f"{sha}:{file}\n".encode(), capture_output=True).stdout
    head, _, data = done.partition(b"\n")
    kind = head.split()[1].decode() if len(head.split()) == 3 else "missing"
    return kind, data[:-1]


def need(table, key):
    if key not in table:
        raise Reply(404, {"message": "Not Found"})
    return table[key]


def repo_view(s, name):
    r = need(s["repos"], name)
    return {"name": name, "full_name": f"{s['org']['login']}/{name}", **r["settings"],
            **({"full_name": r["moved_to"]} if "moved_to" in r else {})}


def live_rulesets(s, name):
    r = need(s["repos"], name)
    if s["org"]["plan"]["name"] == "free":
        raise Reply(403, {"message": "Upgrade to GitHub Pro or make this repository public"})
    return r["rulesets"]


def route(s, method, path, q, body):
    org = s["org"]["login"]
    parts = path.strip("/").split("/")

    def at(m, pattern):
        if method != m:
            return None
        found = re.fullmatch(pattern.replace("{o}", org).replace("*", "([^/]+)"), path.strip("/"))
        return found.groups() if found else None

    if at("GET", "user") is not None:
        return 200, {"login": s["user"], "id": 1, "type": "User"}
    if g := at("GET", "users/*"):
        match = [u for u in s["users"] if u.lower() == g[0].lower()]
        if not match:
            raise Reply(404, {"message": "Not Found"})
        return 200, {"login": match[0], "type": "User"}
    if at("GET", "orgs/{o}") is not None:
        return 200, s["org"]
    if at("PATCH", "orgs/{o}") is not None:
        s["org"].update(body)
        return 200, s["org"]
    if at("GET", "orgs/{o}/installations") is not None:
        return 200, {"installations": s["installations"]}
    if at("GET", "orgs/{o}/members") is not None:
        return 200, [{"login": k} for k, v in s["members"].items()
                     if v["state"] == "active" and q.get("role") in (None, "all", v["role"])]
    if g := at("GET", "orgs/{o}/memberships/*"):
        return 200, need(s["members"], g[0])
    if at("GET", "orgs/{o}/repos") is not None:
        return 200, [repo_view(s, n) for n in s["repos"]]
    if at("POST", "orgs/{o}/repos") is not None:
        if body["name"] in s["repos"]:
            raise Reply(422, {"message": "name already exists"})
        base = {"private": False, "archived": False, "default_branch": "main",
                "allow_forking": False, "has_wiki": True, "description": None,
                "allow_squash_merge": True, "allow_merge_commit": True,
                "allow_rebase_merge": True, "delete_branch_on_merge": False,
                "squash_merge_commit_title": "COMMIT_OR_PR_TITLE",
                "squash_merge_commit_message": "COMMIT_MESSAGES"}
        base.update({k: v for k, v in body.items() if k not in ("name", "auto_init")})
        s["repos"][body["name"]] = {"settings": base, "teams": {}, "collaborators": {},
                                    "invitations": [], "rulesets": [], "pulls": []}
        subprocess.run(["git", "init", "-q", "--bare", "-b", "main",
                        str(HOME / "git" / f"{body['name']}.git")], check=True)
        return 201, repo_view(s, body["name"])

    if parts[:2] == ["repos", org] and len(parts) >= 3:
        name, rest = parts[2], "/".join(parts[3:])
        r = need(s["repos"], name)
        if rest == "" and method == "GET":
            return 200, repo_view(s, name)
        if rest == "" and method == "PATCH":
            r["settings"].update(body)
            return 200, repo_view(s, name)
        if rest == "commits" and method == "GET":
            if not main_sha(name):
                raise Reply(409, {"message": "Git Repository is empty."})
            return 200, [{"sha": "x"}]
        if rest.startswith("contents/") and method == "GET":
            file = rest[len("contents/"):]
            kind, data = look(name, main_sha(name), file)
            if kind == "tree":
                names = git(name, "ls-tree", "--name-only", f"main:{file}").stdout.decode().split()
                return 200, [{"name": n} for n in names]
            if kind != "blob":
                raise Reply(404, {"message": "Not Found"})
            return 200, {"type": "file", "encoding": "base64",
                         "content": base64.encodebytes(data).decode()}
        if rest == "teams" and method == "GET":
            return 200, [{"slug": t, "permission": p} for t, p in r["teams"].items()]
        if rest == "collaborators" and method == "GET" and q.get("affiliation") == "direct":
            return 200, [{"login": k, "role_name": v} for k, v in r["collaborators"].items()]
        if g := at("DELETE", "repos/{o}/*/collaborators/*"):
            r["collaborators"].pop(g[1], None)
            return 204, None
        if rest == "invitations" and method == "GET":
            return 200, r["invitations"]
        if g := at("DELETE", "repos/{o}/*/invitations/*"):
            r["invitations"] = [i for i in r["invitations"] if str(i["id"]) != g[1]]
            return 204, None
        if rest == "rulesets" and method == "GET":
            return 200, [{k: x[k] for k in ("id", "name", "target", "enforcement")}
                         for x in live_rulesets(s, name)]
        if rest == "rulesets" and method == "POST":
            rules = live_rulesets(s, name)
            rules.append({"id": len(rules) + 1, **body})
            return 201, rules[-1]
        if g := at("GET", "repos/{o}/*/rulesets/*"):
            view = json.loads(json.dumps(live_rulesets(s, name)[int(g[1]) - 1]))
            for actor in view["bypass_actors"]:      # GitHub adds to what it was given
                if actor["actor_type"] == "OrganizationAdmin":
                    actor["actor_id"] = None
            for rule in view["rules"]:
                if rule["type"] == "pull_request":
                    rule["parameters"]["required_reviewers"] = []
            return 200, {**view, "source": f"{org}/{name}", "node_id": "n"}
        if g := at("PUT", "repos/{o}/*/rulesets/*"):
            live_rulesets(s, name)[int(g[1]) - 1].update(body)
            return 200, {}
        if rest == "pulls" and method == "GET":
            return 200, [p for p in r["pulls"] if p["state"] == q.get("state", "open")]
        if rest == "pulls" and method == "POST":
            r["pulls"].append({"number": len(r["pulls"]) + 1, "state": "open",
                               "title": body["title"], "head": {"ref": body["head"]},
                               "html_url": f"https://github.com/{org}/{name}/pull/1"})
            return 201, r["pulls"][-1]

    if at("POST", "orgs/{o}/teams") is not None:
        if body["name"] in s["teams"]:
            raise Reply(422, {"message": "Name must be unique for this org"})
        s["teams"][body["name"]] = {"privacy": body["privacy"], "members": [s["user"]],
                                    "invited": [], "children": []}
        return 201, {"slug": body["name"]}
    if g := at("GET", "orgs/{o}/teams/*"):
        team = need(s["teams"], g[0])
        return 200, {"slug": g[0], "privacy": team["privacy"], "parent": team.get("parent")}
    if g := at("PATCH", "orgs/{o}/teams/*"):
        team = need(s["teams"], g[0])
        if body.get("privacy") == "secret" and (team["children"] or team.get("parent")):
            raise Reply(422, {"message": "Nested teams cannot be secret"})
        team.update(body)
        return 200, {}
    if g := at("GET", "orgs/{o}/teams/*/members"):
        return 200, [{"login": m} for m in need(s["teams"], g[0])["members"]]
    if g := at("GET", "orgs/{o}/teams/*/invitations"):
        return 200, [{"login": m} for m in need(s["teams"], g[0])["invited"]]
    if g := at("GET", "orgs/{o}/teams/*/teams"):
        return 200, [{"slug": c} for c in need(s["teams"], g[0])["children"]]
    if g := at("PUT", "orgs/{o}/teams/*/memberships/*"):
        team, who = need(s["teams"], g[0]), g[1]
        active = s["members"].get(who, {}).get("state") == "active"
        s["members"].setdefault(who, {"role": "member", "state": "pending"})
        spot = team["members" if active else "invited"]
        if who not in spot:
            spot.append(who)
        return 200, {"state": "active" if active else "pending"}
    if g := at("DELETE", "orgs/{o}/teams/*/memberships/*"):
        team = need(s["teams"], g[0])
        for spot in ("members", "invited"):
            team[spot] = [m for m in team[spot] if m != g[1]]
        return 204, None
    if g := at("PUT", "orgs/{o}/teams/*/repos/{o}/*"):
        need(s["teams"], g[0])
        need(s["repos"], g[1])["teams"][g[0]] = body["permission"]
        return 204, None
    if g := at("DELETE", "orgs/{o}/teams/*/repos/{o}/*"):
        need(s["repos"], g[1])["teams"].pop(g[0], None)
        return 204, None
    return None


def handle(argv, stdin=None):
    """(exit code, output) of one gh call."""
    state_file = HOME / "state.json"
    s = json.loads(state_file.read_text())
    if argv[:2] != ["api", "-i"]:
        s["unexpected"].append(argv)
        state_file.write_text(json.dumps(s))
        return 1, f"fake_gh: unexpected call {argv}"
    method, url, body, args = "GET", None, None, argv[2:]
    while args:
        arg = args.pop(0)
        if arg == "--method":
            method = args.pop(0)
        elif arg == "-H":
            args.pop(0)
        elif arg == "--input":
            assert args.pop(0) == "-"
            body = json.loads(stdin if stdin is not None else sys.stdin.read())
        else:
            url = arg
    parts = urlsplit(url)
    q = dict(parse_qsl(parts.query))
    if method != "GET":
        s["calls"].append([method, parts.path, body])
    try:
        if s.get("fail_on") and re.fullmatch(s["fail_on"], f"{method} {parts.path}"):
            raise Reply(500, {"message": "Server Error"})
        done = route(s, method, parts.path, q, body)
        if done is None:
            s["unexpected"].append([method, url])
            done = 418, {"message": f"fake_gh: unexpected call {method} {url}"}
    except Reply as reply:
        done = reply.status, reply.body
    status, data = done
    if isinstance(data, list) and "page" in q:
        size, page = int(q["per_page"]), int(q["page"])
        data = data[(page - 1) * size:page * size]
    state_file.write_text(json.dumps(s))
    out = (f"HTTP/2.0 {status} X\r\nX-Oauth-Scopes: {s['scopes']}\r\n\r\n"
          + ("" if data is None else json.dumps(data)))
    return (0 if status < 400 else 1), out


if __name__ == "__main__":
    code, text = handle(sys.argv[1:])
    print(text)
    sys.exit(code)
