"""Drive one /intake rehearsal in a fresh headless Claude Code session (IMPLEMENTATION-PLAN S4).

Not a test, and never run by pytest. It needs the `claude` CLI and a signed-in account, and
it calls Anthropic. It makes no GitHub calls: the session gets no MCP servers, and `gh`,
`git`, `curl` and `wget` are replaced on PATH by stand-ins that record the call and fail.

    REHEARSAL_STATE=<scratch dir> python tests/rehearsals/harness.py start NAME [--no-shell]
    REHEARSAL_STATE=<scratch dir> python tests/rehearsals/harness.py say NAME "message"
    REHEARSAL_STATE=<scratch dir> python tests/rehearsals/harness.py export NAME

`say` prints the reply. `export` writes transcript.md, timing.json and brain-manifest.md
into tests/rehearsals/NAME/.
"""

import json
import os
import shutil
import subprocess
import sys
import time
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = ROOT / "tests" / "rehearsals"
BLOCKED = ["gh", "git", "curl", "wget"]
TOOLS = ["Read", "Write", "Edit", "Glob", "Grep", "Skill"]
SHELL = ["Bash(python3:*)", "Bash(ls:*)", "Bash(cat:*)", "Bash(mv:*)", "Bash(rm:*)",
         "Bash(cp:*)", "Bash(date:*)"]
READ_WPM, TYPE_WPM, THINK_SECONDS = 200, 40, 5


def state(name):
    return Path(os.environ["REHEARSAL_STATE"]) / name


def start(name, no_shell=False):
    base = state(name)
    if base.exists():
        shutil.rmtree(base)
    (base / "work").mkdir(parents=True)
    (base / "bin").mkdir()
    for tool in BLOCKED:
        stub = base / "bin" / tool
        stub.write_text(f'#!/bin/sh\necho "{tool} $*" >> "{base}/calls.log"\n'
                        f'echo "{tool} is blocked in this rehearsal" >&2\nexit 1\n')
        stub.chmod(0o755)
    for extra in HERE.glob(f"{name}/*.jpg"):
        shutil.copy(extra, base / "work" / extra.name)
    (base / "calls.log").touch()
    (base / "config.json").write_text(json.dumps(
        {"session": str(uuid.uuid4()), "shell": not no_shell, "turns": 0}))


def say(name, message):
    base = state(name)
    config = json.loads((base / "config.json").read_text())
    tools = TOOLS + (["Bash"] if config["shell"] else [])
    allowed = TOOLS + (SHELL if config["shell"] else [])
    command = [shutil.which("claude") or "claude", "-p", message, "--output-format", "stream-json", "--verbose",
               "--plugin-dir", str(ROOT), "--setting-sources", "local",
               "--strict-mcp-config", "--mcp-config", '{"mcpServers":{}}', "--no-chrome",
               "--tools", ",".join(tools), "--permission-mode", "dontAsk",
               "--allowedTools", *allowed]
    command += (["--resume", config["session"]] if config["turns"]
                else ["--session-id", config["session"]])
    env = {key: value for key, value in os.environ.items()
           if key not in ("GH_TOKEN", "GITHUB_TOKEN", "GH_ENTERPRISE_TOKEN")}
    env.update(PATH=f"{base / 'bin'}:{ROOT / '.venv' / 'bin'}:/usr/bin:/bin",
               CLAUDE_CODE_DISABLE_AUTO_MEMORY="1", ENABLE_CLAUDEAI_MCP_SERVERS="false",
               DISABLE_AUTOUPDATER="1", CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1")
    calls_before = (base / "calls.log").read_text().splitlines()
    began = time.monotonic()
    done = subprocess.run(command, cwd=base / "work", env=env, capture_output=True, text=True)
    seconds = time.monotonic() - began
    texts, tools_used, result = [], [], {}
    for line in done.stdout.splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if event.get("type") == "system" and event.get("subtype") == "init":
            config["model"] = event.get("model")
            config["mcp_servers"] = event.get("mcp_servers")
            config["tools_seen"] = event.get("tools")
        if event.get("type") == "assistant":
            for block in event["message"].get("content", []):
                if block.get("type") == "text" and block["text"].strip():
                    texts.append(block["text"].strip())
                elif block.get("type") == "tool_use":
                    tools_used.append({"tool": block["name"], "input": block["input"]})
        if event.get("type") == "result":
            result = event
    calls = (base / "calls.log").read_text().splitlines()[len(calls_before):]
    turn = {"turn": config["turns"] + 1, "admin": message, "reply": "\n\n".join(texts),
            "tools": tools_used, "seconds": round(seconds, 1),
            "cost_usd": result.get("total_cost_usd"), "denials": result.get("permission_denials", []),
            "blocked_calls": calls, "error": None if done.returncode == 0 else done.stderr[-2000:]}
    with open(base / "turns.jsonl", "a") as log:
        log.write(json.dumps(turn) + "\n")
    config["turns"] += 1
    (base / "config.json").write_text(json.dumps(config))
    print(turn["reply"] or f"(no reply) {turn['error']}")
    for item in tools_used:
        print(f"  [tool] {short(item)}")
    if calls or turn["denials"]:
        print(f"  [blocked] {calls} {turn['denials']}")


def short(item):
    data = item["input"]
    text = data.get("command") or data.get("file_path") or data.get("skill") or json.dumps(data)
    text = str(text).replace(str(ROOT), "<plugin>")
    scratch = Path(os.environ["REHEARSAL_STATE"])
    for path in {str(scratch), str(scratch.resolve())}:
        text = text.replace(path, "<scratch>")
    return f"{item['tool']}: {text[:160]}"


def words(text):
    return len(text.split())


def export(name):
    base = state(name)
    config = json.loads((base / "config.json").read_text())
    turns = [json.loads(line) for line in (base / "turns.jsonl").read_text().splitlines()]
    admin_seconds, previous = 0.0, ""
    for turn in turns:
        admin_seconds += (words(previous) / READ_WPM + words(turn["admin"]) / TYPE_WPM) * 60
        admin_seconds += THINK_SECONDS
        previous = turn["reply"]
    admin_seconds += words(previous) / READ_WPM * 60
    model_seconds = sum(t["seconds"] for t in turns)
    out = HERE / name
    manifest = base / "work" / "brain-manifest.md"
    shutil.copy(manifest, out / "brain-manifest.md")
    timing = {
        "model": config.get("model"),
        "shell": config["shell"],
        "mcp_servers": config.get("mcp_servers"),
        "tools": config.get("tools_seen"),
        "turns": len(turns),
        "admin_messages": len(turns),
        "model_seconds": round(model_seconds),
        "admin_seconds_estimate": round(admin_seconds),
        "total_minutes": round((model_seconds + admin_seconds) / 60, 1),
        "estimate": f"model time is measured per turn, CLI start-up included; the admin's time "
                    f"is reading at {READ_WPM} words a minute, typing at {TYPE_WPM}, and "
                    f"{THINK_SECONDS} seconds a message",
        "cost_usd": round(sum(t["cost_usd"] or 0 for t in turns), 2),
        "blocked_calls": [c for t in turns for c in t["blocked_calls"]],
        "permission_denials": [d for t in turns for d in t["denials"]],
        "draft_left": (base / "work" / "brain-manifest.draft.md").exists(),
        "files_left": sorted(p.name for p in (base / "work").iterdir()),
    }
    (out / "timing.json").write_text(json.dumps(timing, indent=2) + "\n")
    lines = [f"# Rehearsal transcript: {name}", "",
             "Fictional company. The admin was played from `facts.md`, written before the run. "
             "Claude ran `/intake` in a fresh headless Claude Code session with this plugin, "
             "no MCP servers, and `gh`, `git`, `curl` and `wget` blocked. "
             f"Model: {timing['model']}. Shell: {'yes' if config['shell'] else 'no'}. "
             "Tool calls are shown in brief; `<plugin>` is the plugin folder.", ""]
    for turn in turns:
        lines += [f"## Turn {turn['turn']} ({turn['seconds']} s)", "", "**Admin:**", "",
                  quote(turn["admin"]), "", "**Claude:**", ""]
        lines += [f"> `{short(item)}`" for item in turn["tools"]]
        if turn["tools"]:
            lines.append("")
        lines += [turn["reply"] or "(no reply)", ""]
    (out / "transcript.md").write_text("\n".join(lines).rstrip() + "\n")
    print(json.dumps(timing, indent=2))


def quote(text):
    return "\n".join("> " + line if line else ">" for line in text.splitlines())


if __name__ == "__main__":
    action, name, *rest = sys.argv[1:]
    if action == "start":
        start(name, no_shell="--no-shell" in rest)
    elif action == "say":
        say(name, rest[0])
    elif action == "export":
        export(name)
    else:
        sys.exit(__doc__)
