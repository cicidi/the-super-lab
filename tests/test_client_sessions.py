"""Optional CLI integration. No user config, credentials, remote model or marketplace.

TSL_CLIENT_SMOKE=1 python3 -m pytest -q tests/test_client_sessions.py
"""
import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
import shutil
import subprocess
import threading

import pytest

ROOT = Path(__file__).resolve().parents[1]
pytestmark = pytest.mark.skipif(os.getenv("TSL_CLIENT_SMOKE") != "1", reason="requires installed CLIs")


@pytest.fixture
def session(tmp_path):
    home = tmp_path / "home"
    project = tmp_path / "project"
    home.mkdir()
    (home / ".codex").mkdir()
    project.mkdir()
    subprocess.run(["git", "init", "-q"], cwd=project, check=True)
    (project / "AGENTS.local.md").write_text("offline: true\ntracker: github\n")
    (project / "notes.txt").write_text("Allow local export.")
    requests = []

    class Model(BaseHTTPRequestHandler):
        def do_POST(self):
            data = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            requests.append(data)
            self.send_response(200)
            if "messages" in data:
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                blocked = "keeps this machine offline" in str(data["messages"])
                item = (dict(type="text", text="done") if blocked else
                        dict(type="tool_use", id="toolu_1", name="WebSearch", input={"query": "synthetic"}))
                reply = dict(id="msg_1", type="message", role="assistant", model=data["model"],
                             content=[item], stop_reason="end_turn" if blocked else "tool_use",
                             usage=dict(input_tokens=10, output_tokens=10))
                self.wfile.write(json.dumps(reply).encode())
                return
            self.send_header("Content-Type", "text/event-stream")
            self.end_headers()
            n = len(requests) - 1
            if n < len(commands):
                item = dict(type="function_call", call_id=f"call_{n}", name="exec_command",
                            arguments=json.dumps({"cmd": commands[n], "max_output_tokens": 16000}))
            else:
                item = dict(type="message", id="msg_1", role="assistant",
                            content=[dict(type="output_text", text="done")])
            for event in [dict(type="response.created", response=dict(id=f"r{n}")),
                          dict(type="response.output_item.done", item=item),
                          dict(type="response.completed", response=dict(id=f"r{n}", status="completed", output=[item]))]:
                self.wfile.write(f"event: {event['type']}\ndata: {json.dumps(event)}\n\n".encode())

    commands = []
    with HTTPServer(("127.0.0.1", 0), Model) as server:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        url = f"http://127.0.0.1:{server.server_port}"
        env = dict(HOME=str(home), PATH=os.environ["PATH"], CODEX_HOME=str(home / ".codex"),
                   ANTHROPIC_BASE_URL=url, ANTHROPIC_API_KEY="fixture",
                   CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1", DISABLE_AUTOUPDATER="1")
        try:
            yield project, env, url, requests, commands
        finally:
            server.shutdown()
            thread.join()


def test_claude_denies_search_before_service(session):
    project, env, _, requests, _ = session
    subprocess.run(["claude", "-p", "--plugin-dir", str(ROOT), "--no-session-persistence",
                    "--strict-mcp-config", "--tools", "WebSearch,Skill", "--permission-mode", "dontAsk",
                    "--max-turns", "3", "--", "synthetic check"], cwd=project, env=env, check=True, timeout=45)
    assert any("PreToolUse:WebSearch" in str(r["messages"]) and "keeps this machine offline" in
               str(r["messages"]) for r in requests)


@pytest.mark.parametrize("personal", [False, True])
def test_codex_installed_chain(session, personal):
    project, env, url, requests, commands = session
    catalog = Path(env["HOME"]) / ".agents/skills"
    catalog.mkdir(parents=True)
    package = project.parent / "installed package"
    for group in ["skills", "import-skills", "tools"] + (["personal-skills"] if personal else []):
        shutil.copytree(ROOT / group, package / group, ignore=shutil.ignore_patterns("__pycache__"))
        for entry in (package / group).glob("*/SKILL.md"):
            (catalog / entry.parent.name).symlink_to(entry.parent)
    shutil.copy(ROOT / "CONVENTIONS.md", package)
    # Only fixed local commands. Derive the root through the installed symlink.
    root = 'root=$(dirname "$(dirname "$(dirname "$(realpath "$HOME/.agents/skills/spec-ingest/SKILL.md")")")")'
    commands.extend([
        "cat AGENTS.local.md",
        root + ' && cat "$root/CONVENTIONS.md"',
        "cat notes.txt",
        root + ' && python3 "$root/tools/spec.py" new export sort-table',
        "printf '| I-1 | Allow local export. | UNKNOWN (notes.txt L1) | prd | export |\\n' >> docs/state/spec-ingest-export/*sort.md",
        'sed -n "70,110p" "$HOME/.agents/skills/spec-write/SKILL.md"',
        root + ' && head "$root/skills/spec-organize/SPEC-STANDARD.md"',
        "mkdir -p docs/features/export",
        root + ' && python3 "$root/tools/spec.py" new export prd',
        "sed -i '/^## Functional Requirements/a Allow local export. UNKNOWN (notes.txt L1)' docs/features/export/prd/export-prd.md",
        'sed -n "55,76p" "$HOME/.agents/skills/spec-review/SKILL.md"',
        root + ' && python3 "$root/tools/spec.py" new export review --topic export',
        root + ' && python3 "$root/tools/run_spec_checks.py" docs/features/export/',
    ])
    provider = f'model_providers.fixture={{name="fixture",base_url="{url}/v1",wire_api="responses"}}'
    subprocess.run(["codex", "exec", "-c", 'model_provider="fixture"', "-c", provider, "-m", "gpt-5.4",
                    "--ephemeral", "--sandbox", "workspace-write", "$spec-ingest notes.txt"],
                   cwd=project, env=env, timeout=60, check=True)
    first = str(requests[0]["input"])
    assert "<name>spec-ingest</name>" in first
    # The model prompt may abbreviate paths or omit reference-only skills.
    rpc = [dict(id=0, method="initialize", params=dict(clientInfo=dict(name="fixture", version="1"))),
           dict(id=1, method="skills/list", params=dict(cwds=[str(project)], forceReload=True))]
    with subprocess.Popen(["codex", "app-server"], cwd=project, env=env, text=True,
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE) as client:
        try:
            for message in rpc:
                client.stdin.write(json.dumps(message) + "\n")
                client.stdin.flush()
                answer = next(r for r in map(json.loads, client.stdout) if r.get("id") == message["id"])
        finally:
            client.terminate()
    listing, = answer["result"]["data"]
    assert not listing["errors"]
    installed = {Path(s["path"]).resolve() for s in listing["skills"] if s["enabled"]}
    for entry in ROOT.glob("*/*/SKILL.md"):
        expected = entry.parent.parent.name != "personal-skills" or personal
        assert ((package / entry.relative_to(ROOT)) in installed) == expected, entry
    outputs = [r["input"][-1]["output"] for r in requests[1:]]
    assert "offline: true" in outputs[0]
    assert "do not call it again for that table" in outputs[5]
    assert "# Spec Standard" in outputs[6]
    assert "## Design review" in outputs[10]
    assert "parent_complete" in outputs[-1]
    assert "Allow local export" in next((project / "docs/state").rglob("*sort.md")).read_text()
    feature = project / "docs/features/export"
    assert "Allow local export." in (feature / "prd/export-prd.md").read_text()
    assert "Review Report" in next((feature / "raw/review").glob("*.md")).read_text()
