"""The repeat rule for cases that a model writes or judges (SDD ARD-EJ, TST-BP): a case runs 3 times
and passes at 2; a suite passes when 85 percent of its cases pass. No test here calls a model."""

from __future__ import annotations

import itertools
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import claude_cli  # noqa: E402
import run_readability  # noqa: E402

PASS, FAIL = [True, True, False], [True, False, False]  # 2 of 3 runs, 1 of 3 runs


def suite(passing: int, total: int) -> bool:
    """The suite verdict when `passing` of `total` cases pass."""
    runs = {f"case-{i}": PASS if i < passing else FAIL for i in range(total)}
    return claude_cli.repeat_verdict(runs)[1]


def test_the_numbers_of_the_rule():
    assert (claude_cli.CASE_RUNS, claude_cli.SUITE_PERCENT) == (3, 85)


@pytest.mark.parametrize("runs", [[True, True, False], [False, True, True], [True, True, True]])
def test_two_of_three_runs_pass_a_case(runs):
    assert claude_cli.repeat_verdict({"a": runs}) == ({"a": True}, True)


@pytest.mark.parametrize("runs", [[True, False, False], [False, False, True], [False, False, False]])
def test_one_of_three_runs_does_not_pass_a_case(runs):
    assert claude_cli.repeat_verdict({"a": runs}) == ({"a": False}, False)


def test_each_case_gets_its_own_verdict():
    cases, _ = claude_cli.repeat_verdict({"a": PASS, "b": FAIL})
    assert cases == {"a": True, "b": False}


def test_six_of_seven_cases_pass_the_suite_and_five_do_not():
    assert suite(6, 7), "6 of 7 is 85.7 percent"
    assert not suite(5, 7), "5 of 7 is 71.4 percent"


@pytest.mark.parametrize("total", [1, 2, 3, 4, 5, 6])
def test_below_seven_cases_every_case_must_pass(total):
    assert suite(total, total)
    assert not suite(total - 1, total), f"{total - 1} of {total} is below 85 percent"


def test_exactly_85_percent_passes():
    assert suite(17, 20)
    assert not suite(16, 20)
    assert not suite(11, 13), "11 of 13 is 84.6 percent"


def test_an_empty_suite_does_not_pass():
    assert claude_cli.repeat_verdict({}) == ({}, False)


def test_a_case_without_a_run_does_not_pass():
    assert claude_cli.repeat_verdict({"a": []}) == ({"a": False}, False)


@pytest.mark.parametrize("runs, passes", [
    ([True], True), ([True, False], False), ([True, True], True),
    ([True, True, True, False], True), ([True, True, False, False], False),
    ([True, True, True, True, False], True), ([True, True, True, False, False], False),
])
def test_another_number_of_runs_needs_two_thirds_rounded_up(runs, passes):
    assert claude_cli.case_passes(runs) is passes


def test_the_readability_runner_counts_a_document_by_the_same_rule():
    for n in range(0, 7):
        for runs in itertools.product([True, False], repeat=n):
            assert run_readability.verdict(list(runs)) == claude_cli.case_passes(list(runs)), runs
