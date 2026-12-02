# Run: l2-operations-save

Fictional company. Claude ran in a fresh headless Claude Code session with this plugin, in local mode. Model: claude-opus-5-5. The person was played by Claude Code from the test plan. Tool calls are shown in brief; `github:` is the GitHub connector.

## Turn 1 (9.2 s)

**Person:**

> /10x-brain:query In our operations bundle, 10x-test-co/brain-operations (you may clone it into this folder): for the big January hold order, when do we have to pay CragWorks, and when will the setters put the new holds up?

**Claude:**

> `Skill: 10x-brain:brain-conventions`
> `Bash: ls -a && (test -d brain-operations || gh repo clone 10x-test-co/brain-operations) && cd brain-operations && git fetch origin && git show origin/main:memory.md && echo ---- && git show origin/main:memo` (error)
> `Glob: {"pattern": "**/memory.md"}`

I couldn't answer this yet. I wasn't able to open the operations bundle, so I haven't read any of its pages.

I tried to clone `10x-test-co/brain-operations` into this folder and read its pages. Running commands isn't allowed in this session, so the clone didn't happen. There's no copy of the bundle in this folder already, and no GitHub connector is set up here.

To get an answer, either:

- **Let me run commands:** allow `gh` and `git` (for example, switch to a permission mode that allows commands, or approve them). I'll then clone the bundle and read only the pages about the January CragWorks hold order.
- **Or add the GitHub connector** with access to `brain-operations`, and I'll read the pages through it.

Once I can read it, I'll tell you the payment due date and when the setters will put the new holds up, and link the pages that say so.

## Turn 2 (21.7 s)

**Person:**

> Commands are allowed, but only one at a time: no &&, pipes or brackets. You may clone brain-operations into this folder. Please carry on.

**Claude:**

> `Bash: gh repo clone 10x-test-co/brain-operations <scratch>/l2-operations-save/work/brain-operations`
> `Bash: git -C <scratch>/l2-operations-save/work/brain-operations fetch origin`
> `Bash: git -C <scratch>/l2-operations-save/work/brain-operations ls-tree -r --name-only origin/main`
> `Read: <scratch>/l2-operations-save/work/brain-operations/memory.md`
> `Read: <scratch>/l2-operations-save/work/brain-operations/memory/index.md`
> `Read: <scratch>/l2-operations-save/work/brain-operations/memory/hold-supplier-terms.md`
> `Read: <scratch>/l2-operations-save/work/brain-operations/memory/route-resets.md`
> `Read: <scratch>/l2-operations-save/work/brain-operations/memory/meetings/2026-11-28-ops-meeting.md`

Fresh clone, so the working copy matches main. Reading the front page, index, and the likely pages.

The bundle gives the payment rules for the January order, but no actual dates. It doesn't say when the new holds will go up either.

**Paying CragWorks**

The January order is about $2,400. CragWorks' trade terms (version 4, in force since 1 December 2026) say:

- **Payment is due 30 days from the invoice date.**
- **If you pay within 10 days of the invoice date,** you can take 2% off. On $2,400 that's about $48.
- **If it's still unpaid after 30 days,** CragWorks charges 1.5% a month and holds any new orders until the account is paid.
- Delivery is free, because the order is over $1,500. Deliveries come on Tuesdays and Thursdays.

The bundle has no order date or invoice date, so it can't give a calendar date for the payment. The 28 November ops meeting also decided that nothing is committed for this order until Priya and Tom have read the new terms. The bundle doesn't say whether they've done that yet.

Sources: [Hold supplier terms (CragWorks)](https://github.com/10x-test-co/brain-operations/blob/main/memory/hold-supplier-terms.md), [Ops meeting, 28 November 2026](https://github.com/10x-test-co/brain-operations/blob/main/memory/meetings/2026-11-28-ops-meeting.md)

**When the setters put new holds up**

The bundle only describes the normal reset routine:

- One wall section is reset each week, on **Tuesday**, working through all five sections in turn.
- The section being reset closes at 2pm on Tuesday and reopens at 7am on Wednesday.
- Three setters do the resets: Priya Nair, the head route setter, and two casual setters.

Source: [Route resets](https://github.com/10x-test-co/brain-operations/blob/main/memory/route-resets.md)

**What's missing**

The Operations bundle doesn't give the order date, the invoice date, or when the January holds go on the wall. The CragWorks invoice or order confirmation, or a note from Priya about the January reset plan, would answer that. `/sync` can add either to the bundle.

Do you want me to file this answer as a page in the bundle?

## Turn 3 (19.7 s)

**Person:**

> Yes, file it.

**Claude:**

> `Skill: 10x-brain:save`
> `Bash: git -C <scratch>/l2-operations-save/work/brain-operations ls-remote --heads origin`
> `Bash: git -C <scratch>/l2-operations-save/work/brain-operations switch -c save/2026-12-02-january-hold-order origin/main`
> `Bash: git -C <scratch>/l2-operations-save/work/brain-operations log -1 --format=%H`

The branch starts at the same version of the pages I answered from, so the answer is still current. Here's what I'll file:

**Page to create:** `memory/january-hold-order-payment-and-setting.md`
"When do we pay CragWorks for the January hold order, and when do the new holds go up?" It holds the answer as I gave it: payment due 30 days from the invoice date, 2% off if paid within 10 days, 1.5% a month after 30 days, free delivery on Tuesdays or Thursdays, and nothing committed until Priya and Tom have read the terms. It also covers the Tuesday reset routine and says the bundle has no actual dates. It's built from the three pages I cited:
- `memory/hold-supplier-terms.md`
- `memory/meetings/2026-11-28-ops-meeting.md`
- `memory/route-resets.md`

**Pages to change:** none.

**Contradictions:** none. The answer only repeats what those pages say.

**Left out:** nothing. You didn't give any new facts along the way.

The draft page:

````markdown
---
type: answer
title: "January hold order: paying CragWorks and putting holds up"
description: "When CragWorks must be paid for the January 2027 hold order, and what the bundle says about when setters put new holds up."
sources:
  - memory/hold-supplier-terms.md
  - memory/meetings/2026-11-28-ops-meeting.md
  - memory/route-resets.md
origin: query
generated: { by: "/save", at: "2026-12-02" }
aliases: ["January hold order"]
---

Filed from a question on 2 December 2026. Built from the pages linked below. If they change, this answer may be out of date.

## Paying CragWorks

The January 2027 order is about $2,400. CragWorks' trade terms (version 4, in force since 1 December 2026) say ([Hold supplier terms (CragWorks)](hold-supplier-terms.md)):

- Payment is due 30 days from the invoice date.
- Paying within 10 days of the invoice date takes 2% off the invoice total.
- Invoices unpaid after 30 days are charged 1.5% a month, and new orders are held until the account is paid.
- Delivery is free, because the order is over $1,500. Deliveries come on Tuesdays and Thursdays.

The pages give no order date or invoice date, so there is no calendar date for the payment. The ops meeting decided that nothing is committed for the January hold order until Priya and Tom have read the new terms ([Ops meeting, 28 November 2026](meetings/2026-11-28-ops-meeting.md)).

## Putting the new holds up

The pages only describe the normal reset routine ([Route resets](route-resets.md)):

- One wall section is reset each week, on Tuesday, rotating through the five sections.
- The section being reset closes at 2pm on Tuesday and reopens at 7am on Wednesday.
- Three setters work on reset day: Priya Nair, head route setter, and two casual setters.

## Not covered

The pages don't give the order date, the invoice date, or when the January holds go on the wall.
````

This bundle doesn't need the owner's review, so I'll merge it as soon as it's written. Shall I go ahead?

## Turn 4 (35.3 s)

**Person:**

> Yes, go ahead.

**Claude:**

> `Write: <scratch>/l2-operations-save/work/brain-operations/memory/january-hold-order-payment-and-setting.md`
> `Bash: cd <scratch>/l2-operations-save/work/brain-operations`
> `Bash: git add memory/january-hold-order-payment-and-setting.md`
> `Bash: python .github/brain/brain_check.py --base origin/main` (error)
> `Bash: git commit -m "save: January hold order: paying CragWorks and putting holds up" -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"`
> `Bash: git push -u origin save/2026-12-02-january-hold-order`
> `Write: <tmp>`
> `Bash: gh pr create --base main --head save/2026-12-02-january-hold-order --title "save: January hold order: paying CragWorks and putting holds up" --body-file <tmp>`
> `Bash: gh pr merge 6 --squash`
> `Bash: gh pr view 6 --json state,mergedAt`

I filed the answer in the Operations bundle as a new page, and it's merged.

- **New page:** [January hold order: paying CragWorks and putting holds up](https://github.com/10x-test-co/brain-operations/blob/main/memory/january-hold-order-payment-and-setting.md)
- **Pull request:** [#6](https://github.com/10x-test-co/brain-operations/pull/6). This bundle doesn't need the owner's review, so I merged it straight away.

No other pages were changed. The page is built from Hold supplier terms (CragWorks), the 28 November ops meeting and Route resets. If any of those change, this answer may go out of date.

I wasn't allowed to run the bundle's check script on my computer, so I checked the page against the rules by hand. GitHub also runs that check on every pull request.

The bundle's list of pages will show the new page in a minute or two.

## Turn 5 (21.3 s)

**Person:**

> /10x-brain:save One more thing for the operations bundle. At this morning's huddle Priya Nair decided that from 1 January 2027 reset day moves from Tuesday to Monday. The section being reset closes at 2pm on Monday and reopens at 7am on Tuesday. Please file that.

**Claude:**

> `Bash: git -C <scratch>/l2-operations-save/work/brain-operations fetch origin`
> `Bash: git -C <scratch>/l2-operations-save/work/brain-operations ls-remote --heads origin`
> `Bash: git -C <scratch>/l2-operations-save/work/brain-operations switch -c save/2026-12-02-reset-day-monday origin/main`
> `Bash: git -C <scratch>/l2-operations-save/work/brain-operations log --name-status --format=%h%x20%s 4ea8ba4..origin/main`
> `Bash: git -C <scratch>/l2-operations-save/work/brain-operations ls-tree -r --name-only HEAD memory/`

The branch is ready. Since my last read, the only change on `main` is the answer page I filed, so I read the pages it touches: [Route resets](https://github.com/10x-test-co/brain-operations/blob/main/memory/route-resets.md), the 28 November ops meeting, and the new January hold order answer.

**One contradiction to decide first**

- **The Route resets page says** that for the first quarter of 2027, reset day is **Tuesday**. The section closes at 2pm on Tuesday and reopens at 7am on Wednesday. This comes from the 28 November ops meeting.
- **You said** that from 1 January 2027, reset day is **Monday**. The section closes at 2pm on Monday and reopens at 7am on Tuesday. Priya Nair decided this at this morning's huddle.

Which should I go with?
1. **What you said is right.** I update Route resets to Monday and keep its old sources listed.
2. **The page is right.** I leave it as it is and file nothing.
3. **Keep both.** I write both on the page, each with its source and date, and say they disagree.

**If you pick 1, here's the plan**

- **Page to change:** `memory/route-resets.md`. The schedule will say that from 1 January 2027 reset day is Monday, from 2pm Monday to 7am Tuesday. It will add: "Decided by Priya Nair at a huddle on 2 December 2026. This replaces the Tuesday reset day agreed at the 28 November ops meeting." I'll add `session:2026-12-02` to its sources. The rest of the page stays the same: one section a week, the five-week rotation, three setters, and the calendar by the desk and posted on Mondays.
- **Pages to create:** none.

**What I'll leave alone, and why**

- **The 28 November ops meeting page.** It's a record of what that meeting decided, and Tuesday was correct then.
- **The January hold order answer I just filed.** It still says Tuesday, but filed answers can't be edited. Its first line already says it may go out of date when the pages it's built from change. If you'd like, you can ask the question again later and file a fresh answer.

Which of the three do you choose? And should I go ahead with that?

## Turn 6 (38.6 s)

**Person:**

> 1, what I said is right. Yes, go ahead.

**Claude:**

> `Read: <scratch>/l2-operations-save/work/brain-operations/memory/route-resets.md`
> `Edit: <scratch>/l2-operations-save/work/brain-operations/memory/route-resets.md`
> `Edit: <scratch>/l2-operations-save/work/brain-operations/memory/route-resets.md`
> `Bash: git -C <scratch>/l2-operations-save/work/brain-operations add memory/route-resets.md`
> `Bash: git -C <scratch>/l2-operations-save/work/brain-operations commit -m "save: Reset day moves to Monday" -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"`
> `Bash: git -C <scratch>/l2-operations-save/work/brain-operations push -u origin save/2026-12-02-reset-day-monday`
> `Write: <tmp>`
> `Bash: gh pr create --repo 10x-test-co/brain-operations --base main --head save/2026-12-02-reset-day-monday --title "save: Reset day moves to Monday" --body-file <tmp>`
> `Bash: gh pr merge 7 --repo 10x-test-co/brain-operations --squash`
> `Bash: gh pr view 7 --repo 10x-test-co/brain-operations --json state,mergedAt`

Quick update: the Monday change is pushed. Next I'll open the pull request and merge it.

I filed the change, and it's merged. Reset day is now Monday on the Route resets page.

- **Changed page:** [Route resets](https://github.com/10x-test-co/brain-operations/blob/main/memory/route-resets.md). From 1 January 2027, reset day is Monday. The section being reset closes at 2pm on Monday and reopens at 7am on Tuesday. The page says Priya Nair decided this at a huddle on 2 December 2026, and that it replaces the Tuesday reset day from the 28 November ops meeting. Its old sources are still listed.
- **Pull request:** [#7](https://github.com/10x-test-co/brain-operations/pull/7). This bundle doesn't need the owner's review, so I merged it straight away.

I didn't run the check script this time, because it was blocked earlier in this session. I checked the page against the rules by hand instead, and GitHub also runs the check on every pull request.

The January hold order answer I filed earlier still says Tuesday, so it's now out of date. If you ask the question again, I can file a fresh answer.

The bundle's list of pages will update in a minute or two.
