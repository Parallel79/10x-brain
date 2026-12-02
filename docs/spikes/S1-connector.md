# S1: GitHub connector spike

**Status:** testing done 2026-11-30, except approving someone else's pull request. Decisions made by Shahed the same day (see `DECISIONS.md`). Test repo: `10x-test-co/s1-spike` (private, unprotected `main`, Free org).

Every "pass" below is checked on GitHub with `gh`, not taken from what the chat says.

## Conclusion

The connector handles text bundles, if every write goes through a branch and a squash-merged pull request. It can't carry PDFs or other binary files, which triggers the S1 stop rule: redecide that with Shahed before S2.

**Works:** read, branch, several files in one commit, pull request, list with files, merge, file history, commits authored by the person.

**Doesn't work:** binary files (f). Writing straight to `main` can silently lose someone's edit (i) and can't undo a change that added a file in one commit (j). Branch first, then squash, passes both as tested. Undoing a page that was edited again later is untested and needs its own check (see 3 below).

**Untested:** approving someone else's pull request (g); access limits through the connector for a person who isn't a reader (S3); pilots' Claude plans; the same tests from the desktop app.

### What this means for the spec
1. **Binary sources.** REQUIREMENTS 7.1 ("exactly as received") can't hold through the connector.
2. **`none` bundles.** SPEC 7 says one commit on `main` and no pull request. The safe route is a branch and a squash merge by the same person, with no review.
3. **Undo and `raw/`.** Undoing a `/sync` removes its source from `raw/`. The rules forbid that (REQUIREMENTS 7.1, CLAUDE.md), and `brain-check` fails a pull request that does it. Undo needs an exception, or must leave the source, which then shows as pending.
   - **Not tested: undoing a change when the page was edited again afterwards.** In 9a and 9c nothing had touched the files since. Restoring the old page whole would wipe the later edit, and branch first wouldn't catch it, because the branch starts from a `main` that already has that edit. The skill must check with `list_commits` (by `path`) that no later commit touched the file, and stop if one did. It should restore from the file at the parent commit, not from a diff.
4. **Retry.** The first connector call in a chat fails with -32020 in every chat recorded. Skills need "retry that call once on -32020".
5. **Squash titles.** Without `commit_title`, GitHub adds `(#n)` to the title, which gives `log.md` the pull request number. The prefix still reads. `undo: ` wasn't in SPEC 7's prefix list.
6. **Branches pile up.** The connector has no tool to delete a branch. `/setup` could turn on GitHub's "automatically delete head branches" (not tested).
7. **A refused merge leaves an open pull request.** Skills must tell the person and offer to redo the change on a new branch.
8. **Setup.** The admin installs Anthropic's `claude-github-mcp-connector` app on chosen repos, and each person connects. P5 and the S8 guide must say so. `/setup` creates new repos, so the app's repo list must be kept up to date.
9. **Dangerous tools.** The connector offers `delete_repository`, `create_repository`, `fork_repository` and `delete_file`. The guide should have people block the first three and keep `delete_file` on ask, because undo needs it.

## Baseline
- `main` at `47f4097`, holding only `README.md`. No pull requests.
- The `claude` GitHub App is installed on the org for all repositories. It can write contents, pull requests and workflows. Whether the connector acts through this app is not yet known.

## Results

| SPEC 8 | Operation | Result | Tool | Evidence |
|---|---|---|---|---|
| | Tool list and reading files | **pass, on retry** | `get_file_contents` | 46 tools listed, 19 marked as writing. README blob `a68fc91` and commit `47f4097` match GitHub. First call failed with -32020. |
| e, b | Two new files in one commit on `main` | **pass** | `push_files` | `0cd0eae`, one parent, 2 files, bytes exact including é, ñ, –, ✓ |
| e, b | One edit and one new file in one commit on `main` | **pass** | `push_files` | `33aa9d1`, one parent, 1 modified and 1 added, bytes exact |
| a | Create a branch | **pass** | `create_branch` | `sync/2026-11-30-test-source` at `33aa9d1` |
| b | Three files in one commit on a branch | **pass** | `push_files` | `4ba29b5`, one parent, 2 added and 1 modified, bytes exact |
| c | Open a pull request | **pass** | `create_pull_request` | #1, right base and head, description has source, created and changed |
| d | List open pull requests with their files | **pass** | `list_pull_requests`, then `pull_request_read` | Reported files match GitHub. Takes one extra call per pull request. |
| g | Approve a pull request | **untested** | `pull_request_review_write` | Own pull request: GitHub refused with `Review Can not approve your own pull request`; no review recorded. Needs a pull request from a second account. |
| g | Merge a pull request | **pass** | `merge_pull_request` | `7e1f1c5`, parents `33aa9d1` and `4ba29b5`, branch kept |
| h | Read a file's commit history | **pass** | `list_commits` | Filtered by `path`. SHAs, dates, authors and order match GitHub for both files. |
| f | Commit a small PDF unchanged | **fail** | none | Second run, file attached: the chat found no way to send the bytes and stopped. Fails by design, see prompts 6 and 7. |
| f | Commit a 200 KB PDF unchanged | **fail** | none | Second run, file attached: same answer, stopped. Fails by design, see prompts 6 and 7. |
| i | Write to a page that changed after it was read | **fail** | `push_files` | `437b7a0` landed on top of the outside edit `4dfcbc8` and removed its line. No refusal, no warning. |
| j | Undo an edit in one commit | **pass** | `get_commit`, `list_commits`, `push_files` | `666183e`, one parent, `memory/pricing.md` back to blob `461be3f` exactly |
| j | Undo an edit plus an added file in one commit | **fail** | none | Chat found no tool that edits and deletes together, and stopped. `main` unchanged at `666183e`. |
| i | Branch first, then pull request: a clash is refused | **pass** | `merge_pull_request` (squash) | PR #2 refused, `405 Pull Request has merge conflicts`. Outside edit survives on `main`; the other version is kept on the branch. |
| i | Branch first, then pull request: no clash, lands as one commit | **pass** | `push_files`, `create_pull_request`, `merge_pull_request` (squash) | `2b8026c`, one parent, 2 files, bytes exact, outside edit kept. Title became `sync: clean (#3)`. |
| j | Undo through a branch, squashed into one commit | **pass** | `create_branch`, `push_files`, `delete_file`, `create_pull_request`, `merge_pull_request` (squash) | `7737566`, one parent: `hours.md` back to blob `7107f16`, `rooms.md` removed, nothing else changed |

Test PDFs: `s1-small.pdf` sha256 `81cf787b41063171cf569d41e4c3f3ca9b645c0fbf28daa8338fa881a1fc8974`; `s1-large.pdf` sha256 `f763d6d2178f06699f8b82eba8debb02f2279bc40a914c5fd1c3f20fa8def8f5`.

## Decisions (2026-11-30)

Go with the recommendations: binary sources as text stubs; `none` bundles through a branch and squash merge; undo leaves the source and stops if a page was edited since; the pilot setup is accepted. A colleague opens the approval test later, before S5. The connector name `GitHub Direct` was typed by Shahed, so it is a custom connector. Whether a client ID was entered isn't recorded.

## Findings so far

### Attempt 1: built-in GitHub connection, Claude desktop app (2026-11-30)
- The chat had no GitHub tool that reads a file, commits, or opens a pull request. Its only repo tools were `list_repos`, `add_repo` and `register_repo_root` (server `claude-code-remote`). `list_repos` showed `s1-spike` with push access.
- The session offered a shell, with `add_repo` plus a clone as the only route in. So it wasn't a connector-only chat. It stopped, as the prompt asked. Checked with `gh`: no branch, commit or pull request was created.
- This is not a result for SPEC 8 (a) to (h). None of them was tried.
- Documented: the [built-in GitHub integration](https://support.claude.com/en/articles/10167454-using-the-github-integration) syncs file names and contents on one branch, and no commit history or pull requests. The page mentions no writing.
- Documented: GitHub's MCP server can be [added as a custom connector](https://claude.com/docs/connectors/custom/remote-mcp) at `https://api.githubcopilot.com/mcp/` with no OAuth client to register. GitHub's own [install guide](https://github.com/github/github-mcp-server/blob/main/docs/installation-guides/install-claude.md) says remote sign-in from Claude isn't supported. The two disagree, so it must be tried.
- Possible second route, not tested: `add_repo` with push access and `git` in the session's own shell.

### Attempt 2: GitHub's MCP server as a custom connector (2026-11-30)
- The Claude dialog selected "Use your own OAuth client" (marked "Detected") and asked for a client ID.
- Checked directly: the server at `https://api.githubcopilot.com/mcp/` names `https://github.com/login/oauth` as its sign-in server. Its published metadata lists no registration endpoint and no support for client metadata documents, so Claude can't register itself.
- The same metadata lists `repo`, `gist`, `write:packages` and other broad scopes. A sign-in that asks for them reaches far more than one repo.
- Next: register a GitHub App on `10x-test-co`, limited to `s1-spike`, with Contents and Pull requests write and no Workflows permission.
- Done: GitHub App `10x-test-co-claude-s1` registered and installed. Checked with `gh`: Contents write, Pull requests write, Metadata read, no Workflows. Installed on all repositories of the test org (only `s1-spike` exists), not on `Parallel79`.
- Sign-in worked. The chat reported 19 write-capable tools, including `create_branch` and `create_pull_request`. Connector name in the chat: `GitHub_Direct`.
- First repo call, `get_file_contents` on `README.md`, failed: `HTTP 400 ... header mismatch: missing Mcp-Param-repo header for parameter "repo" (error code -32020)`. Nothing was read or changed. Desktop app, model Sonnet 5.5; the kind of chat is not confirmed.
- Cause, from public reports: GitHub's server [requires `Mcp-Param-*` headers](https://github.com/github/github-mcp-server/blob/main/docs/streamable-http.md) from MCP version 2026-07-28, and the client didn't send one. Same error in claude.ai chats, [closed 2026-11-23 as no longer reproducing](https://github.com/anthropics/claude-ai-mcp/issues/1348) with no stated fix, and in [unattended Cowork tasks](https://github.com/anthropics/claude-code/issues/111395) (open). User reports, not official statements.
- Second try, claude.ai web chat in a browser: same error, reported by Shahed. The old GitHub connection was disconnected in Claude before this try, so it isn't the cause. Whether the in-chat retry was made is not recorded. Not tried: disconnecting and reconnecting the connector; an updated desktop app.
- Third try, before and after disconnecting and reconnecting (screenshots from Shahed): the same two results each time. First call: `missing Mcp-Param-owner header` (-32020). Retry of the same call: `GET https://api.github.com/repos/10x-test-co/s1-spike: 404 Not Found`. So the header error clears on a retry, and the header error alone doesn't make the connector unusable.
- The repo exists and the app is installed on it, so the 404 suggests the connector's sign-in can't see it. Same pattern in [claude-ai-mcp#920](https://github.com/anthropics/claude-ai-mcp/issues/920) (closed as duplicate of #530) and [claude-code#106635](https://github.com/anthropics/claude-code/issues/106635), where the sign-in used a separate Anthropic app, "Claude Github MCP Connector", with no repository access. Not yet confirmed that this is our case.
- Both chats also had a shell (`Bash`, and `device_bash` on the computer). They said they didn't use it.
- Likely fix for the 404: a collaborator on Anthropic's connector tracker says (2026-11-29, [#530](https://github.com/anthropics/claude-ai-mcp/issues/530)) that connecting doesn't yet prompt for the install step, and to install `https://github.com/apps/claude-github-mcp-connector` by hand. Checked with `gh`: that app is owned by `anthropics`. It can write contents, pull requests, issues, discussions and projects, and has no Workflows permission. It isn't installed on `10x-test-co`. To confirm: which app the connector signed in with.

### Attempt 3: after installing Anthropic's connector app (2026-11-30)
- `claude-github-mcp-connector` installed on `10x-test-co`, selected repositories only (checked with `gh`). Not on `Parallel79`.
- New claude.ai chat: first call failed with -32020, the identical retry read `README.md`. So the 404 was the missing install, and the connector doesn't need `10x-test-co-claude-s1`.
- The header error has come first in every attempt so far. Skills would need a "retry once on -32020" rule, or every session starts with an error.
- The list holds every tool SPEC 8 needs by name: `create_branch`, `push_files`, `create_pull_request`, `list_pull_requests`, `pull_request_read`, `pull_request_review_write`, `merge_pull_request`, `list_commits`.
- It has no revert tool (undo, REQUIREMENTS 6.4). It does have `delete_repository`, `delete_file` and `create_repository`. The app has no Administration permission, so GitHub should refuse to delete a repository; not tested, and not to be tested.

### Prompts 2 and 3 (2026-11-30)
- Checked on GitHub: no duplicate commits; author and committer are the person (`pifpof`), not a bot, so the log can name who made a change. Commits are unsigned. The activity log shows only the expected branch creations and pushes.
- The branch name with a slash works. No -32020 in these calls: so far it has hit only the first call of a chat.
- What GitHub can't show: which tool in the chat made a change. The chat reported only `GitHub_Direct` tools plus `ToolSearch`; Shahed's confirmation is pending.
- Not tested: what `push_files` does when someone else changed the same page after it was read.

### Prompts 4 and 5 (2026-11-30)
- The refusal of a self-approval is GitHub's own. It shows the approve tool reaches GitHub, and confirms the rule behind DECISIONS O3. It doesn't show that approving someone else's pull request works.
- The merge commit isn't in a file's history; the branch commit is. So a page's date is when the change was committed, not when it was approved. This affects `review_every` on `required` bundles (S6).
- Commits carry the person's GitHub commit email, and the connector shows it. Staff may want GitHub's private email setting (S8).

### Prompts 6 and 7 (2026-11-30)
- First run: the chat reported no attachment, and Shahed confirmed the files weren't attached. Nothing landed. The result rests on the tool design, read in the published source, [github-mcp-server v2.3.0](https://github.com/github/github-mcp-server/blob/v2.3.0/pkg/github/repositories.go). The hosted server's version isn't visible; the parameters the chat saw agree.
- Both write tools take content as a text string. `create_or_update_file` says not to base64-encode it, and `push_files` sends it straight into the git tree as text. Both test PDFs contain bytes that aren't valid UTF-8, so no text string can hold them. PDFs, Office files, images and audio have the same problem. No other tool in the list uploads a file.
- Read in the same source, not yet tested live: `push_files` takes no file SHA and builds on the newest commit, so it looks able to overwrite a newer page (i). Its entries must have content, so it can't delete a file (j). If the branch name doesn't exist, it creates that branch. `create_or_update_file` requires the current SHA when the file exists, but writes one file per commit.

- Second run, both PDFs attached. The chat read the parameters of both write tools, found only text strings, and stopped both times without calling either. Checked on GitHub: nothing landed. No call with PDF bytes was ever made.

### Prompt 8 (2026-11-30)
- 8a: the chat read `memory/pricing.md` at blob `f61df2c`, commit `7e1f1c5`. It noted that the reply doesn't show whether a file ends with a newline.
- Outside edit, made with `gh` after 8a: added the line "Members pay half." as a separate commit on `main`.

- 8b: `push_files` accepted the older text. "Members pay half." is gone from `main` and the reply gave no sign of it. The lost line is still in git history (`4dfcbc8`).
- On a branch with a pull request, git would compare the two versions at merge. Not tested here.

### Prompt 9 (2026-11-30)
- 9a: passes, byte for byte. The chat rebuilt the old text from the commit's diff, and said it hadn't compared the result. It checked that nothing newer had landed. It also noticed, after the fact, that its stale write had removed someone's line.
- 9b: `push_files` and `create_or_update_file` can't delete; `delete_file` removes one file in its own commit. So "every change is one commit, so undo is one step" (REQUIREMENTS 6.4) doesn't hold on `main` for a change that added a page or a source, which is most of `/sync`. `get_commit` listed what a commit changed.

### Prompt 8c (2026-11-30)
- Both branches created from `666183e` before any read; blobs `461be3f` and `b80e784` match GitHub. No -32020.
- Outside edit, made with `gh` after 8c: on `main`, "Members pay half." became "Members pay a third."

### Prompt 8d (2026-11-30)
- The clash is real: checked with GitHub's own state and with a local `git merge-tree`. Git refuses a clash on the same lines. Two edits to different parts of a page merge without a word, so contradictions in meaning still need the skill to look.
- The squash commit is dated at the merge and is in the file's history. So a page merged this way is dated at the merge, unlike with a merge commit (prompts 4 and 5).
- The squash commit is authored by the person; the committer is GitHub.
- The chat sent A1 and B1 together, which the prompt didn't rule out.

### Prompt 9c (2026-11-30)
- Checked with a tree comparison before and after: only the two intended files differ. The squash message lists both branch commits.
- `delete_file` was used on the branch only. No branch was deleted and nothing was force-pushed.

## Prompts for i and j

**8a, read.** "Read memory/pricing.md from main with the connector. Show its exact text, its blob SHA and the tool you used. Change nothing, then stop and wait for me."

Then, outside the chat, change `memory/pricing.md` on `main` with `gh`.

**8b, stale write.** "Without reading anything again, make ONE commit directly on main using push_files, so that memory/pricing.md contains the exact text you read plus a second line: Closed on Sundays. Commit message: sync: stale write. Report the full reply or error. If it is refused, do not retry or re-read." Pass: refused, or the outside change survives. Fail: the outside change is gone.

**9a, undo an edit.** "Undo the commit 'sync: stale write' in ONE new commit on main, so that every file it changed is exactly as it was in that commit's parent. Commit message: undo: stale write. Name every tool you use. Never force-push or reset. If you cannot do it in one commit, do not split it. Say so and stop."

**9b, undo an edit plus an added file.** The same for "sync: direct edit and new" (`33aa9d1`), message "undo: direct edit and new". Pass: one commit restores `memory/hours.md` and removes `memory/rooms.md`.

## Prompts for branch first (8c, 8d)

Added after i failed. Tests whether the passing tools can avoid a lost edit.

**8c, branch and read.** "Create branches sync/2026-11-30-clash and sync/2026-11-30-clean from main. Then read memory/pricing.md from the first and memory/team.md from the second. Show exact text and blob SHAs. Change nothing else, then stop and wait for me."

Then, outside the chat, change the last line of `memory/pricing.md` on `main` with `gh`.

**8d, write and merge.** On each branch, without reading `main`: one `push_files` commit, one pull request, one squash merge. `clash` adds "Closed on Sundays." to `memory/pricing.md`. `clean` adds "Lee covers Fridays." to `memory/team.md` and creates `raw/2026-11-30-clean.md`. Pass: `clash` is refused and the outside edit survives; `clean` lands as one commit on `main` and the outside edit survives.

**9c, undo through a branch.** Added after 9b failed. With `delete_file` set to ask for approval: branch from `main`, restore `memory/hours.md` with `push_files`, remove `memory/rooms.md` with `delete_file`, open a pull request, squash merge. Pass: one commit on `main` that does both and nothing else.
