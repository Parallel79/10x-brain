# Answer key: 10x Test Co

What the tester's approved `brain-manifest.md` must say, from `facts.md`. Compare the people, not the wording.

- Slugs, titles, descriptions and the order of lists may differ.
- `readers` may use `everyone` or list the three usernames. Either way, it must expand to the same people.
- Kim Brown is in `people` with `github: null`, and on no list. A note says Kim is waiting for a username.
- Every bundle is `review: none`, with no `deputy`.

| Bundle | Owner | Can read | Can change | Checked every |
|---|---|---|---|---|
| Front desk | dana_10x_test | dana_10x_test, lee_10x_test, sam_10x_test | dana_10x_test, lee_10x_test | 6 months |
| Route setting | sam_10x_test | dana_10x_test, lee_10x_test, sam_10x_test | dana_10x_test, sam_10x_test | 3 months |

```yaml
version: 1
company: "10x Test Co"
github_org: "10x-test-co"
admin: { name: "Dana Moss", github: "dana_10x_test" }
people:
  - { name: "Lee Park", github: "lee_10x_test" }
  - { name: "Sam Ortiz", github: "sam_10x_test" }
  - { name: "Kim Brown", github: null }
bundles:
  - slug: "front-desk"
    title: "Front desk"
    description: "Prices, opening hours and safety rules for customers."
    owner: "dana_10x_test"
    readers: ["everyone"]
    contributors: ["dana_10x_test", "lee_10x_test"]
    review_every: "6 months"
    review: none
  - slug: "route-setting"
    title: "Route setting"
    description: "How to set and reset routes, and the hold supplier's terms."
    owner: "sam_10x_test"
    readers: ["dana_10x_test", "lee_10x_test", "sam_10x_test"]
    contributors: ["dana_10x_test", "sam_10x_test"]
    review_every: "3 months"
    review: none
```
