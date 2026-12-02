# Rehearsal transcript: yoga

Fictional company. The admin was played from `facts.md`, written before the run. Claude ran `/intake` in a fresh headless Claude Code session with this plugin, no MCP servers, and `gh`, `git`, `curl` and `wget` blocked. Model: claude-opus-5-5. Shell: yes. Tool calls are shown in brief; `<plugin>` is the plugin folder.

## Turn 1 (3.8 s)

**Admin:**

> /10x-brain:intake Hi, I'm Mira. I run 10x Test Yoga on my own. I was told to start here.

**Claude:**

> `Skill: 10x-brain:brain-conventions`
> `Bash: ls -la`

Hi Mira, welcome. We'll write a short list of your company's knowledge bundles and who can see them. It takes about 15 minutes, and nothing gets created on GitHub today.

You run 10x Test Yoga on your own, so you'll be the Brain admin. Can you tell me two things?

1. Your GitHub organization's name: the part after `github.com/`.
2. Your own GitHub username.

If you don't have an organization yet, you can make a free one on github.com. We can carry on without it for now.

## Turn 2 (1.8 s)

**Admin:**

> It's 10x-test-co. My username is mira_10x_test.

**Claude:**

Thanks. The organization is `10x-test-co` and your username is `mira_10x_test`.

Where does the studio's knowledge live today? For example: documents or drives, notebooks, chat messages, emails, or just in your head. Think about things like class schedules, prices, policies, teaching notes and suppliers.

## Turn 3 (4.1 s)

**Admin:**

> A paper notebook with my class plans and sequences. A Google Doc with the cancellation policy, the waiver and prices. Instagram messages with questions from students. And my head.

**Claude:**

Thanks. Here's a starting idea with two bundles:

1. **Class plans**: your class plans and sequences from the notebook, plus teaching notes from your head.
2. **Studio policies and prices**: the cancellation policy, the waiver, prices, and answers to common student questions from Instagram.

They're split because a mistake in prices or policies hurts more, and a cover teacher might need your class plans but not your prices.

Does that grouping work? Will anyone else, now or soon, need to see any of it?

## Turn 4 (4.8 s)

**Admin:**

> Two is fine, whatever is simplest. I'm the only one. Jo Rivera, a freelance cover teacher, sometimes covers my classes. Hmm, maybe Jo could see the timetable one day. I'm not sure. Not now. Jo has no GitHub account.

**Claude:**

Two bundles, then. Jo gets no access for now, so I'll leave Jo off the list. Adding Jo later is easy.

First, what GitHub controls. GitHub controls who can read each bundle and who can change it. It doesn't control *how* a change is made. Anyone who can change a bundle can change it directly, with nobody approving. They can also erase its history and log, edit the original sources, and change the automatic checks. So only a few people should be able to change a bundle. Also, the owners of your GitHub organization can read and change every bundle, whatever this list says.

Here's what I suggest for **Class plans**:
- Who can read it: only you
- Owner: you
- Who else can change it: nobody
- How often you check it's still true: every 6 months

Is that right?

## Turn 5 (2.0 s)

**Admin:**

> Looks right. Can the Brain make me approve every change before it goes live? I'd like that. And for checking, no idea, whenever. 6 months is fine.

**Claude:**

Approving every change isn't available in this version of the Brain. Each change goes live as soon as it's made.

You have two options for Class plans:
1. Keep it with only you able to change it, as above.
2. Leave this bundle out for now.

Which would you like?

## Turn 6 (2.0 s)

**Admin:**

> Keep it, only me.

**Claude:**

Done. Only you can change Class plans, and you'll check it every 6 months.

Here's what I suggest for **Studio policies and prices**:
- Who can read it: only you
- Owner: you
- Who else can change it: nobody. Mistakes in prices or the waiver would hurt.
- How often you check it's still true: every 6 months, the same as the other bundle. Prices may change more often, so every 3 months is also an option.

Is that right?

## Turn 7 (1.9 s)

**Admin:**

> Looks right.

**Claude:**

Good, that's both bundles done.

Last check on usernames. You're the only person with access, so the list is short:

- Mira: `mira_10x_test`

Is that spelled exactly right? A wrong username would give a stranger access.

## Turn 8 (7.5 s)

**Admin:**

> Yes, that's right.

**Claude:**

> `Write: <scratch>/yoga/work/brain-manifest.draft.md`
> `Bash: python3 <plugin>/scripts/brain_manifest.py validate brain-manifest.draft.md`

I've written the draft and it passed the check. Here's the summary:

| Bundle | Owner | Can read | Can change | Checked every |
|---|---|---|---|---|
| Class plans | Mira | Mira | Mira | 6 months |
| Studio policies and prices | Mira | Mira | Mira | 6 months |

1. Each bundle will become a private repository in `10x-test-co`: `brain-class-plans` and `brain-studio-policies-and-prices`.
2. Nobody is waiting for a GitHub username. Jo isn't on the list for now.
3. Changes go live straight away, with nobody approving them, because approval isn't available yet. Anyone who can change a bundle can also erase its history and log, edit its sources and change its checks. Today that's only you.
4. Owners of `10x-test-co` can read and change every bundle. When you run `/setup`, it will show you who they are.

Is this right?

## Turn 9 (3.9 s)

**Admin:**

> Yes, that's right.

**Claude:**

> `Bash: mv brain-manifest.draft.md brain-manifest.md && ls`

Your list of bundles is saved as `brain-manifest.md` on this computer, and I removed the draft.

What happens next:
- Nothing exists on GitHub yet.
- To create it, run `/setup` in Claude Code while you're logged in to GitHub as `mira_10x_test`. It shows you a plan first and changes nothing until you say yes.
- If you add someone later, like Jo, they'll need a GitHub account, and GitHub will email them an invitation. To add them, run `/intake` again.
- The file contains names, so keep it private.
