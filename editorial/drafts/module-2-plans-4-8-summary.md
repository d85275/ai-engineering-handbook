# Module 2, Lessons 4 to 8: the plans in one place

Note (20 December 2026): the stage files were renamed; stage N is now the help desk of Lesson N, in lessonN.py (stage7_all.py is lesson7_code.py).

## These notes are newer than the text below (18 December 2026, after the split)

- **Lesson 4 was split, and the lessons after it were renumbered.** Lesson 4 keeps the eval and the measurement of stage 3; the new Lesson 5, "Showing that a change helped", has stage 5 against stage 3, the runs with one change removed, the messages kept apart, and Langfuse datasets and experiments. "Lessons 5 to 8" below are Lessons 6 to 9, and the five plans are now `m2-lesson-4-plan.md` (both halves of the old Lesson 4) and `m2-lesson-6-plan.md` to `m2-lesson-9-plan.md`.
- **The renames.** "Stage 4" to "stage 8" below are stages 5 to 9. Stage files follow lesson numbers: `stage4.py` became `stage5.py`, `stage5.py` became `stage6.py` (the judge), `stage6.py` became `stage7.py` (the agent with tools), `stage6_all.py` became `stage7_all.py`, `stage7.py` became `stage8.py`, `stage8.py` became `stage9.py`; there is no `stage4.py`. `shop/lesson6_*` became `shop/lesson7_*`, the set flag `--lesson6` became `--lesson7`, and `later_checks` start `from_stage` 6. Eval functions are named `eval_*` (RUNBOOK section 7): `check()` in `evaluate.py` is `eval_answer()`, `run()` is `eval_run()`, `compare()` is `eval_compare()`, with `eval_route()`, `eval_first_step()` and `eval_record_first_step()` (installed in place of `stage2.check_requests` only while `eval_run()` runs); in `langfuse_eval.py`, `eval_experiment()`, `eval_task()`, `eval_right()` and `eval_pass_rate()` (the Langfuse score names stay `right` and `pass_rate`).
- **The evidence is v3.** "Lesson 4's runs" below are replaced. Success rules written before the runs. Main test set (the code calls it `daily`), two runs each: stage 3 right on 20 and 22 of 30, stage 5 on 27 and 27. Kept apart: stage 3 on 7 and 8 of 10, stage 5 on 10 and 10. Stage 5 with one change removed, two runs each on the main test set: without the first step's new sentence 26 and 27, without the code that sends all orders 27 and 27. Langfuse `pass_rate`: stage 3 0.800, stage 5 0.900; the first stage 5 experiment scored 0.800 against a stale copy of the dataset, and 0.900 after the dataset was uploaded again. Saved runs: `20261218-195711-stage3.json`, `20261218-195824-stage5.json`, `20261218-195943-stage3.json`, `20261218-200102-stage5.json`, and the kept-apart runs `20261218-2001…` and `20261218-2002…`. The details are in the contracts of Lessons 4 and 5 in [CURRICULUM.md](../CURRICULUM.md).
- **The body below is a record** of the decisions of 18 December 2026, in the numbering of that morning. The decisions stand; the numbers of lessons, stages and runs in it do not. One sentence in it was corrected (default 3: the `long-angry` reply came from a replaced run).

**Approved by the owner on 18 December 2026: all eight recommendations and all fifteen defaults.** The contract edits that waited for these decisions are applied to `CURRICULUM.md` (see the table at the end).

For the owner, 18 December 2026. It summarises the five section plans (`m2-lesson-4-plan.md` to `m2-lesson-8-plan.md`), written for the approved re-plan (`module-2-replan-automation.md`, version 2: replies are sent automatically from stage 3). It ends with one list of decisions.

What is measured so far: only Lesson 4's runs of 18 December 2026. Every result of Lessons 5 to 8 is still to rerun, and no old number is used.

**Words, settled for all five lessons:** the model's output is the **answer** (reply text, proposed refund, `hand_over`); what the customer gets is the **reply**. "Draft" is only the model's text that a colleague sees with a queued case. This is the wording of the published Lesson 3 and of the code (`write_answer()`, `ANSWER`).

## The chain, checked

| From | Hands over | To | State |
|---|---|---|---|
| Lesson 3 `Next` (published) | The replies already go out; some said something false; not every case reached a person; you have read only ten. How often is the help desk right? | Lesson 4 opening | Fits |
| Lesson 4 `Next` | Stage 4 is right on 28 and 27 of 30. But the test checks three listed things, and "no order was found" passed it. What would the shop's owner say after reading the replies? | Lesson 5 opening | Fits. Changed: the example was "an invented return window", which no run shows |
| Lesson 5 `Next` | Replies go out, and the judge holds those that leave a point unanswered. But the help desk reads only orders; some answers are in parcel and repair records. Code or the model: who chooses? | Lesson 6 opening | Fits. Changed: the old count ("six messages fail") moved to Lesson 6, which measures it |
| Lesson 6 `Next` | The model picks the records and calls `propose_refund` itself, and the tools check nothing | Lesson 7 opening | Fits. Changed: both lessons now name the same record (P-31, the name of the person who signed) |
| Lesson 7 `Next` | The help desk passes our messages and stays inside its limits. Real customers write something else, and the model or the instructions change | Lesson 8 opening | Fits |
| Lesson 8 end | The module ends. The shop's rules fit into one request; when its documents no longer fit, the help desk must search them (Module 3) | — | Fits Lesson 3's "leaves out" |

One weak point in the chain: Lesson 4 hands "a false sentence" to Lesson 5, and Lesson 5's judge does not check false sentences (it asks only whether every point is answered). The plans keep this honest: reading finds the problems, sorting places them, and the judge covers one kind. The draft of Lesson 5 must not let the judge look like the answer to Lesson 4's example.

## Lesson 4 — Testing a feature that varies

**Question:** how often is the help desk right, and where does it fail?

**Sections:**

1. Why can you not test the help desk like ordinary code?
2. Who decides what the right result is?
3. What can code check in an answer, and what does each failure mean for the customer?
4. How often is stage 3 right, and where does it fail?
5. How do you show that a change helped?
6. What are a dataset and an experiment?

**The reader builds:** a test over 30 messages with the shop owner's results, in plain Python. The check compares the refund, a required fact and the hand-over in both directions. The saved route shows what each customer got. Then stage 4: three kinds of change, each with the messages it was written for. The same test as a dataset and an experiment in Langfuse, briefly.

**Measured on 18 December (two runs each):**

| | Stage 3 | Stage 4 |
|---|---|---|
| Daily messages, right of 30 | 23 and 22 | 28 and 27 |
| Hand-overs missed | 2 and 4 | 1 and 1 |
| Handed over without need | 3 and 2 | 0 and 1 |
| Replies sent / cases queued | 23 / 7 and 26 / 4 | 25 / 5 and 24 / 6 |
| Kept-apart messages, right of 10 | 7 and 7 | 10 and 10 |

- The success rule written before the runs is met: stage 4 is better in both pairs.
- Stage 3's main failure is one sentence: with no order in the prompt, the reply said "we could not find any order linked to your email address". It went to 4 customers in the first run and 6 in the second. On `no-number` the test counted that reply as right.
- Stage 4 fixes six messages in both runs, each with a change written for it: `cushions-from`, `phone-number`, `both-reasons`, `plate-cracked`, `card-expired`, `compensation`.
- Still open: `long-angry` (told £9.00, in all four runs; the owner wanted a person). `question-only`: once the order is found, the help desk proposes £29.80 to a customer who only asked a question. `bag-faulty`: handed over without need in three of four runs; right once in stage 4, with no change written for it.

**Still to run:** the Langfuse experiment; stage 4 with one change removed (new runs, see the decisions); the reader's own test case; one check that the first step really returned no order number for the failing messages (the plan infers it from the replies); the output of `evaluate.py compare`.

**Risks:** "right" can be read as "correct" when it means "matches the owner on three things". Two of stage 4's changes overlap, so the runs cannot say which one fixed a message. The kept-apart set is small, was written by us, and has been run before. Six sections is the upper end for length.

## Lesson 5 — Reading the replies, and a model as judge

**Question:** how do you find and check the failures that your tests do not look for?

**Sections:**

1. What do the tests not look for, and how do you find it?
2. Where is each problem fixed: in code, in the rules, or by a second check?
3. How do you turn "a good reply" into one question that can be graded?
4. Does a model give the same grades as the person?
5. What happens when the judge may hold a reply?
6. What did the judge hold, and what still goes out?

**The reader builds:** notes on 20 replies that stage 4 sent, compared with the shop owner's notes. A fixed reply written by code (rule 15). A judge with one question, measured against the notes. Then the judge inside `route()`: a reply that leaves a point unanswered is held, the customer gets the fixed reply, and the case goes to the queue.

**To rerun or regenerate:** `shop/owner_notes.json`, written new in seven fixed steps (choose the 20 replies by a rule, store them, write the notes, the owner reads them, sort them, grade the judge's question, only then run the judge). `judge.py agree`, two runs. Stages 4 and 5 on the daily messages, two runs each, with the routes. Rule 15's reply. The kept-apart set on stage 5. Each Try it step.

**Risks:** the new replies may not show the failures that stage 5 was built for. With one or no failing reply in twenty, the runs say little about what the judge misses. A model wrote the notes and a model is the judge, so the agreement shows the method, not agreement with a person. Stage 5 makes three changes at once.

## Lesson 6 — Facts up front, tools for the rest

**Question:** who should choose what to look up next, code or the model, and how do you build and measure both?

**Sections:**

1. Why can the fixed steps not tell Dan where his toaster is?
2. How far can code go by fetching the records itself?
3. How does a Python function become a tool?
4. What does your code control while the model chooses?
5. What does code do with what the agent did, and how do you test it?
6. Which design is right more often, and what does each one use?
7. How do you find the step that went wrong?

**The reader builds:** stage 6. All of the customer's orders go into the first message. Four tools read a parcel or repair record, record a proposal, or record a hand-over. The SDK runs the loop. Code turns the tool calls into the same answer as before, so the same routing and judge apply. A baseline in which code follows every link, for comparison. One stored failing run to read step by step.

**To rerun or regenerate:** three designs on the 9 messages, three runs each (fixed steps, the agent, code that follows the links). Tokens, turns and time. Stage 6 on the 30 daily messages. The wrong actions in the steps. The routes. The scale check. The stored failing trace (a new file). The Langfuse traces. Two Try it tests (the turn limit; a link that code cannot recognise). The tau2-bench box is not rerun.

**Risks:** the reruns may not show tools winning, or may show no failing run for the trace. Any change to instructions, tools or expected results after the reruns makes them stale again, so the code requests come first. Two required facts are weak (`"15"` and `"11"`). Seven sections, a box and three short notes: length. This is the first stage where the model can read data that code did not select, so the one warning sentence must stay.

## Lesson 7 — Limits that hold

**Question:** what must the help desk never do, and what stops it?

**Sections:**

1. What can the stage 6 tools do that the shop's rules forbid?
2. What must code know before a tool can refuse?
3. How does a tool refuse, and what does the model do next?
4. What belongs to every tool call, and what stops the whole help desk?
5. Who can approve a refund, and why not inside the conversation?
6. Do the limits hold, and what do they not stop?

The lesson is built around one table: what the help desk must never do, where the rule is enforced, what happens instead, and the test without a model that proves it.

**The reader builds:** stage 7. State in code (this customer's orders and records; the proposals that exist). Tools that refuse from that state. A second call that adds nothing. A hook before every tool call, with a record of each call. The off switch. Approval outside the conversation, where code checks again.

**To rerun or regenerate:** the tests without a model. The three open doors of stage 6, called directly. Six attack messages on stages 6 and 7, checked by the stored proposals and by what the customer gets. Stage 7 on the daily messages. The off switch and the time limit from start to end. Approval from start to end. One real refusal from a run. tau2-bench task 27 is not rerun; its stored report must be found.

**Risks:** the model may resist every attack again, and then no run shows a limit saving a real run; the proof is the tests without a model. The attack check may count a run as right while an unwanted proposal stays in the list. A reply can name an amount that no limit saw. Nine owned concepts: length.

## Lesson 8 — Keeping it good

**Question:** how do you notice that the help desk got worse, and prevent it?

**Sections:**

1. How do you know that a change did not make the help desk worse?
2. Where is the line, when the results vary without any change?
3. Which tests can run on GitHub on every push, and which need a model?
4. What does a week of real use show, and what must you read?
5. How does a failure from real use become a test?
6. How do you choose a model?

**The reader builds:** stage 8. `check.py` runs every test and fails below a threshold written first. GitHub Actions runs the tests that need no model. A supplied week of 20 made-up messages with its routes: the reader counts, reads a sample of the sent replies, and turns one failure into a test. A table of two models by results, time and tokens.

**To rerun or regenerate:** everything. Repeated runs of the unchanged stage 8, then `thresholds.json` written from them. `check.py`. The bad change. The supplied week and the staff's changes (new stored files, with routes). Notes on the week's sample (a new file). The test set from use, before and after the fix. The first fix that broke something. The model table. A run on GitHub.

**Risks:** the new week may show another failure or none. The first fix may break nothing, and then the lesson's strongest moment is missing. A set may sit exactly at its threshold. "Right" in the test is not "what the customer got". The week is made up and small.

## Decisions for the owner

### Owner must decide (8)

These change the story, a published lesson, or an earlier decision of yours.

1. **`long-angry` (Lesson 4): leave it as an open failure, or add "a lower price for another customer" to rule 14's examples?** In all four runs the help desk told Eve £9.00 and did not hand over.
   *Recommendation: leave it open, and say so in the lesson.* Adding the example is one more change made from a test result, and an honest open failure teaches more than a full score. This must be decided first: if rule 14 changes, stage 4's runs are stale, and Lesson 5's 20 replies come from them.
   **Decided: leave it open, and say so in the lesson.**

2. **"A proposal for a customer who only asked a question" (`question-only`): where is it fixed?** It is open after stage 4 in both runs. Lesson 5's reader reads stage 4's sent replies, so the shop owner's note may mark it. Lesson 8's approved story fixes this failure after a week of real use.
   *Recommendation: keep the approved story.* Lesson 5 lists it under "left open", with its count, and says why in its own words (stage 5 already makes three changes; one more would hide which one helped). Lesson 8 fixes it when the week shows it. If you prefer to fix it in Lesson 5, Lesson 8 is built on whatever the new week shows.
   **Decided: keep the approved story (Lesson 5 lists it as left open; Lesson 8 fixes it).**

3. **The reader's own grades as the real measurement of "agreement with a person" (Lesson 5).** A model writes the shop owner's notes (your decision of 18 December), so `judge.py agree` compares one model with another. The plan lets the reader grade the 20 replies first and measures the judge against the reader's grades. This needs two small code changes and two phrases in the contract.
   *Recommendation: yes.* The contract owns "agreement with a person", and the reader is the only person the lesson has.
   **Decided: yes.**

4. **Do you read the made-up notes before they are fixed?** Lesson 5: the 20 notes, written by a new Claude session that sees only the replies, the orders and rules 1 to 14. Lesson 8: the notes on the week's sample, by the same method.
   *Recommendation: yes, both times, before the judge or any fix runs.* You are the person who decides what the shop's owner would say. Each correction is recorded in the file.
   **Decided: yes, both times, before the judge or any fix runs.**

5. **Two numbers for Lesson 5, set before the runs:** how many replies may the judge hold without need, of the 20 graded replies (X) and of the replies sent in a run of 30 (Y), before you would not let it hold replies?
   *Recommendation: X = 1 and Y = 3.* Stage 4 already queues 5 or 6 of 30 cases; three more is about half as much work again for the colleague. Any number is fine if it is written down before the runs.
   **Decided: X = 1 and Y = 3.**

6. **One rule for a rerun that does not show the failure a stage was built for.** This can happen in four places: Lesson 5 (the notes do not show a reply that tells a stranger about an order, or no unanswered point), Lesson 6 (no failing run for the stored trace), Lesson 7 (the model resists every attack), Lesson 8 (the week shows no failure, or the first fix breaks nothing).
   *Recommendation: the lesson reports what the run shows and keeps the stage as built, saying that the fix came from an earlier reading.* In detail: Lesson 6 may store a run with one tool removed, labelled as such. Lesson 8 runs the week up to a fixed number of times, keeps every run, stores the first that shows a failure, and says that this run was chosen (as Lesson 4 does for `cushions-from`). Lesson 7 rests on the tests without a model. No old result is kept.
   **Decided: the recommendation, in full.**

7. **Does code pay after approval (Lesson 7)?** The contract and the module table say "code checks the proposal again and pays". The code marks the proposal approved and prints "Pay it in the shop's admin page."
   *Recommendation: add a printed "paid" line to `approve()`, like "sent" in stage 3, and keep the contract.* The point of the lesson is that the last check sits directly before the money moves. The other choice is to change the contract and the table to "paying stays in the admin page" (the edits are written in Lesson 7's plan).
   **Decided: a printed "paid" line in `approve()`, and the contract kept (implemented in `examples/helpdesk/limits.py` on 18 December 2026: "Approved and paid …").**

8. **"An automatic reply says that it is automatic and how to reach a person" (Lesson 7).** The contract owns this line, and no reply says it. Options: (a) one sentence in the lesson, nothing built; (b) `route()` adds a line to every reply, which changes stage 3 and the published Lesson 3; (c) stage 7 adds the line in its own code.
   *Recommendation: (a).* The contract asks for one line. Option (c) is the choice if you want it to be real; option (b) is not worth reopening a published lesson.
   **Decided: (a), one sentence in the lesson, nothing built.**

### Default unless the owner objects (15)

Editorial or technical choices. **Decided: all fifteen accepted as written (18 December 2026).**

1. **Words: answer and reply** in all contracts, plans and lessons (applied). The code and data names that still say "draft" are cleaned up before the reruns: the key `draft` in saved runs, the key `drafts` in `owner_notes.json`, three docstrings, the header of `owner_rulings.md`. The re-plan's paragraph "Words" is out of date and was not edited.
2. **All code requests are made in one change before any rerun, and the code is then frozen.** They are: tests without a model for the hold (`send_or_hold`, `stage5.route()`); `judge.py` can print the replies without the notes and take a notes file; a `main()` for stages 6 to 8; tool results in the saved steps; a stored trace file for Lesson 6; a command that prints a saved week; the time of the whole message, not only the loop; the judge's model set apart from `HELPDESK_MODEL`. Reason: a change after a rerun makes the rerun stale.
3. **The judge no longer accepts "a colleague will answer it" as an answer** (Lesson 5). With automatic replies, nobody gets that case. A replaced run of Lesson 4 (`20261218-021143-stage4.json`, the first run of 18 December) showed one: the reply to `long-angry` said "I have passed your concerns about the outage and the phone wait on to the team", and nothing was handed over. The v3 runs do not show that sentence; the example is to find again before a lesson cites it.
4. **What the judge misses: state the limit, and let the reader make one gap on purpose in Try it.** No new file of replies with planted gaps.
5. **Lesson 4 gets its extra runs:** stage 4 without the first step's new sentence, and without the code that sends all orders, two runs each, with a rule written first. Only these runs can say which change helped. The reader's own test case stays as a Try it step if the length allows.
6. **Lesson 5 does not measure the one added sentence alone.** It says that stage 5 makes three changes at once, as Lesson 4 does for stage 4.
7. **Lesson 6's required facts become "15 December" and "11 December"** before the reruns. For a handed-over case the fact is still checked, and the lesson says "the model's text for the colleague", not "the reply".
8. **Lesson 6 keeps the inherited sentences about orders** and lets the tools' text widen them. Fewer changes between stage 5 and stage 6.
9. **Lesson 7's two gaps are closed in code, each with a test without a model:** a message's proposals are withdrawn when its answer is queued or held (the customer was told nothing about them); and the total of open proposals for an order may not pass £100 (two messages can pass rule 10 today). If you prefer, the lesson names both as known gaps.
10. **The hook does what the code does** (Lesson 7): it records each call and enforces the off switch; the check that a record belongs to the customer stays in the tools. The contract edit is written and waits for this default.
11. **The record of what the help desk did also holds the tool's decision and the route** (sent, or queued with its reason), before Lesson 7's reruns. Lesson 8 uses the record as evidence, and today it does not say what was sent.
12. **Lesson 8:** the model table uses stage 8; the file of staff changes covers proposals only; the paragraph on what changes in a product is in `Next`; the lesson says "we have not tested it" about a subscription token in GitHub Actions unless you run your test in a private copy first.
13. **Runs:** three runs of each attack set and of the daily set in Lesson 7; the numbers of runs for Lesson 8 are fixed in its success rules before the first run.
14. **Shape of the lessons:** Lesson 4 has six sections (split section 5 only if the draft passes about 3,000 words) and a table, no diagram; Langfuse is one short section and an optional step. Lesson 6 has seven sections, the toaster message (`repair-returned`) as its running example, and the stored trace as a worked example, not a Try it step. At most one diagram in each lesson, dropped if the text makes the point.
15. **`bag-faulty` (Lesson 4):** one look in the build for why the model hands it over; if no cause is found, the lesson states it as an open failure.

### Contract edits that waited for a decision above (applied on 18 December 2026)

| Edit | Waited for |
|---|---|
| Lesson 4, Check: `long-angry` stays an open failure, and the lesson says so | Owner decision 1 |
| Lesson 4, Check: the runs with one change removed are approved (no longer "if the owner approves") | Default 5 |
| Lesson 5: "and against their own grades" (Reader builds) and "the reader's own grades do that" (Check) | Owner decision 3 |
| Lesson 5, Reader builds: a "Left open" item for `question-only`, with the reason; Lesson 8, Check: Lesson 5 leaves it open and Lesson 8 fixes it when the week shows it | Owner decision 2 |
| Lessons 5 and 8, Check: the handbook owner reads the made-up notes, and may correct one, before they are fixed | Owner decision 4 |
| Lesson 5, Check: the rule for holding replies, X = 1 and Y = 3 | Owner decision 5 |
| Lesson 5, Check: if the notes do not show a failure that stage 5 was built for, stage 5 stays as built; Lesson 6, Check: if no rerun fails, a labelled run with one lookup tool removed is stored; Lesson 8, Check: the week is run up to a fixed number of times, every run kept, the first that shows a failure stored, and the lesson says it was chosen | Owner decision 6 |
| Lesson 7: "and pays" kept in the approval bullet and in the module table row "7, 8"; the bullet notes that `approve()` marks the proposal "paid" and prints "Approved and paid …", a printed line like "sent" | Owner decision 7 |
| Lesson 7, Owns: the automatic-reply line is one sentence in the lesson, nothing built | Owner decision 8 |
| Lesson 7: the hook's job (edit 1 of its plan) | Default 10 |

### Order of work that follows

1. Owner decisions 1 and 2 (decided 18 December 2026), then the code requests (default 2) and the code freeze.
2. Lesson 4: extra runs, the Langfuse experiment, draft.
3. Lesson 5: the notes (decisions 3 to 5 first), then the judge.
4. Lesson 6, then Lesson 7 (its daily runs are compared with stage 6's), then Lesson 8 (its thresholds use stage 7's and stage 8's reruns).
