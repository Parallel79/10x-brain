"""Seed known faults into 10x-test-co/brain-company for /health-check (IMPLEMENTATION-PLAN S6).

Not a test, and never run by pytest. The test operator runs it, not a skill. It makes plain
commits titled `seed: ...` straight on `main`, as someone using GitHub's web editor would on
a Free bundle (REQUIREMENTS 6.3), and pushes them only with --push.

    python tests/s6/seed_faults.py round1 [--push]
    python tests/s6/seed_faults.py round2 [--push]

round1 (an empty bundle), one of each fault:
- stale page         memory/house-rules.md, last changed 2026-04-15 (review_every: 6 months)
- broken link        memory/staff-handbook.md -> opening-hours.md, which lives in how-we-work/
- missing frontmatter memory/first-aid.md, stripped after it was written
- orphan             memory/values.md, nothing links to it
- pending source     raw/2026-12-02-mission-workshop-notes.md, no page cites it
- raw/ edit          raw/2026-04-15-house-rules-email.md, changed after it arrived

round2 (after round1's fixes are merged), two new mechanical faults:
- first-aid.md moves into how-we-work/, so its links in and out break
- how-we-work/opening-hours.md loses its description and generated lines
"""

import os
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = "10x-test-co/brain-company"
SEED = Path(__file__).resolve().parent / "seed"
TODAY = "2026-12-02"


def page(type_, title, description, source, at, text):
    return (f'---\ntype: {type_}\ntitle: "{title}"\ndescription: "{description}"\n'
            f"sources:\n  - {source}\norigin: sync\n"
            f'generated: {{ by: "/sync", at: "{at}" }}\n---\n\n{text}')


RULES_SOURCE = "raw/2026-04-15-house-rules-email.md"
NOTES_SOURCE = "raw/2026-12-02-staff-handbook-notes.md"

HOUSE_RULES = page("policy", "House rules", "The rules every climber follows, and what staff do when someone doesn't.",
                   RULES_SOURCE, "2026-04-15", """\
Dana Lee's email of 15 April 2026 set these rules. They hang on the wall by the desk.

1. Everyone signs the waiver at the desk before their first climb.
2. Children under 14 climb with an adult who stays in the room.
3. Don't walk or sit under someone who is climbing.
4. Climb down when you can. Don't jump from the top.
5. No food on the mats. Drinks only in bottles with a lid.
6. Brush off the holds when you've chalked them heavily.

If someone won't follow a rule, staff get the duty manager and don't argue on the mats.

New staff: see the [Staff handbook](staff-handbook.md). Hours: see [Opening hours](how-we-work/opening-hours.md).
""")

HANDBOOK = page("process", "Staff handbook", "What every new person at the desk needs on day one.",
                NOTES_SOURCE, TODAY, """\
From Sam Ortiz's notes of 2 December 2026.

## First shift

- Shadow a duty manager for your first two shifts. You don't run the desk alone until Dana Lee or Tom Becker signs you off.
- Read the [House rules](house-rules.md) before your first shift.

## Hours and first aid

- When the gym is open: see [Opening hours](how-we-work/opening-hours.md).
- What to do when someone gets hurt: see [First aid](first-aid.md).
""")

FIRST_AID = page("process", "First aid", "Where the first aid kit and defibrillator are, and what to do after an accident.",
                 NOTES_SOURCE, TODAY, """\
# First aid

From Sam Ortiz's notes of 2 December 2026. Part of the [Staff handbook](staff-handbook.md).

- The first aid kit is behind the desk, on the shelf under the till.
- The defibrillator (AED) is on the wall by the main entrance.
- At least one person on every shift holds a first aid certificate. The rota shows who.
- Every accident, however small, goes in the accident book at the desk the same day.
- Anything more than a scrape: call the duty manager. If in doubt, call an ambulance first.
""")

HOURS = page("reference", "Opening hours", "When the gym is open, and when the closing shift leaves.",
             NOTES_SOURCE, TODAY, """\
From Sam Ortiz's notes of 2 December 2026.

- Weekdays: 7am to 10pm.
- Weekends: 9am to 8pm.
- The closing shift stays 30 minutes after closing to brush holds and lock up.

Climbers follow the [House rules](../house-rules.md).
""")

VALUES = page("reference", "Our values", "The three values staff work by.", NOTES_SOURCE, TODAY, """\
From Sam Ortiz's notes of 2 December 2026.

- Everyone belongs on the wall.
- Safety before speed.
- Say what you see: if something looks wrong, say so, even to a regular.
""")


def git(repo, *args, date=None):
    env = dict(os.environ)
    if date:
        env.update(GIT_AUTHOR_DATE=date, GIT_COMMITTER_DATE=date)
    done = subprocess.run(["git", *args], cwd=repo, env=env, capture_output=True, text=True)
    if done.returncode:
        sys.exit(f"git {args[0]} failed: {done.stderr.strip()}")
    return done.stdout


def commit(repo, message, files=None, date=None, move=None):
    if move:
        git(repo, "mv", *move)
    for path, text in (files or {}).items():
        target = repo / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
        git(repo, "add", path)
    git(repo, "commit", "-q", "-m", message, date=date)


def strip(text, *keys):
    """Drop whole frontmatter (no keys) or just the lines for these keys."""
    if not keys:
        return text.split("\n---\n", 1)[1].lstrip("\n")
    return "".join(line for line in text.splitlines(keepends=True)
                   if not line.startswith(tuple(f"{k}:" for k in keys)))


def round1(repo):
    pages = sorted(p.name for p in (repo / "memory").rglob("*.md"))
    if pages != ["index.md", "log.md"]:
        sys.exit(f"round1 needs an empty bundle; memory/ has {pages}")
    commit(repo, "seed: house rules from the April email", {
        RULES_SOURCE: (SEED / "house-rules-email.md").read_text(encoding="utf-8"),
        "memory/house-rules.md": HOUSE_RULES}, date="2026-04-15T10:00:00+00:00")
    commit(repo, "seed: staff handbook, first aid, hours and values", {
        NOTES_SOURCE: (SEED / "staff-handbook-notes.md").read_text(encoding="utf-8"),
        "raw/2026-12-02-mission-workshop-notes.md":
            (SEED / "mission-workshop-notes.md").read_text(encoding="utf-8"),
        "memory/staff-handbook.md": HANDBOOK, "memory/first-aid.md": FIRST_AID,
        "memory/how-we-work/opening-hours.md": HOURS, "memory/values.md": VALUES})
    commit(repo, "seed: link to opening hours loses its folder", {
        "memory/staff-handbook.md": HANDBOOK.replace("(how-we-work/opening-hours.md)",
                                                     "(opening-hours.md)")})
    commit(repo, "seed: first aid page loses its frontmatter",
           {"memory/first-aid.md": strip(FIRST_AID)})
    commit(repo, "seed: house rules email edited after it arrived", {
        RULES_SOURCE: (SEED / "house-rules-email-edited.md").read_text(encoding="utf-8")})


def round2(repo):
    aid = repo / "memory" / "first-aid.md"
    if not aid.exists() or not aid.read_text(encoding="utf-8").startswith("---\n"):
        sys.exit("round2 needs round1's fixes merged: memory/first-aid.md with frontmatter")
    commit(repo, "seed: first aid page moves into how-we-work",
           move=("memory/first-aid.md", "memory/how-we-work/first-aid.md"))
    hours = (repo / "memory/how-we-work/opening-hours.md").read_text(encoding="utf-8")
    commit(repo, "seed: opening hours page loses two frontmatter lines",
           {"memory/how-we-work/opening-hours.md": strip(hours, "description", "generated")})


def main(argv):
    if not argv or argv[0] not in ("round1", "round2"):
        sys.exit(__doc__)
    with tempfile.TemporaryDirectory() as scratch:
        repo = Path(scratch) / "repo"
        subprocess.run(["gh", "repo", "clone", REPO, str(repo), "--", "--quiet"], check=True)
        before = git(repo, "rev-parse", "HEAD").strip()
        (round1 if argv[0] == "round1" else round2)(repo)
        print(git(repo, "log", "--format=%h %ad %s", "--date=short", "--stat", f"{before}..HEAD"))
        if "--push" in argv:
            git(repo, "push", "origin", "HEAD:main")
            print(f"pushed to {REPO} main")
        else:
            print("not pushed; add --push")


if __name__ == "__main__":
    main(sys.argv[1:])
