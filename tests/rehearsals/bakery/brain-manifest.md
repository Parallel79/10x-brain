# Brain manifest: 10x Test Bakery

Written with /intake on 2026-12-01. Only the yaml block below is read by the scripts.

```yaml
version: 1
company: "10x Test Bakery"
github_org: "10x-test-co"
admin: { name: "Hugo Blanc", github: "hugo_10x_test" }
people:
  - { name: "Ines Duarte", github: "ines_10x_test" }
  - { name: "Paul Roux", github: "paul_10x_test" }
  - { name: "Maya Lin", github: "maya_10x_test" }
  - { name: "Ravi Nair", github: "ravi_10x_test" }
  - { name: "Zoe Klein", github: "zoe_10x_test" }
  - { name: "Leo Marsh", github: "leo_10x_test" }
  - { name: "Ana Pires", github: "ana_10x_test" }
  - { name: "Marc Weber", github: "marc_10x_test" }
groups:
  staff: ["hugo_10x_test", "ines_10x_test", "paul_10x_test", "maya_10x_test", "ravi_10x_test", "zoe_10x_test", "leo_10x_test", "ana_10x_test"]
bundles:
  - slug: "recipes"
    title: "Recipes"
    description: "Recipes, suppliers and allergen sheets."
    owner: "hugo_10x_test"
    readers: ["staff"]
    contributors: ["hugo_10x_test", "paul_10x_test"]
    review_every: "6 months"
    review: none
  - slug: "shop"
    title: "Shop"
    description: "Opening and closing, cleaning and the rota."
    owner: "ines_10x_test"
    readers: ["staff"]
    contributors: ["ines_10x_test"]
    review_every: "3 months"
    review: none
  - slug: "money"
    title: "Money"
    description: "Prices, wages and supplier contracts."
    owner: "hugo_10x_test"
    readers: ["hugo_10x_test", "ines_10x_test", "marc_10x_test"]
    contributors: ["hugo_10x_test"]
    review_every: "3 months"
    review: none
  - slug: "wholesale"
    title: "Wholesale"
    description: "Cafe customers and their standing orders."
    owner: "hugo_10x_test"
    readers: ["hugo_10x_test", "ines_10x_test"]
    contributors: ["hugo_10x_test", "ines_10x_test"]
    review_every: "1 month"
    review: none
```
