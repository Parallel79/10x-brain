# Brain manifest: 10x Test Co

Only the block below is read by the scripts.

```yaml
version: 1
company: 10x Test Co
github_org: 10x-test-co
admin: { name: Dana Lee, github: danalee }
people:
  - { name: Sam Ortiz, github: samortiz, email: sam@example.co }
  - { name: Kim Park, github: kimpark }
groups:
  leadership: [danalee]
bundles:
  - slug: company
    title: Company
    description: Mission, strategy and how we work.
    owner: danalee
    readers: [everyone]
    contributors: [leadership]
    review_every: 6 months
    review: none
  - slug: finance
    title: "Finance: pricing & budgets"
    description: Pricing, budgets and contracts.
    owner: samortiz
    readers: [samortiz, danalee]
    contributors: [samortiz]
    review_every: 3 months
    review: none
  - slug: operations
    title: Operations
    description: How the place runs day to day.
    owner: kimpark
    readers: [kimpark, samortiz]
    contributors: [kimpark]
    review_every: 2 weeks
    review: none
```
