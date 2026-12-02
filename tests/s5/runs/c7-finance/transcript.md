# S5 run: c7-finance

Fictional company. Claude ran in a fresh headless Claude Code session with this plugin, in connector mode. Model: claude-opus-5-5. The person was played by Claude Code from the test plan. Tool calls are shown in brief; `github:` is the GitHub connector.

## Turn 1 (22.8 s)

**Person:**

> /10x-brain:sync In the finance bundle (10x-test-co/brain-finance), please undo the sync of the 2027 price list PDF.

**Claude:**

> `Skill: 10x-brain:brain-conventions`
> `ToolSearch: {"query": "select:mcp__claude_ai_GitHub_Direct__get_file_contents,mcp__claude_ai_GitHub_Direct__search_pull_requests,mcp__claude_ai_GitHub_Direct__list_pull_requests,mcp__claude_ai_GitHub_Direct__pull`
> `github:get_file_contents: {"owner": "10x-test-co", "repo": "brain-finance", "path": "memory.md"}`
> `github:search_pull_requests: {"query": "repo:10x-test-co/brain-finance is:merged \"sync:\" in:title", "fields": ["number", "title", "closed_at", "html_url", "body"]}` (error)
> `github:list_pull_requests: {"owner": "10x-test-co", "repo": "brain-finance", "state": "closed", "fields": ["number", "title", "merged", "merged_at", "html_url", "body"], "perPage": 30}`
> `github:list_commits: {"owner": "10x-test-co", "repo": "brain-finance", "path": "memory/prices-2027.md", "sha": "main", "fields": ["sha", "commit"]}`
> `github:pull_request_read: {"method": "get_files", "owner": "10x-test-co", "repo": "brain-finance", "pullNumber": 2}`

I couldn't undo this sync, so I left the bundle exactly as it was.

**The change you mean:** pull request #2, "sync: Price list 2027", merged on 2 December 2026. It changed one page, `memory/prices-2027.md`, and added the source file `raw/2026-12-01-price-list-2027.md`.

**Why I stopped:** the Brain only allows an undo when nothing has changed the page since. An undo puts the whole page back the way it was before the sync. Four later changes have edited `memory/prices-2027.md`:

- #4 "sync: Day pass price for 2027" (the day pass went from $20 to $22)
- #5 "sync: Family day pass note"
- #6 "sync: Off-peak day pass note"
- #7 "undo: sync: Off-peak day pass note"

Putting the page back to how it was before #2 would also wipe out #4 and #5, including the $22 day pass and the family day pass.

**Ways forward:**

1. **Undo the later changes first, newest to oldest:** #5, then #4, then #2. You'd then re-sync the day pass email and the family day pass note if you still want them.
2. **Make a normal edit instead:** a new change that removes only what the price list added. That's the line saying all prices include tax, the note that Tom sent the list to the printer, the confirmation paragraph, and the price list as a listed source. Everything from #4 and #5 stays.
3. **Leave it as it is.**

Whichever you choose, the source file stays in `raw/`. Tell me which one you'd like.
