# 10x Brain MVP: Implementation Plan

**Status:** Draft v1, 2026-11-30. Build order for `SPEC.md`. One step at a time; each ends with a commit, a line in `DECISIONS.md` for anything decided along the way, and the "done when" check passing.

## Before S0: things only Shahed can set up

| # | What | Why |
|---|---|---|
| P1 | A GitHub org `10x-test-co` on the **Free** plan | Test bed for `review: none` and the Free-plan stop |
| P2 | A second GitHub org on **Team** (or upgrade the test org temporarily) | Test bed for `review: required` and rulesets |
| P3 | A second GitHub account (not an org member at first) | Proves access by storage, in three states: not in the org (sees no bundles); in the org with no bundles (still sees none, see DECISIONS O1); reader of one bundle (sees only that one) |
| P4 | `gh` CLI logged in as the admin with scopes `repo, admin:org, workflow` | `/setup` runs with your own credentials |
| P5 | GitHub's MCP server added in Claude as a custom connector for both accounts, and Anthropic's `claude-github-mcp-connector` app installed on the test repos | Connector-mode tests (S1, S5, S6) |
| P6 | Python 3.10+ with PyYAML, `pytest` | Scripts and tests |

## Steps

### S0. Bootstrap the repo
- Create the layout in SPEC 3 with empty skill files, `plugin.json`, `marketplace.json`, MIT `LICENSE`, `pyproject.toml` (pytest, PyYAML), and a GitHub Actions workflow running `pytest`.
- Start `DECISIONS.md` (already seeded).
- **Done when:** `pytest` runs green on an empty suite; the plugin installs from the local path in Claude Code and lists seven skills (SPEC 3 VERIFY).

### S1. Spike: the GitHub connector (go/no-go)
- No product code. In a plain Claude chat with only the GitHub connector, against a throwaway repo in `10x-test-co`, try each operation in SPEC 8: branch, multi-file commit, PR, list PRs with files, direct commit to `main`, commit a binary file (a PDF), approve and merge a PR, read a file's commit history, write to a page that changed after it was read, undo a change in one commit.
- GitHub doesn't let people approve their own PR. Testing approval needs a PR opened by a second account; if none is available yet, record approval as untested.
- Write the results to `docs/spikes/S1-connector.md`: what worked, exact tool names, limits.
- **Done when:** the results are written and a decision is logged. If multi-file commit, PR creation, binary files, approving, merging or file history fails, stop and redecide the editing surface with Shahed before S2.

### S2. Conventions, checker, indexer, bundle template
- Write `skills/brain-conventions/SKILL.md` from SPEC 6 and 7 (common rules).
- `scripts/brain_check.py` and `scripts/brain_index.py` with unit tests against `tests/fixtures/sample-bundle/`.
- `templates/bundle/` including `brain.yml`; vendored copies in `.github/brain/`; plugin CI checks they match.
- Hand-create `brain-test` in `10x-test-co` from the template (no setup script yet) and exercise the workflow.
- **Done when:** on `brain-test`, a PR editing a `raw/` file fails `brain-check`; a valid PR passes; pushing to `main` regenerates `index.md` and `log.md`; two quick pushes don't lose a log line.

### S3. Manifest and `/setup`
- `scripts/brain_manifest.py` (SPEC 4) with tests for every rule in 4.3.
- `scripts/brain_setup.py` plan/apply (SPEC 5) with `fake_gh.py` tests: create, idempotent re-run, widen/narrow, removed bundle, Free-plan stop, missing scopes, scaffold refresh.
- `skills/setup/SKILL.md`.
- Live runs on the Free org, all bundles `none`. Resolve every SPEC 5.2 VERIFY item not marked S5 or T, and log it.
- **Done when:** the live runs match the plan exactly; a second `plan` shows only `keep`; the test account passes all three P3 states; `required` is refused on every plan. (The Team org part is step T.)

### S4. `/intake`
- `skills/intake/SKILL.md` (SPEC 7.1) and `templates/brain-manifest.example.md`.
- Two scripted rehearsals, saved as transcripts in `tests/rehearsals/`: a one-person yoga studio, and a 30-person agency with finance and leadership bundles. Plus one from a photographed whiteboard.
- **Done when:** all three produce manifests that pass validation, offer only `review: none` while it is locked, and each interview takes under 15 minutes.

### S5. `/sync` and `/query`
- Both skills (SPEC 7.3, 7.4), each tested in connector mode and local mode.
- Test sources: a meeting transcript, a PDF price list (lands as a stub), a link stub, and a source that contradicts an existing page.
- With a second Claude account, signed in to GitHub as a non-reader: the connector can't read the bundle, and can read one it is a reader of (left over from S3).
- Run the connector tests from the Claude desktop app too.
- Undo: one test where nothing changed since, and one where a later edit must survive (the skill stops).
- **Done when:** on a `none` bundle each source lands as exactly one commit and contradictions are resolved in conversation; a non-reader can't read a bundle through the connector; two sources synced back to back don't conflict; `/query` answers cite pages and says so when it doesn't know.

### S6. `/save` and `/health-check`
- Both skills (SPEC 7.5, 7.6).
- Seed a bundle with faults: stale page, broken link, missing frontmatter, orphan, pending source, a `raw/` edit on a `none` bundle.
- **Done when:** a synthesis from `/query` is filed with `origin: query`; `/health-check` reports every seeded fault and its fix change contains only mechanical edits.

### S7. End-to-end dry run
- Fresh fictional company, Free org, all bundles `none`: intake → setup → sync three sources → query → save → health-check. Time it.
- Run the acceptance tests in REQUIREMENTS 11 and record pass/fail in `docs/ACCEPTANCE.md`.
- **Done when:** all acceptance tests not waiting for step T pass and the Free-org run takes under 60 minutes from intake to first source in the wiki.

### S8. Pilot readiness
- `README.md` install guide for a non-technical admin; a one-page "how to use your Brain" for staff; a pilot checklist (GitHub org, plan, handles, connector, model data policy).
- The guide covers: adding the connector, installing its app on each bundle repo, blocking `delete_repository`, `create_repository` and `fork_repository`, keeping `delete_file` on ask (undo needs it), and GitHub's private email setting.
- The guide also says what Free doesn't enforce (REQUIREMENTS 6.3), how to keep a backup, and how to check which apps reach every repository (O8). Settle O7 first.
- Tag `v0.2.0` (`v0.1.0` and `v0.1.1` were earlier versions; DECISIONS 2026-12-02).
- **Done when:** someone who wasn't involved can install the plugin and run `/intake` from the README alone.

### T. Team org: prove `review: required` (after the Free pilot)
- Needs P2. Keep the second account out of the new org until `/setup` invites it, and install no other apps there.
- Run the O2 attack table (DECISIONS O2) on a hand-made private repo `o2-spike`, then one `required` bundle made by `/setup`.
- Check: both rulesets; a pull request approved by owner, deputy and neither; a CI-file refresh; `none → required` on a bundle with an old bad branch; approving someone else's pull request through the connector (left over from S1); the `required` half of S5 and S7.
- **Done when:** a direct push to `main` is rejected while the index workflow still commits; no attack in the table changes `main`; acceptance tests 2 and 3 pass. Only then set `REVIEW_READY` to true.

## Working with Claude Code

Start each step with a prompt like:

> Read CLAUDE.md and docs/REQUIREMENTS.md, docs/SPEC.md, docs/IMPLEMENTATION-PLAN.md, docs/DECISIONS.md. Do step S<n> only. Before coding, list what you'll build and any SPEC item you think is wrong or unclear. Stop when the "done when" check passes, then summarise and propose the DECISIONS.md lines.

Keep steps in separate sessions. Don't start S<n+1> until S<n>'s done-when check passes.
