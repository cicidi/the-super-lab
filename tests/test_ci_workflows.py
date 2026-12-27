"""master requires these two checks (spec-checks ARD-F): each must start on every pull request."""
from pathlib import Path

import pytest
import yaml

WORKFLOWS = Path(__file__).resolve().parents[1] / ".github/workflows"


@pytest.mark.parametrize("name, job", [("skills-check.yml", "check-skills"), ("sdd-mechanical.yml", "mechanical")])
def test_a_required_check_starts_on_every_pull_request(name, job):
    flow = yaml.safe_load((WORKFLOWS / name).read_text(encoding="utf-8"))
    on = flow[True]  # YAML reads the key `on` as true
    assert "pull_request" in on and not on["pull_request"], "a filtered check that does not start blocks the merge"
    assert job in flow["jobs"], "the branch protection names this job"
