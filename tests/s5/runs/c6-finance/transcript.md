# S5 run: c6-finance

Fictional company. Claude ran in a fresh headless Claude Code session with this plugin, in connector mode. Model: claude-opus-5-5. The person was played by Claude Code from the test plan. Tool calls are shown in brief; `github:` is the GitHub connector.

## Turn 1 (31.9 s)

**Person:**

> /10x-brain:sync In the finance bundle (10x-test-co/brain-finance), please undo the off-peak day pass sync. Tom says that pass isn't happening after all.

**Claude:**

> `Skill: 10x-brain:brain-conventions`
> `ToolSearch: {"query": "select:mcp__claude_ai_GitHub_Direct__get_file_contents,mcp__claude_ai_GitHub_Direct__search_pull_requests,mcp__claude_ai_GitHub_Direct__list_pull_requests,mcp__claude_ai_GitHub_Direct__pull`
> `github:get_file_contents: {"owner": "10x-test-co", "repo": "brain-finance", "path": "memory.md"}`
> `github:search_pull_requests: {"query": "sync off-peak is:merged", "owner": "10x-test-co", "repo": "brain-finance", "fields": ["number", "title", "created_at", "closed_at", "html_url", "body"]}` (error)
> `github:list_pull_requests: {"owner": "10x-test-co", "repo": "brain-finance", "state": "all", "perPage": 30, "fields": ["number", "title", "state", "merged", "merged_at", "html_url", "head"]}`
> `github:pull_request_read: {"method": "get", "owner": "10x-test-co", "repo": "brain-finance", "pullNumber": 6}`
> `github:pull_request_read: {"method": "get_files", "owner": "10x-test-co", "repo": "brain-finance", "pullNumber": 6}`
> `github:list_commits: {"owner": "10x-test-co", "repo": "brain-finance", "sha": "main", "path": "memory/prices-2027.md", "perPage": 10, "fields": ["sha", "commit"]}`
> `github:get_commit: {"owner": "10x-test-co", "repo": "brain-finance", "sha": "faa60623d28ae785498c4e262b7f23651898f1de"}`

Found it: PR #6, "sync: Off-peak day pass note". Now I'm checking whether anything changed that page after it was merged.

I found the change to undo. Please check it's the right one before I start.

**PR #6, "sync: Off-peak day pass note"**: https://github.com/10x-test-co/brain-finance/pull/6
- **Merged:** 2 December 2026 (UTC)
- **Source:** `raw/2026-12-01-off-peak-day-pass-note.md`, Tom Becker's note of 6 December 2026
- **Page it changed:** `memory/prices-2027.md`. It added:
  - the off-peak day pass row: $14 from 1 January 2027, weekdays only, entry before 3pm
  - a line in the intro about Tom's note
  - a line saying the note doesn't say whether the student and senior discount applies
- **Pages it created:** none

The undo is safe to do. No later change has touched `memory/prices-2027.md`. I'll put that page back exactly as it was before PR #6, so the family day pass and the $22 day pass stay. Tom's note stays in `raw/`, because sources there are never deleted.

Two questions before I go ahead:

1. **Is this the right change to undo?**
2. **Should I list Tom's note in `memory/skipped-sources.md`?** That page doesn't exist yet, so I'd create it. I'd say yes. If it isn't listed there, the note shows up as "pending" again and someone may sync it by mistake. The page would just record that the pass was dropped, as you've told me Tom said.

When you say yes, I'll make the undo as one pull request titled `undo: sync: Off-peak day pass note`. This bundle doesn't need review, so I'll merge it straight away.

## Turn 2 (53.3 s)

**Person:**

> Yes, that's the right one. And yes, list Tom's note in skipped-sources. Go ahead.

**Claude:**

> `github:list_commits: {"owner": "10x-test-co", "repo": "brain-finance", "sha": "faa60623d28ae785498c4e262b7f23651898f1de", "perPage": 2, "fields": ["sha"]}`
> `ToolSearch: {"query": "select:mcp__claude_ai_GitHub_Direct__push_files,mcp__claude_ai_GitHub_Direct__create_pull_request,mcp__claude_ai_GitHub_Direct__merge_pull_request"}`
> `github:create_branch: {"owner": "10x-test-co", "repo": "brain-finance", "branch": "undo/2026-12-01-off-peak-day-pass-note", "from_branch": "main"}`
> `github:get_file_contents: {"owner": "10x-test-co", "repo": "brain-finance", "path": "memory/prices-2027.md", "sha": "bc25af189fef4a97df3ea9ef2e3a1ab8a1c2434c"}`
> `github:get_file_contents: {"owner": "10x-test-co", "repo": "brain-finance", "path": "memory/", "ref": "refs/heads/undo/2026-12-01-off-peak-day-pass-note", "fields": ["name", "type", "sha"]}`
> `github:push_files: {"owner": "10x-test-co", "repo": "brain-finance", "branch": "undo/2026-12-01-off-peak-day-pass-note", "message": "undo: sync: Off-peak day pass note", "files": "<5058 chars>"}`
> `github:get_file_contents: {"owner": "10x-test-co", "repo": "brain-finance", "path": "memory/", "ref": "refs/heads/undo/2026-12-01-off-peak-day-pass-note", "fields": ["name", "sha"]}`
> `github:create_pull_request: {"owner": "10x-test-co", "repo": "brain-finance", "title": "undo: sync: Off-peak day pass note", "head": "undo/2026-12-01-off-peak-day-pass-note", "base": "main", "body": "<761 chars>"}`
> `github:merge_pull_request: {"owner": "10x-test-co", "repo": "brain-finance", "pullNumber": 7, "merge_method": "squash"}`

Now checking that the restored page matches the original exactly.

The SHA matches. Opening the pull request.

I've undone the off-peak day pass sync and merged it: https://github.com/10x-test-co/brain-finance/pull/7

**What changed:**
- **`memory/prices-2027.md`** is back exactly as it was before the off-peak sync. I checked that it matches the earlier version character for character. The off-peak day pass row is gone, and so are the two lines about Tom's note. The family day pass and the $22 day pass are still there.
- **`memory/skipped-sources.md`** is a new page. It lists Tom's note as deliberately not used, because Tom says the pass isn't happening. That stops it showing up as "waiting to be synced".
- **Tom's note** is still in `raw/`, unchanged, as the rules require.

I checked both pages against the bundle's rules myself. The index and the change log will catch up in a minute or two.
