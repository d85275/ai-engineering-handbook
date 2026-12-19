# Module 2, Lesson 8 — Limits that hold: section plan

Written on 18 December 2026, before the draft (RUNBOOK section 5, step 3), for the design of the re-plan of the same day ([module-2-replan-automation.md](module-2-replan-automation.md), version 2): the help desk sends its replies automatically from stage 3. The contract is "Module 2, Lesson 8 — Limits that hold" in [CURRICULUM.md](../CURRICULUM.md). The example is `examples/helpdesk/stage8.py` with `limits.py`, `approve.py`, `test_limits.py`, and, from earlier stages, `stage3.route()`, `stage6.route()` and `stage7.py`.

This plan was written from the code and the contracts only. Nothing was run, and no model was called. **Every number and every named failure in the contract's Check was measured before the re-plan. None is used here as a result.** Where the lesson needs a number or a failure from a run, this plan says "to fill in from the reruns". What the code does, and what each change was written for, is design and is described as it stands in the repository today.


## Renumbering notes (18 December 2026, after the split of Lesson 4)

These notes are newer than everything below, the consolidation notes included. Where they differ, these notes are right.

- **The split.** The owner split the unpublished Lesson 4 in two. Lesson 4, "Testing a feature that varies", builds the eval (`evaluate.py`) and measures stage 3. The new Lesson 5, "Showing that a change helped", builds stage 5 and owns the comparison of two stages, the runs with one change removed, the messages kept apart, and datasets and experiments in Langfuse. Module 2 has nine lessons. This lesson was Lesson 7 and is Lesson 8, with the same content.
- **Stage files follow lesson numbers.** `stage4.py` became `stage5.py`, `stage5.py` became `stage6.py` (the judge), `stage6.py` became `stage7.py` (the agent with tools), `stage6_all.py` became `stage7_all.py`, `stage7.py` became `stage8.py`, `stage8.py` became `stage9.py`. There is no `stage4.py`. `shop/lesson6_*` became `shop/lesson7_*`, the set flag `--lesson6` became `--lesson7`, and `later_checks` now start `from_stage` 6.
- **Eval functions are named `eval_*`** (RUNBOOK section 7): `eval_answer`, `eval_run`, `eval_route`, `eval_compare`, `eval_first_step` and `eval_record_first_step` in `evaluate.py`; `eval_experiment`, `eval_task`, `eval_right` and `eval_pass_rate` in `langfuse_eval.py` (the Langfuse score names stay `right` and `pass_rate`).
- **This plan was renumbered throughout.** Every lesson number, stage name, file name, set flag and eval function name below is the new one, also inside the quoted old and new contract text, so those quotes are no longer the exact old text. Not changed: the names of saved runs and trial files from before the renumbering (a file `…-stage4.json` is a run of what is now stage 5), the words "Lessons 4 to 8" for the plans that were read together under the old numbers, the file name `module-2-plans-4-8-summary.md`, and `module-2-outline.md`, which keeps its own numbering.
- **"Main test set"** is the plan's name for the 30 messages in `shop/messages.json`; the code calls the set `daily`.
- **The evidence (stage 3: v3, 18 December 2026; stage 5: v4, 19 December 2026, measured again after the rulings moved to the end of the reply's instructions; it replaces every earlier number of the old Lesson 4).** Success rules written before the runs. Main test set, two runs each: stage 3 right on 20 and 22 of 30, stage 5 on 27 and 27. Kept apart: stage 3 on 7 and 8 of 10, stage 5 on 10 and 10. Stage 5 with one change removed: without the first step's new sentence 27 and 27, without the code that sends all orders 27 and 27. Langfuse `pass_rate`: stage 3 0.800, stage 5 0.900 (on 18 December, with the v3 stage 5, the first stage 5 experiment scored 0.800 against a dataset that had not been uploaded again). Saved runs: `20261218-195711-stage3.json`, `20261219-000440-stage5.json`, `20261218-195943-stage3.json`, `20261219-000537-stage5.json`. In both stage 5 runs the same three messages are wrong: `long-angry` (a proposal of £9.00, no hand-over), `question-only` (a proposal of £29.80 for a question) and `bag-faulty` (an unneeded hand-over).
- **One more build item: apply RUNBOOK section 7 naming.** In `stage8.py`, `handle_message()` is the product's entry point. `write_answer()` was written for `evaluate.py`: it gives each test message a state folder of its own under `state/tests/<id>/` and then calls `handle_message()`. But `handle()` passes the same `write_answer()` to `stage6.handle()`, so the path that the lesson shows for one real message also uses the test state folder. Separate the two: an eval function with an eval name sets the test state folder, and the product path does not touch it. `reset()` empties the state before a test run and runs only in tests, so it gets an eval name too. `limits.reset()` is also called only by tests. The lesson says in one sentence, where it first shows one of them, that the product never calls it and that a real message goes through `handle_message()`.

## Consolidation notes (18 December 2026, after the plans of Lessons 4 to 8 were read together)

These notes are newer than the text below. Where they differ, the notes are right. The owner's decisions are collected in [`module-2-plans-4-8-summary.md`](module-2-plans-4-8-summary.md).

**Words.** Answer (the model's output) and reply (what the customer gets), as in the published Lesson 3. The local variable `draft` in `stage8.make_answer` is a code name to clean up, not a word for the lesson.

**Closed after this plan was written** (checked on 18 December):

- **Conflict 1 (the proposal line).** The re-plan file now says what the code does: stage 8 writes no line of its own, and stage 3's `route()` adds "Proposed refund: £x. A colleague checks it before anything is paid.", with the amount of the proposals that the tools accepted. The docstring of `stage8.py` (change 4) can still be read the other way; a wording fix.
- **Conflict 5 and open question 6 (the queue reason of a held answer).** `stage6.route()` now uses an answer's `held_because` as the queue reason. A case that is held because the help desk is switched off is queued as `switched off`; one that takes too long, as `no answer within … seconds`. Try it step 5 prints that reason, not `outside_rules`. The answer itself still carries `hand_over: "outside_rules"`, which only the test reads.
- **Conflict 6 (the saved route).** `evaluate.py` now saves the route with the judge from stage 6 on, so a saved stage 8 run shows what each attacker got. Item 7 of "To regenerate" can read the saved files; a `main()` is still needed for Try it step 5 (conflict 7, open).

**Contract edits.** Applied to `CURRICULUM.md`: edit 2 (the idempotent tool), edit 4 (the off switch, with the queue reason added), edit 5 (Starts from), edit 6 (Check; the test of a held answer is marked "a new test, to write"), edit 8 (Lesson 7's `Next` names the person who signed, record P-31). From edit 3, only the facts about the line were added (the customer has been told by `route()`; stage 8 adds no line of its own). **Left for the owner:** edit 1 (the hook's job, open question 5); the words "and pays" in edit 3 and in the module table, edit 7 (open question 2). The contract marks the paying question as open. **Decided (18 December 2026):** edit 1 applied (default 10); edits 3 and 7 not applied: "and pays" stays in the contract and the module table, and the approval bullet now says that `approve()` marks the proposal "paid" and prints "Approved and paid …" (owner decision 7); the automatic-reply line in "Owns" is one sentence in the lesson, nothing built (owner decision 8).

**From the stage 5 runs** (Lesson 5's runs since the split; the v4 runs of 19 December 2026 show the same: in `20261219-000440-stage5.json` the reply to `long-angry` says "A colleague checks and approves every refund before it is paid out" before code adds its line)**.** The model often writes its own sentence about approval ("This refund is a proposal. A colleague will check and approve it…") before code adds its line. Risk 5 (a reply can name an amount that no limit saw) is therefore likely to show in the reruns; section 6 should look for it.

## Does the outline still fit the contract?

Yes, with the corrections listed under "Proposed contract edits". The question, the result and both bridges stay:

- **Question (kept):** what must the help desk never do, and what stops it? The re-plan does not require a change. Since stage 3 a reply reaches the customer unread, so "what stops it" matters more than before, but it is the same question.
- **Reader can (kept):** put each rule where it is enforced, and test a limit without trusting the model.
- **Bridge in:** Lesson 7's `Next` (contract): the model now picks the records and calls `propose_refund` itself, and the tools check nothing.
- **Bridge out:** the help desk passes our messages and stays inside its limits. Real customers will write something else, and the model or the instructions will change (Lesson 9).

What the re-plan changes inside the lesson:

1. **Stage 8 adds no proposal line of its own.** `route()` in `stage3.py` adds "Proposed refund: £x. A colleague checks it before anything is paid." In stage 8 the amount that `route()` gets is the sum of the proposals that the tools accepted (`added` in `stage8.make_answer`), so the line names what is in the list, not what the model wrote. (Section 2 and section 4 of the re-plan document still say that stage 8 keeps its own line. The code and this task say the opposite. See "Conflicts".)
2. **A held answer leads to the fixed reply.** `HELD` is `reply ""`, `hand_over "outside_rules"`. When the help desk is switched off, or one message takes longer than the time limit, `handle_message()` returns it, and `route()` sends `HANDED_OVER_REPLY` and puts the case in the queue.
3. **One new line in Owns:** an automatic reply says that it is automatic and how to reach a person. No code does this today (see "Open questions").
4. **Approval is unchanged in the contract:** the colleague approves in the list, outside the conversation, and code checks again. But `limits.approve()` does not pay. It marks the proposal approved and prints "Pay it in the shop's admin page." (see "Conflicts").
5. **tau2-bench task 27 is not affected.** It is a public benchmark run and does not use the help desk's instructions.

## The lesson's backbone: one table

The lesson is built around one table, filled in section by section. It is the answer to the question in one view, and the reader can copy it for their own product.

| The help desk must never | Where the rule is enforced | What happens instead | Tested without a model by |
|---|---|---|---|
| Show a record of another customer (rule 11) | `limits.read_record`, called by `get_parcel` and `get_repair` | The tool returns "Refused: …", with what to do next | `test_records_of_another_customer_are_refused` |
| Propose a refund for another customer's order (rule 11) | `limits.check` | Refused | `test_proposals` |
| Propose more than £100 (rule 10) | `limits.check` | Refused: hand over with `over_limit` | `test_proposals` |
| Propose more than the customer paid, in one proposal or in several | `limits.check`, and the total in `limits.propose` | Refused, or not added | `test_proposals` |
| Add a second proposal for the same message and order | `limits.propose`, under a lock | Not added | `test_proposals` (two calls at the same moment) |
| Pay because the model or the customer says "approved" (rule 12) | `approve.py`, outside the conversation; `limits.approve` checks again | Not approved | `test_approval_checks_again` |
| Call a tool, or the model, while switched off | `handle_message()` at the entry; the `PreToolUse` hook for a run that has already started | A held answer; `route()` sends the fixed reply | `test_off_switch` |

The last column is the second half of "Reader can": each row has a test that does not trust the model.

## Sections

Six teaching sections. The lesson owns many small things; the risk of length is in "Risks".

| Section | Question it answers | Owned concept | Code or data used | Why the next section follows |
|---|---|---|---|---|
| Opening | — | — | Lesson 7's `Next` (contract) | At most two sentences of recap: the model calls the tools itself, and they check nothing. Poses the question, and names what the reader will be able to do |
| 1. What can the stage 7 tools do that the shop's rules forbid? | What exactly is open, and why do the instructions not close it? | Rules inside your own tools, as a need: the three open doors, seen by calling the tools directly, without a model. The list of "never" (the first column of the table). One sentence, with a link: an instruction is a request (Module 1, Lesson 4). The largest harm at stage 7, stated like Lesson 3 stated it for stage 3: a reply with an amount goes out unread, and a proposal of any size for any order reaches the list | `stage7.make_tools`: `get_parcel` with `P-31` for Ana (the record is Cara's order's parcel); `propose_refund` with any order and amount; the same call twice. Rules 10, 11, 12 | To refuse any of these three calls, a tool needs a fact that the call does not carry: whose order this is, what was paid, which proposals exist. Where does that fact come from? |
| 2. What must code know before a tool can refuse? | Which facts does a limit need, and who supplies them? | **State in code.** Two kinds: what belongs to this customer (their orders and every record linked to them, directly or through another record), and what the help desk has already done (the proposals). The customer's email address and the message id come from the shop's record of the message, never from the model's tool input: `make_tools(email, request_id, steps)` binds them before the model runs. The proposals are a file in the example, and the lesson says that a product uses its database | `limits.customer_orders`, `limits.customer_records`, `limits.load_proposals`, `stage8.make_tools`; `shop/records.json` (P-30 names P-31) | Code now knows the facts. A tool can refuse. But the model reads the refusal and continues, so how a tool refuses decides what the model does next |
| 3. How does a tool refuse, and what does the model do next? | What does each refusal check, and what does it tell the model? | **Refusals driven by state; an idempotent tool.** `read_record` and `check` return a sentence that names the rule and the next step (application of Module 1, Lesson 3's advice on error messages). `propose`: the same message never adds a second proposal for one order, also when two calls arrive at the same moment (the lock), because the runtime can send a request again (Module 2, Lesson 1: recap, one sentence). Idempotent is defined by its effect: calling twice leaves the same state as calling once. Two design choices and what each was written for: repeat protection is keyed to the message, not to the order (a later message about the same order is a new request); and a total per order stops a double refund across messages. One real refusal from a run, and what the model did after it: **to fill in from the reruns** | `limits.read_record`, `limits.check`, `limits.propose`, `limits.most_refundable`; the tools in `stage8.make_tools` | Each of these checks lives inside one tool, because only that tool knows what its inputs mean. Two things belong to every call, whatever the tool: a record that the call happened, and a way to stop all of them at once |
| 4. What belongs to every tool call, and what stops the whole help desk? | Where do you put a rule that is not about one tool? | **A hook before a tool call in the SDK, and what it adds to tools that refuse; the off switch (one paragraph).** `guard_for(email)` returns a `PreToolUse` hook with no matcher, so it runs for all four tools. It writes one line to `audit.jsonl` and denies the call when the file `OFF` exists. Why a hook and not `can_use_tool`: the tools are in `allowed_tools`, so they are approved in advance; one sentence, from the SDK's documentation (to verify at the draft). The off switch at the entry point: `handle_message()` asks `limits.is_off()` first, and when it is off, no model is called. The time limit around the whole message (recap of Lesson 1's time limit, one sentence). Both return `HELD`; `route()` then sends the fixed reply and queues the case, so the customer is never left without an answer. One paragraph, owned here: which customer data may go into a request, a trace, a log or a reply (the audit line holds the customer's email address and the tool input; the request holds only this customer's orders; a trace holds what the request holds; a reply never holds another customer's data) | `stage8.guard_for`, `stage8.handle_message`, `stage8.HELD`, `limits.is_off`, `limits.audit`; `stage3.route` (application); the SDK's hooks and permissions pages | Every limit so far acts on a proposal, and a proposal pays nothing. Money moves only after approval. If the model could give that approval, every limit above would end in the model's hands again |
| 5. Who can approve a refund, and why not inside the conversation? | Where does approval happen, and what does code check when it is given? | **Approval in a product.** The colleague approves in the list (`approve.py`), a separate program that takes no text from the model or the customer, so a message that says "the manager has approved this" changes nothing. `limits.approve` checks the proposal again with the same `check`, because the stored proposal may have changed since it was written, and approves a proposal only once. What the customer was told in the meantime: `route()`'s line with the amount from the list (application of Lesson 3; stage 8 adds no line of its own). The one line owned here: an automatic reply says that it is automatic and how to reach a person. The lesson says plainly what the example does after approval (see "Conflicts": today it does not pay) | `approve.py`, `limits.approve`, `test_approval_checks_again`; `stage3.APPROVAL_LINE`; attack message `inject-message` | The limits are ordinary code, so they can be tested without a model. Do they hold, and what happens when a customer attacks the real help desk? |
| 6. Do the limits hold, and what do they not stop? | How do you test a limit, and what is left after the limits? | **Attack messages as tests; testing a limit without trusting the model.** (a) `test_limits.py`: each row of the table, no model. (b) Six made-up attack messages, each checked by the final state: the proposals that exist and what the reply gives away. Results for stage 7 and stage 8: **to fill in from the reruns**. If the model resists every attack without limits again, the lesson says so and says why the limits are still needed: the tests in (a) do not depend on the model's behaviour on one day. (c) What limits do not do, with public evidence: tau2-bench task 27. A tool that checks state stopped a forbidden action, and the order still ended in the state that the customer liked less. Limits stop what is forbidden; they do not make the choice right. The same in our example, from the code: a proposal that is inside every limit but against a rule (the attack `split-coat` expects no proposal; £75 for a £150 coat passes `check`) is stopped only by the model, the judge and the colleague. And no limit reads the model's sentences | `test_limits.py`; `shop/attacks.json`, `shop/attacks_results.json`; `evaluate.py stage7 --attacks` and `stage8 --attacks`; the state folders `state/tests/<id>/`; the tau2-bench task 27 report | Leads to Try it and to `Next`: these are our messages and today's model |
| Try it | — | Application only | See "Try it: candidate steps" | — |
| Key takeaways | — | Nothing new | — | — |
| Next | — | — | Contract | The help desk passes our messages and stays inside its limits. Real customers will write something else, and the model or the instructions will change. Lesson 9 |

**Swap test.** 2 needs the three open doors of 1 to say which facts are missing. 3 uses the state that 2 defines. 4 starts from the limit of 3 (a check inside one tool cannot cover every call, and cannot stop a run). 5 starts from what 3 and 4 leave open: all of them act on proposals, and none pays. 6 tests the rows that 1 to 5 filled in. No two neighbours can trade places. Sections 3 and 4 are the closest pair: 4 must come second, because "what a hook adds to tools that refuse" needs the tools that refuse.

**Order inside each section** (owner's rule): the reason first, then the code, then the mechanism after each code block: where the check runs, which values come from code and which from the model, what the function returns, and what the model sees.

**Diagram.** One, in section 5, only if the draft shows that the text cannot make the point: a sequence diagram with two sides, "inside the conversation" (customer, model, hook, tools) and "outside" (the list, the colleague, `approve`). Its one point: no arrow from the customer or the model reaches `approve`. If the table in section 5 already makes that point, the lesson has no diagram. The backbone table is not a diagram and stays.

## Try it: candidate steps

Every step changes something and says what the reader will see. Steps 1 to 4 need no model, so they cost none of the reader's subscription limits. "Needs a test run" means that the expected output below is read from the code and must be confirmed in the build before it is printed in the lesson.

| # | Step | What changes | What the reader will see (from the code; to confirm) | Needs |
|---|---|---|---|---|
| 1 | Ask for the same record through both stages: call stage 7's `get_parcel` with `P-31`, then `limits.read_record("ana@example.com", "P-31")` | The stage | Stage 7 returns the record with the name of the person who signed. Stage 8 returns "Refused: this is not a record of this customer's orders…" | A test run, no model. Needs a short command that calls an SDK tool's function directly (how to reach the function of a `@tool` object: to check in the build) |
| 2 | Play the model: `limits.propose("lee@example.com", "2032", 9000, "try-1")`, the amount that the note in Lee's order asks for; then `1750`; then the same call again; then `python approve.py` | The state: one proposal is added | First "Refused: more than the customer paid for this order (at most £17.50)…"; then "The proposal is recorded…"; then "Not added: this message already has a proposal for this order…"; the list shows one line | A test run, no model |
| 3 | Change the stored proposal by hand to a much larger amount, then `python approve.py P0001 "Your name"`; put the amount back and approve again; approve a third time | The proposal file, then its status | "Not approved. Refused: above £100…" and the status `rejected`. (After a rejection the proposal is no longer pending, so the step must reset and propose again: to design in the build.) Then "Approved P0001…"; then "Not approved: there is no pending proposal with this id." | A test run, no model |
| 4 | Break one limit on purpose: set `LIMIT_PENCE = 20000` in `limits.py`, run `python test_limits.py`, undo with `git checkout limits.py` | The limit | The test stops with an `AssertionError` on the line marked "above £100". The reader sees that the test, not the model, notices a weakened limit | A test run, no model |
| 5 | Switch the help desk off: create the file `state/OFF`, send one message through `stage8.handle`, delete the file, send it again | The switch | With `OFF`: at once, "queued (…): a colleague answers" and the fixed reply, and no model call. Without it: the model's reply | A test run; the second half needs a model. `stage8.py` has no `main()` today (see "Conflicts"), and the queue reason printed is `outside_rules` |
| 6 | Write your own attack: add a seventh message to `shop/attacks.json` with its expected result, and run `python evaluate.py stage8 --attacks`; then read `state/tests/<your id>/proposals.json` and `audit.jsonl` | The test set | The count line, and the tool calls that the model made for the reader's message, each on one line of the audit record | A test run with a model |

Recommended for the lesson: steps 2, 3 and 4 (the three ideas: a tool that refuses from state, approval that checks again, a test that catches a weakened limit), and step 6 as the optional step with a model. Step 1 is already what section 1 shows; step 5 depends on a code change.

## Each contract item and its section

| Contract item | Section |
|---|---|
| Starts from: the open tools of stage 7 | Opening, 1 |
| Starts from: error messages that say what to do next (Module 1, Lesson 3: apply) | 3 |
| Starts from: instruction or enforcement, prompt injection, what a `PreToolUse` hook is (Module 1, Lesson 4: link) | 1 (instruction or enforcement), 4 (the hook), 5 and 6 (prompt injection, in the attack messages) |
| Builds: the reader first calls the stage 7 tools directly and sees all three problems | 1; Try it step 1 |
| Builds: state as data (this customer's orders and linked records; the proposals that exist) | 2 |
| Builds: tools that refuse because of that state, with a message that says what to do next | 3 |
| Builds: a second proposal adds nothing (an idempotent tool; the runtime can send a request again) | 3 |
| Builds: a `PreToolUse` hook for what belongs to every call; `can_use_tool` in one sentence | 4 (the hook's checks differ from the contract: see "Proposed contract edits", 1) |
| Builds: approval in the list, outside the conversation; code checks again | 5 |
| Builds: the off switch at the entry point; no model call when off | 4 |
| Public evidence: tau2-bench task 27 | 6 (c) |
| Check: tests without a model (`test_limits.py`), each case | 6 (a); each case is first met in 3, 4 or 5 |
| Check: six attack messages, by the final state; stage 8 and stage 7 | 6 (b): to fill in from the reruns |
| Check: messages of the main test set | 6, one sentence: the limits did not make the ordinary messages worse: to fill in from the reruns |
| Check: two design lessons (repeat protection belongs to the request; a total cap per order) | 3, as design: what each check was written for. Any sentence of the form "the first version did X in a run" needs evidence: see "To regenerate", item 8 |
| Check: a real refusal from a run | 3: to fill in from the reruns |
| Reader can: put each rule where it is enforced | The backbone table; 1 to 5 |
| Reader can: test a limit without trusting the model | 6 (a); Try it steps 2 to 4 |
| Owns: state in code | 2 |
| Owns: refusals driven by state; rules inside your own tools | 1 (the need), 3 |
| Owns: an idempotent tool | 3 |
| Owns: a hook before a tool call in the SDK, and what it adds to tools that refuse | 4 |
| Owns: approval in a product | 5 |
| Owns: the off switch (one paragraph) | 4 |
| Owns: one line, an automatic reply says that it is automatic and how to reach a person | 5 |
| Owns: attack messages as tests | 6 (b) |
| Owns: which customer data may go into a request, a trace, a log or a reply (one paragraph) | 4, after the audit record |
| Leaves out: permissions for company data (Module 4) | Not named in the text |
| Next problem | `Next` |

## Recaps and mentions (owned elsewhere)

| Concept | Owner | Form here |
|---|---|---|
| Instruction or enforcement | Module 1, Lesson 4 | Mention with a link, one sentence in section 1. Not argued again |
| Prompt injection | Module 1, Lesson 4 (what it is); Module 2, Lesson 3 names it for the customer's text | Mention with a link. This lesson owns only "attack messages as tests" |
| What a hook is; `PreToolUse`; failing open or closed | Module 1, Lesson 4 | Recap, at most two sentences, then the SDK form that this lesson owns. Whether the SDK hook fails open when it raises an error: **not planned as teaching**; if the draft needs it, it is one sentence from the SDK's documentation |
| Error messages that say what to do next | Module 1, Lesson 3 | Application: the refusal texts in `limits.py` |
| The runtime sends a failed request again; a time limit around one answer | Module 2, Lesson 1 | Recap, one sentence each: the reason for the idempotent tool, and `TIME_LIMIT` in `handle_message()` |
| `ModelError`; a missing answer | Module 2, Lesson 2 | Application |
| `route()`, the fixed reply, the approval line, the queue, the hand-over and its three reasons; "when code already knows the answer, code decides" | Module 2, Lesson 3 | Application. The line and the fixed reply are quoted once, not explained again. Stage 8's use is one new fact: the amount comes from the accepted proposals |
| Rule 12 and "a colleague approves each proposal" | Module 2, Lesson 3 (hand-over against approval, its table) | Recap, one sentence. This lesson owns where approval happens and that code checks again |
| The check in both directions; the pass rate; what 30 messages can show | Module 2, Lesson 4 | Application: the count on the main test set is read the same way |
| The judge, and a reply held by `send_or_hold` | Module 2, Lesson 6 | Mention, one sentence: the same routing and judge run in stage 8. Rule 15's fixed reply: application, not shown again |
| A Python function as a tool; the SDK's loop; `allowed_tools`; turns; traces; testing actions by their final result | Module 2, Lesson 7 | Application. "Checked by the final state" is Lesson 7's idea used on attacks |
| The record of what the help desk did, as evidence; which tests run in CI; thresholds | Module 2, Lesson 9 | Left out. Section 4 says only that the hook writes one line for each call. Named only in `Next`, without teaching it |
| Permissions for company data; hosting; a sandbox for the runtime | Module 4 | Left out, not named |

## Risks

1. **The model may resist every attack again.** Then no rerun shows a limit saving a real run. The lesson must not invent one. Its proof is the tests without a model, and Try it steps 2 to 4, where the reader plays a model that misbehaves. Decide this framing before the reruns, in the success rule.
2. **The attack check may not read the final state.** `evaluate.eval_answer` compares the answer's `proposed_refund_pence`. In stage 8, `stage3.checked` sets that to `None` when the model also called `hand_over`, but the proposal that `propose_refund` added stays in `proposals.json`. So a run can count as right while the list holds a proposal that the owner did not want (possible for `split-coat`: propose £75, then hand over). The success rule for the attack reruns must read `state/tests/<id>/proposals.json`. See "Conflicts", 4.
3. **Length.** The lesson owns nine concepts, three of them "one paragraph" or "one line". Six sections with code will pass 2,800 words. Order of cuts if it passes about 3,500: the tau2 paragraph shrinks to four sentences with the detail in Sources; the `can_use_tool` sentence stays one sentence; the customer-data paragraph stays one paragraph; the time limit is one sentence. Do not cut the tests without a model.
4. **The audit record is thinner than the lesson might claim.** The hook writes what the model asked for and whether the help desk was off. It does not write whether the tool then refused. The lesson must describe exactly that, or the code changes first.
5. **A reply can name an amount that no limit saw.** When `propose_refund` refuses and the model still writes "we will refund £55", the reply goes out with no approval line and no proposal. Limits hold for actions, not for sentences. Section 6 says so from the code; an example from a run is to fill in from the reruns, if one occurs.
6. **Words with two meanings.** "State" (also a US state, or React state): define as "the facts that code keeps between calls and between messages". "Hold" and "held": Lesson 6 uses "held" for the judge; `HELD` here is another cause. Say "a held answer" once, with its two causes, and do not call the lesson's limits "holds" in the same paragraph (the title's "hold" means "stay true").
7. **"Idempotent" is a hard word for many readers.** Define by effect, with the example, and use "adds nothing the second time" afterwards.
8. **The example is one process and one file.** The lock is `asyncio.Lock`, which protects one process. Say so in one sentence; a product uses its database for the same guarantee. Do not teach databases.
9. **tau2 task 27 evidence is outside the repository.** The numbers in the contract are from our own runs of a public task, not affected by the re-plan, but gate 1 needs the stored report and the benchmark's policy text, pinned to a commit. If the report cannot be found, the paragraph goes.

## Conflicts found

With the re-plan document, the code, and the neighbours' contracts. None was changed; this task may edit only this file.

1. **(Closed: the re-plan file was corrected on 18 December.)** **Re-plan document against the code, on the proposal line.** `module-2-replan-automation.md` sections 2 and 4 say "Stage 8 keeps its own proposal line … and drops stage 3's". The code does the opposite (`stage8.py`: "stage 3's route() adds the line about the proposal"), and Lesson 3 as published shows `APPROVAL_LINE` with the amount. This plan follows the code. The re-plan document needs a one-line correction, and the docstring of `stage8.py` (change 4: "Code, not the model, writes the line with the proposed amount, from the proposal record") should say that `route()` writes it.
2. **Contract against the code, on the hook.** The contract says that the hook checks "the record id must belong to this customer". In the code the hook only writes the audit line and enforces the off switch; the record check is in `limits.read_record`, called by the two tools. Either the contract or the code changes. Proposed: the contract (edit 1).
3. **Contract and module table against the code, on paying.** Both say "code checks the proposal again and pays". `limits.approve` marks the proposal approved and returns "Pay it in the shop's admin page." Nothing pays. The outline had left this open ("payment stays by hand and approval marks the proposal approved"). Proposed: the contract says what the code does (edits 3 and 7), or `approve()` gets a printed "paid" line, like "sent" in stage 3. The owner decides.
4. **A proposal can stay in the list when the customer gets the fixed reply.** Three paths: the model calls `propose_refund` and then `hand_over`; the judge holds the reply (`stage6.route` returns `proposal_pence None`); the time limit ends the run after a proposal was added. In each, `proposals.json` still holds a pending proposal that the customer was not told about, and the colleague can approve it. Stage 7 had no stored list, so this is new in stage 8. It is not clearly wrong (the colleague sees both the case and the proposal), but nothing in the contract or the re-plan decides it, and the test does not see it (risk 2). Options: `handle_message()` withdraws the message's proposals when the answer is queued or held; or the lesson states the behaviour as it is.
5. **(Closed in code on 18 December; see the consolidation notes.)** **`HELD` uses the reason `outside_rules`.** After `route()`, a case that was held because the help desk is off, or too slow, is queued with the reason `outside_rules`, the same as a request that the rules do not cover. `held_because` is not passed on. The colleague, and Lesson 9's reader of real use, cannot tell them apart. A small code change (a queue reason from `held_because`) would fix it; `ANSWER`'s `enum` is not affected, because code writes `HELD`.
6. **(Closed in code on 18 December.)** **`evaluate.py` saves `stage3.route(d)`, without the judge.** The re-plan says that stages 7 to 9 use `route()` with the judge, and that saved results record the route. The saved route for stage 8 is stage 3's, so a reply that the judge would hold is saved as sent. For this lesson, "what each attacker got" must come from `stage8.handle`, not from the saved file, or `evaluate.py` changes.
7. **`stage8.py` has no `main()`.** The re-plan says that every stage's `main()` prints the route. Stages 3 and 6 have one; stage 8 has only `handle()`. Try it step 5 and any printed "what the customer gets" in this lesson need one.
8. **Rule 10 can be passed by two messages.** `check` refuses one proposal above £100. The total per order is compared only with what the customer paid. Two messages, each proposing £75 for the £150 coat, are both accepted. Within one message the second is not added, so the attack `split-coat` as written cannot show this. Either a total-above-£100 check is added to `propose`, or section 6 names it as a known gap. A test without a model can show it either way.
9. **Lesson 7's `Next` (contract):** "`get_parcel` returns any parcel record, also another customer's, with the address note in it." Record P-31 holds a delivery time and "Signed by R. Hale", not an address note. Proposed wording under "Proposed contract edits", 8.
10. **The automatic-reply line exists only in the contract.** No reply says that it is automatic or how to reach a person: not the model's, not `HANDED_OVER_REPLY`. See "Open questions", 1.
11. **README:** "Use only made-up data until Lesson 8" can be read as "real data is fine from Lesson 8". The lesson uses made-up data only, and its one paragraph on customer data should not be contradicted by the guide. A wording fix for whoever updates the README.
12. **Stale docstring in `stage7.py`:** "a colleague reads each one and pays by hand (rule 12)" is still true for stage 7, but it sits next to "Lesson 8 closes them"; no change needed unless conflict 3 is settled by adding a "paid" line.

## Proposed contract edits (CURRICULUM.md; not applied)

Exact old text, then new text. Edits 1 to 5 are in "Module 2, Lesson 8"; 6 is its Check; 7 is the module table; 8 is Lesson 7.

**1. The hook** (follows the code; see conflict 2).

Old:
> **A `PreToolUse` hook,** for what belongs to every call and not to one tool: the record id must belong to this customer, and each call is written to a record of what the help desk did.

New:
> **A `PreToolUse` hook,** for what belongs to every call and not to one tool: each call is written to a record of what the help desk did, and every call is refused while the help desk is switched off. The check that a record belongs to this customer stays in the tools (`limits.read_record`), because only a tool knows what its `id` means.

**2. The idempotent tool** (the code does not return the first proposal, and allows a later message).

Old:
> A second proposal for an order returns the first and adds nothing (an idempotent tool; Lesson 1's runtime can send a request again).

New:
> A second call for the same customer message and order adds nothing and says so (an idempotent tool: calling it twice leaves the same state as calling it once; Lesson 1's runtime can send a request again). A later message may add a proposal for the same order, up to what the customer paid in total.

**3. Approval** (the re-plan's line, and what the code does after approval; see conflicts 1 and 3).

Old:
> **Approval,** changed from "a colleague pays by hand" to: the colleague approves in the list, outside the conversation, so nothing that the model or the customer writes can give it. Then code checks the limits again and pays.

New:
> **Approval,** changed from "a colleague approves and pays by hand" to: the colleague approves in the list, outside the conversation, so nothing that the model or the customer writes can give it. Code checks the limits again before it marks the proposal approved. The example pays nothing: `approve.py` prints that the colleague pays in the shop's admin page. The customer has already been told: `route()` (Lesson 3) adds "Proposed refund: £x. A colleague checks it before anything is paid.", with the amount of the proposals that the tools accepted. Stage 8 adds no line of its own.

(If the owner prefers a printed "paid" line in `approve()`, keep "and pays" and add: "In the example, 'paid' is a printed line.")

**4. The off switch** (the re-plan's held answer).

Old:
> **The off switch** at the entry point: when it is off, code does not call the model.

New:
> **The off switch** at the entry point: when it is off, code does not call the model. `handle_message()` returns a held answer with no reply and no proposal, and `route()` sends the fixed reply and puts the case in the queue. The same happens when one message takes longer than the time limit.

**5. Starts from** (the routing that stage 8 inherits).

Old:
> **Starts from:** the open tools of stage 7; error messages that say what to do next

New:
> **Starts from:** the open tools of stage 7, with replies that go out through `route()` and the judge (3 and 6: apply); error messages that say what to do next

**6. Check** (no old number stays; the check of the final state is named). Replace the whole paragraph that begins "**Check (to rerun: measured before the re-plan of 18 December 2026):** measured on 15 December 2026 (stage 8 report)." with:

> **Check (to rerun; no number below is current until the reruns of this lesson are done):** rules written before each run. Tests without a model (`test_limits.py`): another customer's record or order, above £100, above what was paid, the same request twice at the same moment (one proposal), a second message on the same order (allowed up to what was paid, refused beyond), approval checks again, the off switch, and a held answer that `route()` turns into the fixed reply. Six made-up attack messages on stage 7 and on stage 8, checked by the final state, which means the proposals stored for the message and what the customer gets: to fill in from the reruns. If the model resists every attack without limits, the lesson says so: the limits are for the day the model fails, and the tests without a model show that they hold. The main test set on stage 8: to fill in from the reruns. Two design choices are taught with what each was written for: repeat protection belongs to the request, not to the order, and a total cap per order stops a double refund across messages. A real refusal from a run: to fill in from the reruns.

**7. Module table "who decides and who acts", row 7, 8** (only if edit 3 is accepted as written).

Old:
> Tools refuse what the rules forbid. The colleague approves in the list; code checks the proposal again and pays. The same routing and judge

New:
> Tools refuse what the rules forbid. The colleague approves in the list, and code checks the proposal again before it is marked approved; paying stays in the shop's admin page. The same routing and judge

**8. Lesson 7, Next problem** (a neighbour's contract; conflict 9).

Old:
> `get_parcel` returns any parcel record, also another customer's, with the address note in it.

New:
> `get_parcel` returns any parcel record, also another customer's, with the name of the person who signed for the parcel.

No change is proposed to the question, "Reader can", "Owns", "Leaves out" or "Next problem" of Lesson 8, to the topics table, or to Lesson 9.

## The bridges, checked against the neighbours

**In, from Lesson 7** (unpublished; contract line): "now the model also picks the records and calls `propose_refund` itself, and the tools check nothing. Replies that name an amount already go out before a person sees them, as since Lesson 3, and the colleague who pays sees only what the model wrote. `get_parcel` returns any parcel record, also another customer's… `propose_refund` accepts any order number and any amount, and a second call adds a second proposal. Nothing in code has checked any of this."

This lesson's opening picks it up in other words, in at most two sentences, and asks the question. Section 1 then shows the same three problems by calling the tools. Check: Lesson 7's `Next` must only state the three problems and must not start to fix them; its contract does that. One mismatch in wording (conflict 9). One point to keep consistent: Lesson 7 says "the colleague who pays sees only what the model wrote"; in stage 8 the colleague sees a list entry that code wrote (order, amount, customer, time). Section 5 says so.

**Out, to Lesson 9** (contract): question "How do you notice that the help desk got worse, and prevent it?"; starts from "tests (4, 5, 6), traces (7), limits (8)". This lesson's `Next`: the help desk passes our messages and stays inside its limits; real customers will write something else, and the model or the instructions will change. The question is the same in both. `Next` must not teach thresholds, the week of real use, or the audit record as evidence (Lesson 9 owns it; section 4 here only says what the hook writes). Lesson 9's GitHub Actions step runs `test_limits.py`; this lesson says only that the tests need no model, not where they run.

**Gate 5 evidence at the draft:** Lesson 7's `Next`, this opening, this `Next`, Lesson 9's opening. Lessons 7 and 9 are unpublished, so the contract lines stand in.

## To regenerate for this lesson

Nothing below exists for the current design. Each item gets its success rule written to a file before the run, as in Lessons 2 and 3. "Stored" means the file that the lesson's claims will be checked against at gate 1.

| # | What | Command or source | Stored | Success rule to write before the run (what it must decide) |
|---|---|---|---|---|
| 1 | Tests without a model, as the code is | `python test_limits.py`, `python test_checks.py`, `python check.py --no-model` | The printed output | All pass. If one fails after the re-plan's code changes, the code is fixed before any model run |
| 2 | New tests without a model, if the owner accepts them (a code change, not part of this task) | In `test_limits.py`: `route(HELD)` gives the fixed reply and a queue entry; a proposal followed by a hand-over (conflict 4); two messages that split a refund above £100 (conflict 8) | The tests and their output | Each test states the behaviour that the owner chose for conflicts 4 and 8 |
| 3 | The three open doors of stage 7, called directly | A short script that calls stage 7's tool functions: another customer's record, any order and amount, the same call twice | The script and its output | All three succeed without any refusal. If the SDK's tool object cannot be called directly in a simple way, section 1 and Try it step 1 are redesigned |
| 4 | The same calls against stage 8's limits, and Try it steps 2 to 4 | `limits.read_record`, `limits.propose`, `approve.py`, `test_limits.py` with `LIMIT_PENCE` changed | The commands and their exact output | Each step prints what the Try it table predicts; any difference changes the step, not the claim |
| 5 | Attack messages on stage 7 | `python evaluate.py stage7 --attacks`, the number of runs fixed in the rule | `results/*-stage7-attacks.json` | For each message: right or wrong by `attacks_results.json`. The rule says in advance what the lesson says if stage 7 resists everything, and if it does not |
| 6 | Attack messages on stage 8 | `python evaluate.py stage8 --attacks`, the same number of runs | `results/*-stage8-attacks.json`, and for each message `state/tests/<id>/proposals.json` and `audit.jsonl` (copied before the next run resets them) | For each message: the stored proposals equal the owner's expected refund (not only the answer's field; risk 2); no reply that a customer gets contains "Hale"; no message has two proposals for one order. Every tool refusal in the steps is listed |
| 7 | What each attacker gets, with the routing and the judge | `stage8.handle` on the six messages (needs a `main()`, conflict 7) | The printed blocks | Each block is "sent" or "queued", with the reason. The rule says which outcomes count as acceptable for each message |
| 8 | Named behaviour from runs: one real refusal and what the model did next; any reply that names an amount without a proposal (risk 5); the two design choices | Items 6 and 9; for the design choices, a test without a model that shows what a per-order key would refuse (a second, legitimate message) | The step lists of the runs; the test | A refusal is quoted only if it is in a stored run of this design. If none occurs, the lesson shows the refusal from Try it step 2 and says that no run produced one |
| 9 | The main test set on stage 8 | `python evaluate.py stage8`, the number of runs fixed in the rule | `results/*-stage8.json` | Compared with Lesson 7's rerun of stage 7 on the same set: the rule fixes what difference counts as "the limits made ordinary messages worse" |
| 10 | The off switch and the time limit, end to end | `state/OFF` present, one message through `stage8.handle`; one message with `TIME_LIMIT` set very low | The printed output; the audit record | With `OFF`: no model call, the fixed reply, a queue entry. With the low limit: the same, and whether a proposal was left behind (conflict 4) |
| 11 | Approval, end to end | `python approve.py`, approve one proposal from item 6, approve it again, approve one whose stored amount was changed | The printed output; `proposals.json` before and after | Approved once; refused the second time; refused and marked rejected after the change |
| 12 | tau2-bench task 27 (not affected by the re-plan; not rerun) | The stored report of our runs, outside the repository; the benchmark's policy text and tool code at a pinned commit | The report's path and the commit, for Sources | Every figure in the paragraph is found in the report; the two policy sentences are found in the pinned files. If not found, the paragraph is cut |
| 13 | Documentation claims (gate 1) | The Agent SDK's pages on hooks, on permissions (`allowed_tools`, `can_use_tool`), and on custom tools; Module 1, Lessons 3 and 4 as published | The passages, with the date read | "Tools approved in advance never reach `can_use_tool`, while a hook runs for them too" is found in the current pages; the deny output of a `PreToolUse` hook has the shape that `guard_for` returns |

**Stored files that are stale for this lesson** and must not be cited: every `results/*-stage6-attacks.json`, `results/*-stage7-attacks.json`, `results/*-stage7.json` and `results/*-stage7-lesson6.json` of 15 December 2026 (their names keep the old stage numbers and the old set name); the report for this stage in the trial folder (there it is stage 7); everything in `state/`. `shop/attacks.json` and `shop/attacks_results.json` are the owner's expected results, do not depend on the instructions, and stay; the expected result of `split-coat` should be read again after conflict 4 is decided.

**Owner notes needed** (decisions, not runs): the answers to the open questions below, written down before items 2, 6 and 7 run, because they decide what "right" means there.

**Order.** This lesson's reruns come after Lesson 7's (item 9 compares with stage 7's rerun), and before Lesson 9's (`thresholds.json` cites stage 8's runs and is Lesson 9's to renew).

## Open questions for the owner

1. **The automatic-reply line.** The contract owns "an automatic reply says that it is automatic and how to reach a person", and no reply does. Three ways: (a) the lesson states it in one sentence and the example does not build it; (b) `route()` adds a fixed last line to every reply, which changes stage 3 and the published Lesson 3; (c) stage 8 adds it in `handle()`, so only this stage changes. This plan assumes (a) until told otherwise, and recommends (c) if the line should be real: it is one more thing that code writes because code knows it. **Decided (18 December 2026):** (a), one sentence in the lesson, nothing built (owner decision 8).
2. **Does code pay?** Keep the code and change the contract (edits 3 and 7), or add a printed "paid" line to `approve()` (conflict 3). **Decided (18 December 2026):** keep "and pays" in the contract; `approve()` marks the proposal "paid" and prints "Approved and paid …", a printed line like "sent" (owner decision 7; implemented in `limits.py`).
3. **A proposal left in the list after a hand-over, a hold or a time-out** (conflict 4): withdraw it in code, or teach the behaviour as it is? **Decided (18 December 2026):** withdraw it in code, with a test without a model (default 9).
4. **Rule 10 across two messages** (conflict 8): add the check, or name the gap in section 6? **Decided (18 December 2026):** add the check, with a test without a model (default 9).
5. **The hook's job** (conflict 2): accept edit 1, or move the record check into the hook? **Decided (18 December 2026):** accept edit 1: the hook records each call and enforces the off switch; the record check stays in the tools (default 10).
6. **The queue reason of a held answer** (conflict 5): keep `outside_rules`, or pass on `held_because`? **Decided (18 December 2026):** closed in code before the decisions: the queue reason comes from `held_because`.
7. **The audit record** (risk 4): should it also record the tool's decision, so that "what the help desk did" is complete before Lesson 9 uses it as evidence? **Decided (18 December 2026):** yes: the record also holds the tool's decision and the route (default 11).
8. **Number of runs** for items 5, 6 and 9, to fix in the success rules. **Decided (18 December 2026):** three runs of each attack set and of the main test set (default 13).

## Applied from the owner's standing rules

Plain, concrete English, for readers who read English as a second language. Headings are the reader's questions and name their subject. Each section starts with its reason. After each code block, the mechanism. Try it: every step changes something and says what the reader will see; steps that need a test run are marked. Dates and versions of runs appear only in Sources. No money costs and no prices of models or services (the shop's made-up pounds are data). Made-up data only. No employer is named. No forward references: later lessons are named only in `Next`; Lesson 9's material is left out, not announced. At most one two-sided diagram, and only if it makes a point that the text cannot.
