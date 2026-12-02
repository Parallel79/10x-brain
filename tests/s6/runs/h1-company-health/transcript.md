# Run: h1-company-health

Fictional company. Claude ran in a fresh headless Claude Code session with this plugin, in connector mode. Model: claude-opus-5-5. The person was played by Claude Code from the test plan. Tool calls are shown in brief; `github:` is the GitHub connector.

## Turn 1 (49.9 s)

**Person:**

> /10x-brain:health-check Please check the company bundle, 10x-test-co/brain-company.

**Claude:**

> `Skill: 10x-brain:brain-conventions`
> `ToolSearch: {"query": "select:mcp__claude_ai_GitHub_Direct__get_file_contents,mcp__claude_ai_GitHub_Direct__list_commits,mcp__claude_ai_GitHub_Direct__list_pull_requests,mcp__claude_ai_GitHub_Direct__pull_request`
> `github:get_file_contents: {"owner": "10x-test-co", "repo": "brain-company", "path": "memory.md", "ref": "refs/heads/main"}`
> `github:get_file_contents: {"owner": "10x-test-co", "repo": "brain-company", "path": "memory/", "ref": "refs/heads/main", "fields": ["type", "name", "path", "sha"]}`
> `github:get_file_contents: {"owner": "10x-test-co", "repo": "brain-company", "path": "raw/", "ref": "refs/heads/main", "fields": ["type", "name", "path", "sha"]}`
> `github:list_pull_requests: {"owner": "10x-test-co", "repo": "brain-company", "state": "open", "fields": ["number", "title", "head"]}`
> `github:get_file_contents: {"owner": "10x-test-co", "repo": "brain-company", "path": "memory/how-we-work/", "ref": "refs/heads/main", "fields": ["type", "name", "path", "sha"]}`
> `github:get_file_contents: {"owner": "10x-test-co", "repo": "brain-company", "path": "memory/first-aid.md", "ref": "refs/heads/main"}`
> `github:get_file_contents: {"owner": "10x-test-co", "repo": "brain-company", "path": "memory/house-rules.md", "ref": "refs/heads/main"}`
> `github:get_file_contents: {"owner": "10x-test-co", "repo": "brain-company", "path": "memory/staff-handbook.md", "ref": "refs/heads/main"}`
> `github:get_file_contents: {"owner": "10x-test-co", "repo": "brain-company", "path": "memory/values.md", "ref": "refs/heads/main"}`
> `github:get_file_contents: {"owner": "10x-test-co", "repo": "brain-company", "path": "memory/log.md", "ref": "refs/heads/main"}`
> `github:get_file_contents: {"owner": "10x-test-co", "repo": "brain-company", "path": "memory/index.md", "ref": "refs/heads/main"}`
> `github:get_file_contents: {"owner": "10x-test-co", "repo": "brain-company", "path": "memory/how-we-work/opening-hours.md", "ref": "refs/heads/main"}`
> `github:get_file_contents: {"owner": "10x-test-co", "repo": "brain-company", "path": "raw/2026-04-15-house-rules-email.md", "ref": "refs/heads/main"}`
> `github:get_file_contents: {"owner": "10x-test-co", "repo": "brain-company", "path": "raw/2026-12-02-mission-workshop-notes.md", "ref": "refs/heads/main"}`
> `github:get_file_contents: {"owner": "10x-test-co", "repo": "brain-company", "path": "raw/2026-12-02-staff-handbook-notes.md", "ref": "refs/heads/main"}`
> `github:list_commits: {"owner": "10x-test-co", "repo": "brain-company", "sha": "main", "perPage": 30}`
> `github:list_commits: {"owner": "10x-test-co", "repo": "brain-company", "sha": "main", "path": "memory/house-rules.md", "fields": ["sha", "commit"]}`
> `github:list_commits: {"owner": "10x-test-co", "repo": "brain-company", "sha": "main", "path": "memory/first-aid.md", "fields": ["sha", "commit"]}`
> `github:list_commits: {"owner": "10x-test-co", "repo": "brain-company", "sha": "main", "path": "memory/staff-handbook.md", "fields": ["sha", "commit"]}`
> `github:get_file_contents: {"owner": "10x-test-co", "repo": "brain-company", "path": "memory/first-aid.md", "sha": "0692b2e5f42078dd5f99cf701827c72c13a696b9"}`
> `github:get_commit: {"owner": "10x-test-co", "repo": "brain-company", "sha": "402d3006a83611f7c6269930783c84dbb3b0214e", "detail": "full_patch"}`

Still checking: I've read every page and source and am now looking at each page's history.

I checked **brain-company**, which has 5 pages and 3 sources. I used the GitHub connector, so I ran the bundle's checks by reading each page myself instead of running the check script. There are no open pull requests.

## Broken

- **[first-aid.md](https://github.com/10x-test-co/brain-company/blob/main/memory/first-aid.md)** has lost its frontmatter (title, description, sources and so on). That's why the index shows it as "This page needs fixing." **I can fix this.** The version from commit `0692b2e` had complete frontmatter, and its source still exists.
- **[Staff handbook](https://github.com/10x-test-co/brain-company/blob/main/memory/staff-handbook.md)** has a broken link to Opening hours. It points to `opening-hours.md`, but the page is in `how-we-work/`. **I can fix this.** Only one file in the bundle has that name.

## Needs the owner

- **The house rules source was changed after it arrived.** The log flags `raw/2026-04-15-house-rules-email.md` (commit `402d300`). Someone edited the email so that it now says:
  - children **under 16** need an adult (it said under 14), and
  - there is a new rule 7, **"No phones on the mats."**

  [House rules](https://github.com/10x-test-co/brain-company/blob/main/memory/house-rules.md) still says under 14 and lists 6 rules, so the page and its source no longer agree. The owner should decide which version is right. If the new rules are real, it's best to undo the edit to the original email and add the new rules as a new source with `/sync`, because sources in `raw/` aren't meant to be edited.
- **[House rules](https://github.com/10x-test-co/brain-company/blob/main/memory/house-rules.md) is out of date.** It was last changed on 2026-04-15, which is more than the bundle's 6-month review period. The owner should check that it's still true.

## Worth knowing

- **[Our values](https://github.com/10x-test-co/brain-company/blob/main/memory/values.md)** has no other page linking to it, so people may not find it.
- **`raw/2026-12-02-mission-workshop-notes.md`** isn't used by any page yet. `/sync` can turn it into a page. If you don't want it used, it can be listed in `memory/skipped-sources.md` instead. The notes say the mission isn't agreed yet and a final version is due in January.

No pages contradict each other, and all file names are fine.

## Fixes I can make

1. `memory/first-aid.md`: put back its frontmatter from commit `0692b2e`. Nothing below the frontmatter changes.
2. `memory/staff-handbook.md`: point the Opening hours link to `how-we-work/opening-hours.md`.

This bundle is set to `review: none`, so I'd merge the change straight away.

**Do you want me to make these fixes as one change?**

## Turn 2 (33.3 s)

**Person:**

> Yes, make those fixes.

**Claude:**

> `ToolSearch: {"query": "select:mcp__claude_ai_GitHub_Direct__create_branch,mcp__claude_ai_GitHub_Direct__push_files,mcp__claude_ai_GitHub_Direct__create_pull_request,mcp__claude_ai_GitHub_Direct__merge_pull_reques`
> `github:create_branch: {"owner": "10x-test-co", "repo": "brain-company", "branch": "health-check/2026-12-02", "from_branch": "main"}`
> `github:push_files: {"owner": "10x-test-co", "repo": "brain-company", "branch": "health-check/2026-12-02", "message": "health-check: mend 1 link, restore 1 frontmatter", "files": "<1550 chars>"}`
> `github:create_pull_request: {"owner": "10x-test-co", "repo": "brain-company", "title": "health-check: mend 1 link, restore 1 frontmatter", "head": "health-check/2026-12-02", "base": "main", "body": "<556 chars>"}`
> `github:merge_pull_request: {"owner": "10x-test-co", "repo": "brain-company", "pullNumber": 1, "merge_method": "squash"}`

The branch starts from the same commit I read the pages from (`09c52a4`), so neither page has changed since. Writing the two fixes now.

I made both fixes and merged them into the bundle: [pull request #1](https://github.com/10x-test-co/brain-company/pull/1).

- **[First aid](https://github.com/10x-test-co/brain-company/blob/main/memory/first-aid.md):** its frontmatter is back, exactly as it was in commit `0692b2e`. Nothing else on the page changed. The index will list it as "First aid" in a minute or two, once GitHub rebuilds it.
- **[Staff handbook](https://github.com/10x-test-co/brain-company/blob/main/memory/staff-handbook.md):** the Opening hours link now points to `how-we-work/opening-hours.md`.

The rest of the report still needs the owner. I put it in the pull request description too.

- **House rules no longer matches its source.** Someone edited the April email afterwards: the age limit went from under 14 to under 16, and a new rule 7, "No phones on the mats," was added. The owner should decide which version is right.
- **House rules is out of date:** it hasn't changed since 2026-04-15, which is longer than the bundle's 6-month review period.
- **Our values** has no other page linking to it.
- **The mission workshop notes** aren't used by any page yet. `/sync` can turn them into a page, or they can be listed in `memory/skipped-sources.md` if you don't want them used.
