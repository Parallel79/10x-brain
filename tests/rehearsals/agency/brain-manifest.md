# Brain manifest: 10x Test Agency

Written with /intake on 2026-12-01. Only the yaml block below is read by the scripts.

Notes:
- Waiting for a GitHub username: Eve Moreau (to read Handbook, Client delivery).

```yaml
version: 1
company: "10x Test Agency"
github_org: "10x-test-co"
admin: { name: "Noor Haddad", github: "noor_10x_test" }
people:
  - { name: "Alex Kim", github: "alex_10x_test" }
  - { name: "Rosa Lind", github: "rosa_10x_test" }
  - { name: "Sana Malik", github: "sana_10x_test" }
  - { name: "Omar Reyes", github: "omar_10x_test" }
  - { name: "Lina Berg", github: "lina_10x_test" }
  - { name: "Eve Moreau", github: null }
  - { name: "Jon Abara", github: "jon_10x_test" }
  - { name: "Mei Tan", github: "mei_10x_test" }
  - { name: "Kofi Mensah", github: "kofi_10x_test" }
  - { name: "Ida Novak", github: "ida_10x_test" }
  - { name: "Raj Patel", github: "raj_10x_test" }
  - { name: "Tess Varga", github: "tess_10x_test" }
  - { name: "Hal Ober", github: "hal_10x_test" }
  - { name: "Uma Rao", github: "uma_10x_test" }
  - { name: "Finn Dahl", github: "finn_10x_test" }
  - { name: "Nia Cole", github: "nia_10x_test" }
  - { name: "Luca Ferri", github: "luca_10x_test" }
  - { name: "Ava Stone", github: "ava_10x_test" }
  - { name: "Max Wolf", github: "max_10x_test" }
  - { name: "Ivy Chen", github: "ivy_10x_test" }
  - { name: "Oscar Lund", github: "oscar_10x_test" }
  - { name: "Zara Ali", github: "zara_10x_test" }
  - { name: "Ben Shaw", github: "ben_10x_test" }
  - { name: "Cleo Hart", github: "cleo_10x_test" }
  - { name: "Dev Iyer", github: "dev_10x_test" }
  - { name: "Elsa Roth", github: "elsa_10x_test" }
  - { name: "Gus Lowe", github: "gus_10x_test" }
  - { name: "Hana Sato", github: "hana_10x_test" }
  - { name: "Kai Moss", github: "kai_10x_test" }
  - { name: "Theo Grant", github: "theo_10x_test" }
groups:
  staff: ["noor_10x_test", "alex_10x_test", "rosa_10x_test", "sana_10x_test", "omar_10x_test", "lina_10x_test", "jon_10x_test", "mei_10x_test", "kofi_10x_test", "ida_10x_test", "raj_10x_test", "tess_10x_test", "hal_10x_test", "uma_10x_test", "finn_10x_test", "nia_10x_test", "luca_10x_test", "ava_10x_test", "max_10x_test", "ivy_10x_test", "oscar_10x_test", "zara_10x_test", "ben_10x_test", "cleo_10x_test", "dev_10x_test", "elsa_10x_test", "gus_10x_test", "hana_10x_test", "kai_10x_test"]
bundles:
  - slug: "handbook"
    title: "Handbook"
    description: "How we work, HR policies, holidays and tools."
    owner: "noor_10x_test"
    readers: ["staff"]
    contributors: ["noor_10x_test", "alex_10x_test"]
    review_every: "12 months"
    review: none
  - slug: "client-delivery"
    title: "Client delivery"
    description: "Project playbooks, brief templates and our delivery process."
    owner: "sana_10x_test"
    readers: ["staff", "theo_10x_test"]
    contributors: ["sana_10x_test", "omar_10x_test", "lina_10x_test"]
    review_every: "3 months"
    review: none
  - slug: "finance"
    title: "Finance"
    description: "Budgets, salaries, contracts and invoices."
    owner: "rosa_10x_test"
    readers: ["rosa_10x_test", "alex_10x_test", "noor_10x_test"]
    contributors: ["rosa_10x_test"]
    review_every: "3 months"
    review: none
  - slug: "rate-card"
    title: "Rate card"
    description: "The rates project leads use to quote clients."
    owner: "rosa_10x_test"
    readers: ["rosa_10x_test", "sana_10x_test", "omar_10x_test", "lina_10x_test", "alex_10x_test", "noor_10x_test"]
    contributors: ["rosa_10x_test"]
    review_every: "1 month"
    review: none
  - slug: "leadership"
    title: "Leadership"
    description: "Strategy, board notes and hiring plans."
    owner: "alex_10x_test"
    readers: ["alex_10x_test", "noor_10x_test", "rosa_10x_test"]
    contributors: ["alex_10x_test", "noor_10x_test"]
    review_every: "6 months"
    review: none
```
