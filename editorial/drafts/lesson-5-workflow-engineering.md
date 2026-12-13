# Lesson 5 draft material — Workflow engineering

Raw text moved out of Lesson 1 (version 1.0.2, commit `df4478b`) on 12 December 2026. Not published and not yet reviewed. Reuse it under the Lesson 5 contract in [CURRICULUM.md](../CURRICULUM.md), check its sources again, then delete this file. Headings and cross-references are unchanged.

The section "Design the workflow before the controls" contradicts the module order: Lesson 4 limits single actions, and Lesson 5 decides which steps need a check. Reframe it, and link to Lesson 4 instead of explaining enforcement again.

### Runtime lifecycle events versus workflow states

Claude Code emits lifecycle events such as SessionStart, PreToolUse, PostToolUse, SubagentStop and Stop. Hooks react to events supplied by the runtime. A team-defined phase such as investigation complete or review approved is different: the runtime does not automatically emit an event for every custom workflow state. Represent those states explicitly if a policy depends on them, then connect state transitions to supported events or an orchestration layer. TaskCompleted is tied to Claude Code's tracked task lifecycle (including explicit task completion through TaskUpdate), not arbitrary tickets stored in documentation. [Source: Hooks reference](https://code.claude.com/docs/en/hooks).

For example, a hook can log tool failures or check test evidence before an authorised delivery action. Instructions such as “always test before pushing” guide the model; they do not guarantee compliance. Enforce specific invariants through correctly implemented controls, and use server-side required checks or branch protection for critical delivery restrictions.

## 9. Design the workflow before the controls

For a nontrivial feature, a useful starting workflow is understand requirements, investigate the code, implement, test, review and deliver. Define the required outcomes and identify checkpoints where a reliable control is necessary. Prefer simple permissions for straightforward authorisation, hooks for event-driven checks and genuine isolation for security boundaries. Do not add a callback to every step just because the runtime supports one.

The engineering workflow is not the agentic loop. Each engineering phase can require many model requests and tool calls. The runtime supplies the underlying loop; the team defines the desired phases and outcomes, and implements explicit orchestration or controls when particular transitions must be enforced.

Anthropic distinguishes predefined workflows from agents that dynamically choose their actions, and recommends simplicity where appropriate. OpenAI's published agent-first development experiment also illustrates investment in repository legibility and feedback mechanisms. Neither source establishes one universally optimal workflow. [Building effective agents](https://www.anthropic.com/research/building-effective-agents) · [Harness engineering](https://openai.com/index/harness-engineering/).

### Error handling and recovery

The built-in agent loop can already investigate a failed build or test, correct code and try again. Custom error handling is not needed merely to make that possible. It becomes valuable when the team needs explicit recovery limits, consistent failure classification, reliable monitoring, checkpoints or human escalation.

| Failure | Built-in capability | Possible custom policy |
|---|---|---|
| Compilation or test failure | Model reads errors and attempts a fix | Bound retries; require test evidence before delivery |
| Repeated failures | Model may choose another approach | Track attempts and escalate after a defined limit |
| Transient network error | Runtime or model may retry | Bounded backoff for safe, idempotent operations |
| Permission denial | Runtime enforces applicable policy | Stop or seek authorised human intervention; never bypass policy |
| Runtime/API failure | Runtime reports or handles the error | Persist progress and trigger an external recovery path |

```mermaid
flowchart TD
 A[Run verification] --> B{Successful?}
 B -->|Yes| C[Continue]
 B -->|No| D{Recoverable and within budget?}
 D -->|Yes| E[Investigate or retry safely]
 E --> A
 D -->|No| F[Save progress and escalate]
```

Use deterministic recovery for predictable failures, and model reasoning when diagnosis requires understanding code or requirements. Claude Code exposes failure-related events including PostToolUseFailure (tool execution failures) and StopFailure (API errors ending a turn). StopFailure does not support decision control; neither event is a general-purpose recovery orchestrator. A reliable retry budget or state machine may require persistent counters, wrapper code or an orchestrator. [Source: Hooks reference](https://code.claude.com/docs/en/hooks).

Standardise required outcomes and safeguards, not every investigative action. Do not reimplement built-in capabilities without evidence of a gap.

## Delegation within one task

**Illustrative delegation within one checkout task**

```mermaid
flowchart TD
 S[Main agent context: checkout defect] -->|Delegate investigation| A[Investigator context]
 A -->|Return source evidence and root cause| B[Main agent validates findings]
 B -->|Delegate implementation with relevant findings| C[Implementer context]
 C -->|Return changes and test evidence| D[Main agent checks implementation]
 D -->|Delegate review of completed changes| E[Reviewer context]
 E -->|Return review findings| F[Main agent decides next action]
```

This is an example of dependent delegation within a session, not a mandatory workflow or separate main-agent instances. The main agent can also do some or all of these steps itself. Independent work may be delegated in parallel when appropriate.

Separate contexts are useful for specialised work, but they do not automatically create separate filesystems, credentials or security boundaries. Parallel writes to shared files can conflict. Use delegation when the work can be meaningfully separated; a small bug fix may need only one agent. This is a design recommendation, not a measured guarantee.

## Question

- Is a hook automatically triggered when a Markdown ticket reaches a team-defined workflow phase? No; connect explicit workflow state to supported runtime events or an orchestrator.

## Sample ticket (from Lesson 2, version 1.0.0)

Example ticket with explicit starting context:

```markdown
# Fix incorrect checkout discount
## Requirement
Apply a 10% discount to the merchandise subtotal before delivery.

## Scope
Checkout and pricing calculation. Investigate related dependencies
if necessary; do not expand implementation scope without agreement.

## Relevant knowledge (starting references)
- docs/architecture/checkout.md
- docs/architecture/pricing.md
- docs/testing.md

## Acceptance criteria
- £100 subtotal, 10% discount and £5 delivery produce £95.
- Existing checkout regression tests pass.
```
