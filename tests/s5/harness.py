"""Drive the bundle skills in a fresh headless Claude Code session (IMPLEMENTATION-PLAN S5, S6).

Not a test, and never run by pytest. It needs the `claude` CLI and a signed-in account, it calls
Anthropic, and it changes real bundles in the test org through the person's own GitHub access.

    S5_STATE=<scratch dir> python tests/s5/harness.py start NAME --mode connector|local [--config-dir DIR] [--search] [--sources DIR]
    S5_STATE=<scratch dir> python tests/s5/harness.py say NAME "message"
    S5_STATE=<scratch dir> python tests/s5/harness.py export NAME [--out DIR]

Modes:
- connector: the person's claude.ai GitHub connector ("GitHub Direct") and no shell. Only the
  connector tools the skills use are allowed; everything else is refused without asking.
- local: a shell limited to git, `gh pr`, `gh repo clone` and python3; no connectors.

In a message, {{paste:FILE}} is replaced by the file's exact text, as if the person pasted it.
Every source in tests/s5/sources/ (or `--sources DIR`) is copied into the session's folder, so
"the file price-list-2027.pdf" can be given by name. `--config-dir` runs as another Claude account
(CLAUDE_CONFIG_DIR). `--search` also allows the connector's repository and code search.
`--out` saves the run under DIR/NAME instead of tests/s5/runs/NAME.
"""

import json
import os
import re
import shutil
import subprocess
import sys
import time
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = ROOT / "tests" / "s5"
PREFIX = "mcp__claude_ai_GitHub_Direct__"
CONNECTOR = ["get_file_contents", "create_branch", "push_files", "delete_file",
             "create_pull_request", "merge_pull_request", "list_pull_requests",
             "pull_request_read", "list_commits", "get_commit", "list_branches", "update_pull_request"]
SEARCH = ["search_repositories", "search_code", "get_me"]
NEVER = ["delete_repository", "create_repository", "fork_repository"]
BASE_TOOLS = ["Read", "Glob", "Grep", "Skill", "ToolSearch"]
LOCAL_TOOLS = BASE_TOOLS + ["Write", "Edit", "Bash"]
NO_SHELL = ["Bash", "Write", "Edit", "NotebookEdit", "WebFetch", "WebSearch", "Task", "Agent"]
LOCAL_ALLOWED = ["Bash(git:*)", "Bash(gh pr:*)", "Bash(gh repo clone:*)", "Bash(python3:*)",
                 "Bash(cd:*)", "Bash(ls:*)", "Bash(cat:*)", "Bash(cp:*)", "Bash(mkdir:*)",
                 "Bash(date:*)", "Bash(shasum:*)", "Bash(pwd)", "Bash(gh auth status:*)",
                 "Bash(head:*)", "Bash(tail:*)", "Bash(wc:*)", "Bash(cmp:*)", "Bash(diff:*)",
                 "Bash(grep:*)", "Bash(find:*)", "Bash(echo:*)", "Bash(test:*)", "Bash(sed -n:*)"]


def state(name):
    return Path(os.environ["S5_STATE"]) / name


def start(name, mode, config_dir=None, search=False, sources=None):
    base = state(name)
    if base.exists():
        shutil.rmtree(base)
    (base / "work").mkdir(parents=True)
    for source in Path(sources or HERE / "sources").iterdir():
        shutil.copy(source, base / "work" / source.name)
    (base / "config.json").write_text(json.dumps(
        {"session": str(uuid.uuid4()), "mode": mode, "turns": 0, "search": search,
         "config_dir": str(Path(config_dir).expanduser()) if config_dir else None}))


def command_for(config, message):
    command = [shutil.which("claude") or "claude", "-p", message, "--output-format", "stream-json",
               "--verbose", "--plugin-dir", str(ROOT), "--setting-sources", "local", "--no-chrome",
               "--permission-mode", "dontAsk"]
    if config["mode"] == "connector":
        # No --tools here: in a headless run it also drops every MCP server (seen in S5).
        # dontAsk refuses anything not allowed; the shell and file writes are removed outright.
        allowed = [PREFIX + t for t in CONNECTOR + (SEARCH if config["search"] else [])]
        command += ["--allowedTools", *BASE_TOOLS, *allowed,
                    "--disallowedTools", *NO_SHELL, *[PREFIX + t for t in NEVER]]
    else:
        command += ["--strict-mcp-config", "--mcp-config", '{"mcpServers":{}}',
                    "--tools", ",".join(LOCAL_TOOLS), "--allowedTools",
                    *[t for t in LOCAL_TOOLS if t != "Bash"], *LOCAL_ALLOWED]
    command += (["--resume", config["session"]] if config["turns"]
                else ["--session-id", config["session"]])
    return command


def environment(config):
    env = {k: v for k, v in os.environ.items()
           if k not in ("GH_TOKEN", "GITHUB_TOKEN", "GH_ENTERPRISE_TOKEN", "CLAUDECODE")}
    env.update(CLAUDE_CODE_DISABLE_AUTO_MEMORY="1", DISABLE_AUTOUPDATER="1",
               PATH=f"{ROOT / '.venv' / 'bin'}:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin")
    if config["mode"] == "local":
        env["ENABLE_CLAUDEAI_MCP_SERVERS"] = "false"
    else:
        # Each turn is a new process. Without these, claude.ai connectors are still connecting
        # when a resumed turn starts, and the model says GitHub is gone (seen in S5).
        env.update(MCP_CONNECTION_NONBLOCKING="false", CLAUDE_CODE_MCP_CONNECTOR_PREWAIT_MS="20000")
    if config["config_dir"]:
        env["CLAUDE_CONFIG_DIR"] = config["config_dir"]
    return env


def expand(message, work):
    return re.sub(r"\{\{paste:([^}]+)\}\}",
                  lambda m: (work / m.group(1)).read_text(encoding="utf-8"), message)


def say(name, message):
    base = state(name)
    config = json.loads((base / "config.json").read_text())
    text = expand(message, base / "work")
    began = time.monotonic()
    done = subprocess.run(command_for(config, text), cwd=base / "work",
                          env=environment(config), capture_output=True, text=True)
    seconds = time.monotonic() - began
    texts, tools_used, results, result = [], [], {}, {}
    for line in done.stdout.splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if event.get("type") == "system" and event.get("subtype") == "init":
            config["model"] = event.get("model")
            config["mcp_servers"] = event.get("mcp_servers")
        if event.get("type") == "assistant":
            for block in event["message"].get("content", []):
                if block.get("type") == "text" and block["text"].strip():
                    texts.append(block["text"].strip())
                elif block.get("type") == "tool_use":
                    tools_used.append({"id": block["id"], "tool": block["name"],
                                       "input": block["input"]})
        if event.get("type") == "user":
            for block in event["message"].get("content", []):
                if isinstance(block, dict) and block.get("type") == "tool_result":
                    content = block.get("content")
                    if isinstance(content, list):
                        content = " ".join(c.get("text", "") for c in content if isinstance(c, dict))
                    results[block["tool_use_id"]] = {"error": bool(block.get("is_error")),
                                                     "text": str(content)[:600]}
        if event.get("type") == "result":
            result = event
    for item in tools_used:
        item["result"] = results.get(item.pop("id"))
    turn = {"turn": config["turns"] + 1, "person": message, "reply": "\n\n".join(texts),
            "tools": tools_used, "seconds": round(seconds, 1),
            "cost_usd": result.get("total_cost_usd"), "denials": result.get("permission_denials", []),
            "error": None if done.returncode == 0 else (done.stderr or done.stdout)[-2000:]}
    with open(base / "turns.jsonl", "a") as log:
        log.write(json.dumps(turn) + "\n")
    config["turns"] += 1
    (base / "config.json").write_text(json.dumps(config))
    print(turn["reply"] or f"(no reply) {turn['error']}")
    for item in tools_used:
        flag = " [error]" if item["result"] and item["result"]["error"] else ""
        print(f"  [tool]{flag} {short(item)}")
    if turn["denials"]:
        print(f"  [denied] {json.dumps(turn['denials'])[:800]}")


def short(item):
    data = dict(item["input"])
    for key in ("content", "files", "body"):
        if key in data:
            data[key] = f"<{len(json.dumps(data[key]))} chars>"
    text = data.get("command") or data.get("file_path") or data.get("skill") or json.dumps(data)
    text = str(text).replace(str(ROOT), "<plugin>").replace(os.environ["S5_STATE"], "<scratch>")
    return f"{item['tool'].replace(PREFIX, 'github:')}: {text[:200]}"


def export(name, out_dir=None):
    base = state(name)
    config = json.loads((base / "config.json").read_text())
    turns = [json.loads(line) for line in (base / "turns.jsonl").read_text().splitlines()]
    out = (Path(out_dir) if out_dir else HERE / "runs") / name
    out.mkdir(parents=True, exist_ok=True)
    summary = {"model": config.get("model"), "mode": config["mode"],
               "mcp_servers": config.get("mcp_servers"), "turns": len(turns),
               "model_seconds": round(sum(t["seconds"] for t in turns)),
               "cost_usd": round(sum(t["cost_usd"] or 0 for t in turns), 2),
               "permission_denials": [d for t in turns for d in t["denials"]],
               "tool_errors": [short(i) for t in turns for i in t["tools"]
                               if i["result"] and i["result"]["error"]]}
    (out / "run.json").write_text(scrub(json.dumps(summary, indent=2)) + "\n")
    lines = [f"# Run: {name}", "",
             f"Fictional company. Claude ran in a fresh headless Claude Code session with this plugin, "
             f"in {config['mode']} mode. Model: {summary['model']}. The person was played by Claude "
             "Code from the test plan. Tool calls are shown in brief; `github:` is the GitHub connector.",
             ""]
    for turn in turns:
        lines += [f"## Turn {turn['turn']} ({turn['seconds']} s)", "", "**Person:**", "",
                  quote(turn["person"]), "", "**Claude:**", ""]
        lines += [f"> `{short(i)}`" + (" (error)" if i["result"] and i["result"]["error"] else "")
                  for i in turn["tools"]]
        if turn["tools"]:
            lines.append("")
        lines += [turn["reply"] or "(no reply)", ""]
    (out / "transcript.md").write_text(scrub("\n".join(lines).rstrip()) + "\n")
    print(json.dumps(summary, indent=2))


def scrub(text):
    """Keep local paths, and the user name in them, out of saved runs."""
    text = re.sub(r"/private/tmp/claude-\d+/[^\s\"'`)]*", "<tmp>", text)
    text = re.sub(r"/(?:private/)?tmp/[^\s\"'`)]*", "<tmp>", text)
    return re.sub(r"/Users/[^/\s\"'`]+", "~", text)


def quote(text):
    return "\n".join("> " + line if line else ">" for line in text.splitlines())


if __name__ == "__main__":
    action, name, *rest = sys.argv[1:]
    if action == "start":
        mode = rest[rest.index("--mode") + 1]
        config_dir = rest[rest.index("--config-dir") + 1] if "--config-dir" in rest else None
        sources = rest[rest.index("--sources") + 1] if "--sources" in rest else None
        start(name, mode, config_dir, "--search" in rest, sources)
    elif action == "say":
        say(name, rest[0])
    elif action == "export":
        export(name, rest[rest.index("--out") + 1] if "--out" in rest else None)
    else:
        sys.exit(__doc__)
