"""S8 test tool: compare a tester's manifest with the answer key. No network."""

import importlib.util

import pytest
from helpers import ROOT

S8 = ROOT / "tests" / "s8"
KEY = S8 / "answer-key.md"


def load():
    spec = importlib.util.spec_from_file_location("check_manifest", S8 / "check_manifest.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def variant(tmp_path, *swaps):
    text = KEY.read_text(encoding="utf-8")
    for old, new in swaps:
        assert old in text
        text = text.replace(old, new)
    path = tmp_path / "brain-manifest.md"
    path.write_text(text, encoding="utf-8")
    return path


def test_the_answer_key_matches_itself():
    assert load().compare(KEY, KEY) == []


def test_wording_order_and_everyone_dont_matter(tmp_path):
    got = variant(tmp_path,
                  ('readers: ["everyone"]',
                   'readers: ["Sam_10x_test", "dana_10x_test", "lee_10x_test"]'),
                  ('title: "Route setting"', 'title: "Routes"'),
                  ('slug: "front-desk"', 'slug: "desk"'),
                  ('"Prices, opening hours and safety rules for customers."',
                   '"What the desk needs to know."'))
    assert load().compare(got, KEY) == []


@pytest.mark.parametrize("swap, said", [
    (('contributors: ["dana_10x_test", "sam_10x_test"]',
      'contributors: ["dana_10x_test", "sam_10x_test", "lee_10x_test"]'), "no bundle"),
    (('owner: "sam_10x_test"', 'owner: "dana_10x_test"'), "no bundle"),
    (('review_every: "3 months"', 'review_every: "6 months"'), "no bundle"),
    (('  - { name: "Kim Brown", github: null }\n', ''), "people"),
    (('github_org: "10x-test-co"', 'github_org: "test-co"'), "github_org"),
    (('dana_10x_test', 'dana_10x'), "admin"),          # a misspelt username, everywhere
])
def test_a_difference_in_access_or_people_is_named(tmp_path, swap, said):
    problems = load().compare(variant(tmp_path, swap), KEY)
    assert problems and any(said in p for p in problems)


def test_a_manifest_that_fails_validation_fails(tmp_path):
    problems = load().compare(variant(tmp_path, ("version: 1", "version: 2")), KEY)
    assert problems and "validation" in problems[0]


def test_the_command_prints_pass_or_the_problems(tmp_path, capsys):
    tool = load()
    assert tool.main([str(KEY)]) == 0 and "PASS" in capsys.readouterr().out
    got = variant(tmp_path, ('review_every: "3 months"', 'review_every: "1 month"'))
    assert tool.main([str(got)]) == 1 and "FAIL" in capsys.readouterr().out
