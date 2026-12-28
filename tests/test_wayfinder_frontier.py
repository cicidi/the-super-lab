"""wayfinder's frontier command lists briefs, never the tickets under the same map (wayfinder DSGN-C)."""

import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

SKILL = (Path(__file__).resolve().parents[1] / "import-skills/wayfinder/SKILL.md").read_text(encoding="utf-8")


def _issue(number, state, *labels, blocked_by=()):
    return {"number": number, "title": f"t{number}", "state": state, "labels": {"nodes": [{"name": n} for n in labels]},
            "blockedBy": {"nodes": [{"number": n, "state": s, "stateReason": r} for n, s, r in blocked_by]}}


@pytest.mark.skipif(not shutil.which("jq"), reason="gh has jq built in; the test needs the program")
def test_the_command_lists_open_briefs_with_what_holds_them():
    command = re.search(r"```bash\n\s*(gh api graphql .*)\n", SKILL[SKILL.index("### Frontier commands"):])[1]
    nodes = [
        _issue(1, "CLOSED", "wayfinder:grilling"),
        _issue(2, "OPEN", "feature:f"),                                   # the parent ticket
        _issue(3, "OPEN", "ready-for-agent"),                             # a ticket
        _issue(4, "OPEN", "wayfinder:task", "claimed"),
        _issue(5, "OPEN", "wayfinder:grilling", blocked_by=[(1, "CLOSED", "COMPLETED"), (6, "CLOSED", "NOT_PLANNED")]),
        _issue(7, "OPEN", "wayfinder:research", blocked_by=[(4, "OPEN", None)]),
        _issue(8, "OPEN", "wayfinder:grilling", blocked_by=[(1, "CLOSED", "COMPLETED")]),
    ]
    reply = {"data": {"repository": {"issue": {"subIssues": {"totalCount": 120, "nodes": nodes,
                                                                       "pageInfo": {"hasNextPage": True, "endCursor": "abc"}}}}}}
    run = subprocess.run(["jq", "-r", re.search(r"--jq '(.*)'$", command)[1]], input=json.dumps(reply),
                         capture_output=True, text=True, check=True)
    assert run.stdout.splitlines() == [
        "sub-issues: 120, read: 7",
        "next page: -f a=abc",
        "#4\tt4\tclaimed\t",
        "#5\tt5\tfree\twaits for #6 NOT_PLANNED",
        "#7\tt7\tfree\twaits for #4 OPEN",
        "#8\tt8\tfree\t",
    ]


def test_a_local_map_keeps_the_handoffs_that_are_there():
    local = SKILL[SKILL.index("**Offline and tests"):]
    assert "keep every handoff" in local[:local.index("\n\n- ")]
