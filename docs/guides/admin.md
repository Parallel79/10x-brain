# Admin guide

For the Brain admin, after `/intake` (see the [README](../../README.md)). The examples use a made-up company, Kestrel Cycles, whose GitHub organization is `kestrel-cycles`. Use your own names.

**Contents:** [1. Before /setup](#1-before-setup) · [2. Run /setup](#2-run-setup) · [3. The GitHub connector app](#3-the-github-connector-app) · [4. Connect Claude to GitHub](#4-connect-claude-to-github) · [5. Check which GitHub account Claude uses](#5-check-which-github-account-claude-uses) · [6. Apps that reach every repository](#6-apps-that-reach-every-repository) · [7. What GitHub doesn't enforce](#7-what-github-doesnt-enforce-on-the-free-plan) · [8. Keep a backup](#8-keep-a-backup) · [9. Later changes](#9-later-changes)

## 1. Before `/setup`

You need:

- **A GitHub account** for you, and one for everyone who will use the Brain. Accounts are free at [github.com](https://github.com/signup).
- **A GitHub organization**, with you as an owner. The free plan is enough. To make one: on GitHub, click your picture (top right), then **Your organizations**, then **New organization**, then **Free**.
- **Everyone's email kept private.** Each person goes to [github.com/settings/emails](https://github.com/settings/emails) and ticks **Keep my email addresses private** and **Block command line pushes that expose my email**. Every change in the Brain carries the name and email of the person who made it, and everyone who can read the bundle can see them.
- **The GitHub tool for the Terminal.** Download it from [cli.github.com](https://cli.github.com) and install it. Then, in a new Terminal window, paste:

  ```
  gh auth login
  ```

  Choose **GitHub.com**, then **HTTPS**, then **Login with a web browser**. Sign in as **yourself**, the admin. If you have more than one GitHub account, check with `gh auth status`: the active account must be the admin named in your manifest.

## 2. Run `/setup`

In the Terminal, paste `cd ~/Documents/Brain && claude`, then type `/10x-brain:setup`.

`/setup` reads your `brain-manifest.md`, works out what to create, and shows you a plan. **Nothing changes on GitHub until you say yes.** Read the plan. The first part lists who gains access: check every name.

**The base permission.** Until `/setup` changes it, every member of your organization can open every repository in it, bundles included. The first plan asks to set the organization's "base permission" to none. Then people can open only the bundles they were given. This also covers repositories that have nothing to do with the Brain, and the plan names them. Say yes unless you have a reason not to. Organization owners can still open everything.

At the end, `/setup` gives you a link to each new bundle. People who aren't yet in your organization get an invitation by email from GitHub. They have no access until they accept it.

`/setup` keeps a log file next to your manifest. It holds people's names. Don't share it.

## 3. The GitHub connector app

Claude reaches your bundles through an app called **Claude GitHub MCP Connector**. It reaches only the repositories you pick, so you pick each bundle by hand.

1. Go to [github.com/apps/claude-github-mcp-connector](https://github.com/apps/claude-github-mcp-connector) and click **Install** (or **Configure** if it's already there).
2. Choose your organization.
3. Under **Repository access**, choose **Only select repositories**.
4. Pick every `brain-` repository, for example `brain-shop-handbook` and `brain-prices-and-terms`.
5. **Don't pick `brain-admin`.** It holds your manifest, and only you need it. You use it through `/setup`, not through the connector.
6. Click **Save**.

**Every time `/setup` creates a new bundle, come back here and add it.** Until you do, Claude says it can't find the bundle.

To get here later: your organization on GitHub → **Settings** → **GitHub Apps** (under "Third-party Access") → **Claude GitHub MCP Connector** → **Configure**.

## 4. Connect Claude to GitHub

Everyone who uses the Brain does this once, on their own Claude account. Show your team, or send them the [staff guide](staff.md).

1. In Claude (the desktop app or claude.ai), open **Settings** → **Connectors**.
2. Click **Add custom connector**. Name: `GitHub`. URL: `https://api.githubcopilot.com/mcp/`
3. Click **Connect**, sign in to GitHub as **yourself**, and approve.
4. If Claude asks for an "OAuth client ID", stop and ask Parallel79.

On a Claude Team or Enterprise plan, an owner of the Claude account may have to add the connector first, under the organization's settings. Then each person connects it.

**Block the tools nobody needs.** In **Settings** → **Connectors** → **GitHub**, each tool has a setting. Set:

| Tool | Setting | Why |
|---|---|---|
| `delete_repository` | **Blocked** | Nobody should delete a bundle through Claude. |
| `create_repository` | **Blocked** | Only `/setup` creates bundles. |
| `fork_repository` | **Blocked** | A copy would escape your access rules. |
| `delete_file` | **Needs approval** | Don't block it. Undoing a change needs it. Claude asks you first each time. |

Each person does this on their own Claude account.

## 5. Check which GitHub account Claude uses

Claude acts on GitHub as whoever signed in to the connector. If that's the wrong account, people see bundles they shouldn't, or none at all. We have seen the connector stay on an old account after a switch.

**To check:** start a **new chat** with the GitHub connector on, and ask:

> Use the GitHub connector to tell me which GitHub username you are signed in as.

**To switch to another account:**

1. In your browser, go to [github.com](https://github.com), sign out, and sign in as the right account.
2. In Claude, **Settings** → **Connectors** → **GitHub** → **Disconnect**.
3. Click **Connect** again and approve.
4. Start a **new chat** and check again. If it still shows the old account, go to [github.com/settings/apps/authorizations](https://github.com/settings/apps/authorizations) while signed in as the **old** account, revoke **Claude GitHub MCP Connector**, and repeat steps 1 to 4.

## 6. Apps that reach every repository

Some GitHub apps are installed with access to **all** your organization's repositories. They can open every bundle, and every new bundle too, whatever your manifest says. The `/setup` plan lists them under "Notes".

To check:

1. Your organization on GitHub → **Settings** → **GitHub Apps** (under "Third-party Access").
2. Click **Configure** next to each app.
3. Look at **Repository access**. If it says **All repositories**, change it to **Only select repositories** and pick only what that app needs, or uninstall it.
4. Check again whenever someone installs a new app.

Also check **Settings** → **OAuth application policy**. Keep it **restricted**, so apps need your approval to reach the organization.

## 7. What GitHub doesn't enforce on the free plan

GitHub enforces **who can read** each bundle and **who can change** it. That is the part that matters most, and it works on the free plan.

It doesn't enforce **how** a change is made. Anyone who can change a bundle can:

- change it directly, with nobody approving;
- erase its history, including lines in its log;
- edit the original sources that were added to it;
- change the automatic checks.

So give "can change" to few people. Owners of your GitHub organization can read and change every bundle, whatever the manifest says. `/health-check` reports some of these changes after the fact, but it can't stop them. Owner approval of every change needs a paid GitHub plan and isn't available in this version of the Brain.

## 8. Keep a backup

GitHub keeps your bundles safe from lost laptops, but not from someone with change access erasing history. Keep your own copy. Once a month is enough.

In the Terminal, paste these two lines. In the first, replace `your-org-name` with your organization's name, for example `ORG=kestrel-cycles`:

```
ORG=your-org-name
```

```
D=~/Documents/Brain-backups/$(date +%F); mkdir -p "$D" && cd "$D" && for r in $(gh repo list "$ORG" --limit 500 --json name --jq '.[].name | select(startswith("brain-"))'); do gh repo clone "$ORG/$r" "$r.git" -- --mirror; done; ls
```

It makes a folder named after today's date in `Documents/Brain-backups`, with a full copy of every bundle and of `brain-admin`, history included. The folder holds everything in your Brain, so keep it as private as the bundles. To get something back from a backup, ask Parallel79.

## 9. Later changes

- **New person, new bundle, or someone should see more or less:** run `/10x-brain:intake` again in your Brain folder, then `/10x-brain:setup`. `/setup` shows exactly who gains or loses access before it changes anything.
- **A new bundle:** add it to the connector app (section 3).
- **Someone leaves:** take them out with `/intake` and `/setup`, and remove them from your GitHub organization.
- **A bundle you no longer want:** take it out with `/intake`. `/setup` never deletes a bundle. It can archive it, which makes it read-only, if you ask.
