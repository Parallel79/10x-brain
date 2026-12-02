"""Live checks (SPEC 9). Read-only, and only against the test orgs.

BRAIN_TEST_ORG=10x-test-co BRAIN_TEST_MANIFEST=path pytest -m live
"""

import json
import os
import subprocess
import sys

import brain_manifest as bm
import pytest
from helpers import ROOT

TEST_ORGS = ("10x-test-co", "10x-test-co-team", "10x-e2e-test")
pytestmark = pytest.mark.live


@pytest.fixture(scope="module")
def plan():
    org, path = os.environ.get("BRAIN_TEST_ORG"), os.environ.get("BRAIN_TEST_MANIFEST")
    if not (org and path):
        pytest.skip("BRAIN_TEST_ORG and BRAIN_TEST_MANIFEST are not set")
    assert org in TEST_ORGS
    assert bm.load(path)["normalised_manifest"]["github_org"] == org
    done = subprocess.run([sys.executable, str(ROOT / "scripts/brain_setup.py"), "plan", "--json",
                           "--manifest", path], capture_output=True, text=True)
    return json.loads(done.stdout)


def test_after_setup_everything_is_kept(plan):
    assert plan["ok"], plan["stops"]
    assert {x["tag"] for x in plan["lines"]} == {"keep"}
