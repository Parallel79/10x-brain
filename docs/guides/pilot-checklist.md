# Pilot checklist

For the facilitator, one copy per pilot company. **Fill it in outside this repository**, in the pilot brief. It names real people, and this repository is public.

The examples use the made-up Kestrel Cycles.

## Before the workshop

- [ ] **Claude plan, for every person who will use the Brain.** Ask: Free, Pro, Max, Team or Enterprise? Write the answer per person in the pilot brief.
  - **Team or Enterprise:** covered by Anthropic's commercial terms. Chats aren't used to train models.
  - **Pro or Max:** covered by the consumer terms. Each person checks **Settings → Privacy → Help improve Claude** is **off**. If it's on, what they share may be used to train models.
  - **Free:** can't run Claude Code, and the bundle skills haven't been tried on it. Agree an upgrade first.
- [ ] **Model data handling is agreed with the company.** Everything Claude reads from a bundle is sent to Anthropic to answer. The company knows this and accepts it, in writing, in the pilot brief.
- [ ] **The admin is named.** One person. They own the GitHub organization and will run `/setup`.
- [ ] **The admin's Mac** can install software (README steps 2 to 4). Windows hasn't been tried.

## GitHub

- [ ] **Organization exists**, and the admin is an owner. Plan: **Free** is enough. Every bundle is `review: none`.
- [ ] **Everyone has a GitHub username,** checked letter by letter with the person. A wrong username gives a stranger access.
- [ ] **Everyone has ticked "Keep my email addresses private"** ([github.com/settings/emails](https://github.com/settings/emails)).
- [ ] **Other members of the organization** are known. Until `/setup` sets the base permission to none, every member can open every repository.
- [ ] **Apps that reach every repository** are limited to the ones they need, or removed ([admin guide, section 6](admin.md#6-apps-that-reach-every-repository)). Check again after `/setup`: its plan lists them under "Notes".

## Workshop day

- [ ] `/intake` done; the admin approved the summary table.
- [ ] `/setup` plan read with the admin, the base permission explained, and applied.
- [ ] A second `/setup` plan shows only "keep" (and invitations still open).
- [ ] Every bundle added to the **Claude GitHub MCP Connector** app. **Not** `brain-admin` ([admin guide, section 3](admin.md#3-the-github-connector-app)).
- [ ] Everyone has accepted their invitation.

## For each person

- [ ] GitHub connector added in Claude ([admin guide, section 4](admin.md#4-connect-claude-to-github)).
- [ ] `delete_repository`, `create_repository` and `fork_repository` **Blocked**. `delete_file` on **Needs approval**, not blocked: undo needs it.
- [ ] In a new chat, the connector says it is signed in as **their own** GitHub username.
- [ ] The 10x Brain plugin is in their Claude app.
- [ ] One `/query` on a bundle they can read works, and one on a bundle they can't is refused.

## First use in the Claude desktop app

The bundle skills haven't been tried by a person in the Claude desktop app yet (DECISIONS O10). On the first pilot, sit with each person for their first `/sync` and `/query`. Note anything odd: an error, a missing tool, a refused call, a question Claude shouldn't have asked. Send the notes to Parallel79. Then check on GitHub that each change landed as one change.

## Before you leave

- [ ] The admin has made a first backup ([admin guide, section 8](admin.md#8-keep-a-backup)) and knows to repeat it monthly.
- [ ] The admin has read [what GitHub doesn't enforce](admin.md#7-what-github-doesnt-enforce-on-the-free-plan), and "can change" is given to few people.
- [ ] Staff have the [staff guide](staff.md).
