"""S7 test tools: the raw/ seed and the session exporter. No network."""

import importlib.util
import json

import brain_check
import helpers
import pytest
from helpers import ROOT

S7 = ROOT / "tests" / "s7"


def load(name):
    spec = importlib.util.spec_from_file_location(name, S7 / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_sources_are_fictional_text():
    names = sorted(p.name for p in (S7 / "sources").iterdir())
    assert names == ["deposit-policy-note.md", "rental-prices-2027.md",
                     "supplier-call-transcript.md"]
    for name in names:
        text = (S7 / "sources" / name).read_text(encoding="utf-8")
        assert "Parallel79" not in text and text.endswith("\n")


def test_seed_edits_exactly_one_existing_raw_file(tmp_path, monkeypatch):
    for role in ("AUTHOR", "COMMITTER"):
        monkeypatch.setenv(f"GIT_{role}_NAME", "Test Operator")
        monkeypatch.setenv(f"GIT_{role}_EMAIL", "operator@example.co")
    seed = load("seed_raw_edit")
    repo = helpers.Repo(tmp_path / "bundle")
    helpers.scaffold(repo.path)
    repo.commit("Set up bundle")
    repo.commit("sync: prices (#1)", {"raw/2026-12-02-prices.md": "Prices.\n"})

    message = seed.plant(repo.path, "raw/2026-12-02-prices.md")
    assert message == "seed: 2026-12-02-prices.md edited after it arrived"
    newest = brain_check.commits(repo.path, "HEAD")[0]
    assert newest["subject"] == message
    assert brain_check.raw_edits(newest["changes"]) == [("M", "raw/2026-12-02-prices.md")]
    assert repo.read("raw/2026-12-02-prices.md") == "Prices.\n" + seed.LINE

    with pytest.raises(SystemExit):
        seed.plant(repo.path, "memory/index.md")
    with pytest.raises(SystemExit):
        seed.main(["10x-test-co/brain-finance", "raw/x.md"])


def test_export_keeps_what_the_person_typed_and_real_times():
    export = load("export_session")
    events = [
        {"type": "user", "timestamp": "2026-12-02T15:00:00Z", "message": {"role": "user", "content":
            "<command-message>10x-brain:intake</command-message>\n<command-name>/10x-brain:intake"
            "</command-name>\n<command-args>Hi, I'm Noor.</command-args>"}},
        {"type": "user", "isMeta": True, "timestamp": "2026-12-02T15:00:00Z",
         "message": {"role": "user", "content": [{"type": "text", "text": "skill body"}]}},
        {"type": "assistant", "timestamp": "2026-12-02T15:00:20Z", "message": {"content": [
            {"type": "tool_use", "name": "Bash", "input": {"command": "ls /Users/someone/x"}}]}},
        {"type": "user", "timestamp": "2026-12-02T15:00:21Z", "message": {"content": [
            {"type": "tool_result", "is_error": True, "content": "denied"}]}},
        {"type": "assistant", "timestamp": "2026-12-02T15:00:30Z", "message": {"content": [
            {"type": "text", "text": "What's your GitHub organization?"}]}},
        {"type": "user", "timestamp": "2026-12-02T15:01:30Z",
         "message": {"content": "10x-e2e-test"}},
        {"type": "assistant", "timestamp": "2026-12-02T15:01:40Z", "message": {"content": [
            {"type": "text", "text": "Thanks."}]}},
    ]
    found = export.turns([json.dumps(e) for e in events] + ["not json"])
    assert [t["person"] for t in found] == ["/10x-brain:intake Hi, I'm Noor.", "10x-e2e-test"]
    assert found[0]["errors"] == 1
    summary = export.timing(found)
    assert summary["started"] == "2026-12-02T15:00:00Z"
    assert summary["total_minutes"] == round(100 / 60, 1)
    assert [r["claude_seconds"] for r in summary["turns"]] == [30.0, 10.0]
    assert summary["turns"][0]["person_seconds_after"] == 60.0
    text = export.transcript("intake", found)
    assert "/Users/someone" not in text and "skill body" not in text
