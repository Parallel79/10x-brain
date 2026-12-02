# 10x Brain MVP: Requirements

**Product:** The 10x Brain, by Parallel79°
**Plugin name:** `10x-brain`
**Owner:** Shahed Khalili
**Status:** Draft v1, 2026-11-30. A blank project. Nothing is carried over from the earlier `10x` codebase or its `planning/`, `planning-v2/` and `planning-v3/` folders, which stay as reference only.
**Companion docs:** `SPEC.md` (how), `IMPLEMENTATION-PLAN.md` (order), `DECISIONS.md` (why).
**First pilots:** two small studios. Names and contacts are in the pilot brief, outside this repository.

---

## 1. Purpose

Turn the outcome of a one-session workshop (a company's knowledge bundles, who owns each, who may read each) into a working company Brain: one private GitHub repository per bundle, each a small LLM-wiki in Open Knowledge Format, run by four skills.

The MVP proves one thing: a company can define its bundles in a workshop, have them created the same day, and keep them true, with access enforced by the repository host rather than by instructions. Owner review of changes is available per bundle, not mandatory.

## 2. Scope rule

Build only what every company needs. Anything that encodes a guess about how a particular company works (zone taxonomies, department templates, page types, rhythms, function agents) is out until a pilot asks for it. When in doubt, leave it out and write it down in section 11.

The one exception is access by storage (section 6). Who can read a bundle is enforced by the repository host, on every plan, for every bundle. That is the product, not an opinion, so it is in.

Owner review is a per-bundle choice (section 6.4). A yoga studio with one person maintaining its knowledge doesn't need it, and shouldn't need a paid GitHub plan to get started.

## 3. Users

| User | What they do in the MVP |
|---|---|
| Facilitator (Shahed) | Runs the workshop, drives `/intake` with the admin. |
| Brain admin | One named person per company. Approves the manifest, runs `/setup`, owns the GitHub organization. |
| Bundle owner | One named person per bundle. Accountable for keeping it true. On bundles with review on, approves every change. |
| Contributor | Adds sources and saves knowledge to bundles they may write to. |
| Reader | Queries bundles they may read. |

Everyone works through Claude. Nobody is expected to use git, GitHub's web interface or an editor (section 8).

## 4. Components

The plugin has two admin skills and four bundle skills. Skills live in the plugin, not in the bundle repositories.

| Skill | Who | Purpose |
|---|---|---|
| `/intake` | Facilitator + admin | Interview that captures bundles, owners, access and review cadence. Writes `brain-manifest.md`. Creates nothing on GitHub. |
| `/setup` | Admin | Reads the approved manifest and creates or updates the repositories, teams, permissions and scaffolding. Re-runnable. |
| `/sync` | Contributor | Takes a new source, adds it to `raw/`, compiles it into `memory/`. One change per source: a pull request the owner approves (review on), or one merged straight away (review off). |
| `/query` | Reader | Answers from one bundle's `memory/`, citing pages. Offers to file a worthwhile answer via `/save`. |
| `/save` | Contributor | Files knowledge from the conversation (decisions, facts, a query answer) into `memory/`. |
| `/health-check` | Owner | Finds stale, broken or inconsistent pages. Reports in chat; applies safe mechanical fixes as one change. |

No other agents, schedules or triggers in the MVP.

## 5. Intake and manifest

### 5.1 `/intake`

- Conducts a short interview, one question at a time, mirroring the workshop exercise: where knowledge lives today, how it groups by function, who may read each group, one owner per group, how often each must be reviewed.
- Applies the split rule: if two groups need different readers, they are two bundles.
- Defaults to the narrowest audience when the admin is unsure.
- Accepts a pasted or photographed whiteboard capture as input and asks only about what is missing.
- Output: one file, `brain-manifest.md`, shown to the admin for approval. `/intake` never calls GitHub.

### 5.2 `brain-manifest.md`

Markdown with a YAML block. The single source of truth for `/setup`. Lives in the admin's working folder and, once setup runs, in a small private admin repository (`brain-admin`) so every change to bundles and access is itself reviewed and versioned.

```yaml
version: 1
company: Example Co
github_org: example-co
admin: { name: Dana Lee, github: danalee }
people:
  - { name: Sam Ortiz, github: samortiz, email: sam@example.co }
bundles:
  - slug: company
    title: Company
    description: Mission, strategy, how we work. For everyone.
    owner: danalee
    readers: [everyone]          # team names or github handles
    contributors: [leadership]
    review_every: 6 months
    review: none                 # none | required (section 6.4)
  - slug: finance
    title: Finance
    description: Pricing, budgets, contracts.
    owner: samortiz
    readers: [samortiz, danalee]
    contributors: [samortiz]
    review_every: 3 months
    review: required
    deputy: danalee              # approves what the owner writes
groups:
  leadership: [danalee]          # "everyone" is built in: all people with a GitHub handle
```

Requirements:
- Every bundle has exactly one owner, a description, at least one reader and a review cadence.
- The owner is always a contributor and a reader. Contributors are always readers. The admin counts as one of the people.
- A bundle with `review: required` also names a **deputy**, someone other than the owner, because GitHub doesn't let anyone approve their own change. The deputy is a contributor.
- `version` is 1.
- Slugs are lowercase, hyphenated and unique. `admin` is reserved. Repository name is `brain-<slug>`.
- `review` is `none` or `required`. `/intake` asks per bundle and recommends `required` only when the bundle has contributors other than its owner and the content would hurt if wrong (pricing, policies, contracts). Otherwise it recommends `none`.
- `/intake` validates these rules before showing the manifest.

## 6. Setup and enforcement

### 6.1 How `/setup` works

- The LLM reads the manifest and calls a **deterministic script** shipped in the plugin. The script does all GitHub changes; the model never improvises API calls.
- The script runs with the admin's own GitHub credentials (`gh` CLI login or a token the admin provides at run time). No shared Parallel79° credential, no stored secret.
- Every run starts with a **plan**: what will be created, changed or left alone, shown to the admin in plain words. Nothing changes until the admin confirms.
- Idempotent: re-running with an unchanged manifest changes nothing. Running with an edited manifest applies only the difference.
- Never deletes a repository. A bundle removed from the manifest is reported, archived only on the admin's explicit confirmation, and never deleted.
- Never widens access without the plan stating it explicitly as a widening. Every change it makes has a line in the plan.
- Sets the organization's base permission to `none`, because otherwise every member can open every bundle. It covers the organization's other repositories too, so the plan names them and it needs its own yes.

### 6.2 What `/setup` creates per bundle

- A **private** repository `brain-<slug>` in the company's organization.
- Two GitHub teams per bundle (readers with Read, contributors with Write), filled from the manifest. The owner gets Write, through the contributors team; the admin keeps Admin. Teams are hidden from members who aren't in them, so bundle names don't leak. See SPEC 5.2.
- `.github/CODEOWNERS` naming the bundle owner, and the deputy if there is one, for everything.
- For bundles with `review: required` only: branch protection (or a ruleset) on `main`: pull request required, one approval from a code owner required, no direct pushes, applies to admins too.
- The scaffold (section 7), committed as the first commit.

### 6.3 GitHub plan

- Private repositories, teams and team permissions work on GitHub's free organization plan. Access by storage needs no paid plan.
- Branch protection on private repositories needs a paid plan (Team or higher). So `review: required` needs one; `review: none` doesn't.
- `/setup` checks the organization's plan. If any bundle requires review and the plan is Free, it stops and offers two choices in plain words: upgrade, or switch those bundles to `review: none`. It never silently drops protection.
- **Locked for now:** until the Team tests pass (IMPLEMENTATION-PLAN, step T), `/setup` refuses `review: required` on every plan, and `/intake` doesn't offer it.
- **What Free doesn't enforce:** who may read and write each bundle is enforced. How a change is made isn't. Anyone with Write can change `main` directly, force-push (which can erase log lines), edit `raw/` or change the workflow. Companies must be told, and should give Write to few people.

### 6.4 Review on or off

| | `review: required` | `review: none` |
|---|---|---|
| How a change lands | Pull request; owner approves and squash-merges (the deputy does it for the owner's own changes) | Pull request, squash-merged straight away by the same person. Nobody reviews it. |
| Before writing, the skill shows the person | The pages it will change | The pages it will change, and asks to confirm |
| Contradictions with existing pages | Listed in the pull request description | Shown to the person, who decides before the change is written |
| Raw immutability | Enforced by CI on the pull request | Skills never edit `raw/`; `/health-check` flags any edit after the fact |
| Undo | Before merge: decline the pull request. After: same as review off | One new change that restores the pages. The source stays in `raw/`. Refused if a page was edited since (SPEC 7) |
| Plan needed | GitHub Team or higher | Free |

Switching a bundle between modes is a manifest edit plus a `/setup` re-run. Moving to `required` is a tightening and needs no extra confirmation, but stops if a branch, tag or workflow could get past review (whether it is safe in place is tested in step T); moving to `none` is shown in the plan as a loosening, and the rules are kept, switched off.

## 7. Bundle repository layout

Follows the common LLM-wiki convention: `raw/` holds sources, `memory/` holds the compiled wiki.

```
brain-<slug>/
├── CLAUDE.md          # thin: what this bundle is, its owner, and "use the 10x-brain plugin skills"
├── memory.md          # the bundle's front page: title, description, owner, readers, review cadence
├── raw/               # sources, as they arrived
├── memory/            # the wiki: pages written by the skills
│   ├── index.md       # generated catalog, one line per page
│   └── log.md         # generated change log, newest first
└── .github/
    ├── CODEOWNERS
    ├── workflows/brain.yml
    └── brain/        # vendored check and index scripts (SPEC 6)
```

### 7.1 `raw/`

- Holds text sources exactly as received: notes, transcripts, exports.
- Other sources (PDF, Office files, images, audio) are kept as a short `.md` stub: the text that was used, and a link to where the original lives. The connector can't carry binary files (S1). A company that must keep an original in the bundle can upload it through GitHub's website; `/sync` then treats it as pending. GitHub doesn't control who can open a linked original.
- **Read-only to the skills.** A skill may add a new file to `raw/` only when a person hands it a source in `/sync`. No skill ever edits, renames or deletes an existing file in `raw/`.
- The CI check (section 7.4) fails any pull request that modifies or deletes an existing `raw/` file.
- Size cap: files over 25 MB are not committed. `/sync` instead adds a short `.md` stub in `raw/` with the link to where the file lives, and compiles from the content the person provides.

### 7.2 `memory/`

- Everything the skills produce lands here: through a pull request squash-merged into a single commit per change, in both review modes.
- Subfolders are allowed but not prescribed. The skills create them as content needs them; the MVP ships no folder template.
- `index.md` and `log.md` are **generated, never hand-edited**. Changes from the skills do not touch them, so parallel changes don't conflict.

### 7.3 Page format (OKF v0.2)

Every page in `memory/` except `index.md` and `log.md` opens with:

```yaml
---
type: reference            # required by OKF; free text in the MVP, no fixed list
title: ""
description: ""           # one sentence; the index is built from it
sources:                  # raw/ paths, or session:YYYY-MM-DD
  - raw/2026-12-03-pricing-call.md
origin: sync              # sync | save | query
generated: { by: "/sync", at: "2026-12-03" }
---
```

- Every factual claim must trace to an entry in `sources`. `/save` uses `session:<date>` when the knowledge came from a conversation.
- `origin: query` marks a filed answer. Its `sources` list the `memory/` pages it was built from.
- Links between pages are relative markdown links.

### 7.4 CI workflow (`brain.yml`)

Deterministic, no model calls. Shipped in the scaffold.
- **On pull request** (both modes; it blocks merging only where review is on): validate frontmatter on changed pages; fail if an existing `raw/` file is modified or deleted; fail if `index.md` or `log.md` is edited by hand.
- **On every push to `main`** (both modes): rebuild `memory/index.md` from page frontmatter; rebuild `memory/log.md` from `main`'s history, one line per change (date, title, author, pages changed). In both modes, it also records any edit to an existing `raw/` file as a warning in the log for `/health-check` to raise. Committed by the workflow's bot.
- Runs within GitHub Actions' free minutes for private repositories.

## 8. Editing surface (decided for the MVP)

Everyone uses Claude with the plugin and the GitHub connector. Adding a source, saving knowledge, querying and (where review is on) reviewing all happen in conversation. The bundle owner reviews and merges through Claude, with GitHub's web view as a fallback.

Consequences:
- Every bundle skill must work **without a local clone**, through the GitHub connector (read files, create a branch, commit several files in one commit, open, list and squash-merge pull requests, read a file's history). A local clone is supported but not required.
- This is the riskiest assumption in the MVP. It is spike S1 in the implementation plan: if the connector can't do a multi-file commit and open a pull request, the editing surface is redecided before anything else is built. **Result (2026-11-30):** a conditional go; see `spikes/S1-connector.md` and `DECISIONS.md`.
- The admin installs Anthropic's connector app on the bundle repositories, and each person connects GitHub once.

## 9. Bundle skills in detail

### 9.1 `/sync`

- Input: a source the person provides (file, paste, link, or a file already in `raw/` that no page cites yet).
- **One change per source.** Review on: one pull request on branch `sync/<date>-<source-slug>`. Review off: the same, squash-merged straight away. Either way the change contains the new `raw/` file (if any) plus every `memory/` page created or changed.
- Compiling: create or update pages; never silently overwrite a contradiction (section 6.4 says where it is surfaced).
- The pull request description lists: the source, pages created, pages changed, contradictions found, anything skipped.
- Finding pending sources: a `raw/` file is pending if no page lists it in `sources` and no open pull request includes it. No separate state file. A source that is deliberately not used is listed in the `sources` of the page `memory/skipped-sources.md`, so it stops being pending.

### 9.2 `/query`

- Reads `memory/index.md` first, then only the pages it needs. Never answers from `raw/` unless the person asks to see a source.
- Every answer cites the pages it used. If the bundle doesn't know, it says so.
- Scope: one bundle per question in the MVP.
- Answers stay in the conversation. When an answer is worth keeping, `/query` offers to hand it to `/save`, which files it as a page with `origin: query`. Nothing is filed without the person saying so.

### 9.3 `/save`

- Files what was decided or learned in the current conversation into `memory/` as one change (a pull request, merged by the bundle's review mode).
- Shows the person the pages it will create or change before writing.
- Never writes to `raw/`.

### 9.4 `/health-check`

- Checks: frontmatter present and valid; every `sources` entry resolves; broken links; orphan pages; pages older than the bundle's `review_every`; contradictions between pages; pending sources (section 9.1).
- Reports in chat, grouped by severity.
- Safe, mechanical fixes (frontmatter repairs, link fixes) go in one change, by the bundle's review mode. Content changes are reported, not made.
- On bundles with review off, also reports any `raw/` edits recorded in the log.

## 10. Build order

See `IMPLEMENTATION-PLAN.md` (steps S0 to S8). Spike S1, the GitHub connector check, gates everything after it.

## 11. Acceptance tests

Tests 2 and the `required` half of 3 wait for step T. The others must pass before a pilot on Free.

1. **Access by storage.** A test user who is not a reader of `brain-finance` cannot see the repository, and a `/query` run under their account cannot read it.
2. **Review gate.** On a `review: required` bundle, no change reaches `main` without a code-owner approval, including the admin's.
3. **Raw is immutable.** On a `required` bundle, a pull request that edits an existing `raw/` file fails CI. On a `none` bundle, such an edit is logged and `/health-check` reports it.
4. **One source, one change.** Two sources synced in parallel produce two changes that both land without conflict, in either mode.
5. **Free plan works.** A company on GitHub's free organization plan, with every bundle `review: none`, gets working private bundles with enforced read access.
6. **Cited answers.** Every `/query` answer names at least one page, or says the bundle doesn't know.
7. **Re-runnable setup.** Editing one bundle's readers in the manifest and re-running `/setup` changes only that bundle's team access, and the plan says so.
8. **Portable content.** Every page is plain markdown that renders on GitHub and opens in any editor.

## 12. Out of scope for the MVP

Chief of Staff skills (`/start`, `/minutes`, `/review`, `/recenter`); any agent beyond `/setup`; schedules and triggers; zone taxonomies, department or folder templates, fixed page types; a system bundle; meeting companion logs; cross-bundle queries; a custom editing UI; repository hosts other than GitHub; Git LFS; sensitivity classification of content.

## 13. Open questions

1. Cross-bundle query: a reader with access to several bundles will want one answer across them. When, and how without leaking between bundles?
2. Personal bundles: are they just bundles with one reader, or do they need anything else?
3. Model data handling: whatever an agent reads is sent to its model provider. Confirm each pilot is on a business plan that doesn't train on their data, and write it into the pilot brief.
4. GitHub Team cost (section 6.3), only for companies that turn review on: who pays during a free pilot?
5. Review cadence enforcement beyond `/health-check` flags: is a report enough for the pilots?
6. A middle mode, "pull request but not enforced" (owner sees changes, anyone with write access can still merge). Works on Free. Left out of the MVP to keep two clear modes; add it if a pilot asks.
