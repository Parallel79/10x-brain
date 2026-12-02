"""Shared test helpers. No network: every repo is a temporary local one."""

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
SAMPLE = ROOT / "tests" / "fixtures" / "sample-bundle"
TEMPLATE = ROOT / "templates" / "bundle"
BOT = ("github-actions[bot]", "41898282+github-actions[bot]@users.noreply.github.com")

VALUES = {
    "slug": "test",
    "title": 'Test: a "bundle"',
    "description": "A fictional bundle for tests.",
    "owner": "danalee",
    "code_owners": "@danalee",
    "review": "none",
    "review_every": "6 months",
    "date": "2026-12-01",
}


def page(title="Page", description="A page.", sources=("session:2026-12-03",),
         origin="save", body="Text."):
    return (
        "---\ntype: reference\n"
        f"title: {json.dumps(title)}\ndescription: {json.dumps(description)}\n"
        f"sources: {json.dumps(list(sources))}\norigin: {origin}\n"
        'generated: { by: "/save", at: "2026-12-03" }\n---\n\n' + body + "\n"
    )


def render(text, values):
    """Fill {{name}} as plain text and {{name_yaml}} as a quoted YAML string."""
    def fill(match):
        key = match.group(1)
        if key.endswith("_yaml"):
            return json.dumps(values[key[:-5]], ensure_ascii=False)
        return values[key]
    return re.sub(r"\{\{(\w+)\}\}", fill, text)


def scaffold(target, values=VALUES):
    shutil.copytree(TEMPLATE, target, dirs_exist_ok=True,
                    ignore=shutil.ignore_patterns("__pycache__"))
    for path in list(Path(target).rglob("*.tmpl")):
        path.with_suffix("").write_text(
            render(path.read_text(encoding="utf-8"), values), encoding="utf-8")
        path.unlink()


class Repo:
    def __init__(self, path, clone_of=None):
        self.path = Path(path)
        if clone_of:
            subprocess.run(["git", "clone", "-q", str(clone_of), str(path)], check=True)
        else:
            self.path.mkdir(parents=True, exist_ok=True)
            self.git("init", "-q", "-b", "main")

    def git(self, *args, who=("Dana Lee", "dana@example.co"), when=None):
        env = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_SYSTEM=os.devnull)
        for role in ("AUTHOR", "COMMITTER"):
            env[f"GIT_{role}_NAME"], env[f"GIT_{role}_EMAIL"] = who
            if when:
                env[f"GIT_{role}_DATE"] = when
        done = subprocess.run(["git", *args], cwd=self.path, env=env,
                              capture_output=True, text=True)
        assert done.returncode == 0, done.stderr
        return done.stdout.strip()

    def write(self, name, text="text\n"):
        target = self.path / name
        target.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(text, bytes):
            target.write_bytes(text)
        else:
            target.write_text(text, encoding="utf-8")

    def read(self, name):
        return (self.path / name).read_text(encoding="utf-8")

    def commit(self, message, files=None, delete=(), **kw):
        for name, text in (files or {}).items():
            self.write(name, text)
        for name in delete:
            (self.path / name).unlink()
        self.git("add", "-A")
        self.git("commit", "-q", "--allow-empty", "-m", message, **kw)
        return self.git("rev-parse", "HEAD")


def run(script, *args, cwd, env=None):
    return subprocess.run([sys.executable, str(SCRIPTS / script), *args], cwd=cwd,
                          env=env, capture_output=True, text=True)


# What a /health-check fix may change (SPEC 7.6), used by the unit and live tests.

LINK_TARGET = re.compile(r"\]\([^)\s]*\)")


def split_frontmatter(text):
    """(frontmatter block or None, body). The block keeps its --- lines."""
    if text.startswith("---\n"):
        end = text.find("\n---\n", 4)
        if end != -1:
            return text[:end + 5], text[end + 5:]
    return None, text


def mechanical_problems(before, after, earlier_frontmatter=()):
    """Why `after` isn't a mechanical fix of `before`: [] when it is.

    The body may change only inside link targets, `](...)`. Frontmatter may change only to
    one an earlier version of the page had, given as `earlier_frontmatter`.
    """
    problems = []
    old_meta, old_body = split_frontmatter(before)
    new_meta, new_body = split_frontmatter(after)
    if new_meta != old_meta and new_meta not in earlier_frontmatter:
        problems.append("frontmatter changed to one no earlier version had")
    masked = [LINK_TARGET.sub("](…)", b).lstrip("\n") for b in (old_body, new_body)]
    if masked[0] != masked[1]:
        problems.append("text changed outside link targets")
    return problems
