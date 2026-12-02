# 10x-brain: instructions for Claude Code

This repo is the `10x-brain` Claude plugin: skills, scripts and templates that turn a company's knowledge bundles into private GitHub repositories, each a small LLM-wiki in Open Knowledge Format.

## Read first, every session
1. `docs/REQUIREMENTS.md`: what and why. It wins any conflict.
2. `docs/SPEC.md`: how.
3. `docs/IMPLEMENTATION-PLAN.md`: build order. Work on one step at a time.
4. `docs/DECISIONS.md`: what's settled. Don't reopen a decision without saying so explicitly.

## How to work
- Do only the step you were asked to do. If the spec looks wrong, say so before coding, don't silently deviate.
- Anything marked **VERIFY** in the spec gets verified against the real GitHub or Claude behaviour before code depends on it; record the result in `DECISIONS.md`.
- Propose a `DECISIONS.md` entry for every choice the spec didn't make.
- Tests first for scripts. No network in unit tests; use `tests/fake_gh.py`. Live tests only under `pytest -m live`.
- Run `pytest` before calling anything done.

## Hard rules
- Scripts change GitHub; skills never improvise GitHub permission, team or protection calls.
- Never delete a repository, team or branch protection in code paths that run against a real org. Archive only, behind an explicit flag.
- Skills never write to `raw/` except adding a new source in `/sync`, and never touch `memory/index.md` or `memory/log.md`.
- `SKILL.md` bodies are plain markdown any capable agent can follow. Keep each under 3,000 words.
- No client or Parallel79 customer names anywhere in code, templates, tests or examples. Use the fictional `10x-test-co`.
- Dependencies: Python standard library plus PyYAML, and `pytest` for tests. Ask before adding anything else.
- `scripts/brain_check.py` and `scripts/brain_index.py` must stay byte-identical to their copies in `templates/bundle/.github/brain/`.

## Style
- Plain, short sentences in skills and user-facing messages. The people using this aren't technical.
- Commit messages: imperative, prefixed with the step (`S3: plan output groups widenings first`).
