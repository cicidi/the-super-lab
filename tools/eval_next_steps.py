#!/usr/bin/env python3
"""Print TST-C+ next steps after eval_preflight (no model calls)."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PREFLIGHT = ROOT / "tools/eval_preflight.py"

STEPS = """
Runbook: skills/spec-organize/tests/gold/v1/TST-C-RUNBOOK.md

TST-C+ checklist (steps 1 and 2 call a model and cost money):
  1. Write the iPhone spec three times: python3 tools/run_gold_eval.py --runs 3
  2. Score the runs: python3 tools/score_run.py <the run folder that step 1 prints>
  3. Look at them: python3 tools/render_eval_report.py --run-id <id>
  4. TST-D: a person approves changes of exemplar/; extend annotations.yaml, bump gold.version if needed.
Mechanical gate (always): ./tools/run_sdd_mechanical.sh
"""


def main() -> None:
    proc = subprocess.run([sys.executable, str(PREFLIGHT)], cwd=ROOT)
    if proc.returncode != 0:
        sys.exit(proc.returncode)
    print(STEPS.strip())
    print("ok: preflight passed; TST-C can start")


if __name__ == "__main__":
    import cli_help

    cli_help.show(__doc__)
    main()
