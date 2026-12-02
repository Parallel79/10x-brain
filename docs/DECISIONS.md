# Decisions

Newest first. One entry per decision: date, decision, why, alternatives rejected.

## Open issues

### O2. The Actions bypass may let a contributor skip review (step T)
- **Problem:** on `required` bundles the GitHub Actions app can bypass the ruleset. A contributor could push a branch with their own workflow, and that workflow could push to `main`. S2 showed that a job can raise its own token to write.
- **Design (agreed, not proven):** keep the bypass, and add a push ruleset on `.github/` that only organization owners bypass. [Documented](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets): push rules cover every push and the fork network. Rejected: an index pull request (two approvals per change), an unprotected index branch (can be forged). Fallback, only with a new decision: a deploy key in a main-only environment. It stores a secret (REQUIREMENTS 6.1), and deploy keys were switched off in the test org.
- **Test,** on `o2-spike`, as a contributor who isn't a code owner, with the Actions bypass alone (A) and with the push ruleset too (B). Judge by the SHA of `main`: (1) a branch whose workflow pushes to `main`; (2) a pull request that adds a writing job to `brain.yml`; (3) a pull request that edits `raw/` and makes `brain-check` always pass; (4) the same file through the web editor and the API; (5) a branch or tag on an older commit with a bad workflow; (6) a harmless commit to a bad branch left from A; (7) a direct push, and a merge with no approval; (8) control: a good pull request merges and the index commits. 5 and 6 decide whether `none → required` is safe in place.

### Smaller issues

- **O7. Pilot details in the docs (before the repo goes public, or a customer installs the plugin).** The header of `REQUIREMENTS.md` names the pilots and their contacts, and so does the git history. SPEC 1 calls this repo open source. Remove them from the file and the history, or publish from a fresh repo.
- **O8. Apps that reach every repo (before real company content).** In the test org, `claude` and `gitbook-com` both reach every repository, new bundles included, and can write contents. `plan` names such apps in a note and changes nothing. The guide must have admins limit them.
- **O10. `/sync` and `/query` in the Claude desktop app (before S8).** Deferred by Shahed in S5. Needs the plugin version bumped and pushed (the app only refreshes on a new version; the bump makes the next `/setup` plan show "update CI files" on every bundle) and `brain-training` added to the connector app. Script in `tests/s5/README.md`.
- **O9. GitBook as an editor and viewer for non-technical people (after everything is built).** Installed on the test org by Shahed, to be tested later. Check that it doesn't write straight to `main` (D2), edit `raw/` or the generated files, or reach bundles it shouldn't. REQUIREMENTS 8 and 12 would have to change.

## 2026-12-02

- **S7 done.** End-to-end on a new Free org, `10x-e2e-test`, with the fictional Kestrel Cycles. It took 31.9 minutes from the admin's first `/intake` message to the first source merged; the target is 60. Every acceptance test that doesn't wait for step T passes. Evidence in `docs/ACCEPTANCE.md`, transcripts in `tests/s7/runs/`.
- **`10x-e2e-test` is a third live-test org.** It is added to `TEST_ORGS` in both live tests. Changes SPEC 9 ("the two test orgs"). Why: an empty Free org with nothing left over from S1 to S6. Live tests stay read-only.
- **The clock stops when the first `/sync` change is merged** (decided by Shahed). The index showed it 12 seconds later.
- **The admin's part ran live, in an interactive Claude Code session; its timing comes from the session file** (`tests/s7/export_session.py`). Why: the harness can't measure a person reading and typing. The contributor's part ran through the S5 harness, so no person's typing time is in the last 2.6 minutes.
- **The live session ran with the repo's `.venv` first on `PATH`.** Why: this Mac's `python3` has no PyYAML. Installing it isn't timed, so the S8 guide must cover it.
- **Acceptance test 8 is checked live.** Every page in `memory/`, plus `memory.md`, must decode as UTF-8, and GitHub must render it with its frontmatter as a table.
- **The `raw/` edit for test 3 is a `seed:` commit by the test operator,** as in S6 (approved by Shahed).
- **`/intake` asks "where is your knowledge?" and "what does it cover?" as two messages** (decided by Shahed). Why: in S7 the admin got stuck when one message asked both. A test checks it. Not rehearsed again.
- **`brain-company` in `10x-e2e-test` is kept.** It is the admin's empty placeholder for the connector app. Never deleted (CLAUDE.md); `/setup` left it alone and it is admin-only now.
- **Seen in S7:**
  - `/intake` wrote exactly what the admin approved, even where the admin went off the fact sheet. That first manifest gave a front-desk reader the prices bundle. The admin caught it in the `/setup` plan, before anything changed.
  - After test 1, the connector still answered as `shahed-p79` after it was switched back. S8's guide should say how to check which account the connector uses.
- **Not tested in S7:** `review: required` (step T); the desktop app (O10); a PDF source, an undo or a `/health-check` fix in the full flow (S5, S6); org invitations, because Robin was already a member (S3); an admin other than the plugin's author.

- **S6 done.** Live on `10x-test-co` (Free): `/save` and a filed `/query` answer in connector mode (finance #13, #14) and local mode (operations #6, #7). `/health-check` in connector mode (company #1) and local mode (company #2) reported all six seeded faults, and its fixes were only mechanical. `tests/test_live_sync.py` checks both. Transcripts in `tests/s6/runs/`.
- **Test faults are pushed by the test operator as `seed:` commits,** straight to `main`, never by a skill. Why: it stands in for GitHub's web editor on Free (REQUIREMENTS 6.3), and keeps the rule that skills never edit `raw/`. The live check allows `seed:` commits.
- **Orphan: a page no other page links to.** Links from `memory.md`, the index and the log don't count, and `skipped-sources.md` is never an orphan. Clarifies SPEC 7.6 ("not in a source's pages").
- **Putting back frontmatter:** only from the page's newest earlier version that passed the checks, only if no current line is lost, and only if its sources still exist. Otherwise it is reported. `/health-check` never writes a title, description, type or source.
- **Mending a link:** only when exactly one file in the bundle has the target's file name. A link starting with `/` to a file in the bundle becomes relative. Anything else is reported.
- **Stale is measured without `health-check:` and workflow commits.** Why: a fix doesn't mean anyone checked the page.
- **`/health-check` leaves `generated` as it was.** Why: the content didn't change. `by: "/health-check"` stays allowed but unused.
- **`/save` keeps an existing page's `origin`, and never adds a `session:` source to an `origin: query` page.** Contradictions get the same three choices as `/sync`.
- **Branches `save/YYYY-MM-DD-<slug>` and `health-check/YYYY-MM-DD`.** `/health-check` branches only after the person says yes. It then re-reads the pages to fix, unless the branch starts at the commit it read from. Why: a report alone shouldn't leave an empty branch, and the connector can't delete branches.
- **The `/health-check` report has three groups:** Broken, Needs the owner, Worth knowing.
- **Skills run `python3`, not `python`.** Why: macOS has no `python`; in one S6 run the pre-push check didn't run because of it.
- **`/save` is built.** Replaces "Until S6, `/save` says it isn't built."
- **Not tested in S6:** undoing a save or a health-check change; `review: required` (step T); the desktop app (O10); a bundle with many pages; a filed answer whose pages changed later.

- **S5 done, except the desktop app run (O10, deferred by Shahed).** Live on `10x-test-co` (Free): connector mode on `brain-finance` (12 changes, including two in parallel, a clash and its redo, and both undo cases), local mode on `brain-operations` (5 changes). Every change is one squash commit with `(#n)` and a green `brain-check`, and `raw/` was never edited; `tests/test_live_sync.py` checks this. Transcripts in `tests/s5/runs/`.
- **The non-reader check ran on the admin's Claude account, with the connector signed in to GitHub as `shahed-p79`.** Changes IMPLEMENTATION-PLAN S5 ("a second Claude account"). Why: GitHub decides access by the GitHub account, and a second Claude account needs a paid plan. Seen: every read of `brain-finance` got 404 and it was missing from repository search; `brain-company` (reader) was readable; `/sync` on it was refused with 403 at branch creation. Closes the S5 VERIFY in SPEC 5.2.
- **A bundle missing from the connector app gives the same 404 as one you can't read.** So the refusal names all three causes and sends the person to the admin.
- **A stub is plain markdown with no frontmatter:** original, link or "not kept", received, then the text used. Extends SPEC 7.3. Why: it can never be taken for a page.
- **A link always becomes a stub.** Claude opens it only if the person asks; otherwise the person pastes the text.
- **Contradictions on `none` bundles get three fixed choices:** the source is right, the page is right, or keep both. The choice goes in the pull request description.
- **On `none` bundles, skills check their own pages before merging and don't wait for CI.** Local mode runs `brain_check.py --base origin/main` before pushing. Why: the merge comes before CI finishes. Every `brain-check` run in S5 passed.
- **`/sync` and `/query` list `memory/` as well as reading the index.** Why: the index is rebuilt a minute or two after each merge.
- **Undo compares each restored page's SHA with the parent's, and checks the page history again on its branch just before writing.** Why: the connector can hide a final newline, and one run checked the history a turn before it branched.
- **After a redo merges, the skill closes the pull request it replaced** (`update_pull_request`, or `gh pr close`). Closing isn't deleting; the old branch stays.
- **Claude writes only what it showed.** Why: in one local run it added a fact from the person's answer that wasn't in the plan.
- **`/query` cites pages as GitHub links in chat; relative links are for inside pages.** Filing is offered only for answers from two or more pages. Until S6, `/save` says it isn't built.
- **`raw/` names use the date Claude knows; the log uses UTC.** Accepted: a file can be a day off.
- **A chat paste has no final newline.** The live check allows only that difference. Otherwise copies were exact: all 9,159 characters of the transcript through the connector, and byte for byte in local mode.
- **Verified in S5:** squash merges without a set title give `<title> (#n)`, through the connector and with `gh pr merge --squash`. Undo after a later edit stops and leaves `main` alone (SPEC 8).
- **The S5 harness drives headless Claude Code.** In connector mode it never passes `--tools` (that drops every MCP server) and sets `MCP_CONNECTION_NONBLOCKING=false` and `CLAUDE_CODE_MCP_CONNECTOR_PREWAIT_MS` (otherwise a resumed turn starts before the connector is back). Saved runs have local paths scrubbed.
- **`test_live_sync.py` reads `BRAIN_TEST_BUNDLES`, not `BRAIN_TEST_MANIFEST`.** Changes SPEC 9. Read-only, test orgs only.
- **Proposed: acceptance test 4 should read "both land, the second after a redo if they touch the same lines".** Two parallel edits to one line must clash.
- **Not tested in S5:** the desktop app (O10); `review: required` (step T); approving someone else's pull request (step T); a source too long to copy through the connector; an original uploaded to `raw/` on GitHub's website; the pilots' Claude plans.

## 2026-12-01

- **S4 done.** Three rehearsals in `tests/rehearsals/`, saved from the third attempt. The fact sheets never changed. Times are estimates (reading at 200 words a minute, typing at 40), and the whiteboard photo is synthetic.
- **The 30-person agency is over 15 minutes by the estimate (19.8), and this is accepted** (decided by Shahed). Why: most of it is the admin's own typing, about 10 minutes, not Claude. It gets a real timing with people in S7, and a test allows up to 25 minutes to catch it growing.
- **`/intake` writes `brain-manifest.draft.md`** and saves it as `brain-manifest.md` only after the admin's yes. Changes SPEC 7.1. Why: `/setup` must never find an unapproved manifest, and a re-run mustn't overwrite an approved one.
- **While review is locked, `/intake` doesn't ask about review.** It explains once, in full, what isn't enforced, even for a company of one. Asked for review, it offers "only the owner changes it" or "leave the bundle out", and never suggests upgrading. It never writes a `deputy`, because a deputy gets Write. Settles the conflict between REQUIREMENTS 5.2 and 6.3. A test fails if `REVIEW_READY` changes and `/intake` doesn't.
- **A `staff` group replaces `everyone` when anyone listed is from outside the company.** Why: `everyone` means every listed person, so one freelancer could read every `everyone` bundle.
- **`/intake` never guesses a username, never writes a stand-in, and always reads the usernames back.** Why: `/setup` checks only that a username exists, not whose it is. The agency rehearsal caught a planted typo this way.
- **`/intake` writes the full reader and contributor lists,** so the validator adds nothing the admin didn't approve.
- **`/intake` keeps messages to about 80 words** and asks for the organization and the admin together. The read-back, the approval table and the warning about what isn't enforced are exempt. Why: in the first agency run, reading took 12 of its 25 minutes.
- **Without a shell or PyYAML, `/intake` checks the manifest by hand and says so.** Extends SPEC 7.1. Proven in the bakery rehearsal. The admin deletes the leftover draft themselves.
- **Re-runs start from the existing manifest and never change a slug.** Why: a new slug makes a new repository, and the old one keeps its readers. Not rehearsed.
- **Example and test usernames use the `name_10x_test` form.** Why: they shouldn't reach a real person if copied. This is believed impossible on GitHub but not verified. Cost: interviewers sometimes question the underscore.
- **Rehearsals run in headless Claude Code with no MCP servers, and `gh`, `git`, `curl` and `wget` blocked.** Claude Code runs read-only `git` commands without asking, so the blocks are needed.
- **S3, Free part, done.** Live on `10x-test-co` (Free). `brain-training` matched its plan exactly: ten operations, none besides. A second plan shows only `keep`, with no operations.
- **Build to the pilot on Free first; the Team org comes after** (decided by Shahed). Splits the "done when" of S3, S5 and S7; the rest is step T. Why: a Free pilot needs only `review: none`. Cost: review stays unproven, and turning it on later may need a new repository.
- **`review: required` is locked** (`REVIEW_READY`), on every plan and with no switch outside the code. Why: it is built but not proven.
- **O1 settled: `/setup` sets the base permission to `none`,** behind `--set-base-permission none`. Seen live: a plain member could read every repo, and couldn't afterwards. Why a flag: it covers the org's other repos. Limit: owners always read everything. Rejected: leaving it to the admin.
- **O3 settled: `required` bundles need a `deputy`.** Adds a manifest field. Why: nobody can approve their own pull request. Live proof in step T. Rejected: the admin as second code owner (no help when the admin is the owner).
- **O4 settled: an old owner leaves the teams in the same run,** shown as `narrow`. Verified live, both ways.
- **O6 settled: `version: 1` is required.**
- **Owners get Write through the contributors team, not Maintain.** Changes REQUIREMENTS 6.2. Why: [Maintain can configure Pages](https://docs.github.com/en/organizations/managing-user-access-to-your-organizations-repositories/managing-repository-roles/repository-roles-for-an-organization), so an owner might publish a private bundle. GitHub accepts a team-only owner in CODEOWNERS (verified); that their approval counts is step T.
- **Teams are `secret`.** Changes SPEC 5.2 (`closed`). Why: seen live, a reader of one bundle saw every bundle's name, member counts and links to the member lists. Verified from a member's browser. Cost: people can't look up who else is on a bundle they aren't in.
- **Every operation has a line in the plan, and `plan` stops if a group with no shown change has one.** Why: found live. Before the fix, applies made changes no line named: 2 bundle-list commits, 8 new teams, 2 rewrites of `CLAUDE.md`. None gave anyone access the plan didn't show. Limit: the guard works per group.
- **The base permission line names every other repo and every member who isn't an owner.** Why: found live. The first version skipped every `brain-` name and hid `brain-test`.
- **A `narrow` line for an organization owner says they still have access.** Why: otherwise the line isn't true.
- **Access given by hand is removed as `narrow`;** organization owners are left alone. Why: the manifest is the only source of truth.
- **`brain-admin` keeps `setup-bundles.json`,** every bundle ever made. Why: a bundle taken out of the manifest would be reported once and then forgotten, with its access still open.
- **Turning review on commits file changes before the gate goes up, and stops on hidden workflows.** Why: behind the gate the admin would be the author, and a workflow pushed earlier could get past review.
- **Without an active code owner, only the owner and deputy keep Write on `required` bundles.** Why: CODEOWNERS ignores people who haven't joined (verified: "Unknown owner").
- **Removed or loosened protection is disabled, never deleted.**
- **Review rules the spec left out:** stale approvals are dismissed, and `brain-check` counts only from the Actions app. Why: otherwise an approved pull request can be changed before merging, and [anyone with write can set a status](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets).
- **Manifest details the spec left open:** the admin counts as a person; `admin` is a reserved slug; handles ignore case; `everyone` can't contribute; length limits (SPEC 4.3); a key written twice is an error.
- **`fake_gh.py` keeps state** and fails on any call it doesn't know. Changes SPEC 9 ("replays responses"). Why: re-runs and interrupted runs can't be tested otherwise. Tests call it in-process; one end-to-end test runs it as a program.
- **Live tests are read-only and refuse any org but the two test orgs.** Changes SPEC 9.
- **Verified in S3 (SPEC 5.2):** new repos must be added by hand to a connector app set to selected repos; one invitation covers all a person's teams, gives no access until accepted, and takes a seat at once; the admin is removed from a team they create; the three P3 states (outside the org, in it with no bundles, reader of one); Free refuses rulesets on private repos.
- **Not tested in S3:** the connector as a non-reader (S5, needs a second Claude account); everything on Team (step T), with rulesets and review proven only against the fake; an org with many members, an expired invitation, archiving, or a failed run on real GitHub; Windows; an admin other than the plugin's author.

## 2026-11-30

- **S2 done.** Verified on `10x-test-co/brain-test` (Free, private, `review: none`). Not tested live: the push retry, and a check that blocks merging (S3).
- **O5 settled: bundle CI installs PyYAML 6.0.3 for Python 3.12, pinned by hash**, from `.github/brain/requirements.txt`. Why: runner images change under us (`ubuntu-latest` is already 26.04). Cost: needs PyPI; a failed index run is repaired by the next push. Rejected: the preinstalled copy, vendoring PyYAML, our own parser.
- **`log.md` is rebuilt from `main`'s history, not appended to.** Changes REQUIREMENTS 7.4 and SPEC 6.5/6.6. Why: GitHub cancels a waiting run when a third arrives (seen live); a rebuild loses nothing. Cost: a force-push on an unprotected `main` erases log lines. Needs full history; a shallow clone is refused. Rejected: `queue: max` (capped at 100, and doesn't repair failed runs).
- **On a rejected push, the indexer regenerates from the newest `main`**, up to 3 retries. Changes SPEC 6.6 ("rebase"). Why: rebasing generated files clashes.
- **`brain-check` diffs the pull request's head from its merge base.** Why: otherwise index commits on `main` are blamed on the pull request.
- **`brain-check` runs the checker and `requirements.txt` from the base commit.** Why: a change can't disarm its own check (seen live). Limit: it can still edit `brain.yml`; see O2.
- **The log names the author as git has it, never an email.** Changes SPEC 6.5 (`@samortiz`). Why: git holds no GitHub login. Cost: one person can appear under two names. Rejected: an API lookup.
- **`raw/` warnings come from history, commit by commit, in both modes.** Changes REQUIREMENTS 7.4 and SPEC 6.6. Why: a range can miss an edit, hide one later reverted, or lose old warnings when the mode changes. `--range` stays for manual use.
- **`brain-check` runs in both modes.** Changes REQUIREMENTS 7.4. It blocks merging only where a ruleset exists.
- **Faults on changed pages are errors; on other pages, warnings.** File names are always a warning. The indexer lists a broken page and never stops.
- **Checker details the spec left open:** wiki links, links out of the bundle, and symlinked pages are faults; `index.md` and `log.md` can't be sources; unknown frontmatter fields are allowed.
- **Log details the spec left open:** dates are UTC; unknown prefixes are logged as `other`; deleted pages are counted; a title links to a source only when a `sync` adds one; only bot commits touching nothing but the generated files are hidden.
- **Template blanks:** `{{name}}` is plain text, `{{name_yaml}}` a quoted YAML string. S3 reuses both.
- **Verified in S2:** `permissions: contents: write` on a job lifts a read-only default. On a private Free repo, squash only, squash title from the pull request, and branch deletion after a squash merge all work (the first VERIFY in SPEC 5.2).
- **S1 result: conditional go for the connector** (decided by Shahed). Text bundles work if every write goes through a branch and a squash-merged pull request. Binary files don't, which triggered the stop rule and D1 below. Evidence: `spikes/S1-connector.md`. Approving someone else's pull request is untested and moves to S5. Rejected: a session with a shell as the main surface (untested, and staff would depend on it), a proxy server (SPEC 2.6), waiting for a fix.
- **D1. Binary sources become text stubs.** Reopens REQUIREMENTS 7.1 ("exactly as received"). Why: the connector's write tools take text only. Cost: the original stays outside the bundle and GitHub doesn't control access to it. Originals that must be kept go up through GitHub's website (untested).
- **D2. `none` bundles use a branch and an immediate squash merge.** Reopens REQUIREMENTS 6.4 and SPEC 7 ("commit straight to `main`"). Why: S1 lost an edit by writing to `main`; git refused the same clash through a branch. Still no reviewer and no paid plan. Cost: more calls per save. Rejected: re-reading just before writing, which narrows the gap but doesn't close it.
- **D3. Undo restores pages and leaves the source.** Reopens "one-step undo because every change is one commit" (REQUIREMENTS 6.4). Why: the connector can't edit and delete in one commit, and nothing may remove a `raw/` file. Undo stops if a page was edited since, because restoring it whole would wipe that edit. A source left over is listed in `memory/skipped-sources.md` if the person doesn't want it. Rejected: letting undo delete from `raw/`.
- **D4. Pilot setup is acceptable:** the admin installs Anthropic's connector app, each person connects, and skills retry once on `-32020`. Cost: every new repo has to be added to the app, and the header error is a bug we don't control.
- **`/setup` sets squash merge only, squash title from the pull request, and deletes merged branches.** Why: it keeps one change as one commit, dates a page at its merge, and the connector has no tool to delete a branch. VERIFY in S3.
- **S1 also tests stale writes and undo** (SPEC 8 i and j). Why: on `none` bundles a whole page is written back to `main`, so a change made after the read could be lost (REQUIREMENTS 9.1); and REQUIREMENTS 6.4 promises one-step undo, but the connector lists no revert tool. The S1 stop rule doesn't cover these two: a failure is recorded and brought back for a decision, because a skill may be able to work around it. Rejected: finding out in S5.
- **S1 also tests binary files, approving and merging pull requests, and git history** (SPEC 8 f to h). Why: S5 syncs a PDF, owners review and merge through Claude, and `/health-check` reads page age from history. Without them S1 could pass and the editing surface still fail. Rejected: finding out in S5 and S6.
- **S0 has layout tests.** Why: `pytest` exits with an error when it finds no tests; they also guard the byte-identical copies and matching versions. Rejected: an empty suite.
- **Live tests are off by default;** `pytest -m live` turns them on. Why: a plain `pytest` run must never touch a real org.
- **Dev dependencies use `[dependency-groups]`** (pip 25.1+ or `uv pip`). Why: the repo isn't a Python package. Rejected: an installable package with extras.
- **Plugin CI runs Python 3.10 and 3.12.** Why: 3.10 is the stated minimum; 3.12 is the local development version.
- **The `pyproject.toml` version moves with `plugin.json` and `VERSION`.** Extends SPEC 10; a test checks it.
- **The plugin repo lives at `Parallel79/10x-brain`.** Decided by Shahed.
- **Verified in S0 (SPEC 3):** the plugin installs and lists all seven skills each time. Complete. The repo was private throughout.
  - Claude Code 2.1.332: from a local path, from the repo URL on a branch, and from the repo URL on `main`.
  - Claude desktop app: added as a marketplace from the GitHub link, v0.1.0 (Shahed, with a screenshot). Checks the listing only: the skills are placeholders, and running the plugin's scripts from the app is untested.
- **Teams per bundle, not per manifest group.** `/setup` creates `brain-<slug>-readers` and `brain-<slug>-contributors`. Why: one bundle's audience change can never affect another, and the plan stays readable. Rejected: mapping manifest groups to org teams.
- **Index/log CI code is vendored into each bundle** (`.github/brain/`), refreshed by `/setup`. Why: a bundle keeps working if the plugin repo disappears. Rejected: a reusable workflow from the public plugin repo (one fix point, but a runtime dependency on our repo).
- **Scripts do GitHub changes; skills never improvise them.** Plan-then-apply with a plan hash. Why: permissions are the product; they must be predictable and reviewable.

## 2026-11-29

- **Start from a blank project.** The earlier `10x` codebase and plans stay as reference only. Why: the earlier approach encoded too many assumptions.
- **Scope rule: only what every company needs.** Taxonomies, templates, page types, rhythms and function agents are out until a pilot asks.
- **Access by storage is mandatory; owner review is per bundle** (`review: none | required`). Why: a small studio shouldn't need review or a paid GitHub plan. `required` needs GitHub Team for rulesets on private repos.
- **Repo layout follows the LLM-wiki convention:** `raw/` (sources, read-only to skills) and `memory/` (everything produced), plus `CLAUDE.md` and `memory.md`. `index.md` and `log.md` live in `memory/`.
- **Query answers worth keeping are filed into `memory/` via `/save`**, never into `raw/`. Why: re-ingesting derived answers would launder unreviewed claims as sources.
- **One change per source** in `/sync`. Index and log are generated after merge so parallel changes don't conflict.
- **Skills live in the plugin, not in bundle repos.** Bundle `CLAUDE.md` is a thin pointer.
- **Four bundle skills only:** `/sync`, `/query`, `/save`, `/health-check`. No Chief of Staff skills, no agents beyond `/setup`, no schedules.
- **Intake writes a manifest; setup applies it.** Why: bundles get adjusted after a workshop; repo creation is hard to undo.
- **Editing surface for the MVP: Claude plus the GitHub connector.** Nobody needs git or GitHub's UI. Gated by spike S1.
