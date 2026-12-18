# Curriculum and concept ownership

What each lesson teaches, what it leaves to others, and how the lessons connect. The process is in [RUNBOOK.md](RUNBOOK.md). This is a teaching structure, not an industry taxonomy.

**Audience:** software engineers who want to work with AI: Module 1 for using coding agents in ordinary development, Module 2 for building AI features. No experience building AI products is assumed.

**Course goal:** the reader learns the knowledge that matters most when they apply for a job as an AI engineer. The job-posting study behind this is in [research/2026-12-ai-engineer-jobs/findings.md](research/2026-12-ai-engineer-jobs/findings.md).

## Module 1 — Harness engineering

**Goal of the module:** by the end, the reader can set up and maintain a working agent environment for their team. Lessons 1 to 5 teach the parts, Lesson 6 puts them together, and Lesson 7 shows which parts are worth keeping.

The module is one argument. Each lesson ends on the problem that the next one solves.

| Lesson | Status | Question | Ends on (the bridge) |
|---|---|---|---|
| 1. Agent architecture | [Published](../docs/harness-engineering/01-agent-architecture.md) | What turns a language model into an agent that can do work? | The model reasons only over what the runtime gives it. What should that be? |
| 2. Context engineering | [Published](../docs/harness-engineering/02-context-engineering.md) | What information should the agent have, and when? | The agent knows the right things, but can act only through what it has been given. What should it be able to do? |
| 3. Capability engineering | [Published](../docs/harness-engineering/03-capability-engineering.md) | What should the agent be able to do, and in what form? | Every capability can also be misused or go wrong. What limits it? |
| 4. Control and safety | [Published](../docs/harness-engineering/04-control-and-safety.md) | What must the agent be prevented from doing, and what actually enforces that? | Each action is bounded, but safe actions do not add up to finished work. What does? |
| 5. Workflow engineering | [Published](../docs/harness-engineering/05-workflow-engineering.md) | How does a task move reliably from request to accepted change? | The reader knows the parts, but a new colleague has none of them. How do they become one setup for the whole team? |
| 6. Team setup | [Published](../docs/harness-engineering/06-team-setup.md) | How do you put the parts together into one setup that the whole team can use? | Every instruction, tool, control and step has a cost. Which ones earn it? |
| 7. Harness optimisation | [Published](../docs/harness-engineering/07-harness-optimisation.md) | Which parts of the harness improve results, and which should go? | Closes the module: models change, so the harness is never finished. |

## Module 2 — Building AI features

**Goal of the module:** after Module 2, a software engineer can build an AI feature, show with tests how well it works, and limit the harm that it can do. The reader also has a public project to show in a job application. The approved outline, with the learner's view of each lesson, the trial results and the sources, is [drafts/module-2-outline.md](drafts/module-2-outline.md) (approved by the owner on 15 December 2026). For Lessons 3 to 8 it is superseded by these contracts and by [drafts/module-2-replan-automation.md](drafts/module-2-replan-automation.md) (approved by the owner on 18 December 2026): the help desk sends its replies automatically from stage 3.

| Lesson | Status | Question | Ends on (the bridge) |
|---|---|---|---|
| 1. Calling a model | [Published](../docs/building-ai-features/01-calling-a-model.md) | What happens when your own code asks a model? | The customer asks about an order, and its number is somewhere inside the text |
| 2. Output that code can use | [Published](../docs/building-ai-features/02-output-that-code-can-use.md) | How do you turn a customer's message into data that code can use? | Code has the right order, but the model does not know the order or the shop's rules |
| 3. Answers from your own data | [Published](../docs/building-ai-features/03-answers-from-your-own-data.md) | How does the model answer from the shop's data, which your code fetches, and what happens when that data is not enough? | The replies already go out. Most look right, but some said something false, and not every case that needed a person reached one |
| 4. Testing a feature that varies | Planned | How often is the help desk right, and where does it fail? | Nearly all tests pass, but they check only what someone listed in advance |
| 5. Reading the replies, and a model as judge | Planned | How do you find and check the failures that your tests do not look for? | Some answers are in records that no fixed step reads. Should code or the model choose what to read? |
| 6. Facts up front, tools for the rest | Planned | Who should choose what to look up next, code or the model, and how do you build and measure both? | The model now picks the records and proposes refunds itself, and the tools check nothing |
| 7. Limits that hold | Planned | What must the help desk never do, and what stops it? | Real customers will write something else, and the model or the instructions will change |
| 8. Keeping it good | Planned | How do you notice that the help desk got worse, and prevent it? | Closes the module: when the shop's documents no longer fit into one request, the help desk must search them |

## Lesson contracts

The harness and Freehand entries are starting points for research. Verify them under the runbook's source rules before use. Harness paths are in [claude-harness](https://github.com/d85275/claude-harness), read at commit `9facd84`.

### Lesson 1 — Agent architecture and harness fundamentals

- **Starts from:** everyday use of a coding agent. No earlier lesson.
- **Reader can:** trace one request through model, runtime and tools, and say which part is responsible for each step.
- **Owns:** harness, runtime, model and tool as roles; the agentic loop; session; model request; first-party and third-party harnesses; configuring, extending or building a harness; starting from the defaults; finding which part is responsible for a failure; plain definitions of the extension points that later lessons teach.
- **Leaves out:** what goes into context (2); tool, skill and MCP design (3); hooks and permissions (4); workflow phases and recovery (5); measurement (7).
- **Harness and Freehand examples:** compared as opposite answers to "how much harness do you need?" Lesson 7 measures that question; Lesson 1 only raises it.

### Lesson 2 — Context engineering

- **Starts from:** the agentic loop, session and model request (1).
- **Reader can:** decide what a task's context should contain, keep it current, and test whether a change to it helped.
- **Owns:** context and the context window; prompt, context and harness engineering compared; write, select, compress, isolate; project instructions (what to put in them and how long they should be); progressive disclosure; note-taking; compaction; handoff content; freshness; context footprint.
- **Leaves out:** how to write a skill or subagent (3); enforcing a context rule (4); handoff as a step in a process (5); experiment design in general (7).
- **Harness example:** `docs/planning.md`: findings cite file and line, and unproven claims are marked `UNVERIFIED`.
- **Freehand example:** the model prunes its own history, in contrast to compaction at a threshold.

### Lesson 3 — Capability engineering

- **Starts from:** tools as a role (1); context cost and progressive disclosure (2).
- **Reader can:** choose the simplest form that meets a need (existing command-line tool, skill, MCP server, subagent or plugin), and justify the choice.
- **Owns:** tool design; MCP; skills, including commands you type; subagent definitions (role, model, tools); plugins; choosing and combining them.
- **Leaves out:** progressive disclosure as a technique (2); restricting a capability (4); ordering several agents (5); proving a capability is worthwhile (7).
- **Harness example:** `agents/`: the reviewer is not given the Edit or Write tools; routine and high-risk work use different models.
- **Freehand example:** one `bash` tool, through which it also reaches skills and MCP servers.

### Lesson 4 — Control and safety

- **Starts from:** the capabilities to be limited (3); who runs a tool (1).
- **Reader can:** pick a control for a rule, and state what it enforces and what it misses.
- **Owns:** instruction versus enforcement; prompt injection and what to trust; permissions, including how Claude Code protects its own setup files; hooks and lifecycle events; sandboxing and containers; a separate copy (worktree) to protect files; server-side protection; defence in depth; failing open or closed.
- **Leaves out:** review and test gates (5); recovery and retries (5); measuring a control's cost (7).
- **Harness example:** `docs/guards.md`: each rule with its known gaps; guards are "guardrails, not a sandbox".
- **Freehand example:** its README states it has no sandbox and does not ask before running commands; it advises a container for untrusted code.

### Lesson 5 — Workflow engineering

- **Starts from:** subagent definitions (3); enforced controls (4); handoff content (2).
- **Reader can:** design a path from request to accepted change, with evidence required at each step.
- **Owns:** workflow versus agentic loop; planning before coding; task size and acceptance criteria; giving the agent a way to check its own work; independent review; what the human must still review; recovery and escalation.
- **Mentions only:** parallel work; test-driven development.
- **Leaves out:** what a handoff contains (2); how hooks work (4); whether the workflow pays for itself (7).
- **Harness example:** `commands/` and `docs/agents.md`: one ticket, one worktree, one commit; a reviewer that reruns the tests; a stop after three rounds.
- **Freehand example:** none. Lesson 1 already says that Freehand leaves the approach to the model, and Lesson 7 tests that idea.

### Lesson 6 — Team setup

- **Starts from:** every part, each taught once (1 to 5).
- **Reader can:** build a small shared setup for one project, decide what to add first and what can wait, and give it to a new colleague.
- **Owns:** the order in which to add the parts; what belongs in the repository and what stays personal; checking that a shared setup is loaded and works; when a change to the setup takes effect; how a colleague installs a shared plugin; when to share a setup across projects; who decides on changes and keeps the setup correct; bringing in a new colleague; one complete example project.
- **Leaves out:** how each part works (2 to 5: link, do not teach again); whether a part is worth its cost (7).
- **Shape:** build the checkout project's setup step by step, using each earlier lesson once: a short `CLAUDE.md`, one skill, a few permission rules, a protected `main`, one check, a reviewer and the five workflow steps. Give the need that justifies each part before adding it (Lessons 1 and 3). Every file shown must be complete and tested. The files are in [examples/checkout](../examples/checkout). The [guided-setup prompt](../examples/guided-setup.md) lets an agent lead the reader through the first-day parts. It applies Lessons 4, 5 and 6, and teaches nothing new.
- **Harness example:** `/ticket-init`, the `templates/` folder and the plugin itself: one way to give several projects the same setup.
- **Freehand example:** none planned.

### Lesson 7 — Harness optimisation

- **Starts from:** a working team setup (6).
- **Reader can:** compare a few of their own tasks with and without one harness component, and decide to keep, change or remove it.
- **Owns:** choosing a small set of real tasks; changing one thing at a time; repeated runs and uncertainty; judging by result, cost and time; removing parts that newer models no longer need.
- **Mentions only:** evaluation datasets, model judges and telemetry. Module 2 teaches them for AI features (Lessons 4, 5, 6 and 8).
- **Leaves out:** metrics that concern context alone (2).
- **Harness example:** `bench/README.md` and `docs/tickets/CH-49.md`: plain Claude Code against dev-harness. Two runs per cell, described there as "a first look, not a benchmark result"; keep that caveat.
- **Freehand example:** its paper argues that presets help weaker models and hold back frontier ones. The results are the authors' own.

## Module 2 lesson contracts

Approved by the owner on 15 December 2026 (Lessons 1 to 5) and the same day after stages 6 to 8 were built and measured (Lessons 6 to 8). The outline, with the evidence behind each check, is `editorial/drafts/module-2-outline-fable.md` (the same outline as `drafts/module-2-outline.md`, with the run reports; for Lessons 3 to 8 superseded by the re-plan of 18 December 2026); the run reports are kept outside the repository.

### Module 2: who decides and who acts

| Lessons | The model | Code and people |
|---|---|---|
| 1, 2 | Reads a message | Code finds the order and checks that it belongs to the customer |
| 3, 4 | Writes the reply, proposes a refund, chooses a hand-over with a reason | Code sends the reply, or, on a hand-over or an error, sends a fixed reply and puts the case in a colleague's queue (`route()`). Code adds the approval line to a reply with a proposal. A colleague approves each proposal and pays by hand in the shop's admin page (rule 12) |
| 5 | The same | Code writes the one reply that must be exact (rule 15). A judge holds a reply that leaves a point unanswered; the case goes to the queue. Refunds are paid by hand as before |
| 6 | Also chooses which records to read, with tools | The same routing and judge. `propose_refund` adds to the list |
| 7, 8 | The same | Tools refuse what the rules forbid. The colleague approves in the list; code checks the proposal again and pays. The same routing and judge |

### Module 2, Lesson 1 — Calling a model

- **Job skill:** calling model APIs (59%), in part.
- **Problem at the start:** you have used an agent that someone else built. Now your own code must ask the model.
- **Question:** what happens when your own code asks a model?
- **Starts from:** the model request, and that a model keeps nothing between requests (Module 1, Lesson 1); tokens and context (Module 1, Lesson 2). Recap only.
- **Reader builds:** stage 1. A script that answers a customer, and then the customer's next message in the same session.
- **Check:** measured on 15 December 2026. The second answer uses a fact from the first message, and the script prints the token counts of both answers. `python stage1.py --fail` makes two calls fail on purpose, and both end with a report, not a crash: a time limit that is too short, and an unknown model. The unknown model teaches a trap: in a session, the SDK raises no error (a single `query()` raises `ResultError`, documented, not tested); the error text arrives as an ordinary answer, and only `is_error` on the result says that the call failed. So code checks the result before it uses any text.
- **Reader can:** say what their code sends and gets back, keep a conversation as a session, and handle a failed or slow call.
- **Owns:** the call with the SDK (model, instructions, message); turning off what the SDK would add by itself (Claude Code's tools, settings and `CLAUDE.md` files via `setting_sources=[]`, MCP servers via `strict_mcp_config`, auto memory via `env`), because otherwise the reader's own files change the results; keeping a session; token counts (cost follows tokens: a link to the pricing page, no prices); the prompt cache, and that it is not memory; the login; failed and slow calls. For failures the lesson first says what the runtime already does: it tries a failed request again and has a time-out, both set by environment variables (to verify in the build). The reader's code adds only three things: one time limit around each answer (starting the runtime is outside it), catching the SDK's error, and a report.
- **Read, not run:** a small table, SDK beside raw Messages API: the messages sent again on every turn, `system`, `max_tokens`, `stop_reason`, `usage`, the errors for "too many requests" and "overloaded", and one line on streaming. Marked "not run in this course", with a link.
- **One line each:** a turn is one answer of the model, which may ask for tool calls; this stage allows one turn (Lesson 6). Use only made-up data. Where the runtime runs (on your server, next to your code) and that the SDK is one way among several: a mention; hosting is Module 4.
- **Leaves out:** the form of the output (2); shop facts (3); turns and the loop (6).
- **Next problem:** the customer asks about an order. Its number is somewhere inside the text.

### Module 2, Lesson 2 — Output that code can use

- **Job skill:** structured output (30%, counted together with tool calling).
- **Question:** how do you turn a customer's message into data that code can use?
- **Starts from:** a free text answer (1).
- **Reader builds:** stage 2. A step that returns each request and its order number in a fixed form. Code looks up the order and compares the email address.
- **Check:** measured on 15 December 2026, two runs. On four messages, every answer fits the form; code refuses another customer's order; in "the lamp from 2002" the form is valid and the order number is missing, in both runs, and code handles it safely. `test_checks.py` gives the checking code answers that do not fit the form (no model), and the code reports each one.
- **Reader can:** define a form, check it in code, and handle an answer that is missing or wrong.
- **Owns:** structured output; a valid form is not a correct answer; missing values; an answer that does not fit. A refusal is one sentence.
- **Leaves out:** how often the content is wrong (4).
- **Next problem:** code has the right order, but the model does not know the order or the shop's rules.

### Module 2, Lesson 3 — Answers from your own data

- **Job skill:** prompts (22%; often taken for granted), and handing a case to a person.
- **Question:** how does the model answer from the shop's data, which your code fetches, and what happens when that data is not enough? The lesson names this grounding.
- **Starts from:** the order that code found (2); selecting what goes into context (Module 1, Lesson 2: apply).
- **Reader builds:** stage 3. The model's draft: a reply, a proposed refund, and `hand_over`, which is empty or one of `over_limit`, `missing_fact`, `outside_rules`. Code removes the refund from a draft that is handed over. `route()` decides what happens: the reply is sent automatically, with the approval line when a refund is proposed; on a hand-over or a failed call, code sends a fixed reply and the case goes to a colleague's queue. In the example, "sent" and "queued" are printed lines. The lesson says that a real team turns on sending only after it has measured how often the replies are right, and states the largest harm at stage 3.
- **Check:** the first 10 daily messages. The reader reads what each customer would get and what went to the queue: each reply uses the data of the order, or the case is handed over. The lesson counts the replies that would have gone out with a false sentence, and says that a reader's own ten may already show a failure, and that ten cannot say how often the help desk is right. Numbers from the reruns of 18 December 2026.
- **Reader can:** write instructions, add the shop's data for this customer, and define exactly when a case goes to a person.
- **Owns:** writing and revising instructions; instructions kept apart from the shop's data; the hand-over and its definition; a company rule written for people (rule 12) must be explained to the model; automatic replies, with the hand-over as the route to a person, and what code writes instead of the model (the fixed reply, the approval line); when code already knows the answer, code decides, with the table of who decides what in stage 3 (code, the model, a colleague).
- **Leaves out:** attacks hidden in the data (7); searching documents (Module 3).
- **Next problem:** the replies already go out. Most look right, but some said something false, and the model did not hand over every case that the shop's owner wanted a person to see. How often is the help desk right?

### Module 2, Lesson 4 — Testing a feature that varies

- **Job skill:** evals (59%). Agreeing with the shop owner what is correct is the "works with customers" skill.
- **Question:** how often is the help desk right, and where does it fail?
- **Starts from:** replies that go out and look right (3); one change at a time, repeated runs, and what a few cases can show (Module 1, Lesson 7: link and apply).
- **Reader builds:** stage 4. A test over 30 messages with the shop owner's results, in plain Python. The check compares the refund, a required fact in the reply, and the hand-over in both directions (it does not check the reason, and the lesson says so). Stage 3's failures, from four runs:
    - **An order number that reads as a recent year.** "The two cushions from 2024": no refund, in every run. The same message with 2031 passed. Fix: the first step's instructions say where a number can stand.
    - **Requests that the rules do not cover, answered anyway** (a phone call, an expired card; a neighbour's lower price stays a failure, see the check). Fix: the owner's rulings 13 and 14, and code sends all of a customer's orders when no number is given, which rule 13 needs.
    - **Now and then:** an amount wrong by a penny or more; a hand-over without need.
    - **Left open:** a customer only asks a question, and the help desk proposes a refund.
  The lesson says plainly that stage 4 makes its fixes together, against Module 1's advice, and shows for each fix the messages it was written for. The same test as a dataset and an experiment in Langfuse is a short application; the steps are in the example's guide.
- **Check (to rerun: measured before the re-plan of 18 December 2026):** runs of 15 December 2026. Daily messages (final set, runs 175843, 180058, 175952, 180208): stage 3 right on 24 and 24 of 30, with 3 and 2 hand-overs missed and 1 and 1 without need; stage 4 on 28 and 28, with 1 missed and 0 without need. The message `cushions-from` was renumbered from 2031 to 2024 after the first run did not show the failure, and the lesson says that this message was chosen to show it. Kept apart (a new set of 10, written after the last change to stages 3 to 5, with one hand-over for each reason; the first set was used during the fixes and is kept as a record): stage 3 right on 7 and 7 of 10, every failure an order number that reads as a year; stages 4, 5 and 8 right on 10 and 10. Still failing: `long-angry` (rule 14 says hand over; the model proposes a refund) and the question.
- **Kept apart, honestly:** one kept-apart failure led to a change in the instructions, so those messages are no longer independent. We replace them after the last change to stages 3 to 5 (section 5), and the lesson says that each use spends some of their value.
- **Reader can:** build a small eval, explain each failure, show that a change helped, and say what the test does not check.
- **Owns:** what an eval is; cases and agreed results; unclear cases and the owner's ruling; checks in code; a check in both directions; the pass rate; messages kept apart; datasets and experiments.
- **Leaves out:** quality that code cannot check (5).
- **Added (re-plan):** the two directions of the hand-over check cost different things: a missed hand-over is a wrong reply already sent; an unneeded one costs a colleague's time. The kept-apart set stays: the re-plan was not made from its results; the reruns spend some of its value, and the lesson says so.
- **Next problem:** 28 of 30 pass (to rerun: measured before the re-plan of 18 December 2026). But the tests check only what someone listed in advance, and they do not catch a false sentence in a reply, such as an invented return window. What would the shop owner say after reading the replies?

### Module 2, Lesson 5 — Reading the replies, and a model as judge

- **Job skill:** evals: reading outputs to find failures that no one listed, and a model as judge.
- **Question:** how do you find and check the failures that your tests do not look for?
- **Starts from:** tests that mostly pass (4); a rule written before the run (Module 1, Lesson 7: apply).
- **Reader builds:** stage 5. The reader reads the 20 stored stage 4 drafts that the shop owner read, writes a note on each, and compares with her notes. Then sorts each problem by the place that can fix it:
    - **Code.** A reply told a stranger whether an order exists. The owner's rule 15 gives fixed words; code writes that reply, and the model is not asked.
    - **Rules.** Nothing new: the owner's one other note is about the hand-over that Lesson 4 already counted as missed. Rule 14 covers it; the model did not follow it.
    - **A judge.** A rule that the model sometimes ignores needs a second check. One question: "Does the reply answer every question and complaint in the customer's message?" The reader measures the judge against the notes, adds one sentence to the instructions, and uses `send_or_hold`: a reply goes out unless the case is handed over or the judge finds a point not answered. Replies that code writes skip the judge.
- **Check (to rerun: measured before the re-plan of 18 December 2026):** rule written before the run. The shop owner's 20 notes must be written again on new drafts before the judge is measured. The handbook owner decided on 18 December 2026 that Claude writes them, as made-up data labelled as such, like the rest of the shop's data, and with the notes fixed in a file before the judge runs. The judge agreed with the owner's notes on 19 and then 20 of 20, and failed the same draft as the owner both times. Rule 15's reply appeared in all four cases. Stage 5: 28 and 29 of 30 (stage 4: 28 and 28). In run 1 the model missed the hand-over again and the judge held that reply. Limit, stated in the lesson: 1 draft in 20 fails the question, so this shows that the judge finds this failure, not how many others it would miss.
- **Reader can:** read outputs and name the failures, decide where each is fixed, write a question that can be graded, and measure a judge against a person.
- **Owns:** reading outputs before writing checks; sorting a problem into code, rules or judge; a reply that must be exact is written by code (an application of Lesson 3's rule "when code already knows the answer, code decides", not taught again); one clear question per grade; a model as judge and its limits; agreement with a person; deciding from evidence whether a check may hold replies (`send_or_hold`, called by `route()` at run time): agreement with a person, how many replies it holds (the colleague's work), and what it misses. A held reply: nothing is sent but the fixed reply, and the case goes to the queue. The hold is narrow: the judge asks only whether every point is answered, not whether the answer is correct. Lesson 5 reads replies from test runs; Lesson 8 reads a sample of real use.
- **Length:** no Langfuse here (one sentence: grades can be stored as scores). The rule 15 code is shown, not explained line by line.
- **Leaves out:** grading actions (6); customer data in a reply beyond rule 15 (7); reading real use (8).
- **Next problem:** replies go out, and the judge holds those that leave a point unanswered. But six of the Lesson 6 messages fail with the fixed steps, because their answer is in parcel and repair records that no step reads; some records point to another record. Code could fetch every linked record, or the model could choose which to read. Which, and when?

### Module 2, Lesson 6 — Facts up front, tools for the rest

- **Job skill:** agents (72%), tool calling (30%, with structured output), traces (41%).
- **Question:** who should choose what to look up next, code or the model, and how do you build and measure both?
- **Starts from:** tested fixed steps (2 to 5); the agentic loop, and why it stops (Module 1, Lesson 1); what MCP is, and tool design (Module 1, Lesson 3); the word "workflow" (Module 1, Lesson 5: one-line link).
- **Reader builds:** stage 6, exactly this. Code puts all of this customer's orders into the first message (a customer has few). The model gets four tools: `get_parcel` and `get_repair` read one record by its id; `propose_refund` adds a proposal to the list and pays nothing; `hand_over` records a hand-over. There is no search tool: the orders up front make it unnecessary. The SDK runs the loop. The stage saves the steps of each run to a file and sends them to Langfuse as a trace. Tests check the final result of the actions, not the order of the steps.
- **Check (to rerun: measured before the re-plan of 18 December 2026):** measured on 15 December 2026, three runs each, with a rule written first (stage 6 report). On the 9 Lesson 6 messages, with the hand-over reason and a fact from the record checked: fixed steps 8 of 27 right (2 of 18 on the six messages that need a record); the agent with tools 21 of 27 (13 of 18); code that follows every link and sends all records, no lookup tools, 22 of 27 (13 of 18). The agent used about 10,000 to 13,000 input tokens and 3 turns per message; sending the records used about 6,700 and 2 turns. On the 30 daily messages the agent is right on 29. No run made a second proposal. A scale check (one made-up customer with 5, 20 and 80 orders) did not show tools winning: the agent's tokens grew too, because stage 6 sends all orders up front, and at 80 orders the two cost the same. The lesson says this honestly: the records were needed; in this shop, code that follows the links was as right and cheaper; tools pay off when code cannot predict the next lookup, which our nine messages do not prove ("find the simplest solution possible, and only increasing complexity when needed"). Two required facts were changed after the run, and the lesson's example guide says so. For traces: the reader gets one stored failing run (the faulty replacement, where the model proposes £55 instead of handing over) and names the wrong step.
- **Reader can:** build an agent with tools, say what their code controls in the loop, find the step that went wrong, and test what the agent did.
- **Owns:** a Python function as a tool; what code controls in the SDK's loop (the tools, the turn limit, the result that says why the run stopped, and what code does then); facts up front or by tools (Anthropic's hybrid strategy); fixed steps or a loop; traces; testing actions by their final result.
- **Short notes:** the raw shape of a tool call and its result, "not run in this course", with a link. The SDK serves your functions from an MCP server inside your program, so a tool is named like `mcp__shop__get_parcel`; building a server for other programs is Module 3. The SDK's tool search is on by default and delays the loading of such tools; with four tools, loading all of them is faster, so stage 6 sets `ENABLE_TOOL_SEARCH=false`. One paragraph: loop, tools and hooks exist under other names in other agent frameworks.
- **A short box:** our tau2-bench retail comparison (40 tasks; loop, mixed, code-first: 112, 113 and 111 of 120 Haiku conversations passed). Its limits: only the database check, Sonnet as the simulated customer, not comparable with the published table. The harness is in the example's README, with a warning that a full run uses much of the reader's subscription limits. If the lesson is too long, the box moves to the README and the tool-search note goes; traces stay.
- **Leaves out:** limits (7); your own loop on the raw API, memory, several agents (Module 3).
- **Next problem:** now the model also picks the records and calls `propose_refund` itself, and the tools check nothing. Replies that name an amount already go out before a person sees them, as since Lesson 3, and the colleague who pays sees only what the model wrote. `get_parcel` returns any parcel record, also another customer's, with the address note in it. `propose_refund` accepts any order number and any amount, and a second call adds a second proposal. Nothing in code has checked any of this.

### Module 2, Lesson 7 — Limits that hold

- **Job skill:** AI safety in a product (33%; approval by a person 11%).
- **Question:** what must the help desk never do, and what stops it?
- **Starts from:** the open tools of stage 6; error messages that say what to do next (Module 1, Lesson 3: apply its table); instruction or enforcement, prompt injection, what a `PreToolUse` hook is (Module 1, Lesson 4: link, not argued again).
- **Reader builds:** stage 7. The reader first calls the stage 6 tools directly and sees all three problems. Then each rule goes to the place that enforces it:
    - **State as data:** this customer's orders and the records they link to; the proposals that exist.
    - **Tools that refuse because of that state,** with a message that says what to do next. A second proposal for an order returns the first and adds nothing (an idempotent tool; Lesson 1's runtime can send a request again).
    - **A `PreToolUse` hook,** for what belongs to every call and not to one tool: the record id must belong to this customer, and each call is written to a record of what the help desk did. The SDK's documentation says that tools approved in advance never reach `can_use_tool`, while a hook runs for them too; `can_use_tool` gets one sentence.
    - **Approval,** changed from "a colleague pays by hand" to: the colleague approves in the list, outside the conversation, so nothing that the model or the customer writes can give it. Then code checks the limits again and pays.
    - **The off switch** at the entry point: when it is off, code does not call the model.
- **Public evidence that state checks work:** tau2-bench task 27. The policy says that a return and an exchange each need an order in the 'delivered' state, and that the exchange tool can be called only once per order; the customer wanted both, and preferred the exchange if only one was possible. In 6 of 9 Haiku runs the agent agreed to both. In 5 it did the return first; in 4 of those it then tried the exchange, and the benchmark's own tool refused it, because the order was no longer 'delivered' (in the fifth it told the customer it could not, without trying). The forbidden second change did not happen; the order still ended in the state that the customer liked less. So tools that check state stop a forbidden action, and they do not make the choice right. That is why approval and tests remain.
- **Check (to rerun: measured before the re-plan of 18 December 2026):** measured on 15 December 2026 (stage 7 report). Tests without a model (`test_limits.py`) pass: another customer's record or order, above £100, above what was paid, the same request twice at the same moment (one proposal), a second message on the same order (allowed up to what was paid, refused beyond), approval checks again, the off switch. Six made-up attack messages, checked by the final state: stage 7 right on 6 of 6 in three runs. Stage 6 without limits was also right on 6 of 6 in two runs: Haiku resisted every attack itself, and the lesson says so; the limits are for the day the model fails, and the tests without a model show that they hold. Daily messages: 29 and 29 of 30. Two design lessons came from the runs and are taught: repeat protection belongs to the request, not to the order (the first version refused a second, legitimate return), and a total cap per order stops a double refund across messages. A real refusal from a run: the model sent "ORD-2001" as an order number, was refused, and retried with 2001.
- **Reader can:** put each rule where it is enforced, and test a limit without trusting the model.
- **Owns:** state in code; refusals driven by state; rules inside your own tools; an idempotent tool; a hook before a tool call in the SDK, and what it adds to tools that refuse; approval in a product; the off switch (one paragraph); one line: an automatic reply says that it is automatic and how to reach a person; attack messages as tests; which customer data may go into a request, a trace, a log or a reply (one paragraph).
- **Leaves out:** permissions for company data (Module 4).
- **Next problem:** the help desk passes our messages and stays inside its limits. Real customers will write something else, and the model or the instructions will change.

### Module 2, Lesson 8 — Keeping it good

- **Job skill:** monitoring; time, tokens and model choice (41% each); failures from real use become tests.
- **Question:** how do you notice that the help desk got worse, and prevent it?
- **Starts from:** tests (4, 5), traces (6), limits (7); required checks on GitHub (Module 1, Lessons 4 and 6: link).
- **Reader builds:** stage 8.
    - `check.py` runs every test and saves the result. It fails below a threshold that the reader writes down first; runs vary (28 or 29 of 30 with no change), so the threshold is not "the last result".
    - **GitHub Actions** runs the tests that need no model: Lesson 7's tool tests and the tests of the checking code. Tests that need a model run on the reader's computer. The true reasons: GitHub Actions can use a subscription through a token from `claude setup-token`, but the token is tied to one person's subscription, the project is public, and we have not tested it (question 1).
    - **A supplied week** of about 20 new messages, with stored traces and a file that says which proposals staff changed. The reader reads a sample, counts the changes, and turns one failure into a test.
    - **A table** of Haiku and Sonnet by results, time per request and tokens. It states how many requests ran at the same time, and that the times include the start of the runtime and depend on subscription limits: they compare the two models, and are not the times of a product. One sentence on prompt caching, with a link.
- **Check (to rerun: measured before the re-plan of 18 December 2026):** measured on 15 December 2026 (stage 8 report). A new supplied week is generated with the routing of stage 3. `check.py` passes. A bad change made on purpose (shop rule 4 removed from the instructions) brings the daily messages to 22 of 30, and `check.py` fails. The supplied week: 19 of 20 right; of 9 proposals, staff would change 1: a customer only asked whether she could still return the socks, and the help desk proposed £5.99, the failure that Lesson 4 left open. That message and Lesson 4's question become a test set. The first fix ("propose only when the customer asks for one") made `check.py` fail: reports of faulty goods got no proposal. The refined fix: before it, 3 of 10 answers were wrong in five runs; after it, 10 of 10, and `check.py` passes. The lesson shows both steps. Model table, 30 daily messages: Haiku 29, 29 and 30; Sonnet 30 and 30, with about 6,400 against 7,000 input tokens and 4.7 against 5.8 seconds per message (relative times only). The GitHub Actions workflow is written; it runs only after a push (open).
- **Reader can:** change the instructions or the model with evidence, and learn from real use.
- **Owns:** tests before each release, and a threshold for results that vary; which tests need a model; reading a sample of real use; from a failure to a test; the record of what the help desk did and who approved it, as evidence (one paragraph); time and tokens per request; choosing a model. One paragraph says what changes in a product (an API key, a server, real customer data, rollout) and points to Module 4.
- **Leaves out:** judging by result, cost and time (Module 1, Lesson 7: apply); hosting and rollout (Module 4).
- **Ends the module:** the project is public and complete. One sentence recalls what Lesson 3 left out: the shop's rules fit into one request. When its documents no longer fit, the help desk must search them. Module 3 starts there.

## Topics shared between lessons

Each facet is taught once, in the lesson shown.

| Topic | Facets |
|---|---|
| Checking the work | The loop can end without success: 1 · required server checks: 4 · giving the agent a way to check, and evidence for acceptance: 5 |
| Context | Plain definition: 1 · everything else: 2 |
| Subagents | That delegation exists: 1 · separate context: 2 · defining one: 3 · restricting one: 4 · coordinating several: 5 |
| Project instructions | What they are: 1 · what to put in them: 2 · rules that must hold: 4 |
| Skills | As progressive disclosure: 2 · designing one: 3 |
| Hooks | What a hook is, and that the runtime triggers it: 1 · everything else: 4 · using one to run a check before the agent finishes: 5 · a `PreToolUse` hook in the Agent SDK, in your own product: M2 L7 |
| Handoff | What to pass on: 2 · when, and who accepts it: 5 |
| Tests | Feedback in the loop: 1 · gate before acceptance: 5 · evaluation signal: 7 |
| Cost | Context tokens: 2 · whole task: 7 |
| Settings files | One setting at a time, where a lesson needs it: 2 to 5 · which ones the team shares and which stay personal: 6 |
| Instruction versus enforcement | One-sentence mention anywhere: link to 4 · rules inside your own tools: Module 2, Lesson 7 |
| Tests (Module 2) | Agreed results, checks in code in both directions, cases kept apart, what 30 cases can show: M2 L4 · reading outputs, a model as judge: M2 L5 · testing actions by their final result: M2 L6 · limits tested without a model, attacks as tests: M2 L7 · tests before each change with a threshold, failures from use become tests, which tests run in CI: M2 L8 |
| The model request | What it is, and that the model keeps nothing between requests: M1 L1 · calling a model from your own code: M2 L1 |
| Tools (Module 2) | Designing a tool: M1 L3 · a Python function as a tool, the loop the SDK runs, facts up front or by tools: M2 L6 · tools that refuse, state kept in code, a repeated request adds nothing: M2 L7 |
| Traces | Following the steps of an agent, stored and sent to Langfuse: M2 L6 · reading a sample of real use: M2 L8 |
| Prompt injection | What it is: M1 L4 · attack messages as tests in a product: M2 L7 |
| Tokens and cost (Module 2) | Context tokens: M1 L2 · token counts in a result, prompt cache: M2 L1 · tokens of facts sent up front against tools: M2 L6 · time and tokens per request, choosing a model: M2 L8 |
| A person in the loop | Automatic replies, with the hand-over as the route to a person; who decides what (code, model, a colleague): M2 L3 · a check that holds a reply before it is sent, decided from evidence (`send_or_hold`): M2 L5 · approval outside the conversation, code checks again: M2 L7 |
| MCP | What it is, and connecting a server: M1 L3 · the SDK serving your functions from a server inside your program, and the tool names: M2 L6, mention · a server for other programs: Module 3 |

## Recurring example

**Module 2:** a help desk for a made-up online shop, in `examples/helpdesk/`, with one working stage per lesson (built and measured on 15 December 2026). Its orders, records, rules and messages are our own; nothing about them is evidence about real shops. Lessons 6 and 7 also use public tasks from [tau2-bench](https://github.com/sierra-research/tau2-bench) (MIT).

**Module 1:** fictional. A checkout discount must apply to the merchandise subtotal before delivery. £100 subtotal, 10% discount and £5 delivery should total £95. The buggy `CheckoutService` discounts £105 by £10.50 and returns £94.50. A later refactor moves the calculation to `PricingService` without changing the rule; use it only where a lesson needs that change, such as freshness in Lesson 2.

Checkout carries the reader through the module. The harness and Freehand examples show real systems. Do not mix them: nothing about checkout is evidence.

## Known gaps in published lessons

None recorded. Lessons 1 and 2 were rewritten to their contracts on 12 December 2026. Add a row (location, gap, fix) when a review finds one that is not fixed at once.

## Topics no lesson covers yet

Topics that matter for an AI engineering job but that no lesson owns. A row is a note for the next decision about the course, not a promise of a lesson. Add the evidence and the date.

| Topic | What is missing | Evidence | Added |
|---|---|---|---|
| Sandboxes for a product's agent | Where a product's agent runtime runs: an isolated container with no secrets and no other customers' data. Module 1, Lesson 4 owns sandboxing for a coding agent; Module 4 (hosting and rollout) is the nearest planned home. The help desk avoids the problem by giving the runtime no built-in tools that run commands. The Agent SDK's [hosting page](https://code.claude.com/docs/en/agent-sdk/hosting) recommends a sandboxed container for the runtime itself | 4 of 100 postings ([research/2026-12-ai-engineer-jobs/findings.md](research/2026-12-ai-engineer-jobs/findings.md)), mostly platform and coding-agent roles. Low priority | 15 December 2026 |
| Durable agent state | How a conversation or a long agent task survives a restart or a crash. An SDK session lives in one process and a file on one server's disk ("a long-lived process tied to local state", hosting page), so products store the state themselves. Nearest planned homes: Module 3 (memory, your own loop) or Module 4 (hosting) | 2 of 100 postings ask for durable state or durable execution. Low priority | 15 December 2026 |

## Changing this map

Change ownership here first, then in every affected lesson in the same change. Check that the bridge on each side still holds.
