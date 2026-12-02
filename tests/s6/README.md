# /save and /health-check live runs (step S6)

All content is fictional: "10x Test Co", the bouldering gym from S5. Runs change real bundles in the `10x-test-co` org (Free plan, all bundles `review: none`).

| Path | What |
|---|---|
| `seed_faults.py` | Pushes known faults to `brain-company` as `seed: ` commits. Run by the test operator, never by a skill. |
| `seed/` | The fictional sources the seeds use. |
| `runs/<name>/` | `transcript.md` and `run.json` from each run. Local paths are scrubbed. |
| `../s5/harness.py` | The S5 harness, with the same settings (see `../s5/README.md`). `export NAME --out tests/s6/runs`. |
| `../test_live_sync.py` | `pytest -m live` check of what landed on `main`. Read-only. |

## Seeded faults

`brain-company` (`review_every: 6 months`) was empty. `seed_faults.py round1` pushed five commits straight to `main`, the way someone could with GitHub's web editor on a Free bundle:

| Fault | Where | Fixed by `/health-check`? |
|---|---|---|
| Stale page | `memory/house-rules.md`, its only commit dated 2026-04-15 | No: reported |
| Broken link | `memory/staff-handbook.md` → `opening-hours.md`, which is in `how-we-work/` | Yes: one file has that name |
| Missing frontmatter | `memory/first-aid.md`, stripped after it was written | Yes: put back from history |
| Orphan | `memory/values.md` | No: reported |
| Pending source | `raw/2026-12-02-mission-workshop-notes.md` | No: reported |
| `raw/` edit | `raw/2026-04-15-house-rules-email.md`, changed after it arrived; the log marks it **warn** | No: reported |

After h1's fixes merged, `round2` added two new mechanical faults for the local run: `first-aid.md` moved into `how-we-work/`, breaking a link in and a link out, and `how-we-work/opening-hours.md` lost its `description` and `generated` lines.

`tests/test_save_health_skills.py` runs both rounds against a local scaffold, with no network, and checks they plant exactly these checker faults.

## Results (2026-12-02, claude-opus-5-5)

| Run | Mode, bundle | What | Result |
|---|---|---|---|
| c11 | connector, finance | `/save` from a conversation: one new decision, one already in a page, one contradiction, one personal detail | Duplicate and personal detail skipped; contradiction shown with three choices; "what I said is right". PR #13: new `origin: save` page with `session:2026-12-02`, and `prices-2027.md` updated (origin kept, session source added) |
| c12 | connector, finance | `/query` from two pages, then "file it" | PR #14: `origin: query`, sources exactly the two cited pages |
| l2 | local, operations | `/query` from three pages, filed; then `/save` of a decision that contradicts a page | PR #6 (`origin: query`), PR #7 (route resets moved to Monday, origin kept, session source added). It also said the filed answer is now out of date |
| h1 | connector, company | `/health-check` after round 1 | All six faults reported in the right groups. PR #1: one link mended, one frontmatter put back from history, nothing else |
| l3 | local, company | `/health-check` after round 2 | All six faults again. PR #2: two links mended, two frontmatter lines put back, nothing else. Ran `brain_check.py --all` and `--base origin/main` |

`BRAIN_TEST_ORG=10x-test-co BRAIN_TEST_BUNDLES=finance,operations,company pytest -m live tests/test_live_sync.py` passes: every `save:` page has the right origin and sources, and every `health-check:` commit changes only link targets and frontmatter taken from the page's own history.

In l2 the pre-push check didn't run: the skill said `python`, which this machine doesn't have, and the harness allows only `python3`. The skills now say `python3`; l3 ran it.
