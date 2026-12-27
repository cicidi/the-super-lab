# Exemplar tree (TST-D)

`iphone-purchase/` started as run 3 of the TST-C trial of 2026-12-14 (`python3 tools/run_gold_eval.py --runs 3`): it was the one run of three with no finding from any TST-B checker. A person approved that text on 2026-12-14.

**Corrected on 2026-12-26**, after spec-review had found real faults in it (TST-H). The owner approved the corrected version on 2026-12-26, on the summary of the changes below. What changed:

- The return window follows one rule in all documents: buy where 14 days are possible; if no accepted channel offers that, record it and let the user decide.
- The hard cap is one number, USD 1,200. The context pack does not explain the 1,000, and the documents say so. That the cap includes tax is marked as an assumption.
- Delivery within 30 days is a wish, as in the pack; the end of December is the limit.
- The delivery area and the objection to Pro Max now name their source. Terms are explained.
- Every unknown has a row in the open questions (QUES-G to QUES-N are new). ARD-F records that the user places the order. Two test cases (TST-I, TST-J) were missing.
- The user story about the cap follows DSGN-A, the design links the PRD's Out of Scope list, and SIM is explained.
- A task whose question is still open is not done, and the AppleCare+ reminder is set after the order.

Its facts were compared with `../context.md`. One reading goes further than the pack: ARD-F gives up automatic ordering because the requirement leaves payment out. What the pack does not say is written as an open question or `未提供`.

The dates in the documents belong to the example: it is written as of 2026-11-01. So a review takes that date as today, a deadline after it has not passed, and corrections are listed here, not in the Change Logs of the documents.

`test_tst_d_exemplar.py` keeps the form: the five documents, no checker finding, score 1 full, and every annotation with `where` and `text` (`BAD` also with `expected_fix`).

The requirement, the context pack and the annotations did not change, and no score is computed against this tree, so `gold.version` stays `v1`. A change to `../annotations.yaml` bumps `gold.version` in `eval.yaml`.

`tools/run_judged_cases.py` starts its `midway-change` input (TST-F) from this tree: rerun that input after a change here.
