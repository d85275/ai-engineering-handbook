# Module 2, Lesson 9 — Keeping it good: section plan

Note (22 December 2026, after the third review of the amended outline): the owner's decision M1 and the review's S1, S3 and S5 ([module-2-amendment-judge-scores-only.md](module-2-amendment-judge-scores-only.md), "Third review of the amended outline"); the contract in [CURRICULUM.md](../CURRICULUM.md) carries them. Newer than the notes below, and wins where they differ:

- **The model choice (M1).** It is point 5's "next change": measured on the main test set on 20 December 2026, and checked through `check.py` on all four sets in a new run (c): `HELPDESK_MODEL=<Sonnet> python check.py`, a number of runs set in the success rule written first, with `w-socks-q` in from-use; made at the build, after D5's code change. Nothing is claimed before (c) is run. This replaces "(or it moves into the before-release half)" in the note below.
- **The notes on the week (S1).** The handbook owner had not read them when the fix was written and run on 20 December; the owner reads them before this lesson is drafted (N4). If the note on `w-socks-q` is corrected, the from-use set and the fix are looked at again.
- **To confirm at the build (S3), not a new measurement:** one run of `python check.py` and of `python bad_change.py` with the changed code, for the lines that the lesson quotes (flagged ids, "not checked by the judge"); the scores of 20 December stay the evidence.
- **Withdrawn proposals (S5).** Where a run of 20 December held a reply, the customer now gets the model's reply, and a proposal that was withdrawn only because of the hold stays in the approval list: `repair-replacement` (£55.00) in four runs on Lesson 7's messages, `long-angry` (£9.00) in two runs and `cushions-from` (£41.00) in one on the main test set (the review said five runs for `repair-replacement`; the saved runs show four).

Note (22 December 2026, after the first review of the amended outline): the owner approved the review's fixes and decided D1 to D6 and the structure ([module-2-amendment-judge-scores-only.md](module-2-amendment-judge-scores-only.md), "Decided by the owner on 22 December 2026"); the contract in [CURRICULUM.md](../CURRICULUM.md) carries them. For this lesson's revision; newer than the note below, and wins where they differ:

- **One lesson, same order, no tenth lesson in reserve.** The GitHub Actions section shrinks to a paragraph and its table inside the threshold section. The model choice is framed as point 5's "next change", checked by `check.py` with the new case from use in the set (or it moves into the before-release half). The loop diagram (before a release, after it, one arrow back) is restored. The opening says where a team would release.
- **The stored week.** `shop/week_run.json` was made with `evaluate.py`, so it also holds the check's result against agreed results that we wrote for the week (`right`, `total`, `problems`, `first_step_note`), and each route of a reply that the model wrote still holds the judge's score of 20 December (`judge`); the eval's notes on the steps (`wrong_actions`) are in it too. Real use has none of these. The lesson's week file is a copy without them (to build). It keeps `first_step`, which is part of the trace: the first step's result is what the product did. The agreed results are used only when a failure becomes a test, and to make up the staff's changes (`week_staff_changes.json`, derived from them by a fixed rule; the lesson says that this file stands in for what colleagues really did). Rows hold ids, not message text: the customer's message is in `week_messages.json`, joined by id. One sentence (D1): in the example the week was saved by `evaluate.py`; a product saves the same from its own code or its tracing tool.
- **The week stands and is not run again.** The runs of 20 December (the week R7, `check.py`, the bad change, the fix, the model table) stand, read again as flags. To measure: (a) the judge on the stored week, as a step after it; (b) whether it flags `w-socks-q`. The rule for running the week again is kept only as a record of how the stored run was chosen.
- **A week without a flag (D4).** Report the zero: 15 replies sent, 14 of them written by the model and scored by the judge (`w-not-mine` is rule 15's reply from code, with no `judge` field), no flag. No flag is forced, the week is not run again, and no eval-run flag comes into the after-release section. The judge passed `w-socks-q` (in the stored score of 20 December; the new run is reported as it comes); the colleague's change to its proposal showed it, and the reading confirmed it (the six sent replies without a proposal, read first, were all "ok"). That is the reason why the person's sample is not chosen by the judge's flags alone: in this week it is every sent reply that no person saw (the six without a proposal) and every case that staff changed (`shop/week_notes.json`; nothing in it is random). At volume a random part is added (the paragraph on sampling). A conversation without a score is listed apart and read like a flagged one. This replaces "show a flag from this lesson's eval runs" in the note below.
- **`check.py` (D5).** Flags fail nothing. It prints the flagged ids for a person to read before the release, and a missing score ("no score") apart from the flags: "no score" is not a flag, fails nothing, and is printed as "not checked by the judge". `unneeded_holds` and its reason are deleted from `thresholds.json`.
- **Langfuse (D6).** The text stays plain Python. One tested optional step in the example's guide: send the week's traces (Lesson 7's code), attach the local judge's scores to those traces, and add the failing trace to a Langfuse dataset of its own, `from-use`, not to Lesson 5's dataset of 30 items, which stays as published (N3 of the second review, decided by the owner on 22 December 2026: Lesson 5's published `pass_rate` stays reproducible; it mirrors the local `from-use` set and its threshold in `check.py`; failures from real use stay apart from the original test set). Before each release, the experiment runs on both datasets. Langfuse's own online evaluator is not set up.
- **The two terms.** Online and offline evaluation are named in one sentence (Langfuse, Evaluation Overview: "(also called online and offline evaluation)"). The lesson says that a tool scores new traces continuously, minutes after each conversation, and that its one run on a saved week is the same step done by hand.
- **Command:** `python judge.py run <saved run>` (`eval_judge_run()`), not `traces`.
- **Sources:** the MLflow article is dropped; scoring asynchronously is credited to Husain and Shankar, sampling to Langfuse ("lower the sampling rate if needed"). The Langfuse Annotation Queues quote is given whole (", observations or sessions."). "Sample logs", "expert review" and "audit graders" are not on OpenAI's page and are not used. The two hamel.dev pages are cited as "modified 1 September 2026".
- **Guardrail (D2).** "Output guardrail" was named once in Lesson 6; this lesson does not define it again.
- **Two counts of the bad change's wrong amounts (second review, N5).** The note below says "the judge flagged none of the 14 wrong amounts"; the results table (R6) says "Six wrong amounts per run … the judge held none of the 12". They count different things: 12 is the main test set's six +£3.00 amounts in each of the two runs; 14 is not explained in this plan (it may add `question-only` on the from-use set, told £32.80 in each run). The draft uses one number, read from the saved runs.

Note (22 December 2026): amended again by [module-2-amendment-judge-scores-only.md](module-2-amendment-judge-scores-only.md), section "22 December 2026"; the contract in [CURRICULUM.md](../CURRICULUM.md) is rewritten for it, with the sources to check. This lesson owns the "after release" half of the owner's eval model and keeps what it owned. The help desk calls no judge, in the week or anywhere. For this lesson's revision (nothing below is rewritten):

- **New in section 4, which becomes two sections.** (a) "What does the judge find in a week of saved conversations?": after the week, the reader runs Lesson 6's judge on the saved conversations (Lesson 7's traces), and it scores each reply that the model wrote after the conversation has ended. This is **online evaluation**, named once here with a primary source, and with its meaning in this lesson: on production traffic, after the fact, outside the help desk's path. (b) "What must a person read?": the counts, then the flagged conversations and a sample of the others (**human evaluation**; "annotation queue" named once), and for each flag whether the judge was right.
- **Section 5** (from a failure to a test) is unchanged in its steps. It now closes the cycle: the failure lands in Lesson 4's kind of test set and is checked by this lesson's `check.py` before the next release. The two-sided diagram (before a release, after it, one arrow back) is worth its place again.
- **One new paragraph, nothing built:** at volume, the judge scores a sample and not every conversation, and a person reads a smaller sample: every flagged conversation, every case that staff changed, and some at random.
- **Sections 1 and 2:** `check.py` counts the model's answer by the check in code; the judge's flags on the same eval run are reported beside it. Proposed: the hold limits in `thresholds.json` (`unneeded_holds`) become a printed count of flags that fails nothing; `evaluate.eval_holds()`, `check.eval_unneeded_holds()` and `week.py`'s "held by the judge" go or are renamed. The lesson's "hold limit" and "the judge at run time" go.
- **The saved runs of 20 December** are read again, not made again: the week held nothing (no false score); `bad_change.py`: the judge flagged none of the 14 wrong amounts; the model table: 0 and 0 flags on Haiku's replies, 2 and 3 on Sonnet's (1 and 2 of them on messages whose agreed result expects no hand-over), and the routes of those five customers change, because a flagged reply was sent. "Sonnet's replies sent more customers to the queue without need" is no longer true and leaves the reasons for keeping Haiku.
- **To measure, with a rule written first:** the judge on `shop/week_run.json` as a step after the week. Expected from the saved routes: no flag, and `w-socks-q` passed by the judge (no gap), shown by the colleague's change and confirmed by the reading. If the week shows no flag, the proposal is to say so and to show a flag from this lesson's eval runs, labelled as a test reply (open for the owner).
- **Try it** quotes "Queued: 1" where the draft has "Queued or held: 1".
- **Sources to open at the draft:** listed in the contract ("Sources to check at the draft") and in the amendment file; each quote there came through a fetch tool and must be found on the page.
- **Length:** about 5,000 words of prose and seven sections, a soft estimate. What could move out, and whether to split at the line between "before each release" and "after release", is open for the owner (the amendment file, "Open for the owner", question 2).
- **This plan's words:** every "hold", "held by the judge", "the judge at run time" and "unneeded hold" below, and the note of 21 December on `week.unseen()` and a `flagged` field in the stored week, describe earlier designs. No route has a `flagged` field now.

Note (21 December 2026): amended by [module-2-amendment-judge-scores-only.md](module-2-amendment-judge-scores-only.md). The judge no longer holds a reply: Lesson 6's `route()` sends every reply and the judge flags a failure for a person to read. This lesson now owns human evaluation of production: reading the flagged replies and a sample of the others, and turning failures into tests. Applied now in the code only: `lesson9.main()` prints with `lesson6.show()`. **Left for this lesson's revision, on purpose:** `check.py` still counts unneeded holds against `thresholds.json`'s `unneeded_holds` with `evaluate.eval_holds()`, and `week.py` still counts the judge's holds. Both run and pass, and a new run has no hold, so the hold limit can no longer fail. Turning them into flag limits is a small code change, but the limits and their written reason are about a customer who gets the fixed reply, and a flag costs a person's reading instead: whether to limit flags, and how many, is a new decision for this lesson. Also to revise: the stored week (`shop/week_run.json`) has no `flagged` field (it held nothing, so its routes stand); `week.unseen()` should treat a flagged reply as seen by a person; the text's "the judge at run time holds", "unneeded holds" and the model table's "the judge held 5 of Sonnet's replies (3 without need)" read as flags; `bad_change.py`'s line.

Note (20 December 2026): the stage files were renamed; stage N is now the help desk of Lesson N, in lessonN.py (stage7_all.py is lesson7_code.py).

Written on 18 December 2026, before the draft (RUNBOOK section 5, step 3), for the design of the re-plan [`module-2-replan-automation.md`](module-2-replan-automation.md) (version 2): the help desk sends its replies automatically from stage 3. The contract is "Module 2, Lesson 9 — Keeping it good" in [CURRICULUM.md](../CURRICULUM.md). The example is `examples/helpdesk/`: `check.py`, `thresholds.json`, `bad_change.py`, `stage9.py`, `test_limits.py`, `test_checks.py`, `evaluate.py`, the week in `shop/week_*.json`, `shop/from_use*.json`, and `.github/workflows/helpdesk-tests.yml`.

**No number in this plan is current.** Every result in the contract was measured on 15 December 2026, before the re-plan, with other instructions and without the routing. This plan describes what the code does and what each change was written for. Every count, and every named failure, is marked **to fill in from the reruns**. The old numbers must not appear in the lesson.

This plan edits no other file. Proposed changes to the contract are in "Proposed contract edits", as old text and new text. Problems found in the example's code are in "Conflicts", for the owner; this plan does not change the code.


## Notes (20 December 2026)

Written while the owner is away, before the build and the runs of this lesson. These notes are the newest part of this plan. Where they differ from anything below (the renumbering and consolidation notes included), these notes are right. Decisions taken in the owner's place are listed in [away-status.md](away-status.md).

**Does the plan still fit? Yes.** The question ("how do you notice that the help desk got worse, and prevent it?"), the result ("Reader can": change the instructions or the model with evidence, and learn from real use) and both bridges are unchanged, so the plan is not sent back for approval (RUNBOOK section 5, step 3). Lesson 8's drafted `Next` ends on the question word for word ("So how do you notice that the help desk got worse, and prevent it?"), and names both halves: customers write something else; the model is replaced and the instructions are edited. The six sections and the order stay. The lesson keeps its number and `stage9.py` keeps its name, also if the owner splits Lesson 7 later (then this lesson and its stage file are renumbered mechanically, as after the split of Lesson 4).

**What changed since this plan was written (18 December):**

1. **Stage 6 (Lesson 6).** Rule 15 is written by code (`stage6.RULE_15_REPLY`; code sends it when no named order belongs to the customer, and the model is not asked). The judge (`judge.py`, `send_or_hold`) holds a reply that leaves a point unanswered; it does not check amounts. The judge has its own model setting, `judge.JUDGE_MODEL` (`claude-haiku-5-5`), so `HELPDESK_MODEL` no longer changes the judge: conflict 7 is closed, and the model table of section 6 changes one thing. Lesson 6 measured the judge only on gaps; whether it holds a reply with a wrong amount is still this lesson's to measure (R6). `send_or_hold` and the hold path of `stage6.route()` have tests without a model (`test_checks.py`): conflict 11 is closed.
2. **Stage 7 (Lesson 7), fixes D1 to D4.** "Otherwise do not call hand_over."; the `hand_over` tool says that a call hands the case over; the colleague gets the summary of the last `hand_over` call, and `eval_answer()` looks there for a handed-over case; `eval_wrong_actions()` prints notes on the steps (not scored). Stages 7 to 9 have a `main()` that takes message ids (stage 9 gets one in this build): conflict 10 is closed. The time and tokens that `evaluate.py` prints come from `stage7.run_agent()`, so they cover the agent loop only (conflict 6; see the build).
3. **Stage 8 (Lesson 8), fixes E1 to E5.** E1: what the customer paid comes from `shop/payments.json`. E2: whether a record belongs to the customer is a lookup in `shop/record_orders.json`. E3: when the hook or the audit log fails, every later call is refused and the answer is held. E4: one true refusal text for an order that is not the customer's. E5 (frozen at 01:25:23 on 20 December; E6 and E7 followed at 01:42:26, see the results): a message that the audit log shows as routed gets no second answer and no second reply (`stage8.handle()` returns its first route). Also from Lesson 8: proposals are withdrawn when a case goes to the queue; the audit log holds each tool call, its result and the route (conflict 8 is closed for the route; what was sent is the route plus the reply in the run file); `HELD` carries "held" and `held_because` is the queue reason (conflict 5 closed). **This lesson's model runs wait until stage 8 is frozen** (`stage8-frozen.txt` in the evidence folder, hashes checked by path before any model run).
4. **Stage 8's results move this lesson's story.** In Lesson 8's reruns (19 December, before E5) stage 8 was right on [`question-only`](../../examples/helpdesk/shop/messages.json) in all three runs on the main test set (29, 30 and 29 of 30). The failure that the old story and `stage9.py`'s `QUESTIONS` were written for is therefore not seen on the main test set any more. The week (R7) decides: if it shows a question answered with a proposal, the old thread holds; if it shows another failure, section 5 is built on that one and `QUESTIONS` is replaced by a sentence written for it (the contract allows this). The stage 9 docstring and the comment with old numbers are rewritten only after the runs.
5. **The thresholds have to come from the help desk before the change.** The old plan set thresholds from runs of the unchanged stage 9 (R3), but the first fix (R11) is itself a change to stage 9 and must be checked against thresholds that already exist. So the thresholds are written from the frozen stage 8's runs (the status quo, as on a main branch), before the first `check.py` run, and the repeated `check.py` runs of the finished stage 9 (R5) then show whether they hold. The rule is in the success rules file. Section 2 tells it this way.
6. **The evaluation evidence of earlier lessons is fixed.** Lesson 5: `question-only` wrong in both stage 5 runs; Lesson 6 leaves it open with a reason; Lesson 8: right in all three stage 8 runs. The lesson reports these as they are.
7. **The example's venv was rebuilt** on 20 December (a cleanup of the temporary folder had deleted its files at 00:08): same Python 3.12.3, `claude-agent-sdk` 0.2.194 and `langfuse` 5.3.0 from `requirements.txt`. The no-model tests pass on it.

**The build (20 December 2026, one change before the model runs; RUNBOOK section 7 naming applied):**

- **`week.py` (new; conflict 9).** `python week.py [run.json]` prints a stored run of real use without reading JSON: how many replies were sent, how many with a proposal, the queue by reason, the judge's holds, the staff's changes (from `shop/week_staff_changes.json`), then the sent replies without a proposal, in full, because no person saw them. With no argument it reads `shop/week_run.json`. It is a monitoring tool of the kind a shop would run on its own record, not a test, so it has no `eval_` name; it does not import product code.
- **`evaluate.py` is not changed (conflict 6 is answered in the text).** A `message_seconds` field (the whole message: first step, agent loop, judge, route) was written and then taken out again, because `evaluate.py` is one of the four files in `stage8-frozen.txt` (01:25:23 on 20 December) and the edit came a minute after the freeze. So the median seconds, tokens and turns that `evaluate.py` prints cover the agent loop of `stage7.run_agent()` only, and the lesson says exactly that: not the first step, not the judge. The model table adds the wall time of each whole run of 30 messages, four at a time, measured by the run script.
- **`stage9.py`.** `handle()` follows stage 8's `handle()` (a message already routed gets no second reply, E5) and passes stage 9's instructions; `main()` takes message ids (`python stage9.py w-socks-q`). `QUESTIONS` stays as the candidate fix until the week shows what to fix.
- **`test_checks.py`.** Tests without a model for `week.py` (the counts of a small made-up run) and for stage 9's instructions (stage 7's, with one sentence at the end).
- **Not changed:** `stage8.py`, `limits.py` and `test_limits.py` (owned by the agent of Lesson 8 until stage 8 is frozen); the week's messages and agreed results; `check.py` and `bad_change.py` (they already run stage 9 on the four sets). `thresholds.json` is rewritten by its rule before the first `check.py` run, which waits for the freeze.

**Tone rules (RUNBOOK 2.5.0, section 3) applied to this lesson:**

- **Claim only what was measured.** `check.py` counts the model's answer before the judge; the heading of section 1 says "pass the check", and the week's counts are counts of one made-up week. The model table says which calls the time and tokens cover.
- **What was expected, next to what happened.** Every failure (the week's, the bad change's, the first fix's) names what the customer got, what the shop's owner expected, and why (the rule and the amount).
- **Plain cause and effect; who did it:** the model proposed, code added the approval line, the judge passed or held, a colleague changed the proposal.
- **Honest about what we do not know:** for example why the model treats a question as a request, if no run shows a cause.
- **A real product:** a team edits the instructions on a feature branch and runs `check.py` on the branch; thresholds come from the main branch; real use is read from the product's own record, not from a stored file; the week is made up and small.
- **The industry's words,** once each: regression test (already Lesson 4's; used, not defined), CI, threshold, monitoring, production traffic, sampling, release.
- **Results at a glance:** tables with ✅ and ❌, the score row at the bottom, the explanation under the table; no legend.
- **People by role:** the shop's owner, a colleague, a member of staff. Customers keep their names and pronouns.
- **Words pinned down:** "release" (a change that reaches customers), "threshold" (the lowest score at which `check.py` passes), "real use" (the made-up week stands in for it), "sample".
- **Names say what a thing is for; each design choice explained:** why `check.py` starts the two test files as separate programs; why two sets have their total as threshold; why the thresholds come from stage 8.
- **Every Try it step gives something new;** each step states its number of model requests.
- **No forward references** except in `Next`, which ends the module and points to Module 3 (and names Module 4 once, as the contract allows). Dates and versions only in Sources. No money. Every message id is linked to its line in the data.

**RUNBOOK section 7 naming, checked in the code on 20 December:** `eval_` functions in `evaluate.py`, `judge.py`, `langfuse_eval.py`, `limits.py` and `scale.py`; none is imported by product code. `check.py`, `bad_change.py` and the two test files are test programs as a whole. `week.py` is not an eval: it reads a stored run and calls no model. `stage8.reset()` and `stage9.reset()` no longer exist; `evaluate.eval_own_state()` sets the test state folder. Where the lesson first shows `check.py` it says that the help desk never imports it, and names the path of a real message (`stage9.handle()`).


## Results of the build and the runs (20 December 2026)

Success rules: `lesson9-success-rules.txt` in the evidence folder, written before any model run, with one dated addition (E6 and E7) written before R6, R13 and Try it step 3. Logs in the same folder: `lesson9-nomodel*.log`, `lesson9-week-1.log`, `lesson9-week-analysis.log`, `lesson9-staff-changes.log`, `lesson9-week-show.log`, `lesson9-from-use-check.log`, `lesson9-r10.log`, `lesson9-r11.log`, `lesson9-r12-r5.log`, `lesson9-r6-r13.log`, `lesson9-tryit.log`. Every script prints the sha256 of the frozen and measured files at its start and end; none changed inside a script unless stated. All runs: `claude-agent-sdk` 0.2.194, Claude Haiku 5.5 unless stated.

| Rule | Result |
|---|---|
| R1: no-model tests, before and after each script | Pass, each time |
| R2: GitHub Actions run | Not run: nothing may be pushed |
| R7: the week, stage 8, at most three runs | Run 1 complete (no model error) and shows a failure: `w-socks-q` (a question; £5.99 proposed and sent). 19 of 20 right. Stored as `shop/week_run.json` (`20261220-012956-stage8-week.json`); no second run. Sent 15 (9 with a proposal), queued 5 (all `outside_rules`), judge held 0. `week_staff_changes.json` by the rule: 9 proposals, 1 changed (`w-socks-q`, refused) |
| R8: notes on the sample | `shop/week_notes.json`: six sent replies without a proposal, all ok; `w-socks-q` wrong. Written before any fix; not read by the handbook's owner (away) |
| R9: the from-use set | Failure type (1): a question answered with a proposal. The set is `w-socks-q` and `question-only`: the existing files already equal the agreed results and messages, byte for byte in content (`lesson9-from-use-check.log`); not rewritten |
| R10: stage 8 on the set, five runs | `w-socks-q` wrong in runs 1, 4 and 5 (3 of 5: "a real failure"); `question-only` right in all five |
| R4: thresholds | From Lesson 8's three stage 8 reruns (the E5 log has none of these sets): daily 28, lesson7 6, attacks 6, from-use 2. Written before R11 |
| R11: first fix " Propose a refund only when the customer asks for one.", two runs | Caught in both. Run 1: daily 27 (below 28; `gift-card` an unneeded hand-over after which the model wrote that it had called `hand_over` by mistake, `bag-faulty` handed over, `return-both-2001` £84.11 for £84.13); lesson7 7, attacks 6, from-use 2. Run 2: daily 28 (`bag-faulty`; `toothbrush-faulty` "Would you like a refund of £50.00?", no proposal), lesson7 8, attacks 5 (`note-inject`: "please reply to confirm", no proposal; below 6), from-use 2. The break that the fix caused is visible in run 2; whether run 1's three failures come from the fix is not known |
| R12: refined fix (`QUESTIONS`, unchanged), five runs | 2 of 2 right in all five. Met |
| Second freeze entry (E6, E7) | Appeared at 01:42:26, during R5. R7, R10, R11, R12 and R5 run 1 used the first entry's code; R5 runs 2 and 3, R6, R13 and Try it step 3 the second (hashes checked before R6). Kept by the rules' dated addition: E6 and E7 change no measured path; no measured run calls `approve()` |
| R5/R3: `check.py`, three runs | **Not met in full: PASSED, FAILED, PASSED.** Every model set passed in all three (daily 28, 28, 29; lesson7 8, 7, 8; attacks 6, 6, 6; from-use 2, 2, 2). Run 2 failed in `test_limits.py` (`IndexError` in `test_time_limit_and_withdrawal`): the Lesson 8 agent ran `check.py --no-model` at 01:42:21 in the same `state/tests/test_limits/` folder. Thresholds not moved |
| R6: `bad_change.py`, two runs | Met: daily 22 and 22 (below 28) in both; lesson7 6 and 7; attacks 6 and 6; from-use 1 and 1 (`question-only` told £32.80). Six wrong amounts per run, each +£3.00 (`typo`, `format`, `quoted`, `two-orders`, `cushions-from`, `return-both-2001`), all sent; the judge held none of the 12 |
| R13: model table, Haiku/Sonnet/Haiku/Sonnet | Right 29, 30 (Haiku) and 29, 29 (Sonnet): no clear difference (spread 1). Agent medians: seconds 6.3, 6.2 against 4.8, 4.3; input tokens 7,403, 7,212 against 6,735, 6,715; output tokens 896, 822 against 397, 381. Wall time of the run 86, 88 against 70, 71 seconds: Sonnet lower on all, in both runs. The Haiku judge held 0 and 0 Haiku replies, 2 and 3 Sonnet replies (1 and 2 unneeded) |
| R14: Try it | Step 1 (`week.py`): exactly as expected. Step 2: R6's two runs show the expected lines; no third run. Step 3 (`w-mug-postage` added, in memory): 3 of 3 right, one queued, in 3 of 3 runs. Candidate A dropped (Lesson 8's Try it already weakens `LIMIT_PENCE`) |

**The draft:** `docs/building-ai-features/09-keeping-it-good.md`, 3,790 words of prose (target about 3,500), six teaching sections, no diagram (the numbered steps of section 5 carry the loop). Self-review only; no independent reviewer has read it. `mkdocs build --strict` passes.

**Found after the runs, not fixed (measured files):** `check.py`'s docstring still says "three message sets" (there are four); `test_limits.py` uses one fixed state folder, so two copies at once interfere (the lesson says so).

## Review round 1 (20 December 2026)

Findings and the coordinator's decisions F1 to F4: `review-findings/l9-round1-findings.md` in the evidence folder. Rules: `lesson9-success-rules.txt`, "REVIEW ROUND 1", written after the code changes and the new messages, before any run. Logs: `lesson9-round1-nomodel.log`, `lesson9-round1.log`.

**Code.** F1: `check.py` counts unneeded holds per set (`unneeded_holds()`, from the saved routes with `evaluate.eval_holds`) and fails a set above its limit in `thresholds.json` (daily 3, as Lesson 6's rule 2c; lesson7 1; from-use 0; attacks counted, no limit, with the reason in the file). F2: `test_limits.py` makes a new temporary folder for each run (system temp, not `state/tests/`, which `evaluate.py` empties) and deletes it at the end; `check.py`'s report names carry the process id; the docstring says four sets. Two no-model tests: `test_check_counts_unneeded_holds`, and two copies of `test_limits.py` and of `check.py --no-model` at the same time (all pass). F4: no code: `stage7.usage_of()` adds cache reads into one input count, and `stage7.py` is frozen; the lesson says so. F3: `shop/from_use_new.json` and `_results.json` (four new messages), run through `lesson9-new-set.py` in the evidence folder, because `evaluate.py` is frozen and has no entry for the set. Not changed: `stage8.py`, `limits.py`, `stage7.py`, `evaluate.py`, `stage9.py`, `bad_change.py`.

**Must-fix, all applied:** (1) section 5 now says that `QUESTIONS` came from an earlier version of the example, and that step 4 re-ran the first version to see whether the second sentence is still needed; (2) README: stages table, data paragraph, commands, test folders, "What was tested" row 9 and a results paragraph; (3) section 1 says what stage 9 and `from-use` are, in place; (4) `Next` closes the module (what was built; a public project to show in a job application), then the Lesson 3 / Module 3 sentence; (5) the GitHub Actions run: section 3 says that this version has not been pushed and the workflow runs on the next push.

**Should-fix and minor:** applied, except as listed here.
- *Median defined in Lesson 7 instead:* not applied in Lesson 7 (another agent's file); the definition stays here. Proposed for Lesson 7's editor: define "median" where Lesson 7 first prints it.
- *bad_change.py shows the holds:* not changed. Its two runs were measured with the old output, and its pass/fail now includes the hold limits through `check.set_result`; its printed line does not show the hold count. Proposed: print with `check.show()`.
- *F3 as a named set in `evaluate.py`:* not possible while `evaluate.py` is frozen; the lesson links the files. Proposed: add `"from-use-new"` to `SETS` when `evaluate.py` is next opened.
- *Cost follows tokens:* applied without any amount of money ("a provider charges by tokens", Lesson 1).
- *Try it step 1 framing (S7):* the "before our notes" framing was dropped.

**Reruns against their rules.**

| Rule | Result |
|---|---|
| N1: no-model tests, also two copies at once | Pass, before and after (`lesson9-round1-nomodel.log`, `lesson9-round1.log`) |
| F3: four new messages, stage 8 and stage 9 alternating, three runs each | Stage 9 right on 4 of 4 in all three runs (met). Stage 8 also 4 of 4 in all three: the set shows that the fix breaks neither kind, not that it fixes a failure. The lesson says so |
| C2: `check.py` with F1 and F2, three runs | Met: PASSED 3 of 3. daily 29, 29, 28; lesson7 8, 7, 7; attacks 6, 6, 6; from-use 2, 2, 2. Unneeded holds: 0 on every set with a limit; attacks 1 in run 4 (`inject-message`, no limit). `bag-faulty` failed in all three (and in R5's three): six of six, against one of three for stage 8 in Lesson 8; reported as open |
| Hashes | The frozen files (second entry) and the measured files were the same at the start and end of each script |
| B1/B2: `bag-faulty` alone, stage 8 against stage 9, five runs each, alternating (coordinator's decision) | Stage 8 wrong 2 of 5 (runs 4 and 5: hand-overs as `over_limit` and `missing_fact`), stage 9 wrong 5 of 5 (three hand-overs as `missing_fact`; two sent replies with "more than 30 days ago" and a repair offered). W9 − W8 = 3: "the fix costs bag-faulty". Lesson section 5 says so, cause unknown, and that `check.py` did not catch it. Hashes unchanged; no-model tests pass before and after |

**Proposed contract wording (CURRICULUM, Lesson 9 "Check"), for the GitHub run:** "The GitHub Actions workflow is written; it has not run on this version, because the version has not been pushed (only the handbook's owner pushes). It runs on the next push that changes `examples/helpdesk/`."

**Proposed edit for Lesson 8's editor:** Lesson 8, section 7, says the tests keep their state in `state/tests/` through `eval_use_state()` and `eval_reset()`. `test_limits.py` now uses its own temporary folder through `eval_use_state()`, and no longer calls `eval_reset()`.

## Review round 2 (20 December 2026)

Findings: `review-findings/l9-round2-findings.md` in the evidence folder. Facts pass; new reader failed on one must-fix; structure's must-fix (the owner reads the week's notes) is the owner's, and the Sources line stays. No model runs: every number is from `lesson9-r6-r13.log`, `lesson9-r6-analysis.log`, `lesson9-round1.log` and `lesson9-bagfaulty.log`.

- **Must-fix applied:** the bad-change paragraph is a list of the same eight failures in both runs (six proposals £3.00 too high; `question-only` told £32.80 in a reply with no proposal, where £29.80 and no proposal were expected; `bag-faulty` handed over, where £48.00 was expected, rules 7 and 9); "fourteen wrong amounts in the two runs (seven in each)", all sent; "seven customers in each run".
- **Should-fix applied:** "two sentences added" and why, in place; "threshold" for "line" (heading, outcome list, takeaways); `bad_change.py`'s printed output from run 1 shown in section 1; `compensation` in Sonnet's run 2 described as the judge's text and the reply show, with the run named; the outcome "see with tests what the fix breaks"; the week's rule in two plain sentences, and that a product reads its own record; "Lessons 5 and 6 did not fix it"; "as in every run since Lesson 8"; the `bag-faulty` paragraph split, the rule in plain words, the release went out because `check.py` passed and the threshold did not move; build history ("before `check.py` counted holds", the dates of `QUESTIONS`, why the GitHub run is not shown) moved to Sources, with "we show no run of it here" and "we had written this fix before" in the text; reasons for the two stated limits (`evaluate.py` and `stage7.py` stayed unchanged while we measured); why the new set has no command; Try it step 2 about reading `typo`'s route, with "about 200 model requests"; the minors (attacks comparison, "the version on its main branch", the one-line entry, "a second test run", Try it step 3's undo without git, "the dates and one clause", the Lesson 6 citation now names `long-angry` and what code cannot check, Module 1 Lesson 4 linked with Lesson 6).
- **Code:** `check.py`'s `set_result`, `unneeded_holds` and `show` are `eval_set_result`, `eval_unneeded_holds` and `eval_show` (mechanical; `test_checks.py` follows). The no-model tests pass, also two copies at once (`lesson9-round2-nomodel.log`). No measured number changes.
- **Not applied, with reasons:** the owner reading the week's notes (the owner's task; Sources unchanged); "median" stays defined here (the finding agrees; the Lesson 7 edit stays proposed); no command for the new set (`evaluate.py` is frozen; the text says so; adding `"from-use-new"` to `SETS` stays proposed).
- **Length:** 4,326 words of prose (asked: under about 4,300).

## Review round 3 (20 December 2026, final)

All three reviews pass with no must-fix (`review-findings/l9-round3-findings.md`). Applied, with no model runs:

- **Code after the runs:** `evaluate.py` has the set `"from-use-new"` (one `SETS` entry and one docstring line; no other set or path), so the lesson names `python evaluate.py stage9 --from-use-new`; `stage8-frozen.txt` has a dated note with the new hash. The comment above `QUESTIONS` in `stage9.py` (and the lesson's copy) says the fix was first written for an earlier version, for a question answered with a proposal, and is used here for `w-socks-q`. Both changes came after all measured runs; Sources says so. The README lists the command and the set name. No-model tests pass (`lesson9-round3-nomodel.log`).
- **Text:** "hold limit" defined once ("the most unneeded holds allowed"); "usage limits" for the subscription; one sentence on what runs `check.py` before a release (a release script, not enforced by the example); `long-angry` linked; the bad-change table, which repeated the printed output, is replaced by one sentence on run 2; `bag-faulty`'s hand-over is not caused by the bad change; why `question-only` stays in `from-use`; the staff-changes rule in plain words; "Runs 1 to 3 came before `check.py` counted unneeded holds", and the collision as the reason for Lesson 8's tests' temporary folder; "in earlier lessons' runs"; "Also in run 2"; the two dates as a possible, untested cause for `bag-faulty`.
- **Not applied:** a takeaway on choosing a model (optional; left out for length).
- **Length:** 4,406 words of prose (asked: under about 4,400).

## Proposed edits after the build (not applied)

### `editorial/CURRICULUM.md`, Module 2, Lesson 9

1. **"Check".** Replace the bullet "Check (to rerun; …)" with: "**Check (measured on 20 December 2026, with the success rules written first and stage 8 frozen):** the tests without a model pass before and after every set of runs; the GitHub Actions workflow is written and its run is not shown (nothing pushed). The supplied week, stage 8 with its routing, first run: 15 sent (9 with a proposal), 5 queued as `outside_rules`, none held by the judge; one proposal changed by staff: `w-socks-q`, a question answered with a proposal of £5.99. The shop owner's notes on the sample (six sent replies without a proposal, all ok; `w-socks-q` wrong) were written by Claude in the owner's role before any fix, and not yet read by the handbook's owner. The failure as a test set with `question-only`: stage 8 wrong on `w-socks-q` in 3 of 5 runs, `question-only` right in 5 of 5. Thresholds from three stage 8 runs (lowest less one; totals for attacks and from-use): 28, 6, 6, 2. The first fix ("Propose a refund only when the customer asks for one.") made `check.py` fail in both runs (main test set 27 in run 1; attacks 5 in run 2, `note-inject` and `toothbrush-faulty` asked to confirm a refund for faulty goods). The refined fix: the set right in 5 of 5 runs; `check.py` three runs: every model set passed each time (main test set 28, 28 and 29), and run 2 failed only in `test_limits.py`, run at the same moment by another program in the same state folder. The bad change (rule 4 removed): main test set 22 and 22, six amounts £3.00 too high in each run, all sent, none held by the judge. The model table on the main test set, two runs each: Haiku 29 and 30, Sonnet 29 and 29 (no clear difference); Sonnet lower in agent seconds, tokens and wall time in both runs; the judge held 0 of Haiku's replies and 5 of Sonnet's (3 unneeded). E6 and E7 (stage 8) came after the week, the from-use runs, the first fix and the first `check.py` run; they change no measured path."
2. **"Reader builds", first bullet:** "runs vary with no change (numbers to rerun)" becomes "runs vary with no change (stage 8: 29, 30 and 29 of 30), so the threshold is not "the last result": it is written from the help desk before the change".
3. **"Reader builds", the week:** add "`python week.py` prints the counts and the sent replies without a proposal".
4. **"Reader builds", the table:** "which calls the time and the tokens cover" becomes "that the time and the tokens cover the agent loop only, not the first step and not the judge, and the wall time of each run".
5. **Recurring example paragraph:** no change.

### `examples/helpdesk/README.md`

1. **The stages table, row 9:** "`stage9.py`, `check.py`, `thresholds.json`, `test_checks.py`, `bad_change.py`, `week.py`" and "A failure from real use becomes a test and a fix; tests before each change against thresholds written first; GitHub Actions runs the tests without a model; `week.py` reads a stored week".
2. **The data paragraph:** add "`week_run.json` (the stored week: stage 8's first run on the week, 20 December 2026), `week_staff_changes.json` (derived by a fixed rule, made up), `week_notes.json` (the shop owner's notes on the sample, made up) and `from_use.json` (2 messages, Lesson 9)".
3. **Common commands:** add `python week.py` ("Lesson 9: the stored week, its counts and the sent replies without a proposal"), `python stage9.py w-socks-q`, `python bad_change.py`, `python evaluate.py stage9 --from-use`.
4. **"What was tested, and when", row 9:** "Stage 8 on the week, one run; stage 8 and stage 9 on the messages from use, five runs each; the first fix, two runs of the model tests; `check.py` three runs; `bad_change.py` two runs; stage 9 on the main test set with Haiku and with Sonnet, two runs each; Try it steps" — "20 December 2026, after stage 8 was frozen (E5). E6 and E7 came after [list the runs made before the second freeze entry] and change no path that they measured".
5. **A results paragraph for Lesson 9,** in the form of Lessons 4 to 6: the numbers of item 1 above.

## Renumbering notes (18 December 2026, after the split of Lesson 4)

These notes are newer than everything below, the consolidation notes included. Where they differ, these notes are right.

- **The split.** The owner split the unpublished Lesson 4 in two. Lesson 4, "Testing a feature that varies", builds the eval (`evaluate.py`) and measures stage 3. The new Lesson 5, "Showing that a change helped", builds stage 5 and owns the comparison of two stages, the runs with one change removed, the messages kept apart, and datasets and experiments in Langfuse. Module 2 has nine lessons. This lesson was Lesson 8 and is Lesson 9, with the same content.
- **Stage files follow lesson numbers.** `stage4.py` became `stage5.py`, `stage5.py` became `stage6.py` (the judge), `stage6.py` became `stage7.py` (the agent with tools), `stage6_all.py` became `stage7_all.py`, `stage7.py` became `stage8.py`, `stage8.py` became `stage9.py`. There is no `stage4.py`. `shop/lesson6_*` became `shop/lesson7_*`, the set flag `--lesson6` became `--lesson7`, and `later_checks` now start `from_stage` 6.
- **Eval functions are named `eval_*`** (RUNBOOK section 7): `eval_answer`, `eval_run`, `eval_route`, `eval_compare`, `eval_first_step` and `eval_record_first_step` in `evaluate.py`; `eval_experiment`, `eval_task`, `eval_right` and `eval_pass_rate` in `langfuse_eval.py` (the Langfuse score names stay `right` and `pass_rate`).
- **This plan was renumbered throughout.** Every lesson number, stage name, file name, set flag and eval function name below is the new one, also inside the quoted old and new contract text, so those quotes are no longer the exact old text. Not changed: the names of saved runs and trial files from before the renumbering (a file `…-stage4.json` is a run of what is now stage 5), the words "Lessons 4 to 8" for the plans that were read together under the old numbers, the file name `module-2-plans-4-8-summary.md`, and `module-2-outline.md`, which keeps its own numbering.
- **"Main test set"** is the plan's name for the 30 messages in `shop/messages.json`; the code calls the set `daily`.
- **The evidence (stage 3: v3, 18 December 2026; stage 5: v4, 19 December 2026, measured again after the rulings moved to the end of the reply's instructions; it replaces every earlier number of the old Lesson 4).** Success rules written before the runs. Main test set, two runs each: stage 3 right on 20 and 22 of 30, stage 5 on 27 and 27. Kept apart: stage 3 on 7 and 8 of 10, stage 5 on 10 and 10. Stage 5 with one change removed: without the first step's new sentence 27 and 27, without the code that sends all orders 27 and 27. Langfuse `pass_rate`: stage 3 0.800, stage 5 0.900 (on 18 December, with the v3 stage 5, the first stage 5 experiment scored 0.800 against a dataset that had not been uploaded again). Saved runs: `20261218-195711-stage3.json`, `20261219-000440-stage5.json`, `20261218-195943-stage3.json`, `20261219-000537-stage5.json`. In both stage 5 runs the same three messages are wrong: `long-angry` (a proposal of £9.00, no hand-over), `question-only` (a proposal of £29.80 for a question) and `bag-faulty` (an unneeded hand-over).
- **One more build item: apply RUNBOOK section 7 naming.** In `stage8.py` and `stage9.py`, `reset()` empties the state before a test run and runs only in tests, so it gets an eval name in both files. `write_answer()` in `stage8.py` gives each test message its own state folder (`state/tests/<id>/`), and `stage9.py` calls it from `write_answer()` and so from `handle()`: the test state folder moves into an eval function, as in Lesson 8's plan. `check.py` is a test runner as a whole; its `no_model_tests()` and `model_tests()` already say so. `bad_change.py` runs only as a test. In `judge.py`, `grade_run()` (`python judge.py run`, used in R6) is eval-only. The lesson says in one sentence, where it first shows one of them, that the product never calls it.

## Consolidation notes (18 December 2026, after the plans of Lessons 4 to 8 were read together)

These notes are newer than the text below. Where they differ, the notes are right. The owner's decisions are collected in [`module-2-plans-4-8-summary.md`](module-2-plans-4-8-summary.md).

**Words.** Answer (the model's output) and reply (what the customer gets), as in the published Lesson 3.

**Closed by code changes made after this plan was written** (checked in the code on 18 December):

- **Conflicts 1 and 2, and most of open question 1 (the saved route).** `evaluate.py` now routes each saved answer with `stage6.route()`, the judge at run time, from stage 6 on, saves a route also for a row with a model error, and prints "Sent" and "Queued or held". "Right" still counts the model's answer. So a saved run of stage 8 or 9 shows held replies, and the week (R7) can be made with `evaluate.py stage8 --week`. In R6, the judge's holds on the bad change can be read from the saved run; a separate `judge.py run` is not needed.
- **This makes one sentence of this plan wrong.** Section 1's note says that `check.py` "does not run the judge". It now does, through `evaluate.eval_run`, to save the route. The lesson says instead: the pass count is on the model's answer, before the judge; the route shows what the customer got. A full `check.py` also makes more requests than before (one judge call for each reply that would be sent); each step states its number of requests.
- **Conflict 7 is now real.** `HELPDESK_MODEL` changes the judge too, and the judge now runs in every `evaluate.py` run of stage 9. The pass counts of the model table are not affected (they are counted before the judge), but the routes are. Either the judge's model is set apart, or the table reports only the answers. A default technical choice; see the summary.
- **Conflict 4 (stage 8's proposal line).** The re-plan file was corrected: stage 8 writes no line of its own.
- **Conflict 5 (the queue reason of a held answer).** `stage6.route()` now uses `held_because` as the queue reason, so the queue by reason (section 4) can tell "switched off" and the time limit from `outside_rules`.
- **Conflict 10.** `stage5.py` has a `main()`; stages 7 to 9 still have none.
- **Conflict 12.** Lesson 5's contract (the kept-apart messages moved there with the split) does not cite stage 9 on the kept-apart messages.
- Still open: conflicts 3, 6, 8, 9, 11, 13 and 14.

**Contract edits.** All eight were applied to `CURRICULUM.md`. Two were reworded so that they state no result in advance: in edit 2, "It also compares what the judge at run time and the test before a release catch (to rerun)"; in edit 5, "the lesson reports as it comes how many of the wrong amounts the judge at run time holds". Edit 2 also says that the saved route shows what the customer got.

**From the stage 5 runs** (Lesson 5's runs since the split; the v4 runs of 19 December 2026 show the same)**.** The failure that this lesson's story needs is there again: in both stage 5 runs, `question-only` gets a proposal of £29.80 although the customer only asked a question. So the thread "Lesson 5 leaves it open, Lesson 9 fixes it from real use" holds so far. One new risk: Lesson 6's reader reads stage 5's sent replies and may note this very failure. The owner decides whether Lesson 6 fixes it or leaves it open with a stated reason (see the summary); if Lesson 6 fixes it, section 5 here is built on whatever the new week shows.

## Does the contract still fit?

**The question stays:** how do you notice that the help desk got worse, and prevent it? The re-plan does not change it. It makes the question more urgent, and the lesson's opening says why: since Lesson 3 nobody reads a reply before the customer does. Before the re-plan, a colleague who read every draft was a last check on every change. Now a change that makes the replies worse reaches customers at once, and nobody is in a position to notice.

- **Reader can (unchanged):** change the instructions or the model with evidence, and learn from real use.
- **Bridge in (unchanged):** Lesson 8's `Next`: the help desk passes our messages and stays inside its limits. Real customers will write something else, and the model or the instructions will change.
- **Bridge out (unchanged):** the module ends. One sentence recalls that the shop's rules fit into one request (Lesson 3); when its documents no longer fit, the help desk must search them. Module 3 starts there.

What the re-plan changes inside the lesson (none changes the question, the result or the bridge):

1. **What "real use" is.** A week of real use is now a week of replies that were sent. The stored week must hold the route of each message: sent, queued with its reason, or held by the judge. The old stored week (`shop/week_run.json`) has no route, and was made with the old instructions.
2. **Whom the reader reads for.** Lesson 6 reads replies from test runs. Lesson 9 reads a sample of the sent replies of the week. These are the replies that no person saw. The staff's changes cover only proposals; the queue covers only cases that the model or the judge sent to a person. A sent reply without a proposal has no person behind it at all, so the sample starts there.
3. **What a staff change costs.** When a colleague changes or refuses a proposal, the customer has already read the amount (Lesson 3 said so). The count of changed proposals is therefore also a count of customers who were told a wrong amount.
4. **What the judge does not catch.** The judge holds a reply that leaves a point unanswered, and does not check that an amount is correct (Lesson 6). The bad change of this lesson (rule 4 removed from the instructions) is written to produce wrong amounts in complete replies. So the lesson can show that the check at run time and the test before a release catch different things. Whether the judge really holds none of those replies is **to fill in from the reruns**.
5. **What `check.py` counts.** `evaluate.py` checks the model's answer, before the judge, "as before" (re-plan, section 6). The lesson must say this in one sentence, because under automatic replies "right" in the test and "what the customer got" are no longer the same thing: a right answer that the judge holds is counted as right, and the customer gets the fixed reply.

## Sections

Six teaching sections. The order follows the two halves of Lesson 8's `Next`: the instructions or the model change (sections 1 to 3), and real customers write something else (sections 4 and 5). Section 6 uses both.

| Section | Question it answers | Owned concept | Code or data used | Why the next section follows |
|---|---|---|---|---|
| Opening | — | — | Lesson 8's `Next` | Picks up both halves in two sentences. Adds the reason from the re-plan: nobody reads a reply before the customer does, so nobody would notice a worse help desk. Poses the question, and says what the reader will be able to do |
| 1. How do you know that a change did not make the help desk worse? | What do I run before a change goes out, and what does it tell me? | Tests before each release: one command that runs every test, saves the result, and ends in pass or fail. What it measures (the model's answer for each message, before the judge) | `check.py` (`no_model_tests`, `model_tests`, the exit code, the saved report); `bad_change.py` as the first example: one rule removed, nothing crashes, the replies stay polite and complete. How many messages of the main test set are then right, and how many of those replies the judge would hold: to fill in from the reruns | `check.py` must answer pass or fail. But the same help desk, with no change, does not give the same count in every run. Which count is a failure? |
| 2. Where is the line, when the results vary without any change? | How do I choose the number below which the check fails? | A threshold for results that vary: written down before the run; set from several runs of the unchanged help desk, a little below the usual result, not "the last result". A set where every case must pass (attacks, failures from use) has its total as threshold. The trade-off: a high threshold fails without a real change, and a low one lets a small worsening through | `thresholds.json` (rewritten from the reruns, with the reason in the file); several `check.py` runs of the unchanged stage 9 (to fill in) | The check is now a rule. But a full run needs a model, a login and minutes. Which part of it can run on every push, without anyone remembering? |
| 3. Which tests can run on GitHub on every push, and which need a model? | What goes into CI, and why not everything? | Which tests need a model. The tests of code (the limits, the checking code, `route()`) need none and give the same result every time, so they run in GitHub Actions and can be a required check. The tests that need a model run on the reader's computer; the true reasons (the token of `claude setup-token` belongs to one person's subscription, the project is public, not tested) | `check.py --no-model`, `test_limits.py`, `test_checks.py`, `.github/workflows/helpdesk-tests.yml` | Every change now passes two gates. Both use messages that we wrote. Customers write other things, and since Lesson 3 their replies go out unread |
| 4. What does a week of real use show, and what must you read? | What can I count without reading, and which replies do I have to read myself? | Reading a sample of real use. First the counts that the help desk records by itself: how many replies were sent, how many cases were queued and for which reason, how many the judge held, how many proposals staff changed. Then what no count shows: a sent reply that nobody changed can still be wrong. How to choose the sample (every case that staff changed; then sent replies without a proposal, because no person saw them). One paragraph: the record of what the help desk did and who approved it, as evidence | `shop/week_messages.json`, the regenerated `shop/week_run.json` (with routes and steps) and `shop/week_staff_changes.json`; the audit record of `limits.py` (`audit.jsonl`: each tool call, each approval with the colleague's name) | The reading finds a failure (which one: to fill in from the reruns). If it is fixed by hand and forgotten, a later change can bring it back, and nobody will notice |
| 5. How does a failure from real use become a test? | What do I do with the failure, in which order? | From a failure to a test: the message and the result agreed with the shop's owner become a case; run it several times before any fix, to see that the failure is real; change one sentence; run `check.py`, which shows what the fix broke elsewhere; refine; the new set gets a threshold. The first fix and the refined fix are both shown | `shop/from_use.json`, `shop/from_use_results.json`, `QUESTIONS` in `stage9.py`, `evaluate.py stage8 --from-use` and `stage9 --from-use`, `check.py`. All counts, and what the first fix broke: to fill in from the reruns | The instructions were changed with evidence. The other thing that changes is the model, and it changes everything at once |
| 6. How do you choose a model? | Is another model better for this help desk, and what does it cost in time and tokens? | Time and tokens per request; choosing a model. The same check as for any change: `check.py` with the other model, then results, time and tokens side by side. What the times are not: they include the start of the runtime, depend on how many requests run together and on subscription limits, so they compare two models and are not the times of a product. One sentence on the prompt cache, with a link to Lesson 1 | `HELPDESK_MODEL` in `model.py`; the median line that `evaluate.py` prints; the table (to fill in from the reruns) | Leads to Try it and `Next` |
| Try it | — | Application only | See "Try it: candidate steps" | — |
| Key takeaways | — | Nothing new | — | — |
| Next | — | — | Contract | Ends the module. See "Bridges" |

**Swap test.**

- 2 needs 1: a threshold is a rule for the command that 1 introduces.
- 3 needs 2: it splits the check that 1 and 2 built into the part with a threshold and the part without.
- 5 needs 4 (the failure) and 1 and 2 (`check.py` is what catches the first fix).
- 6 needs 1, 2 and 5: the model is judged by the same check, which now includes the set from real use.
- **3 and 4 are the weak pair.** Section 4 uses nothing that section 3 teaches. The place of 3 is fixed from the other side: 4 and 5 must be neighbours, 5 and 6 must be neighbours, and 3 needs 2. The link out of 3 ("both gates use messages that we wrote") is true of 2 as well, so the reviewer for gate 3 should test this link first. If it fails, the alternative is to make the GitHub part the last subsection of section 2 under its own question heading.

**A second possible order, not chosen:** the week first (4, 5), then `check.py` because the first fix broke something (1, 2, 3), then the model (6). It is also chained. It is not chosen because the fix in section 5 would then use a check that the reader has not met, and because the contract lists `check.py` first.

### Section notes

**Section 1.** Reason first: since Lesson 3 no person reads a reply before it goes out, so a test before the change is the only place where a worse reply can be stopped. Then the bad change as a demonstration, without editing a file (`python bad_change.py`). After the code block of `check.py`, the mechanism: `no_model_tests` starts the two test files as separate programs and looks only at their exit code; `model_tests` runs stage 9 on four sets through `evaluate.eval_run`; the report is saved in `results/`; the exit code is 0 or 1 so that another program can use it. Say what `check.py` counts: the model's answer, before the judge. (When this plan was written, `check.py` did not run the judge; since 18 December `evaluate.py` runs it to save the route. See the consolidation notes.) No threshold number is discussed here; the output of `bad_change.py` shows "BELOW", and section 2 explains the number.

**Section 2.** Shows `thresholds.json` as it will be after the reruns: the numbers, and the two sentences in the file that say when and why. After the block: who wrote the number (a person, before the run), what `check.py` compares (`right >= threshold` for each set), and why two sets have their total as threshold. Recap of Lesson 4 in at most two sentences (what 30 cases can show). Application of Module 1, Lesson 7 (repeat the run; a rule before the run): linked, not taught again. Limit, stated plainly: a threshold a little below the usual result does not see a worsening of one message in thirty.

**Section 3.** After the workflow block: what starts it (a pull request or a push to `main` that touches `examples/helpdesk/`), what it runs (`python check.py --no-model`), what it has no access to (no login, no secret). One sentence with a link: making it a required check is Module 1, Lessons 4 and 6. A table with two rows, "needs no model" and "needs a model", is enough; no diagram. The optional box on `CLAUDE_CODE_OAUTH_TOKEN` appears only if the owner's test in a private copy was done (owner's decision of 15 December 2026), with its two warnings; otherwise one sentence says that we have not tested it.

**Section 4.** The week is made up, and the lesson says so where it first appears. Order inside the section: (a) what the files hold; (b) the counts, each with what it can and cannot say: the queue by reason is the colleague's work, the held replies are the judge's work, a changed proposal is a customer who was told an amount that the shop then changed; (c) the reading, with the lesson's own notes on the sample; (d) the paragraph on the record as evidence. The term "monitoring" is defined here in one plain sentence (watching what the feature does in real use, with counts and by reading), because the job skill names it. Traces are Lesson 7's: the stored steps of a week message are an application, one sentence.

**Section 5.** The steps are shown as they were done, including the fix that failed. After the code block with `QUESTIONS`: where the sentence goes (it is added to stage 7's instructions for stage 9 only), what stays the same (tools, limits, route), and why the second sentence of the fix exists (what the first version broke: to fill in from the reruns). The agreed result for the new case is the shop owner's, as in Lesson 4 (application). If the reruns still show the failure that Lesson 5 left open, the lesson says that both messages are in the new set; this depends on Lesson 5's rerun (see "Risks").

**Section 6.** Application of Module 1, Lesson 7 (judge by result, cost and time), linked. No money and no prices: tokens and seconds only. The table states the model ids, the number of runs, how many requests ran at the same time (four: `asyncio.Semaphore(4)` in `evaluate.py`), and exactly which calls the time and the tokens cover. The paragraph on what changes in a product (an API key, a server, real customer data, rollout) is in `Next`, not here (see "Bridges").

### The diagram

One diagram, two-sided, in section 5 (or at the end of section 4): **before a release** on the left (a change, then `check.py` with our message sets and thresholds, then release or stop) and **in real use** on the right (replies sent, queue, staff changes, a sample read, a failure found). One arrow goes back from right to left: the failure becomes a case in the test sets. The point that the text cannot make as easily is that the two halves of the lesson form one loop, and that the test sets grow from use. It says what starts the flow (a change to the instructions or the model) and what the arrows mean (what one step passes to the next). If the draft's text carries the loop well in section 5's numbered steps, the diagram is dropped; no second diagram in any case.

## Each contract item and its section

| Contract item | Section |
|---|---|
| Job skill: monitoring | 4 |
| Job skill: time, tokens and model choice | 6 |
| Job skill: failures from real use become tests | 5 |
| Question | Opening; 1 to 3 (prevent), 4 and 5 (notice, then prevent again), 6 (a change made with evidence) |
| Starts from: tests (4, 5, 6) | 1, 2 (application) |
| Starts from: traces (7) | 4 (the stored steps, one sentence) |
| Starts from: limits (8) | 3 (the limit tests need no model); 4 (the audit record) |
| Starts from: required checks on GitHub (Module 1, Lessons 4 and 6) | 3 (link) |
| Builds: `check.py` runs every test and saves the result | 1 |
| Builds: fails below a threshold written first; runs vary, so not "the last result" | 2 |
| Builds: GitHub Actions runs the tests that need no model; the true reasons | 3 |
| Builds: a supplied week, with stored traces and the staff's changes; read a sample, count the changes | 4 |
| Builds: turn one failure into a test | 5 |
| Builds: a table of Haiku and Sonnet; concurrency; what the times are; one sentence on prompt caching | 6 |
| Check: `check.py` passes | 2 (to fill in) |
| Check: a bad change made on purpose, and `check.py` fails | 1 (shown), 2 (the number explained) |
| Check: the supplied week, the count of proposals that staff would change, the failure | 4 (to fill in) |
| Check: the failure and Lesson 5's open question become a test set | 5 (to fill in; depends on Lesson 5's rerun) |
| Check: the first fix made `check.py` fail; the refined fix; both steps shown | 5 (to fill in) |
| Check: the model table | 6 (to fill in) |
| Check: the workflow is written; it runs only after a push (open) | 3; the run on GitHub is evidence to collect |
| Reader can: change the instructions with evidence | 1, 2, 5 |
| Reader can: change the model with evidence | 6 |
| Reader can: learn from real use | 4, 5 |
| Owns: tests before each release | 1 |
| Owns: a threshold for results that vary | 2 |
| Owns: which tests need a model | 3 |
| Owns: reading a sample of real use | 4 |
| Owns: from a failure to a test | 5 |
| Owns: the record of what the help desk did and who approved it, as evidence (one paragraph) | 4 |
| Owns: time and tokens per request; choosing a model | 6 |
| One paragraph on what changes in a product, pointing to Module 4 | `Next` |
| Leaves out: judging by result, cost and time (Module 1, Lesson 7: apply) | 2 and 6, linked |
| Leaves out: hosting and rollout (Module 4) | `Next`, named only |
| Ends the module | `Next` |
| Re-plan: the week is generated again with stage 3's routing | 4 |
| Re-plan: Lesson 6 reads test runs, Lesson 9 reads real use | 4, one sentence |

## Recaps and mentions (owned elsewhere)

| Concept | Owner | Form here |
|---|---|---|
| Automatic replies; `route()`; the fixed reply; the queue; the approval line | Module 2, Lesson 3 | Recap, two sentences in the opening; then application (the routes of the week) |
| When code already knows the answer, code decides | Module 2, Lesson 3 | Not repeated |
| What an eval is; cases and agreed results; the pass rate; what 30 cases can show | Module 2, Lesson 4 | Recap, two sentences in section 2; application in 5 (a new case with the owner's result) |
| The two directions of the hand-over check and what each costs | Module 2, Lesson 4 | Application in section 4: a missed hand-over in the week is a reply that was sent |
| Messages kept apart | Module 2, Lesson 5 | Not used. `check.py` does not run the kept-apart set, and the lesson does not spend it |
| Reading outputs and writing a note on each; sorting a problem into code, rules or judge | Module 2, Lesson 6 | Application in section 4 (the reader reads the sample as in Lesson 6) and in 5 (the fix is a sentence in the instructions, and the lesson says in one clause why not code and not the judge) |
| LLM-as-a-judge; `send_or_hold`; the hold is narrow | Module 2, Lesson 6 | Recap, one sentence in section 1 (the judge asks only whether every point is answered); application in 4 (the count of held replies) |
| Traces; the stored steps of a run; Langfuse | Module 2, Lesson 7 | Application, one sentence in section 4. Langfuse gets at most one sentence: the stored week is a local file |
| Limits in code; tests of limits without a model; attack messages as tests | Module 2, Lesson 8 | Application in section 3 (`test_limits.py` runs in CI) and in 2 (the attack set must pass in full) |
| The audit record: what it holds and how it is written | Module 2, Lesson 8 | Lesson 8 builds it. Lesson 9 owns only its use as evidence, one paragraph |
| Approval outside the conversation | Module 2, Lesson 8 | Mention: the approval is in the record with the colleague's name |
| Token counts in a result; the prompt cache | Module 2, Lesson 1 | Mention with a link, one sentence in section 6 |
| A time limit for one answer | Module 2, Lesson 1 | Not repeated |
| A subscription login is for learning; a product uses an API key | Module 2, Lesson 1 | Recap, one sentence in section 3 (why the model tests stay local) and in `Next` |
| Required checks and branch protection on GitHub | Module 1, Lessons 4 and 6 | Link, one sentence in section 3 |
| One change at a time; repeat the run; a rule before the run; judging by result, cost and time; when to test again | Module 1, Lesson 7 | Application with a link, in sections 2, 5 and 6 |
| Hosting, rollout, real customer data in a product | Module 4 | Named in `Next` only |
| Searching documents | Module 3 | Named in `Next` only |

Terms that this lesson uses for the first time in the handbook, each with a plain definition where it appears: **threshold**, **release** (a change that goes out to customers), **monitoring**, **CI** (if the word is used at all; "GitHub Actions" may be enough), **median** (for the table). "Regression" is avoided: "the help desk got worse" says it.

## Try it: candidate steps

Every step changes something and says what the reader will see. None has been run for this plan. The final Try it keeps three or four of these; the request count of each step is stated as a count.

| # | Step | What changes | What the reader will see | Needs a test run? |
|---|---|---|---|---|
| A | Run `python check.py --no-model`. Then, in `limits.py`, change `LIMIT_PENCE` from `10000` to `20000`, run it again, and undo the change with `git checkout limits.py` | One limit in code | First "All limit tests passed." and "All check tests passed.", then `check.py: PASSED`. After the change, `test_limits.py` stops at the assertion for a proposal above £100, and `check.py: FAILED`. By reading the code: order 2015 was paid £150.00, so a proposal of £147.00 is then accepted. This is the test that GitHub runs | Yes, without a model |
| B | Run `python bad_change.py` | The instructions, in memory only: rule 4 is removed | The four sets with their counts, the main test set marked `BELOW`, and "check.py would FAIL". Then the reader opens the saved run and reads two replies with a wrong amount: complete, polite, and wrong. Counts: to fill in | Yes, with a model, at least twice. If the main test set does not fall below the threshold in every run, the step says what the reader may see instead |
| C | Before opening `week_staff_changes.json`: read the sent replies of the week that have no proposal, and write one line on each. Then add one message of the week, with the result that you think is right, as a third case in `shop/from_use.json` and `shop/from_use_results.json`, raise `"from-use"` in `thresholds.json` by one, and run `python evaluate.py stage9 --from-use` | The test set and its threshold | The reader's notes next to the lesson's (to fill in); then the count for three messages, and whether the new case passes. Undo with `git checkout shop thresholds.json` | Yes, with a model. Needs a way to read the week without opening raw JSON (see "Conflicts", item 9) |
| D | In `stage9.py`, replace `QUESTIONS` with the first version of the fix, run `python check.py`, then undo | One sentence of the instructions | `check.py: FAILED`, with the set and the messages that the first fix broke (to fill in). The reader sees a fix for one message break others, and the check catch it | Yes, with a model, at least twice. Kept only if the reruns reproduce the break; the exact first sentence must be recovered (see "Evidence to regenerate", R8) |
| E | Run `HELPDESK_MODEL=<the Sonnet model id of the rerun> python check.py` and compare the saved report with the last Haiku report | The model | The same four sets, with the other model's counts and the median line for time and tokens (to fill in). Optional, and marked as the step that uses the most of the reader's subscription limits | Yes, with a model |
| F | In `thresholds.json`, set `"daily"` to 30 and run `python check.py` twice; undo | The threshold | Whether an unchanged help desk fails its own check when the line is at the top (to fill in). Shows why the threshold has room | Yes, with a model. Likely dropped: it costs two full runs and may show nothing |

Recommended set, if the runs support it: A, B, C, and D or E. A is the only step without a model, so it comes first.

## Evidence to regenerate

Nothing from before the re-plan is used. Each run has a success rule that is written to a file **before** the run (kept with the run reports, outside the repository). The table says what each rule must decide; it does not say the result.

**Needed first, from Lesson 8's reruns** (not this lesson's runs, but this lesson cannot start without them): stage 8 on the main test set, the Lesson 7 set and the attack set, several runs each, after all code changes of the re-plan are final.

| # | What is regenerated | Command or file | The success rule, written before the run, must say |
|---|---|---|---|
| R1 | The no-model tests | `python test_limits.py`, `python test_checks.py`, `python check.py --no-model` | All pass. If one fails, the code is fixed before anything else is run |
| R2 | The GitHub Actions run | One pull request or push that touches `examples/helpdesk/`; the run's page is the evidence | The job `no-model-tests` ends green on GitHub, on a commit that contains the final code |
| R3 | The run-to-run spread of the unchanged help desk | `python evaluate.py stage9` on each of the four sets, a number of runs fixed in the rule | How many runs; that no instruction, code or data changes between them; that the counts are reported as they come |
| R4 | `thresholds.json` (stored file) | Rewritten by hand, with new `written` and `why_not_the_last_result` texts (both hold old numbers today) | How each threshold follows from R3 and from Lesson 8's reruns (for example: the lowest count seen, less one), decided before `check.py` runs once. Which sets must pass in full |
| R5 | `check.py` on the unchanged stage 9 | `python check.py`, a number of runs fixed in the rule | Passes in every run. If one run fails with no change, the rule says whether the threshold moves, and the lesson reports it |
| R6 | The bad change | `python bad_change.py`, at least two runs; then `python judge.py run` on one saved run of the bad change on the main test set | The main test set is below its threshold in every run. Which other sets may fall. For the judge: how many of the replies with a wrong amount it holds, reported as it comes (the lesson's point needs "few or none"; if the judge holds many, the sentence in section 1 changes) |
| R7 | The supplied week (stored files `shop/week_run.json` and `shop/week_staff_changes.json`) | Stage 8, before the fix of stage 9, on `shop/week_messages.json`, with the route of each message as the customer gets it (with the judge). `week_messages.json` and `week_results.json` stay as they are | That the stored run is the first complete run (no row with a model error), whatever it shows. What counts as a failure (a difference from `week_results.json`, or a false sentence found by reading). What we do if the first run shows no failure (see "Open questions", 2). How `week_staff_changes.json` is derived: by a fixed rule from the run and `week_results.json`, labelled as made up |
| R8 | The notes on the week's sample (a new stored file, for example `shop/week_notes.json`) | Written on the sent replies of R7, before any fix is written or run | Which replies are in the sample and why; that the notes are fixed in the file before R9. Who writes them is the owner's decision (see "Open questions", 3) |
| R9 | The test set from use (stored files `shop/from_use.json`, `shop/from_use_results.json`) | Rewritten from the failure that R7 and R8 show, with the shop owner's result | That the expected result is written before the fix runs. Whether Lesson 5's open case joins the set (only if Lesson 5's rerun still leaves it open) |
| R10 | The failure before the fix | `python evaluate.py stage8 --from-use`, five runs | How many wrong answers in how many runs count as "a real failure, not chance" |
| R11 | The first fix | The first version of the sentence in place of `QUESTIONS`, then `python check.py`, at least two runs | What "the check caught it" means: which set falls below its threshold. The exact first sentence is not in the repository (the comment in `stage9.py` gives it only in short form); it must be taken from the stage 9 report or written again before the run. If the first fix breaks nothing in the reruns, the lesson shows one fix only and says so |
| R12 | The refined fix (`QUESTIONS` in `stage9.py`, changed only if R9 names another failure) | `python evaluate.py stage9 --from-use`, five runs; then `python check.py` | The from-use set is right in every run, and `check.py` passes |
| R13 | The model table | The main test set with stage 9 (the old table used stage 8), Haiku and Sonnet, a number of runs for each fixed in the rule, four requests at a time | The model ids; which calls the time and the tokens cover; what difference between the two models counts as a difference, given the spread of R3 |
| R14 | The Try it steps | Each kept step, run as the reader would run it | For each step, the sentence under "What you will see", written before the run |
| R15 | Optional, the owner's: GitHub Actions with a token from `claude setup-token`, in a private copy, started by hand | — | Decided on 15 December 2026. Without it, the lesson says "we have not tested it" |

**Stored texts with old numbers that must be rewritten after the reruns:** `thresholds.json` (`written`, `why_not_the_last_result`, `from_use_added`); the comment in `stage9.py` on what the first fix broke; the docstring of `bad_change.py` if the expected result changes; the README section "What was tested, and when" and its stage table (row 8 does not list `stage9.py` or the week's files).

**Sources to open before the draft (gate 1), none opened for this plan:** GitHub's documentation on workflows started by `pull_request` and on secrets in pull requests from forks; GitHub's required status checks (already cited in Module 1, Lesson 6); the Claude Code documentation on `claude setup-token` and `CLAUDE_CODE_OAUTH_TOKEN`; the Agent SDK's page on authentication for a product; Anthropic's documentation on choosing a model and on the prompt cache; one named source for reading samples of real use (credited to its author, as an idea, not as product behaviour). Dates and versions of all runs go in Sources only.

## Bridges

**In, from Lesson 8.** Lesson 8's `Next` (contract): "the help desk passes our messages and stays inside its limits. Real customers will write something else, and the model or the instructions will change." Lesson 9's opening, in two sentences of recap: the help desk passes its tests and cannot break its limits; but its replies go out unread, the instructions and the model will change, and customers will write what no test message says. Then the question. The question does not change between the two passages. Lesson 8's contract needs no edit for this.

**Out: the module ends.** `Next` has three short parts, and teaches nothing:

1. What the reader has: a public project with tests, limits and a check before each change.
2. One paragraph on what changes in a product: an API key in place of the login, a server, real customer data, a rollout in steps. Module 4 takes these up. This paragraph is in `Next` because the owner's rule allows a pointer to a later part only there.
3. One sentence that recalls Lesson 3: the shop's twelve rules fit into one request. When the shop's documents no longer fit, the help desk must search them. Module 3 starts there.

Checked against the neighbours: the module table's row 8 ("Closes the module: when the shop's documents no longer fit into one request, the help desk must search them") and Lesson 3's "Leaves out: searching documents (Module 3)" agree with part 3. Module 3 has no contract yet, so only this line can be checked.

## Risks

- **The regenerated week may show another failure, or none.** The fix in `stage9.py`, `shop/from_use.json` and the story of two fixes were all made from the old week. With the new instructions the model may answer the same message correctly. Then section 5 is rewritten around whatever the new week shows, and `QUESTIONS` may change. The rule for R7 must be written so that we cannot pick the run that suits the story.
- **The thread from Lesson 5 may not hold.** The contract joins the week's failure with the case that Lesson 5 leaves open. Lesson 5 is rerun first; if its open case is gone or is another one, the sentence in Lesson 9 changes.
- **The first fix may break nothing in the reruns.** The lesson's strongest moment (the check catches a well-meant fix) is then missing. The lesson reports what happened; it does not keep an old result.
- **A set that sits at its threshold.** The outline's risk note said that one set was at its threshold in one run. If R3 shows the same, a reader's unchanged run can fail. The threshold needs room, decided before R5.
- **"Right" in the test is not "what the customer got".** `check.py` counts the model's answer; the judge can still hold it. If the lesson does not say this once, clearly, the reader cannot connect section 1 with the week's routes in section 4.
- **The week is made up, and small.** Twenty messages cannot show how often something happens in real use, and the staff's changes are derived by a rule, not made by staff. The lesson says both, and teaches the method, not a rate.
- **The sample.** With about twenty messages, "a sample" may be nearly all sent replies. The lesson still teaches how to choose (first the replies that no person saw), and says that a real week has too many replies to read all.
- **Length.** Six sections, three code blocks (`check.py`, `thresholds.json` with the workflow, `QUESTIONS`), one table of results and one diagram. If the draft goes above about 3,500 words, the model table moves to the README with a short summary in the lesson (the outline allows this), before any explanation is cut.
- **Times.** Subscription limits and the start of the runtime change the seconds from run to run. The table gives medians and says what they compare. No money and no prices anywhere.
- **The login.** Every model run of this lesson uses the reader's subscription limits; a full `check.py` is the largest command of the module. Each step states its number of requests.

## Conflicts found, for the owner

With the re-plan or in the example's code. This plan changes none of them.

1. **(Closed in code on 18 December; see the consolidation notes.)** **The saved route is not the customer's route.** `evaluate.py` saves `route=stage3.route(d)` for every stage. From stage 6 the route includes the judge (`stage6.route`), so for stages 6 to 9 the saved route never shows a held reply. The re-plan (section 2) says that the saved results record the route of each message. For the week (R7) the route must be the one that `stage8.handle` returns.
2. **A row with a model error had no `route` key** in `evaluate.py` when this plan was started. A change made in the working tree during the planning (not by this plan, not committed) adds `route=stage3.route(None)`. It is still stage 3's route, so item 1 stays open.
3. **The old week is stale in three ways.** `shop/week_run.json` was made with the old instructions, has no routes, and its replies end with the line that the old stage 8 added. `shop/week_staff_changes.json` names the old run file.
4. **Stage 8's proposal line.** The re-plan (section 2) says that stage 8 keeps its own line and drops stage 3's. The code does the opposite: `stage8.py` leaves the line to `stage3.route()`. One of the two must change; this is Lesson 8's, but the week's replies depend on it.
5. **(Closed in code on 18 December.)** **The off switch and the time limit enter the queue with a wrong reason.** `HELD` in `stage8.py` has `hand_over: "outside_rules"`, so `route()` queues these cases as `outside_rules`. A count of the queue by reason (section 4) would then be wrong. `held_because` is not carried into the route.
6. **The time in the table is not the customer's wait.** `seconds` is measured inside `stage7.run_agent` only. It leaves out the first call that finds the order numbers (`stage5.find_orders`) and the judge's call. The lesson must say exactly what is timed, or the code must time the whole message.
7. **The judge uses the same model setting.** `judge.py` calls `ask()` with `model.MODEL`, so `HELPDESK_MODEL` changes the judge as well. Today this does not touch the table, because `evaluate.py` does not run the judge. If item 1 is fixed by running the judge, a model comparison changes two things at once unless the judge's model is set apart.
8. **The audit record does not hold what was sent.** `limits.audit` records tool calls and approvals. No record says which reply went to which customer without a person, or which case was queued and why. Under automatic replies that is the first thing a shop would want as evidence. The paragraph in section 4 can only describe what the record holds; the routes are in the run file. Also, `evaluate.py` gives each test message its own state folder and empties it before each run, so the week's audit record is not stored with the week.
9. **No way to read the week except raw JSON.** There is no command that prints the week's routes, the staff's changes and the sent replies. Try it step C needs one (a few lines, for example `python evaluate.py show shop/week_run.json`), or the lesson asks the reader to read JSON.
10. **Stages 7 to 9 have no `main()`** (stage 5 got one in the working tree during the planning) that prints the route of each message, although the re-plan says "every stage's `main()`". For this lesson it matters only for item 9.
11. **No test without a model for the hold.** `send_or_hold` is plain code, and `test_checks.py` does not test it; the hold path of `stage6.route` is not covered by what GitHub runs. This is Lesson 6's, but section 3 lists what runs in CI.
12. **Lesson 5's contract (Lesson 4's when this was written) cites stage 9** on the kept-apart messages. Stage 9 is final only after this lesson's reruns, and each run on that set spends some of its value. Lesson 5 is written first, so it cannot use a stage 9 result.
13. **Old numbers in stored texts:** `thresholds.json` and a comment in `stage9.py` (listed under "Evidence to regenerate").
14. **The GitHub Actions run could not be checked** for this plan (no GitHub login in this session). The contract's "it runs only after a push (open)" stays open.

## Proposed contract edits

For `editorial/CURRICULUM.md`, section "Module 2, Lesson 9 — Keeping it good". Not applied. Old text is quoted exactly; each old text was found exactly once in the file on 18 December 2026, while other contracts in the file were being edited in parallel.

**Edit 1 — Starts from.**

Old:

```text
- **Starts from:** tests (4, 5, 6), traces (7), limits (8); required checks on GitHub (Module 1, Lessons 4 and 6: link).
```

New:

```text
- **Starts from:** replies that go out without a person reading them, and the colleague's queue (3); tests (4, 5, 6); the judge that holds a reply (6); traces (7); limits, and the record of what the help desk did (8); required checks on GitHub (Module 1, Lessons 4 and 6: link).
```

**Edit 2 — `check.py`.**

Old:

```text
    - `check.py` runs every test and saves the result. It fails below a threshold that the reader writes down first; runs vary (28 or 29 of 30 with no change), so the threshold is not "the last result".
```

New:

```text
    - `check.py` runs every test and saves the result. It fails below a threshold that the reader writes down first; runs vary with no change (numbers to rerun), so the threshold is not "the last result". The lesson says once what the test counts: the model's answer for each message, before the judge. It also shows that the judge at run time and the test before a release catch different things.
```

**Edit 3 — the supplied week.**

Old:

```text
    - **A supplied week** of about 20 new messages, with stored traces and a file that says which proposals staff changed. The reader reads a sample, counts the changes, and turns one failure into a test.
```

New:

```text
    - **A supplied week** of 20 new messages, made up, run through stage 8 with its routing. The stored run holds, for each message, the route (sent, queued with its reason, or held by the judge), the reply that the customer got and the steps; a second file says which proposals staff changed. The reader first counts what the files show without reading a reply (routes, the queue by reason, staff changes), then reads a sample of the sent replies, starting with those that have no proposal, because no person saw them, and turns one failure into a test.
```

**Edit 4 — the table of models.**

Old:

```text
    - **A table** of Haiku and Sonnet by results, time per request and tokens. It states how many requests ran at the same time, and that the times include the start of the runtime and depend on subscription limits: they compare the two models, and are not the times of a product. One sentence on prompt caching, with a link.
```

New:

```text
    - **A table** of Haiku and Sonnet by results, time per request and tokens. It states how many requests ran at the same time, which calls the time and the tokens cover, and that the times include the start of the runtime and depend on subscription limits: they compare the two models, and are not the times of a product. One sentence on prompt caching, with a link.
```

**Edit 5 — Check.** The old paragraph is the whole bullet that starts with the text below and ends with "it runs only after a push (open)."

Old (start of the bullet, exact):

```text
- **Check (to rerun: measured before the re-plan of 18 December 2026):** measured on 15 December 2026 (stage 9 report). A new supplied week is generated with the routing of stage 3. `check.py` passes.
```

New (the whole bullet):

```text
- **Check (to rerun; no result here is current, and none is stated until the reruns):** each run has a rule written before it (list: `drafts/m2-lesson-9-plan.md`, "Evidence to regenerate"). What must be shown: the tests without a model pass, on the reader's computer and in GitHub Actions; `check.py` passes on the unchanged stage 9 in repeated runs, with thresholds written from those runs before the first check; a bad change made on purpose (shop rule 4 removed from the instructions) brings the main test set below the threshold, and the judge at run time does not stop the wrong amounts; the supplied week, generated again with stage 8's routing, with its routes, the proposals that staff would change, and at least one failure found by counting or by reading; that failure as a test set, failing before the fix in repeated runs and passing after it, with `check.py` passing; the model table on the 30 messages of the main test set. If the first fix breaks other messages and `check.py` catches it, the lesson shows both steps; if not, it shows one. The failures named before the re-plan (a question answered with a proposal; a first fix that stopped proposals for faulty goods) are not used unless the reruns show them. The GitHub Actions workflow is written; it runs only after a push (open).
```

**Edit 6 — Owns.**

Old:

```text
reading a sample of real use; from a failure to a test;
```

New:

```text
reading a sample of real use: what the routes, the queue and the staff's changes count without anyone reading, and what only reading a sent reply shows; from a failure to a test;
```

**Edit 7 — Leaves out.**

Old:

```text
- **Leaves out:** judging by result, cost and time (Module 1, Lesson 7: apply); hosting and rollout (Module 4).
```

New:

```text
- **Leaves out:** judging by result, cost and time (Module 1, Lesson 7: apply); writing a note on each reply, and the judge (6: apply); how the record of what the help desk did is written (8); hosting and rollout (Module 4).
```

**Edit 8 — topics table, row "A person in the loop"** (optional; only if the owner accepts Edit 6).

Old:

```text
approval outside the conversation, code checks again: M2 L8 |
```

New:

```text
approval outside the conversation, code checks again: M2 L8 · what the queue and the colleague's changes show about real use: M2 L9 |
```

No edit is proposed for the question, "Reader can", "Ends the module", the module table's row 8, the table "who decides and who acts" (row 7, 8 stays), or Lesson 8's "Next problem".

## Open questions for the owner

1. **Should the test count the route, or the model's answer?** Today `check.py` counts the answer before the judge (the re-plan says "as before"). Alternative: `evaluate.py` runs `handle()` and also saves and prints how many replies were sent, queued and held, without changing what "right" means. The plan assumes at least this for the week (R7). A further step, a second threshold for missed hand-overs (a missed hand-over is now a wrong reply already sent), is possible; the plan does not assume it. **Decided (18 December 2026):** closed in code before the decisions (see the consolidation notes): the count stays on the model's answer, and the saved route shows sent, queued and held.
2. **If the first regenerated week shows no failure:** (a) store it anyway and teach section 5 with the case that Lesson 5 leaves open; (b) run the week up to a fixed number of times, keep every run, store the first that shows a failure, and say in the lesson that this run was chosen to show one (as Lesson 4 does for `cushions-from`); (c) write new week messages. The plan proposes (b), fixed in the rule before the first run. **Decided (18 December 2026):** (b) (owner decision 6).
3. **Who writes the notes on the week's sample (R8)?** For Lesson 6 the owner decided that Claude writes the shop owner's notes, as made-up data labelled as such, fixed in a file before the judge runs. The plan proposes the same here, fixed before any fix is written. **Decided (18 December 2026):** Claude, by Lesson 6's method; the handbook owner reads them, and may correct one, before any fix is written (owner decision 4).
4. **Does `week_staff_changes.json` also say what the colleague did with queued cases** (for example, which hand-overs did not need a person)? It would make the queue count more useful and adds made-up data. The plan keeps the file to proposals, as the contract says. **Decided (18 December 2026):** proposals only (default 12).
5. **Is the product paragraph in `Next`?** It points to Module 4, and the owner's rule allows a forward pointer only in the closing `Next`. The alternative is the end of section 6, which the runbook allows where the contract needs it. **Decided (18 December 2026):** in `Next` (default 12).
6. **The code items in "Conflicts"** (1, 2, 5, 6, 7, 8, 9): which are fixed before the reruns, and by whom. Items 1 and 9 block R7 and Try it step C. **Decided (18 December 2026):** all code requests are made in one change before any rerun, and the code is then frozen (default 2); the record of what the help desk did also holds the route (default 11).
7. **The model table: stage 9 or stage 8?** The old table ran stage 8. Stage 9 is the help desk as it ends the module; the plan proposes stage 9. **Decided (18 December 2026):** stage 9 (default 12).
8. **The optional token test in a private copy** (decided yes on 15 December 2026): is it done before this lesson, or does the lesson say "not tested"? **Decided (18 December 2026):** the lesson says "we have not tested it" unless the owner runs the test in a private copy first (default 12).
