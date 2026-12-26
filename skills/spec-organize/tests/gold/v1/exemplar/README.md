# Exemplar tree (TST-D)

`iphone-purchase/` is run 3 of the TST-C trial of 2026-12-14 (`python3 tools/run_gold_eval.py --runs 3`), copied unchanged: it was the one run of three with no finding from any TST-B checker. Its facts were compared with `../context.md`; none is invented.

`test_tst_d_exemplar.py` keeps it that way: the five documents, no checker finding, score 1 full, and every annotation with `where` and `text` (`BAD` also with `expected_fix`).

Do not hand-edit for eval scoring without updating `../annotations.yaml` and bumping `gold.version` in `eval.yaml`.
