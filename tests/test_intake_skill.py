"""/intake (SPEC 7.1): the skill keeps the review lock, and the example manifest is valid."""

import re

import brain_manifest as bm
import brain_setup
from helpers import ROOT

SKILL = (ROOT / "skills" / "intake" / "SKILL.md").read_text(encoding="utf-8")
EXAMPLE = ROOT / "templates" / "brain-manifest.example.md"
LOCKED = "Review isn't available yet."


def test_skill_follows_the_review_lock():
    # When step T sets REVIEW_READY, this fails until /intake is changed to offer review.
    if brain_setup.REVIEW_READY:
        assert LOCKED not in SKILL, "Review is unlocked: update /intake to offer it (SPEC 7.1)."
    else:
        assert LOCKED in SKILL
        assert "Never write `review: required`, and never write a `deputy`." in SKILL
        assert "don't suggest upgrading GitHub" in SKILL


def test_skill_says_what_is_not_enforced():
    for words in ("It doesn't enforce how a change is made",
                  "with nobody approving",
                  "erase its history and log lines",
                  "edit the original sources",
                  "change the automatic checks",
                  "Owners of your GitHub organization can read and change every bundle"):
        assert words in SKILL


def test_skill_never_calls_github_or_guesses_names():
    assert "**Never call GitHub.**" in SKILL
    assert "**Never guess or make up a GitHub username,**" in SKILL
    assert "Never save `brain-manifest.md` without the admin's yes" in SKILL


def test_skill_shape_example_has_one_yaml_block():
    # The shape the skill tells the model to write must itself parse as one block.
    shape = re.search(r"````markdown\n(.*?)````", SKILL, re.DOTALL).group(1)
    assert len(re.findall(r"^```ya?ml", shape, re.MULTILINE)) == 1


def test_example_is_valid_and_needs_no_changes():
    result = bm.load(EXAMPLE)
    assert result["ok"], result["errors"]
    assert result["changes"] == []


def test_example_follows_the_lock_and_uses_impossible_handles():
    m = bm.load(EXAMPLE)["normalised_manifest"]
    assert all(b["review"] == "none" and "deputy" not in b for b in m["bundles"])
    # Ordinary GitHub usernames have no underscores and managed ones have one, so a copied
    # example shouldn't invite a real person. Believed, not verified (DECISIONS, S4).
    for person in [m["admin"], *m["people"]]:
        assert person["github"] is None or person["github"].endswith("_10x_test")


def test_where_and_what_are_two_questions():
    # S7: an admin got stuck when one message asked both.
    for words in ("Ask two questions, each in its own message. Don't combine them.",
                  "**Where is it?**", "**What does it cover?**"):
        assert words in SKILL, words
