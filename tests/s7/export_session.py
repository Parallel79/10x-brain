"""Save a live, interactive Claude Code session as a transcript with real timing (IMPLEMENTATION-PLAN S7).

Not a test, and never run by pytest. In S7 a person played the admin in /intake and /setup by
typing into Claude Code; this turns that session's file into the same kind of record the
harnesses save.

    python tests/s7/export_session.py SESSION.jsonl --out tests/s7/runs/NAME

The session file is in ~/.claude/projects/<folder>/<session id>.jsonl. Writes transcript.md and
timing.json. Local paths are scrubbed. Times are the session's own timestamps, in UTC.
"""

import importlib.util
import json
import re
import sys
from datetime import datetime
from pathlib import Path

HARNESS = Path(__file__).resolve().parents[1] / "s5" / "harness.py"
_spec = importlib.util.spec_from_file_location("s5_harness", HARNESS)
harness = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(harness)


def when(stamp):
    return datetime.fromisoformat(stamp.replace("Z", "+00:00"))


def person_text(content):
    """What the person typed, or None for tool results, skill bodies and local commands."""
    if isinstance(content, list):
        texts = [b.get("text", "") for b in content if isinstance(b, dict) and b.get("type") == "text"]
        if any(isinstance(b, dict) and b.get("type") == "tool_result" for b in content):
            return None
        content = "\n".join(texts)
    if not isinstance(content, str) or not content.strip():
        return None
    command = re.search(r"<command-name>(.*?)</command-name>", content, re.DOTALL)
    if command:
        args = re.search(r"<command-args>(.*?)</command-args>", content, re.DOTALL)
        return (command.group(1).strip() + " " + (args.group(1).strip() if args else "")).strip()
    if content.lstrip().startswith(("<local-command", "<system-reminder>", "Caveat:")):
        return None
    return content.strip()


def brief(block):
    data = block.get("input") or {}
    text = data.get("command") or data.get("file_path") or data.get("skill") or json.dumps(data)
    return f"{block['name']}: {str(text)[:200]}"


def turns(lines):
    found = []
    for line in lines:
        try:
            event = json.loads(line)
        except ValueError:
            continue
        kind, stamp = event.get("type"), event.get("timestamp")
        message = event.get("message") or {}
        if kind == "user" and not event.get("isMeta"):
            text = person_text(message.get("content"))
            if text is not None:
                found.append({"person": text, "at": stamp, "end": stamp, "replies": [],
                              "tools": [], "errors": 0})
                continue
            for block in message.get("content") or []:
                if isinstance(block, dict) and block.get("is_error") and found:
                    found[-1]["errors"] += 1
        if kind == "assistant" and found:
            turn = found[-1]
            turn["end"] = stamp or turn["end"]
            for block in message.get("content") or []:
                if block.get("type") == "text" and block["text"].strip():
                    turn["replies"].append(block["text"].strip())
                elif block.get("type") == "tool_use":
                    turn["tools"].append(brief(block))
    return found


def timing(found):
    rows = []
    for i, turn in enumerate(found):
        claude = (when(turn["end"]) - when(turn["at"])).total_seconds()
        nxt = found[i + 1]["at"] if i + 1 < len(found) else None
        person = (when(nxt) - when(turn["end"])).total_seconds() if nxt else 0.0
        rows.append({"turn": i + 1, "at": turn["at"], "claude_seconds": round(claude, 1),
                     "person_seconds_after": round(person, 1), "tool_errors": turn["errors"]})
    total = (when(found[-1]["end"]) - when(found[0]["at"])).total_seconds() if found else 0
    return {"started": found[0]["at"] if found else None,
            "ended": found[-1]["end"] if found else None,
            "total_minutes": round(total / 60, 1),
            "claude_minutes": round(sum(r["claude_seconds"] for r in rows) / 60, 1),
            "person_minutes": round(sum(r["person_seconds_after"] for r in rows) / 60, 1),
            "turns": rows}


def transcript(name, found):
    lines = [f"# Run: {name}", "",
             "Fictional company. A person played the admin, typing live into an interactive Claude "
             "Code session with this plugin. Times are real. Tool calls are shown in brief.", ""]
    for i, turn in enumerate(found):
        lines += [f"## Turn {i + 1} ({turn['at']})", "", "**Person:**", "",
                  harness.quote(turn["person"]), "", "**Claude:**", ""]
        lines += [f"> `{t}`" for t in turn["tools"]]
        if turn["tools"]:
            lines.append("")
        lines += ["\n\n".join(turn["replies"]) or "(no reply)", ""]
    return harness.scrub("\n".join(lines).rstrip()) + "\n"


def main(argv):
    if len(argv) < 3 or argv[1] != "--out":
        sys.exit(__doc__)
    found = turns(Path(argv[0]).read_text(encoding="utf-8").splitlines())
    out = Path(argv[2])
    out.mkdir(parents=True, exist_ok=True)
    (out / "transcript.md").write_text(transcript(out.name, found), encoding="utf-8")
    summary = timing(found)
    (out / "timing.json").write_text(harness.scrub(json.dumps(summary, indent=2)) + "\n")
    print(json.dumps({k: v for k, v in summary.items() if k != "turns"}, indent=2))


if __name__ == "__main__":
    main(sys.argv[1:])
