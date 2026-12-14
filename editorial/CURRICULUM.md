# Curriculum and concept ownership

What each lesson teaches, what it leaves to others, and how the lessons connect. The process is in [RUNBOOK.md](RUNBOOK.md). This is a teaching structure, not an industry taxonomy.

**Audience:** software engineers who use coding agents in ordinary development. No experience building AI products is assumed.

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
- **Mentions only:** evaluation datasets, model judges and telemetry. These matter most to people who build AI products, who are not this handbook's readers.
- **Leaves out:** metrics that concern context alone (2).
- **Harness example:** `bench/README.md` and `docs/tickets/CH-49.md`: plain Claude Code against dev-harness. Two runs per cell, described there as "a first look, not a benchmark result"; keep that caveat.
- **Freehand example:** its paper argues that presets help weaker models and hold back frontier ones. The results are the authors' own.

## Topics shared between lessons

Each facet is taught once, in the lesson shown.

| Topic | Facets |
|---|---|
| Checking the work | The loop can end without success: 1 · required server checks: 4 · giving the agent a way to check, and evidence for acceptance: 5 |
| Context | Plain definition: 1 · everything else: 2 |
| Subagents | That delegation exists: 1 · separate context: 2 · defining one: 3 · restricting one: 4 · coordinating several: 5 |
| Project instructions | What they are: 1 · what to put in them: 2 · rules that must hold: 4 |
| Skills | As progressive disclosure: 2 · designing one: 3 |
| Hooks | What a hook is, and that the runtime triggers it: 1 · everything else: 4 · using one to run a check before the agent finishes: 5 |
| Handoff | What to pass on: 2 · when, and who accepts it: 5 |
| Tests | Feedback in the loop: 1 · gate before acceptance: 5 · evaluation signal: 7 |
| Cost | Context tokens: 2 · whole task: 7 |
| Settings files | One setting at a time, where a lesson needs it: 2 to 5 · which ones the team shares and which stay personal: 6 |
| Instruction versus enforcement | One-sentence mention anywhere: link to 4 |

## Recurring example

Fictional. A checkout discount must apply to the merchandise subtotal before delivery. £100 subtotal, 10% discount and £5 delivery should total £95. The buggy `CheckoutService` discounts £105 by £10.50 and returns £94.50. A later refactor moves the calculation to `PricingService` without changing the rule; use it only where a lesson needs that change, such as freshness in Lesson 2.

Checkout carries the reader through the module. The harness and Freehand examples show real systems. Do not mix them: nothing about checkout is evidence.

## Known gaps in published lessons

None recorded. Lessons 1 and 2 were rewritten to their contracts on 12 December 2026. Add a row (location, gap, fix) when a review finds one that is not fixed at once.

## Changing this map

Change ownership here first, then in every affected lesson in the same change. Check that the bridge on each side still holds.
