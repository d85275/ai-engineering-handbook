# Module 2, Lesson 6 — Reading the replies, and LLM-as-a-judge: section plan

Written on 18 December 2026, before the build and the draft (RUNBOOK section 5, step 3). It follows the re-plan [module-2-replan-automation.md](module-2-replan-automation.md) (version 2) and the contract "Module 2, Lesson 6" in [CURRICULUM.md](../CURRICULUM.md). The example is `examples/helpdesk/stage6.py` and `judge.py`, with `stage3.py` (`route()`), `stage5.py`, `evaluate.py` and `shop/owner_notes.json`.

**State of the evidence.** Every number and every named failure in the contract was measured before the re-plan. None is used here as a result. Where the plan needs one, it says **to fill in from the reruns**. What the code does, and what each change was written for, is design and is described as it is in the repository today.

**Words.** The published Lesson 3 calls the model's output the **answer** (reply text, proposed refund, `hand_over`) and the text that the customer gets the **reply**. It uses "draft" only for the model's text that a colleague sees with a queued case. Lesson 6 uses the same words. The contract, `judge.py`, `stage6.py`'s docstring and `owner_notes.json` still say "draft" for a reply that was sent (see "Conflicts").


## Renumbering notes (18 December 2026, after the split of Lesson 4)

These notes are newer than everything below, the consolidation notes included. Where they differ, these notes are right.

- **The split.** The owner split the unpublished Lesson 4 in two. Lesson 4, "Testing a feature that varies", builds the eval (`evaluate.py`) and measures stage 3. The new Lesson 5, "Showing that a change helped", builds stage 5 and owns the comparison of two stages, the runs with one change removed, the messages kept apart, and datasets and experiments in Langfuse. Module 2 has nine lessons. This lesson was Lesson 5 and is Lesson 6, with the same content.
- **Stage files follow lesson numbers.** `stage4.py` became `stage5.py`, `stage5.py` became `stage6.py` (the judge), `stage6.py` became `stage7.py` (the agent with tools), `stage6_all.py` became `stage7_all.py`, `stage7.py` became `stage8.py`, `stage8.py` became `stage9.py`. There is no `stage4.py`. `shop/lesson6_*` became `shop/lesson7_*`, the set flag `--lesson6` became `--lesson7`, and `later_checks` now start `from_stage` 6.
- **Eval functions are named `eval_*`** (RUNBOOK section 7): `eval_answer`, `eval_run`, `eval_route`, `eval_compare`, `eval_first_step` and `eval_record_first_step` in `evaluate.py`; `eval_experiment`, `eval_task`, `eval_right` and `eval_pass_rate` in `langfuse_eval.py` (the Langfuse score names stay `right` and `pass_rate`).
- **This plan was renumbered throughout.** Every lesson number, stage name, file name, set flag and eval function name below is the new one, also inside the quoted old and new contract text, so those quotes are no longer the exact old text. Not changed: the names of saved runs and trial files from before the renumbering (a file `…-stage4.json` is a run of what is now stage 5), the words "Lessons 4 to 8" for the plans that were read together under the old numbers, the file name `module-2-plans-4-8-summary.md`, and `module-2-outline.md`, which keeps its own numbering.
- **"Main test set"** is the plan's name for the 30 messages in `shop/messages.json`; the code calls the set `daily`.
- **The evidence (stage 3: v3, 18 December 2026; stage 5: v4, 19 December 2026, measured again after the rulings moved to the end of the reply's instructions; it replaces every earlier number of the old Lesson 4).** Success rules written before the runs. Main test set, two runs each: stage 3 right on 20 and 22 of 30, stage 5 on 27 and 27. Kept apart: stage 3 on 7 and 8 of 10, stage 5 on 10 and 10. Stage 5 with one change removed: without the first step's new sentence 27 and 27, without the code that sends all orders 27 and 27. Langfuse `pass_rate`: stage 3 0.800, stage 5 0.900 (on 18 December, with the v3 stage 5, the first stage 5 experiment scored 0.800 against a dataset that had not been uploaded again). Saved runs: `20261218-195711-stage3.json`, `20261219-000440-stage5.json`, `20261218-195943-stage3.json`, `20261219-000537-stage5.json`. In both stage 5 runs the same three messages are wrong: `long-angry` (a proposal of £9.00, no hand-over), `question-only` (a proposal of £29.80 for a question) and `bag-faulty` (an unneeded hand-over).
- **One more build item: apply RUNBOOK section 7 naming.** In `judge.py`, `judge()` and `send_or_hold()` are product code (`stage6.route()` calls them for a real message). `judge_all()`, `agree()` and `grade_run()` run only in the measurement of the judge and are never imported by product code, so they get eval names, and the plan's `python judge.py agree` and `python judge.py run` are written again to match. The lesson says in one sentence, where it first shows one of them, that the product never calls it.

## Consolidation notes (18 December 2026, after the plans of Lessons 4 to 8 were read together)

These notes are newer than the text below. Where they differ, the notes are right. The owner's decisions are collected in [`module-2-plans-4-8-summary.md`](module-2-plans-4-8-summary.md).

**Words, settled.** Contracts, plans and lessons say **answer** for the model's output (reply text, proposed refund, `hand_over`) and **reply** for the text that the customer gets, as the published Lesson 3 does. "Draft" is used only for the model's text that a colleague sees with a queued case. The code already has `write_answer()` and `ANSWER`. Names that still say "draft" are a clean-up before the reruns, not a question for the lesson: the key `draft` in saved runs (`evaluate.py`), the key `drafts` in `shop/owner_notes.json`, the docstrings of `judge.py` and `stage6.py`, and the header of `shop/owner_rulings.md`. Conflict 3 and open question 8 are closed in this sense. (The re-plan's paragraph "Words" still says that "draft" stays the code's name; it is out of date.)

**"LLM-as-a-judge" and "judge" (owner decision, 18 December 2026).** Lesson 4 names the two kinds of grader once: a **code-based grader**, and **LLM-as-a-judge**, where the grading model is the **judge**. Lesson 6 teaches with these words. "Model grader" is not used.

**Closed by code changes made after this plan was written** (checked in the code on 18 December):

- **Conflict 1 and most of C1 and C2.** `evaluate.py` now routes each saved answer with `stage6.route()`, the judge at run time, from stage 6 on, and prints "Sent" and "Queued or held" in the count line. A held reply has a queue reason that starts with `hold:`, so the replies held by the judge can be counted from a saved run. Not done: the judge's grade is not saved as its own field, and the count "held, and the owner also wanted a person" is not printed; both can be read from the saved file. "How the code works today", item 6, is out of date.
- **Stage 8's reasons.** `stage6.route()` now uses an answer's `held_because` as the queue reason. Not this lesson's subject, but the function shown in section 5 has these two lines; the excerpt leaves them out and says so in one clause.
- Still open: C3 (the judge's clause about a colleague), C4 (tests without a model for the hold), C5 and C6.

**Contract edits.** Applied to `CURRICULUM.md`: E1, E2, E3, E4, E7, E8, E9, and E5 and E6 without the reader's own grades. Left for the owner: the words "and against their own grades" (E5) and "(the reader's own grades do that)" (E6), which depend on open question 5. **Decided (18 December 2026):** both applied, with a "Left open" item for `question-only`, the owner reading the notes before they are fixed, X = 1 and Y = 3, and the rule for notes that do not show a failure (owner decisions 2 to 6). Lesson 7's planner withdrew its own rewording of this lesson's `Next` in favour of E8.

**What the stage 5 runs change here** (Lesson 5's runs since the split; updated to the v4 runs of 19 December 2026).

- **The 20 replies (step N1)** come from Lesson 5's first stage 5 run on the main test set, `20261219-000440-stage5.json` (the v4 runs of 19 December 2026; it replaces the v3 run `20261218-195824-stage5.json`, and before it `20261218-175705-stage4.json` and `20261218-021143-stage4.json`): 24 replies sent and 6 cases queued, so the first 20 in file order exist. Replies of the replaced runs were read, in full or in part, while the results were counted (`long-angry`, `no-number`, `question-only`, `cushions-from`, `typo`, `quoted`, `other-person`, `no-order`, `not-my-order`); of the v4 run, the replies to `typo`, `long-angry`, `two-orders`, `no-number`, `question-only`, `cushions-from` and `bag-faulty` were read when Lesson 5 was updated to it. The rule is mechanical, so the choice is not affected; the session that writes the notes (N3) must still be a new one. **If stage 5 changes before Lesson 5 is published** (for example a new example in rule 14 for `long-angry`), this run is stale and N1 uses the new first run.
- **A case for open question 1 (the judge's clause): from a replaced run, to find again.** In `20261218-021143-stage4.json`, the first run of 18 December, which has since been replaced twice, the reply to `long-angry` said "I have passed your concerns about the outage and the phone wait on to the team", and the case was not handed over, so nobody got it. That sentence is not in `20261219-000440-stage5.json`, the run that this lesson reads: there the reply to `long-angry` says "I am sorry that your experience with us has been frustrating", proposes £9.00, and promises nothing about the complaints. **To find again:** before the lesson cites such a reply, find one in a current run (a sent reply that says a colleague or "the team" will deal with a point, with no hand-over), or drop the example. With the clause "or says plainly that a colleague will answer it", the judge would count that point as answered.
- **A proposal for a question is among the replies.** `question-only` is sent in both stage 5 runs with "Proposed refund: £29.80", and the customer only asked. If the owner's note marks it, section 2 must place it. Lesson 9's story fixes this failure after a week of real use. So the owner decides: fix it here (then Lesson 9 needs another failure), or list it under "left open" with the reason stated in this lesson. See the summary.
- **Lesson 5's `Next`** (Lesson 4's before the split) names "no order was found" as its false sentence. Stage 5 removes that sentence. So the reading in section 1 may find no false sentence of that kind in stage 5's replies. Risk 1 applies to false sentences too: the lesson reports what the notes show.

## Does the outline still fit the contract?

The question, the result and the two bridges stay. The re-plan changes what the last part of the lesson decides.

- **Question (unchanged):** how do you find and check the failures that your tests do not look for?
- **Reader can (one item added, see the contract edits):** read outputs and name the failures, decide where each is fixed, write a question that can be graded, measure a judge against a person, and decide from evidence whether a check may hold replies.
- **What the re-plan changes.** Before, the lesson ended on "may replies go out without a person?", and `send_or_hold` was applied to saved runs. Now replies go out from stage 3. The judge runs inside `stage6.route()` for every reply that the model wrote and that would be sent. So the last decision becomes: **may this check stop a reply that would otherwise go out?** The cost of a wrong decision also changes. A reply that the judge passes wrongly has already gone out. A reply that it holds wrongly makes one customer wait and gives a colleague one more case.
- **Bridge in:** Lesson 5's `Next` (contract): stage 5 is right on 27 and 27 of 30, but the tests check only what someone listed in advance, and they do not catch a false sentence in a reply ("no order was found" passed the test). "What would the shop owner say after reading the replies?"
- **Bridge out:** replies go out, and the judge holds those that leave a point unanswered. Some customers ask about a parcel or a repair, and the answer is in records that no step of the help desk reads (Lesson 7).

## How the code works today (design, read on 18 December 2026)

1. **Stage 6 makes three changes to stage 5.** (a) `write_answer` returns the fixed words of rule 15, marked `written_by: "code"`, when the message names orders and none of them belongs to this customer; the second model call is not made. (b) The instructions get rule 15 and one sentence, `ANSWER_ALL`: answer every question and complaint, or hand the case over. (c) `route(message, answer)` adds the judge.
2. **`stage6.route()`** first calls `stage3.route(answer)`. If the case is already queued (a hand-over, or a failed call), or code wrote the reply, it returns that route and the judge is not called. Otherwise it calls `judge(message text, the model's reply text)` and then `send_or_hold(answer, grade)`. If the decision is not `send`, the customer gets `stage3.HANDED_OVER_REPLY`, the queue reason is the judge's text (`hold: <the first point not answered>`), and the proposal is removed.
3. **The judge fails closed.** A `ModelError` in the judge's call gives the grade `None`, and `send_or_hold` holds the reply (`hold: no grade`).
4. **The judge** (`judge.py`) is the same model as the writer (`model.MODEL`), with its own instructions, one question, and the form `{answers_all: true or false, missed: text or null}`. Its instructions say: "Do not judge whether the answers are correct."
5. **`judge.py agree`** grades the 20 stored replies of `shop/owner_notes.json` and prints, for each, the owner's grade and the judge's, then three counts: same grade, gaps that the judge missed, gaps that the owner did not mark.
6. **`evaluate.py`** saved `route=stage3.route(d)` for every stage when this plan was written. **Changed on 18 December:** from stage 6 on it saves `stage6.route()`, with the judge (see the consolidation notes).

## Sections

| Section | Question it answers | Owned concept | Code or data used | Why the next section follows |
|---|---|---|---|---|
| Opening | — | — | Lesson 5's `Next` | Picks up: the tests pass on most messages, but a test finds only what someone listed. Poses the question. Says what the reader will be able to do |
| 1. What do the tests not look for, and how do you find it? | Why read replies when most tests pass, and how do you read them? | Reading outputs before writing checks. Read what the customer got, not the score. One open note for each reply, in your own words, with no list of categories made in advance. Write your notes before you read anyone else's. Who reads: the person who decides what a good reply is (the shop's owner; Lesson 3 introduced the owner) | The 20 stored replies of a stage 5 run that went to customers (`shop/owner_notes.json`, shown without the notes); `evaluate.eval_answer` from Lesson 4 as the list of what the tests look for (refund, a required fact, the hand-over); the owner's notes. One reply and its note are shown in full (to fill in from the reruns) | The reader now has twenty notes. They name different kinds of problem, and a note fixes nothing. Each problem needs a place where it can be fixed |
| 2. Where is each problem fixed: in code, in the rules, or by a second check? | For one note, which part of the help desk must change? | Sorting a problem into code, rules or judge. **Code:** the reply must be exact and code already knows the case, so code writes it (rule 15; an application of Lesson 3's rule, named with a link, not argued again). **Rules:** the owner has not decided the case yet, or the instructions do not say it: a ruling or a sentence. **A second check:** the rule exists, the model sometimes does not follow it, and no comparison in code can see it, because it is about what the text means. A fourth row, stated honestly: problems that this lesson leaves open, with their count | The table of the notes by place (to fill in from the reruns); `write_answer` and `FIXED_REPLY` in `stage6.py` (shown, with the mechanism in three points, not line by line); `RULE_15` and `ANSWER_ALL` | Two of the three places are finished here. The third needs something that reads each reply for its meaning. Before anything can grade a reply, "good" must become a question with one answer |
| 3. How do you turn "a good reply" into one question that can be graded? | What makes a question gradable by a person, and then by a model? | One clear question per grade. True or false, not a score from 1 to 5. One property per question. The question says what it does not ask ("not whether the answer is correct"). A person answers it first: the owner's grade for each of the 20 replies, with the reason when it is false | `QUESTION` in `judge.py`; the field `answers_all` (`value`, `why`) in `owner_notes.json`; one reply that fails the question (to fill in from the reruns) | The owner can answer the question for twenty replies. Nobody reads every reply that goes out. Can a model answer the same question, and give the same grades? |
| 4. Does a model give the same grades as the person? | How do you build a judge, and how do you know whether to trust its grades? | LLM-as-a-judge: its own instructions, the form of the grade, one call per reply. Agreement with a person: the same replies, graded by both; the two kinds of disagreement counted apart (a gap that the judge missed; a gap that only the judge marked). Its limits: few failing replies in twenty; the grades vary between runs; the judge is the same model as the writer; the owner's notes here are made up (see "The owner's notes") | `INSTRUCTIONS`, `GRADE`, `judge()` and `agree()` in `judge.py`; the output of `python judge.py agree`, two runs (to fill in from the reruns) | Agreement was measured on stored replies. The help desk sends its replies at once. A grade is useful only if it arrives before the reply goes out, and can stop it |
| 5. What happens when the judge may hold a reply? | Where does the judge run, what do the customer and the colleague get, and what must be true before you allow it? | A check that holds a reply before it is sent (`send_or_hold`, called by `route()`). A held reply: nothing is sent but the fixed reply, and the case goes to the queue with the judge's reason. Which replies skip the judge and why (handed over: nothing of the model's goes out; written by code: the owner chose the words). What the judge's own failure does (held: an application of failing closed, Module 1, Lesson 4). The three kinds of evidence for the decision: agreement with a person, how many replies it holds (the colleague's work), and what it misses. The rule for the decision, written before the run | `send_or_hold` in `judge.py`; `route()` and `handle()` in `stage6.py`; the row for Lesson 6 of "who decides and who acts"; the success rule (in Sources: when it was written) | The rule is written. The runs decide |
| 6. What did the judge hold, and what still goes out? | Did the evidence meet the rule, and what does the hold not protect against? | Deciding from evidence. The hold is narrow: a reply with every point answered and a wrong amount still goes out. What twenty replies and thirty messages can and cannot show. One sentence: a grade can be stored as a score next to each run in a tool such as Langfuse (no steps here). One sentence: the judge is one more model call for each sent reply | Stage 5 and stage 6 on the 30 messages of the main test set, two runs each, with the route of each message (to fill in from the reruns): replies sent, held, queued; for each held reply, whether the owner's expected result also wanted a person; for each sent reply, the problems that `evaluate.eval_answer` still reports | Leads to Try it and `Next` |
| Try it | — | Application only | See "Try it: candidate steps" | — |
| Key takeaways | — | Nothing new | — | — |
| Next | — | — | Contract | The help desk reads only orders. Some answers are in parcel and repair records. Lesson 7 |

**Swap test.** 2 sorts the notes that 1 produces. 3 starts from the one place that 2 leaves unfinished. 4 gives a model the question of 3 and compares with the grades of 3. 5 moves the judge of 4 from stored replies into the route, and writes the rule. 6 applies the rule of 5 to runs. No two neighbours can trade places.

**Length.** Six teaching sections. Section 2 shows the rule 15 code without a line-by-line walk (contract). Sections 5 and 6 may merge if the results are short; then the rule comes first and the results follow in the same section.

**The diagram (one, two-sided).** A flow of one answer through `stage6.route()`, with code on one side and the two model calls (writer, judge) on the other, and four ways out: sent with the model's text; sent with code's fixed words for rule 15 (no judge); held by the judge, then fixed reply and queue; handed over or failed, then fixed reply and queue (no judge). The point that the text cannot make as easily: the judge sees only one of the four paths. If section 5's text and the table of "who decides" already make this clear in the draft, drop the diagram.

## Each contract item and its section

| Contract item | Section |
|---|---|
| Job skill: reading outputs to find failures that no one listed | 1 |
| Job skill: LLM-as-a-judge | 3, 4 |
| Starts from: tests that mostly pass (4, 5) | Opening, 1 |
| Starts from: a rule written before the run (Module 1, Lesson 7: apply) | 5 (the rule), 6 (applied) |
| Builds: the reader reads the 20 stored stage 5 replies, writes a note on each, compares with the owner's notes | 1, Try it |
| Builds: sorts each problem by the place that can fix it | 2 |
| Builds, code: rule 15, fixed words, the model is not asked | 2 |
| Builds, rules: what the notes ask of the rules (to fill in from the reruns) | 2 |
| Builds, a judge: the one question | 3 |
| Builds: measures the judge against the notes | 4 |
| Builds: adds one sentence to the instructions (`ANSWER_ALL`) | 2 (as the "rules" fix); its effect in 6 (to fill in from the reruns) |
| Builds: `send_or_hold`; replies that code writes skip the judge | 5 |
| Check: the owner's notes written again, by Claude, as made-up data, fixed before the judge runs | 1 (one sentence on who the owner is), 4 (the limit), Sources (when, and which model) |
| Check: agreement of the judge with the notes | 4 |
| Check: rule 15's reply in every case that needs it | 2 |
| Check: stage 6 against stage 5 on the main test set; a missed hand-over that the judge held | 6 |
| Check: the stated limit (few failing replies in twenty) | 4, 6 |
| Owns: reading outputs before writing checks | 1 |
| Owns: sorting a problem into code, rules or judge | 2 |
| Owns: a reply that must be exact is written by code (application) | 2 |
| Owns: one clear question per grade | 3 |
| Owns: LLM-as-a-judge and its limits | 4 |
| Owns: agreement with a person | 4 |
| Owns: deciding from evidence whether a check may hold replies (agreement, how many it holds, what it misses) | 5 (the evidence and the rule), 6 (the decision) |
| Owns: a held reply (fixed reply, queue) | 5 |
| Owns: the hold is narrow | 3 (the question says so), 6 (what still goes out) |
| Boundary: Lesson 6 reads replies from test runs; Lesson 9 reads a sample of real use | 1, one sentence: "these replies come from our test messages"; no later lesson is named |
| Length: no Langfuse; one sentence on scores | 6 |
| Length: rule 15 code shown, not explained line by line | 2 |
| Leaves out: grading actions (7); customer data in a reply beyond rule 15 (8); reading real use (9) | Not taught; no pointer in the text |
| Next problem | `Next` |

## Recaps and mentions (owned elsewhere)

| Concept | Owner | Form here |
|---|---|---|
| The answer, the reply, `route()`, the fixed reply `HANDED_OVER_REPLY`, the queue, the approval list | Module 2, Lesson 3 | Recap, two sentences at the start of section 5; then application |
| "When code already knows the answer, code should decide" | Module 2, Lesson 3 | Application in section 2, with a link. The rule is named, not argued again |
| The hand-over and its three reasons; rule 12 | Module 2, Lesson 3 | Application |
| A hallucination; a false sentence about the shop's data | Module 2, Lesson 3 | Application: one kind of note in section 1 |
| The eval, cases and the owner's agreed results, checks in code, the check in both directions, the pass rate, the kept-apart messages, rules 13 and 14 | Module 2, Lessons 4 and 5 (the kept-apart messages, and rules 13 and 14 in the instructions: 5) | Recap, two sentences in section 1 (what the tests compare); application in section 6 |
| The two directions of the hand-over check cost different things | Module 2, Lesson 4 | Application in section 5: the same two costs for a hold (a miss has gone out; a hold without need costs a colleague's time and the customer's wait) |
| Structured output, `ask()`, `ModelError` | Module 2, Lesson 2 | Application: the judge's form is one more schema |
| Write down what success means before you see the results; repeated runs; what a few cases can show | Module 1, Lesson 7 | Application, with a link, in sections 5 and 6 |
| Instruction or enforcement | Module 1, Lesson 4 | One-sentence mention in section 2, with a link: an instruction is a request, so a rule that must hold needs code or a check |
| Failing open or closed | Module 1, Lesson 4 | Application, one sentence in section 5, with a link |
| Evaluation datasets, model judges (mentioned only) | Module 1, Lesson 7 | Nothing: this lesson is the owner of the judge for AI features |
| Scores, datasets and experiments in Langfuse | Module 2, Lesson 5 | One sentence in section 6 |
| Time and tokens per request | Module 2, Lesson 9 | One sentence in section 6: the judge is one more call. No numbers |
| Which customer data may go into a reply | Module 2, Lesson 8 | Left out. Rule 15 is taught as the owner's ruling, not as a data policy |
| Reading a sample of real use | Module 2, Lesson 9 | Left out |
| Grading actions | Module 2, Lesson 7 | Left out |

## The owner's notes: how they are made, and what the lesson says

The handbook owner decided on 18 December 2026: Claude writes the shop owner's 20 notes, as made-up data, labelled as such, fixed in a file before the judge runs. This section turns that into steps. Nothing here is run by this plan.

**Why the order of the steps matters.** The notes are the "person" that the judge is measured against. If the writer of the notes has seen the judge's grades, the judge's instructions or the old notes, the agreement proves nothing.

| Step | What is done | Fixed before the next step |
|---|---|---|
| N1 | **Choose the 20 replies by a rule written before the stage 5 run is opened.** Proposed rule: from the first stage 5 run on the main test set in Lesson 5's final list of runs, the first 20 messages in file order whose route is "sent" (`queue` is null). If fewer than 20 were sent, continue with the second run, skipping messages already taken. No reply is chosen for what it says | The list of ids |
| N2 | **Store them in a tracked file.** `results/` is not part of the repository, so the replies must be copied. For each: the id, the customer's message, the model's reply text, the reply as the customer got it (with code's approval line), the proposed refund. `sources` names the run files | The replies, in a commit of their own, without notes |
| N3 | **Claude writes one note for each reply, in the role of the shop's owner.** A new session that is given only: the 20 messages and replies, `shop/orders.json`, `shop/rules.md` and `shop/owner_rulings.md` rules 13 and 14 (what the owner has at this point in the story). It is not given: `judge.py`, `stage6.py`, rule 15, the old `owner_notes.json`, `owner_results.json`, any saved result or grade, this plan, or the lesson. The task: "You own this shop. Read each reply as the customer got it. Write `ok`, or say in one or two sentences what is wrong with it." Free text, no categories | `owner_note` for all 20, in a commit of their own |
| N4 | **The handbook owner reads the 20 notes** and may correct one, as the person who decides what the shop's owner would say. Each correction is recorded in the file's `about` field. This happens before any judge run | The notes, final |
| N5 | **Sorting (section 2).** The author sorts the notes into code, rules, second check, left open. If the notes do not show the failures that stage 6 was built for, see "Risks", item 1 | The table for section 2 |
| N6 | **The owner's grade for the judge's question.** The same kind of session as N3, now also given the question, answers it for each reply: `answers_all.value` true or false, and `why` when false. It still does not see the judge's instructions or any grade | The file, complete, in a commit. The commit is named in the lesson's Sources |
| N7 | **Only now** `python judge.py agree` runs (R4 below). After this, the notes do not change. If a note turns out to be wrong, it is corrected in a new commit, the reason goes into `about`, and every judge run is repeated |  |

**The label in the file.** The `about` field says, in plain words: these notes are made up, like the rest of the shop's data; Claude wrote them in the role of the shop's owner; which model; what it was given and not given; that they were fixed before the judge ran. `README.md` says the same in one line.

**What the lesson says** (one short paragraph in section 4, where the limit matters, and one clause in section 1):

- Section 1: the shop's owner's notes are made-up data, like the orders and the messages.
- Section 4: in the example, a model wrote the owner's notes, so `judge.py agree` compares one model's reading with another's. That shows how the measurement is done. It does not show that the judge agrees with a person. In your own project, the notes come from the person who decides what a good reply is, and nobody else's grades count. In this lesson that person is you: Try it measures the judge against your own grades.
- Sources: when the notes were written, with which model, and the commit.

**Why not hide this.** The contract owns "agreement with a person". The example cannot honestly supply a person. The reader can. So the reader's own grading in Try it is not an extra: it is the only real measurement of agreement with a person in the lesson, and the text says so.

## What must be regenerated, each with its success rule written first

The rule for each run is written to a file in the trial folder (outside the repository, as for Lessons 2 and 3) before the run starts. Where a rule needs a number, the owner sets it before the run; this plan gives only the form of the rule.

**Before any run: code changes that the plan needs** (not made by this plan; see "Conflicts").

| # | Change | Why |
|---|---|---|
| C1 | `evaluate.py` routes with the stage's own `handle()` when the stage has one, and saves the judge's grade and the final route | Today a saved stage 6 run has the route without the judge, so "how many replies does the judge hold" cannot be read from it |
| C2 | `evaluate.py` prints two more counts for a stage with a judge: replies held by the judge, and, of those, how many the owner's expected result also sends to a person | Section 6's evidence |
| C3 | The judge's instructions: decide on the clause "or says plainly that a colleague will answer it" | See "Conflicts", item 2 |
| C4 | Tests without a model for `send_or_hold` and for `stage6.route()` with a judge that the test supplies: sent, held, judge error held, written by code (no judge call), handed over (no judge call) | The re-plan asks for tests of `route()` without a model; only `stage3.route()` has one. `route()` needs a parameter for the judge function |
| C5 | `judge.py agree` accepts a notes file as an argument, and can print the 20 messages and replies without the owner's notes (for example `python judge.py read`) | Try it: the reader grades first, without seeing the owner's notes, and then measures the judge against their own grades |
| C6 | `owner_notes.json`: new fields from N2; the key `drafts` renamed if the owner accepts the wording change | Words |

**Runs and files.**

| # | What | Depends on | Success rule to write before the run (form) |
|---|---|---|---|
| R1 | Lesson 5's final stage 5 runs on the 30 messages of the main test set (owned by Lesson 5; Lesson 6 uses the stored files and does not choose among them) | Lesson 5's build | Lesson 5's rule. Lesson 6 adds only N1's rule for choosing the 20 replies |
| R2 | `shop/owner_notes.json`, written new: the 20 replies (N1, N2), the notes (N3, N4), the grades for the question (N6), `about`, `sources` | R1 | A procedure rule, not a result: the steps N1 to N7 in order, each in its own commit, and the list of what the writer was given. No rule about what the notes must say |
| R3 | The sorting table of section 2 | R2 | Written before N3: "If no note describes a reply that tells a stranger whether an order exists, or no note describes an unanswered point, the lesson does not claim that the reading found it. The plan goes back to the owner." |
| R4 | `python judge.py agree`, two runs | R2, C3 | The rule for "the judge may hold replies", part 1: in both runs the judge marks every gap that the owner marked, and marks at most X replies that the owner passed (the owner sets X). Also written first: what the lesson says if the owner marked no gap or only one (agreement on passing replies shows nothing about misses) |
| R5 | `python evaluate.py stage5` and `stage6` on the 30 messages of the main test set, two runs each, with C1 and C2 | C1, C2, C3 | Part 2 of the rule: stage 6's count of right answers is not lower than stage 5's by more than the difference between two runs of the same stage; the judge holds at most Y of the sent replies in each run (the owner sets Y: the colleague's work); the lesson reports every held reply by id, and whether the owner's expected result wanted a person for it |
| R6 | Rule 15: the messages whose orders are not found for the customer (`other-person`, `no-order`, `not-my-order` in the main test set), read from R5's saved runs | R5 | In every run: the reply is exactly `FIXED_REPLY`, the answer is marked `written_by: "code"`, and the judge was not called for it |
| R7 | `python evaluate.py stage6 --kept-apart`, two runs | C1, C2 | Reported, not a gate: the count of right answers and of held replies. The lesson says that this use spends some of the set's value (Lesson 5 owns that point) |
| R8 | The effect of the one sentence `ANSWER_ALL` alone: stage 6 with and without it, two runs each on the main test set, judge on | C1 | Optional (see "Open questions"). Rule: the lesson states the difference as measured, and says "no difference in our runs" if there is none |
| R9 | `python stage6.py` (the first 10 messages, each with its route), one run | C3 | For Try it step 1: the blocks that the lesson describes appear. If none of the ten is held, the step says so and tells the reader where a held reply can be seen |
| R10 | `python test_checks.py` and `python check.py --no-model` | C4 | All pass |
| R11 | Each Try it step that is kept (see below) | R2, C5 | Written for each step: what the reader will see |
| R12 | The stored `.judged.json` files and the saved runs of 15 December 2026 in `results/` | — | Not regenerated and not cited: they are outside the repository. The lesson's Sources names only the new runs |

**Text that changes with the reruns:** the `about` and `sources` of `owner_notes.json`; the docstrings of `judge.py` and `stage6.py` where they say "the drafts that the shop owner read"; the header of `shop/owner_rulings.md` ("after reading the drafts"); the README's "What was tested, and when" for stage 6.

**Not this lesson's:** stage 6 on the nine messages about parcels and repairs is Lesson 7's evidence. This lesson's `Next` states only the design fact (see "Bridges").

## Try it: candidate steps

Each step changes something and says what the reader will see. The lesson keeps three; the fourth is a reserve. "What you will see" is written only after the test run.

| # | Step | What it changes | What the reader should see (to confirm by a test run) | Needs |
|---|---|---|---|---|
| T1 | Print the 20 replies without the owner's notes. Write your own note and your own grade for the question into a copy of the notes file. Then compare with the owner's notes, and run the judge against your file | Your own notes file | Where your notes and the owner's differ; the judge's agreement with **your** grades. This is the lesson's real measurement against a person | C5; R11 |
| T2 | In one stored reply, delete the sentences that answer one of the customer's points (the lesson names the reply and the sentences). Run `judge.py agree` on the changed file | One stored reply now has a gap that you made | The judge fails that reply and names the missing point, or it does not: both outcomes teach how to test a judge with a failure made on purpose. Then undo with `git checkout` | R11; the reply is chosen after R2 |
| T3 | In `stage6.py`, turn off the rule 15 code (the two lines of `write_answer` that return `FIXED_REPLY`). Run `python stage6.py` and read the block for `other-person`. Undo | The model writes that reply again | The reply is no longer the owner's exact words; whether it says that the order exists or does not match is to fill in from the test run. Shows why code writes this reply | R11 |
| T4 (reserve) | In the judge's instructions, remove "Do not judge whether the answers are correct." Run `judge.py agree` | The question now asks two things | Whether the grades change, and on which replies. Kept only if the test run shows a clear effect; otherwise dropped, not described | R11 |

## Bridges, checked against the neighbours' contracts

- **In, from Lesson 5** (Lesson 4 when this plan was written; the bridge moved to Lesson 5 with the split)**.** Lesson 5's "Next problem" ends: "What would the shop owner say after reading the replies?" The opening picks this up in two sentences and poses this lesson's question. It fits. One thing follows from Lesson 5's `Next` naming "a false sentence in a reply, such as an invented return window": this lesson's reading must look for false sentences, and section 2 must say where each one found is fixed or that it stays open. The judge does not check them (it asks only whether every point is answered). If the text let the reader think that the judge answers Lesson 5's example, the bridge would promise more than the lesson gives. Lesson 5's plan is being written in parallel and was not available; this check used its contract.
- **Out, to Lesson 7.** Lesson 7 "starts from: tested fixed steps (2 to 5)" and asks who should choose what to look up next. This lesson's `Next` states: replies go out, and the judge holds those that leave a point unanswered; the help desk reads only a customer's orders; some answers are in parcel and repair records that no step reads; code could fetch every linked record, or the model could choose. It poses Lesson 7's question and does not start teaching it. The contract's count ("six of the Lesson 7 messages fail") is a measured number from before the re-plan, and the reader has not met "the Lesson 7 messages". The plan proposes that `Next` gives the design fact only, and that Lesson 7 gives the count (see the contract edits).
- **Lesson 8.** Its contract owns "which customer data may go into … a reply". Rule 15 stays here as the owner's ruling and as an application of Lesson 3's rule. No overlap if section 2 does not turn it into a data policy.
- **Lesson 9.** "Reading a sample of real use" is Lesson 9's. This lesson says once that its replies come from test messages.
- **The module table.** Row "6" matches the code: code writes rule 15's reply; a judge holds a reply that leaves a point unanswered; the case goes to the queue.

## Risks

1. **The new replies may not show the failures that stage 6 was built for.** Rule 15 and the judge's question came from the first reading, under the old instructions. With the new instructions, a stage 5 reply may not tell a stranger about an order, and no sent reply may leave a point unanswered. The plan does not let the notes be written to fit: the writer does not see rule 15, the judge or the old notes (N3), and R3's rule is written first. If a failure does not appear: the lesson says honestly that the fix was built after an earlier reading and that this reading did not show the case; the section keeps the method; the plan goes back to the owner, because the "Reader builds" list changes.
2. **Too few failing replies to say what the judge misses.** With one or no gap in twenty, agreement says almost nothing about misses, and "what it misses" is one of the three kinds of evidence that the contract owns. Options, for the owner: (a) state the limit and stop, as the old contract did; (b) add a small file of replies with a gap made on purpose (T2 done for several replies, by hand, labelled as made up), and report how many the judge finds. Option (b) is new material and needs approval.
3. **A model wrote the notes, and the judge is a model.** Covered in "The owner's notes". The remaining risk is a reader who takes "N of 20" as agreement with a person. The sentence in section 4 and the reader's own grading in T1 answer it.
4. **The judge is the same model as the writer.** The lesson states it as a fact about the example and as a limit. It makes no claim about what a different model would do unless a source is opened for it.
5. **Scores that are easy to misread.** `evaluate.eval_answer` compares the model's answer. With a hold, a missed hand-over can be a wrong answer and still a safe outcome (the reply did not go out). Section 6 must report both: how many answers were right, and what each customer got. C1 and C2 are needed for that.
6. **Three changes at once in stage 6** (rule 15 in code, one sentence, the judge). The lesson says so, as Lesson 5 does for stage 5. R8 separates the sentence if the owner wants it.
7. **Runs vary.** A held reply or a missed hand-over may not appear in a reader's run. Each Try it step and section 6 say what to look for when it does not, as in Lesson 3.
8. **Length.** Six sections, a results section and a table of twenty notes can pass 2,800 words. The twenty notes are not printed in full: the lesson shows the notes that are not "ok" and counts the rest.
9. **A forward reference by accident.** The boundary with Lesson 9 and the left-out items are not named in the text. Only `Next` names Lesson 7.
10. **Sources not yet opened.** For "LLM-as-a-judge" the outline lists Claude API "Develop tests" and Anthropic's "Demystifying evals". Each claim taken from them is checked against the opened page during the build (gate 1). None is quoted in this plan.

## Proposed contract edits (CURRICULUM.md; not made by this plan)

Each is exact old text, then new text. Numbers that the reruns will give are written as "to fill in".

**E1. Starts from.**

Old: `- **Starts from:** tests that mostly pass (4); a rule written before the run (Module 1, Lesson 7: apply).`

New: `- **Starts from:** tests that mostly pass (4, 5); automatic replies, `route()` and the fixed reply (3: apply); a rule written before the run (Module 1, Lesson 7: apply); failing closed (Module 1, Lesson 4: apply, one sentence).`

**E2. Reader builds, first sentence.**

Old: `The reader reads the 20 stored stage 5 drafts that the shop owner read, writes a note on each, and compares with her notes.`

New: `The reader reads 20 stored replies that stage 5 sent to customers, writes a note on each, and compares with the shop owner's notes. The replies are chosen by a rule written before the run (the first 20 sent, in file order).`

**E3. Reader builds, "Code".**

Old: `- **Code.** A reply told a stranger whether an order exists. The owner's rule 15 gives fixed words; code writes that reply, and the model is not asked.`

New: `- **Code.** A reply that must be exact, where code already knows the case: an order that is not found for the customer's email address. The owner's rule 15 gives fixed words; code writes that reply, and the model is not asked. Whether the new reading shows a reply that told a stranger about an order: to fill in from the reruns.`

**E4. Reader builds, "Rules".**

Old: `- **Rules.** Nothing new: the owner's one other note is about the hand-over that Lesson 4 already counted as missed. Rule 14 covers it; the model did not follow it.`

New: `- **Rules.** A problem that the owner has not ruled on, or that the instructions do not state, gets a ruling or a sentence. What the new notes ask of the rules: to fill in from the reruns. A rule that exists and that the model did not follow (rule 14, before the re-plan) is not a rules problem: it leads to the judge.`

**E5. Reader builds, "A judge".**

Old: `The reader measures the judge against the notes, adds one sentence to the instructions, and uses `send_or_hold`: a reply goes out unless the case is handed over or the judge finds a point not answered. Replies that code writes skip the judge.`

New: `The reader measures the judge against the notes and against their own grades, and adds one sentence to the instructions. Then `route()` in `stage6.py` calls the judge at run time for each reply that the model wrote and that would be sent, and `send_or_hold` decides: the reply goes out unless the judge finds a point not answered or gives no grade. A handed-over case and a reply that code writes skip the judge.`

**E6. Check.** Replace the sentences from "The judge agreed with the owner's notes on 19 and then 20 of 20" to the end of the bullet.

Old: `The judge agreed with the owner's notes on 19 and then 20 of 20, and failed the same draft as the owner both times. Rule 15's reply appeared in all four cases. Stage 6: 28 and 29 of 30 (stage 5: 28 and 28). In run 1 the model missed the hand-over again and the judge held that reply. Limit, stated in the lesson: 1 draft in 20 fails the question, so this shows that the judge finds this failure, not how many others it would miss.`

New: `All to fill in from the reruns: the judge's agreement with the owner's notes in two runs, with the gaps that it missed and the gaps that only it marked; rule 15's reply for each message whose order is not found for the customer; stage 5 and stage 6 on the 30 messages of the main test set, two runs each, with the route of each message: replies sent, replies held by the judge, and for each held reply whether the owner's expected result also wanted a person. The lesson reports two things apart: how many answers were right, and what each customer got. Limits, stated in the lesson: a model wrote the owner's notes, so the agreement shows the method and not agreement with a person (the reader's own grades do that); the judge is the same model as the writer; and with few failing replies in twenty, the runs show which failures the judge finds, not how many it would miss.`

**E7. Reader can.**

Old: `- **Reader can:** read outputs and name the failures, decide where each is fixed, write a question that can be graded, and measure a judge against a person.`

New: `- **Reader can:** read outputs and name the failures, decide where each is fixed, write a question that can be graded, measure a judge against a person, and decide from evidence whether a check may hold replies.`

**E8. Next problem.**

Old: `- **Next problem:** replies go out, and the judge holds those that leave a point unanswered. But six of the Lesson 7 messages fail with the fixed steps, because their answer is in parcel and repair records that no step reads; some records point to another record. Code could fetch every linked record, or the model could choose which to read. Which, and when?`

New: `- **Next problem:** replies go out, and the judge holds those that leave a point unanswered. But the help desk reads only a customer's orders. Some customers ask about a parcel or a repair, and the answer is in records that no step reads; some records point to another record. Code could fetch every linked record, or the model could choose which to read. Which, and when? (Lesson 7 gives the count of messages that fail.)`

**E9. The word "draft" in this contract** (only if the owner accepts the wording of the published Lesson 3 for the whole module). In the contract of Lesson 6, "drafts" becomes "replies" wherever it means a reply that was sent. E2 and E6 already do this; no other line of this contract needs it.

No change proposed to: the question; "Owns"; "Length"; "Leaves out"; the module summary table, row 6; the table "who decides and who acts", row 6; the topics rows "Tests (Module 2)" and "A person in the loop".

## Conflicts found

1. **(Closed in code on 18 December; see the consolidation notes.)** **`evaluate.py` does not record the hold.** The re-plan (section 2) says that every stage's saved results record the route of each message, and that stage 6 extends `route()` with the judge. `evaluate.py` saves `stage3.route(d)` for every stage, so a saved stage 6 run shows the route without the judge. `judge.py run` grades a saved run afterwards with new judge calls, which are not the calls that would have run with the message. Needed before the reruns: C1 and C2.
2. **The judge accepts a promise that nobody keeps.** Its instructions say that a point counts as answered when the reply "says plainly that a colleague will answer it". That fitted the design in which a colleague read every draft. Now the judge sees only replies that were not handed over, and for those no colleague gets the case. A reply that says "a colleague will contact you about the price" and does not hand over would pass the judge, go out, and reach no queue. The clause should go, or change to "the case must then be handed over", before the judge is measured. It changes the judge, so it is the owner's decision (C3).
3. **"Draft" in the re-plan, "answer" in the published Lesson 3.** The re-plan (section 2, "Words") keeps "draft" as the code's name for the model's answer. The published Lesson 3 uses "answer" and "reply", and "draft" only for the text that a colleague sees with a queued case. The contract of Lesson 6, `judge.py`, `stage6.py`, `evaluate.py` (the key `draft` in saved runs), `owner_notes.json` (the key `drafts`) and `owner_rulings.md` still say "draft". The lesson follows Lesson 3. The data and code names need one decision for the whole module.
4. **What the judge reads and what the customer gets differ by one line.** The judge grades the model's text. The customer gets that text plus code's approval line. The owner's notes should be written on what the customer got; the judge must be measured on the text that it will see at run time. N2 stores both.
5. **No test without a model for the hold.** The re-plan lists new tests without a model for `route()`. `test_checks.py` tests `stage3.route()` only; `send_or_hold` and `stage6.route()` have none (C4).
6. **The contract's `Next` holds a number from before the re-plan** ("six of the Lesson 7 messages fail") that its "to rerun" mark does not cover, because the mark is on the "Check" line only. E8 removes the number from this lesson.
7. **Lesson 5's `Next` and this lesson's judge.** Lesson 5 hands "a false sentence in a reply" to this lesson's reading. The judge does not check false sentences. This is consistent only if the lesson keeps the two apart: reading finds them, sorting places them, and the judge covers one kind of problem. See "Bridges".
8. **The approval line.** The re-plan's text for the line ("This refund is a proposal. A colleague checks it before anything is paid.") differs from the code and the published Lesson 3 ("Proposed refund: £x.xx. A colleague checks it before anything is paid."). The published lesson and the code agree with each other; nothing to do for Lesson 6.

## Open questions for the owner

1. **The judge's clause about a colleague** (conflict 2): remove it, or require a hand-over? It must be decided before the judge is measured. **Decided (18 December 2026):** remove it: the judge no longer accepts "a colleague will answer it" as an answer (default 3).
2. **What the judge misses** (risk 2): state the limit only, or add a small labelled file of replies with a gap made on purpose? **Decided (18 December 2026):** state the limit, and the reader makes one gap on purpose in Try it; no file of planted gaps (default 4).
3. **The numbers X and Y in the rules of R4 and R5:** how many replies may the judge hold without need in twenty, and in thirty, before you would not let it hold? The owner sets them before the runs. **Decided (18 December 2026):** X = 1 and Y = 3 (owner decision 5).
4. **Which model writes the notes** (N3, N6), and does the handbook owner read all twenty before they are fixed (N4)? **Decided (18 December 2026):** a new Claude session writes them, as in N3, and the handbook owner reads all twenty, and may correct one, before they are fixed (owner decision 4).
5. **The reader's own grades as the main measurement** (T1): this needs the small changes of C5. Agreed? **Decided (18 December 2026):** yes (owner decision 3).
6. **R8, the one sentence alone:** worth four more runs, or is "three changes at once, and we say so" enough? **Decided (18 December 2026):** no R8; the lesson says that stage 6 makes three changes at once (default 6).
7. **If the new notes do not show the two failures** (risk 1): keep stage 6 as built and say so, or change stage 6 to what the new notes ask for? **Decided (18 December 2026):** keep stage 6 as built; the lesson reports what the notes show and says that the fix came from an earlier reading (owner decision 6).
8. **"Draft" or "reply"** in the code, the data files and the contract (conflict 3). **Decided (18 December 2026):** answer and reply; the code and data names are cleaned up before the reruns (default 1).

## Applied from the owner's standing rules

Plain, concrete English. Headings are the reader's questions, and each names its subject. Each section starts with its reason. After each code block, the mechanism: what goes in, who calls what, what comes back, what the customer and the colleague get. Try it: every step changes something and says what the reader will see. Dates and versions of runs only in Sources. No prices and no money costs. Made-up data only, and the notes are labelled as made up. No employer is named. No forward references except `Next`. One two-sided diagram, only if it makes its point better than the text.

## Evidence used for this plan

- Read in full on 18 December 2026: `AGENTS.md`, `editorial/RUNBOOK.md`, `editorial/CURRICULUM.md`, `editorial/drafts/module-2-replan-automation.md`, `editorial/drafts/m2-lesson-2-plan.md`, the published Lesson 3 of Module 2; `stage3.py`, `stage5.py`, `stage6.py`, `judge.py`, `evaluate.py`, `model.py`, `test_checks.py`, `check.py` (first part), the README, `shop/rules.md`, `shop/owner_rulings.md`.
- Read in part: Lessons 1 and 2 of Module 2 (headings), Module 1 Lesson 7 (the passages on writing down success before the results) and Lesson 4 (failing open or closed), `shop/owner_notes.json` (structure, ids, notes), `shop/owner_results.json`, `shop/messages.json`, the entries of `module-2-outline.md` for this lesson (Lesson 5 in that file's numbering). These must be read in full before the draft (RUNBOOK section 5, step 1).
- No model call was made, no code was run except reading the JSON files, and no file other than this one was changed.
