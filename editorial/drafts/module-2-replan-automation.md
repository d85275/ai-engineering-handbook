# Module 2 re-plan: automatic replies from stage 3

Note (22 December 2026): amended again by [module-2-amendment-judge-scores-only.md](module-2-amendment-judge-scores-only.md), section "22 December 2026". The judge runs in evals only: no `route()` calls it, and after release nothing scores or blocks a reply while the help desk answers. Before a release, the judge scores the saved replies of each eval run and its flags go into the eval report (Lesson 6). After release, the judge scores the saved conversations and a person reads the flagged ones and a sample (Lesson 9, which now owns online evaluation). Where this file says "`route()` with the judge at run time", "the same `route()`, with the judge" or "the same routing and judge" (sections 2, 4, 5 and 6), read: Lesson 3's routing, and no judge in the help desk. `evaluate.py`'s label "Queued or held" becomes "Queued". The decision of section 1, automatic replies from Lesson 3 with the hand-over as the route to a person, stands.

Note (21 December 2026): amended by [module-2-amendment-judge-scores-only.md](module-2-amendment-judge-scores-only.md). The judge no longer holds a reply. Every reply is sent as Lesson 3's `route()` decides; the judge then scores each reply that the model wrote and flags a failure for a person to read, and blocks nothing. Where this file says that "a check holds the reply" (from stage 5, now Lesson 6), read: the judge flags it. The rest of the decision stands.

Note (20 December 2026): the stage files were renamed; stage N is now the help desk of Lesson N, in lessonN.py (stage7_all.py is lesson7_code.py).

> **Numbering.** This file is a record and keeps the numbers of the morning of 18 December 2026. Later that day the owner split Lesson 4 in two: its Lesson 4 is Lessons 4 and 5 in `editorial/CURRICULUM.md`, its Lessons 5 to 8 are Lessons 6 to 9, and its stages 4 to 8 are `stage5.py` to `stage9.py` (there is no `stage4.py`). The decision itself stands.

Version 2, 18 December 2026, for the owner's approval. Version 1 was reviewed by `lesson-structure` and by Fable; this version takes in both reviews (the findings and what was done with each are at the end). It changes the approved outline of 15 December 2026. Lessons 1 and 2 are published and do not change.

## 1. The decision

From stage 3, the help desk sends its replies automatically. A person sees a case only when it is handed over, with a reason, or, from stage 5, when a check holds the reply. Money always needs a person: rule 12 is unchanged.

The owner's reason: lessons should be close to the real-world use case.

**What Lesson 3 says about it, honestly.** The source that the outline cites (Langfuse) describes a common order: tests first, then drafts that staff edit, then direct replies. A team turns on sending after measuring. The example sends from stage 3 so that every later lesson measures the system as it will really run; in the example, "sent" is a printed line, not real email, and a real team would connect real mail only after the measurements of Lessons 4 and 5 and the limits of Lesson 7. One sentence, without naming those lessons in the lesson text (no forward references): "A real team turns on sending only after it has measured how often the replies are right."

## 2. The design from stage 3

**Words** (updated 18 December 2026). The model's output is the **answer** (`write_answer()`, `ANSWER`); the text says "reply" for what the customer gets. Lesson 3 defines both once. "Draft" is used only for the model's text that goes to a colleague with a handed-over case.

**Routing, in code.** A new function in `stage3.py`, `route(message, draft)`, decides what happens and returns one of:

| Case | What the customer gets | What a colleague gets |
|---|---|---|
| No hand-over | The model's reply, plus one line that code adds when a refund is proposed: "This refund is a proposal. A colleague checks it before anything is paid." | The proposal, in the approval list |
| Hand-over (any reason) | A fixed reply written by code: a colleague will answer | The case in the queue, with the reason and the model's text as a draft for the colleague |
| `ModelError` | The same fixed reply | The case in the queue, reason `error` |

Why code writes these parts: code already knows the answer (Lesson 3's own rule). The stored runs show the model's hand-over text ruling on the case ("we are not able to refund it for that reason alone"), so it must not go out unread. Lesson 2 already named a fixed reply and a person as the answer to a failed call.

**Printed, not sent.** `main()` prints, for each message, `sent: <reply>` or `queued (<reason>)`, and `proposal £x.xx → approval list` when there is one. The example has no mail and no queue; the lesson says so.

**Instructions.** The first lines become: "You write the reply to a customer of a small online shop. Your reply is sent to the customer without a person reading it. When you hand a case over, a colleague answers instead." The sentence on rule 12 stays ("Rule 12 is not a reason to hand over: a person approves every proposed refund later anyway."). No instruction asks the model to mention approval: code adds that line.

**The colleague changes a proposal.** One sentence in Lesson 3: when the colleague refuses or changes a proposal, the colleague writes to the customer. The example does not build this.

**Stages 4 to 8 keep the routing.** Every stage's `main()`, and `evaluate.py`'s saved results, record the route of each message.

- **Stage 5** extends `route()` with the judge at run time: a reply that the judge finds incomplete is held, goes to the queue, and the customer gets the fixed reply. `send_or_hold` in `judge.py` becomes the function that `route()` calls; it is no longer used only on saved runs.
- **Stages 6 to 8** use the same `route()`, with the judge. The module table says so.
- **Stage 7** writes no proposal line of its own. Stage 3's `route()` adds the line ("Proposed refund: £x. A colleague checks it before anything is paid."), as in every stage. In stage 7 the amount that `route()` gets is the sum of the proposals that the tools accepted, so the line names what is in the approval list, and no reply says it twice. (Corrected on 18 December 2026 to match the code; the earlier text said that stage 7 keeps its own line.)

## 3. What a responsible Lesson 3 must say (the safety minimum)

Without teaching what Lessons 4, 5 and 7 own:

1. The three places where code decides: the fixed reply on a hand-over, the fixed reply on an error, the approval line on a proposal.
2. **The largest harm at stage 3**, in one paragraph: the model sees only this customer's orders, has no tools and cannot pay. The worst case is a wrong sentence or a wrong amount told to one customer, and a proposal that a person can refuse. The reply now follows the customer's text unread; the label on the data "is a hint, not a protection".
3. **The honest count, as a consequence:** in our runs, replies that would have gone out with a false sentence, and `long-angry` told £9.00 where the owner wanted a hand-over. Numbers come from the reruns.
4. "A real team turns on sending only after it has measured how often the replies are right."

## 4. Lesson by lesson

### Lesson 3 — Answers from your own data

- **Question:** how does the model answer from the shop's data, which your code fetches, and what happens when that data is not enough? (unchanged)
- **Reader builds:** stage 3: the instructions, the prompt, the draft, `checked()`, and `route()`: the reply goes out, or the case goes to a colleague's queue with a reason.
- **Check:** the first 10 daily messages, read by the reader: what each customer would get, and what went to the queue.
- **Owns (changed):** writing and revising instructions; instructions kept apart from the shop's data; the hand-over and its definition, as the route to a person; automatic replies, and what code writes instead of the model; when code already knows the answer, code decides, with the table of who decides what (code, the model, a colleague); rule 12 explained to the model.
- **Who decides what (new table):** the model decides the reply's text, the proposed amount, and whether to hand over, which decides whether the reply is sent. Code carries out the send or the queue, writes the fixed replies and the approval line, and chooses which orders the model sees. A colleague answers queued cases and approves each refund.
- **Next problem:** the replies already go out. Most look right, but some said something false, and the model did not hand over every case that the shop's owner wanted a person to see. How often is the help desk right?
- **Lesson 3 draft passages to rewrite:** the opening's framing; section 2's diagram note and step 5; section 3's "job and setting" bullet; section 4 ("Stage 3 sends nothing and pays nothing…", the table, the hand-over as a route); section 5 (what the customer would get); Try it (step 2 explains why the fix is undone: it is a lesson exercise, and a later stage solves the same case another way, said without naming the lesson); takeaways; Next; Sources.

### Lesson 4 — Testing a feature that varies

- **Starts from:** replies that go out and look right (3).
- **Added sentence:** the two directions of the hand-over check now cost different things: a missed hand-over is a wrong reply already sent; an unneeded one costs a colleague's time.
- **Next:** unchanged in substance. It also says that the test does not catch false sentences in a reply (such as an invented return window), which hands that question to Lesson 5's reading.
- **Kept-apart messages:** this change was not made from their results, so the set stays; the rerun spends some of their value, and the lesson says so.
- **The `no-number` thread closes here:** stage 4 sends all of a customer's orders when no number is given (rule 13).

### Lesson 5 — Reading the replies, and a model as judge

- **Owns (changed):** reading outputs before writing checks; sorting a problem into code, rules or judge; a reply that must be exact is written by code (an application of Lesson 3's rule); one clear question per grade; a model as judge and its limits; agreement with a person; **deciding from evidence whether a check may hold replies: agreement with a person, how many replies it holds (the colleague's work), and what it misses.**
- **A held reply:** nothing is sent, the customer gets the fixed reply, and the case goes to the queue.
- **The hold is narrow, and the lesson says so:** the judge asks only whether every point is answered, not whether the answer is correct. A wrong amount can still go out.
- **Boundary with Lesson 8:** Lesson 5 reads replies from test runs; Lesson 8 reads a sample of real use.
- **Next problem:** replies go out, and the judge holds those that leave a point unanswered. But six of the Lesson 6 messages fail, because their answer is in records that no fixed step reads.

### Lesson 6 — Facts up front, tools for the rest

- **Next problem (reworded):** now the model also picks the records and calls `propose_refund` itself, and the tools check nothing: `get_parcel` returns any record, also another customer's, and `propose_refund` accepts any order and any amount, and adds a second proposal on a second call. Replies with amounts already go out before a person sees them, as since Lesson 3.

### Lessons 7 and 8

Unchanged in substance. Stage 7 writes no proposal line of its own: stage 3's `route()` adds it (section 2). One line is noted for Lesson 7: an automatic reply should say that it is automatic and how to reach a person.

## 5. The module table "who decides and who acts"

| Lessons | The model | Code and people |
|---|---|---|
| 1, 2 | Reads a message | Code finds the order and checks that it belongs to the customer |
| 3, 4 | Writes the reply, proposes a refund, chooses a hand-over with a reason | Code sends the reply, or, on a hand-over or an error, sends a fixed reply and puts the case in a colleague's queue. Code adds the approval line to a reply with a proposal. A colleague approves each proposal and pays by hand (rule 12) |
| 5 | The same | Code writes the one reply that must be exact (rule 15). A judge holds a reply that leaves a point unanswered; the case goes to the queue |
| 6 | Also chooses which records to read, with tools | The same routing and judge. `propose_refund` adds to the list |
| 7, 8 | The same | Tools refuse what the rules forbid. The colleague approves in the list; code checks the proposal again and pays. The same routing and judge |

## 6. Files to change

**`editorial/CURRICULUM.md`** (ownership first, then the lessons, in one change, as "Changing this map" requires):
- The module summary table: the "Ends on" of rows 3 and 6.
- The table "who decides and who acts" (section 5 above).
- Lesson 3: Reader builds, Check, Owns, Next problem.
- Lesson 4: Starts from; the added sentence; Next; the kept-apart note.
- Lesson 5: Owns; Next problem; the held reply; the narrow hold.
- Lesson 6: Next problem.
- Topics table, row "A person in the loop": "automatic replies, with the hand-over as the route to a person; who decides what: M2 L3 · a check that holds a reply before it is sent, decided from evidence (`send_or_hold`): M2 L5 · approval outside the conversation, code checks again: M2 L7".
- Every measured number in the contracts of Lessons 3 to 8 is marked "to rerun" (list in section 7).
- The two outline references are made consistent (`module-2-outline.md` and `module-2-outline-fable.md`).

**Outlines.** `module-2-outline.md` and `module-2-outline-fable.md` get a note at the top: "For Lessons 3 to 8, superseded by CURRICULUM.md and `module-2-replan-automation.md` (18 December 2026): the help desk sends replies from stage 3." They are records and are not rewritten.

**Code** (`examples/helpdesk/`):

| File | Change |
|---|---|
| `stage3.py` | New first lines of the instructions; `route()`; `main()` prints the route and the proposal; the docstring |
| `stage4.py` | Uses `route()`; its prompt label "facts" becomes "data", like stage 3 |
| `stage5.py` | `route()` with the judge at run time; a `main()`; the docstring |
| `stage6.py`, `stage7.py`, `stage8.py` | Use `route()` with the judge; stage 6's label "facts" becomes "data"; stage 7 writes no proposal line of its own (stage 3's `route()` adds it) |
| `judge.py` | `send_or_hold` called by `route()`; its docstring |
| `evaluate.py` | Saves the route of each message; checks the model's draft as before, so `reply_must_contain` still works |
| `test_limits.py`, `test_checks.py` | Updated where `HELD` or the reply text changes; new tests without a model for `route()`: a hand-over, an error, a proposal |
| `README.md` | The stage table, who reads what, "What was tested, and when" |

## 7. Evidence to rerun

Every stage inherits stage 3's instructions, so every measured result of Lessons 3 to 8 is stale. Each is rerun when its lesson is built, with its success rule written before the run; the contract numbers are marked "to rerun" until then.

| Lesson | To rerun |
|---|---|
| 3 | T1 to T6 (all Lesson 3 tests) |
| 4 | Stages 3 and 4 on the daily messages and the kept-apart set; the failure list; the Langfuse experiment |
| 5 | Stage 5 and the judge; **new drafts for the owner's 20 notes** (`shop/owner_notes.json` was written on drafts made with the old instructions; its `typo` draft ends "A colleague will confirm the details with you"). New notes are needed before the judge is measured |
| 6 | Fixed steps, agent, and code that follows links (27 each); tokens and turns; 30 daily; the scale check; the stored failing trace |
| 7 | Attacks on stages 6 and 7; 30 daily; `test_limits.py` |
| 8 | `check.py` and `thresholds.json`; the bad change; **a new supplied week** (`shop/week_run.json`, `shop/week_staff_changes.json`); the fix runs; the Haiku and Sonnet table |

The tau2-bench box (Lesson 6) and Lesson 7's tau2 task 27 are not affected.

**Owner's notes for Lesson 5:** the owner decides who writes the new notes on the new drafts. They must be written before the judge is measured against them.

## 8. Order of work

1. The owner approves this re-plan.
2. `CURRICULUM.md` and the outline notes (ownership first).
3. All code changes, with the new tests without a model; `check.py --no-model` passes.
4. Lesson 3: rerun T1 to T6 under its success rules, rewrite the draft, three reviewers, the owner reads, publish.
5. Lessons 4 to 8 as before, one at a time; each reruns its own evidence when it is built.

## 9. Review findings and what was done

**lesson-structure (version 1):** contract lines not changed (now in section 6); topics table (section 6); the hold existed only offline (section 2: `route()` with the judge at run time, stages 6 to 8 included); the approval sentence as an instruction broke Lesson 3's rule (code adds it); Lesson 3's bridge named false sentences that no test measures (Lesson 4's Next now says so, Lesson 5 reads them); incomplete Lesson 3 edits (listed in section 4); the word "draft" (section 2); sending called a code decision (the new table); the learner outline (marked superseded); two outline files (section 6).

**Fable (version 1):** what a handed-over customer gets (a fixed reply; section 2); no failure path (a fixed reply and the queue); the approval line and stage 7's duplicate (section 2); the sending path after stage 3 (`route()` in every stage); stale evidence and stored artefacts (section 7); places that assume a colleague reads every draft (sections 4 and 6); the realism claim without a source (section 1: the source's order is stated); the safety minimum (section 3); Lesson 5's owned idea (section 4); the Lesson 6 bridge (section 4); a changed proposal (one sentence in Lesson 3); kept-apart messages and the two directions of the hand-over check (Lesson 4); minor items (the Try it step 2 reason, the rule 12 sentence, a note for Lesson 7, the "facts" labels in stages 4 and 6).

Not done: `mkdocs.yml` lists Lesson 3 already; it stays, because Lesson 3 is not pushed until the owner approves it.
