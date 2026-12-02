"""Check pages and raw/ in a bundle (SPEC 6.7).

brain_check.py [--base SHA | --range A..B | --all] [--raw-only] [--json]

Exit code: 0 no errors, 1 errors found, 2 the check could not run.
"""

import argparse
import datetime
import json
import os
import posixpath
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote

import yaml

RULE_FRONTMATTER = "frontmatter"
RULE_TYPE = "type"
RULE_TITLE = "title"
RULE_DESCRIPTION = "description"
RULE_SOURCES = "sources"
RULE_ORIGIN = "origin"
RULE_GENERATED = "generated"
RULE_ALIASES = "aliases"
RULE_LINKS = "links"
RULE_FILENAME = "filename"
RULE_RAW = "raw-immutable"
RULE_SIZE = "raw-size"
RULE_GENERATED_FILE = "generated-file"

GENERATED_FILES = ("memory/index.md", "memory/log.md")
BOT_NAME = "github-actions[bot]"
BOT_EMAIL = "41898282+github-actions[bot]@users.noreply.github.com"
MAX_RAW_BYTES = 25 * 1024 * 1024
MAX_DESCRIPTION = 200
EMPTY_TREE = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"


class BrainError(Exception):
    """The script can't do its job. The message is for people."""


# Git

def git(root, *args):
    done = subprocess.run(["git", *args], cwd=root, capture_output=True)
    if done.returncode:
        raise BrainError(f"git {args[0]} failed: {done.stderr.decode(errors='replace').strip()}")
    return os.fsdecode(done.stdout)


def diff(root, old, new):
    """[(status, path)] between two commits. A rename is a delete plus an add."""
    parts = git(root, "diff-tree", "-r", "-z", "--no-renames", "--name-status",
                old, new, "--").split("\0")
    return list(zip(parts[0::2], parts[1::2]))


def commits(root, revs):
    """Commits on the main line, newest first. A merge counts as one change."""
    fields = ["hash", "parents", "time", "name", "email", "subject"]
    out = git(root, "log", "-z", "--first-parent",
              "--format=%H%x00%P%x00%ct%x00%an%x00%ae%x00%s", revs, "--").split("\0")
    result = []
    for start in range(0, len(out) - len(fields) + 1, len(fields)):
        commit = dict(zip(fields, out[start:start + len(fields)]))
        parent = (commit["parents"].split() or [EMPTY_TREE])[0]
        commit["changes"] = diff(root, parent, commit["hash"])
        result.append(commit)
    return result


def is_bot(commit):
    return commit["email"] == BOT_EMAIL


# Pages

def list_files(root):
    """Every file's path from the root, with forward slashes. Case-sensitive."""
    found = set()
    for folder, dirs, names in os.walk(root):
        # A linked folder is listed as a file, never entered.
        links = [d for d in dirs if os.path.islink(os.path.join(folder, d))]
        dirs[:] = [d for d in dirs if d != ".git" and d not in links]
        for name in names + links:
            found.add(Path(folder, name).relative_to(root).as_posix())
    return found


def is_page(path):
    return path.startswith("memory/") and path.endswith(".md") and path not in GENERATED_FILES


def read_page(root, path):
    """(frontmatter, body). Raises ValueError with a message for people."""
    target = Path(root, path)
    if target.is_symlink():
        raise ValueError("is a link to another file, not a page")
    try:
        text = target.read_text(encoding="utf-8-sig").replace("\r\n", "\n")
    except UnicodeDecodeError:
        raise ValueError("is not plain text") from None
    except OSError:
        raise ValueError("can't be read") from None
    match = re.match(r"---[ \t]*\n(.*?)^---[ \t]*(?:\n|\Z)", text, re.DOTALL | re.MULTILINE)
    if not match:
        raise ValueError("must open with frontmatter between two --- lines")
    try:
        meta = yaml.safe_load(match.group(1))
    except (yaml.YAMLError, ValueError, TypeError, RecursionError):
        raise ValueError("has frontmatter that isn't valid YAML") from None
    if not isinstance(meta, dict):
        raise ValueError("has frontmatter that isn't a list of fields")
    return meta, text[match.end():]


def is_text(value):
    return isinstance(value, str) and bool(value.strip())


def is_date(value):
    if isinstance(value, datetime.datetime):
        return False
    if isinstance(value, datetime.date):
        return True
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        return False
    try:
        datetime.date.fromisoformat(value)
    except ValueError:
        return False
    return True


def source_problem(source, files):
    if not isinstance(source, str):
        return "every source must be text"
    if source.startswith("session:"):
        return None if is_date(source[8:]) else f"{source}: use session:YYYY-MM-DD"
    if source in GENERATED_FILES:
        return f"{source} is generated, so it can't be a source"
    if not source.startswith(("raw/", "memory/")) or posixpath.normpath(source) != source:
        return f"{source}: must be a path under raw/ or memory/, or session:YYYY-MM-DD"
    return None if source in files else f"{source} does not exist"


def check_frontmatter(meta, files):
    if not is_text(meta.get("type")):
        yield RULE_TYPE, "type is missing"
    if not is_text(meta.get("title")):
        yield RULE_TITLE, "title is missing or isn't text"
    description = meta.get("description")
    if not is_text(description):
        yield RULE_DESCRIPTION, "description is missing or isn't text"
    elif len(description) > MAX_DESCRIPTION:
        yield RULE_DESCRIPTION, f"description is longer than {MAX_DESCRIPTION} characters"
    sources = meta.get("sources")
    if not isinstance(sources, list) or not sources:
        sources = []
        yield RULE_SOURCES, "sources must list at least one source"
    for source in sources:
        problem = source_problem(source, files)
        if problem:
            yield RULE_SOURCES, problem
    origin = meta.get("origin")
    if origin not in ("sync", "save", "query"):
        yield RULE_ORIGIN, "origin must be sync, save or query"
    elif origin == "query" and not all(str(s).startswith("memory/") for s in sources):
        yield RULE_ORIGIN, "a filed answer (origin: query) may only use memory/ pages as sources"
    made = meta.get("generated")
    made = made if isinstance(made, dict) else {}
    if made.get("by") not in ("/sync", "/save", "/health-check"):
        yield RULE_GENERATED, "generated.by must be /sync, /save or /health-check"
    if not is_date(made.get("at")):
        yield RULE_GENERATED, "generated.at must be a date, YYYY-MM-DD"
    aliases = meta.get("aliases", [])
    if not isinstance(aliases, list) or not all(is_text(a) for a in aliases):
        yield RULE_ALIASES, "aliases must be a list of text"


DEST = r"(<[^<>\n]*>|(?:[^\s()<>]|\([^\s()]*\))+)"
INLINE_LINK = re.compile(r"\]\(\s*" + DEST + r"(?:\s+(?:\"[^\"]*\"|'[^']*'|\([^()]*\)))?\s*\)")
LINK_DEFINITION = re.compile(r"^ {0,3}\[[^\]\n]+\]:[ \t]*" + DEST, re.MULTILINE)
WIKI_LINK = re.compile(r"\[\[[^\[\]\n]+\]\]")


def without_code(body):
    lines, fence = [], None
    for line in body.split("\n"):
        mark = re.match(r" {0,3}(`{3,}|~{3,})", line)
        if fence:
            if mark and mark.group(1).startswith(fence) and not line.strip().strip(fence[0]):
                fence = None
            continue
        if mark:
            fence = mark.group(1)
            continue
        lines.append(line)
    return re.sub(r"(?<!`)(`+)(?!`)[^\n]*?(?<!`)\1(?!`)", "", "\n".join(lines))


def check_links(path, body, files):
    text = without_code(body)
    for match in WIKI_LINK.finditer(text):
        yield RULE_LINKS, f"{match.group(0)}: use a relative markdown link"
    for match in [*INLINE_LINK.finditer(text), *LINK_DEFINITION.finditer(text)]:
        dest = match.group(1)
        dest = dest[1:-1] if dest.startswith("<") else dest
        target = unquote(re.split(r"[#?]", dest)[0])
        if not target or re.match(r"[A-Za-z][A-Za-z0-9+.-]*:", dest) or dest.startswith("//"):
            continue
        if target.startswith("/"):
            yield RULE_LINKS, f"{dest}: links must be relative"
            continue
        full = posixpath.normpath(posixpath.join(posixpath.dirname(path), target))
        if full == ".." or full.startswith("../"):
            yield RULE_LINKS, f"{dest}: points outside this bundle"
        elif full != "." and full not in files and not any(
                f.startswith(full + "/") for f in files):
            yield RULE_LINKS, f"{dest}: no such file"


def check_page(root, path, files):
    """Yields (rule, message)."""
    name = r"[a-z0-9]+(?:-[a-z0-9]+)*"
    if not re.fullmatch(rf"memory/(?:{name}/)*{name}\.md", path):
        yield RULE_FILENAME, "file and folder names should be lowercase with hyphens"
    try:
        meta, body = read_page(root, path)
    except ValueError as problem:
        yield RULE_FRONTMATTER, str(problem)
        return
    yield from check_frontmatter(meta, files)
    yield from check_links(path, body, files)


# The whole check

def finding(severity, path, rule, message):
    return {"severity": severity, "file": path, "rule": rule, "message": message}


def raw_edits(changes):
    """Changes to sources that were already there: [(status, path)]."""
    return [(s, p) for s, p in changes if p.startswith("raw/") and s != "A"]


def run_checks(root, base=None, revs=None, raw_only=False):
    root = Path(root)
    files = list_files(root)
    found = []

    if base or revs:
        if base:
            # From where the change left main, so main moving on isn't blamed on it.
            start = git(root, "merge-base", "--end-of-options", base, "HEAD").strip()
            changes = diff(root, start, "HEAD")
            steps = [(changes, False)]
        else:
            old, _, new = revs.partition("..")
            if not old or not new or set(old) == {"0"}:
                raise BrainError("--range needs two commits, A..B")
            git(root, "rev-parse", "--verify", "--end-of-options", old + "^{commit}")
            changes = diff(root, old, new)
            # Commit by commit, so an edit that is reverted later still shows.
            steps = [(c["changes"], is_bot(c)) for c in commits(root, revs)]
        touched = {p for s, p in changes if s != "D"}
        for step, by_bot in steps:
            for status, path in raw_edits(step):
                done = "deleted or renamed" if status == "D" else "changed"
                found.append(finding("error", path, RULE_RAW,
                                     f"an existing source was {done}; sources never change"))
            for _, path in step:
                if path in GENERATED_FILES and not raw_only and not by_bot:
                    found.append(finding("error", path, RULE_GENERATED_FILE,
                                         "this file is generated; don't edit it"))
    else:
        touched = files

    for path in sorted(files & touched):
        target = root / path
        if path.startswith("raw/") and not target.is_symlink() \
                and target.stat().st_size > MAX_RAW_BYTES:
            found.append(finding("error", path, RULE_SIZE,
                                 "over 25 MB; keep a short stub with a link instead"))

    if not raw_only:
        for path in sorted(filter(is_page, files)):
            for rule, message in check_page(root, path, files):
                severe = path in touched and rule != RULE_FILENAME
                found.append(finding("error" if severe else "warn", path, rule, message))

    unique = {tuple(f.values()): f for f in found}
    return list(unique.values())


def one_line(text):
    """Safe to print in a CI log: no line breaks, so no forged workflow commands."""
    text = text.encode("utf-8", "replace").decode("utf-8")
    return "".join(c if c.isprintable() else "?" for c in text)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Check a bundle's pages and sources.")
    scope = parser.add_mutually_exclusive_group()
    scope.add_argument("--base", metavar="SHA", help="check what HEAD changes since SHA")
    scope.add_argument("--range", metavar="A..B", help="check each commit in a range")
    scope.add_argument("--all", action="store_true", help="check everything (the default)")
    parser.add_argument("--raw-only", action="store_true", help="check raw/ only")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    try:
        found = run_checks(Path.cwd(), args.base, args.range, args.raw_only)
    except BrainError as problem:
        print(f"brain_check could not run: {one_line(str(problem))}", file=sys.stderr)
        return 2
    failed = any(f["severity"] == "error" for f in found)
    if args.json:
        print(json.dumps({"ok": not failed, "findings": found}, indent=2))
    else:
        for f in found:
            print(one_line(f"{f['severity']}: {f['file']}: {f['message']} ({f['rule']})"))
        if not found:
            print("No problems found.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
