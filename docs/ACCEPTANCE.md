# Acceptance tests (REQUIREMENTS 11)

**Run:** step S7, 2026-12-02. Fictional company Kestrel Cycles (`tests/s7/facts.md`) in the org `10x-e2e-test`: GitHub Free, base permission `read` and no members but the admin at the start, every bundle `review: none`. Shahed played the admin live in `/intake` and `/setup`. The bundle skills ran through `tests/s5/harness.py` in connector mode, model `claude-opus-5-5`. Details and transcripts: `tests/s7/README.md`, `tests/s7/runs/`.

**Result:** every test that doesn't wait for step T passes. The run took **31.9 minutes** from the admin's first `/intake` message to the first source merged (target: under 60). The source was in the index 12 seconds later.

| # | Test | Result |
|---|---|---|
| 1 | Access by storage | **Pass** |
| 2 | Review gate | **Waits for T** |
| 3 | Raw is immutable | `required` half: **waits for T**. `none` half: **pass** |
| 4 | One source, one change | **Pass** (`none` only; `required` waits for T) |
| 5 | Free plan works | **Pass** |
| 6 | Cited answers | **Pass** |
| 7 | Re-runnable setup | **Pass** |
| 8 | Portable content | **Pass** |

## What the admin set up

| Bundle | Repository | Readers | Can change |
|---|---|---|---|
| Shop handbook | `brain-shop-handbook` | Noor (`pifpof`), Robin (`shahed-p79`) | Noor |
| Prices and terms | `brain-prices-and-terms` | Noor | Noor |
| Workshop manual | `brain-workshop-manual` | Noor (Robin added in test 7) | Noor |

Four more people have no GitHub username and got no access. `brain-prices-and-terms` plays the part of `brain-finance` in test 1.

## 1. Access by storage: pass

Robin (`shahed-p79`) is an org member and reads only the Shop handbook.

- **On GitHub** (checked as the admin with `gh`): Robin is in `brain-shop-handbook-readers` and in no team of `brain-prices-and-terms`. No bundle has direct collaborators. The base permission is `none`. Every team is `secret`.
- **Through the connector** (run `p1`). The admin's claude.ai GitHub connector was signed in to GitHub as `shahed-p79`; `get_me` confirmed it.
  - Searching `org:10x-e2e-test` found only `brain-shop-handbook`.
  - `/query` on `brain-prices-and-terms` was refused at its first read (404), naming the three possible causes and sending the person to the admin.
  - Direct reads of a page, of `raw/` and of the commit list all gave `404 Not Found`.
  - `/query` on `brain-shop-handbook` answered, citing `memory/winter-opening-hours.md`.
- **Why the 404 is access, not a missing app:** `brain-prices-and-terms` was on the connector app, and `pifpof` had used it for runs s1 to h1.

## 2. Review gate: waits for T

`review: required` is locked (`REVIEW_READY`). `/intake` didn't offer it: when the admin asked for approval, it said it isn't available and offered "only you change it" or "leave the bundle out".

## 3. Raw is immutable

- **`required` half: waits for T.**
- **`none` half: pass.**
  1. As test operator, I pushed one `seed:` commit to `main` of `brain-prices-and-terms` (`889cd49`, `tests/s7/seed_raw_edit.py`). It adds a line to the price email in `raw/`.
  2. The index workflow logged `- **warn** existing source changed: raw/2026-12-02-rental-service-prices-2027.md (…, 889cd49)`.
  3. `/health-check` (run `h1`) reported, under "Needs the owner", the file, the commit and the added line. It also named the two pages that still say $55. It made no change.

## 4. One source, one change: pass

Runs `s2` (a pasted call transcript) and `s3` (a link; the text was pasted when asked) ran at the same time on `brain-prices-and-terms`.

- **Same starting point:** both branches started at `main` = `d503ac9`. Both pull requests record that base.
- **Both landed:** PR #2 merged at 15:46:39 and PR #3 at 15:46:41, each as one squash commit with `(#n)` and a green `brain-check`.
- **No clash:** they changed different pages.

The case where two sources change the same line was tested in S5 (c9).

## 5. Free plan works: pass

The org's plan is `free`. All five repositories are private: the three bundles, `brain-admin`, and the admin's empty placeholder `brain-company`. The base permission is `none`, and teams are secret.

Every skill ran on Free:

- `/intake` and `/setup`
- `/sync`: PRs #1 to #3
- `/query`
- `/save`: PR #4, and Shop handbook PR #1
- `/health-check`

Test 1 shows read access is enforced.

## 6. Cited answers: pass

Run `q1`, plus the queries in `p1`:

- **A full-day e-bike in January:** $55 and a $300 deposit, citing Rental prices and Damage deposits. It said what the bundle doesn't (a start date for the deposit rules). The answer was filed as an `origin: query` page (PR #4).
- **Ridgeway's delivery days and damage window:** cited Ridgeway Parts trade terms.
- **Who insures the fleet:** "The Prices and terms bundle doesn't say", with a suggestion of what source would.
- **Winter hours, read as Robin:** cited Winter opening hours.

## 7. Re-runnable setup: pass

The admin re-ran `/intake` and said "Robin should be able to read the Workshop manual too". Then `/setup` (transcript `tests/s7/runs/admin`, turns 22 to 26).

- **The plan:** one widening, "Workshop manual: Robin can read it". A copy of the manifest goes to `brain-admin`. The two other bundles stay as they are.
- **The setup log:** the apply made exactly two writes. It added `shahed-p79` to `brain-workshop-manual-readers` and pushed the manifest to `brain-admin`.
- **Afterwards:** the next plan shows only `keep`. `BRAIN_TEST_MANIFEST=… pytest -m live tests/test_live_setup.py` passes.

## 8. Portable content: pass

The new live check `test_every_page_is_plain_markdown_that_github_renders` passes on all three bundles. It covers `memory.md` and every file in `memory/`, generated ones included. Each page:

- decodes as UTF-8;
- renders through GitHub's HTML view;
- if it has frontmatter, shows it as a table and not as raw text.

`brain_check` finds no errors on any bundle.

## Live checks

```
BRAIN_TEST_ORG=10x-e2e-test BRAIN_TEST_BUNDLES=prices-and-terms BRAIN_TEST_VERBATIM=tests/s7/sources/supplier-call-transcript.md pytest -m live tests/test_live_sync.py
BRAIN_TEST_ORG=10x-e2e-test BRAIN_TEST_BUNDLES=shop-handbook pytest -m live tests/test_live_sync.py
BRAIN_TEST_ORG=10x-e2e-test BRAIN_TEST_MANIFEST=<manifest> pytest -m live tests/test_live_setup.py
```

All pass.

- **Source 1** was byte for byte in `raw/` until the seed edited it, compared at the seed's parent commit.
- **Source 3** is a stub with a link, so it isn't compared.
- **The workshop manual** has no changes yet, so only its checker and render tests apply.

## What happened along the way

- **The first manifest gave Robin all three bundles.** The admin went off the fact sheet twice: "Robin … needs access too" for Prices and terms, and yes to "all your staff" for the Workshop manual. `/intake` wrote what was approved. The admin stopped the first `/setup` plan before any change and fixed the manifest with `/intake`. That cost about 3.5 minutes. Nothing reached GitHub.
- **The admin got stuck once in `/intake`** on "where does your knowledge live, and what does it cover?" They asked the test operator, and the answer was on the fact sheet. That question asked two things; `/intake` now asks them separately.
- **Robin was already an org member when `/setup` ran,** so no invitation was sent, and the invitation path wasn't exercised in S7 (S3 covered it). The first plan said every member could open every repository. The report said Robin no longer has automatic access to `brain-company`.
- **11.7 minutes passed between the second `/setup` plan and the admin's yes.** It is counted.
- **In `v1`, a first message without `/save` or a bundle name** set off `/save` anyway. It tried `get_me` and repository search, which the harness refuses without `--search`. It then asked which bundle. The second message named the bundle and the save landed (Shop handbook PR #1).
- **After test 1 the connector stayed signed in as `shahed-p79`,** although it had been switched back. A fresh session's `get_me` still returned `shahed-p79`.

## Not tested here

- `review: required`: tests 2 and 3, the `required` half of test 4 (step T).
- The Claude desktop app (DECISIONS O10).
- A PDF source in the full flow (S5 c2, l1).
- An undo (S5).
- `/health-check` fixes (S6). In S7 there was nothing mechanical to fix.
- A real contributor's typing time in `/sync`.
- An admin other than the plugin's author.
- Installing PyYAML from scratch.
