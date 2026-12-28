"""wayfinder's frontier lists briefs, never the tickets under the same map (wayfinder DSGN-C).

The skill held a long GraphQL command for this until 2026-12-28; now it names `next <map>` of tools/sdd_tracker.py (SDD ARD-EM).
"""

import re
from pathlib import Path

from test_sdd_tracker_fakes import ago, run, world  # noqa: F401

SKILL = (Path(__file__).resolve().parents[1] / "import-skills/wayfinder/SKILL.md").read_text(encoding="utf-8")


def test_the_command_lists_open_briefs_with_what_holds_them(world, run):
    assert "| Find the frontier | `next <map>`;" in SKILL
    m = world.issue("the map", "wayfinder:map")
    answered = world.issue("answered", "wayfinder:grilling", parent=m, state="CLOSED", reason="COMPLETED")
    ticket = world.issue("a ticket", "ready-for-agent", parent=m)
    held = world.issue("held", "wayfinder:task", "claimed", parent=m, comments=[(ago(1), "claimed-by: other @ tree x")])
    dropped = world.issue("dropped", "wayfinder:task", parent=m, state="CLOSED", reason="NOT_PLANNED")
    stuck = world.issue("stuck", "wayfinder:grilling", parent=m, waits=[answered, dropped])
    waits = world.issue("waits", "wayfinder:research", parent=m, waits=[held])
    free = world.issue("free", "wayfinder:grilling", parent=m, waits=[answered])
    code, said = run("next", m)
    may, _, rest = said.partition("Wait:")
    assert code == 0 and re.findall(r"(?m)^  #(\d+)", may) == [free]
    assert re.findall(r"(?m)^  #(\d+)", rest) == [held, stuck, waits]
    assert f"#{ticket} " not in said and f"#{answered} answered" not in said
    assert re.search(rf"#{held} held.*other @ tree", rest) and re.search(rf"#{waits} waits.*#{held}, which is open", rest)
    assert re.search(rf"#{stuck} stuck.*#{dropped}, which was closed as not planned.*rule it out of scope too", rest)


def test_a_local_map_keeps_the_handoffs_that_are_there(world, run):
    assert '`add "<title>" --type map --body-file <file>`' in SKILL
    world.use_local()
    world.local.mkdir(parents=True)
    kept = "## Handoff — 2026-12-01 — work @ code\n- phase: Map\n\n## Handoff — 2026-12-02 — work @ code\n- phase: Map\n"
    (world.local / "map.md").write_text(f"# demo\n\n{kept}")
    body = world.file("m.md", "phase: Map\nfeature: demo\nlast_action: 2026-12-03 — made\n\n## Destination\n\nThere.\n")
    assert run("add", "The map", "--type", "map", "--body-file", str(body))[0] == 0
    text = (world.local / "map.md").read_text()
    assert text.endswith(kept) and text.index("## Destination") < text.index("## Handoff")
