"""brain_manifest.py (SPEC 4)."""

import copy
import json

import brain_manifest as bm
import pytest
import yaml
from helpers import ROOT, run

FIXTURES = ROOT / "tests/fixtures/manifests"
VALID = bm.parse((FIXTURES / "valid.md").read_text(encoding="utf-8"))


def check(edit=lambda m: None):
    data = copy.deepcopy(VALID)
    edit(data)
    return bm.validate(data)


def error(edit, *words):
    result = check(edit)
    assert not result["ok"]
    text = "\n".join(result["errors"])
    for word in words:
        assert word in text, text


def bundle(**values):
    return lambda m: m["bundles"][0].update(values)


def test_valid_manifest():
    result = check()
    assert result["ok"] and result["errors"] == [] and result["warnings"] == []


@pytest.mark.parametrize("name, code", [("valid", 0), ("edited", 0), ("invalid", 1)])
def test_command(name, code):
    done = run("brain_manifest.py", "validate", str(FIXTURES / f"{name}.md"), cwd=ROOT)
    out = json.loads(done.stdout)
    assert done.returncode == code and out["ok"] is (code == 0)
    assert {"ok", "errors", "warnings", "normalised_manifest"} <= set(out)


def test_invalid_reports_everything_at_once():
    text = "\n".join(bm.load(FIXTURES / "invalid.md")["errors"])
    for word in ("version", "colour", "Bad Slug", "nobody", "readers", "ghosts",
                 "sometimes", "maybe"):
        assert word in text


@pytest.mark.parametrize("text", [
    "no block", "```yaml\na: 1\n```\n```yaml\nb: 1\n```", "```yaml\n- a\n```",
    "```yaml\na: [\n```", "```yaml\nversion: 1\nversion: 1\n```",
    "```yaml\na: !!python/object/apply:os.system [ls]\n```", "```yaml\na: 1\n"])
def test_unreadable(text, tmp_path):
    path = tmp_path / "m.md"
    path.write_text(text)
    assert not bm.load(path)["ok"]


def test_missing_file(tmp_path):
    assert not bm.load(tmp_path / "nope.md")["ok"]


def test_windows_line_endings(tmp_path):
    path = tmp_path / "m.md"
    path.write_bytes((FIXTURES / "valid.md").read_bytes().replace(b"\n", b"\r\n"))
    assert bm.load(path)["ok"]


@pytest.mark.parametrize("field", ["version", "company", "github_org", "admin", "people", "bundles"])
def test_missing_top_field(field):
    error(lambda m: m.pop(field), field)


@pytest.mark.parametrize("field", ["slug", "title", "description", "owner", "readers",
                                   "contributors", "review_every", "review"])
def test_missing_bundle_field(field):
    error(lambda m: m["bundles"][0].pop(field), field)


def test_unknown_fields():
    error(lambda m: m.update(colour=1), "colour")
    error(bundle(reader=["danalee"]), "reader")
    error(lambda m: m["people"][0].update(phone="1"), "phone")
    error(lambda m: m["admin"].update(phone="1"), "phone")


@pytest.mark.parametrize("version", [0, 2, "1", True, None, 1.0])
def test_version(version):
    error(lambda m: m.update(version=version), "version")


@pytest.mark.parametrize("slug", ["Bad", "a_b", "a--b", "-a", "a-", "", "a b", 7, "x" * 70, "a\n"])
def test_bad_slug(slug):
    error(bundle(slug=slug), "slug")


def test_slug_rules():
    error(bundle(slug="finance"), "finance", "more than one")
    error(bundle(slug="admin"), "admin")


@pytest.mark.parametrize("field", ["title", "description"])
@pytest.mark.parametrize("value", ["", "  ", "two\nlines", 7, None, "x" * 400])
def test_text_fields(field, value):
    error(bundle(**{field: value}), field)


def test_unknown_names():
    error(bundle(owner="ghost"), "ghost")
    error(bundle(readers=["ghost"]), "ghost")
    error(bundle(contributors=["ghost"]), "ghost")
    error(lambda m: m["groups"].update(leadership=["ghost"]), "ghost")


def test_owner_is_a_person_not_a_group():
    error(bundle(owner="leadership"), "leadership")


def test_readers():
    error(bundle(readers=[]), "readers")
    error(bundle(readers="danalee"), "readers")


def test_everyone_cannot_contribute():
    error(bundle(contributors=["everyone"]), "everyone")


def test_reserved_and_clashing_groups():
    error(lambda m: m["groups"].update(everyone=["danalee"]), "everyone")
    error(lambda m: m["groups"].update(samortiz=["danalee"]), "samortiz")
    error(lambda m: m["groups"].update(Leadership=["danalee"]), "eadership")


@pytest.mark.parametrize("value", ["6 month s", "0 months", "6", "six months", "6 years", 6, None])
def test_review_every(value):
    error(bundle(review_every=value), "review_every")


def test_review():
    error(bundle(review="maybe"), "maybe")
    error(bundle(review=None), "review")


@pytest.mark.parametrize("handle", ["-a", "a b", "a/../b", "a?b", 123, "x" * 60])
def test_bad_handles(handle):
    error(lambda m: m["people"][0].update(github=handle), "GitHub handle")


@pytest.mark.parametrize("org", ["a/b", "", "../x", 5, None])
def test_bad_org(org):
    error(lambda m: m.update(github_org=org), "github_org")


def test_duplicate_person():
    error(lambda m: m["people"].append({"name": "Other", "github": "SamOrtiz"}), "more than once")


def test_admin_counts_as_a_person_listed_or_not():
    m = check()["normalised_manifest"]
    assert "danalee" in bm.everyone(m)
    again = check(lambda m: m["people"].append({"name": "Dana Lee", "github": "danalee"}))
    assert again["ok"] and bm.everyone(again["normalised_manifest"]).count("danalee") == 1


def test_handles_ignore_case():
    result = check(bundle(owner="DanaLee", readers=["SAMORTIZ"]))
    assert result["ok"]
    first = result["normalised_manifest"]["bundles"][0]
    assert first["owner"] == "danalee" and "samortiz" in first["readers"]


def test_owner_and_contributors_are_added_and_reported():
    result = check(lambda m: m["bundles"][1].update(readers=["danalee"], contributors=["kimpark"]))
    b = result["normalised_manifest"]["bundles"][1]
    assert result["ok"]
    assert bm.members(result["normalised_manifest"], b, "contributors") == ["kimpark", "samortiz"]
    assert bm.members(result["normalised_manifest"], b, "readers") == ["danalee", "kimpark", "samortiz"]
    assert len(result["changes"]) == 3


def test_no_change_reported_when_a_group_already_covers_them():
    assert check()["changes"] == []


def test_empty_contributors_means_the_owner():
    result = check(bundle(contributors=[]))
    m = result["normalised_manifest"]
    assert bm.members(m, m["bundles"][0], "contributors") == ["danalee"]


def test_person_without_a_handle():
    result = check(lambda m: m["people"].append({"name": "No Handle", "github": None}))
    assert result["ok"] and "No Handle" in result["warnings"][0]
    assert bm.everyone(result["normalised_manifest"]) == ["danalee", "kimpark", "samortiz"]


def test_required_needs_a_deputy():
    error(bundle(review="required"), "deputy")
    error(bundle(review="required", deputy="danalee"), "deputy")
    error(bundle(review="required", deputy="ghost"), "ghost")
    error(bundle(review="required", deputy="leadership"), "leadership")


def test_deputy_becomes_a_contributor_and_reader():
    result = check(bundle(review="required", deputy="samortiz", readers=["danalee"]))
    m = result["normalised_manifest"]
    assert result["ok"]
    for field in ("contributors", "readers"):
        assert "samortiz" in bm.members(m, m["bundles"][0], field)


def test_deputy_is_allowed_without_review():
    assert check(bundle(deputy="samortiz"))["ok"]


def test_normalising_twice_changes_nothing():
    once = check()["normalised_manifest"]
    twice = bm.validate(copy.deepcopy(once))
    assert twice["normalised_manifest"] == once and twice["changes"] == []


def test_input_is_not_modified():
    data = copy.deepcopy(VALID)
    bm.validate(data)
    assert data == VALID


@pytest.mark.parametrize("junk", [None, [], "x", 3, {"bundles": [3]}, {"people": [None]},
                                  {"groups": [1]}, {"groups": {"a": 1}}, {"admin": 1},
                                  {"bundles": {}}, {"groups": {1: ["danalee"]}}])
def test_junk_never_crashes(junk):
    data = {**copy.deepcopy(VALID), **junk} if isinstance(junk, dict) else junk
    assert not bm.validate(data)["ok"]


def test_bundle_needed():
    error(lambda m: m.update(bundles=[]), "bundles")


def test_valid_yaml_loads_with_safe_loader():
    assert yaml.safe_load(yaml.safe_dump(VALID)) == VALID
