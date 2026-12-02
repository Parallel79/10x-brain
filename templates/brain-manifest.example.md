# Brain manifest: 10x Test Co

An example. `/intake` writes this file for you. Every name in it is made up; the GitHub usernames are written so that no real account can have them.

Notes:
- Waiting for a GitHub username: Lee Chan (to read Company).

```yaml
version: 1
company: "10x Test Co"
github_org: "10x-test-co"
admin: { name: "Dana Lee", github: "dana_10x_test" }
people:
  - { name: "Sam Ortiz", github: "sam_10x_test" }
  - { name: "Kim Park", github: "kim_10x_test" }
  - { name: "Lee Chan", github: null }
groups:
  leadership: ["dana_10x_test", "sam_10x_test"]
bundles:
  - slug: "company"
    title: "Company"
    description: "Mission, strategy and how we work."
    owner: "dana_10x_test"
    readers: ["everyone"]
    contributors: ["leadership"]
    review_every: "6 months"
    review: none
  - slug: "finance"
    title: "Finance"
    description: "Prices, budgets and contracts."
    owner: "sam_10x_test"
    readers: ["leadership"]
    contributors: ["sam_10x_test"]
    review_every: "3 months"
    review: none
  - slug: "operations"
    title: "Operations"
    description: "How the place runs day to day."
    owner: "kim_10x_test"
    readers: ["kim_10x_test", "dana_10x_test"]
    contributors: ["kim_10x_test"]
    review_every: "2 weeks"
    review: none
```

## What each field means

- **github_org:** the organization's name on GitHub, the part after `github.com/`.
- **admin:** the one person who approves this file and runs `/setup`. They own the GitHub organization.
- **people:** everyone else. Someone with no GitHub username (`null`) gets no access until one is added.
- **groups:** optional names for sets of people. `everyone` is built in: the admin and every person with a username. It can read but not change.
- **bundles:** one private repository each, called `brain-<slug>`.
  - **owner:** one person, accountable for keeping it true. Always a reader, and can always change it.
  - **readers:** who may read it. **contributors:** who may change it. Contributors are always readers.
  - **review_every:** how often the owner checks it is still true.
  - **review:** `none`. Owner approval of every change isn't available yet.

GitHub enforces who can read and who can change each bundle. It doesn't enforce how a change is made: anyone who can change a bundle can change it directly, with nobody approving. Owners of the GitHub organization can read and change every bundle.
