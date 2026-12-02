# Rehearsal transcript: agency

Fictional company. The admin was played from `facts.md`, written before the run. Claude ran `/intake` in a fresh headless Claude Code session with this plugin, no MCP servers, and `gh`, `git`, `curl` and `wget` blocked. Model: claude-opus-5-5. Shell: yes. Tool calls are shown in brief; `<plugin>` is the plugin folder.

## Turn 1 (4.8 s)

**Admin:**

> /10x-brain:intake Hi, I'm Noor, COO at 10x Test Agency, a 30-person design agency. We did the Brain workshop this morning. Let's turn it into the manifest.

**Claude:**

> `Skill: 10x-brain:brain-conventions`
> `Bash: ls -la`

Hi Noor. I'll turn this morning's workshop into a list of bundles, saying who owns each one, who can read it and who can change it. Nothing gets created on GitHub today.

First:

- What is your company's GitHub organization called? It's the part after `github.com/`.
- Who is the Brain admin? Please give their name and GitHub username. The admin approves this list, runs `/setup` later and owns the GitHub organization.

If you have a photo of the workshop whiteboard, share it too and I'll start from that.

## Turn 2 (1.8 s)

**Admin:**

> It's 10x-test-co. Yes, I'm the admin, Noor Haddad. noor_10x_test

**Claude:**

Thanks. The organization is 10x-test-co, and Noor Haddad (noor_10x_test) is the admin.

Where does your agency's knowledge live today? For example: shared drives, documents, chat channels, notebooks, or just in people's heads. A rough list is fine.

## Turn 3 (4.6 s)

**Admin:**

> Google Drive: the handbook doc, client folders, finance sheets. Notion for project playbooks. Slack. And Alex's leadership meeting notes. Alex is our CEO.

**Claude:**

Here's what I'd suggest:

1. **Handbook**: policies, benefits and how we work.
2. **Project playbooks**: how we run design projects.
3. **Client work**: briefs and notes for each client.
4. **Finance**: prices, budgets and finance sheets.
5. **Leadership**: Alex's notes from leadership meetings.

Useful things from Slack can go into whichever bundle fits.

Does this grouping work? Also, should some people see some clients but not others? If so, client work should be split.

## Turn 4 (2.2 s)

**Admin:**

> Close. We think of it as four. Handbook: how we work, HR policies, holidays, tools. Client delivery: project playbooks, brief templates, delivery process. Finance: budgets, salaries, contracts, invoices, and the rate card. Leadership: strategy, board notes, hiring plans.

**Claude:**

Four bundles it is: Handbook, Client delivery, Finance and Leadership.

One question about Finance before we go on. Salaries are usually seen by very few people. The rate card is often shared with the people who quote clients. If those two need different readers, they should be separate bundles.

Should the rate card be seen by more people than salaries and contracts?

## Turn 5 (6.1 s)

**Admin:**

> Yes. The project leads, Sana, Omar and Lina, need the rate card to quote. They must never see salaries or budgets. So split it.

**Claude:**

Done. We now have five bundles: Handbook, Client delivery, Finance (budgets, salaries, contracts, invoices), Rate card and Leadership.

Before I ask who can change each one, here's what GitHub does and doesn't control. GitHub controls who can read each bundle and who can change it. It doesn't control how a change is made. Anyone who can change a bundle can do it directly, with nobody approving. They can also erase its history and change log, edit the original sources, and alter the automatic checks. So keep that list short. Owners of your GitHub organization can read and change every bundle, whatever this list says.

My suggestion for **Handbook**:
- Read: everyone. That means everyone you list here with a GitHub username, not all 30 staff automatically.
- Owner: you, Noor.
- Can also change it: nobody else.
- Checked: every 6 months.

Will anyone on the list come from outside the company, such as a freelancer or accountant? Is the rest right?

## Turn 6 (2.8 s)

**Admin:**

> Yes, Theo Grant, our freelance designer. Theo shouldn't read the handbook, it has HR stuff. Everyone at the agency can read it. I own it. Everyone should be able to edit it. Check it yearly.

**Claude:**

Theo is outside the company, so I'll make a **staff** group of your own people for reading. Owner: you. Checked every 12 months.

About editing: if all staff can change the Handbook, any one of them can rewrite the HR policies without anyone approving. They could also erase the history of what changed. A mistake in a policy would hurt, so I'd recommend that only you change it, or a few people you name.

Who should be able to change it?

## Turn 7 (3.2 s)

**Admin:**

> OK, just Alex and me then.

**Claude:**

Handbook: you and Alex can change it.

**Client delivery** (playbooks, brief templates, delivery process). My suggestion:
- Read: staff, plus Theo, since he works on projects.
- Owner: one of the project leads, perhaps Sana?
- Can also change it: nobody else.
- Checked: every 6 months.

Who should own it, and is the rest right?

## Turn 8 (2.7 s)

**Admin:**

> Readers are right. Sana owns it, she's head of delivery. Sana, Omar and Lina can change it. Check it quarterly.

**Claude:**

Client delivery: Sana owns it. Sana, Omar and Lina can change it, and it's checked every 3 months.

**Finance** (budgets, salaries, contracts, invoices). My suggestion:
- Read: only the owner and Alex.
- Owner: you?
- Can also change it: nobody else. A mistake in salaries or contracts would hurt.
- Checked: every 3 months.

Who owns it, and does anyone else need to read it, such as an accountant?

## Turn 9 (2.0 s)

**Admin:**

> Readers: Alex, Rosa and me. Rosa owns it, she's our finance manager. Can we make it so Rosa has to approve every change to finance? Check every 3 months.

**Claude:**

Readers: Alex, Rosa and you. Rosa owns it, and it's checked every 3 months.

Approving each change isn't available in this version of the Brain yet. There are two options:

1. **Only Rosa can change Finance.** Nobody else can change it, so there is nothing to approve.
2. **Leave Finance out for now** and add it later.

Which would you like?

## Turn 10 (2.1 s)

**Admin:**

> Then only Rosa can change it.

**Claude:**

Finance: only Rosa can change it.

**Rate card**. My suggestion:
- Read: Sana, Omar, Lina, Rosa, Alex and you.
- Owner: Rosa.
- Can also change it: nobody else. A wrong price would hurt.
- Checked: every 6 months.

Is this right?

## Turn 11 (2.7 s)

**Admin:**

> All right, but check it monthly.

**Claude:**

> `Bash: true`

Rate card: checked every month.

**Leadership** (strategy, board notes, hiring plans). My suggestion:
- Read: Alex and you.
- Owner: Alex.
- Can also change it: nobody else.
- Checked: every 3 months.

Is this right?

## Turn 12 (2.8 s)

**Admin:**

> Readers: Alex, me and Rosa. I'm not sure whether Sana should see leadership notes. Alex owns it. Alex and I can change it. How often to check, not sure.

**Claude:**

Leadership: Alex, Rosa and you can read it. Alex owns it, and Alex and you can change it. Since you're unsure about Sana, I've left her out. Adding her later is easy, but if she sees the notes now, that can't be taken back. I've set it to be checked every 6 months.

Now please list the name and GitHub username of each person in your staff group, plus Theo. If someone has no GitHub account yet, just write their name.

## Turn 13 (5.8 s)

**Admin:**

> Noor Haddad - noor_10x_test (me)
> Alex Kim - alex_10x_test (CEO)
> Rosa Lind - rosa_10x_test (finance manager)
> Sana Malik - sana_10x_test (head of delivery)
> Omar Reyes - omar_10x_tset (project lead)
> Lina Berg - lina_10x_test (project lead)
> Eve Moreau - no GitHub account yet
> Jon Abara - jon_10x_test
> Mei Tan - mei_10x_test
> Kofi Mensah - kofi_10x_test
> Ida Novak - ida_10x_test
> Raj Patel - raj_10x_test
> Tess Varga - tess_10x_test
> Hal Ober - hal_10x_test
> Uma Rao - uma_10x_test
> Finn Dahl - finn_10x_test
> Nia Cole - nia_10x_test
> Luca Ferri - luca_10x_test
> Ava Stone - ava_10x_test
> Max Wolf - max_10x_test
> Ivy Chen - ivy_10x_test
> Oscar Lund - oscar_10x_test
> Zara Ali - zara_10x_test
> Ben Shaw - ben_10x_test
> Cleo Hart - cleo_10x_test
> Dev Iyer - dev_10x_test
> Elsa Roth - elsa_10x_test
> Gus Lowe - gus_10x_test
> Hana Sato - hana_10x_test
> Kai Moss - kai_10x_test
> Theo Grant - theo_10x_test (freelancer)

**Claude:**

Please check each username carefully. A wrong one gives the wrong person access, and `/setup` only checks that a username exists, not who owns it.

- Noor Haddad: noor_10x_test (admin)
- Alex Kim: alex_10x_test
- Rosa Lind: rosa_10x_test
- Sana Malik: sana_10x_test
- Omar Reyes: **omar_10x_tset**. This ends in "tset", not "test". Is that right?
- Lina Berg: lina_10x_test
- Eve Moreau: no username yet
- Jon Abara: jon_10x_test
- Mei Tan: mei_10x_test
- Kofi Mensah: kofi_10x_test
- Ida Novak: ida_10x_test
- Raj Patel: raj_10x_test
- Tess Varga: tess_10x_test
- Hal Ober: hal_10x_test
- Uma Rao: uma_10x_test
- Finn Dahl: finn_10x_test
- Nia Cole: nia_10x_test
- Luca Ferri: luca_10x_test
- Ava Stone: ava_10x_test
- Max Wolf: max_10x_test
- Ivy Chen: ivy_10x_test
- Oscar Lund: oscar_10x_test
- Zara Ali: zara_10x_test
- Ben Shaw: ben_10x_test
- Cleo Hart: cleo_10x_test
- Dev Iyer: dev_10x_test
- Elsa Roth: elsa_10x_test
- Gus Lowe: gus_10x_test
- Hana Sato: hana_10x_test
- Kai Moss: kai_10x_test
- Theo Grant: theo_10x_test (freelancer, not in staff)

Eve gets no access until she has a GitHub account. I'll note that she is waiting to read Handbook and Client delivery.

Is every username spelled correctly, especially Omar's?

## Turn 14 (25.4 s)

**Admin:**

> Omar's is wrong, it's omar_10x_test. The rest are right.

**Claude:**

> `Write: <scratch>/agency/work/brain-manifest.draft.md`
> `Bash: python3 <plugin>/scripts/brain_manifest.py validate brain-manifest.draft.md`

I've checked the draft and found no problems. Here it is:

| Bundle | Owner | Can read | Can change | Checked every |
|---|---|---|---|---|
| Handbook | Noor Haddad | All 29 staff (listed below) | Noor Haddad, Alex Kim | 12 months |
| Client delivery | Sana Malik | All 29 staff, plus Theo Grant | Sana Malik, Omar Reyes, Lina Berg | 3 months |
| Finance | Rosa Lind | Rosa Lind, Alex Kim, Noor Haddad | Rosa Lind | 3 months |
| Rate card | Rosa Lind | Rosa Lind, Sana Malik, Omar Reyes, Lina Berg, Alex Kim, Noor Haddad | Rosa Lind | 1 month |
| Leadership | Alex Kim | Alex Kim, Noor Haddad, Rosa Lind | Alex Kim, Noor Haddad | 6 months |

**The 29 staff:** Noor Haddad, Alex Kim, Rosa Lind, Sana Malik, Omar Reyes, Lina Berg, Jon Abara, Mei Tan, Kofi Mensah, Ida Novak, Raj Patel, Tess Varga, Hal Ober, Uma Rao, Finn Dahl, Nia Cole, Luca Ferri, Ava Stone, Max Wolf, Ivy Chen, Oscar Lund, Zara Ali, Ben Shaw, Cleo Hart, Dev Iyer, Elsa Roth, Gus Lowe, Hana Sato and Kai Moss.

1. Each bundle becomes a private repository in 10x-test-co: `brain-handbook`, `brain-client-delivery`, `brain-finance`, `brain-rate-card` and `brain-leadership`.
2. Eve Moreau doesn't have a GitHub username yet. Until she has one, she can't read Handbook or Client delivery, which she will be able to read once she's added.
3. GitHub controls who can read and change each bundle, but not how changes are made. Nobody approves changes. Anyone who can change a bundle can do it directly, erase its history and change log, edit the original sources and alter the automatic checks.
4. Owners of the 10x-test-co organization can read and change every bundle, whatever this table says. `/setup` will tell you who they are.

Is this right?

## Turn 15 (3.7 s)

**Admin:**

> Yes, that's right.

**Claude:**

> `Bash: mv brain-manifest.draft.md brain-manifest.md && ls`

I've saved the list as `brain-manifest.md` in this folder and removed the draft.

**What happens next:**
- Nothing has been created on GitHub yet.
- You run `/setup` in Claude Code, signed in to GitHub as noor_10x_test. It first shows you a plan and makes no changes until you say yes.
- Everyone needs a GitHub account. Each person will get an invitation from GitHub by email. Eve needs to create her account first, and then she can be added.
- The file contains people's names, so keep it private.
