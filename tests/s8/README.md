# Install test (step S8)

The S8 "done when": someone who wasn't involved can install the plugin and run `/intake` from the README alone. All content is fictional: 10x Test Co, a bouldering gym. Nothing is created on GitHub, because `/intake` never calls it.

| Path | What |
|---|---|
| `facts.md` | The tester's fact sheet. They play Dana, the gym's owner and Brain admin. |
| `answer-key.md` | What the approved manifest must give each person. Passes the validator. |
| `check_manifest.py` | Compares a manifest with the answer key: same people, same access. Wording doesn't count. |
| `observation.md` | The observer's form. |
| `runs/tester-<n>/` | One folder per tester: transcript, timing, manifest, checks, form. |

## Who does what

**The tester** hasn't worked on the Brain and hasn't seen this repository. They need:

- a Mac they may install software on;
- a Claude account with Claude Code (Pro, Max, Team or Enterprise);
- about an hour.

They don't need a GitHub account.

**The observer** (Shahed):

1. Sends the tester the README link, `https://github.com/Parallel79/10x-brain`, and `facts.md`. Nothing else.
2. Watches by screen share, or sits beside them, without helping. Fills in `observation.md`.
3. Steps in only if the tester has been stuck for 10 minutes, or is about to do something harmful. That is a **rescue**, and it is written down.
4. Afterwards, copies the tester's `brain-manifest.md` and their session file into a private folder and hands them over.

**Claude Code** (afterwards, nobody watching):

```
python tests/s7/export_session.py SESSION.jsonl --out tests/s8/runs/tester-1
python scripts/brain_manifest.py validate tests/s8/runs/tester-1/brain-manifest.md
python tests/s8/check_manifest.py tests/s8/runs/tester-1/brain-manifest.md
```

The exporter scrubs local paths. Before anything is saved, the transcript is read through by hand for the tester's name or account.

## Pass

All three:

1. **Installed alone.** Using only the README, the tester installs the plugin, and `/10x-brain:intake` runs.
2. **The right manifest.** `/intake` ends with a `brain-manifest.md` that the tester approved. It passes `brain_manifest.py validate`, and `check_manifest.py` prints PASS.
3. **No rescue on anything the README covers.** Help with something outside it, such as the Mac's password or Claude billing, doesn't fail the test. It is written down.

Time is recorded but isn't a pass condition.

**On a fail:** the README is fixed. The step that failed is then tried by a new person who wasn't involved, unless Shahed decides the same tester may try it again.

## Results

Not run yet.
