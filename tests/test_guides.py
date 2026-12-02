"""S8: the README and guides for admins and staff. No network."""

import json
import re

import pytest
from helpers import ROOT

GUIDES = ["README.md", "docs/BUILDING.md", "docs/guides/admin.md", "docs/guides/staff.md",
          "docs/guides/pilot-checklist.md"]
LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")


def text(name):
    return (ROOT / name).read_text(encoding="utf-8")


def anchor(heading):
    """GitHub's anchor for a heading."""
    heading = re.sub(r"[^\w\- ]", "", heading.strip().lower().replace("`", ""))
    return heading.replace(" ", "-")


def anchors(name):
    return {anchor(h) for h in re.findall(r"^#{1,6} (.+)$", text(name), re.MULTILINE)}


@pytest.mark.parametrize("name", GUIDES)
def test_every_link_in_the_guides_resolves(name):
    for target in LINK.findall(text(name)):
        if target.startswith(("http://", "https://", "mailto:")):
            continue
        path, _, frag = target.partition("#")
        dest = (ROOT / name).parent / path if path else ROOT / name
        assert dest.exists(), f"{name}: {target}"
        if frag:
            rel = dest.resolve().relative_to(ROOT.resolve()).as_posix()
            assert frag in anchors(rel), f"{name}: {target}"


def test_the_readme_installs_the_plugin_by_its_real_names():
    plugin = json.loads(text(".claude-plugin/plugin.json"))["name"]
    market = json.loads(text(".claude-plugin/marketplace.json"))["name"]
    repo = json.loads(text(".claude-plugin/plugin.json"))["repository"]
    readme = text("README.md")
    assert f"claude plugin marketplace add {repo.split('github.com/')[1]}" in readme
    assert f"claude plugin install {plugin}@{market}" in readme
    assert f"/{plugin}:intake" in readme
    assert "python3 -m pip install pyyaml" in readme and "3.10" in readme


def test_the_staff_guide_is_one_page():
    assert len(text("docs/guides/staff.md").split()) <= 700


@pytest.mark.parametrize("name", ["docs/guides/admin.md", "docs/guides/pilot-checklist.md"])
def test_the_guides_block_three_tools_and_keep_delete_file_on_ask(name):
    guide = text(name)
    for tool in ("delete_repository", "create_repository", "fork_repository"):
        assert tool in guide
    assert "Blocked" in guide and "Needs approval" in guide
    assert re.search(r"delete_file.{0,80}Needs approval", guide, re.DOTALL)


def test_the_guides_leave_brain_admin_off_the_connector_app():
    for name in ("docs/guides/admin.md", "docs/guides/pilot-checklist.md",
                 "skills/setup/SKILL.md"):
        assert re.search(r"(?i)(don't|not)\W.{0,20}brain-admin", text(name)), name
