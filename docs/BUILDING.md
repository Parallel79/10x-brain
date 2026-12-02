# Building the plugin

For people changing the 10x Brain plugin itself. Admins and staff don't need this page.

## Setup

```bash
git clone https://github.com/Parallel79/10x-brain.git
cd 10x-brain
python3 -m venv .venv && . .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install --group dev        # pip 25.1 or newer
pytest
```

Live tests change nothing, and run only against the test organizations: `pytest -m live` (see `docs/SPEC.md` section 9).

To try the plugin from your copy: `claude --plugin-dir .`

## Docs

- `CLAUDE.md`: rules for building this repo with Claude Code. Read it first.
- `docs/REQUIREMENTS.md`: what and why
- `docs/SPEC.md`: how
- `docs/IMPLEMENTATION-PLAN.md`: build order, S0 to S8, then T
- `docs/DECISIONS.md`: what's settled
- `docs/ACCEPTANCE.md`: acceptance test results

## Releases

`.claude-plugin/plugin.json`, `pyproject.toml` and `templates/bundle/.github/brain/VERSION` carry the same version. A test checks it. Raising the version makes the next `/setup` plan show "update CI files" on every existing bundle.
