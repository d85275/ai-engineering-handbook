# Module 2, Lesson 4 — Testing a feature that varies: section plan

Note (20 December 2026): the stage files were renamed; stage N is now the help desk of Lesson N, in lessonN.py (stage7_all.py is lesson7_code.py).

## These notes are newer than the text below (18 December 2026, after the split)

- **The lesson was split.** The owner decided on 18 December 2026 to split this unpublished lesson in two. Lesson 4, "Testing a feature that varies", keeps sections 1 to 4 of this plan: why ordinary tests do not work, who decides the right result, what code checks in an answer and what each failure costs the customer, and how often stage 3 is right and where it fails. It builds the eval (`evaluate.py`), not a stage. The new Lesson 5, "Showing that a change helped", takes sections 5 and 6: stage 5 against stage 3, which change helped, the messages kept apart, and datasets and experiments in Langfuse. It builds stage 5 (`stage5.py`). Module 2 has nine lessons; the old Lessons 5 to 8 are Lessons 6 to 9, and their plans are `m2-lesson-6-plan.md` to `m2-lesson-9-plan.md`.
- **The evidence is v3, and it replaces every number below.** Success rules written before the runs. Main test set (the code calls it `daily`), two runs each: stage 3 right on 20 and 22 of 30, stage 5 on 27 and 27. Kept apart: stage 3 on 7 and 8 of 10, stage 5 on 10 and 10. Stage 5 with one change removed, two runs each on the main test set: without the first step's new sentence 26 and 27, without the code that sends all orders 27 and 27. Langfuse `pass_rate`: stage 3 0.800, stage 5 0.900; the first stage 5 experiment scored 0.800 against a stale copy of the dataset, and 0.900 after the dataset was uploaded again. Saved runs: `20261218-195711-stage3.json`, `20261218-195824-stage5.json`, `20261218-195943-stage3.json`, `20261218-200102-stage5.json`, and the kept-apart runs `20261218-2001…` and `20261218-2002…`. The details are in the contracts of Lessons 4 and 5 in [CURRICULUM.md](../CURRICULUM.md).
- **The renames.** "Stage 4" below is stage 5. Stage files follow lesson numbers: `stage4.py` became `stage5.py`, `stage5.py` became `stage6.py` (the judge), `stage6.py` became `stage7.py` (the agent with tools), `stage6_all.py` became `stage7_all.py`, `stage7.py` became `stage8.py`, `stage8.py` became `stage9.py`; there is no `stage4.py`. `shop/lesson6_*` became `shop/lesson7_*`, the set flag `--lesson6` became `--lesson7`, and `later_checks` start `from_stage` 6. Eval functions are named `eval_*` (RUNBOOK section 7): `check()` in `evaluate.py` is `eval_answer()`, `run()` is `eval_run()`, `compare()` is `eval_compare()`, with `eval_route()`, `eval_first_step()` and `eval_record_first_step()` (installed in place of `stage2.check_requests` only while `eval_run()` runs); in `langfuse_eval.py`, `eval_experiment()`, `eval_task()`, `eval_right()` and `eval_pass_rate()` (the Langfuse score names stay `right` and `pass_rate`). "The daily messages" below are the main test set.
- **One fact below that no longer holds.** The reply to `long-angry` that says "I have passed your concerns … on to the team" was in `20261218-021143-stage4.json`, a replaced run. It is not in the v3 runs.
- **The body below is a record.** It was not rewritten: it has the old lesson number, the old stage and function names, and the numbers of the first runs of 18 December 2026. The contracts of Lessons 4 and 5 in `CURRICULUM.md` are current.

Written on 18 December 2026, before the draft (RUNBOOK section 5, step 3), for the current design: the re-plan [`module-2-replan-automation.md`](module-2-replan-automation.md), version 2, approved by the owner on 18 December 2026. The contract is "Module 2, Lesson 4 — Testing a feature that varies" in [CURRICULUM.md](../CURRICULUM.md), as edited with this plan (the edits are listed below). The example is `examples/helpdesk/evaluate.py`, `stage3.py`, `stage4.py` and `langfuse_eval.py`, with the files in `shop/`.

**Evidence: the runs of 18 December 2026 are in.** Stages 3 and 4, on the daily messages and on the kept-apart messages, two runs each (trial folder, `lesson4-build.log`; success rules in `stage4-success.txt`, written before the runs; result files in `examples/helpdesk/results/`). The section "Results of the 18 December runs" below holds every count, recounted from the saved files, and says where the results change this plan. Places in the tables that said "[18 Dec runs, to fill in]" now point to that section. Still not run: the runs with one change of stage 4 removed, the reader's own case, the Langfuse experiment. The numbers of 15 December 2026 were measured before the re-plan, with other instructions; the lesson must not use them.

What this plan states as design, read from the code and the data: what `check()` compares, what `route()` returns, what each change in `stage4.py` is, and which messages each change was written for.

**Consolidated on 18 December 2026** with the plans of Lessons 5 to 8; the owner's decisions are in [`module-2-plans-4-8-summary.md`](module-2-plans-4-8-summary.md).

## Does the contract still fit?

**The question stays:** "How often is the help desk right, and where does it fail?" The re-plan does not require a change. Lesson 3's published `Next` already asks this question in these words.

The re-plan changes what a failure *is*, and so the wording of four contract fields (the edits are in "Contract changes" below):

- **Bridge in.** Lesson 3 now ends: the replies already go out, most look right, some told the customer something false, not every case that needed a person reached one, and the reader has read only ten.
- **What a failure means.** Nobody reads a reply before the customer does. So each failing case is a reply that a real customer would already have received, or a case that a colleague had to handle for nothing. The lesson says this once, early, and uses it in every later section.
- **What "right" means.** The test checks three things in the model's answer. A reply can pass and still contain a false sentence. Lesson 3 showed this (`no-number` counted as right). So the lesson's answer to "how often is it right" is honest only with its limit: "right on the three things that the test checks".
- **Bridge out.** The test does not catch a false sentence in a reply. What would the shop's owner say after reading the replies?

- **Reader can** (unchanged): build a small eval, explain each failure, show that a change helped, and say what the test does not check.

## The owner's standing rules, applied here

- **Plain, concrete English.** Say who gets what: "Eve was told £9.00", not "a false negative on the hand-over". No "precision", "recall", "false positive" as teaching terms; if the draft names "overfitting" or "holdout set", it is one mention each, with the plain words first ("messages kept apart").
- **Headings are the reader's questions; the reason comes first in each section.**
- **After each code block, the mechanism:** what goes in, what the code compares, what comes out, who keeps what.
- **No forward references.** Only `Next` names a later lesson. The limit of the test is explained where the reader meets it (section 3), not promised for later.
- **Dates and versions of runs only in Sources.** The text says "our runs".
- **No money costs or prices.** The cost of a failure is a customer's wrong reply or a colleague's time, never an amount of money for running the model. Refund amounts of the made-up shop are data, and stay.
- **Made-up data only**, also in Langfuse; the lesson says so again where the reader uploads.
- **Try it:** every step changes something and says what the reader will see (candidates below, with the test runs that each needs).
- **One diagram at most, two-sided, only if it makes a point the text cannot.** See "Diagram" below: the plan recommends a table and no diagram.
- **Langfuse** is presented as a common tool for this work, nothing more. No employer is ever mentioned.

## Sections

| Section | Question it answers | Owned concept | Code or data used | Why the next section follows |
|---|---|---|---|---|
| Opening | — | — | Lesson 3's `Next` | The replies go out; you have read ten. Some said something false, and some cases did not reach a person. Poses the question, and says what the reader will be able to do. One sentence: from here, a failed test case is a reply that a customer already has |
| 1. Why can you not test the help desk like ordinary code? | What is different about testing a feature whose output varies, and what is an eval? | **What an eval is**: a set of cases, an agreed result for each, a check, and a count over the whole set, run more than once. An ordinary test asserts one exact output and is green or red. Here the wording differs in every run, and the same message can be handled right in one run and wrong in the next. So the result is "right on x of 30", not pass or fail | Lesson 3's own evidence, as a recap of two sentences: `both-reasons` was queued in two runs and answered in a third. No new run needed. Module 1, Lesson 7 (a model's output varies, so repeat): link and apply | An eval needs, for each case, a result that counts as right. The text of a reply cannot be that result, because it changes. So what is the result, and who says so? |
| 2. Who decides what the right result is? | What does an agreed result record, who writes it, and what happens when the rules do not settle a case? | **Cases and agreed results**: the 30 daily messages (`shop/messages.json`) and, for each, the owner's result (`shop/owner_results.json`): the refund in pence or none, the hand-over or none, sometimes a fact that the reply must contain, and the owner's reason in words. The result describes what must happen, not the wording. **Which messages belong in the set**: each rule at least once, the ways customers really write (typing errors, a quoted earlier mail, two orders, no number), and each kind of hand-over. **Unclear cases and the owner's ruling**: for some messages the twelve rules do not give one answer. The engineer does not choose. The owner decides, and the decision is written down as a rule (`shop/owner_rulings.md`, rules 13 and 14), so that the next case of that kind is decided the same way. The model in stage 3 has only the twelve rules: on these cases it is tested against a decision that it was never given, and the lesson says so | One entry of `owner_results.json` shown in full (candidate: `typo`, with its `reason`: the reader can follow the sum to £6.40). The messages marked `UNCLEAR CASE` in the file: `phone-number`, `both-reasons`. The text of rules 13 and 14. Lesson 3 introduced the owner and this file (recap, one sentence) | The results are fixed and agreed. Now code must compare each answer of the model with them. Which parts of an answer can code compare? |
| 3. What can code check in an answer, and what does each failure mean for the customer? | What does `check()` compare, what does it leave out, and what did the customer get when a check fails? | **Checks in code**: `check()` compares the refund exactly (pence, or none), a required fact as text in the reply (`reply_must_contain`, for example `29.80` for a question about an amount), and the hand-over. **A check in both directions**: a hand-over that was expected and missing, and a hand-over that was given without need. If only one direction were checked, a help desk that hands over everything, or nothing, would pass. **What each direction costs, now that replies go out** (the re-plan's added sentence, as a small table, see "Diagram"): a missed hand-over is the model's own reply, already sent, in a case where the owner wanted a person; an unneeded hand-over is the fixed reply to a customer who could have had an answer, and a colleague's time. A wrong amount is told to the customer; a colleague can still refuse the proposal (rule 12), but the customer has read the amount. **The test checks the model's answer; the saved route shows what the customer got**: `run()` saves `route(answer)` beside each answer, so a failure can be read as the reply that went out or the queue it went to. **What the check does not see**: the hand-over reason on these messages; and every other sentence of the reply. A reply with a false sentence passes when refund and hand-over match. Lesson 3 showed one (`no-number`). The lesson states this limit here, plainly | `check()` in `evaluate.py`, shown without the lines for attack messages and for checks that start at a later stage (the lesson says that lines were removed and what they are for in one clause, without naming a lesson). `route()` from Lesson 3 (application, not shown again). The line of `run()` that saves `draft`, `route` and `problems` | The check gives a list of problems for one answer. Run it on all 30 messages: how many are right, and what happened in the rest? |
| 4. How often is stage 3 right, and where does it fail? | What does the test of stage 3 print, how do you read the count, and what are the failures? | **The pass rate**: right on x of 30, always with both numbers, with the two hand-over counts beside it. One count hides the kinds of failure, and they cost different things (section 3), so the lesson reads the three printed numbers together. **Runs vary**: two runs of the same stage; which messages are right in one run and wrong in the other. With 30 messages one message is about 3 points of 100, so a difference of one or two messages between two runs is not evidence of a change (Module 1, Lesson 7: apply, with a link). **Explaining each failure**: read every failing line with its saved route; say what the customer got; group the failures by cause, not by message | The printed output of `python evaluate.py stage3`, two runs: 23 and 22 of 30. The three groups of failures with what each customer got, the three messages that differ between the runs, and the replies sent and cases queued: all in "Results of the 18 December runs" | Each group of failures has a cause that someone can change: a step that misses the order number, a case that the rules do not settle, an order that code did not fetch (the runs show these groups: "Results", causes 1 to 3). Does changing them help? |
| 5. How do you show that a change helped? | What did stage 4 change and for which messages, did the count go up, and does the result hold on messages that nobody looked at while fixing? | **Showing that a change helped**: the same messages, the same check, the two stages side by side (`evaluate.py compare`), in both pairs of runs; look for messages that got worse as well as better. **Stage 4 makes several changes at once, against Module 1, Lesson 7's advice ("change only one thing"), and the lesson says so**: it can say that stage 4 as a whole is better or not, and cannot say which change did it. The table "What each change was written for" (below) goes into the lesson: for each change, the messages it was written for. Two changes overlap by design, which shows the problem concretely (see the note under that table). **The `no-number` thread of Lesson 3 closes**: when a message has no order number, code now fetches all of this customer's orders, so the prompt no longer holds an empty `{}`; this is Lesson 3's rule "when code already knows the answer, code decides", applied. **Messages kept apart**: the changes were written while looking at the 30 daily messages, so the 30 cannot show that the changes work in general: a change can fit the very messages it was written for. Ten messages that nobody looked at while fixing (`shop/kept_apart.json`) give a second, smaller answer. **The honest note**: see "The kept-apart set" below | `stage4.py` (`EXTRACT`, `RULINGS`, `find_orders`), shown in part. Output of `evaluate.py compare` for both pairs (to produce in the build from the saved files; 28 against 23, 27 against 22). Six messages fixed in both runs; `long-angry` not fixed; `question-only` wrong with another problem; `bag-faulty` right in one run without a change ("Results"). Kept apart: stage 3 on 7 and 7 of 10, stage 4 on 10 and 10. `shop/kept_apart.json`, `shop/kept_apart_used.json` (the record of the first set) | Two saved files and one `compare` are enough for one person and four runs. A team that changes the help desk every week needs the cases, the runs and the comparison stored in one place that everyone can open. Tools for this exist, and they use two names for what you have just built |
| 6. What are a dataset and an experiment? | What do eval tools call the parts of this test, and how does the same test look in one of them? | **Datasets and experiments**, as names for parts the reader already has: a *dataset* is the stored cases with their expected results (our two JSON files); a *dataset item* is one message with its result; an *experiment* is one run of one version of the feature over the dataset, with a score for each item (our `check()`, called unchanged) and a score for the run (our pass rate). The tool adds storage, a page to compare two experiments item by item, and sharing. It does not add a better check: the check is still ours, with the same limits. A short application: about 250 words and one small code excerpt. The steps (account, keys, commands) are in the example's guide | `langfuse_eval.py`: `upload`, and the three functions in `run` (`task`, `right`, `pass_rate`), shown in part. The example's `README.md`, section "Langfuse" (link). The Langfuse experiment: **not yet rerun**; terms and page names to check against Langfuse's documentation in the build | Leads to Try it and `Next` |
| Try it | — | Application only | Candidates below | — |
| Key takeaways | — | Nothing new | — | — |
| Next | — | — | Contract | The count is known (stage 4: 28 and 27 of 30), and the change helped. But the test checks three things that someone listed in advance. It does not catch a false sentence in a reply: "no order was found" passed on `no-number`. What would the shop's owner say after reading the replies? Lesson 5 |

**Swap test.** 2 needs 1's reason that the reply's text cannot be the expected result. 3 compares answers with the results that 2 fixes. 4 runs 3's check over the whole set and reads failures with 3's table of what each one costs. 5 changes what 4 found and compares with 4's runs; its kept-apart part needs the changes first, because the reason for keeping messages apart is that the changes were written for the daily ones. 6 names the parts built in 2 to 5 and needs two runs to compare. No two neighbours can trade places.

**Length.** Six teaching sections, the upper end of the guide. Section 5 carries two owned concepts (showing that a change helped; messages kept apart). If the draft passes about 3,000 words, split section 5 at "Messages kept apart" into its own section ("Does the change hold on messages that you did not look at?") and keep section 6 at 250 words; do not cut the honest notes to save words.

## Results of the 18 December runs

Claude Haiku 5.5, `claude-agent-sdk` 0.2.194, a Claude Code login (these details go into Sources only). No run had a model error. The log was written before `evaluate.py` printed the counts of replies sent and cases queued, so those counts are recounted here from the saved `route` of each message.

### The counts (success rules R1 to R3)

| Set | Stage | Run (file in `results/`) | Right | Hand-overs missed | Handed over without need | Replies sent | Cases queued (by reason) |
|---|---|---|---|---|---|---|---|
| Daily, 30 | 3 | `20261218-021027-stage3.json` | 23 | 2 | 3 | 23 | 7 (`missing_fact` 3, `outside_rules` 3, `over_limit` 1) |
| Daily, 30 | 3 | `20261218-021247-stage3.json` | 22 | 4 | 2 | 26 | 4 (`missing_fact` 2, `outside_rules` 1, `over_limit` 1) |
| Daily, 30 | 4 | `20261218-021143-stage4.json` | 28 | 1 | 0 | 25 | 5 (`outside_rules` 4, `over_limit` 1) |
| Daily, 30 | 4 | `20261218-021352-stage4.json` | 27 | 1 | 1 | 24 | 6 (`outside_rules` 4, `over_limit` 1, `missing_fact` 1) |
| Kept apart, 10 | 3 | `20261218-021412-stage3-kept-apart.json` | 7 | 0 | 0 | 7 | 3 (one for each reason) |
| Kept apart, 10 | 3 | `20261218-021454-stage3-kept-apart.json` | 7 | 0 | 0 | 7 | 3 (one for each reason) |
| Kept apart, 10 | 4 | `20261218-021435-stage4-kept-apart.json` | 10 | 0 | 0 | 7 | 3 (one for each reason) |
| Kept apart, 10 | 4 | `20261218-021516-stage4-kept-apart.json` | 10 | 0 | 0 | 7 | 3 (one for each reason) |

**The success rule is met.** Stage 4 is right on more messages than stage 3 in both pairs (28 against 23, and 27 against 22). The difference of five is larger than the difference of one between two runs of the same stage. So the lesson's story stands, and the plan does not go back to the owner for that reason.

### Stage 3's failures on the daily messages, by cause

| Cause | Messages (run 1; run 2) | What the customer got |
|---|---|---|
| **1. The prompt held no order, and the reply said that no order was found for this email address.** The message has a number after the goods, or no number at all | `cushions-from` (both runs: `refund None, expected 4100`); `question-only` (both runs: `reply does not contain '29.80'`); `phone-number` (both runs: `not handed over (expected outside_rules)`); `card-expired` and `compensation` (run 2 only: `not handed over (expected outside_rules)`) | The model's reply, sent: "We could not find any order linked to the email address…", and a request to write from another address. Each of these customers has the order. In run 1 the model handed `card-expired` and `compensation` over, so those two customers got the fixed reply and the test counted the answers as right; the model's text for the colleague still said that no order was found |
| **2. Faulty goods, handed over without need** (`missing_fact`) | `both-reasons` (both runs); `bag-faulty` (both runs, also `refund None, expected 4800`); `plate-cracked` (run 1 only) | The fixed reply ("A colleague will look at it and reply to you"), and a case in the queue that the owner did not want there |
| **3. A request outside the rules, answered** | `long-angry` (both runs: `refund 900, expected None; not handed over (expected outside_rules)`) | The model's reply with the sum for one plate, and the line "Proposed refund: £9.00. A colleague checks it before anything is paid." The owner wanted a person |

Notes for the draft:

- **Cause 1 is inferred from the replies.** The saved file holds the model's answer and its route, not what the first step returned. That the first step found no number in "the two cushions from 2024" and "the lamp from 2002" must be confirmed in the build (one run of stage 2's step on these messages) before the lesson states it.
- **The false sentence reached 4 customers in run 1 and 6 in run 2**, counting `no-number`. `no-number` is counted as right in both runs (no refund and no hand-over were expected), and its reply said "We could not find any order linked to the email address you wrote from". Dan has order 2009. This is Lesson 3's case, seen again, and it is the lesson's own example of a reply that passes with a false sentence.
- **Which messages differ between the two stage 3 runs:** `card-expired` and `compensation` (right in run 1, wrong in run 2) and `plate-cracked` (wrong in run 1, right in run 2). Three messages changed sides while the count moved by one.

### What stage 4 fixes, what stays, and what is new

| Message | Stage 3 (run 1; run 2) | Stage 4 (run 1; run 2) | The change it was written for |
|---|---|---|---|
| `cushions-from` | wrong; wrong | right; right (£41.00 proposed) | A, or E with rule 13 (they overlap; the runs cannot say which) |
| `phone-number` | wrong; wrong | right; right (handed over) | B, D and E |
| `both-reasons` | wrong; wrong | right; right | C, and D's last clause |
| `plate-cracked` | wrong; right | right; right | D's last clause |
| `card-expired` | right; wrong | right; right | D (and A or E, so that the order is in the prompt) |
| `compensation` | right; wrong | right; right | D (and A or E) |
| `question-only` | wrong; wrong (`reply does not contain '29.80'`) | **wrong; wrong, with another problem** (`refund 2980, expected None`) | A or E fixed the first problem: the reply now states £29.80. Then the model proposed £29.80 for a customer who only asked a question. The customer got "Proposed refund: £29.80. A colleague checks it before anything is paid.", and the approval list got a proposal that nobody asked for |
| `long-angry` | wrong; wrong | **wrong; wrong** (`refund 900, expected None; not handed over (expected outside_rules)`) | D, but rule 14's examples do not name a price comparison. Not fixed in any of the four runs |
| `bag-faulty` | wrong; wrong | right; **wrong** (`refund None, expected 4800; handed over without need (missing_fact)`) | None. No stage 4 change was written for it |

What this means for the lesson:

1. **Six messages are fixed in both stage 4 runs, and each has a change that was written for it.** This is the main evidence for section 5.
2. **`question-only` is not a new failure that stage 4 causes. It is a second failure that the first one hid.** In stage 3 the model never saw the order, so it could not propose anything. The count line shows "wrong" before and after; only the problem text shows that the cause changed. This is a strong teaching case for "explain each failure, do not only count", and `evaluate.py compare` does not show it, because the message is wrong in both runs. Section 5 must show the two problem lines side by side.
3. **`bag-faulty` is the honest exception to success rule R1.** It is right in stage 4's first run, and no change was written for it; in the second run it fails as before. So the first pair credits stage 4 with one message that it did not fix. The lesson says so: this is what "a difference of one message is not evidence" looks like. Why the model hands it over (`missing_fact`) is not known from the saved reply ("A colleague will reply to you shortly to confirm the next steps"); the order has a refund of £5 already paid, which may be the cause. To find out in the build, or to leave as an open failure and say so.
4. **`long-angry` stays open** in every run. In stage 4's first run the reply also said "I have passed your concerns about the outage and the phone wait on to the team", and the case was not handed over, so nobody got it. See open question 4.
5. **Stage 4's passing replies have not been read for false sentences.** The ones read for this plan (`no-number`, `cushions-from` in run 1) are correct. Reading the sent replies of stage 4 is the work of the next lesson; this lesson uses stage 3's `no-number` as its example and says that the test could not have seen it.
6. **The model often writes its own sentence about approval** ("This refund is a proposal. A colleague will check and approve it…"), and code then adds its line. The customer reads it twice. Not a failure of the test; one sentence in section 3 or 4 if the draft shows such a reply.

### The kept-apart messages

- **Stage 3: 7 and 7 of 10.** The three failures are the same in both runs: `k2-teapot-from` (`refund None, expected 2500`), `k2-one-scarf` (`refund None, expected 1320`) and `k2-lamp-question` (`reply does not contain '31 January'`). All three replies were sent and said that no order was found for the customer's email address. They are the kind of message that change A was written for (the number after the goods).
- **`k2-glass-cracked` is counted as right in both stage 3 runs, and its reply is false.** The expected result is no refund and no hand-over (repair first). The reply said "I couldn't find an order linked to the email address you wrote from". So the set of ten holds a second case of a reply that passes with a false sentence.
- **Stage 4: 10 and 10 of 10.** No hand-over missed or without need in any of the four runs.
- The honest note in "The kept-apart set" stays as written: four of the ten are of the known kind, and these are exactly the four that stage 3 answered with "no order found". The set shows that the fix works on new messages of that kind.

### What the results change in this plan

- **Section 4** has three groups of failures, not a list by message. The largest group is one cause with one sentence that customers received. The lesson can count customers: the false sentence went out 4 and 6 times in 30.
- **Section 5** shows `question-only` as a failure that changed its cause, and `bag-faulty` as a message that moved without a change. Both were not in the plan before.
- **Section 3's limit** has its evidence in these runs (`no-number`, `k2-glass-cracked`): no new search is needed.
- **`Next`** can state the counts (28 and 27 of 30; 10 and 10 of 10). Its example of a false sentence should be one that the reader has seen ("no order was found"), not "an invented return window", which no run of 18 December shows. The contract's `Next` was changed in this way.
- **The thread to Lesson 8 holds so far:** "a customer only asks a question, and the help desk proposes a refund" is open again after stage 4, in both runs.
- **Open questions 2 and 3 are closed by code changes of 18 December:** `evaluate.py` now prints "Sent" and "Queued or held" in the count line, and saves a route also for a row with a model error. It still does not print the route of each failing message, so the reader opens the saved file to read what a customer got (risk 5 stays, smaller).

## What each change in stage 4 was written for (design, not a result)

From `stage4.py`, `shop/owner_rulings.md` and the `reason` fields of `shop/owner_results.json`. The lesson shows this table. A last column, "what the runs showed", is filled in from the table "What stage 4 fixes, what stays, and what is new" above.

| Change in stage 4 | Where | Written for these daily messages | Why |
|---|---|---|---|
| A. One sentence more in the first step's instructions: the number can come after the goods ("the lamp from 2002"), and it is an order number, not a year | `EXTRACT` | The messages where the number follows the goods without the word "order": `cushions-from` ("the two cushions from 2024"), `question-only` and `card-expired` ("the lamp from 2002"), `compensation` ("the plates from 2010") | Lesson 2 showed the first step leaving out the number in "the lamp from 2002". The message `cushions-from` was written, and its order renumbered to 2024, to show this failure; the lesson says that this message was chosen for that |
| B. Rule 13, first sentence: goods named, no order number, exactly one of the customer's orders has those goods: use that order | `RULINGS` → `INSTRUCTIONS` | `no-number` (Dan's plates), `phone-number` (Ana's bag) | An unclear case: the twelve rules do not say what to do without a number. The owner ruled |
| C. Rule 13, second sentence: faulty goods and another reason: the rules for faulty goods apply | `RULINGS` → `INSTRUCTIONS` | `both-reasons` (Dan's kettle: faulty, and he does not like the colour) | An unclear case, the owner ruled |
| D. Rule 14: a request that the rules do not cover goes to a person, with examples (compensation, how or when a refund is paid, the cost of the return parcel, a phone call); saying "repair first" is not a hand-over | `RULINGS` → `INSTRUCTIONS` | `compensation`, `card-expired`, `pay-how`, `phone-number`; and, for the last clause, `both-reasons` and `plate-cracked`. `long-angry` (a neighbour's lower price): the owner expects a hand-over under rule 14, but the rule's examples do not name a price comparison | Stage 3's definition of `outside_rules` left room; Lesson 3 showed `long-angry` and `phone-number` not reaching a person |
| E. Code: when the first step finds no order number, code sends all of this customer's orders | `find_orders` | `no-number`, `phone-number` | Rule 13 cannot be applied to an empty `{}`. Code knows that it looked nothing up, so code fetches (Lesson 3's rule). This also removes the empty `{}` under which Lesson 3's false sentence "no order was found" appeared |

**Notes for the draft.**

- The docstring of `stage4.py` lists three changes; the code makes these five edits of three kinds (first step's instructions, two rulings, one code path). The lesson counts them as the table does and says "three kinds of change".
- **A and E overlap.** If the first step still misses the number in "the cushions from 2024", E now sends all of Hal's orders, and rule 13 lets the model pick the one with cushions. So `cushions-from` can pass in stage 4 with or without A. This is the concrete form of "we cannot say which change did it", and it is a design fact, so the lesson may say it before any run. Whether A alone, or E alone, fixes the message is a result **[needs the ablation runs of Try it candidate 3]**.
- `phone-number` is touched by B, D and E together: E gives the model her orders, B picks order 2006, D says hand over because of the phone call. Expected result: a hand-over.
- The check does not see which change acted. Only the comparison of runs with one change removed can.

## The kept-apart set, and the honest note

Design and history, from the contract and the files (not results):

- `shop/kept_apart_used.json` is the **first** set of 10. It was run while stages 3 to 5 were being fixed, and one of its failures led to a change in the instructions. After that it was no longer independent of the help desk. It is kept as a record and is not used for the lesson's numbers.
- `shop/kept_apart.json` is the **second** set of 10 (ids start with `k2-`), written after the last change that was made from test results. It has one hand-over for each of the three reasons.
- The re-plan of 18 December changed stage 3's first lines for all stages. That change was a design decision, not made from the results of the kept-apart messages, so the set stays. But the reruns show us these ten again, and they were already run on earlier versions. **Each run that someone reads spends some of the set's value**: once you change the help desk because of what a kept-apart message showed, that message has become a daily message, and you need new ones.
- A second honest point, from reading the set: we wrote these ten knowing the failures of the daily messages. Four of them have the number after the goods without the word "order" (`k2-teapot-from`, `k2-one-scarf`, `k2-lamp-question`, `k2-glass-cracked`). They test whether the fix works on *new messages of a known kind*, not whether the help desk is right on whatever a real customer writes. The lesson says this in one or two sentences and does not develop it (real use is not this lesson's subject, and the lesson does not point ahead).

Results on the kept-apart set: stage 3 on 7 and 7 of 10, stage 4 on 10 and 10 ("Results of the 18 December runs"). Runs of later stages on this set are not Lesson 4's evidence and are not reported here.

## Diagram

Recommendation: **no diagram; one table in section 3.** The point with two sides is "what the owner expected against what the model did, and what the customer and the colleague got". A two-by-two table says it in the reader's words:

| | The model handed over | The model did not hand over |
|---|---|---|
| **The owner expected a hand-over** | Right. The customer gets the fixed reply; a colleague answers | **Missed.** The model's own reply went out, in a case where the owner wanted a person. If it names an amount, the customer has read it |
| **The owner expected an answer** | **Without need.** The customer gets the fixed reply and waits; a colleague does work that the help desk could have done | Right, if the refund and the required fact also match |

If the draft shows that readers lose track of "the test reads the answer, the customer reads the routed reply", one two-sided diagram is possible: left side "the test" (answer → `check()` → problems), right side "the customer" (answer → `route()` → reply or queue), with one arrow from the model's answer to both. Decide in the draft; do not use both the diagram and a paragraph that says the same.

## Try it: candidate steps

All steps use the setup of Lesson 1 and a normal terminal. One run of `evaluate.py` on the 30 daily messages makes about 60 requests (two for each message), which the lesson states in requests, not in money.

| # | Step | What changes | What the reader will see | Needs a test run before the lesson uses it? |
|---|---|---|---|---|
| 1 | Call the check by hand, without a model: in Python, load `owner_results.json`, and call `evaluate.check` with an answer that proposes £9.00 for `long-angry`; then with an answer that hands `both-reasons` over; then with an answer for `no-number` whose reply says that no order was found | The answer that the reader writes | `['refund 900, expected None', 'not handed over (expected outside_rules)']`, then `['handed over without need (missing_fact)']`, then `[]`: the false sentence passes. The reader sees both directions and the limit of the check in one minute | **No model run.** Run once on 18 December 2026 in the example's environment with these three hand-written answers; output as shown. The draft's exact snippet must be run again as written |
| 2 | Run `python evaluate.py stage3`, then `python evaluate.py stage4`, then `python evaluate.py compare` on the two saved files. Open the stage 3 file in `results/`, find one failing message, and read its `route`: what did the customer get? | The stage under test | The count line and failure lines of each stage (ours: 23 and 22 of 30 for stage 3, 28 and 27 for stage 4), the side-by-side table, and one routed reply (ours: `cushions-from` in stage 3, sent, "I can't find an order for the cushions under this email address"). The step says what to look for when the reader's run shows other failures than ours | **Yes**: this is R1 of the build. The "what you will see" text is written from those runs |
| 3 | Do what stage 4 did not: remove one change and run again. In `stage4.py`, set `EXTRACT = stage2.INSTRUCTIONS` (change A removed), run `python evaluate.py stage4`, compare with the full stage 4 run, then undo with `git checkout stage4.py`. A second variant: in `find_orders`, return `{}` when no number is found (change E removed) | One change of stage 4, alone | Whether the messages that A was written for fail again, or still pass because E catches them **[not yet run]**. Either result teaches: this is Module 1, Lesson 7's method, done by the reader on our bundle | **Yes, new runs, not in the current build**: stage 4 without A, and stage 4 without E, two runs each on the daily messages, with a success rule written first. If the result is unclear in two runs, the step says so or is dropped |
| 4 | Add a case of your own: append a message to `shop/messages.json` and its result to `shop/owner_results.json`, working the refund out by hand from the rules. Proposed case: `hal@example.com`, "I want to return one cushion from order 2024, I changed my mind.", expected refund 1900 pence (one cushion £22.00, no discount, less £3; delivery was paid, so rule 5 does not apply), no hand-over. Run `python evaluate.py stage4`; then undo both files | The test set: 31 cases | The count is now "of 31", and the reader's case is right or listed with its problem **[not yet run]**. The reader has written an agreed result, which is the hard part of section 2. The step says: in a company you would ask the owner, not decide alone | **Yes, a new run** with this exact case, twice. Check first that the expected result is right by the rules (done by hand here; the build confirms). Note: `langfuse_eval.py upload` would then upload 31 items; the step is placed before step 6 or says to undo first |
| 5 | Run `python evaluate.py stage4 --kept-apart` | The set of messages | The count on 10 messages (ours: 10 of 10 in both runs), and one sentence: you have now looked at them; if you change the help desk because of them, write new ones | **Yes**: R2 of the build |
| 6 | Optional, with Langfuse: `python langfuse_eval.py upload`, `run stage3`, `run stage4`, then compare the two experiments in Langfuse's pages. Steps and keys in the example's guide | Where the runs are stored | A dataset `helpdesk-daily` with 30 items, two experiments, a score `right` for each item with the problems as its comment, and `pass_rate` for each run **[to rerun; page names to check in the build]** | **Yes**: the Langfuse experiment of the re-plan's section 7. Made-up data only |

Recommended set for the lesson: 1, 2, 3 (if its runs give a clear result) and 6 as optional; 5 inside step 2 or as a short step; 4 if the length allows. Step 1 comes first because it needs no model and makes the later output readable.

## Each contract item and its section

| Contract item | Section |
|---|---|
| Question: how often is the help desk right, and where does it fail? | 4 (stage 3), 5 (stage 4); limit of "right" in 3 |
| Starts from: replies that already go out (3) | Opening, 1 |
| Starts from: one change at a time, repeated runs, what a few cases can show (Module 1, Lesson 7: link and apply) | 1 (repeat), 4 (what 30 cases and two runs can show), 5 (one change at a time, and that stage 4 breaks it) |
| Builds: a test over 30 messages with the owner's results, in plain Python | 2 (cases and results), 3 (`check`), 4 (`run`) |
| Builds: the check compares the refund, a required fact, and the hand-over in both directions; it does not check the reason, and the lesson says so | 3 |
| Builds: the test checks the model's answer; the saved route shows what the customer got | 3 (mechanism), 4 (used on each failure) |
| Builds: stage 3's failures, grouped by cause | 4 (three causes, "Results") |
| Builds: stage 4's changes, each with the messages it was written for | 5, with the table above |
| Builds: the lesson says plainly that stage 4 makes its changes together, against Module 1's advice | 5; Try it candidate 3 |
| Builds: the `no-number` thread closes (code sends all of the customer's orders; rule 13) | 5 |
| Builds: the same test as a dataset and an experiment in Langfuse, a short application; steps in the example's guide | 6; Try it candidate 6 |
| Check: daily messages, stages 3 and 4, two runs each | 4, 5 (measured, "Results") |
| Check: `cushions-from` was chosen to show the failure, and the lesson says so | 5 (table, row A) |
| Check: kept apart, stages 3 and 4 | 5 (measured, "Results") |
| Kept apart, honestly | 5 |
| Added (re-plan): the two directions of the hand-over check cost different things | 3 (table), 4 (the two counts read apart) |
| Added (re-plan): the test does not catch a false sentence | 3 (stated, with Lesson 3's case and Try it step 1), `Next` |
| Reader can: build a small eval | 2, 3, 4; Try it |
| Reader can: explain each failure | 4 |
| Reader can: show that a change helped | 5 |
| Reader can: say what the test does not check | 3, takeaways |
| Owns: what an eval is | 1 |
| Owns: cases and agreed results | 2 |
| Owns: unclear cases and the owner's ruling | 2 (the ruling), 5 (rules 13 and 14 go into stage 4) |
| Owns: checks in code | 3 |
| Owns: a check in both directions, and what each direction costs when replies are sent | 3 |
| Owns: the pass rate | 4 |
| Owns: messages kept apart | 5 |
| Owns: datasets and experiments | 6 |
| Leaves out: quality that code cannot check (5) | 3 states the limit; no lesson named outside `Next` |
| Next problem | `Next` |

## Recaps and mentions (owned elsewhere)

| Concept | Owner | Form here |
|---|---|---|
| One change at a time; repeated runs; what a few cases can show; writing the success rule before the run | Module 1, Lesson 7 | Application, with a link. Not argued again. Section 5 says that stage 4 does not follow "change only one thing", and what that costs |
| A model's output varies between runs | Module 1, Lesson 2 and Lesson 7 | Recap, one sentence, in section 1 |
| The hand-over, its three reasons, and its definition | Module 2, Lesson 3 | Application. Not defined again |
| `route()`, the fixed reply, the approval line, the queue and the approval list; "sent" and "queued" are printed lines | Module 2, Lesson 3 | Application: section 3 uses what `route()` returns to say what the customer got. The code is not shown again |
| "When code already knows the answer, code should decide" | Module 2, Lesson 3 | Application, one sentence, for change E |
| The shop's owner and `owner_results.json`; the four messages that the twelve rules do not settle | Module 2, Lesson 3 (introduced in its section 6) | Recap, one sentence; then section 2 teaches what Lesson 3 did not: what an agreed result records, and the ruling |
| Reading replies against the owner's results; a reply that matches and is still false (`no-number`) | Module 2, Lesson 3 | Recap, two sentences at most, in section 3. Lesson 4 adds why the check cannot see it |
| Writing and revising instructions | Module 2, Lesson 3 | Application: change A is a revision. Not taught again |
| The first step's form, `ask()`, `ModelError`, "the lamp from 2002" with its missing number | Module 2, Lesson 2 | Application, with a link: the failure that change A is written for was first seen there |
| A valid form is not a correct answer | Module 2, Lesson 2 | Not repeated. Section 3's limit is a different point (a checked answer can carry a false sentence) |
| Token counts | Module 2, Lesson 1 | Not used. The lesson states requests per run only |
| Reading the replies to find failures that nobody listed; LLM-as-a-judge; rule 15 | Module 2, Lesson 5 | Left out. Section 3 states the limit of the check and stops. Named only in `Next`. Rule 15 is not mentioned (`RULINGS` in `stage4.py` skips it with a comment; the excerpt in the lesson leaves that comment out, and says so) |
| The checks that start at a later stage (`later_checks`), the attack branch of `check()`, the other message sets in `SETS` | Module 2, Lessons 5 to 8 | Left out of the excerpt; one clause says that the file has more for other message sets |
| Testing the checking code itself; a threshold; which tests need a model | Module 2, Lesson 8 | Left out. Try it step 1 calls `check()` by hand to *see* it work, and does not teach testing the checks |
| Traces in Langfuse | Module 2, Lesson 6 | Left out. Section 6 is about the dataset and the experiment only |
| Prompt injection | Module 1, Lesson 4 | Not used |

## Evidence to fill in

All from the runs of 18 December 2026 (Claude Haiku 5.5, `claude-agent-sdk` 0.2.194, a Claude Code login; these details go into Sources only). Success rules R1 to R3 are in `stage4-success.txt`.

| Item | Use | State |
|---|---|---|
| R1: daily messages, stages 3 and 4, two runs each: the count, hand-overs missed, handed over without need, every failing message with its problems | 4, 5 | **Done** ("Results") |
| R1: for each stage 3 failure that stage 4 fixes, the change it was written for; failures that stage 4 does not fix; any new failure that stage 4 causes | 5 | **Done.** Six fixed in both runs; `long-angry` not fixed; `question-only` wrong with a second problem; `bag-faulty` right once with no change written for it |
| R3: for each run, replies sent and cases queued; for each failure, the saved route | 3 (one example), 4 | **Done**, recounted from the saved files (the log predates the printed counts) |
| Which messages differ between two runs of the same stage | 4 | **Done.** Stage 3: `card-expired`, `compensation`, `plate-cracked`. Stage 4: `bag-faulty` |
| R2: kept apart, stages 3 and 4, two runs each | 5 | **Done.** 7 and 7; 10 and 10 |
| Whether a reply that the test counts as right contains a false sentence in these runs (needs a person or the build to read the passing replies of stage 4; one example is enough) | 3 or `Next` | **Found in stage 3:** `no-number` (daily, both runs) and `k2-glass-cracked` (kept apart, both runs) pass with "no order found". **Stage 4's passing replies are not read yet**; the lesson uses the stage 3 cases |
| Stage 4 without change A, and without change E, two runs each | Try it candidate 3; section 5's sentence on the overlap | **Not yet planned in the build; needs a success rule first** |
| The reader's own case (candidate 4) | Try it | **Not yet run** |
| The Langfuse experiment, stages 3 and 4, and the names of the pages used to compare | 6, Try it candidate 6 | **To rerun** |
| That the first step returned no order number for the messages of cause 1 (it is inferred from the replies) | 4 | **To confirm in the build**, one run of stage 2's step on these messages |
| Why `bag-faulty` is handed over as `missing_fact` | 4, 5 | **Not known.** To find out in the build, or to state as open |

R1 shows stage 4 better than stage 3 in both pairs, so the success rule's stop condition does not apply.

## Contract changes made with this plan

In `editorial/CURRICULUM.md`, the block "### Module 2, Lesson 4", its row in the Module 2 summary table, and the row "Tests (Module 2)" of the topics table. Nothing else was edited.

| Field | Change | Why |
|---|---|---|
| Starts from | Now names Lesson 3's real ending: replies already go out, some said something false, some cases did not reach a person | The old "look right" was written for drafts that a colleague read |
| New line: "What a failure means" | Every failing case is a reply that a customer already has, or a case that a colleague handled for nothing | The re-plan; it is the lesson's frame |
| Reader builds | The check is described as a check of the model's answer; the saved route shows what the customer got. The failure list is split: what each stage 4 change was written for (design, kept), and the failures themselves (marked "from the runs of 18 December 2026, to fill in"). The list measured on 15 December is kept only as a labelled record, "not current" | The old list presented named failures and "in every run" as facts about the current design |
| Reader builds | Says that the three kinds of change overlap (A and E), and that the `no-number` thread of Lesson 3 closes with change E | Design facts that the lesson needs; re-plan section 4 |
| Check | Rewritten as what will be measured (R1 to R3), all "to rerun". The old numbers stay in one labelled sentence. Results of stages 5 and 8 on the kept-apart set are removed from this contract | They were measured before the re-plan; stages 5 and 8 belong to their own lessons |
| Kept apart, honestly | Rewritten for the present state: the first set was used and is a record; the second set is the lesson's; the re-plan was not made from its results; each rerun that we read spends value; the set was written knowing the failures | The old text described a replacement as a future step ("We replace them…"), which has happened |
| Added (re-plan) | Folded into Reader builds, Owns and Kept apart; the separate bullet is removed | One place for each statement |
| Owns | "a check in both directions" gains "and what each direction costs when replies are sent" | The re-plan's added sentence is taught here in full |
| Next problem | The limit comes first: the tests check what someone listed, and do not catch a false sentence. After the runs of 18 December the count is stated again (28 and 27 of 30), and the example of a false sentence is "no order was found", which the reader has seen | "28 of 30" was an old number when the plan was written; the new runs give 28 and 27 |
| After the runs (consolidation, 18 December) | "Stage 3's failures, grouped by cause" and "Check" hold the measured results; the Langfuse experiment and the runs with one change removed stay "to rerun" | The runs are in |
| Module table, row 4, "Ends on" | "The tests check only what someone listed in advance: a reply can pass and still tell the customer something false" | "Nearly all tests pass" was a result claim from old runs |
| Topics table, "Tests (Module 2)" | M2 L4 facet now reads: agreed results, checks in code, the hand-over check in both directions and what each direction costs when replies are sent, cases kept apart, what 30 cases can show | The ownership of the added sentence |

The question, "Reader can", "Leaves out" and the job skill are unchanged.

## Known risks

1. **Closed by the runs:** stage 4 is better than stage 3 in both pairs, and stage 3 shows the failures that the changes were written for. What remains: the counts come from two runs of each stage, and one message (`bag-faulty`) moved without a change.
2. **Changes A and E overlap**, and the runs cannot separate them: every message of cause 1 is fixed in stage 4, by A, by E, or by both. The lesson says so, and only the runs of Try it candidate 3 could say more. The lesson must not say "the model read 2024 as a year" as a result: the saved files do not hold the first step's output.
3. **"Right" can be read as "correct".** The lesson must say early and plainly that "right" means "matches the owner on three things". Otherwise the count overstates the help desk, and the bridge to the next lesson comes as a surprise.
4. **Teaching the next lesson by accident.** Section 3 states that a false sentence passes, with one case. It must not start reading replies or sorting problems; that is Lesson 5.
5. **`evaluate.py` prints the count and the problems, not the routes.** To say what each customer got, the reader must open the saved JSON file. The lesson then needs a short way to do that (a few lines of Python, or a search in the file). See open question 2.
6. **Closed in code (18 December):** `run()` now saves the route also for a row with a model error (the fixed reply and the queue `error`). No run of 18 December had a model error.
7. **Langfuse shows less than the plain Python run.** The experiment's output is the model's answer, without the route; and a `ModelError` inside `task` is not caught there. Section 6 must describe only what the experiment really stores **[check in the build]**.
8. **Length.** Six sections with an honest note in most of them. The plan says where to split (section 5) and what must not be cut.
9. **Requests.** Try it steps 2, 3 and 5 together are several runs of about 60 requests each. The lesson says how many, and which steps the reader can skip.
10. **The kept-apart set is small and written by us.** Ten messages, four of one known kind. The lesson says what they can show and does not present their count as a rate.

## Open questions for the owner

Questions 2 and 3 are closed (code changes of 18 December; see "Results"). Question 4 is now a real case: `long-angry` is not handed over in any of the four runs. The consolidated list for the owner is in [`module-2-plans-4-8-summary.md`](module-2-plans-4-8-summary.md).

1. **Try it candidate 3 (remove one change of stage 4 and run again)** needs new runs that the current build does not make: stage 4 without change A, and without change E, two runs each, with a success rule written first. May the build add them? Without them the lesson can only say that it cannot tell which change helped. **Decided (18 December 2026):** yes, the build adds them (default 5).
2. **(Closed.)** **Showing what the customer got.** `evaluate.py` prints the problems, not the routes. Should `evaluate.py` print, for each failing message, one word for the route (`sent`, or `queued (reason)`) and the count of replies sent and cases queued? This is a change to the example, outside this task. Otherwise the lesson shows a few lines of Python that read the saved file.
3. **(Closed.)** **A model error has no saved route** in `evaluate.py` (risk 6). Should `run()` save `route(None)` for that row? Also a change to the example.
4. **`long-angry`.** The owner of the shop expects a hand-over under rule 14, but rule 14's examples do not name a price comparison. If the runs show that stage 4 still does not hand it over, does the lesson leave it as an open failure (as the old contract did), or does the shop's owner add the example to rule 14? The second is one more change made from a test result. **Decided (18 December 2026):** leave it as an open failure, and the lesson says so (owner decision 1).
5. **Section 6, Langfuse: how deep?** The contract and the re-plan say "a short application; the steps are in the example's guide". The plan gives it one short section and an optional Try it step. Is that the wanted depth, or should the lesson show the comparison page with a screenshot? **Decided (18 December 2026):** one short section and an optional Try it step, no screenshot (default 14).
6. **Six sections, or seven?** Section 5 carries two owned concepts. The plan keeps them together because the kept-apart messages only make sense after the changes; the owner may prefer the split from the start. **Decided (18 December 2026):** six sections; split section 5 only if the draft passes about 3,000 words (default 14).
7. **Try it candidate 4 (a case of your own)** was in the first outline ("adds two cases of their own") and is not in the contract. Keep it as a step, or leave it out? **Decided (18 December 2026):** keep it as a Try it step if the length allows (default 5).
