# End-to-end dry run (step S7)

All content is fictional: Kestrel Cycles, a bike repair and rental shop (`facts.md`). The run changes real repositories in the `10x-e2e-test` org (Free plan, every bundle `review: none`). Results and pass/fail are in `docs/ACCEPTANCE.md`.

| Path | What |
|---|---|
| `facts.md` | What the admin knows. Written before the run; the person playing the admin answers only from it. |
| `sources/` | The three sources for `/sync`. |
| `seed_raw_edit.py` | Edits one `raw/` file on `main` as a `seed:` commit, for acceptance test 3. Run by the test operator, never by a skill. |
| `export_session.py` | Saves the live `/intake` and `/setup` session as `transcript.md` and `timing.json`. |
| `runs/<name>/` | One folder per run. Local paths are scrubbed. |

## How it runs

1. **`/intake` and `/setup`, live.** Shahed plays the admin, typing into an interactive Claude Code session in an empty folder outside this repo:

   ```
   cd ~/10x-e2e-kestrel
   PATH="<plugin>/.venv/bin:$PATH" claude --plugin-dir <plugin>
   ```

   The `.venv` puts a Python with PyYAML first on `PATH`, because this Mac's own `python3` has none. A real admin would install PyYAML first; that time isn't counted. The manifest and the setup log stay in that folder. The log holds people's names, so it is never committed.
2. **The connector app.** After `/setup`, Shahed adds the new bundle repositories to `claude-github-mcp-connector` on `10x-e2e-test`, but not `brain-admin`.
3. **Bundle skills.** `/sync`, `/query`, `/save` and `/health-check` run through `../s5/harness.py` in connector mode, with the settings in `../s5/README.md`, plus `--sources tests/s7/sources` and `export NAME --out tests/s7/runs`. Claude Code plays the contributor.

The clock starts at the admin's first `/intake` message (from the session file) and stops when the first `/sync` pull request is merged (`mergedAt` on GitHub).

## The runs (2026-12-02, claude-opus-5-5)

The admin named the bundles `shop-handbook`, `prices-and-terms` and `workshop-manual`. `prices-and-terms` stands in for `brain-finance` in acceptance test 1.

| Run | Who, bundle | What | Result |
|---|---|---|---|
| `admin` | Shahed live | `/intake`, `/setup` (stopped once to fix the manifest), and later the test 7 re-run of both | Manifest approved; 3 bundles, `brain-admin`, base permission `none`. Test 7: one widening, two writes |
| `s1` | connector, prices-and-terms | `/sync` of `rental-prices-2027.md`, pasted | PR #1, merged 15:44:30 UTC: stops the clock at 31.9 minutes |
| `s2`, `s3` | connector, prices-and-terms | Started together: the Ridgeway call (pasted) and the deposit note (a link, then pasted) | Same base `d503ac9`; PRs #2 and #3 both landed, 2 seconds apart |
| `q1` | connector, prices-and-terms | `/query`: e-bike day and deposit (two pages, filed), Ridgeway delivery, fleet insurer | Cited answers; filed as PR #4 (`origin: query`); "doesn't say" for the insurer |
| `v1` | connector, shop-handbook | `/save` of the winter hours decision | PR #1. The holiday aside was left out |
| seed | test operator | `seed_raw_edit.py 10x-e2e-test/brain-prices-and-terms raw/2026-12-02-rental-service-prices-2027.md --push` | `889cd49`; the log shows a **warn** line |
| `h1` | connector, prices-and-terms | `/health-check` | Reported the `raw/` edit and the two pages it affects; no change |
| `p1` | connector signed in as `shahed-p79` | Who am I; search the org; `/query` on both bundles; direct reads | Only `brain-shop-handbook` visible; 404 on every read of `brain-prices-and-terms`; the shop handbook answered |

Pass or fail per acceptance test: `docs/ACCEPTANCE.md`. Timing: `timing.json`. Model time for the harness runs: about 8 minutes; cost about $11.

The live check, after each change:

```
BRAIN_TEST_ORG=10x-e2e-test BRAIN_TEST_BUNDLES=prices-and-terms pytest -m live tests/test_live_sync.py
```
