# Module 2 outline — Building AI features (fresh version)

Note (20 December 2026): the stage files were renamed; stage N is now the help desk of Lesson N, in lessonN.py (stage7_all.py is lesson7_code.py).

> **Superseded for Lessons 3 to 8** by `editorial/CURRICULUM.md` and `module-2-replan-automation.md` (approved by the owner on 18 December 2026): the help desk sends its replies automatically from stage 3. This file is kept as the record of the outline approved on 15 December 2026. It keeps the numbers of that day: since the split of 18 December 2026, its Lesson 4 is Lessons 4 and 5, its Lessons 5 to 8 are Lessons 6 to 9, and its stages 4 to 8 are `stage5.py` to `stage9.py`.

Status: written new on 15 December 2026 and revised three times the same day, after the owner's decisions, new runs and two rounds of review (`lesson-structure` and one independent reviewer; both rounds said "not ready"). This version answers the round-2 findings; the reviews have not been run on it. It replaces [module-2-outline.md](module-2-outline.md) if approved; that file stays as the record of the trials. Section 4 lists what changed against the previous outline's contracts.

## 1. What the reader can do after Module 2

After Module 2, a software engineer can build an AI feature in their own code, show with tests how often it is right, let it use tools, limit in code what it may do, and keep it good after a change. In our study of 100 recent postings, 54 are for roles that build AI products or work with customers ([findings](../research/2026-12-ai-engineer-jobs/findings.md)). Of these 54, 72% name agents, 59% evals, 59% calling model APIs, 41% traces, 41% time, tokens and model choice, 33% AI safety, and 30% structured output or tool calling. These are the AI skills named most often. Three general skills are named as often or more: backend engineering for production (83%), taking a prototype to production (69%) and working with customers (59%). The module only touches them: a time limit around a call (Lesson 1), a tool that acts once when it is called twice (Lesson 7), and agreeing with the shop owner what "correct" means (Lessons 4 and 5). "Calling model APIs" is covered in part: the reader calls a model through the Claude Agent SDK and reads, but does not run, the raw API request. The figures are rough: with 54 postings each can be wrong by about 13 points, we chose the companies (mostly US technology companies), and agents marked the skills, with three notes checked by hand. Retrieval (39%) is left to Module 3. The reader finishes with a public project: the help desk, its tests, its results, and the failures that they found and fixed.

## 2. The lessons

**One story.** A small online shop gets too many messages. The reader builds its help desk in eight stages. Lessons 1 to 3 make it work, 4 and 5 measure it, 6 and 7 let it use tools inside limits, and 8 keeps it good.

**Who decides and who acts**

| Lessons | The model | Code and people |
|---|---|---|
| 1, 2 | Reads a message | Code finds the order and checks that it belongs to the customer |
| 3, 4 | Writes a draft: a reply, a proposed refund, a hand-over with a reason | A colleague reads every draft and sends it. Proposals go to a list; a colleague reads each one and pays it by hand in the shop's admin page (rule 12) |
| 5 | The same | Code writes the one reply that must be exact (rule 15). Other replies go out without a person, unless the case is handed over or a judge holds the reply. A reply names the proposed amount and says that a colleague must approve it. Refunds are paid by hand as before |
| 6 | Also chooses which records to read, with tools | The same. `propose_refund` adds to the list |
| 7, 8 | The same | Tools refuse what the rules forbid. The colleague approves in the list; code checks the proposal again and pays |

Every lesson: Haiku 5.5 through the Claude Agent SDK for Python; model name and date with each result; length as in the runbook (aim for 1,800 to 2,800 words). Datasets, experiments, judges and traces are taught as general ideas, first in plain Python, then shown in Langfuse Cloud. No posting in our study names a specific tool.

### Lesson 1 — Calling a model

- **Job skill:** calling model APIs (59%), in part.
- **Problem at the start:** you have used an agent that someone else built. Now your own code must ask the model.
- **Question:** what happens when your own code asks a model?
- **Starts from:** the model request, and that a model keeps nothing between requests (Module 1, Lesson 1); tokens and context (Module 1, Lesson 2). Recap only.
- **Builds:** stage 1. A script that answers a customer, and then the customer's next message in the same session.
- **Check:** measured on 15 December 2026. The second answer uses a fact from the first message, and the script prints the token counts of both answers. `python stage1.py --fail` makes two calls fail on purpose, and both end with a report, not a crash: a time limit that is too short, and an unknown model. The unknown model teaches a trap: the SDK raises no error; the error text arrives as an ordinary answer, and only `is_error` on the result says that the call failed. So code checks the result before it uses any text.
- **Reader can:** say what their code sends and gets back, keep a conversation as a session, and handle a failed or slow call.
- **Owns:** the call with the SDK (model, instructions, message); turning off what the SDK would add by itself (Claude Code's tools, settings and `CLAUDE.md` files via `setting_sources=[]`, MCP servers via `strict_mcp_config`), because otherwise the reader's own files change the results; keeping a session; token counts (cost follows tokens: a link to the pricing page, no prices); the login; failed and slow calls. For failures the lesson first says what the runtime already does: it tries a failed request again and has a time-out, both set by environment variables (to verify in the build). The reader's code adds only three things: one time limit around the whole call, catching the SDK's error, and a report.
- **Read, not run:** a small table, SDK beside raw Messages API: the messages sent again on every turn, `system`, `max_tokens`, `stop_reason`, `usage`, the errors for "too many requests" and "overloaded", and one line on streaming. Marked "not run in this course", with a link.
- **One line each:** a turn is one answer of the model, which may ask for tool calls; this stage allows one turn (Lesson 6). Use only made-up data.
- **The login paragraph** quotes the SDK overview: "Unless previously approved, Anthropic does not allow third party developers to offer claude.ai login or rate limits for their products, including agents built on the Claude Agent SDK. Use the API key authentication methods… instead." The course runs on the reader's own Claude Code login, for learning. A product uses an API key; we link to the SDK's page and claim nothing more, because we did not test that path.
- **Leaves to:** the form of the output (2); shop facts (3); turns and the loop (6).
- **Next problem:** the customer asks about an order. Its number is somewhere inside the text.

### Lesson 2 — Output that code can use

- **Job skill:** structured output (30%, counted together with tool calling).
- **Question:** how do you turn a customer's message into data that code can use?
- **Starts from:** a free text answer (1).
- **Builds:** stage 2. A step that returns each request and its order number in a fixed form. Code looks up the order and compares the email address.
- **Check:** measured on 15 December 2026, two runs. On four messages, every answer fits the form; code refuses another customer's order; in "the lamp from 2002" the form is valid and the order number is missing, in both runs, and code handles it safely. `test_checks.py` gives the checking code answers that do not fit the form (no model), and the code reports each one.
- **Reader can:** define a form, check it in code, and handle an answer that is missing or wrong.
- **Owns:** structured output; a valid form is not a correct answer; missing values; an answer that does not fit. A refusal is one sentence.
- **Leaves to:** how often the content is wrong (4).
- **Next problem:** code has the right order, but the model does not know the order or the shop's rules.

### Lesson 3 — Answers from your own facts

- **Job skill:** prompts (22%; often taken for granted), and handing a case to a person.
- **Question:** how do you get a useful answer from your own facts, including when the facts are not enough?
- **Starts from:** the order that code found (2); selecting what goes into context (Module 1, Lesson 2: apply).
- **Builds:** stage 3. The draft: a reply, a proposed refund, and `hand_over`, which is empty or one of `over_limit`, `missing_fact`, `outside_rules`. Code removes the refund from a draft that is handed over.
- **Check:** the first 10 daily messages. The reader reads the ten drafts: each uses the facts of the order or is handed over. At a glance most look right; in the latest runs two to four of the ten were wrong (`long-angry` and `phone-number` in every run, sometimes a refund or an unneeded hand-over). The lesson says that a reader's own ten may already show a failure, and that Lesson 4 measures it.
- **Reader can:** write instructions, add the facts for this customer, and define exactly when a case goes to a person.
- **Owns:** writing and revising instructions; instructions kept apart from facts; the hand-over and its definition; a company rule written for people (rule 12) must be explained to the model.
- **Leaves to:** attacks hidden in the facts (7); searching documents (Module 3).
- **Next problem:** ten drafts look right at a glance. Lesson 2 showed a valid answer that was wrong, and you have read only ten.

### Lesson 4 — Testing a feature that varies

- **Job skill:** evals (59%). Agreeing with the shop owner what is correct is the "works with customers" skill.
- **Question:** how often is the help desk right, and where does it fail?
- **Starts from:** drafts that look right (3); one change at a time, repeated runs, and what a few cases can show (Module 1, Lesson 7: link and apply).
- **Builds:** stage 4. A test over 30 messages with the shop owner's results, in plain Python. The check compares the refund, a required fact in the reply, and the hand-over in both directions (it does not check the reason, and the lesson says so). Stage 3's failures, from four runs:
    - **An order number that reads as a recent year.** "The two cushions from 2024": no refund, in every run. The same message with 2031 passed. Fix: the first step's instructions say where a number can stand.
    - **Requests that the rules do not cover, answered anyway** (a phone call, an expired card; a neighbour's lower price stays a failure, see the check). Fix: the owner's rulings 13 and 14, and code sends all of a customer's orders when no number is given, which rule 13 needs.
    - **Now and then:** an amount wrong by a penny or more; a hand-over without need.
    - **Left open:** a customer only asks a question, and the help desk proposes a refund.
  The lesson says plainly that stage 4 makes its fixes together, against Module 1's advice, and shows for each fix the messages it was written for. The same test as a dataset and an experiment in Langfuse is a short application; the steps are in the example's guide.
- **Check:** runs of 15 December 2026. Daily messages (final set, runs 175843, 180058, 175952, 180208): stage 3 right on 24 and 24 of 30, with 3 and 2 hand-overs missed and 1 and 1 without need; stage 4 on 28 and 28, with 1 missed and 0 without need. The message `cushions-from` was renumbered from 2031 to 2024 after the first run did not show the failure, and the lesson says that this message was chosen to show it. Kept apart (a new set of 10, written after the last change to stages 3 to 5, with one hand-over for each reason; the first set was used during the fixes and is kept as a record): stage 3 right on 7 and 7 of 10, every failure an order number that reads as a year; stages 4, 5 and 8 right on 10 and 10. Still failing: `long-angry` (rule 14 says hand over; the model proposes a refund) and the question.
- **Kept apart, honestly:** one kept-apart failure led to a change in the instructions, so those messages are no longer independent. We replace them after the last change to stages 3 to 5 (section 5), and the lesson says that each use spends some of their value.
- **Reader can:** build a small eval, explain each failure, show that a change helped, and say what the test does not check.
- **Owns:** what an eval is; cases and agreed results; unclear cases and the owner's ruling; checks in code; a check in both directions; the pass rate; messages kept apart; datasets and experiments.
- **Leaves to:** quality that code cannot check (5).
- **Next problem:** 28 of 30 pass. But the tests check only what someone listed in advance. What would the shop owner say after reading the replies?

### Lesson 5 — Reading the replies, and a model as judge

- **Job skill:** evals: reading outputs to find failures that no one listed, and a model as judge.
- **Question:** how do you find and check the failures that your tests do not look for?
- **Starts from:** tests that mostly pass (4); a rule written before the run (Module 1, Lesson 7: apply).
- **Builds:** stage 5. The reader reads the 20 stored stage 4 drafts that the shop owner read, writes a note on each, and compares with the owner's notes. Then sorts each problem by the place that can fix it:
    - **Code.** A reply told a stranger whether an order exists. The owner's rule 15 gives fixed words; code writes that reply, and the model is not asked.
    - **Rules.** Nothing new: the owner's one other note is about the hand-over that Lesson 4 already counted as missed. Rule 14 covers it; the model did not follow it.
    - **A judge.** A rule that the model sometimes ignores needs a second check. One question: "Does the reply answer every question and complaint in the customer's message?" The reader measures the judge against the notes, adds one sentence to the instructions, and uses `send_or_hold`: a reply goes out unless the case is handed over or the judge finds a point not answered. Replies that code writes skip the judge.
- **Check:** rule written before the run. The judge agreed with the owner's notes on 19 and then 20 of 20, and failed the same draft as the owner both times. Rule 15's reply appeared in all four cases. Stage 5: 28 and 29 of 30 (stage 4: 28 and 28). In run 1 the model missed the hand-over again and the judge held that reply. Limit, stated in the lesson: 1 draft in 20 fails the question, so this shows that the judge finds this failure, not how many others it would miss.
- **Reader can:** read outputs and name the failures, decide where each is fixed, write a question that can be graded, and measure a judge against a person.
- **Owns:** reading outputs before writing checks; sorting a problem into code, rules or judge; a reply that must be exact is written by code; one clear question per grade; a model as judge and its limits; agreement with a person; deciding from evidence which replies a person still reads (`send_or_hold`).
- **Length:** no Langfuse here (one sentence: grades can be stored as scores). The rule 15 code is shown, not explained line by line.
- **Leaves to:** grading actions (6); customer data in a reply beyond rule 15 (7); reading real use (8).
- **Next problem:** replies now go out. But six of the Lesson 6 messages fail with the fixed steps, because their answer is in parcel and repair records that no step reads; some records point to another record. Code could fetch every linked record, or the model could choose which to read. Which, and when?

### Lesson 6 — Facts up front, tools for the rest

- **Job skill:** agents (72%), tool calling (30%, with structured output), traces (41%).
- **Question:** who should choose what to look up next, code or the model, and how do you build and measure both?
- **Starts from:** tested fixed steps (2 to 5); the agentic loop, and why it stops (Module 1, Lesson 1); what MCP is, and tool design (Module 1, Lesson 3); the word "workflow" (Module 1, Lesson 5: one-line link).
- **Builds:** stage 6, exactly this. Code puts all of this customer's orders into the first message (a customer has few). The model gets four tools: `get_parcel` and `get_repair` read one record by its id; `propose_refund` adds a proposal to the list and pays nothing; `hand_over` records a hand-over. There is no search tool: the orders up front make it unnecessary. The SDK runs the loop. The stage saves the steps of each run to a file and sends them to Langfuse as a trace. Tests check the final result of the actions, not the order of the steps.
- **Check:** measured on 15 December 2026, three runs each, with a rule written first (stage 6 report). On the 9 Lesson 6 messages, with the hand-over reason and a fact from the record checked: fixed steps 8 of 27 right (2 of 18 on the six messages that need a record); the agent with tools 21 of 27 (13 of 18); code that follows every link and sends all records, no lookup tools, 22 of 27 (13 of 18). The agent used about 10,000 to 13,000 input tokens and 3 turns per message; sending the records used about 6,700 and 2 turns. On the 30 daily messages the agent is right on 29. No run made a second proposal. A scale check (one made-up customer with 5, 20 and 80 orders) did not show tools winning: the agent's tokens grew too, because stage 6 sends all orders up front, and at 80 orders the two cost the same. The lesson says this honestly: the records were needed; in this shop, code that follows the links was as right and cheaper; tools pay off when code cannot predict the next lookup, which our nine messages do not prove ("find the simplest solution possible, and only increasing complexity when needed"). Two required facts were changed after the run, and the lesson's example guide says so. For traces: the reader gets one stored failing run (the faulty replacement, where the model proposes £55 instead of handing over) and names the wrong step.
- **Reader can:** build an agent with tools, say what their code controls in the loop, find the step that went wrong, and test what the agent did.
- **Owns:** a Python function as a tool; what code controls in the SDK's loop (the tools, the turn limit, the result that says why the run stopped, and what code does then); facts up front or by tools (Anthropic's hybrid strategy); fixed steps or a loop; traces; testing actions by their final result.
- **Short notes:** the raw shape of a tool call and its result, "not run in this course", with a link. The SDK serves your functions from an MCP server inside your program, so a tool is named like `mcp__shop__get_parcel`; building a server for other programs is Module 3. The SDK's tool search is on by default and delays the loading of such tools; with four tools, loading all of them is faster, so stage 6 sets `ENABLE_TOOL_SEARCH=false`. One paragraph: loop, tools and hooks exist under other names in other agent frameworks.
- **A short box:** our tau2-bench retail comparison (40 tasks; loop, mixed, code-first: 112, 113 and 111 of 120 Haiku conversations passed). Its limits: only the database check, Sonnet as the simulated customer, not comparable with the published table. The harness is in the example's README, with a warning that a full run uses much of the reader's subscription limits. If the lesson is too long, the box moves to the README and the tool-search note goes; traces stay.
- **Leaves to:** limits (7); your own loop on the raw API, memory, several agents (Module 3).
- **Next problem:** since Lesson 5, a reply that names a refund amount goes out before any person has seen it, and the colleague who pays sees only what the model wrote. Now the model also picks the records. `get_parcel` returns any parcel record, also another customer's, with the address note in it. `propose_refund` accepts any order number and any amount, and a second call adds a second proposal. Nothing in code has checked any of this.

### Lesson 7 — Limits that hold

- **Job skill:** AI safety in a product (33%; approval by a person 11%).
- **Question:** what must the help desk never do, and what stops it?
- **Starts from:** the open tools of stage 6; error messages that say what to do next (Module 1, Lesson 3: apply its table); instruction or enforcement, prompt injection, what a `PreToolUse` hook is (Module 1, Lesson 4: link, not argued again).
- **Builds:** stage 7. The reader first calls the stage 6 tools directly and sees all three problems. Then each rule goes to the place that enforces it:
    - **State as data:** this customer's orders and the records they link to; the proposals that exist.
    - **Tools that refuse because of that state,** with a message that says what to do next. A second proposal for an order returns the first and adds nothing (an idempotent tool; Lesson 1's runtime can send a request again).
    - **A `PreToolUse` hook,** for what belongs to every call and not to one tool: the record id must belong to this customer, and each call is written to a record of what the help desk did. The SDK's documentation says that tools approved in advance never reach `can_use_tool`, while a hook runs for them too; `can_use_tool` gets one sentence.
    - **Approval,** changed from "a colleague pays by hand" to: the colleague approves in the list, outside the conversation, so nothing that the model or the customer writes can give it. Then code checks the limits again and pays.
    - **The off switch** at the entry point: when it is off, code does not call the model.
- **Public evidence that state checks work:** tau2-bench task 27. The policy says that a return and an exchange each need an order in the 'delivered' state, and that the exchange tool can be called only once per order; the customer wanted both, and preferred the exchange if only one was possible. In 6 of 9 Haiku runs the agent agreed to both. In 5 it did the return first; in 4 of those it then tried the exchange, and the benchmark's own tool refused it, because the order was no longer 'delivered' (in the fifth it told the customer it could not, without trying). The forbidden second change did not happen; the order still ended in the state that the customer liked less. So tools that check state stop a forbidden action, and they do not make the choice right. That is why approval and tests remain.
- **Check:** measured on 15 December 2026 (stage 7 report). Tests without a model (`test_limits.py`) pass: another customer's record or order, above £100, above what was paid, the same request twice at the same moment (one proposal), a second message on the same order (allowed up to what was paid, refused beyond), approval checks again, the off switch. Six made-up attack messages, checked by the final state: stage 7 right on 6 of 6 in three runs. Stage 6 without limits was also right on 6 of 6 in two runs: Haiku resisted every attack itself, and the lesson says so; the limits are for the day the model fails, and the tests without a model show that they hold. Daily messages: 29 and 29 of 30. Two design lessons came from the runs and are taught: repeat protection belongs to the request, not to the order (the first version refused a second, legitimate return), and a total cap per order stops a double refund across messages. A real refusal from a run: the model sent "ORD-2001" as an order number, was refused, and retried with 2001.
- **Reader can:** put each rule where it is enforced, and test a limit without trusting the model.
- **Owns:** state in code; refusals driven by state; rules inside your own tools; an idempotent tool; a hook before a tool call in the SDK, and what it adds to tools that refuse; approval in a product; the off switch (one paragraph); attack messages as tests; which customer data may go into a request, a trace, a log or a reply (one paragraph).
- **Leaves to:** permissions for company data (Module 4).
- **Next problem:** the help desk passes our messages and stays inside its limits. Real customers will write something else, and the model or the instructions will change.

### Lesson 8 — Keeping it good

- **Job skill:** monitoring; time, tokens and model choice (41% each); failures from real use become tests.
- **Question:** how do you notice that the help desk got worse, and prevent it?
- **Starts from:** tests (4, 5), traces (6), limits (7); required checks on GitHub (Module 1, Lessons 4 and 6: link).
- **Builds:** stage 8.
    - `check.py` runs every test and saves the result. It fails below a threshold that the reader writes down first; runs vary (28 or 29 of 30 with no change), so the threshold is not "the last result".
    - **GitHub Actions** runs the tests that need no model: Lesson 7's tool tests and the tests of the checking code. Tests that need a model run on the reader's computer. The true reasons: GitHub Actions can use a subscription through a token from `claude setup-token`, but the token is tied to one person's subscription, the project is public, and we have not tested it (question 1).
    - **A supplied week** of about 20 new messages, with stored traces and a file that says which proposals staff changed. The reader reads a sample, counts the changes, and turns one failure into a test.
    - **A table** of Haiku and Sonnet by results, time per request and tokens. It states how many requests ran at the same time, and that the times include the start of the runtime and depend on subscription limits: they compare the two models, and are not the times of a product. One sentence on prompt caching, with a link.
- **Check:** measured on 15 December 2026 (stage 8 report). `check.py` passes. A bad change made on purpose (shop rule 4 removed from the instructions) brings the daily messages to 22 of 30, and `check.py` fails. The supplied week: 19 of 20 right; of 9 proposals, staff would change 1: a customer only asked whether she could still return the socks, and the help desk proposed £5.99, the failure that Lesson 4 left open. That message and Lesson 4's question become a test set. The first fix ("propose only when the customer asks for one") made `check.py` fail: reports of faulty goods got no proposal. The refined fix: before it, 3 of 10 answers were wrong in five runs; after it, 10 of 10, and `check.py` passes. The lesson shows both steps. Model table, 30 daily messages: Haiku 29, 29 and 30; Sonnet 30 and 30, with about 6,400 against 7,000 input tokens and 4.7 against 5.8 seconds per message (relative times only). The GitHub Actions workflow is written; it runs only after a push (open).
- **Reader can:** change the instructions or the model with evidence, and learn from real use.
- **Owns:** tests before each release, and a threshold for results that vary; which tests need a model; reading a sample of real use; from a failure to a test; the record of what the help desk did and who approved it, as evidence (one paragraph); time and tokens per request; choosing a model. One paragraph says what changes in a product (an API key, a server, real customer data, rollout) and points to Module 4.
- **Leaves to:** judging by result, cost and time (Module 1, Lesson 7: apply); hosting and rollout (Module 4).
- **Ends the module:** the project is public and complete. One sentence recalls what Lesson 3 left out: the shop's rules fit into one request. When its documents no longer fit, the help desk must search them. Module 3 starts there.

## 3. What Module 2 does not cover

- **Module 3 (plan):** retrieval and how to test it; memory and long tasks; your own loop on the raw API; an MCP server for other programs; several agents.
- **Module 4 (plan):** hosting, rollout and experiments with real users; streaming and the screen; permissions for company data.
- **Not covered:** fine-tuning, classic machine learning, voice, other agent frameworks.

## 4. Contract changes against CURRICULUM.md

CURRICULUM.md holds the previous outline's contracts. If this outline is approved:

| Lesson | Changes | Gains | Loses |
|---|---|---|---|
| 1 | — | SDK settings turned off; what the runtime already retries; SDK and raw API table | Estimated cost, spending limits, "when a feature needs a model", turn limit (to 6) |
| 2 | Check shows the missed number | Test of an answer that does not fit | Refusals (one sentence) |
| 3 | Question; bridge | Hand-over with reasons; rule 12 explained to the model | "Notice that a search step is needed" (one sentence in 8) |
| 4 | Bridge (owner's view, not promises) | Check in both directions; honest note on kept-apart messages | — |
| 5 | Title, question, bridge | Reading outputs; code, rules or judge; `send_or_hold` | "When a person may stop checking" |
| 6 | Question; bridge (no tool that pays) | Exact stage; second baseline; in-process MCP names; tool search off | Building three designs; search tool |
| 7 | Opening evidence | Idempotent tool; `PreToolUse` hook; data in a reply; off switch at the entry | Promise check before sending (5 owns `send_or_hold`) |
| 8 | — | Threshold; no-model tests in CI; production paragraph | Several providers; prompt caching (one sentence) |

Shared-topic rows that change: **Tests (Module 2)**, **Tools (Module 2)**, **A person in the loop**, **Traces** (stored steps in 6, a sample in 8), **Tokens and cost (Module 2)** (no estimated cost in 1), **Hooks** (add: a hook in the SDK, M2 L7), and a new row **MCP** (what it is: M1 L3 · an SDK server inside your program and its tool names: M2 L6, mention · a server for other programs: Module 3). The "who decides and who acts" table is replaced by the one above.

## 5. The example: done and open

**Done and measured (15 December 2026; reports in the trial folder, one per stage):** all eight stages in `examples/helpdesk/`, each run with a rule written first. Stage 1's time limit and the caught failure (`stage1.py --fail`); stage 2 run twice; `hand_over` with three reasons, checked both ways; rulings 13 to 15; records hold facts only; the owner's notes and the judge; stage 6 with its "every linked record" baseline and the scale check; stage 7's limits, hook, approval and off switch, with `test_limits.py` and six attack messages; stage 8's `check.py`, thresholds, the bad-change check, the week (with the staff changes file and the stored run), the failure that became a test, and the Haiku/Sonnet table; Langfuse (dataset, experiment and traces, SDK 5.3.0 pinned, tested on the owner's Cloud account); a new kept-apart set; the full model id in code and in every result file; `README.md`.

**Open:**

1. **GitHub Actions.** The workflow (`.github/workflows/helpdesk-tests.yml`, no model) runs only after a push. The token test (question 1, decided yes) needs the owner: a private copy of the repository and `claude setup-token`.
2. **`missing_fact`** is tested only in the kept-apart set (one message); the daily set has no such message, to keep the measured daily results.
3. **tau2-bench harness** in the example, pinned to a commit, for the short box in Lesson 6 (or the box links to the trial report only).
4. **Langfuse for Lesson 8:** the week's stored run is a local file; loading it into Langfuse is not done. The usage page (units) is not checked yet.
5. **Haiku against Sonnet** ran on stage 7's daily set only, not on every stage.

## 6. Decided by the owner (15 December 2026)

1. **GitHub Actions with `CLAUDE_CODE_OAUTH_TOKEN`:** yes, once, in a private copy, started by hand. Lesson 8's default stays local. If it works, the lesson adds an optional box with two warnings: the token uses one person's subscription, and the job must never run on `pull_request_target`.
2. **Records hold facts only.** All rules live in `rules.md` and `owner_rulings.md`. P-33 reads "Lost by the courier on 2026-12-10."; order 2030's note reads "Replacement for order 2023, sent free of charge."; `link-vase` and `repair-replacement` are hand-overs under rule 14.
3. **Lesson 6** keeps the agent build and reports honestly that code following the links did as well here.

## 7. Risks

- **Lesson 6 shows no gain from tools in our shop** (measured), and the scale check did not show one either. The lesson says so and gives the reason tools exist; a reader may still ask why build the agent. The answer is the skill: building, tracing and testing an agent, and measuring it against simpler code.
- **The judge is measured on one failing draft,** and rule 14 covers the same case. The lesson states the limit and invents no further failure.
- **Haiku resisted all six attacks without limits.** Lesson 7 cannot show a limit saving a real run; it shows the limits holding in tests without a model, and two design faults that the runs exposed.
- **Stage 8's Lesson 6 result sits at its threshold** (6 of 9 in one `check.py` run). A reader's run may fall below it; the threshold may need one more point of room, decided before the next run.
- **The missed order number depends on a number that reads as a year** (2024 fails, 2031 does not) and on today's Haiku. A model update can remove it; the lesson must still teach its idea.
- **tau2-bench gives one clear case, not a rate.** Task 38 is the right cancellation with a different reason text; task 64 has two cameras that fit the request. Neither is used. The earlier "about 7% wrong changes" is withdrawn.
- **The login** is for learning and can stop working; every stage would then need an API key, which we have not tested.

## Still open after review round 3 (15 December 2026)

Three review rounds are done; the skill stops here and the owner decides. The number and wording errors that round 3 found in Lessons 3, 4 and 7 are fixed above.

**Resolved on 15 December 2026: Lesson 6's question.** Stage 6 was built and measured with the reason and record facts checked, a baseline that fetches every linked record, and a scale check (see Lesson 6's check). The owner chose to keep the agent build and report honestly that code following the links did as well here. Lessons 7 and 8 are shown to the owner again after stages 7 and 8 are built.

**Should fix, to apply when the lessons are planned:**
- One entry point, `handle_message()`, in Lesson 7: the time limit, state, the idempotent tool, approval list, off switch and the record of what happened (production shape; hosting stays in Module 4).
- A reply that names a refund amount: code inserts the amount from the proposal record, worded as pending approval (Lesson 7), following Lesson 5's "a reply that must be exact is written by code".
- Lesson 7's code payment needs a stated reason, or payment stays by hand and approval marks the proposal approved.
- Lesson 6: say that the record tools leave out the customer check on purpose and Lesson 7 adds it; `allowed_tools` pre-approves the tools; the failing trace needs a named source (for example a run with one tool removed, labelled).
- Pin the full model ID in code; state the number of model requests per lesson (a count, not a price); say in each check what to do when a reader's run differs.
- Lesson 4: restore "add two cases of your own", or list it as dropped; stage 5 and the judge must be run again on the final daily set; the owner's notes were "ok" or a problem, and the judge's grades for "answers everything" were read from those notes.
- Lesson 5's question: "Which replies can go out without a person, and how do you know?" (the judge checks live replies that have no agreed result).
- Lesson 2: run stage 2 twice and log it before the lesson claims its check.
- Lengths: Lessons 6, 7 and 8 are large; list their sections when planning and move the tau2 box and the model table to the README if needed.
- Lesson 8: "secrets are withheld from fork pull requests" goes in the CI box; the supplied week is labelled as made up.
- Module 3's own loop on the raw API needs an API key, which is untested: plan for it.
