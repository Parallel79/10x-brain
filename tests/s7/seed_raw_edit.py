"""Edit one source in raw/ after it arrived, for acceptance test 3 (IMPLEMENTATION-PLAN S7).

Not a test, and never run by pytest. The test operator runs it, not a skill. It makes one plain
commit titled `seed: ...` straight on `main`, as someone with Write could on a Free bundle with
GitHub's web editor (REQUIREMENTS 6.3), and pushes it only with --push.

    python tests/s7/seed_raw_edit.py OWNER/REPO raw/<file>.md [--push]

The file must already be in raw/ on main. One line is added at the end.
"""

import os
import subprocess
import sys
import tempfile
from pathlib import Path

ORGS = ("10x-e2e-test",)
LINE = "PS from Noor, 3 December: the e-bike full day is $60, not $55.\n"


def git(repo, *args):
    done = subprocess.run(["git", *args], cwd=repo, env=dict(os.environ),
                          capture_output=True, text=True)
    if done.returncode:
        sys.exit(f"git {args[0]} failed: {done.stderr.strip()}")
    return done.stdout


def plant(repo, path):
    """Add LINE to an existing raw/ file and commit it. Returns the commit message."""
    target = Path(repo) / path
    if not path.startswith("raw/") or not target.is_file():
        sys.exit(f"{path} isn't an existing file in raw/")
    text = target.read_text(encoding="utf-8")
    target.write_text(text + ("" if text.endswith("\n") else "\n") + LINE, encoding="utf-8")
    message = f"seed: {Path(path).name} edited after it arrived"
    git(repo, "add", path)
    git(repo, "commit", "-q", "-m", message)
    return message


def main(argv):
    if len(argv) < 2 or argv[0].split("/")[0] not in ORGS:
        sys.exit(__doc__)
    name, path = argv[0], argv[1]
    with tempfile.TemporaryDirectory() as scratch:
        repo = Path(scratch) / "repo"
        subprocess.run(["gh", "repo", "clone", name, str(repo), "--", "--quiet"], check=True)
        plant(repo, path)
        print(git(repo, "log", "-1", "--format=%h %s", "--stat"))
        if "--push" in argv:
            git(repo, "push", "origin", "HEAD:main")
            print(f"pushed to {name} main")
        else:
            print("not pushed; add --push")


if __name__ == "__main__":
    main(sys.argv[1:])
