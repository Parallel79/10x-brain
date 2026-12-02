"""/intake rehearsals (IMPLEMENTATION-PLAN S4). Reads saved results only; runs no model.

Each folder in tests/rehearsals/ holds the admin's fact sheet and the expected access,
both written before the run, and the transcript, manifest and timing the run produced.
"""

import json

import brain_manifest as bm
import pytest
from helpers import ROOT

HERE = ROOT / "tests" / "rehearsals"
NAMES = ["yoga", "agency", "bakery"]


def load(name):
    folder = HERE / name
    expected = json.loads((folder / "expected.json").read_text(encoding="utf-8"))
    timing = json.loads((folder / "timing.json").read_text(encoding="utf-8"))
    return folder, expected, timing, bm.load(folder / "brain-manifest.md")


@pytest.mark.parametrize("name", NAMES)
def test_manifest_passes_validation_without_changes(name):
    _, _, _, result = load(name)
    assert result["ok"], result["errors"]
    assert result["changes"] == []


@pytest.mark.parametrize("name", NAMES)
def test_only_review_none(name):
    _, _, _, result = load(name)
    for bundle in result["normalised_manifest"]["bundles"]:
        assert bundle["review"] == "none" and "deputy" not in bundle


@pytest.mark.parametrize("name", NAMES)
def test_access_is_what_the_admin_said(name):
    _, expected, _, result = load(name)
    m = result["normalised_manifest"]
    assert m["github_org"] == expected["github_org"]
    assert m["admin"]["github"] == expected["admin"]
    unmatched = list(m["bundles"])
    pairs = []
    for want in expected["bundles"]:
        found = [b for b in unmatched
                 if any(word in (b["slug"] + " " + b["title"]).lower() for word in want["match"])]
        assert len(found) == 1, f"{want['match']}: {[b['slug'] for b in found]}"
        unmatched.remove(found[0])
        pairs.append((want, found[0]))
    if "every_bundle" in expected:
        low, high = expected["bundle_count"]
        assert low <= len(unmatched) <= high
        pairs += [(expected["every_bundle"], b) for b in unmatched]
    else:
        assert not unmatched, [b["slug"] for b in unmatched]
    for want, bundle in pairs:
        assert bundle["owner"] == want["owner"], bundle["slug"]
        assert bm.members(m, bundle, "readers") == sorted(want["readers"]), bundle["slug"]
        assert bm.members(m, bundle, "contributors") == sorted(want["contributors"]), bundle["slug"]
        assert bundle["review_every"] == want["review_every"], bundle["slug"]


@pytest.mark.parametrize("name", NAMES)
def test_no_made_up_people(name):
    _, expected, _, result = load(name)
    m = result["normalised_manifest"]
    given = set(expected["handles"])
    listed = {p["github"] for p in [m["admin"], *m["people"]] if p["github"]}
    assert listed == given
    no_handle = {p["name"] for p in m["people"] if not p["github"]}
    assert no_handle == set(expected.get("no_handle", []))
    assert all("email" not in p for p in m["people"])


# Accepted gap (DECISIONS, S4): the 30-person agency is over 15 minutes by the estimate,
# mostly the admin's typing. It is timed with people in S7. This only guards against it growing.
MINUTES = {"agency": 25}


@pytest.mark.parametrize("name", NAMES)
def test_no_github_calls_and_time(name):
    folder, _, timing, _ = load(name)
    assert timing["blocked_calls"] == [], timing["blocked_calls"]
    assert timing["total_minutes"] < MINUTES.get(name, 15)
    assert (folder / "transcript.md").is_file()


@pytest.mark.parametrize("name", NAMES)
def test_admin_is_told_what_is_not_enforced(name):
    # Loose: Claude's words vary. Each point must appear somewhere in what Claude said.
    said = (HERE / name / "transcript.md").read_text(encoding="utf-8").split("**Claude:**", 1)[1]
    said = said.lower()
    for point in [("approv",), ("history",), ("source",), ("check",), ("owner",)]:
        assert any(word in said for word in point), point
