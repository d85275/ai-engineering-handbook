# Module 2, Lesson 3 — Answers from your own data: section plan

Note (20 December 2026): the stage files were renamed; stage N is now the help desk of Lesson N, in lessonN.py (stage7_all.py is lesson7_code.py).

> **Superseded** by the re-plan of 18 December 2026 (`module-2-replan-automation.md`): replies are sent automatically, and the lesson has six sections. The evidence below is from 17 December 2026, under the earlier design; the lesson uses the reruns of 18 December 2026.

Written on 17 December 2026, before the draft (RUNBOOK section 5, step 3). The plan is the approved module outline and the contract "Module 2, Lesson 3 — Answers from your own data" in [CURRICULUM.md](../CURRICULUM.md). This note only maps them to sections. The example is `examples/helpdesk/stage3.py`, with `stage2.py`, `model.py` and `shop.py`. The success rules for the build tests are in the trial folder, `stage3-success.txt`, written before the runs.

## Does the outline still fit?

Yes. The owner renamed the lesson and sharpened the question on 17 December 2026. Nothing else changed:

- **Question:** how does the model answer from the shop's data, which your code fetches, and what happens when that data is not enough?
- **Reader can:** write instructions, add the shop's data for this customer, and define exactly when a case goes to a person.
- **Bridge in:** Lesson 2's `Next`: code has the right order, but the model has not seen it and does not know the shop's rules.
- **Bridge out:** ten drafts look right at a glance. Lesson 2 showed a valid answer that was wrong, and you have read only ten.

## The owner's feedback on Lessons 1 and 2, applied here

- **Say what the data is and who fetches it.** "The shop's data" means three things: the customer's orders, which code finds with the order number and the customer's email address; the shop's rules (`rules.md`); and today's date. Code fetches all of them. The model reads them and writes a draft. Define **grounding** in section 1: an answer based on data that you give the model, not on what the model learned in training.
- **One diagram that shows who does what**, two-sided like Lesson 2's: code finds the orders, builds the request and removes a refund from a draft that is handed over; the model writes the draft.
- **Instructions and prompt.** The owner asked in Lesson 2 how the two differ. Here the answer is concrete: the rules go into the instructions, because they are the same for every message; the orders go into the prompt, because they change with every customer.
- **Try it changes something** and says what the reader will see. Candidates are tested in the build (T2, T3).
- **Dates and versions of our runs go in Sources.**
- **Headings are the reader's questions; the reason comes first in each section; no forward references.**

## Sections

| Section | Question it answers | Owned concept | Code or log used | Why the next section follows |
|---|---|---|---|---|
| Opening | — | — | Lesson 2's `Next` | Ben asked to return a book. Code has his order 2002; the model does not. Poses the question |
| 1. Why can the model not answer Ben from what it knows? | What does a model know about your shop? | The model knows only its training and the request; grounding, defined | T2 (no data): no draft names a price, but 7 of 10 replies falsely say that no order was found for the customer's email address, or that the address does not match | The model needs the shop's data in the request. Which data, and where does it go? |
| 2. What goes into the request, and who fetches it? | Which data does code fetch, and where does each part go? | Instructions kept apart from the shop's data: rules and date in the instructions, the customer's message and orders in the prompt; code fetches, the model reads (one diagram). The steps are fixed and run in order: model call, code fetches, model call, code checks. The second call gets the whole message again, not the kind, because the draft needs details such as "I used the toothbrush twice" | `draft()` in `stage3.py`, `shop.order_for` | The data is in the request. The instructions must now say what to do with it |
| 3. How do you write the instructions? | What do the instructions say, and why each part? | Writing and revising instructions; "use only the orders that you are given"; a rule written for people (rule 12) explained to the model | `INSTRUCTIONS` in `stage3.py`; T3 (without the rule 12 sentence), if it shows a difference | The instructions say what to do when the data is enough. What if it is not? |
| 4. When does a case go to a person? | When must the model not answer, and what does code do then? | The hand-over and its three reasons, defined exactly; an order not found is not a missing fact (rule 11); code removes the refund from a handed-over draft. A table of who decides what in stage 3: code (which orders, whose order, no refund when handed over), the model (the reply, the refund amount, the hand-over), a colleague (whether the draft is sent). When code already knows what to say, code should decide | `DRAFT`, `checked()` in `stage3.py` | The design is complete. What do real drafts look like? |
| 5. What do ten drafts show? | Do the drafts use the data, and are they right? | Reading drafts against the owner's results; a draft that looks right can be wrong; a reader's own ten may already show a failure. The no-order reply: the score counts it as right, but its reason is false, because code looked nothing up | T1 (two runs of the first 10 messages) | Leads to Try it and `Next`: you read only ten |
| Try it | — | Application only | Step 1: run stage 3 and check the `no-number` reply against `orders.json`. Step 2: change the return fee in rule 4 to £4 (T5: every change-of-mind refund 100 pence lower in both runs, `mixed` unchanged). T2 is shown in section 1 instead; T4 did not work | — |
| Key takeaways | — | Nothing new | — | — |
| Next | — | — | Contract | Ten drafts look right at a glance; how often is the help desk right? Lesson 4 |

**Swap test.** 2 needs the reason from 1 (the model knows nothing of the shop). 3 writes instructions for the request that 2 builds. 4 covers the case that 3 leaves open. 5 needs the hand-over of 4 to read the drafts. No two neighbours can trade places.

## Each contract item and its section

| Contract item | Section |
|---|---|
| Owns: writing and revising instructions | 3 |
| Owns: instructions kept apart from the shop's data | 2 |
| Owns: the hand-over and its definition | 4 |
| Owns: rule 12 must be explained to the model | 3 |
| Builds: stage 3, the draft with reply, proposed refund and `hand_over`; code removes the refund from a handed-over draft | 2, 3, 4 |
| Check: the first 10 daily messages; each draft uses the data of the order or is handed over; most look right; two to four wrong | 5 |
| Reader can: write instructions | 3 |
| Reader can: add the shop's data for this customer | 2 |
| Reader can: define exactly when a case goes to a person | 4 |
| Leaves out: attacks hidden in the data (7); searching documents (Module 3) | Not named |
| Next problem | `Next` |

## Recaps and mentions (owned elsewhere)

| Concept | Owner | Form here |
|---|---|---|
| Selecting what goes into context | Module 1, Lesson 2 | Application, with a link |
| `ask()`, structured output, `null` for "none" | Module 2, Lesson 2 | Application: the draft is a form like Lesson 2's |
| Finding the order and checking the customer | Module 2, Lesson 2 | Recap, one sentence: `draft()` calls `read_message` |
| How often the help desk is right | Module 2, Lesson 4 | Left out; named only in `Next` |
| Rules 13 to 15 (the owner's later rulings) | Module 2, Lessons 4 and 5 | Not named. Section 5 says only that the drafts for `long-angry` and `phone-number` differ from the owner's result, and what the rules that stage 3 sends do not say |

## Known risks

1. **`long-angry` and `phone-number` were wrong in every earlier run.** Both need a decision that the rules sent to the model do not contain. This fits the question ("what happens when the data is not enough"), but the lesson must not explain the later rulings. Section 5 reports what the draft did and what the owner expected.
2. **The label change** ("facts" to "data" in the prompt of `stage3.py`) changes what the model reads, so earlier stage 3 results do not count. T1 is a new run. `stage4.py` and `stage6.py` still use the old label; they are changed, and their lessons rerun, when those lessons are written.
3. **T2 and T3 may show nothing clear.** Then the lesson does not use them, and Try it uses another change that the build shows to work.

## Evidence

Runs on 17 December 2026, Claude Haiku 5.5, `claude-agent-sdk` 0.2.194, a Claude Code login. Log `stage3-build.log` and one JSON file for each run, in the trial folder. Success rules in `stage3-success.txt`, written before the runs.

| Test | Result | Use in the lesson |
|---|---|---|
| T1, stage 3 as it is, 2 runs | 7 and 8 of 10 match the owner. Wrong in both runs: `long-angry` (refund £9.00 proposed, expected a hand-over) and `phone-number` (not handed over). Wrong in run 1 only: `both-reasons` (handed over as `missing_fact` without need). No model error. Every draft names data of the order or is handed over, except the two messages without an order number | Section 5. Success rule met |
| T1, the two messages without an order number | Every reply says that no order was found for the customer's email address. Dan has order 2009 and Ana has order 2006: code looked nothing up, because there was no number. The score counts `no-number` as right | Section 5: a confident, false reason, and a score that misses it |
| T2, no orders in the prompt, 1 run | 4 of 10 match. No draft names a price or a refund. 8 replies say that the order was not found for this email address, or that the address does not match: false for 7 of them, true for `other-person`. The other 2 hand over as `missing_fact` | Section 1 and Try it. The model did not invent prices, because the instructions say "do not guess"; it invented a reason instead |
| T3, without the sentence on rule 12, 2 runs | 7 and 8 of 10, the same drafts as T1 | Not used: no visible difference. Section 3 explains rule 12 without a measured effect |
| T5, rule 4's return fee £3 to £4, 2 runs | Every change-of-mind refund 100 pence lower in both runs; `mixed` (faulty goods) unchanged at 899 | Try it step 3 |
| T6, two sentences added to the instructions for empty orders, 3 runs of the two messages and 1 run of all ten | 8 of 8 replies ask for the order number and none says that no order was found; no other refund or hand-over changed | Try it step 2: a revision of the instructions that works |
| T4, the prompt adds "The customer gave no order number, so no order was looked up.", messages `no-number` and `phone-number`, 3 runs each | Did not meet its rule (5 of 6 needed). 5 of 6 replies still say that no order was found for the customer's email address; one (`phone-number`, run 3) does not | Not a Try it step. Section 4: a sentence in the prompt did not stop the false reason. When code knows the case, code should decide: write the reply itself, or fetch the customer's orders |

