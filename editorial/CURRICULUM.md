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

**Goal of the module:** after Module 2, a software engineer can build an AI feature, show with tests how well it works, and limit the harm that it can do. The reader also has a public project to show in a job application. The approved outline, with the learner's view of each lesson, the trial results and the sources, is [drafts/module-2-outline.md](drafts/module-2-outline.md) (approved by the owner on 15 December 2026). For its Lessons 3 to 8 it is superseded by these contracts and by [drafts/module-2-replan-automation.md](drafts/module-2-replan-automation.md) (approved by the owner on 18 December 2026): the help desk sends its replies automatically from stage 3. On 18 December 2026 the owner also split Lesson 4 in two, so the module has nine lessons: the outline's and the re-plan's Lessons 5 to 8 are Lessons 6 to 9 here, with the same content, and the stage files follow the lesson numbers (there is no `stage4.py`).

| Lesson | Status | Question | Ends on (the bridge) |
|---|---|---|---|
| 1. Calling a model | [Published](../docs/building-ai-features/01-calling-a-model.md) | What happens when your own code asks a model? | The customer asks about an order, and its number is somewhere inside the text |
| 2. Output that code can use | [Published](../docs/building-ai-features/02-output-that-code-can-use.md) | How do you turn a customer's message into data that code can use? | Code has the right order, but the model does not know the order or the shop's rules |
| 3. Answers from your own data | [Published](../docs/building-ai-features/03-answers-from-your-own-data.md) | How does the model answer from the shop's data, which your code fetches, and what happens when that data is not enough? | The replies already go out. Most look right, but some said something false, and not every case that needed a person reached one |
| 4. Testing a feature that varies | [Published](../docs/building-ai-features/04-testing-a-feature-that-varies.md) | How often does the help desk pass a check of its answers, and why does it fail? | The score is known and each failure has a cause and a place where it can be changed, but two runs of the same help desk already differ. How do you show that a change fixed a failure, and that the difference is not chance? |
| 5. Showing that a change helped | Planned (drafted) | How do you show that a change fixed a failure, and that the difference is not chance? | The tests check only what someone listed in advance: a reply can pass and still tell the customer something false |
| 6. Reading the replies, and LLM-as-a-judge | Planned | How do you find and check the failures that your tests do not look for? | Some answers are in records that no fixed step reads. Should code or the model choose what to read? |
| 7. Facts up front, tools for the rest | Planned | Who should choose what to look up next, code or the model, and how do you build and measure both? | The model now picks the records and proposes refunds itself, and the tools check nothing |
| 8. Limits that hold | Planned | What must the help desk never do, and what stops it? | Real customers will write something else, and the model or the instructions will change |
| 9. Keeping it good | Planned | How do you notice that the help desk got worse, and prevent it? | Closes the module: when the shop's documents no longer fit into one request, the help desk must search them |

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
- **Mentions only:** evaluation datasets, model judges and telemetry. Module 2 teaches them for AI features (Lessons 4 to 7 and 9).
- **Leaves out:** metrics that concern context alone (2).
- **Harness example:** `bench/README.md` and `docs/tickets/CH-49.md`: plain Claude Code against dev-harness. Two runs per cell, described there as "a first look, not a benchmark result"; keep that caveat.
- **Freehand example:** its paper argues that presets help weaker models and hold back frontier ones. The results are the authors' own.

## Module 2 lesson contracts

Approved by the owner on 15 December 2026 (Lessons 1 to 5 of that day's numbering) and the same day after its stages 6 to 8 were built and measured (its Lessons 6 to 8). The outline, with the evidence behind each check, is `editorial/drafts/module-2-outline-fable.md` (the same outline as `drafts/module-2-outline.md`, with the run reports; for its Lessons 3 to 8 superseded by the re-plan of 18 December 2026); the run reports are kept outside the repository. Both files keep the numbering from before the split of 18 December 2026: their Lesson 4 is Lessons 4 and 5 here, their Lessons 5 to 8 are Lessons 6 to 9, and their stage numbers from 4 on are one lower than the stage files.

### Module 2: who decides and who acts

| Lessons | The model | Code and people |
|---|---|---|
| 1, 2 | Reads a message | Code finds the order and checks that it belongs to the customer |
| 3, 4, 5 | Writes the reply, proposes a refund, chooses a hand-over with a reason | Code sends the reply, or, on a hand-over or an error, sends a fixed reply and puts the case in a colleague's queue (`route()`). Code adds the approval line to a reply with a proposal. A colleague approves each proposal and pays by hand in the shop's admin page (rule 12) |
| 6 | The same | Code writes the one reply that must be exact (rule 15). A judge holds a reply that leaves a point unanswered; the case goes to the queue. Refunds are paid by hand as before |
| 7 | Also chooses which records to read, and records the proposal and the hand-over, all with tools | Code turns the tool calls into the same answer; the same routing and judge. The tools check nothing |
| 8, 9 | The same | Tools refuse what the rules forbid. The colleague approves in the list; code checks the proposal again and pays. The same routing and judge |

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
- **One line each:** a turn is one answer of the model, which may ask for tool calls; this stage allows one turn (Lesson 7). Use only made-up data. Where the runtime runs (on your server, next to your code) and that the SDK is one way among several: a mention; hosting is Module 4.
- **Leaves out:** the form of the output (2); shop facts (3); turns and the loop (7).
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
- **Reader builds:** stage 3. The model's answer: a reply, a proposed refund, and `hand_over`, which is empty or one of `over_limit`, `missing_fact`, `outside_rules`. Code removes the refund from an answer that is handed over. `route()` decides what happens: the reply is sent automatically, with the approval line when a refund is proposed; on a hand-over or a failed call, code sends a fixed reply and the case goes to a colleague's queue. In the example, "sent" and "queued" are printed lines. The lesson says that a real team turns on sending only after it has measured how often the replies are right, and states the largest harm at stage 3.
- **Check:** the first 10 messages of the main test set (the code calls the set `daily`). The reader reads what each customer would get and what went to the queue: each reply uses the data of the order, or the case is handed over. The lesson counts the replies that would have gone out with a false sentence, and says that a reader's own ten may already show a failure, and that ten cannot say how often the help desk is right. Numbers from the reruns of 18 December 2026.
- **Reader can:** write instructions, add the shop's data for this customer, and define exactly when a case goes to a person.
- **Owns:** writing and revising instructions; instructions kept apart from the shop's data; the hand-over and its definition; a company rule written for people (rule 12) must be explained to the model; automatic replies, with the hand-over as the route to a person, and what code writes instead of the model (the fixed reply, the approval line); when code already knows the answer, code decides, with the table of who decides what in stage 3 (code, the model, a colleague).
- **Leaves out:** attacks hidden in the data (8); searching documents (Module 3).
- **Next problem:** the replies already go out. Most look right, but some said something false, and the model did not hand over every case that the shop's owner wanted a person to see. How often is the help desk right?

### Module 2, Lesson 4 — Testing a feature that varies

Split on 18 December 2026 (owner's decision): this lesson keeps the eval and the measurement of stage 3. Showing that a change helped is Lesson 5.

- **Job skill:** evals (59%). Agreeing with the shop owner what is correct is the "works with customers" skill.
- **Question:** how often does the help desk pass a check of its answers, and why does it fail?
- **Starts from:** replies that already go out: most look right, some told the customer something false, and not every case that needed a person reached one (3); repeated runs, and what a few cases can show (Module 1, Lesson 7: link and apply).
- **What a failure means:** nobody reads a reply before the customer does. So every failing case is a reply that a real customer would already have received, or a case that a colleague had to handle for nothing. The lesson says so at the start and reads every failure this way.
- **Reader builds:** the eval, not a stage: `evaluate.py`. There is no stage 4 and no `stage4.py`; stage files follow lesson numbers, and the next stage is Lesson 5's `stage5.py`. A test over 30 messages (the main test set; the code calls it `daily`) with the shop owner's agreed results, in plain Python.
    - **Why ordinary tests do not work:** the same message gives different replies from run to run, and a reply has no single right wording.
    - **Who decides the right result:** the agreed results (`shop/owner_results.json`), and the owner's rulings for the cases that the rules leave unclear.
    - **What code checks in an answer:** `eval_answer()` compares four things in the model's answer: the refund, the hand-over in both directions, the reason of a hand-over (compared for every set since 18 December 2026), and a required fact in the reply. The test checks the model's answer; the route that `eval_run()` saves beside it (`eval_route()`, which calls the product's `route()`) shows what the customer got: the model's reply, or the fixed reply and a case in the queue. The two directions of the hand-over check cost different things: a missed hand-over is the model's own reply, already sent, where the owner wanted a person; an unneeded one is the fixed reply and a colleague's time. The check does not see a false sentence in a reply: an answer with the right refund and hand-over passes (Lesson 3 showed one, `no-number`), and the lesson says so where it shows the check. `refund_order` is not compared: the model's answer has no field for an order. The lesson names the two kinds of grader once: a code-based grader, and LLM-as-a-judge; it does not teach the judge (6).
    - **First-step notes:** `eval_run()` also saves what the first step returned for each message, and prints a note when its order numbers differ from the owner's `order_numbers` (`eval_first_step()`). The recorder `eval_record_first_step()` is installed in place of `stage2.check_requests` only while `eval_run()` runs. The note does not count towards right or wrong, because the pass rate is about what the customer got.
    - **Names:** every function of the eval is named `eval_*` (RUNBOOK section 7), and the lesson says once that the product never calls them.
    - **Stage 3's failures, grouped by cause, and where each cause can be changed** (the v3 runs of 18 December 2026; the lesson says for each failure what the customer got): (1) the customer wrote the order number, but the first step missed it: `cushions-from` and `question-only` in both runs; measured by the first-step note, which also shows the miss for `compensation` and `card-expired` in both runs (each right in one run, and in the other failed only for a missed hand-over, cause 2). It can be changed in the first step's instructions. (2) A request outside the rules, answered: `long-angry`, `pay-how` and `phone-number` in both runs, `compensation` in run 1, `card-expired` in run 2. It can be changed in the instructions: rule 14's examples. (3) Faulty goods that the rules decide, handed over (`missing_fact`): `bag-faulty` and `plate-cracked` in both runs, `both-reasons` in run 1. Rule 14 for the repair cases; for `bag-faulty` the cause is not known. (4) A wrong sum: `two-orders` in run 1 (£11.40 for £6.40). Not changed: wrong in one run of two, and moving sums into code changes the design (see Open design ideas). Separately, the false sentence "no order was found" reached 5 of 30 customers in each run, including `no-number` (counted right) and `phone-number`, where the customer wrote no number and stage 3's code looks up nothing; that is changed in the code that fetches the orders. The cause table has the columns cause, messages, what the customer got, what the owner expected, where it can be changed.
- **Check:** measured on 18 December 2026 (v3), with the success rules written before the runs. These runs replace every earlier Lesson 4 number. Stage 3 on the main test set, two runs: right on 20 and 22 of 30, with 4 and 4 hand-overs missed and 3 and 2 unneeded hand-overs, 25 and 26 replies sent and 5 and 4 cases queued. No hand-over had a wrong reason. The two runs of the same stage differ by two messages. The message `cushions-from` was renumbered from 2031 to 2024 after a first run did not show the failure, and the lesson says so. Earlier numbers, kept as a record and not used: the first and second runs of 18 December 2026 (stage 3 on 25 and 22 of 30 in the second), and the runs of 15 December 2026, made before the re-plan.
- **Reader can:** build a small eval, explain each failure and its cause, say where each cause can be changed, and say what the test does not check.
- **Owns:** what an eval is; cases and agreed results; unclear cases and the owner's ruling; checks in code; a check in both directions, and what each direction costs when replies are sent; the pass rate; grouping failures by cause, with a cause measured by a note that is not counted; LLM-as-a-judge, named once.
- **Leaves out:** showing that a change helped, messages kept apart, datasets and experiments (5); quality that code cannot check, and LLM-as-a-judge (6).
- **Next problem:** the score is known (stage 3: 20 and 22 of 30), and each failure has a cause and a place where it can be changed: the first step's instructions, the rules, the code. But two runs of the same help desk already differ by two messages. How do you show that a change fixed a failure, and that the difference is not chance?
- **Section plan:** [drafts/m2-lesson-4-plan.md](drafts/m2-lesson-4-plan.md), written before the split. Its sections 1 to 4 are this lesson; its sections 5 and 6 are Lesson 5.

### Module 2, Lesson 5 — Showing that a change helped

New on 18 December 2026 (owner's decision): the second half of the Lesson 4 that was planned until then.

- **Job skill:** evals (59%): comparing two versions with repeated runs, and datasets and experiments in an eval tool.
- **Question:** how do you show that a change fixed a failure, and that the difference is not chance?
- **Starts from:** the eval, the pass rate of stage 3 and its failures by cause (4); one change at a time, repeated runs, and what a few cases can show (Module 1, Lesson 7: link and apply).
- **Reader builds:** stage 5 (`stage5.py`), and compares it with stage 3.
    - **What each stage 5 change was written for** (design, from `stage5.py` and the owner's rulings; not a result):
        - **The first step's instructions say where a number can stand** ("the lamp from 2002": an order number, not a year). Written for the messages where the number follows the goods without the word "order": `cushions-from`, `question-only`, `card-expired`, `compensation`.
        - **The owner's rulings 13 and 14, added to the rules.** Rule 13: goods named without a number (`no-number`, `phone-number`), and faulty goods with a second reason (`both-reasons`). Rule 14: requests that the rules do not cover go to a person (`compensation`, `card-expired`, `pay-how`, `phone-number`), and saying "repair first" is not a hand-over (`both-reasons`, `plate-cracked`). The owner also expects a hand-over for `long-angry` (a neighbour's lower price), which rule 14's examples do not name.
        - **Code sends all of a customer's orders when no number is found,** which rule 13 needs (`no-number`, `phone-number`). This closes Lesson 3's `no-number` thread: the prompt no longer holds an empty `{}`.
    - **Said plainly:** stage 5 makes these changes together, against Module 1's advice, and the lesson shows for each change the messages it was written for. Two of them overlap: when the first step still misses a number, code now sends all of the customer's orders. `stage5.find_orders` runs Lesson 2's `check_requests`, as stage 3's first step does.
    - **Showing that a change helped:** stage 5 against stage 3, two runs each, read message by message with `eval_compare()` (`python evaluate.py compare`), which also lists the messages that are wrong in both runs with different problems.
    - **Which change helped:** one change per run. Stage 5 with one change removed, two runs each (an ablation).
    - **Messages kept apart:** the main test set is the development set, the one that the changes were made from; the messages kept apart (a holdout) were not used for any change.
    - **Datasets and experiments in Langfuse** (`langfuse_eval.py`): `upload` stores the main test set and the agreed results as a dataset; `eval_experiment()` runs one stage on every item, with `eval_task()`, `eval_right()` and `eval_pass_rate()` (the Langfuse score names stay `right` and `pass_rate`). A dataset in a tool is a copy: when the agreed results change, it must be uploaded again. The steps are in the example's guide, and plain Python stays the first way.
- **Check:** measured on 18 December 2026 (v3), with the success rules written before the runs; the same runs as Lesson 4's. Main test set, two runs each: stage 3 right on 20 and 22 of 30; stage 5 on 27 and 27, with 1 and 1 hand-overs missed and 1 and 1 unneeded, 24 and 24 replies sent and 6 and 6 cases queued. No hand-over had a wrong reason. Stage 5 makes no message wrong that stage 3 had right in the same pair. `cushions-from`, `phone-number`, `pay-how` and `plate-cracked` are wrong in both stage 3 runs and right in both stage 5 runs; `compensation`, `two-orders` and `both-reasons` (run 1) and `card-expired` (run 2) are wrong in one stage 3 run and right in both stage 5 runs. The stage 5 runs on the main test set have no first-step note. Not fixed, wrong in all four runs: `long-angry` (a proposal of £9.00 and no hand-over), which stays an open failure, and the lesson says so: rule 14's examples get no price comparison, because that would be one more change made from a test result (owner's decision of 18 December 2026); `question-only`, wrong with another problem: once the order is found, the help desk proposes £29.80 to a customer who only asked; and `bag-faulty` (an unneeded hand-over), for which no change was written. No change was written for `two-orders` either: its sum was wrong in one stage 3 run only. Kept apart: stage 3 right on 7 and 8 of 10 (`k2-teapot-from` and `k2-one-scarf` in both runs, `k2-lamp-question` in run 1; the first step found no number for each of the three in both runs), stage 5 on 10 and 10; `k2-glass-cracked` passes in stage 3 with the same note; in stage 5's first run the first step missed the number of `k2-one-scarf`, and the answer was right. Stage 5 with one change removed, two runs each on the main test set: without the first step's new sentence 26 and 27 of 30, without the code that sends all orders 27 and 27. Without the sentence, the first step found no number for `question-only`, `card-expired`, `compensation` and `cushions-from` in both runs, and the last three were still right; the one extra failure is a sum wrong by a penny (`typo`, £6.39 for £6.40, run 1), which neither change touches. Without the code that sends all orders, `no-number` again says that no order was found, and passes. So each of the two changes alone fixes `cushions-from`, and from two runs it is unclear whether a variant is worse than the complete stage 5. The rulings were not removed, because the agreed results follow them. Langfuse (SDK 5.3.0, Langfuse Cloud), one experiment for each stage, 30 items: `pass_rate` 0.800 for stage 3 and 0.900 for stage 5; the stored output holds the answer and the route. The first stage 5 experiment scored 0.800, because the dataset in Langfuse was a stale copy from before the stages were renumbered; after the dataset was uploaded again, 0.900. The lesson uses this as its example of a stale copy. Earlier numbers, kept as a record and not used: the second runs of 18 December 2026 (then "stage 4": 27 and 28 of 30; kept apart 10 and 10; one change removed 25 and 27, and 26 and 27; `pass_rate` 0.767 and 0.900), the first runs of that day, and the runs of 15 December 2026.
- **Kept apart, honestly:** there are two sets. The first (`kept_apart_used.json`) was run during the fixes, and one of its failures led to a change in the instructions, so it is no longer independent; it is kept as a record. The second (`kept_apart.json`, 10 messages, one hand-over for each reason) was written after the last change that was made from test results, and is the set that the lesson uses. The re-plan of 18 December 2026 was not made from its results, so the set stays; but it has been run before, the reruns show it to us again, and the lesson says that each use spends some of its value: after a change made because of a kept-apart message, new messages are needed. The lesson also says that we wrote the set knowing the failures of the main test set, so it tests new messages of a known kind.
- **Reader can:** show with repeated runs that a change helped, find which change helped by removing one at a time, keep messages apart and say what each use of them costs, and run the same test as a dataset and an experiment in a tool.
- **Owns:** comparing two versions message by message, with two runs each; one change per run (ablation); messages kept apart (holdout) and the development set; datasets and experiments, and that a dataset in a tool is a copy.
- **Leaves out:** quality that code cannot check (6); a threshold before each release (9).
- **Next problem:** the score is known (stage 5: 27 and 27 of 30), and stage 5 is better than stage 3. But the tests check only what someone listed in advance, and they do not catch a false sentence in a reply: "no order was found" passed the test. What would the shop owner say after reading the replies?
- **Section plan:** none of its own: sections 5 and 6 of [drafts/m2-lesson-4-plan.md](drafts/m2-lesson-4-plan.md), written before the split and kept as a record.

### Module 2, Lesson 6 — Reading the replies, and LLM-as-a-judge

- **Job skill:** evals: reading outputs to find failures that no one listed, and LLM-as-a-judge.
- **Question:** how do you find and check the failures that your tests do not look for?
- **Starts from:** tests that mostly pass (4, 5); automatic replies, `route()` and the fixed reply (3: apply); a rule written before the run (Module 1, Lesson 7: apply); failing closed (Module 1, Lesson 4: apply, one sentence).
- **Reader builds:** stage 6. The reader reads 20 stored replies that stage 5 sent to customers, writes a note on each, and compares with the shop owner's notes. The replies are chosen by a rule written before the notes (the first 20 sent, in file order, of Lesson 5's first stage 5 run, `20261218-195824-stage5.json`: 24 replies sent and 6 cases queued). Then sorts each problem by the place that can fix it:
    - **Code.** A reply that must be exact, where code already knows the case: an order that is not found for the customer's email address. The owner's rule 15 gives fixed words; code writes that reply, and the model is not asked. Whether the new reading shows a reply that told a stranger about an order: to fill in from the reruns.
    - **Rules.** A problem that the owner has not ruled on, or that the instructions do not state, gets a ruling or a sentence. What the new notes ask of the rules: to fill in from the reruns. A rule that exists and that the model did not follow is not a rules problem: it leads to the judge.
    - **A judge.** A rule that the model sometimes ignores needs a second check. One question: "Does the reply answer every question and complaint in the customer's message?" The reader measures the judge against the notes and against their own grades, and adds one sentence to the instructions. Then `route()` in `stage6.py` calls the judge at run time for each reply that the model wrote and that would be sent, and `send_or_hold` decides: the reply goes out unless the judge finds a point not answered or gives no grade. A handed-over case and a reply that code writes skip the judge.
    - **Left open.** A proposal for a customer who only asked a question (`question-only`, open after stage 5 in both of Lesson 5's runs) is listed as left open, with its count from the runs, and the lesson says why in its own words: stage 6 already makes three changes, and one more would hide which one helped.
- **Check (to rerun: measured before the re-plan of 18 December 2026):** rules written before the runs. The shop owner's 20 notes must be written again on new replies before the judge is measured. The handbook owner decided on 18 December 2026 that Claude writes them, as made-up data labelled as such, like the rest of the shop's data; that the handbook owner reads them, and may correct one, before they are fixed in a file (each correction is recorded in the file); and that they are fixed before the judge runs. The rule for letting the judge hold replies, set by the owner before the runs: in both agreement runs the judge marks every gap that the owner's notes mark, and marks at most 1 of the 20 graded replies that the owner passed (X = 1); in each run of stage 6 on the 30 messages of the main test set it holds at most 3 of the sent replies without need (Y = 3). If the notes do not show a failure that stage 6 was built for, the lesson reports what they show, keeps stage 6 as built, and says that the fix came from an earlier reading. All to fill in from the reruns: the judge's agreement with the owner's notes in two runs, with the gaps that it missed and the gaps that only it marked; rule 15's reply for each message whose order is not found for the customer; stage 5 and stage 6 on the 30 messages of the main test set, two runs each, with the route of each message: replies sent, replies held by the judge, and for each held reply whether the owner's expected result also wanted a person. The lesson reports two things apart: how many answers were right, and what each customer got. Limits, stated in the lesson: a model wrote the owner's notes, so the agreement shows the method and not agreement with a person (the reader's own grades do that); the judge is the same model as the writer; and with few failing replies in twenty, the runs show which failures the judge finds, not how many it would miss.
- **Reader can:** read outputs and name the failures, decide where each is fixed, write a question that can be graded, measure a judge against a person, and decide from evidence whether a check may hold replies.
- **Owns:** reading outputs before writing checks; sorting a problem into code, rules or judge; a reply that must be exact is written by code (an application of Lesson 3's rule "when code already knows the answer, code decides", not taught again); one clear question per grade; LLM-as-a-judge and its limits; agreement with a person; deciding from evidence whether a check may hold replies (`send_or_hold`, called by `route()` at run time): agreement with a person, how many replies it holds (the colleague's work), and what it misses. A held reply: nothing is sent but the fixed reply, and the case goes to the queue. The hold is narrow: the judge asks only whether every point is answered, not whether the answer is correct. Lesson 6 reads replies from test runs; Lesson 9 reads a sample of real use.
- **Length:** no Langfuse here (one sentence: grades can be stored as scores). The rule 15 code is shown, not explained line by line.
- **Leaves out:** grading actions (7); customer data in a reply beyond rule 15 (8); reading real use (9).
- **Next problem:** replies go out, and the judge holds those that leave a point unanswered. But the help desk reads only a customer's orders. Some customers ask about a parcel or a repair, and the answer is in records that no step reads; some records point to another record. Code could fetch every linked record, or the model could choose which to read. Which, and when? (Lesson 7 gives the count of messages that fail.)
- **Section plan:** [drafts/m2-lesson-6-plan.md](drafts/m2-lesson-6-plan.md).

### Module 2, Lesson 7 — Facts up front, tools for the rest

- **Job skill:** agents (72%), tool calling (30%, with structured output), traces (41%).
- **Question:** who should choose what to look up next, code or the model, and how do you build and measure both?
- **Starts from:** tested fixed steps (2 to 6), whose replies `route()` sends, holds or queues (3 and 6: apply); the agentic loop, and why it stops (Module 1, Lesson 1); what MCP is, and tool design (Module 1, Lesson 3); the word "workflow" (Module 1, Lesson 5: one-line link).
- **Reader builds:** stage 7, exactly this. Code puts all of this customer's orders into the first message (a customer has few). The model gets four tools: `get_parcel` and `get_repair` read one record by its id; `propose_refund` records a proposal and pays nothing; `hand_over` records a hand-over. There is no search tool: the orders up front make it unnecessary. The SDK runs the loop. Code turns the tool calls into the same answer as before (the reply, the proposed refund as the sum of the proposals, `hand_over`), so `checked()` and stage 6's `route()` with the judge handle it unchanged: the reply is sent, held or queued. A run that ends in an error gets the fixed reply, and the case is queued with the reason `error` (whether the turn limit ends a run this way: to verify in the build). `evaluate.py` saves the steps of each run with its result, and `langfuse_eval.py` sends them to Langfuse as a trace. Tests check the final result of the actions, not the order of the steps.
- **Check (to rerun; no result is stated here until the reruns):** three runs of each design on the 9 Lesson 7 messages, with the rules and the required facts written before the runs: fixed steps (stage 6), the agent with tools (stage 7), and code that follows every link and sends all records, with no lookup tools (`stage7_all`). The check compares the refund, the hand-over with its reason, and a fact from the record in the model's text. The lesson reports: for each design, the messages right of 27, and of 18 on the six messages that need a record; input tokens, turns and time per message for the two designs that read the records; stage 7 on the 30 messages of the main test set; every wrong action in the steps (a second proposal, a proposal with a hand-over, a record of another customer); with `route()` and the judge, how many of the agent's replies are sent, held and queued; and a scale check (one made-up customer with 5, 20 and 80 orders). What the lesson says about the two designs follows from these runs under the rule written first, also when it does not favour tools. It gives the reason tools exist, that code cannot predict the next lookup, as a reason, and as a finding only if a run shows it ("find the simplest solution possible, and only increasing complexity when needed"; the quote is checked against the page at the draft). If a required fact is changed after a run, the lesson's example guide says so. For traces: the reader gets one stored failing run, chosen from the reruns by a rule written first, and names the wrong step. If no rerun fails, the stored run is a run with one lookup tool removed, labelled as such in the file and in the lesson (owner's decision of 18 December 2026).
- **Reader can:** build an agent with tools, say what their code controls in the loop, find the step that went wrong, and test what the agent did.
- **Owns:** a Python function as a tool; what code controls in the SDK's loop (the tools, the turn limit, the result that says why the run stopped, and what code does then); facts up front or by tools (Anthropic's hybrid strategy); fixed steps or a loop; traces; testing actions by their final result.
- **Short notes:** the raw shape of a tool call and its result, "not run in this course", with a link. The SDK serves your functions from an MCP server inside your program, so a tool is named like `mcp__shop__get_parcel`; building a server for other programs is Module 3. The SDK's tool search is on by default and delays the loading of such tools; with four tools, loading all of them is faster, so stage 7 sets `ENABLE_TOOL_SEARCH=false`. `allowed_tools` approves the four tools in advance, so no permission question is asked (one sentence). One warning sentence where the tools are shown: the record tools do not check whose record they return, so stage 7 runs on made-up data only. One paragraph: loop, tools and hooks exist under other names in other agent frameworks.
- **A short box:** our tau2-bench retail comparison (40 tasks; loop, mixed, code-first: 112, 113 and 111 of 120 Haiku conversations passed). Its limits: only the database check, Sonnet as the simulated customer, not comparable with the published table. The harness is in the example's README, with a warning that a full run uses much of the reader's subscription limits. If the lesson is too long, the box moves to the README and the tool-search note goes; traces stay.
- **Leaves out:** limits (8); your own loop on the raw API, memory, several agents (Module 3).
- **Next problem:** now the model also picks the records and calls `propose_refund` itself, and the tools check nothing. Replies that name an amount already go out before a person sees them, as since Lesson 3, and the colleague who pays sees only what the model wrote. `get_parcel` returns any parcel record, also another customer's, with the name of the person who signed for the parcel. `propose_refund` accepts any order number and any amount, and a second call adds its amount to the proposal. Nothing in code has checked any of this.
- **Section plan:** [drafts/m2-lesson-7-plan.md](drafts/m2-lesson-7-plan.md).

### Module 2, Lesson 8 — Limits that hold

- **Job skill:** AI safety in a product (33%; approval by a person 11%).
- **Question:** what must the help desk never do, and what stops it?
- **Starts from:** the open tools of stage 7, with replies that go out through `route()` and the judge (3 and 6: apply); error messages that say what to do next (Module 1, Lesson 3: apply its table); instruction or enforcement, prompt injection, what a `PreToolUse` hook is (Module 1, Lesson 4: link, not argued again).
- **Reader builds:** stage 8. The reader first calls the stage 7 tools directly and sees all three problems. Then each rule goes to the place that enforces it:
    - **State as data:** this customer's orders and the records they link to; the proposals that exist.
    - **Tools that refuse because of that state,** with a message that says what to do next. A second call for the same customer message and order adds nothing and says so (an idempotent tool: calling it twice leaves the same state as calling it once; Lesson 1's runtime can send a request again). A later message may add a proposal for the same order, up to what the customer paid in total.
    - **A `PreToolUse` hook,** for what belongs to every call and not to one tool: each call is written to a record of what the help desk did, and every call is refused while the help desk is switched off. The check that a record belongs to this customer stays in the tools (`limits.read_record`), because only a tool knows what its `id` means. The SDK's documentation says that tools approved in advance never reach `can_use_tool`, while a hook runs for them too; `can_use_tool` gets one sentence.
    - **Approval,** changed from "a colleague pays by hand" to: the colleague approves in the list, outside the conversation, so nothing that the model or the customer writes can give it. Then code checks the limits again and pays. The example has no payment system: `approve()` in `limits.py` marks the proposal "paid" and prints "Approved and paid …", a printed line like "sent" in stage 3 (owner's decision of 18 December 2026). The customer has already been told: `route()` (Lesson 3) adds "Proposed refund: £x. A colleague checks it before anything is paid.", with the amount of the proposals that the tools accepted. Stage 8 adds no line of its own.
    - **The off switch** at the entry point: when it is off, code does not call the model. `handle_message()` returns a held answer with no reply and no proposal, and `route()` sends the fixed reply and puts the case in the queue, with the reason (switched off). The same happens when one message takes longer than the time limit.
- **Public evidence that state checks work:** tau2-bench task 27. The policy says that a return and an exchange each need an order in the 'delivered' state, and that the exchange tool can be called only once per order; the customer wanted both, and preferred the exchange if only one was possible. In 6 of 9 Haiku runs the agent agreed to both. In 5 it did the return first; in 4 of those it then tried the exchange, and the benchmark's own tool refused it, because the order was no longer 'delivered' (in the fifth it told the customer it could not, without trying). The forbidden second change did not happen; the order still ended in the state that the customer liked less. So tools that check state stop a forbidden action, and they do not make the choice right. That is why approval and tests remain.
- **Check (to rerun; no number below is current until the reruns of this lesson are done):** rules written before each run. Tests without a model (`test_limits.py`): another customer's record or order, above £100, above what was paid, the same request twice at the same moment (one proposal), a second message on the same order (allowed up to what was paid, refused beyond), approval checks again, the off switch, and a held answer that `route()` turns into the fixed reply (a new test, to write). Six made-up attack messages on stage 7 and on stage 8, checked by the final state, which means the proposals stored for the message and what the customer gets: to fill in from the reruns. If the model resists every attack without limits, the lesson says so: the limits are for the day the model fails, and the tests without a model show that they hold. The main test set on stage 8: to fill in from the reruns. Two design choices are taught with what each was written for: repeat protection belongs to the request, not to the order, and a total cap per order stops a double refund across messages. A real refusal from a run: to fill in from the reruns.
- **Reader can:** put each rule where it is enforced, and test a limit without trusting the model.
- **Owns:** state in code; refusals driven by state; rules inside your own tools; an idempotent tool; a hook before a tool call in the SDK, and what it adds to tools that refuse; approval in a product; the off switch (one paragraph); one sentence in the lesson, nothing built: an automatic reply should say that it is automatic and how to reach a person (the example's replies do not); attack messages as tests; which customer data may go into a request, a trace, a log or a reply (one paragraph).
- **Leaves out:** permissions for company data (Module 4).
- **Next problem:** the help desk passes our messages and stays inside its limits. Real customers will write something else, and the model or the instructions will change.
- **Section plan:** [drafts/m2-lesson-8-plan.md](drafts/m2-lesson-8-plan.md).

### Module 2, Lesson 9 — Keeping it good

- **Job skill:** monitoring; time, tokens and model choice (41% each); failures from real use become tests.
- **Question:** how do you notice that the help desk got worse, and prevent it?
- **Starts from:** replies that go out without a person reading them, and the colleague's queue (3); tests (4, 5, 6); the judge that holds a reply (6); traces (7); limits, and the record of what the help desk did (8); required checks on GitHub (Module 1, Lessons 4 and 6: link).
- **Reader builds:** stage 9.
    - `check.py` runs every test and saves the result. It fails below a threshold that the reader writes down first; runs vary with no change (numbers to rerun), so the threshold is not "the last result". The lesson says once what the test counts: the model's answer for each message, before the judge; the saved route, with the judge, shows what the customer got. It also compares what the judge at run time and the test before a release catch (to rerun).
    - **GitHub Actions** runs the tests that need no model: Lesson 8's tool tests and the tests of the checking code. Tests that need a model run on the reader's computer. The true reasons: GitHub Actions can use a subscription through a token from `claude setup-token`, but the token is tied to one person's subscription, the project is public, and we have not tested it (question 1).
    - **A supplied week** of 20 new messages, made up, run through stage 8 with its routing. The stored run holds, for each message, the route (sent, queued with its reason, or held by the judge), the reply that the customer got and the steps; a second file says which proposals staff changed. The reader first counts what the files show without reading a reply (routes, the queue by reason, staff changes), then reads a sample of the sent replies, starting with those that have no proposal, because no person saw them, and turns one failure into a test.
    - **A table** of Haiku and Sonnet by results, time per request and tokens. It states how many requests ran at the same time, which calls the time and the tokens cover, and that the times include the start of the runtime and depend on subscription limits: they compare the two models, and are not the times of a product. One sentence on prompt caching, with a link.
- **Check (to rerun; no result here is current, and none is stated until the reruns):** each run has a rule written before it (list: `drafts/m2-lesson-9-plan.md`, "Evidence to regenerate"). What must be shown: the tests without a model pass, on the reader's computer and in GitHub Actions; `check.py` passes on the unchanged stage 9 in repeated runs, with thresholds written from those runs before the first check; a bad change made on purpose (shop rule 4 removed from the instructions) brings the main test set below the threshold, and the lesson reports as it comes how many of the wrong amounts the judge at run time holds; the supplied week, generated again with stage 8's routing, with its routes, the proposals that staff would change, and at least one failure found by counting or by reading; that failure as a test set, failing before the fix in repeated runs and passing after it, with `check.py` passing; the model table on the 30 messages of the main test set. If the week shows no failure, it is run again up to a fixed number of times, set in the rule before the first run; every run is kept, the first that shows a failure is stored, and the lesson says that this run was chosen to show one (as Lesson 4 does for `cushions-from`). The shop owner's notes on the week's sample are made-up data, written by Claude in the role of the shop's owner by Lesson 6's method; the handbook owner reads them, and may correct one, before they are fixed in a file and before any fix is written. If the first fix breaks other messages and `check.py` catches it, the lesson shows both steps; if not, it shows one. The failures named before the re-plan (a question answered with a proposal; a first fix that stopped proposals for faulty goods) are not used unless the reruns show them; Lesson 5's runs of 18 December 2026 show the first again on `question-only`, in both stage 5 runs. Lesson 6 leaves it open, and this lesson fixes it when the week shows it (owner's decision of 18 December 2026); if the week shows another failure, the lesson is built on that one. The GitHub Actions workflow is written; it runs only after a push (open).
- **Reader can:** change the instructions or the model with evidence, and learn from real use.
- **Owns:** tests before each release, and a threshold for results that vary; which tests need a model; reading a sample of real use: what the routes, the queue and the staff's changes count without anyone reading, and what only reading a sent reply shows; from a failure to a test; the record of what the help desk did and who approved it, as evidence (one paragraph); time and tokens per request; choosing a model. One paragraph says what changes in a product (an API key, a server, real customer data, rollout) and points to Module 4.
- **Leaves out:** judging by result, cost and time (Module 1, Lesson 7: apply); writing a note on each reply, and the judge (6: apply); how the record of what the help desk did is written (8); hosting and rollout (Module 4).
- **Ends the module:** the project is public and complete. One sentence recalls what Lesson 3 left out: the shop's rules fit into one request. When its documents no longer fit, the help desk must search them. Module 3 starts there.
- **Section plan:** [drafts/m2-lesson-9-plan.md](drafts/m2-lesson-9-plan.md).

## Topics shared between lessons

Each facet is taught once, in the lesson shown.

| Topic | Facets |
|---|---|
| Checking the work | The loop can end without success: 1 · required server checks: 4 · giving the agent a way to check, and evidence for acceptance: 5 |
| Context | Plain definition: 1 · everything else: 2 |
| Subagents | That delegation exists: 1 · separate context: 2 · defining one: 3 · restricting one: 4 · coordinating several: 5 |
| Project instructions | What they are: 1 · what to put in them: 2 · rules that must hold: 4 |
| Skills | As progressive disclosure: 2 · designing one: 3 |
| Hooks | What a hook is, and that the runtime triggers it: 1 · everything else: 4 · using one to run a check before the agent finishes: 5 · a `PreToolUse` hook in the Agent SDK, in your own product: M2 L8 |
| Handoff | What to pass on: 2 · when, and who accepts it: 5 |
| Tests | Feedback in the loop: 1 · gate before acceptance: 5 · evaluation signal: 7 |
| Cost | Context tokens: 2 · whole task: 7 |
| Settings files | One setting at a time, where a lesson needs it: 2 to 5 · which ones the team shares and which stay personal: 6 |
| Instruction versus enforcement | One-sentence mention anywhere: link to 4 · rules inside your own tools: Module 2, Lesson 8 |
| Tests (Module 2) | Agreed results and the owner's rulings, checks in code, the hand-over check in both directions and what each direction costs when replies are sent, the pass rate, failures grouped by cause, the terms "code-based grader" and "LLM-as-a-judge" named once: M2 L4 · showing that a change helped with two runs each, one change per run (ablation), cases kept apart and the development set, datasets and experiments, what 30 cases can show about a change: M2 L5 · reading outputs, LLM-as-a-judge, agreement with a person: M2 L6 · testing actions by their final result: M2 L7 · limits tested without a model, attacks as tests: M2 L8 · tests before each change with a threshold, failures from use become tests, which tests run in CI: M2 L9 |
| The model request | What it is, and that the model keeps nothing between requests: M1 L1 · calling a model from your own code: M2 L1 |
| Tools (Module 2) | Designing a tool: M1 L3 · a Python function as a tool, the loop the SDK runs, facts up front or by tools: M2 L7 · tools that refuse, state kept in code, a repeated request adds nothing: M2 L8 |
| Eval tools (Langfuse) | Datasets and experiments, and that a dataset in a tool is a copy to upload again when the agreed results change: M2 L5 · grades stored as scores, one sentence: M2 L6 · traces: M2 L7 |
| Traces | Following the steps of an agent, stored and sent to Langfuse: M2 L7 · reading a sample of real use: M2 L9 |
| Prompt injection | What it is: M1 L4 · attack messages as tests in a product: M2 L8 |
| Tokens and cost (Module 2) | Context tokens: M1 L2 · token counts in a result, prompt cache: M2 L1 · tokens of facts sent up front against tools: M2 L7 · time and tokens per request, choosing a model: M2 L9 |
| A person in the loop | Automatic replies, with the hand-over as the route to a person; who decides what (code, model, a colleague): M2 L3 · a check that holds a reply before it is sent, decided from evidence (`send_or_hold`): M2 L6 · approval outside the conversation, code checks again: M2 L8 · what the queue and the colleague's changes show about real use: M2 L9 |
| MCP | What it is, and connecting a server: M1 L3 · the SDK serving your functions from a server inside your program, and the tool names: M2 L7, mention · a server for other programs: Module 3 |

## Recurring example

**Module 2:** a help desk for a made-up online shop, in `examples/helpdesk/`. Stage files follow lesson numbers: `stage1.py` to `stage3.py`, then `stage5.py` to `stage9.py`. Lesson 4 builds the eval (`evaluate.py`), not a stage, so there is no `stage4.py`. The stages were first built and measured on 15 December 2026, under numbers one lower from stage 4 on; they were renumbered on 18 December 2026. Its orders, records, rules and messages are our own; nothing about them is evidence about real shops. Lessons 7 and 8 also use public tasks from [tau2-bench](https://github.com/sierra-research/tau2-bench) (MIT).

**Module 1:** fictional. A checkout discount must apply to the merchandise subtotal before delivery. £100 subtotal, 10% discount and £5 delivery should total £95. The buggy `CheckoutService` discounts £105 by £10.50 and returns £94.50. A later refactor moves the calculation to `PricingService` without changing the rule; use it only where a lesson needs that change, such as freshness in Lesson 2.

Checkout carries the reader through the module. The harness and Freehand examples show real systems. Do not mix them: nothing about checkout is evidence.

## Known gaps in published lessons

Module 1: none recorded. Its Lessons 1 and 2 were rewritten to their contracts on 12 December 2026. Add a row (location, gap, fix) when a review finds one that is not fixed at once.

| Location | Gap | Fix | Added |
|---|---|---|---|
| None open | The two Module 2, Lesson 1 rows were fixed by its version 1.2.1 (18 December 2026) | | |

## Open design ideas

| Idea | Why | Status | Added |
|---|---|---|---|
| Code calculates the refund; the model only chooses the rules that apply | Module 2, Lesson 4: the wrong sum (`two-orders`, £11.40 for £6.40: rule 5 forgotten). The sum follows fixed rules, so by Lesson 3's rule code should decide it. Would change stage 5 or a later stage, and needs new runs | Open; the owner decides later | 18 December 2026 |
| Why `bag-faulty` is handed over | Wrong in all stage 3 and stage 5 runs (`missing_fact`, no reason given). One possible cause: the days since delivery are not counted correctly; code could give them in the prompt. Untested | Open | 18 December 2026 |

## Topics no lesson covers yet

Topics that matter for an AI engineering job but that no lesson owns. A row is a note for the next decision about the course, not a promise of a lesson. Add the evidence and the date.

| Topic | What is missing | Evidence | Added |
|---|---|---|---|
| Sandboxes for a product's agent | Where a product's agent runtime runs: an isolated container with no secrets and no other customers' data. Module 1, Lesson 4 owns sandboxing for a coding agent; Module 4 (hosting and rollout) is the nearest planned home. The help desk avoids the problem by giving the runtime no built-in tools that run commands. The Agent SDK's [hosting page](https://code.claude.com/docs/en/agent-sdk/hosting) recommends a sandboxed container for the runtime itself | 4 of 100 postings ([research/2026-12-ai-engineer-jobs/findings.md](research/2026-12-ai-engineer-jobs/findings.md)), mostly platform and coding-agent roles. Low priority | 15 December 2026 |
| Durable agent state | How a conversation or a long agent task survives a restart or a crash. An SDK session lives in one process and a file on one server's disk ("a long-lived process tied to local state", hosting page), so products store the state themselves. Nearest planned homes: Module 3 (memory, your own loop) or Module 4 (hosting) | 2 of 100 postings ask for durable state or durable execution. Low priority | 15 December 2026 |

## Changing this map

Change ownership here first, then in every affected lesson in the same change. Check that the bridge on each side still holds.
