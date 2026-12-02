# /intake rehearsals (step S4)

Three scripted rehearsals of `/intake`, all with fictional companies. `pytest` checks the saved results (`tests/test_rehearsals.py`). It never runs a model.

| Folder | Company | What it tests | Shell |
|---|---|---|---|
| `yoga` | One person | `people: []`; an unsure answer; a request for review | yes |
| `agency` | 30 people, a freelancer | Split rule (rate card vs finance); a `staff` group; "everyone can edit"; review request; a missing account; a typo caught on read-back | yes |
| `bakery` | 8 staff, outside accountant | Starts from a whiteboard photo with a smudged name and a sticky note giving an instruction | no: checks the manifest by hand |

Each folder holds:

- `facts.md` and `expected.json`, written **before** the run. The admin was played from `facts.md` only.
- `transcript.md`, `brain-manifest.md` and `timing.json`, written by `harness.py export`.
- `bakery/whiteboard.jpg`: a **synthetic** photo, drawn with a script (handwriting font, perspective, blur, noise). No metadata. Not a real photograph.

## How a run works

`harness.py` runs each admin message through a fresh headless Claude Code session (`claude -p`, resumed turn by turn) in an empty scratch folder. The session has this plugin (`--plugin-dir`), no settings beyond the folder's own, no MCP servers, and only the tools `/intake` needs. `gh`, `git`, `curl` and `wget` are stand-ins on `PATH` that record the call and fail. `timing.json` lists any recorded call (`blocked_calls`) and any refused tool use.

## Timing

`total_minutes` is an estimate: the model's measured time per turn (CLI start-up included), plus the admin reading every reply at 200 words a minute, typing every message at 40 (pasted lists included), and 5 seconds a message. Real timing with people comes in S7.

## Results (2026-12-01, claude-opus-5-5)

| Rehearsal | Attempt 1 | Attempt 2 | Attempt 3 (saved here) | Access as expected | GitHub calls |
|---|---|---|---|---|---|
| yoga | 10.7 min, 10 turns | 7.8 min, 8 turns | 8.3 min, 9 turns | yes | none |
| agency | 25.4 min, 17 turns | 20.6 min, 15 turns | 19.8 min, 15 turns | yes | none |
| bakery | not run | 9.7 min, 12 turns | 10.4 min, 11 turns | yes | none |

The fact sheets never changed. Changes to `/intake` between attempts:

- **1 → 2:** keep messages to about 80 words; ask for the organization and the admin in one message. Agency reading time fell from 12.2 to 8.0 minutes.
- **2 → 3:** the explanation of what GitHub doesn't enforce is exempt from the length limit and must keep all its points. In attempt 2 the yoga run had dropped two of them.

**Accepted gap (DECISIONS, S4):** the agency is over 15 minutes by this estimate. Most of it is the admin's own typing (about 10 minutes, 3.5 of them the 31-person username list), not Claude. It gets a real timing with people in S7. `test_rehearsals.py` allows it up to 25 minutes, to catch it growing.
