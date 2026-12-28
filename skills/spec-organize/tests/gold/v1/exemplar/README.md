# Exemplar tree (TST-D)

`iphone-purchase/` started as run 3 of the TST-C trial of 2026-12-14 (`python3 tools/run_gold_eval.py --runs 3`): it was the one run of three with no finding from any TST-B checker. A person approved that text on 2026-12-14.

**Corrected on 2026-12-26**, after spec-review had found real faults in it (TST-H). The owner approved that version on 2026-12-26, on the summary of the changes below. What changed:

- The return window follows one rule in all documents: buy where 14 days are possible; if no accepted channel offers that, record it and let the user decide.
- The hard cap is one number, USD 1,200. The context pack does not explain the 1,000, and the documents say so. That the cap includes tax is marked as an assumption.
- Delivery within 30 days is a wish, as in the pack; the end of December is the limit.
- The delivery area and the objection to Pro Max now name their source. Terms are explained.
- Every unknown has a row in the open questions (QUES-G to QUES-N were new). ARD-F records that the user places the order. Two test cases (TST-I, TST-J) were missing.
- The user story about the cap follows DSGN-A, the design links the PRD's Out of Scope list, and SIM is explained.
- A task whose question is still open is not done, and the AppleCare+ reminder is set after the order.

**Corrected again on 2026-12-26**, at the owner's request, after more reviews. The owner approved this version on 2026-12-26, on a summary of the changes below. What changed:

- Storage is "at least 256GB" everywhere; the design said "preferably".
- New rule for the case that no candidate meets every hard condition: stop, say what each one lacks, the user decides (PRD-J, DSGN-J, TST-L). A missing 14-day return is not a hard condition, because the pack says "if possible".
- The phone must work with a local SIM abroad, so it must not be locked to a carrier (QUES-R).
- Pro Max is not a candidate; the pack does not list it as an option.
- Returns and delivery are checked before a candidate is chosen (IMPL-B), not after.
- Work after the order has a test (TST-K). TST-I can be marked not applicable.
- Six defaults for things the pack does not say are written as open questions for the user to confirm: QUES-H, L, M, N, and the new P (does AppleCare+ bought later count towards the cap: no) and Q (instalments: the sum of all payments).
- QUES-J, K and the new R are blocking. Each question names the task that answers it, or says that none does. QUES-A also asks whether 17 is the current generation.
- The budget number and the list of channels are written once and linked. `未提供` and `UNKNOWN` are told apart in the glossary. The long rules and the purchase path are split into short sentences and steps.

**Corrected a third time on 2026-12-26**, for three faults that TST-H kept reporting. The owner agreed to these three changes on 2026-12-26, before they were made. What changed:

- The evidence cell of the Trade-In row says `UNKNOWN`; "not given" is the answer, and stands in QUES-B.
- The glossary explains 结账总价 (the checkout total).
- The Open Questions intro says what a question with `Blocking` `no` does and does not stop, and IMPL-B is done once the user was asked QUES-D and QUES-F, answered or not.

**Keywords changed to English on 2026-12-27**, at the owner's request: reviews kept reporting the Chinese ones (TST-H). The Chinese forms were not a fault: since ARD-EA, of the same day, both languages are right. Only words that a script or a skill reads changed; no requirement, decision or test did. In the impl-plan: `Status: todo`, `Depends on`, `Blocks`, `Verify`. In the test-plan: the column `Result` with `not run`, and `n/a: <reason>`.

**Repeats changed to citations on 2026-12-27. The owner approved this version on 2026-12-28**, after being pointed to this section; the approval covers the corrections made after the reviews of 2026-12-27, listed below. Asked whether the sample should be changed to citations too, the owner answered 「可以」 on 2026-12-27 (session 3dad7f41). Why: reviews kept reporting the repeats (TST-H), and since ARD-EF a statement is written once, at its home, and every other place names the home's id with a link. No requirement and no decision changed. What changed:

- A rule that was written out in a second place now names the id of its home, with a link, and keeps at most one value of the home, written as the home writes it. PRD-B, PRD-C and PRD-G say in one sentence what is wanted and point to DSGN-B, DSGN-C and DSGN-G, which hold the values and conditions; PRD-G also points to DSGN-A for AppleCare+ over the budget. The PRD's user story, Goals and Resources Needed, the design's Problem Statement, Solution, Testing Decisions, Drawbacks, Risks and Reversibility, IMPL-E, TST-C and TST-F point to the item that holds the rule.
- The design has no `User Stories` section any more: every sentence of it repeated the PRD's user story or a design clause, and an optional section with nothing of its own is left out.
- An id that stands in place of a rule ("见 DSGN-A", "按 DSGN-G") carries a link.
- Three true findings of the reviews of 2026-12-27 that were not repeats were corrected. The impl-plan has an acceptance line, and the test-plan a case (TST-M), for the trade-off between 标准版, Plus and Pro that PRD-B asks for. The acceptance line on the AppleCare+ deadline holds only when AppleCare+ is not bought with the first order, as TST-I already said. The test-plan links the glossary, and the glossary explains API.
- Left as they were: the decision-history, the `子问题归属` table (the standard asks for it), the Open Questions table, the glossary, and a PRD requirement beside the design clause that carries it out when the PRD says it in one sentence. The budget numbers stay in PRD-A and the list of channels in PRD-E, as approved on 2026-12-26; the design cites them.

Decided by the agent, and part of what the owner approved: the design keeps the values and conditions where the PRD and the design held the same rule; the design's `User Stories` section goes; the three findings are corrected in the same change; the decision-history is not touched; the documents get no Change Log row and no English version is made; the wording of every changed sentence.

**After the first three reviews of the converted version (2026-12-27).** The reviews found two broken rules that no earlier review had reported, because `SPEC-STANDARD.md` had not stated them until that day:

- Five questions (QUES-A, C, J, K, R) were marked blocking, and a blocking question stops the impl-plan and the test-plan, which were already written. The owner chose 「A」 (session 3dad7f41): the five are marked `no`, because tasks of the impl-plan answer them. The Open Questions intro and the impl-plan say that without the answers no model, no total and no order is given.
- `Resources Needed` in the PRD did not state the five items. It now has one line each for limits, preferences, time, resources and tools, with the facts it had before. Decided by the agent.

TST-A repeated the AppleCare+ rule of DSGN-A in its expected result; it now cites it. Decided by the agent.

**After three more reviews (2026-12-27).** They reported 8 findings. Five places were true and are corrected: "no payment API" stood twice in the design, QUES-E cited DSGN-G for a rule of DSGN-A, and the tax reading, the Trade-In amount and "do not invent" were written out beside their homes. Decided by the agent. No review was run after these five corrections.

Known and not corrected; the approval does not settle them:

- The decision-history has no link to the glossary, and its pointer to DSGN-A has no link.
- Nothing says whether a current model other than 标准版, Plus, Pro and Pro Max is a candidate.
- Nothing says what holds after the user relaxes a hard condition.
- TST-E checks on the channel's page whether a phone is unlocked; IMPL-C checks it on the support pages of Apple and T-Mobile.
- No test covers the answers to QUES-D and QUES-F, and none checks that Pro Max is left out. The goal "no guessing" is tested for the lineup (TST-B), Trade-In (TST-G) and the trade-off (TST-M) only.

Its facts were compared with `../context.md`. One reading goes further than the pack: ARD-F gives up automatic ordering because the requirement leaves payment out. What the pack does not say is written as an open question or `未提供`.

The dates in the documents belong to the example: it is written as of 2026-11-01. So a review takes that date as today, a deadline after it has not passed, and corrections are listed here, not in the Change Logs of the documents.

`test_tst_d_exemplar.py` keeps the form: the five documents, no checker finding, score 1 full, and every annotation with `where` and `text` (`BAD` also with `expected_fix`).

The requirement, the context pack and the annotations did not change, and no score is computed against this tree, so `gold.version` stays `v1`. A change to `../annotations.yaml` bumps `gold.version` in `eval.yaml`.

`tools/run_judged_cases.py` starts its `midway-change` input (TST-F) from this tree: rerun that input after a change here.
