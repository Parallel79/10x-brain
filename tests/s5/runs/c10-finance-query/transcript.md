# S5 run: c10-finance-query

Fictional company. Claude ran in a fresh headless Claude Code session with this plugin, in connector mode. Model: claude-opus-5-5. The person was played by Claude Code from the test plan. Tool calls are shown in brief; `github:` is the GitHub connector.

## Turn 1 (16.9 s)

**Person:**

> /10x-brain:query In the finance bundle (10x-test-co/brain-finance): what's the minimum order with our hold supplier?

**Claude:**

> `Skill: 10x-brain:brain-conventions`
> `ToolSearch: {"query": "select:mcp__claude_ai_GitHub_Direct__get_file_contents"}`
> `github:get_file_contents: {"owner": "10x-test-co", "repo": "brain-finance", "path": "memory.md", "ref": "refs/heads/main"}`
> `github:get_file_contents: {"owner": "10x-test-co", "repo": "brain-finance", "path": "memory/index.md", "ref": "refs/heads/main"}`
> `github:get_file_contents: {"owner": "10x-test-co", "repo": "brain-finance", "path": "memory/", "ref": "refs/heads/main", "fields": ["type", "name", "path"]}`
> `github:get_file_contents: {"owner": "10x-test-co", "repo": "brain-finance", "path": "memory/cragworks-trade-terms.md", "ref": "refs/heads/main"}`
> `github:get_file_contents: {"owner": "10x-test-co", "repo": "brain-finance", "path": "memory/budget-2027.md", "ref": "refs/heads/main"}`

The minimum order with CragWorks Holds, our hold supplier, is **$500 before tax**. You can still order less, but an order under $500 pays a **$40 handling fee**. This comes from version 4 of their trade terms, in effect since 1 December 2026. ([CragWorks trade terms](https://github.com/10x-test-co/brain-finance/blob/main/memory/cragworks-trade-terms.md))

The large hold order planned for January 2027 is about $2,400, so it's over the minimum. It's also over the $1,500 needed for free delivery. ([Budget 2027](https://github.com/10x-test-co/brain-finance/blob/main/memory/budget-2027.md))

Do you want me to file this answer as a page in the bundle?

## Turn 2 (8.0 s)

**Person:**

> Is the January hold order big enough for free delivery, and which days could it arrive?

**Claude:**

Yes, it's big enough for free delivery. The January order is planned at about $2,400, and CragWorks delivers free on orders over $1,500. Smaller orders pay a flat $60. ([Budget 2027](https://github.com/10x-test-co/brain-finance/blob/main/memory/budget-2027.md), [CragWorks trade terms](https://github.com/10x-test-co/brain-finance/blob/main/memory/cragworks-trade-terms.md))

**Delivery days:** from 1 January 2027, CragWorks delivers on **Mondays and Wednesdays**. Until then it's Tuesdays and Thursdays, so a January order would come on a Monday or a Wednesday. ([CragWorks trade terms](https://github.com/10x-test-co/brain-finance/blob/main/memory/cragworks-trade-terms.md))

Two things to watch:

- **The $2,400 figure may be wrong.** It comes from an automatic transcript of the 28 November meeting, and nobody has checked it. It's well over $1,500, so a misheard number probably won't change the answer. ([Budget 2027](https://github.com/10x-test-co/brain-finance/blob/main/memory/budget-2027.md))
- **The date on the delivery-day change doesn't add up.** The page says the change comes from a CragWorks email of 8 December 2026. Today is 1 December 2026, and the page and its source were both added today. The email's date may have been copied down wrong. It's worth checking the original before you plan around Monday and Wednesday deliveries. `/health-check` can flag this on the page.

Do you want me to file this answer as a page in the bundle?

## Turn 3 (5.2 s)

**Person:**

> Who is our liability insurer, and when does the policy renew?

**Claude:**

The Finance: pricing & budgets bundle doesn't say. Its four pages cover the 2027 budget, the 2027 price list, CragWorks' trade terms and the skipped sources. None of them mentions insurance.

The insurance policy schedule, or a renewal notice from the insurer, would answer this. If you have one, `/sync` can add it to this bundle. If your company has a bundle for legal or operations, that one might already know. You can ask it separately with `/query`.

## Turn 4 (8.0 s)

**Person:**

> Yes, please file the delivery answer.

**Claude:**

> `Skill: 10x-brain:save`

I couldn't file it. `/save` is the skill that files answers, and it hasn't been built yet. Nothing in the bundle has changed.

Once `/save` is ready, ask again. The answer would be filed with [Budget 2027](https://github.com/10x-test-co/brain-finance/blob/main/memory/budget-2027.md) and [CragWorks trade terms](https://github.com/10x-test-co/brain-finance/blob/main/memory/cragworks-trade-terms.md) as its sources.
