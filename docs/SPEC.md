# 10x Brain MVP: Technical Spec

**Status:** Draft v1, 2026-11-30. Implements `REQUIREMENTS.md`. Where the two disagree, `REQUIREMENTS.md` wins and this file gets fixed.

Items marked **VERIFY** are assumptions about GitHub or Claude behaviour that must be confirmed in the step named before code depends on them.

---

## 1. What we are building

One open-source repository, `10x-brain`, that is a Claude plugin. It contains:

- **Skills** (plain-markdown instructions) for the six user-facing operations plus one shared conventions skill.
- **Scripts** (Python) for everything that must be deterministic: validating the manifest, planning and applying GitHub changes, checking pages, rebuilding the index and log.
- **Templates** for the bundle repository scaffold and the manifest.
- **Tests** for every script.

It produces, at each company: one private repository per bundle (`brain-<slug>`) and one private admin repository (`brain-admin`).

## 2. Principles that constrain the code

1. **The model talks, scripts act.** Anything that changes GitHub settings, permissions or protection is done by a script with a plan-then-apply flow. Skills never improvise API calls for those.
2. **Skills are portable markdown.** A `SKILL.md` body must be followable by any capable agent. Claude-specific features are optional extras, never required.
3. **Content is plain markdown in git.** No database, no vendor format. Every page renders on GitHub and opens in any editor.
4. **Access is enforced by GitHub, never by instructions.** Skills read only what the person's own credentials can read.
5. **No client names in the product.** Code, templates, tests and examples never name Parallel79's clients. Tests use the fictional `10x-test-co`.
6. **Small and boring.** Python standard library plus PyYAML. No framework, no server, no background process.

## 3. Plugin repository layout

```
10x-brain/
├── .claude-plugin/
│   ├── plugin.json                  # name: 10x-brain, version, description, author
│   └── marketplace.json             # single-plugin marketplace so it installs by repo URL
├── skills/
│   ├── brain-conventions/SKILL.md   # shared reference: layout, page format, review modes. Loaded by every other skill.
│   ├── intake/SKILL.md
│   ├── setup/SKILL.md
│   ├── sync/SKILL.md
│   ├── query/SKILL.md
│   ├── save/SKILL.md
│   └── health-check/SKILL.md
├── scripts/
│   ├── brain_manifest.py            # parse + validate brain-manifest.md
│   ├── brain_setup.py               # plan / apply against GitHub
│   ├── brain_check.py               # page + raw/ checks (also vendored into bundles)
│   └── brain_index.py               # rebuild memory/index.md and memory/log.md (also vendored)
├── templates/
│   ├── brain-manifest.example.md
│   └── bundle/                      # copied into every new bundle repo
│       ├── CLAUDE.md.tmpl
│       ├── memory.md.tmpl
│       ├── raw/.gitkeep
│       ├── memory/index.md
│       ├── memory/log.md
│       ├── .github/CODEOWNERS.tmpl
│       ├── .github/workflows/brain.yml
│       └── .github/brain/            # vendored copies of brain_check.py and brain_index.py, plus VERSION and requirements.txt
├── tests/
│   ├── fixtures/                    # manifests, sample bundles, fake GitHub API responses
│   ├── fake_gh.py                   # stand-in for the gh CLI, records calls, replays responses
│   └── test_*.py
├── docs/                            # REQUIREMENTS, SPEC, IMPLEMENTATION-PLAN, DECISIONS
├── CLAUDE.md                        # instructions for building this repo with Claude Code
├── README.md
└── LICENSE                          # MIT
```

Skill names are namespaced by the plugin in Claude (`10x-brain:sync`). In conversation and docs we call them `/intake`, `/setup`, `/sync`, `/query`, `/save`, `/health-check`.

**VERIFY (S0):** plugin installs from the repo URL in Claude Code and in the Claude desktop app, and all seven skills appear.

## 4. The manifest

### 4.1 File

`brain-manifest.md`: a short human-readable header, then one fenced `yaml` block that is the only part scripts read. Example in `templates/brain-manifest.example.md`.

### 4.2 Schema

```yaml
version: 1
company: string                    # display name
github_org: string                 # org login
admin: { name: string, github: string }
people:                            # everyone who appears anywhere below; the admin counts without being listed
  - { name: string, github: string|null, email: string|null }
groups:                            # optional named sets of people
  <group-name>: [github-handle, ...]
bundles:
  - slug: string                   # ^[a-z0-9]+(-[a-z0-9]+)*$, unique
    title: string
    description: string            # one sentence
    owner: github-handle
    readers: [group-name | github-handle | "everyone"]
    contributors: [group-name | github-handle]
    review_every: "<n> months" | "<n> weeks"
    review: none | required
    deputy: github-handle          # required when review is required; not the owner
```

`everyone` is a reserved group: the admin and all `people` with a GitHub handle. It can read, but can't be a contributor.

### 4.3 Validation rules (`brain_manifest.py validate`)

Errors (block setup):
- Missing required field; unknown field; bad slug; duplicate slug.
- `owner`, a reader or a contributor that is neither a group nor a person in `people`.
- Bundle with no readers.
- `review` not in `none | required`.
- `version` isn't 1.
- `review: required` without a deputy, or a deputy who is the owner or isn't in `people`.
- The slug `admin`; a slug over 60 characters; a title over 100 characters or a description over 200, or on more than one line.
- A handle listed twice; a group named `everyone` or like a person. Handles ignore case.

Normalisations (applied, then reported):
- Owner and deputy added to contributors and readers if missing.
- Contributors added to readers if missing.

Warnings (reported, don't block):
- A person with no GitHub handle. They get no access until one is added.

Output: JSON `{ok, errors[], warnings[], changes[], normalised_manifest}`; `changes` lists the normalisations. Exit code 0 only when `errors` is empty.

## 5. `/setup` and `brain_setup.py`

### 5.1 Interface

```
python scripts/brain_setup.py plan  --manifest brain-manifest.md [--json] [--archive <slug>]
python scripts/brain_setup.py apply --manifest brain-manifest.md --plan-hash <hash>
                                    [--set-base-permission none] [--archive <slug>]
```

- `plan` reads live state from GitHub and prints the difference as plain-language lines grouped by bundle, each tagged `create | change | widen | narrow | keep | warn`. It ends with a hash of the lines and the operations. The hash ignores the date. Permanent facts (organization owners, apps that reach every repository) are notes, not lines.
- Every operation needs a line. `plan` stops if an operation belongs to a group that shows no change.
- `apply` refuses unless `--plan-hash` matches a freshly computed plan. This guarantees the admin approved exactly what will run. It also refuses to change the base permission without `--set-base-permission none`.
- All GitHub calls go through the `gh` CLI (`gh api ...`) using the admin's own login. No tokens are stored.
- Required `gh` scopes: `repo`, `admin:org`, `workflow`. `plan` checks them and prints the exact `gh auth refresh -s ...` command if any is missing.

### 5.2 What it manages

Per company:
- The organization's base permission, set to `none`. The plan names the other repositories and the members who aren't owners.
- `brain-admin` private repo, admin-only. `setup-bundles.json` in it lists every bundle ever made, so a removed bundle is still reported. After a successful `apply`, the validated manifest is committed there with the plan text as the commit message.

Per bundle `<slug>`:

| Thing | How |
|---|---|
| Repo `brain-<slug>` | `POST /orgs/{org}/repos`, `private: true`, `auto_init: false`. Description from the manifest. Squash merge only, squash title from the pull request title, head branches deleted after merge, no forking. An existing repo is used only if it is private, not archived, not renamed, and either empty or scaffolded by `/setup`; otherwise `plan` stops. |
| Teams | Two per bundle: `brain-<slug>-readers` (permission `pull`) and `brain-<slug>-contributors` (permission `push`). Membership is the expanded manifest list. Team privacy `secret`. GitHub adds whoever creates a team, so the admin is removed unless the manifest lists them. A nested team is a `warn` and isn't made secret (GitHub refuses). Access given any other way (direct, invitation, extra team) is removed as `narrow`. |
| Owner | Write, through the contributors team. No direct access. |
| Scaffold | Rendered from `templates/bundle/`, committed as the first commit with local `git` and pushed with the admin's credentials. |
| CODEOWNERS | `* @<owner>`, plus `@<deputy>` if there is one |
| Protection (only `review: required`; **locked until step T**) | Ruleset `brain: main`: require pull request, squash only, 1 approval, code-owner review, stale approvals dismissed, status check `brain-check` from the Actions app only, block force-push and deletion. Bypass for the Actions app only, so the index workflow can push. Push ruleset `brain: ci files`: nobody but organization owners can push `.github/` on any branch (DECISIONS O2). |

Why teams per bundle rather than reusing manifest groups: the plan diff per bundle stays simple, and changing one bundle's audience can never change another's.

**VERIFY:** items marked S5 or T are still open.
- The merge settings above work on private repos on Free, and the branch is deleted after a squash merge. **VERIFIED (S2).**
- Through the connector, a person who isn't a reader of a bundle can't read it. On GitHub itself: **VERIFIED (S3)**. Through the connector: **VERIFIED (S5)**.
- A new repo has to be added to the connector app by hand when the app covers selected repositories. **VERIFIED (S3).** `apply` ends by telling the admin to check this.
- Rulesets on private repos need GitHub Team or higher. **VERIFIED (S3)** that Free refuses them; that Team allows them is **(T)**. On Free, `plan` reports the bundles that require review and stops (requirements 6.3).
- **(T)** The GitHub Actions app can be a ruleset bypass actor (integration ID believed to be 15368), so `brain.yml` can push index/log commits to a protected `main`. If not, fall back to the workflow opening an auto-merged "index" PR, and record the decision.
- Adding a non-member to a team sends an org invitation: one for all their teams. Until they accept they have no access, and CODEOWNERS reports them as unknown. `plan` lists pending invitations as `warn`. **VERIFIED (S3).**

### 5.3 Rules

- Never delete a repo or team. A bundle removed from the manifest is reported as `warn: no longer in manifest`. Archiving happens only with `apply --archive <slug>`.
- A widening (new reader, contributor or `required → none`) is tagged `widen` and listed first in the plan.
- Idempotent: `plan` on an unchanged manifest returns only `keep` lines, plus `warn` for open invitations.
- Order: base permission, repos, files, rulesets, then access is taken away, and only then given. An interrupted `apply` is finished by planning again.
- Locked: `review: required` is refused while `REVIEW_READY` is false in the code. Only step T changes it. No option or setting does.
- `required → none` disables the rulesets and never deletes them.
- Turning review on stops if any branch or tag has `.github` files that differ from `main`'s. A `required` bundle with any workflow but `brain.yml` on `main` stops the plan. File changes are committed before the gate goes up.
- On `required` bundles, while no code owner has joined, only the owner and deputy get Write.
- Owner change: the old owner leaves the teams in the same run unless the manifest still lists them. On `required` bundles they stay until the CODEOWNERS change is merged if nobody else could approve it, and the owner and deputy can't both change in one run.
- Edits to a bundle's title, description, owner, review or cadence update `memory.md`'s fields (the owner's own text is kept) and `CLAUDE.md`.
- Scaffold refresh: if the vendored files in `.github/brain/` are older than the plugin's `VERSION`, `plan` shows `change: update CI files`. On `required` bundles `apply` delivers it as a pull request; on `none` bundles as a commit.
- Every `gh` call and its result is written to `setup-log-<timestamp>.jsonl` next to the manifest, for debugging. No secrets are logged.

## 6. Bundle repository

### 6.1 Layout

```
brain-<slug>/
├── CLAUDE.md
├── memory.md
├── raw/
├── memory/
│   ├── index.md
│   └── log.md
└── .github/
    ├── CODEOWNERS
    ├── workflows/brain.yml
    └── brain/{brain_check.py, brain_index.py, requirements.txt, VERSION}
```

### 6.2 `CLAUDE.md` (template)

Short and stable. States: what this bundle is (title, description), the owner, the review mode, that `raw/` is read-only and everything produced goes in `memory/`, and that the work is done with the `10x-brain` plugin skills (`/sync`, `/query`, `/save`, `/health-check`). It contains no procedures; those live in the plugin.

### 6.3 `memory.md` (template)

The bundle's front page, also an OKF file:

```yaml
---
type: bundle
title: <title>
description: <description>
owner: <github handle>
review: none | required
review_every: <cadence>
generated: { by: "/setup", at: "<date>" }
---
```

followed by one paragraph for people: what belongs here and what doesn't. `/setup` writes it; afterwards it changes only through `/setup` or an owner edit.

### 6.4 Page format

Every `.md` under `memory/` except `index.md` and `log.md`:

```yaml
---
type: <free text, required>
title: <string, required>
description: <one sentence, required, ≤ 200 chars>
sources: [<raw/ path> | session:YYYY-MM-DD | <memory/ path>]   # required, ≥ 1
origin: sync | save | query                                     # required
generated: { by: "/sync" | "/save" | "/health-check", at: "YYYY-MM-DD" }  # required
aliases: [<string>]                                             # optional
---
```

- `origin: query` requires every `sources` entry to be a `memory/` path.
- File names: lowercase, hyphenated, `.md`. Subfolders allowed, no prescribed set.
- Links: relative markdown links only.

### 6.5 `memory/index.md` and `memory/log.md`

Generated by `brain_index.py`, never edited by skills or people.

`index.md`:
```
# <bundle title>: index
<!-- generated by brain_index.py; do not edit -->
- [Title](relative/path.md): description
```
Sorted by path. One line per page. A page whose title or description can't be read is listed by file name; the indexer never stops on it.

`log.md`: newest first, one `## YYYY-MM-DD` heading per day, one line per change:
```
- **sync** [Pricing call 2026-12-03](../raw/2026-12-03-pricing-call.md): 2 pages created, 1 changed (Sam Ortiz, #12)
```
Built from the squash commit of the merged pull request, in both review modes: kind from the title prefix (`sync:`, `save:`, `health-check:`, `undo:`), number from the `(#n)` GitHub adds to the title, author, pages changed. The author is the name git has, never an email. Rebuilt whole from `main`'s history (first parent), so it needs full history. Days are UTC.

- The title links to the first `raw/` file a `sync` adds; otherwise it is plain text. Deleted pages are counted too.
- A commit with no known prefix is logged as `other`. Only the workflow's own commits that touch nothing but the two generated files are left out.
- A change to an existing `raw/` file adds a `warn` line, in both modes, even if it was later reverted.

### 6.6 `brain.yml` workflow

- **Both jobs:** Python 3.12, with PyYAML installed from `.github/brain/requirements.txt` (exact version and hash). Checkout keeps no token.
- **Job `brain-check`, on `pull_request`, both modes:** check out the pull request's head with full history, take `brain_check.py` and `requirements.txt` from the base commit, and run `brain_check.py --base <base sha>`, which diffs from the merge base. Read-only token. Fails on: invalid frontmatter in changed pages; any modified, renamed or deleted file under `raw/`; any edit to `memory/index.md` or `memory/log.md` by anyone but the workflow; a new `raw/` file over 25 MB.
- **Job `brain-index`, on `push` to `main`:** run `brain_index.py --push`; commit `index.md` and `log.md` with message `index: <short sha>` as `github-actions[bot]`. `concurrency: brain-index` with `cancel-in-progress: false`; on push rejection, regenerate from the newest `main` and retry up to 3 times. GitHub may cancel a waiting run; the next run rebuilds everything. The job asks for `contents: write`, and only the push step gets the token. Its own commits start no new run.
- `raw/` warnings come from history when the log is rebuilt (6.5), not from the push range. `--range` is for manual use.

### 6.7 `brain_check.py`

```
brain_check.py [--base SHA | --range A..B | --all] [--raw-only] [--json]
```

Checks: frontmatter schema (6.4); `sources` entries resolve; relative links resolve; raw immutability; generated files untouched; raw file size; file names. With `--base` or `--range`, faults on changed pages are errors and on other pages warnings. File names are always a warning. `--range` checks `raw/` and the generated files commit by commit. Returns findings `{severity: error|warn, file, rule, message}`. Exit 1 on any error, 2 if the check couldn't run. `/health-check` runs it with `--all` on a clone or reads its logic from the conventions skill when only the connector is available.

## 7. Skills

Every skill opens by loading `brain-conventions`. Common rules:

- Work on exactly one bundle per run. If it isn't obvious which, ask once.
- Read only through the person's own access (GitHub connector or local clone).
- Before writing, show the person the list of files to be created or changed, with a one-line summary each, and wait for a yes.
- Every change goes: create a branch from `main` **before reading**, read and write on that branch, open a pull request. Never write directly to `main`, in either mode. Writing straight to `main` can silently lose someone else's edit (S1).
- Review mode decides who merges: `required` → the owner approves and squash-merges; `none` → the skill squash-merges straight away. Don't set a commit title, so GitHub adds `(#n)`.
- If the merge is refused because of a clash, tell the person, leave the pull request open, and offer to redo the change on a new branch. Never resolve the clash silently.
- A clean merge only means no clash in the text. Skills still look for contradictions in meaning.
- If a connector call fails with error `-32020`, retry that same call once. The server rejects it before anything runs. Report any other error.
- **Undo**, when the person asks: on a new branch, restore each page the change edited from the file at the parent commit (never from a diff), delete each page it added, and squash-merge as one change titled `undo: `. Leave its `raw/` files, and ask whether to list them in `memory/skipped-sources.md`. First check each page's history: if any later commit touched it, stop and tell the person. Undo is the only time a skill deletes a page.
- Never touch `memory/index.md` or `memory/log.md`. Never modify or delete anything in `raw/`.
- Commit message / PR title prefix: `sync: `, `save: `, `health-check: `, `undo: `.

### 7.1 `/intake`

- Inputs: conversation, optionally a whiteboard photo or pasted capture grid.
- Interview order: (1) company name and GitHub org; (2) the admin; (3) where knowledge lives today; (4) group into bundles; (5) for each bundle: readers, contributors, owner, review cadence, review mode; (6) people's GitHub handles.
- Applies the split rule and the narrowest-audience default. Recommends `review` per requirements 5.2. While review is locked it offers only `none` and says what that means.
- Writes `brain-manifest.md`, runs `brain_manifest.py validate`, fixes errors with the admin, shows the final manifest as a plain-language table. Makes no GitHub calls.
- Needs a shell to run the validator. Without one, it validates by following the rules in section 4.3 itself and says so.

### 7.2 `/setup`

- Requires a shell with `git`, `gh` and Python 3.10+. Checks all three first and explains plainly what's missing.
- Runs `plan`, shows the plan in plain language (widenings first), asks for confirmation, runs `apply --plan-hash`, reports the result and the repo links.
- While review is locked: explains that it isn't available, and edits the manifest only on the admin's say-so. After step T, on a Free org with `required` bundles: explains the two choices (upgrade or switch to `none`), edits the manifest only on the admin's say-so, and re-plans.

### 7.3 `/sync`

1. Identify the source: a file the person gives, a link, pasted text, or a pending `raw/` file (pending = not in any page's `sources` and not in any open `sync:` PR).
2. If new: choose the `raw/` path `raw/YYYY-MM-DD-<slug>.<ext>`. Over 25 MB, or not plain text (PDF, Office, image, audio): write a `.md` stub instead, holding the text used and the link. If there is no link, say the original won't be kept and ask before going on.
3. Read `memory/index.md`, then the pages the source touches.
4. Draft changes: new pages and edits, each with `sources` including the raw path. Detect contradictions with existing pages.
5. Show the plan (files, summaries, contradictions). On `none` bundles, the person resolves each contradiction now. On `required` bundles, contradictions go in the PR description.
6. Write one change on branch `sync/YYYY-MM-DD-<source-slug>` (created before step 3) with a PR, and deliver it by review mode. The PR description lists source, pages created, pages changed, contradictions, skipped.

### 7.4 `/query`

- Read `memory.md`, then `memory/index.md`, then only the needed pages. Do not read `raw/` unless asked to show a source.
- Answer with citations as relative links to pages. If the bundle doesn't cover it, say so plainly and suggest what source would.
- Offer filing only for answers that synthesise two or more pages. On yes, hand off to `/save` with the answer and its cited pages.

### 7.5 `/save`

- Collect what was decided or learned in this conversation that belongs in this bundle. Skip anything that's already in a page.
- Draft pages with `origin: save` (`sources: session:<date>` plus any pages relied on) or `origin: query` (sources = the cited pages).
- Show, confirm, write one change.

### 7.6 `/health-check`

- Run all checks in 6.7 plus: pages whose last change is older than the bundle's `review_every` (from git history); orphan pages (no inbound links and not in a source's pages); contradictions between pages (model judgement, reported as `warn`); pending sources; on `none` bundles, `raw/` warnings from the log.
- Report grouped by severity, in plain language, with links.
- Offer one change with mechanical fixes only (frontmatter repairs, broken relative links where the target is unambiguous). Never edits content.

## 8. Editing surface

All bundle skills must work in two modes, detected at the start of each run:

| Mode | When | Reads | Writes |
|---|---|---|---|
| Connector | Claude with the GitHub connector, whether or not there is also a shell | Connector file reads | Connector: create branch, commit files, open PR, squash-merge |
| Local | A shell with `git` and `gh`, bundle cloned | Filesystem | `git` + `gh pr create` |

The GitHub connector is GitHub's MCP server added as a custom connector (`https://api.githubcopilot.com/mcp/`), with Anthropic's `claude-github-mcp-connector` app installed on the bundle repos. Claude's built-in GitHub connection is not enough.

**VERIFIED (S1, 2026-11-30; results in `spikes/S1-connector.md`):** (a) to (e), (h) and merging pass. (f) fails: binary files use the stub in 7.3. (i) and (j) fail on `main` and pass through a branch, as in section 7. Undo after a later edit: **VERIFIED (S5)**, the skill stops. Approving someone else's pull request moves to step T; the desktop app is deferred (DECISIONS O10). What was checked: the GitHub connector can (a) create a branch, (b) commit several files in one commit, (c) open a pull request, (d) list open PRs with their files, (e) commit directly to `main` on an unprotected repo, (f) commit a binary file (a PDF) unchanged, (g) approve and merge a pull request, (h) read the commit history of a file, (i) avoid silently overwriting a page that changed after it was read, (j) undo one change as one commit.

## 9. Testing

- `pytest`, standard library `unittest.mock` where needed, no network in unit tests.
- `fake_gh.py` replaces the `gh` binary on `PATH` in tests: serves fixture responses, records every call, fails on unexpected calls.
- Fixtures: three manifests (valid, invalid, edited), one sample bundle with deliberate faults.
- Live tests (`pytest -m live`) run only when `BRAIN_TEST_ORG` is set; they are read-only, need `BRAIN_TEST_MANIFEST` too, and refuse any org but the two test orgs.
- The plugin repo's own CI runs unit tests and checks that `templates/bundle/.github/brain/*.py` are byte-identical to `scripts/`.

## 10. Versioning

- `plugin.json` version and `templates/bundle/.github/brain/VERSION` move together, semver, starting at `0.1.0`.
- A bundle records the version it was scaffolded with in `.github/brain/VERSION`.
