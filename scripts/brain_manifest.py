"""Parse and validate brain-manifest.md (SPEC 4).

brain_manifest.py validate brain-manifest.md

Prints JSON. Exit code 0 only when there are no errors. Never calls GitHub.
"""

import argparse
import copy
import json
import re
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    sys.exit("PyYAML is missing. Install it with: python3 -m pip install pyyaml")

EVERYONE = "everyone"
SLUG = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*\Z")
HANDLE = re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9_]|-(?=[A-Za-z0-9])){0,38}\Z")
CADENCE = re.compile(r"[1-9][0-9]{0,2} (month|week)s?\Z")
TOP = {"version", "company", "github_org", "admin", "people", "bundles"}
BUNDLE = {"slug", "title", "description", "owner", "readers", "contributors",
          "review_every", "review"}
LIMITS = {"title": 100, "description": 200}


class ManifestError(Exception):
    pass


class Loader(yaml.SafeLoader):
    """Safe YAML that refuses a key written twice."""


def _mapping(loader, node, deep=False):
    keys = [loader.construct_object(key, deep=True) for key, _ in node.value]
    for key in keys:
        if isinstance(key, (list, dict)) or keys.count(key) > 1:
            raise ManifestError(f"'{key}' is written twice, or can't be a field name.")
    return yaml.SafeLoader.construct_mapping(loader, node, deep=True)


Loader.add_constructor("tag:yaml.org,2002:map", _mapping)


def parse(text):
    blocks = re.findall(r"^```ya?ml[ \t]*\n(.*?)^```[ \t]*$", text.replace("\r\n", "\n"),
                        re.DOTALL | re.MULTILINE)
    if len(blocks) != 1:
        raise ManifestError(f"The manifest needs exactly one yaml block; found {len(blocks)}.")
    try:
        data = yaml.load(blocks[0], Loader)
    except yaml.YAMLError as problem:
        raise ManifestError(f"The yaml block can't be read: {problem}")
    if not isinstance(data, dict):
        raise ManifestError("The yaml block must hold named fields.")
    return data


def everyone(manifest):
    return sorted({p["github"] for p in [manifest["admin"], *manifest["people"]]
                   if p.get("github")})


def members(manifest, bundle, field):
    """The people a bundle's readers or contributors list stands for."""
    found = set()
    for name in bundle[field]:
        if name == EVERYONE:
            found.update(everyone(manifest))
        else:
            found.update(manifest.get("groups", {}).get(name, [name]))
    return sorted(found)


def code_owners(bundle):
    return [bundle["owner"]] + ([bundle["deputy"]] if bundle.get("deputy") else [])


def _text(value, limit=100):
    return (isinstance(value, str) and value.strip() == value and 0 < len(value) <= limit
            and value.isprintable())


def _fields(data, required, optional, where, errors):
    if not isinstance(data, dict):
        errors.append(f"{where}: must hold named fields.")
        return False
    for name in sorted(required - set(data)):
        errors.append(f"{where}: {name} is missing.")
    for name in data:
        if name not in required | optional:
            errors.append(f"{where}: unknown field '{name}'.")
    return True


def validate(data):
    errors, warnings, changes = [], [], []

    def result():
        return {"ok": not errors, "errors": errors, "warnings": warnings, "changes": changes,
                "normalised_manifest": data if not errors else None}

    if not _fields(data, TOP, {"groups"}, "manifest", errors):
        return result()
    data = copy.deepcopy(data)
    data["groups"] = {} if data.get("groups") is None else data["groups"]
    version = data.get("version")
    if type(version) is not int or version != 1:
        errors.append("manifest: version must be 1.")
    if not _text(data.get("company")):
        errors.append("manifest: company must be one line of text.")
    org = data.get("github_org")
    if not (isinstance(org, str) and HANDLE.match(org)):
        errors.append("manifest: github_org must be the organization's name on GitHub.")

    # People. `known` maps a lower-case handle to its spelling.
    known = {}
    people = data.get("people")
    if not isinstance(people, list):
        errors.append("manifest: people must be a list.")
        people = []
    for index, person in enumerate([data.get("admin"), *people]):
        where = "admin" if index == 0 else f"person {index}"
        optional = set() if index == 0 else {"email"}
        if not _fields(person, {"name", "github"} if index == 0 else {"name"},
                       optional | {"github"}, where, errors):
            continue
        if not _text(person.get("name")):
            errors.append(f"{where}: name must be one line of text.")
        email = person.get("email")
        if email is not None and not _text(email, 254):
            errors.append(f"{where}: email must be text.")
        handle = person.get("github")
        if handle is None and index:
            warnings.append(f"{person.get('name')} has no GitHub handle and gets no access "
                            "until one is added.")
        elif not (isinstance(handle, str) and HANDLE.match(handle)):
            errors.append(f"{where}: '{handle}' isn't a GitHub handle.")
        elif handle.lower() in known:
            if handle.lower() != str(known_admin(data)).lower() or index == 0 \
                    or sum(_same(p, handle) for p in people) > 1:
                errors.append(f"{where}: {handle} is listed more than once.")
            person["github"] = known[handle.lower()]
        else:
            known[handle.lower()] = handle

    # Groups.
    groups = data["groups"]
    if not isinstance(groups, dict):
        errors.append("manifest: groups must be named lists of people.")
        groups = {}
    seen = set()
    for name, listed in groups.items():
        if not _text(name):
            errors.append(f"group '{name}': the name must be text.")
            continue
        if name.lower() == EVERYONE:
            errors.append("group 'everyone': this name is built in.")
        if name.lower() in known or name.lower() in seen:
            errors.append(f"group '{name}': this name is already used.")
        seen.add(name.lower())
        if not isinstance(listed, list):
            errors.append(f"group '{name}': must be a list of GitHub handles.")
            continue
        groups[name] = _people(listed, known, {}, f"group '{name}'", errors)

    # Bundles.
    bundles = data.get("bundles")
    if not isinstance(bundles, list) or not bundles:
        errors.append("manifest: bundles must list at least one bundle.")
        bundles = []
    slugs = set()
    for number, bundle in enumerate(bundles, 1):
        slug = bundle.get("slug") if isinstance(bundle, dict) else None
        where = f"bundle {slug if _text(slug) else number}"
        if not _fields(bundle, BUNDLE, {"deputy"}, where, errors):
            continue
        if not (isinstance(slug, str) and SLUG.match(slug) and len(slug) <= 60):
            errors.append(f"{where}: '{slug}' isn't a valid slug. Use lowercase words "
                          "joined by hyphens.")
        elif slug == "admin":
            errors.append("bundle admin: the slug 'admin' is reserved.")
        elif slug in slugs:
            errors.append(f"{where}: the slug is used by more than one bundle.")
        slugs.add(slug if isinstance(slug, str) else None)
        for field, limit in LIMITS.items():
            if not _text(bundle.get(field), limit):
                errors.append(f"{where}: {field} must be one line of at most {limit} characters.")
        cadence = bundle.get("review_every")
        if not (isinstance(cadence, str) and CADENCE.match(cadence)):
            errors.append(f"{where}: review_every '{cadence}' must look like '6 months' "
                          "or '2 weeks'.")
        if bundle.get("review") not in ("none", "required"):
            errors.append(f"{where}: review '{bundle.get('review')}' must be none or required.")
        for field in ("owner", "deputy"):
            name = bundle.get(field)
            if field == "deputy" and name is None:
                bundle.pop("deputy", None)
            elif not isinstance(name, str) or name.lower() not in known:
                errors.append(f"{where}: {field} '{name}' isn't one of the people.")
            else:
                bundle[field] = known[name.lower()]
        if bundle.get("review") == "required" and "deputy" not in bundle:
            errors.append(f"{where}: review is required, so it needs a deputy. GitHub doesn't "
                          "let the owner approve their own changes.")
        if "deputy" in bundle and bundle["deputy"] == bundle.get("owner"):
            errors.append(f"{where}: the deputy must be someone other than the owner.")
        for field in ("readers", "contributors"):
            listed = bundle.get(field)
            if not isinstance(listed, list) or (field == "readers" and not listed):
                errors.append(f"{where}: {field} must be a list"
                              + (" with at least one entry." if field == "readers" else "."))
                continue
            bundle[field] = _people(listed, known, groups, f"{where}: {field}", errors,
                                    allow_everyone=field == "readers")

    if not errors:
        for bundle in bundles:
            for who in code_owners(bundle):
                _add(data, bundle, "contributors", who, changes)
            for who in members(data, bundle, "contributors"):
                _add(data, bundle, "readers", who, changes)
    return result()


def known_admin(data):
    admin = data.get("admin")
    return admin.get("github") if isinstance(admin, dict) else None


def _same(person, handle):
    return (isinstance(person, dict) and isinstance(person.get("github"), str)
            and person["github"].lower() == handle.lower())


def _people(listed, known, groups, where, errors, allow_everyone=False):
    names = []
    for name in listed:
        if isinstance(name, str) and name in groups:
            found = name
        elif isinstance(name, str) and name.lower() in known:
            found = known[name.lower()]
        elif name == EVERYONE and allow_everyone:
            found = name
        else:
            errors.append(f"{where}: '{name}' isn't one of the people or groups allowed here.")
            continue
        if found not in names:
            names.append(found)
    return names


def _add(data, bundle, field, who, changes):
    if who not in members(data, bundle, field):
        bundle[field].append(who)
        changes.append(f"{bundle['title']}: {who} was added to {field}.")


def load(path):
    try:
        data = parse(Path(path).read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, ManifestError) as problem:
        return {"ok": False, "errors": [str(problem)], "warnings": [], "changes": [],
                "normalised_manifest": None}
    return validate(data)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Check a brain manifest.")
    parser.add_argument("command", choices=["validate"])
    parser.add_argument("manifest")
    args = parser.parse_args(argv)
    result = load(args.manifest)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
