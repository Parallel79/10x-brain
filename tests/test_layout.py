"""The plugin repo has the shape SPEC 3 describes."""

import json
import re
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent
VENDORED = ROOT / "templates" / "bundle" / ".github" / "brain"

SKILLS = [
    "brain-conventions",
    "health-check",
    "intake",
    "query",
    "save",
    "setup",
    "sync",
]

FILES = [
    ".claude-plugin/plugin.json",
    ".claude-plugin/marketplace.json",
    "scripts/brain_manifest.py",
    "scripts/brain_setup.py",
    "scripts/brain_check.py",
    "scripts/brain_index.py",
    "templates/brain-manifest.example.md",
    "templates/bundle/CLAUDE.md.tmpl",
    "templates/bundle/memory.md.tmpl",
    "templates/bundle/raw/.gitkeep",
    "templates/bundle/memory/index.md",
    "templates/bundle/memory/log.md",
    "templates/bundle/.github/CODEOWNERS.tmpl",
    "templates/bundle/.github/workflows/brain.yml",
    "templates/bundle/.github/brain/brain_check.py",
    "templates/bundle/.github/brain/brain_index.py",
    "templates/bundle/.github/brain/VERSION",
    "templates/bundle/.github/brain/requirements.txt",
    "tests/fake_gh.py",
    "LICENSE",
    "README.md",
    "CLAUDE.md",
]


def load_json(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def read_skill(name):
    text = (ROOT / "skills" / name / "SKILL.md").read_text(encoding="utf-8")
    match = re.match(r"\A---\n(.*?)\n---\n(.*)\Z", text, re.DOTALL)
    assert match, f"{name}: SKILL.md must open with frontmatter"
    return yaml.safe_load(match.group(1)), match.group(2)


@pytest.mark.parametrize("path", FILES)
def test_file_exists(path):
    assert (ROOT / path).is_file()


def test_exactly_the_seven_skills():
    found = sorted(p.parent.name for p in (ROOT / "skills").glob("*/SKILL.md"))
    assert found == SKILLS


@pytest.mark.parametrize("name", SKILLS)
def test_skill_frontmatter_and_length(name):
    meta, body = read_skill(name)
    assert meta["name"] == name
    assert meta["description"].strip()
    assert len(body.split()) < 3000


@pytest.mark.parametrize("name", ["brain_check.py", "brain_index.py"])
def test_vendored_script_is_byte_identical(name):
    assert (VENDORED / name).read_bytes() == (ROOT / "scripts" / name).read_bytes()


def test_versions_move_together():
    version = load_json(".claude-plugin/plugin.json")["version"]
    assert re.fullmatch(r"\d+\.\d+\.\d+", version)
    assert (VENDORED / "VERSION").read_text(encoding="utf-8").strip() == version
    pyproject = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    assert f'\nversion = "{version}"\n' in pyproject


def test_marketplace_lists_only_this_plugin():
    plugin = load_json(".claude-plugin/plugin.json")
    market = load_json(".claude-plugin/marketplace.json")
    assert plugin["name"] == "10x-brain"
    assert [(p["name"], p["source"]) for p in market["plugins"]] == [("10x-brain", "./")]
