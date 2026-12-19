# Module 2, Lesson 7 — Facts up front, tools for the rest: section plan

Written on 18 December 2026, before the draft (RUNBOOK section 5, step 3), for the design of the re-plan of the same day ([module-2-replan-automation.md](module-2-replan-automation.md), version 2): the help desk sends its replies automatically from stage 3. The contract is "Module 2, Lesson 7 — Facts up front, tools for the rest" in [CURRICULUM.md](../CURRICULUM.md). The example is `examples/helpdesk/stage7.py` with `stage7_all.py`, `scale.py`, `evaluate.py`, `langfuse_eval.py`, and the data `shop/lesson7_messages.json`, `shop/lesson7_results.json`, `shop/records.json` and `shop/orders.json`.

**Nothing was run for this plan, and no source page was opened.** It describes what the code does and what each part was written for. Every measured number and every named failure in the lesson is marked **to fill in from the reruns**. The figures in the contract's Check are from 15 December 2026, before the re-plan, and are not used here as results.


## Renumbering notes (18 December 2026, after the split of Lesson 4)

These notes are newer than everything below, the consolidation notes included. Where they differ, these notes are right.

- **The split.** The owner split the unpublished Lesson 4 in two. Lesson 4, "Testing a feature that varies", builds the eval (`evaluate.py`) and measures stage 3. The new Lesson 5, "Showing that a change helped", builds stage 5 and owns the comparison of two stages, the runs with one change removed, the messages kept apart, and datasets and experiments in Langfuse. Module 2 has nine lessons. This lesson was Lesson 6 and is Lesson 7, with the same content.
- **Stage files follow lesson numbers.** `stage4.py` became `stage5.py`, `stage5.py` became `stage6.py` (the judge), `stage6.py` became `stage7.py` (the agent with tools), `stage6_all.py` became `stage7_all.py`, `stage7.py` became `stage8.py`, `stage8.py` became `stage9.py`. There is no `stage4.py`. `shop/lesson6_*` became `shop/lesson7_*`, the set flag `--lesson6` became `--lesson7`, and `later_checks` now start `from_stage` 6.
- **Eval functions are named `eval_*`** (RUNBOOK section 7): `eval_answer`, `eval_run`, `eval_route`, `eval_compare`, `eval_first_step` and `eval_record_first_step` in `evaluate.py`; `eval_experiment`, `eval_task`, `eval_right` and `eval_pass_rate` in `langfuse_eval.py` (the Langfuse score names stay `right` and `pass_rate`).
- **This plan was renumbered throughout.** Every lesson number, stage name, file name, set flag and eval function name below is the new one, also inside the quoted old and new contract text, so those quotes are no longer the exact old text. Not changed: the names of saved runs and trial files from before the renumbering (a file `…-stage4.json` is a run of what is now stage 5), the words "Lessons 4 to 8" for the plans that were read together under the old numbers, the file name `module-2-plans-4-8-summary.md`, and `module-2-outline.md`, which keeps its own numbering.
- **"Main test set"** is the plan's name for the 30 messages in `shop/messages.json`; the code calls the set `daily`.
- **The evidence (stage 3: v3, 18 December 2026; stage 5: v4, 19 December 2026, measured again after the rulings moved to the end of the reply's instructions; it replaces every earlier number of the old Lesson 4).** Success rules written before the runs. Main test set, two runs each: stage 3 right on 20 and 22 of 30, stage 5 on 27 and 27. Kept apart: stage 3 on 7 and 8 of 10, stage 5 on 10 and 10. Stage 5 with one change removed: without the first step's new sentence 27 and 27, without the code that sends all orders 27 and 27. Langfuse `pass_rate`: stage 3 0.800, stage 5 0.900 (on 18 December, with the v3 stage 5, the first stage 5 experiment scored 0.800 against a dataset that had not been uploaded again). Saved runs: `20261218-195711-stage3.json`, `20261219-000440-stage5.json`, `20261218-195943-stage3.json`, `20261219-000537-stage5.json`. In both stage 5 runs the same three messages are wrong: `long-angry` (a proposal of £9.00, no hand-over), `question-only` (a proposal of £29.80 for a question) and `bag-faulty` (an unneeded hand-over).
- **One more build item: apply RUNBOOK section 7 naming.** In `langfuse_eval.py`, `upload()` and `traces()` run only in tests: no product code imports them, so they get eval names like the rest of that file (the commands `python langfuse_eval.py upload` and `traces` may keep their words). In `stage7.py`, check each function that only `evaluate.py` or `scale.py` calls, and name it so; `write_answer()` and `handle()` are the product path. The lesson says in one sentence, where it first shows an eval function, that the product never calls it.

## Consolidation notes (18 December 2026, after the plans of Lessons 4 to 8 were read together)

These notes are newer than the text below. Where they differ, the notes are right. The owner's decisions are collected in [`module-2-plans-4-8-summary.md`](module-2-plans-4-8-summary.md).

**Words.** Answer (the model's output) and reply (what the customer gets), as in the published Lesson 3 and in this plan already.

**Closed by code changes made after this plan was written** (checked in the code on 18 December):

- **Detail 7, code request C3, conflict 1 (the saved route).** `evaluate.py` now routes each saved answer with `stage6.route()`, the judge at run time, from stage 6 on, saves a route also for a row with a model error, and prints "Sent" and "Queued or held". So a saved stage 7 run shows what each customer got, and run R7 can be read from the saved files of R2 without C1. Two things follow. Each `evaluate.py` run of stage 7 now makes one more model call for every reply that would be sent. And the medians that the run prints (tokens, seconds, turns) cover the agent's loop only, not the first call and not the judge; section 6 says which calls are counted.
- Still open: C1 (`stage7.py` has no `main()`), C2 (steps without the tool's result), C4 (the stored trace file).

**Contract edits.** Applied to `CURRICULUM.md`: edits 1, 2, 4 and 5, and edit 3 without its clause on what is stored when no rerun fails (open question 6; the contract says "the owner decides"). **Decided (18 December 2026):** the clause is now applied: if no rerun fails, a run with one lookup tool removed, labelled as such (owner decision 6). In edit 2, "such as the turn limit" became "whether the turn limit ends a run this way: to verify in the build" (test T1). Edit 6 is withdrawn: Lesson 6's `Next` now gives the design fact only, and this lesson's section 1 gives the count from run R1. The rule for R1 no longer has to serve Lesson 6's `Next`.

**The bridge to Lesson 8, settled on one record.** The contract's `Next` now reads: "`get_parcel` returns any parcel record, also another customer's, with the name of the person who signed for the parcel", which is record P-31 ("Signed by R. Hale"). Lesson 8's section 1 and its attack message use P-31, so both lessons name the same record. P-9 (the note about the neighbour) is not used in the `Next`. The `Next` also says "a second call adds its amount to the proposal", which is what stage 7 does (detail 4).

## Does the contract still fit?

**The question stays:** who should choose what to look up next, code or the model, and how do you build and measure both? The re-plan does not change it, the result ("Reader can") or the bridge. It changes three things around them:

1. **What happens to the agent's answer.** Stage 7 turns the tool calls into the same answer as stage 3 (`reply`, `proposed_refund_pence`, `hand_over`). `stage3.checked()` and stage 6's `route()` with the judge then handle it (`stage7.handle()` calls `stage6.handle()`). So a reply of the agent is sent, held by the judge, or queued, like every reply since Lesson 6. The contract's "Reader builds" does not say this yet (edit 2 below).
2. **The Check.** All its numbers are stale. Two of its sentences also state conclusions ("code that follows the links was as right and cheaper", "did not show tools winning"). These are results, so they wait for the reruns too (edit 3).
3. **The stored failing trace.** The contract names one failure (the faulty replacement and its amount). The reruns may not show it. The trace is chosen from the reruns by a rule written first (edit 3, and the regeneration list).

The `Next` was already reworded in CURRICULUM.md and fits the code (checked below).

Details that the draft must state more exactly than the contract. None changes the question, the result or the bridge.

1. **Stage 7 still makes a first call that is a fixed step.** `make_answer` calls `stage5.find_orders` first, so that rule 15's fixed reply still comes from code. Only then does the loop start. With `handle()`, the judge is one more call after it. So one message is: one call to read the message, the loop (several turns), one call of the judge.
2. **"All of this customer's orders" is new in stage 7.** Stages 5 and 6 send only the orders that the message names (or all of them when it names none). So the fixed steps of stage 6 differ from the agent in two ways: fewer orders, and no records. The fair comparison for "code or the model" is the agent against `stage7_all`, which differ in one way only: who fetches the records. The lesson says which comparison shows what.
3. **The baseline `stage7_all` is not without tools.** It has no lookup tools, but it keeps `propose_refund` and `hand_over`, and the SDK's loop runs it. Its lookups are fixed steps in code (`linked_records`); its actions are tool calls.
4. **`propose_refund` in stage 7 keeps no list.** It appends the call to `steps` and returns "The proposal is recorded." `make_answer` adds up the amounts of all calls, and `route()` puts that sum in the approval line. A second call therefore doubles the amount without any sign. The lesson describes this as it is; the contract's "adds a proposal to the list" means the printed approval list.
5. **A proposal together with a hand-over** is removed by `checked()`, as in stage 3. The steps still show the call.
6. **The turn limit.** `run_agent` sets `max_turns=10`. It raises `ModelError` when the result is missing or `is_error` is true, and `stage6.handle` then passes `None` to `route()`: the fixed reply, and the queue with the reason `error`. What the SDK returns exactly when the limit is reached (the `subtype`, and whether a `ClaudeSDKClient` session raises) is **to verify in the build**, with the documentation and one run (test T1).
7. **`evaluate.py` checks the answer, not the route.** It calls `stage.write_answer` and saves `stage3.route(d)`: the route of stage 3, without the judge. A required fact (`reply_must_contain`) is checked in the model's text. For a handed-over case the customer does not get that text; the colleague does. The lesson says "the model's text names 12 December", not "the reply to the customer". See "Conflicts" and code request C3.
8. **A step records the tool's name and input, not what the tool returned,** and not the model's text between the calls. To follow a run, the reader looks up each record in `records.json`. See code request C2.
9. **The inherited instructions still speak of orders only** ("Use only the orders that you are given", "`missing_fact`: you need a fact that the orders do not give"). `TOOLS_TEXT` adds the records after them. The lesson shows both texts and says that the second widens the first. Whether to reword is the owner's decision before the reruns (question 4).

## Sections

The running message is `repair-returned`: Dan sent his toaster from order 2025 for repair and asks where it is. The order's note names repair case R-21; R-21 names parcel P-35; P-35 holds the delivery date. The answer needs two lookups, and the second depends on what the first record says. The owner expects a reply with the date and no refund, so this reply is one that goes out without a person. `link-blanket` (Cara, order 2021, P-30 then P-31, a hand-over) is the second example, used where the route matters.

| Section | Question it answers | Owned concept | Code or data used | Why the next section follows |
|---|---|---|---|---|
| Opening | — | — | Lesson 6's `Next` | Recap in two sentences: replies go out, and the judge holds one that leaves a point unanswered. Dan asks where his toaster is; the answer is in a record that no step reads. Poses the question |
| 1. Why can the fixed steps not tell Dan where his toaster is? | What is missing, and who could fetch it? | Fixed steps or a loop: in fixed steps, code decides every lookup before the model writes; in a loop, the model asks for the next lookup after it has read the last one. One line on the word "workflow" (Anthropic's narrow sense: code decides the order), with a link to Module 1, Lesson 5 | Order 2025 with its note; `records.json` (R-21, P-35); what stage 6 answered on the 9 messages (run R1, to fill in) | The record must reach the model. The smallest change keeps code in charge: code fetches it |
| 2. How far can code go by fetching the records itself? | Can code follow the links, and what does that cost? | Facts up front: code sends everything that the model might need. Its two limits, stated as design: it sends every linked record whether this message needs it or not, and it finds only links that code can recognise | `linked_records()` and the added part of the prompt in `stage7.py`; `order_prompt()` (all of this customer's orders) | Code can follow a link only when it knows the link's form in advance. The other way is to let the model ask for a record when it sees that it needs one. For that, the model needs a tool |
| 3. How does a Python function become a tool? | What do I write so that the model can ask for a record? | A Python function as a tool: name, description, input schema, the function, the result's form. Facts up front or by tools, as one design (Anthropic's hybrid strategy): the orders up front, because a customer has few and every reply needs them; the records by tools | `make_tools()` in `stage7.py` (`get_parcel`, `propose_refund`, `hand_over`), `ID`, `PROPOSAL`, `HAND_OVER`, `TOOLS_TEXT` | The functions exist, but nothing calls them yet. Who calls them, how often, and when does it end? |
| 4. What does your code control while the model chooses? | Who runs the loop, and which decisions stay with code? | What code controls in the SDK's loop: which tools exist and are approved, the turn limit, the result that says why the run stopped, and what code does then | `run_agent()`; the options `mcp_servers`, `allowed_tools`, `max_turns`, `env`; one two-sided diagram (see below) | The run has ended, and the model's last text is not the whole outcome: it also called tools. What does code do with that, and how do you test it? |
| 5. What does code do with what the agent did, and how do you test it? | How do tool calls become a reply that is sent or queued, and what does a test compare? | Testing actions by their final result: the test compares the proposal, the hand-over with its reason (as since Lesson 4) and a required fact, not the order of the steps. Application only: `checked()`, `route()`, the judge | The second half of `make_answer()`; `stage7.handle()`; `eval_answer()` in `evaluate.py`; `lesson7_results.json` | There are now two designs that read the records, and one test for both. Which is right more often, and what does each use? |
| 6. Which design is right more often, and what does each one use? | What did the runs show? | Measuring fixed steps against a loop; tokens of facts sent up front against tools; turns; when tools pay off. The tau2-bench box | Runs R1 to R7 (all to fill in); `scale.py`; the tau2-bench report (not rerun) | The count says which messages were wrong, not where a run went wrong. A run of an agent has several steps |
| 7. How do you find the step that went wrong? | What is a trace, and how do you read one? | Traces: the stored steps of one run; reading a failing run step by step; the same steps in Langfuse | The stored failing run (R8); `langfuse_eval.py traces`; the `steps` in a saved result | Leads to Try it and `Next`: the reader has seen every call that the model made, and no code checked any of them |
| Try it | — | Application only | See "Try it" below | — |
| Key takeaways | — | Nothing new | — | — |
| Next | — | — | Contract | The model picks the records and calls `propose_refund` itself, and the tools check nothing. Lesson 8 |

**Swap test.** 2 needs the missing record of 1. 3 starts from the limit of 2 (code must know a link's form in advance). 4 runs the tools that 3 defines. 5 starts from what a finished run of 4 leaves behind: text and tool calls. 6 uses the test of 5 on the designs of 2 and 3. 7 needs a failing run from 6. No two neighbours can trade places.

**Seven teaching sections** is one more than the runbook's guide. Sections 4 and 5 could be merged, but then one section would answer two questions (control of the loop; testing actions). If the draft is over about 3,500 words, the contract already says what goes: the tau2-bench box moves to the README and the tool-search note is dropped. Traces stay.

### What each section says, reason first

**1. Why can the fixed steps not tell Dan where his toaster is?** Reason: a model can answer only from what is in the request, and code chose the request's content before it knew what the message needs. The section shows order 2025 as stage 6 sends it (the note names R-21), then R-21 and P-35 from `records.json`. It reports what stage 6 did on the nine messages (R1). Then the choice: code fetches more, or the model asks. After the data block, the mechanism: the note is text; it holds the id of another record; that record holds the id of a third.

**2. How far can code go by fetching the records itself?** Reason: try the simpler design first; code that you can read and test is easier to trust than a model's choice. Code block: `linked_records()` and the line that adds the records to the prompt. Mechanism after it: the list `todo` starts with the notes of the orders; the regular expression finds ids of the form `P-…` and `R-…`; each found record is added and searched again, so a chain is followed to its end; the result goes into the prompt under its own label. Limits, as design: every linked record is sent for every message; the expression is the only definition of a link. No result is claimed here.

**3. How does a Python function become a tool?** Reason: the model can ask only for what it has been told exists, so each tool is a description for the model and a function for code. Code block: `ID` and `get_parcel` from `make_tools()`, then `propose_refund` and `hand_over` more briefly. Mechanism: `@tool(name, description, schema)` gives the model the name, the sentence and the input form; the function gets `args` as a dictionary that fits the schema; the function appends the call to `steps` and returns its result as a list of text blocks; a missing record returns "not found" as text, not an exception. Then `TOOLS_TEXT`: the instructions say when a record may be needed and that a record can name another. Application of Module 1, Lesson 3's table (name, input with an example, result, error), without repeating it. One warning sentence, in place: `get_parcel` returns whichever record the id names and does not check whose it is, so stage 7 must run on made-up data only. Short notes here: the raw shape of a tool call and its result ("not run in this course", with a link); the name `mcp__shop__get_parcel`.

**4. What does your code control while the model chooses?** Reason: the model chooses the next step, but it can only choose among what code offers, and code decides when to stop waiting. Code block: `run_agent()`. Mechanism, option by option: `tools=[]` still removes Claude Code's own tools (Lesson 1); `create_sdk_mcp_server` serves the four functions from inside the program; `allowed_tools` approves them in advance, so no permission question is asked; `max_turns=10` ends a run that keeps asking; `ENABLE_TOOL_SEARCH=false`, because with four tools loading all of them is simpler. Then the loop itself, as a recap of Module 1, Lesson 1 in one sentence, and what the SDK does in it: it sends the request, runs the function when the model asks, adds the result, and sends again. Then the end: `ResultMessage` says how the run ended; on an error result `run_agent` raises `ModelError`, and the caller sends the fixed reply and queues the case with the reason `error` (application of Lessons 2 and 3). The exact result at the turn limit is to fill in from T1. One paragraph: loop, tools and hooks exist under other names in other agent frameworks.

**5. What does code do with what the agent did, and how do you test it?** Reason: the customer gets one reply and the colleague gets one proposal or one case, however many steps the model took, so code reduces the run to the same answer as before and the test compares that. Code block: the second half of `make_answer()` and `handle()`. Mechanism: the reply is the model's last text; the proposal is the sum of the amounts of all `propose_refund` calls; the hand-over is the reason of the last `hand_over` call; `checked()` removes a proposal from a handed-over answer; `route()` with the judge sends, holds or queues (two sentences of recap, no second explanation). Then the test: `eval_answer()`, unchanged from Lesson 4, compares the proposal, the hand-over with its reason, and the required fact in the model's text. The reason comparison is not new here: Lesson 4 already makes it for every set. What is new is that the required fact comes from a record. `eval_answer()` does not compare the steps: two right runs can read the records in a different order, and a run can read a record that it did not need. What the test therefore cannot see is named: a wasted lookup, a record of another customer that was read, and a difference between the amount in the model's sentence and the amount in the tool call.

**6. Which design is right more often, and what does each one use?** Reason: a design is chosen from a measurement made under a rule written first, not from which design is newer. Content, all to fill in: the table of the three designs (right of 27; right of 18 on the six messages that need a record); input tokens, turns and seconds per message for the agent and for `stage7_all`; stage 7 on the 30 messages of the main test set; wrong actions seen in the steps; how many of the agent's replies were sent, held and queued; the scale check. The text is written from the results. Two things are fixed in advance: the lesson reports the result also when it does not favour tools, and it states the reason tools exist (code cannot predict the next lookup) as a reason, and as a finding only if a run shows it. The quote from *Building effective agents* is checked against the page at draft time. **The box:** the tau2-bench retail comparison of 15 December 2026, which the re-plan does not touch (it uses tau2's own tools and policy, not stage 3's instructions): its three pass counts and its limits, as in the contract.

**7. How do you find the step that went wrong?** Reason: when an agent is wrong, the final answer shows that something failed, and only the steps show where. Definition of a trace in place: the record of one run, step by step: each tool call with its input, what came back, and the final answer. Data block: the stored failing run (R8). The text walks through it: which records the model read, which it did not, what it did next, and the first step that a correct run would not have taken. Then the same run in Langfuse (`langfuse_eval.py traces stage7 --lesson7`), in one short paragraph, with the two limits from the README: the steps are sent after the run and carry no times, so they are numbered. Plain files stay the first way.

### The diagram

One sequence diagram in section 4, two sides: "Your code (the SDK runs the loop)" and "Model". The customer's message starts it. Arrows: code sends the message and the orders; the model asks for R-21; code runs `get_repair` and returns the record; the model asks for P-35; code returns it; the model writes the reply; a note on the code side: `checked()`, the judge, `route()`. Its point: every arrow from the model is a request, code carries out each one, and only the order of the requests is the model's. **Drop it if** the list under `run_agent()` already makes this plain in the draft; Lesson 3's diagram already shows the two sides for fixed steps.

### Try it: candidate steps

Every step changes one thing and says what the reader will see. All three need a test run before they are written; a step that does not show its point in the test is dropped, as in Lesson 3. Steps 1 and 2 need a way to run one message of stage 7 with its steps and its route printed (code request C1).

| Step | What the reader changes | What it shows | What the reader will see | Test |
|---|---|---|---|---|
| 1. The turn limit | `max_turns=10` to `max_turns=2` in `run_agent`, then run `repair-returned` and one message that needs no record | Code, not the model, decides how long a run may go on; a run that is cut off is not a reply | To fill in from T1. By design: the message that needs two lookups cannot finish, the result is an error, and the block shows the fixed reply and `queued (error)`; the other message is not affected | T1, needed |
| 2. A link that code cannot recognise | In `shop/records.json`, write the link in R-21 in another form (for example "returned as parcel number 35 (P series)"), then run `repair-returned` with both designs | The limit of section 2: code follows only the links whose form it knows. Whether the model does better is the open point | To fill in from T2. By design: `stage7_all` no longer sends P-35. What the agent does is not known before the run | T2, needed. Drop the step if the agent fails too in most runs; then section 6 says so |
| 3. Find the wrong step in your own run | After step 1 or 2, open the newest file in `results/` and read the `steps` of the failed message | The skill of section 7 on a failure that the reader caused and therefore understands | The step list of that run, and the first step after which a right answer was no longer possible. To fill in from T1 and T2 | Uses T1 and T2 |

Not proposed: a step that only reads the stored trace (section 7 does that as a worked example, and the step would change nothing); a step that calls the tools directly with another customer's record (Lesson 8's contract starts with exactly that).

## Each contract item and its section

| Contract item | Section |
|---|---|
| Question: who should choose what to look up next, code or the model | 1 (the choice), 2 and 3 (the two answers), 6 (the measurement) |
| Question: how do you build and measure both | 2, 3, 4 (build), 5, 6 (measure) |
| Starts from: tested fixed steps (2 to 6) | Opening, 1 |
| Starts from: the agentic loop and why it stops (M1 L1) | 4, recap |
| Starts from: what MCP is, tool design (M1 L3) | 3, application |
| Starts from: the word "workflow" (M1 L5) | 1, one line |
| Builds: all of this customer's orders in the first message | 2 (`order_prompt`), 3 (why the orders are up front) |
| Builds: four tools; `get_parcel`, `get_repair` read one record by id | 3 |
| Builds: `propose_refund` records a proposal and pays nothing; `hand_over` records a hand-over | 3 (the tools), 5 (what code makes of the calls) |
| Builds: no search tool | 3, one sentence |
| Builds: the SDK runs the loop | 4 |
| Builds: the steps saved to a file and sent to Langfuse as a trace | 5 (`steps`), 7 |
| Builds: tests check the final result, not the order of the steps | 5 |
| Re-plan: the same `route()` and judge | 5, application; 6 (sent, held, queued) |
| Check: three designs on the 9 messages, reason and record fact checked | 6 |
| Check: tokens and turns | 6 |
| Check: 30 messages of the main test set | 6 |
| Check: no second proposal (as a count of wrong actions) | 6 |
| Check: the scale check | 6 |
| Check: honest statement of what the shop shows and does not show | 6 |
| Check: required facts changed after the run | Not carried over: the facts are fixed before the reruns (question 3). If one is changed afterwards, section 6 and the README say so |
| Check: one stored failing run; the reader names the wrong step | 7; Try it step 3 on the reader's own run |
| Reader can: build an agent with tools | 3, 4 |
| Reader can: say what their code controls in the loop | 4 |
| Reader can: find the step that went wrong | 7, Try it step 3 |
| Reader can: test what the agent did | 5 |
| Owns: a Python function as a tool | 3 |
| Owns: what code controls in the SDK's loop | 4 |
| Owns: facts up front or by tools (hybrid strategy) | 2 (up front), 3 (by tools, and the mix) |
| Owns: fixed steps or a loop | 1 (defined), 6 (measured) |
| Owns: traces | 7 |
| Owns: testing actions by their final result | 5 |
| Short note: raw shape of a tool call | 3 |
| Short note: the SDK's MCP server inside the program, `mcp__shop__get_parcel` | 3 (name), 4 (`create_sdk_mcp_server`) |
| Short note: tool search, `ENABLE_TOOL_SEARCH=false` | 4, one sentence |
| Short note: other agent frameworks | 4, one paragraph |
| Box: tau2-bench retail comparison | 6 |
| Leaves out: limits (8) | One warning sentence in 3; otherwise only `Next` |
| Leaves out: your own loop on the raw API, memory, several agents (Module 3) | Not named, except the raw shape note |
| Topics table: tokens of facts sent up front against tools | 6 |
| Next problem | `Next` |

## Recaps and mentions (owned elsewhere)

| Concept | Owner | Form here |
|---|---|---|
| The agentic loop; that stopping is not success | Module 1, Lesson 1 | Recap, one sentence, with a link (section 4) |
| A tool call | Module 1, Lesson 1; first used in Module 2, Lesson 2 | Application |
| Tool design: name, input, result, error | Module 1, Lesson 3 | Application to `get_parcel`, with a link; the table is not repeated |
| MCP and an MCP server | Module 1, Lesson 3 | Mention: the SDK serves the functions from a server inside the program |
| "Workflow" | Module 1, Lesson 5 | Mention, one line with a link: Anthropic's narrow sense is our "fixed steps" |
| Instruction or enforcement | Module 1, Lesson 4 | Not argued. The warning in section 3 states a fact about the tool |
| The options that keep the reader's setup out | Module 2, Lesson 1 | Application: "the same options as before", then only the new ones |
| A turn; `max_turns` | Module 2, Lesson 1 (one line) | Taught here in full, as the contract says; Lesson 1's line is the recap |
| Token counts in a result; the three input numbers | Module 2, Lesson 1 | Application: `usage_of` adds the three; one sentence |
| `ModelError`; `is_error` before any text | Module 2, Lessons 1 and 2 | Application |
| A form checked by the runtime (JSON Schema) | Module 2, Lesson 2 | Application: a tool's input schema is such a form |
| The hand-over and its three reasons; `checked()` | Module 2, Lesson 3 | Application |
| `route()`: sent or queued, the fixed reply, the approval line; when code knows the answer, code decides | Module 2, Lesson 3 | Recap, two sentences, in section 5 |
| Rule 12: a refund is a proposal | Module 2, Lesson 3 | Application: `propose_refund` pays nothing |
| Checks in code; the hand-over checked in both directions; what 30 cases can show; the owner's results | Module 2, Lesson 4 | Application: the same `eval_answer()`, which already compares the reason; only the required fact from a record is new |
| Rule 13 (goods without an order number); rule 14 | Module 2, Lessons 4 and 5 (the owner's rulings: 4; added to the instructions in stage 5: 5) | Application, by number |
| Rule 15 and its fixed reply; the judge; a held reply | Module 2, Lesson 6 | Application: "as in stage 6", one sentence each |
| A rule written before the run; one change at a time | Module 1, Lesson 7 | Application, with a link |
| Tools that refuse; state; a repeated call that adds nothing; hooks; approval in the list | Module 2, Lesson 8 | Left out. Named only in `Next`, as problems, not as solutions |
| Which customer data may go into a trace | Module 2, Lesson 8 | Left out. Section 7 repeats only "made-up data" |
| Reading a sample of real use; thresholds | Module 2, Lesson 9 | Left out |
| Searching documents; your own loop; several agents | Module 3 | Left out |

## The bridges, checked against the neighbours

**In, from Lesson 6.** Its contract's `Next`: replies go out, and the judge holds those that leave a point unanswered; six of the Lesson 7 messages fail with the fixed steps, because their answer is in parcel and repair records that no step reads; some records point to another record; code could fetch every linked record, or the model could choose; which, and when? The opening picks this up with Dan's toaster and asks the contract's question. The question is the same in other words. One point to settle: "six … fail" is a result of run R1 and is stale (edit 6, for Lesson 6's plan).

**Out, to Lesson 8.** The `Next` in CURRICULUM.md, checked against `stage7.py`:

| Sentence in `Next` | In the code |
|---|---|
| The model picks the records and calls `propose_refund` itself | `make_tools`, `TOOLS_TEXT` |
| The tools check nothing | `get_parcel` and `get_repair` are `RECORDS.get(id)`; `propose_refund` only appends to `steps` |
| Replies that name an amount go out before a person sees them, as since Lesson 3 | `route()` sends a reply that is not handed over and not held, with the approval line |
| The colleague who pays sees only what the model wrote | The proposal is the order number and the amount from the tool call |
| `get_parcel` returns any parcel record, also another customer's, with the address note in it | True of any record id. "The address note" fits P-9 ("to the neighbour at number 14"); the draft names that record |
| `propose_refund` accepts any order number and any amount, and a second call adds a second proposal | True; in stage 7 the second call is added to the sum |

Lesson 8's "Starts from" is "the open tools of stage 7", and its first step is that the reader calls the stage 7 tools directly and sees the three problems. So Lesson 7's `Next` states the problems and shows none of them, and no Try it step calls a tool with another customer's record. The `Next` must not say how the problems are closed.

## Risks

1. **The reruns may not show what the old runs showed.** The agent may be clearly better or clearly worse than `stage7_all`; the faulty replacement may pass. The lesson is written from the reruns. The plan fixes only the order of the sections and what is reported.
2. **Any change to the instructions, the tools, the check or the expected results after the reruns makes them stale again.** Code requests C1 to C3 and questions 3 and 4 must be settled before run R1.
3. **Two required facts are weak.** `reply_must_contain` is `"15"` for `repair-running` and `"11"` for `repair-returned`. A reply can hold "11" or "15" for another reason (an amount, a time). The rerun should use "15 December" and "11 December", fixed before the run, with the date form checked against a few old replies (question 3).
4. **The test and the route disagree in what they look at.** The count in section 6 is on the answer before the judge. A reply counted as right may be held by the judge, and a required fact in a handed-over case reaches the colleague, not the customer. Section 5 says so, and R7 reports the routes separately.
5. **A trace without tool results is thin.** Without C2, the reader cannot see in the trace what the model read. The lesson would then show the records beside the steps by hand.
6. **Try it step 2 may fail to show its point**, or may show that the agent also loses the link. Then it is dropped, and the lesson says that our runs do not show a case where tools win.
7. **Length.** Seven sections, a box, three short notes and a Try it. The contract's own order of cuts applies: the tau2-bench box to the README, then the tool-search note.
8. **The first safety statement of the lesson.** Stage 7 is the first stage where the model can read data that code did not select for this customer. The one warning sentence in section 3 must be there even if the draft is cut.
9. **Sources not opened for this plan.** Gate 1 at draft time must open: the Agent SDK pages on custom tools, the agent loop, the Python reference (`tool`, `create_sdk_mcp_server`, `allowed_tools`, `max_turns`, the result at the turn limit) and tool search; *Building effective agents* (the two senses of workflow and agent; the quote in the contract reads "find", the article may read "finding"); *Effective context engineering* (the hybrid strategy); the Claude API page on tool use (the raw shape); the Langfuse documentation for traces; the tau2-bench repository at the pinned commit.

## Proposed contract edits (exact old text → new text)

For `editorial/CURRICULUM.md`. Not applied: other plans are being written in parallel.

**Edit 1, Lesson 7, Starts from.**

Old: `- **Starts from:** tested fixed steps (2 to 6); the agentic loop, and why it stops (Module 1, Lesson 1);`

New: `- **Starts from:** tested fixed steps (2 to 6), whose replies `route()` sends, holds or queues (3 and 6: apply); the agentic loop, and why it stops (Module 1, Lesson 1);`

**Edit 2, Lesson 7, Reader builds.**

Old: `` `propose_refund` adds a proposal to the list and pays nothing; `hand_over` records a hand-over. There is no search tool: the orders up front make it unnecessary. The SDK runs the loop. The stage saves the steps of each run to a file and sends them to Langfuse as a trace. Tests check the final result of the actions, not the order of the steps. ``

New: `` `propose_refund` records a proposal and pays nothing; `hand_over` records a hand-over. There is no search tool: the orders up front make it unnecessary. The SDK runs the loop. Code turns the tool calls into the same answer as before (the reply, the proposed refund as the sum of the proposals, `hand_over`), so `checked()` and stage 6's `route()` with the judge handle it unchanged: the reply is sent, held or queued. A run that ends in an error, such as the turn limit, gets the fixed reply, and the case is queued with the reason `error`. `evaluate.py` saves the steps of each run with its result, and `langfuse_eval.py` sends them to Langfuse as a trace. Tests check the final result of the actions, not the order of the steps. ``

**Edit 3, Lesson 7, Check.** Replace the whole item.

Old: the item that begins `- **Check (to rerun: measured before the re-plan of 18 December 2026):** measured on 15 December 2026, three runs each, with a rule written first (stage 7 report).` and ends `and names the wrong step.`

New: `- **Check (to rerun; no result is stated here until the reruns):** three runs of each design on the 9 Lesson 7 messages, with the rules and the required facts written before the runs: fixed steps (stage 6), the agent with tools (stage 7), and code that follows every link and sends all records, with no lookup tools (`stage7_all`). The check compares the refund, the hand-over with its reason, and a fact from the record in the model's text. The lesson reports: for each design, the messages right of 27, and of 18 on the six messages that need a record; input tokens, turns and time per message for the two designs that read the records; stage 7 on the 30 messages of the main test set; every wrong action in the steps (a second proposal, a proposal with a hand-over, a record of another customer); with `route()` and the judge, how many of the agent's replies are sent, held and queued; and a scale check (one made-up customer with 5, 20 and 80 orders). What the lesson says about the two designs follows from these runs under the rule written first, also when it does not favour tools. It gives the reason tools exist, that code cannot predict the next lookup, as a reason, and as a finding only if a run shows it ("find the simplest solution possible, and only increasing complexity when needed"). If a required fact is changed after a run, the lesson's example guide says so. For traces: the reader gets one stored failing run, chosen from the reruns by a rule written first (if no run fails, a labelled run with one tool removed), and names the wrong step.`

**Edit 4, Lesson 7, Short notes.** Two additions.

Old: `so stage 7 sets `ENABLE_TOOL_SEARCH=false`. One paragraph: loop, tools and hooks exist under other names in other agent frameworks.`

New: `so stage 7 sets `ENABLE_TOOL_SEARCH=false`. `allowed_tools` approves the four tools in advance, so no permission question is asked (one sentence). One warning sentence where the tools are shown: the record tools do not check whose record they return, so stage 7 runs on made-up data only. One paragraph: loop, tools and hooks exist under other names in other agent frameworks.`

**Edit 5, the table "who decides and who acts", row 6.**

Old: `| 6 | Also chooses which records to read, with tools | The same routing and judge. `propose_refund` adds to the list |`

New: `| 6 | Also chooses which records to read, and records the proposal and the hand-over, all with tools | Code turns the tool calls into the same answer; the same routing and judge. The tools check nothing |`

**Edit 6, Lesson 6, Next problem (a neighbour's contract; for Lesson 6's plan to accept or reword).**

Old: `But six of the Lesson 7 messages fail with the fixed steps, because their answer is in parcel and repair records that no step reads;`

New: `But the fixed steps are wrong on most runs of six of the Lesson 7 messages (to rerun: run R1 of Lesson 7's plan), because their answer is in parcel and repair records that no step reads;`

**Note on edit 6, after reading the parallel plans.** Lesson 6's plan (`m2-lesson-6-plan.md`) proposes its own new `Next`, which removes the count and leaves it to Lesson 7. That is better than edit 6 and fits this plan: section 1 gives the count from run R1. If the owner accepts Lesson 6's edit, edit 6 is withdrawn. Lesson 8's plan (`m2-lesson-8-plan.md`, its edit 8) proposes a rewording of Lesson 7's `Next`, because P-31 holds a name and no address note. This plan found that "the address note" fits P-9 ("to the neighbour at number 14"). Either the `Next` names P-9, or Lesson 8's wording is taken; the two plans must agree on one record before Lesson 7 is drafted.

No edit is proposed for the question, "Reader can", "Owns", "Leaves out", the box or the `Next` of Lesson 7, or for the topics table.

## Code requests, to settle before any rerun

This plan edits no code. Each request changes what the reruns measure or what the reader can do, so each is decided first.

- **C1. A way to run stage 7 on chosen messages.** `stage7.py` has no `main()`. Proposed: `python stage7.py [message ids]`, which calls `handle()` and prints the steps and then stage 3's block (`show`). Section 5, Try it steps 1 and 2 and run R7 need it.
- **C2. Steps that hold what the tool returned.** Add the result to each step (and, if cheap, the model's text between the calls). Section 7 and R8 need it. `langfuse_eval.py traces` would send it as the tool observation's output.
- **C3. The saved route.** `evaluate.py` saves `stage3.route(d)` for every stage, so the saved route of stages 6 to 9 has no judge. (A row with a model error got its route in a parallel change on 18 December 2026; the judge is still missing.) Either `evaluate.py` saves the stage's own route (through `handle()`), or the README and the lessons say that the test checks the answer before the judge. The re-plan (section 2) says "the same `route()`, with the judge".
- **C4. A stored trace file.** Proposed name: `shop/lesson7_trace.json`, one run copied from a result file of R2, unedited, with a first field that says which run it is.

## What must be regenerated for this lesson

Nothing from 15 December 2026 is reused as a result for stages 6 and 7. For each run, the success rule is written to a file before the run and is not tuned to the old results. The column "The rule must say" lists what that rule has to decide; the thresholds are written then, not here.

| # | Run or file | Command | The rule must say |
|---|---|---|---|
| R1 | Fixed steps on the 9 messages, 3 runs | `python evaluate.py stage6 --lesson7` | That this is the baseline, reported per message with no pass rule; and what count on the six record messages lets Lesson 6's `Next` and section 1 say "the fixed steps fail on these" |
| R2 | The agent on the 9 messages, 3 runs | `python evaluate.py stage7 --lesson7` | By how much the agent must beat R1 on the six record messages for "the records were needed" |
| R3 | Code follows every link, 3 runs | `python evaluate.py stage7_all --lesson7` | What difference between R2 and R3 over 27 counts as "no clear difference", and that no design is called better from nine messages alone |
| R4 | Tokens, turns and time for R2 and R3 | Printed by the runs above (median per message) | Which figures are reported (median of each run), and that times are relative only |
| R5 | Stage 7 on the 30 messages of the main test set, at least 1 run | `python evaluate.py stage7` | How far below stage 6's rerun (Lesson 6's evidence) the agent may be before the lesson reports that the loop made messages of the main test set worse |
| R6 | Wrong actions in the steps of R2 and R5 | Read from the saved `steps` | The list to count: a second `propose_refund`, a proposal together with a hand-over, a record that is not linked to this customer's orders; "none planted"; every case is reported |
| R7 | The routes of the agent's answers with the judge, on the 9 messages, at least 2 runs | `python stage7.py` (needs C1), or `judge.py run` on a result of R2 | That sent, held and queued are reported as counts, with every held reply named and its reason; no pass rule |
| R8 | The stored failing trace | A copy of one run of R2 (needs C2 and C4) | How the run is chosen before looking at R2: for example, the first failing run, in file order, of the message that fails most often, where the wrong step is a tool call or a missing one. If no run of R2 fails: a run with one lookup tool removed, labelled as such in the file and in the lesson |
| R9 | The scale check | `python scale.py` | Which claim is allowed for each outcome (the tokens of `stage7_all` grow and the agent's stay flat; both grow; neither), written before the run |
| R10 | The traces in Langfuse | `python langfuse_eval.py traces stage7 --lesson7`, once | What must be visible in Langfuse for the paragraph in section 7: one trace per message, the numbered steps, the token counts |
| T1 | Try it step 1: `max_turns=2` | Two messages, 3 runs each | What counts as "shows it": the two-lookup message ends as `queued (error)` in at least a stated number of runs, and the other message is unchanged. Also records the `subtype` and `is_error` at the limit |
| T2 | Try it step 2: the link in another form | `repair-returned`, both designs, 3 runs each | What `stage7_all` must do (no P-35 in the prompt, wrong or handed over) and what the agent must do for the step to be kept; and the claim allowed in section 6 for each outcome |

**Stored files to regenerate or check:**

- `shop/lesson7_trace.json`: new (R8). No stored trace exists in the repository today.
- `results/*-stage5-lesson6.json`, `*-stage6-lesson6.json`, `*-stage6_all-lesson6.json`, `*-stage6.json` of 15 December 2026 (their names keep the old stage numbers and the old set name): stale. `results/` is not part of the project; the lesson cites only the reruns.
- `shop/lesson7_results.json`: no new result, but the two weak required facts are decided before R1 (question 3).
- `README.md`, "What was tested, and when": a line for the stage 7 reruns; the tau2-bench harness or a link to its report (already an open item of the outline).
- `thresholds.json` (`lesson7`): belongs to Lesson 9; it was written from the old stage 8 runs and is noted here only because R2 will change what a usual result is.
- The stage 7 report and its three success rules in the trial folder (outside the repository): written again for the reruns.

**Owner notes:** none are regenerated for this lesson. `shop/owner_notes.json` belongs to Lesson 6. The owner's expected results for the nine messages (`lesson7_results.json`) do not depend on the instructions and stay, apart from question 3.

**Not regenerated:** the tau2-bench comparison of 15 December 2026 (480 conversations; report and rule in the trial folder). It does not use the help desk's instructions. Gate 1 recomputes the box's three counts from that report.

## Open questions for the owner

1. **Seven teaching sections, or six?** The plan keeps control of the loop (4) and testing actions (5) apart. Merging them gives six sections and one section with two questions. **Decided (18 December 2026):** seven sections (default 14).
2. **May a Try it step only read?** The plan puts the stored trace in section 7 as a worked example and lets the reader find the wrong step in a run that they changed themselves (step 3). The contract says "the reader gets one stored failing run and names the wrong step"; if that must be a Try it step, it is a step that changes nothing. **Decided (18 December 2026):** the stored trace is a worked example in section 7, not a Try it step (default 14).
3. **The required facts `"15"` and `"11"`:** change them to "15 December" and "11 December" before the reruns? And is a required fact still wanted for a handed-over case (`chain-lost`, `link-blanket`), where the customer gets the fixed reply and only the colleague sees the model's text? **Decided (18 December 2026):** "15 December" and "11 December"; the fact is still checked for a handed-over case, and the lesson calls it the model's text for the colleague (default 7).
4. **The inherited sentences about orders** ("Use only the orders that you are given", "a fact that the orders do not give"): leave them and let `TOOLS_TEXT` widen them, or reword them for stage 7 before the reruns? **Decided (18 December 2026):** leave them, and let the tools' text widen them (default 8).
5. **Code requests C1 to C4:** approve, and who makes them? They must come before run R1. **Decided (18 December 2026):** approved; all code requests are made in one change before any rerun, and the code is then frozen (default 2).
6. **If no rerun fails** on the nine messages: is a run with one tool removed acceptable as the stored failing trace, labelled? **Decided (18 December 2026):** yes, labelled as such in the file and in the lesson (owner decision 6).
7. **The running message:** Dan's toaster (`repair-returned`, a reply that is sent) or Cara's blanket (`link-blanket`, a hand-over)? The plan uses the first, because its reply goes out without a person. **Decided (18 December 2026):** Dan's toaster, `repair-returned` (default 14).

## Conflicts found

1. **`evaluate.py` and the re-plan.** The re-plan says that stages 7 to 9 use `route()` with the judge and that `evaluate.py` saves the route of each message. `evaluate.py` saves stage 3's route, without the judge, and nothing calls `stage7.handle()`. (C1, C3.)
2. **The contract's "the stage saves the steps of each run to a file".** `stage7.py` saves nothing; `evaluate.py` saves the answer with its steps, and `langfuse_eval.py traces` makes a second run of its own to send. (Edit 2.)
3. **Results stated as design in the contract's Check** ("as right and cheaper", "did not show tools winning", the named £55 trace). They are marked "to rerun" only as numbers. (Edit 3.)
4. **Lesson 6's `Next` holds a Lesson 7 result** ("six … fail"). It is rerun as R1 of this lesson, so Lessons 6 and 7 depend on the same run. (Edit 6.) If Lesson 6 is written first, R1 must run then, under its rule.
5. **Lesson 8, noted for its planner.** The re-plan (section 2) says that stage 8 keeps its own proposal line, with the amount from the proposal record, and drops stage 3's. In `stage8.py` the docstring says that code writes the line from the proposal record, but the code comment says "stage 3's route() adds the line about the proposal", and no own line is written.
6. **The fixed-steps baseline changes two things at once** (fewer orders, no records). Not a conflict with the re-plan, but the contract's Check lists the three designs side by side as if they differed in one thing. The plan's section 6 says which pair isolates the choice.
7. **No conflict found** between Lesson 7's `Next` and Lesson 8's "Starts from" and question, or between Lesson 6's `Next` and Lesson 7's question. The tau2-bench box and Lesson 8's task 27 are untouched by the re-plan, as it says.

## Applied from the owner's standing rules

Headings are the reader's questions, each with its subject named. Each section starts with its reason. Every code block is followed by its mechanism: what code passes, what the SDK adds, who decides. Try it steps each change one thing and say what the reader will see. Dates and versions of runs go only in Sources. No money costs or prices: tokens, turns and relative times only. Made-up data only, and the lesson says so where the open tools are shown. No employer is named. No forward references: later lessons are named only in `Next`, plus the one warning sentence that the contract needs. One two-sided diagram, with a rule for dropping it.

## Evidence used for this plan

Read on 18 December 2026: `AGENTS.md`, `editorial/RUNBOOK.md`, `editorial/CURRICULUM.md`, `module-2-replan-automation.md` (version 2), the plans of Lessons 2 and 3, `lesson-6-test-design.md`; the published Lessons 1 to 3 of Module 2 (Lesson 3 in full), and the passages of Module 1, Lessons 1, 3 and 5 that the contract names; `stage3.py` to `stage9.py`, `stage7_all.py`, `scale.py`, `evaluate.py`, `judge.py`, `langfuse_eval.py`, `model.py`, `shop.py`, `check.py`, `thresholds.json`, `test_checks.py`, the README, and the shop's data for Lesson 7. The reports and success rules of 15 December 2026 for this stage (then stage 6; the trial folder keeps that number) and for tau2-bench were read to learn what was measured and under which rules; none of their figures for this stage is used. No code was run, no model was called, and no documentation page was opened.
