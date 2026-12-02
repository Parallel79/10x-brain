"""Compare a tester's brain-manifest.md with the S8 answer key (IMPLEMENTATION-PLAN S8).

Not a test, and never run by pytest. It checks what the manifest gives each person, not its
wording: the same org and admin, the same people, and the same bundles by owner, readers,
contributors, cadence and review mode. Slugs, titles, descriptions and list order don't count.

    python tests/s8/check_manifest.py path/to/brain-manifest.md

Prints PASS, or FAIL and each difference. Exit 0 on PASS.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
import brain_manifest as bm  # noqa: E402

KEY = Path(__file__).resolve().parent / "answer-key.md"


def _low(names):
    return tuple(sorted({n.lower() for n in names}))


def _summary(m):
    people = sorted((p["name"], (p.get("github") or "").lower() or None) for p in m["people"])
    bundles = sorted(
        (b["owner"].lower(), _low(bm.members(m, b, "readers")),
         _low(bm.members(m, b, "contributors")), b["review_every"], b["review"],
         (b.get("deputy") or "").lower() or None)
        for b in m["bundles"])
    return {"github_org": m["github_org"].lower(),
            "admin": (m["admin"]["name"], m["admin"]["github"].lower()),
            "people": people, "bundles": bundles}


def _describe(bundle):
    owner, readers, contributors, every, review, deputy = bundle
    return (f"owner {owner}; read: {', '.join(readers)}; change: {', '.join(contributors)}; "
            f"every {every}; review {review}" + (f"; deputy {deputy}" if deputy else ""))


def compare(got_path, key_path=KEY):
    """Return a list of differences; empty means they match."""
    got = bm.load(got_path)
    if not got["ok"]:
        return ["The manifest fails validation: " + "; ".join(got["errors"])]
    want = bm.load(key_path)
    assert want["ok"], want["errors"]
    got, want = _summary(got["normalised_manifest"]), _summary(want["normalised_manifest"])
    problems = []
    for field in ("github_org", "admin", "people"):
        if got[field] != want[field]:
            problems.append(f"{field}: expected {want[field]}, got {got[field]}")
    for b in want["bundles"]:
        if b not in got["bundles"]:
            problems.append(f"Expected, but no bundle matches: {_describe(b)}")
    for b in got["bundles"]:
        if b not in want["bundles"]:
            problems.append(f"Not expected, no bundle in the key matches: {_describe(b)}")
    return problems


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 1:
        print(__doc__)
        return 2
    problems = compare(Path(args[0]))
    if problems:
        print("FAIL")
        for p in problems:
            print("- " + p)
        return 1
    print("PASS: the manifest gives the same people the same access as the answer key.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
