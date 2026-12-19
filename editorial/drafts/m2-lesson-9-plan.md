# Module 2, Lesson 9 — Keeping it good: section plan

Written on 18 December 2026, before the draft (RUNBOOK section 5, step 3), for the design of the re-plan [`module-2-replan-automation.md`](module-2-replan-automation.md) (version 2): the help desk sends its replies automatically from stage 3. The contract is "Module 2, Lesson 9 — Keeping it good" in [CURRICULUM.md](../CURRICULUM.md). The example is `examples/helpdesk/`: `check.py`, `thresholds.json`, `bad_change.py`, `stage9.py`, `test_limits.py`, `test_checks.py`, `evaluate.py`, the week in `shop/week_*.json`, `shop/from_use*.json`, and `.github/workflows/helpdesk-tests.yml`.

**No number in this plan is current.** Every result in the contract was measured on 15 December 2026, before the re-plan, with other instructions and without the routing. This plan describes what the code does and what each change was written for. Every count, and every named failure, is marked **to fill in from the reruns**. The old numbers must not appear in the lesson.

This plan edits no other file. Proposed changes to the contract are in "Proposed contract edits", as old text and new text. Problems found in the example's code are in "Conflicts", for the owner; this plan does not change the code.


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
