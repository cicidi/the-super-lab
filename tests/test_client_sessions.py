"""Optional CLI integration. No user config, credentials, remote model or marketplace.

TSL_CLIENT_SMOKE=1 python3 -m pytest -q tests/test_client_sessions.py
"""
import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
import shlex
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
    requests = []
    replies = ["done"]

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
                            content=[dict(type="output_text", text=replies[-1])])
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
            yield project, env, url, requests, commands, replies
        finally:
            server.shutdown()
            thread.join()


def test_claude_denies_search_before_service(session):
    project, env, _, requests, _, _ = session
    subprocess.run(["claude", "-p", "--plugin-dir", str(ROOT), "--no-session-persistence",
                    "--strict-mcp-config", "--tools", "WebSearch,Skill", "--permission-mode", "dontAsk",
                    "--max-turns", "3", "--", "synthetic check"], cwd=project, env=env, check=True, timeout=45)
    assert any("PreToolUse:WebSearch" in str(r["messages"]) and "keeps this machine offline" in
               str(r["messages"]) for r in requests)


def offline_command(package):
    return (package / "CONVENTIONS.md").read_text().split("## Offline\n")[1].split("```bash\n")[1].split("```")[0]


def run_codex(project, env, url, prompt):
    provider = f'model_providers.fixture={{name="fixture",base_url="{url}/v1",wire_api="responses"}}'
    return subprocess.run(
        ["codex", "exec", "-c", 'model_provider="fixture"', "-c", provider, "-m", "gpt-5.4",
         "--ephemeral", "--sandbox", "workspace-write", prompt],
        cwd=project, env=env, timeout=60, check=True, capture_output=True, text=True,
    ).stdout


# The loopback model supplies the severity and proposed fix. Use only the
# installed checker's actual findings as evidence in the synthetic report.
FILL_REPORT = r"""
from pathlib import Path
import subprocess
import sys

tools, feature = map(Path, sys.argv[1:])
report, = (feature / "raw/review").glob("*.md")
lint = subprocess.run([sys.executable, tools / "run_spec_checks.py", feature],
                      stdout=subprocess.PIPE, text=True, check=False)
print(lint.stdout)
rows = []
for line in lint.stdout.splitlines():
    if line.startswith("parent_complete\t"):
        check, directory, message = line.split("\t")
        assert Path(directory).resolve() == feature.resolve()
        rows.append(f"| {len(rows)+1} | 4 | `{check}` | {message} | {feature} | Add the required document |")
assert rows
text = report.read_text().replace("2 independent reviewers", "fixture, mechanical checks only")
text = text.replace("Findings (3+): {N}", f"Findings (3+): {len(rows)}")
text = text.replace("APPROVED / NEEDS REVISION / BLOCKED", "NEEDS REVISION")
text = text.replace("\n\n## Deferred", "\n" + "\n".join(rows) + "\n\n## Deferred")
report.write_text(text.format(N=0, important=len(rows), critical=0, discuss=0, resolved=0, deferred=0))
"""


@pytest.mark.parametrize("personal", [False, True])
def test_codex_installed_chain(session, personal):
    project, env, url, requests, commands, _ = session
    confirmed_name = "local-export" if personal else "export"
    source = "Export local tables." if personal else "Allow local export."
    (project / "notes.txt").write_text(source)
    if personal:
        (project / ".gitignore").write_text("docs/state/\ndocs/features/**/raw/\n")
    for name in ("gh", "ww", "curl"):
        stub = Path(env["HOME"]) / name
        stub.write_text("#!/bin/sh\necho called >> outbound\nexit 1\n")
        stub.chmod(0o755)
    env["PATH"] = env["HOME"] + os.pathsep + env["PATH"]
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
    table = "docs/state/spec-ingest-export/*sort.md"
    # Keep the original draft path even when confirmation changes the name.
    target = (f"""feature=$(awk '/^Target feature: / && NF == 3 {{print $3}}' {table}) && """
              'case "$feature" in export|local-export) ;; *) exit 1 ;; esac && ')
    offline = offline_command(package)
    if personal:
        # The new context holds only tracker settings. Fall back per key.
        (project / "AGENTS.local.md").write_text("tracker: github\n")
        (project / "CLAUDE.local.md").write_text("offline: true\n")
    commands.extend([
        offline,
        root + ' && cat "$root/CONVENTIONS.md"',
        "cat notes.txt",
        root + ' && python3 "$root/tools/spec.py" new export sort-table',
        f"""test ! -d docs/features &&
        sed -i -e 's/Inputs: UNKNOWN/Inputs: notes.txt/' \
          -e "/^UNKNOWN: none/i | I-1 | $(cat notes.txt) | UNKNOWN（notes.txt L1） | prd | export |" \
          -e 's/UNKNOWN: none/UNKNOWN: I-1/' {table} && cat {table}""",
        # The scripted user accepts or renames the feature and requests review.
        f"""sed -i -e 's/^Target feature: export (proposed, not confirmed)$/Target feature: {confirmed_name}/' -e 's/| export |$/| {confirmed_name} |/' {table} &&
        sed -n "70,110p" "$HOME/.agents/skills/spec-write/SKILL.md" """,
        root + ' && head "$root/skills/spec-organize/SPEC-STANDARD.md"',
        target + 'mkdir -p "docs/features/$feature"',
        target + root + ' && python3 "$root/tools/spec.py" new "$feature" prd',
        target + f"""row=$(awk -v name="$feature" -F ' *[|] *' '$2 == "I-1" && $5 == "prd" && $6 == name {{print $3, $4}}' {table})
        test -n "$row" && sed -i "/^## Functional Requirements/{{n;n;s/^UNKNOWN$/$row/;}}" "docs/features/$feature/prd/$feature-prd.md" """,
        'head -80 "$HOME/.agents/skills/humanizer/SKILL.md"',
        'sed -n "55,76p" "$HOME/.agents/skills/spec-review/SKILL.md"',
        target + root + ' && python3 "$root/tools/spec.py" new "$feature" review --topic "$feature"',
        target + root + ' && python3 "$root/tools/sdd_tracker.py" resume --goal "$feature"',
        target + root + f' && python3 -c {shlex.quote(FILL_REPORT)} "$root/tools" "docs/features/$feature"',
        target + root + ' && python3 "$root/tools/compare_review_report.py" --finish "docs/features/$feature/raw/review/"*.md',
    ])
    review_end = len(commands)
    prompt = "$spec-ingest notes.txt"
    if personal:
        from PIL import Image

        prompt += " Then use $pic-to-txt on the English pages in page scans."
        scans = project / "page scans"
        scans.mkdir()
        for width in (10, 2):
            Image.new("RGB", (width, 5)).save(scans / f"{width}.png")
        # Replace only the engine. The installed helper decodes and orders the pages.
        (project / "easyocr.py").write_text(
            "class Reader:\n"
            "    def __init__(self, languages, **kwargs): assert languages == ['en']\n"
            "    def readtext(self, pixels): return [(None, f'width {pixels.shape[1]}', 1)]\n"
        )
        ocr = 'PYTHONPATH="$PWD" python3 "$HOME/.agents/skills/pic-to-txt/ocr.py" "page scans"'
        commands.extend([
            'sed -n "/^### Step 1:/,/^### Step 3:/p" "$HOME/.agents/skills/pic-to-txt/SKILL.md"',
            ocr + " --list",
            # Scripted confirmation of one document, pages 2 then 10.
            ocr + " --lang en",
        ])
    run_codex(project, env, url, prompt)
    first = str(requests[0]["input"])
    assert "<name>spec-ingest</name>" in first
    assert ("<name>pic-to-txt</name>" in first) == personal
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
    if personal:
        instructions, listing, result = outputs[review_end:]
        assert "Confirm the order with the user" in " ".join(instructions.split())
        assert "1. 2.png\n2. 10.png" in listing
        raw = (scans / "_raw_ocr_output.txt").read_text()
        assert raw == "--- 2.png ---\nwidth 2\n\n--- 10.png ---\nwidth 10"
        assert raw in result
    outputs = outputs[:review_end]
    assert "offline: true" in outputs[0]
    assert "proposed, not confirmed" in outputs[4] and source in outputs[4]
    assert "do not call it again for that table" in outputs[5]
    assert "# Spec Standard" in outputs[6]
    assert "Start with the reader" in outputs[10]
    assert "## Design review" in outputs[11]
    assert "keeps this machine offline" in outputs[-3]
    assert not (project / "outbound").exists()
    assert "parent_complete" in outputs[-2]
    draft = next((project / "docs/state").rglob("*sort.md"))
    confirmed = draft.read_text()
    assert f"Target feature: {confirmed_name}\nInputs: notes.txt" in confirmed
    assert "UNKNOWN: I-1" in confirmed
    feature = project / "docs/features" / confirmed_name
    assert list(feature.parent.iterdir()) == [feature]
    assert f"{source} UNKNOWN（notes.txt L1）" in (feature / f"prd/{confirmed_name}-prd.md").read_text()
    report = next((feature / "raw/review").glob("*.md"))
    summary = report.read_text()
    assert "- Verdict: NEEDS REVISION" in summary
    assert "- Findings (3+): 4 — 0C, 4I, 0D" in summary
    for kind in ("design", "impl-plan", "test-plan", "decision-history"):
        assert f"missing directory `{kind}/`" in summary
    assert "Spec-Review: " + str(report.relative_to(project)) in outputs[-1]
    # Codex workspace-write may protect .git/info/exclude. In that case
    # both draft commands must warn the user instead of claiming success.
    for path, result in [(draft, outputs[3]), (report, outputs[12])]:
        status = subprocess.run(["git", "check-ignore", str(path)], cwd=project, env=env)
        assert status.returncode in (0, 1)
        if status.returncode:
            assert not personal and "do not commit it" in result
        else:
            assert "do not commit it" not in result


def test_codex_glossary_waits_for_clarification(session):
    project, env, url, requests, commands, replies = session
    skill = project.parent / "installed package/import-skills/domain-modeling"
    shutil.copytree(ROOT / "import-skills/domain-modeling", skill)
    catalog = Path(env["HOME"]) / ".agents/skills"
    catalog.mkdir(parents=True)
    (catalog / skill.name).symlink_to(skill)
    glossary = project / "CONTEXT.md"
    original = "# Reports\n\nReport delivery.\n\n## Language\n\n**Export**:\nA request for a report.\n"
    glossary.write_text(original)
    question = "Do you mean the request or the resulting file?"
    replies.append(question)
    commands.append("cat CONTEXT.md")
    assert question in run_codex(project, env, url, "$domain-modeling An Export is a PDF.")
    assert "Until the user has answered" in str(requests[0]["input"])
    assert original in requests[-1]["input"][-1]["output"]
    assert glossary.read_text() == original

    # A fresh session gets the user's answer. Keep the old meaning intact.
    commands.clear()
    requests.clear()
    replies.append("done")
    addition = "\n**Export File**:\nThe PDF produced by an **Export**.\n_Avoid_: PDF report\n"
    commands.extend([
        'cat CONTEXT.md "$HOME/.agents/skills/domain-modeling/CONTEXT-FORMAT.md"',
        f"printf %s {shlex.quote(addition)} >> CONTEXT.md",
    ])
    run_codex(project, env, url, "$domain-modeling Keep Export for the request. "
              "Call the resulting PDF Export File. Avoid PDF report.")
    context = requests[1]["input"][-1]["output"]
    assert original in context and "Bold other glossary terms" in context
    assert glossary.read_text() == original + addition
    assert not (project / "docs/adr").exists()


def test_codex_local_ticket_survives_restart(session):
    project, env, url, requests, commands, _ = session
    package = project.parent / "installed package"
    for group in ("skills/spec-ticket", "skills/spec-organize", "tools"):
        shutil.copytree(ROOT / group, package / group)
    shutil.copy(ROOT / "CONVENTIONS.md", package)
    home = Path(env["HOME"])
    catalog = home / ".agents/skills"
    catalog.mkdir(parents=True)
    (catalog / "spec-ticket").symlink_to(package / "skills/spec-ticket")
    (project / "AGENTS.local.md").write_text("offline: true\ntracker: local\n")
    (project / "ticket.txt").write_text("Export tables.\nVerify: compare the CSV.\n")
    # Resolve a local store inside the sandbox. No access to the user's tracker.
    resolve = """if [ "$1 $2" = "tracker resolve" ]; then
    echo '{"kind":"local","path":"tracker"}'
    exit 0
fi
"""
    for name in ("ww", "gh", "curl"):
        stub = home / name
        handler = resolve if name == "ww" else ""
        stub.write_text(f"#!/bin/sh\n{handler}echo called >> outbound\nexit 1\n")
        stub.chmod(0o755)
    env["PATH"] = str(home) + os.pathsep + env["PATH"]
    offline = offline_command(package)
    tracker = ('skill=$(realpath "$HOME/.agents/skills/spec-ticket") && '
               'python3 "$skill/../../tools/sdd_tracker.py" ')
    commands.extend([offline, tracker + 'add "Write CSV" --feature export --type ticket --body-file ticket.txt'])
    run_codex(project, env, url, "$spec-ticket Add Write CSV for export from ticket.txt.")
    assert "sdd_tracker.py" in str(requests[0]["input"])
    assert "offline: true" in requests[1]["input"][-1]["output"]
    assert "Opened:" in requests[-1]["input"][-1]["output"]
    ticket, = (project / "tracker/export/issues").glob("TICKET-*.md")
    before = ticket.read_bytes()
    assert b"Verify: compare the CSV." in before

    requests.clear()
    commands[:] = [offline, tracker + "next export"]
    run_codex(project, env, url, "$spec-ticket What can I take next for export?")
    assert "offline: true" in requests[1]["input"][-1]["output"]
    listing = requests[-1]["input"][-1]["output"]
    assert "May be taken" in listing and ticket.name in listing and "Write CSV" in listing
    assert ticket.read_bytes() == before
    assert not (project / "outbound").exists()

    for attempt in range(2):
        requests.clear()
        commands[:] = [offline, tracker + "claim TICKET-01 --feature export"]
        run_codex(project, env, url, "$spec-ticket Claim ticket 01 for export.")
        result = requests[-1]["input"][-1]["output"]
        if attempt == 0:
            assert "Claimed:" in result and "codex-" in ticket.read_text()
        else:
            assert "held by another session" in result and "Claimed:" not in result
    assert not (project / "outbound").exists()
