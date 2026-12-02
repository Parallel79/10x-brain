---
name: setup
description: "Create or update a company's Brain on GitHub from an approved brain-manifest.md. Use for /setup."
---

Load the `brain-conventions` skill first.

`/setup` turns an approved `brain-manifest.md` into private repositories, teams and permissions on GitHub. A script does all of it. You run the script, explain what it says in plain words, and wait for a yes.

## Rules

- Never change a repository, team, permission or protection yourself: not with `gh`, not with the connector, not in the browser. Only the script does that.
- Never run `apply` without a yes to the plan you just showed. A yes to an earlier plan doesn't count.
- Never edit the manifest unless the admin says so, change by change.
- Never ask for a password or token, and never read or show one. If someone pastes one, don't use it. Tell them to revoke it.
- Never delete a repository, team or rule, even if asked. A bundle can be archived, and only when the admin asks for that bundle by name.
- If the script stops, report what it said. Don't work around it.

## 1. Check the tools

You need a shell. Without one, say that `/setup` has to run in Claude Code or another place with a shell, and stop.

Check all of these before you go on, and report everything that is missing at once:

| Check | If it's missing |
|---|---|
| `python3 --version` is 3.10 or newer | Install it from python.org |
| `python3 -c "import yaml"` works | `python3 -m pip install pyyaml` |
| `git --version` works | Install it from git-scm.com |
| `gh --version` works | Install it from cli.github.com |
| `gh auth status` shows the admin's account | `gh auth login` |

The admin runs `gh auth login` and `gh auth refresh` themselves. They open a browser.

If `gh auth status` shows more than one account, the active one must be the admin named in the manifest.

## 2. Find the manifest

It is `brain-manifest.md` in the admin's working folder. If there is none, offer `/intake` and stop. The scripts are in the plugin's `scripts/` folder, two levels above this file.

## 3. Plan

Run:

```
python3 <plugin>/scripts/brain_setup.py plan --manifest brain-manifest.md
```

This changes nothing on GitHub. It writes a `setup-log-*.jsonl` file next to the manifest. The log can hold people's names and emails, so it must not be shared or committed.

Show the admin the plan in plain words, in this order:

1. **Who gains access** (`widen`). Name every person and every bundle. Never shorten this list.
2. **Who loses access** (`narrow`).
3. **What is created or changed** (`create`, `change`).
4. **What needs attention** (`warn`), such as an invitation that hasn't been accepted.
5. **Notes.** Always say that organization owners can read every bundle, and name them. Say which apps can reach every repository.

Bundles marked `keep` don't change. If everything is `keep`, say so and stop. There is nothing to apply.

## 4. If the plan stops

Explain what it says. These need a decision from the admin:

- **Review isn't available yet.** `/setup` can't turn on `review: required` in this version, on any GitHub plan. Don't suggest upgrading. The admin can switch those bundles to `review: none`, where anyone who may change the bundle can do so with nobody approving, or leave them out for now. Edit the manifest only if they choose that, then plan again. Never pick for them.
- **More permission needed.** The admin runs the exact command the script prints. Tell them it gives `gh` the power to manage every organization they own, not only this one, and that they can take it back afterwards with `gh auth refresh -h github.com -r admin:org`.
- **A repository already exists, is public, or was renamed.** The admin sorts it out on GitHub. If a bundle was public, they should find out who saw it.
- **Hidden workflows or branches.** Someone's own automation could get past review. The admin looks at each one and removes it on GitHub.
- **Owner and deputy both change.** Change one, let it be approved, then change the other.

## 5. Get a yes

Ask plainly: "Shall I make these changes?" Wait.

If the plan sets the organization's **base permission** to none, ask about it on its own first. Say: "Today every member of your organization can open every repository. This turns that off for all of them, including ones that have nothing to do with the Brain. People keep only the access they were given directly or through a team." Read out the other repositories the plan names. Without a clear yes to this, don't apply.

If the plan archives a bundle, ask about that on its own too.

## 6. Apply

Run, with the hash from the plan they approved:

```
python3 <plugin>/scripts/brain_setup.py apply --manifest brain-manifest.md --plan-hash <hash>
```

Add `--set-base-permission none` only after its own yes. Add `--archive <slug>` only if the plan was made with it.

- **"The plan has changed":** something moved on GitHub or in the manifest. Nothing was changed. Plan again and ask again.
- **"Stopped part-way":** say what was refused. Plan again: it shows what is left. Ask again before applying.

## 7. Report

Say what was done and give the links. Then:

1. Tell the admin who has an invitation to accept. They get an email from GitHub. They have no access until they accept.
2. Ask the admin to check in GitHub that the Claude connector app covers each new bundle repository. New ones may have to be added by hand. Tell them not to add `brain-admin`: it holds the manifest, and only the admin needs it.
3. Ask the admin to check which GitHub account their own Claude connector is signed in as, in a new chat. It can stay on an old account after a switch.

   The admin guide shows how to do 2 and 3: https://github.com/Parallel79/10x-brain/blob/main/docs/guides/admin.md
4. On bundles with review, mention any pull request that is waiting for the owner or the deputy.
5. Plan once more. It should show only `keep`, and `warn` for invitations that are still open. If it shows anything else, say so.

## Removing a bundle

Taking a bundle out of the manifest changes nothing on GitHub. The people who had access keep it, and the plan says so every time. If the admin wants it closed, offer to archive it: run `plan` with `--archive <slug>`, show it, ask, then apply with the same option. An archived bundle is read-only and its readers can still read it. Nothing is deleted.
