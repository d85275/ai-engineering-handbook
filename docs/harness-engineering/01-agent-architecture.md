# Lesson 1 — Agent Architecture and Harness Fundamentals

**Module 1 · Harness engineering · Foundations**

**Version 1.0.0 · Last revised 12 December 2026**

Recommended study time: 20–30 minutes, plus a practical exercise. No AI product development experience required.

An AI coding agent is more than a language model. To use one effectively, engineers need to understand the runtime that supplies information, executes actions and enforces boundaries. This lesson establishes a mental model for designing that environment, using Claude Code as a concrete example while keeping the concepts portable.

## 1. What is an AI agent harness?

An **agent harness** is the software orchestration layer that enables a language model to operate as an agent by managing its execution loop, context, tool interactions and execution controls.

The harness coordinates model requests and actions; it can invoke external tools or services rather than implementing all capabilities itself. Claude Code is one concrete example. Anthropic describes the harness in its Claude Code documentation as the surrounding layer responsible for tools and context, and in its evaluation article as the system that processes inputs, coordinates tool calls and returns results. [Sources: How Claude Code works](https://code.claude.com/docs/en/how-claude-code-works) · [Demystifying evals for AI agents](https://www.anthropic.com/research/demystifying-evals-for-ai-agents).

### Harness, runtime and behavioural definitions

Separate the definition of intended behaviour from its execution. A configuration can select models, define agents, supply instructions, describe workflows and register lifecycle callbacks. The runtime implements the agentic loop, invokes models, manages execution state and dispatches tool requests and callbacks. The model reasons over its supplied context and dynamically chooses actions. A workflow specification does not necessarily enforce its own steps; the runtime or an orchestration layer must implement any required transition guards.

The runtime is central to the harness, but the terms are sometimes used interchangeably. Do not interpret the harness as merely a collection of configuration files, or assume that every tool, session store or security mechanism must be implemented inside it. For example, Anthropic's Managed Agents architecture separates session storage, the harness loop and the sandbox behind distinct interfaces. [Source: Scaling Managed Agents](https://www.anthropic.com/research/managed-agents).

| Architectural concern | Responsibility | Example |
|---|---|---|
| Runtime | Execute and manage the agentic loop | Invoke the model, route tool requests, dispatch events and handle termination |
| Configuration | Define and customise behaviour | Model selection, agent definitions, instructions and hook registration |
| Capabilities | Make actions, knowledge and delegation available | File tools, shell commands, MCP integrations, skills and subagents |
| Context management | Select, assemble and maintain information for model requests | Relevant project guidance, tool results and compaction |
| Execution controls | Govern authorised actions and enforce applicable conditions | Permissions, sandbox boundaries and delivery checks |
| Observability | Provide evidence about execution and outcomes | Traces, resource usage, test results and evaluations |

These are architectural concerns, not a formal industry-standard formula or a list of mutually exclusive software modules. For example, an MCP connection can be configured by a team, expose a capability and be invoked through runtime-controlled permissions. The MCP server may run independently of the harness.

**Mental model:** the harness orchestrates; configuration defines intended behaviour; the runtime executes the loop and applicable controls; the model reasons and requests actions; tools act on the environment. The agent is the model and harness operating together.

**Harness engineering** is the practice of designing, configuring and improving that environment so agents can perform useful work within appropriate boundaries. It can involve building a runtime from scratch. For teams using an existing coding agent, a practical starting point is configuring that agent, improving repository documentation, providing test commands and defining safe workflows.

Think of an LLM as a reasoning component in an application. The surrounding infrastructure makes that reasoning actionable, much as a web application needs more than its business logic: it needs interfaces, state management, authorisation and feedback. The analogy is conceptual, not a claim that a language model operates deterministically.

## 2. Why is harness engineering important?

Imagine two developers using Claude Code with the same model to fix a fictional checkout discount bug. A 10% discount should apply to the merchandise subtotal before adding delivery: £100 of merchandise and £5 delivery should cost £95, but the current implementation discounts the delivery as well and returns £94.50. This example continues in [Lesson 2](02-context-engineering.md). Both already have a built-in agent runtime that can inspect the repository, investigate failures, edit authorised files and rerun tests. One developer relies on the default configuration and manually describes the desired process. The other uses a customised configuration with reusable project knowledge, debugging procedures, specialised reviewers, permission policies and event-driven checks. Either approach may solve the problem; their working practices, verification standards and recovery policies may differ. [Source: How Claude Code works](https://code.claude.com/docs/en/how-claude-code-works).

| Engineering concern | Prompt-focused use of default runtime | Customised runtime environment |
|---|---|---|
| Context | Supply task details manually; the model requests code through runtime tools | Provide reusable project knowledge and scoped context |
| Workflow | Model selects its approach | Establish shared procedures and completion criteria |
| Verification | Model chooses which tests to run | Define required checks and enforce appropriate quality gates |
| Safety | Built-in authorisation controls | Configure team-specific policies and external safeguards |
| Recovery | Model investigates and retries failures | Add retry budgets, monitoring and escalation where needed |
| Lifecycle | Built-in events and execution management | Register handlers that react to relevant events |

This comparison is illustrative, not a benchmark. A more elaborate harness is not necessarily better: unnecessary tools, instructions and coordination can add cost, latency and failure modes. Start with the simplest environment that supports the task, then improve it when observed failures reveal missing capabilities. [Source: Anthropic, Building effective agents](https://www.anthropic.com/research/building-effective-agents).

### Prompt engineering, context engineering and harness engineering

Prompt engineering improves how instructions are expressed. Context engineering designs and manages the information supplied to the model at each invocation, including retrieval, retention and freshness. Capability engineering determines what it can do; workflow engineering establishes how tasks should progress; control and safety mechanisms define what is permitted or enforced. Harness engineering brings these concerns together and evaluates their combined effectiveness. These are useful teaching distinctions, not mutually exclusive or formally standardised categories.

For example, a developer can manually prompt an agent to investigate a defect, follow project conventions, run tests and request review. A team can instead encode much of this guidance in reusable instructions, skills and specialised agents, and enforce selected conditions using hooks, permissions or CI. A short task prompt can then be sufficient. Both approaches still use the built-in harness; customisation reduces repeated manual instructions rather than creating agency from nothing.

OpenAI's published Codex engineering experiment provides a practical example: the team identified missing tools and poorly specified environments as obstacles, then invested in making repository knowledge, application behaviour and verification accessible to agents. This is a case study rather than evidence that any particular configuration will work for every team. [Source: OpenAI, Harness engineering](https://openai.com/index/harness-engineering/).

**The engineering implication:** when a coding agent repeatedly fails, do not assume the model is the only problem. Investigate missing context, inaccessible tools, weak feedback and unclear success criteria. Evaluate changes using correctness, reliability, safety and resource consumption, rather than judging the harness by its complexity.

## 3. The building blocks

| Component | Responsibility | Software analogy |
|---|---|---|
| Model (LLM) | Generates responses and requests actions from the supplied context | Reasoning engine |
| Agent | Pursues an objective through model calls and actions | Goal-directed worker |
| Harness | Orchestrates model execution, context and tool interactions under applicable controls | Application orchestration layer |
| Agent runtime | Implements and runs the agentic loop, manages execution state and dispatches actions | Execution engine |
| Harness configuration | Defines or customises behaviour through supported settings, instructions and callbacks | Application configuration and extension registration |
| Session | Logical scope of ongoing interaction and associated working state; can span many model requests | Stateful execution scope |
| Tool | Capability the model can request | Callable function or API |
| Workflow | Organisation of engineering tasks and their dependencies | Process orchestration |

These are conceptual distinctions, not a claim that every product uses the same internal classes or terminology. In particular, an agent is not a second model sitting beside the first; it is the model operating as part of a task-solving system. A runtime is not necessarily a virtual machine or an isolated security boundary. See [How Claude Code works](https://code.claude.com/docs/en/how-claude-code-works) and [Building effective agents](https://www.anthropic.com/research/building-effective-agents).

**Conceptual architecture — the model, harness and execution environment**

```mermaid
flowchart TD
 U["Developer objective"] --> R
 C["Configuration and extensions: models, instructions, hooks, policies"] --> R
 subgraph H["Agent harness: orchestration"]
  R["Agent runtime: execution loop and event dispatch"]
  R <--> X["Context management and execution controls"]
 end
 R <--> S["Session state and history"]
 R -->|Model request| M["Language model"]
 M -->|Response or action request| R
 R -->|Authorised request| T["Tools and execution environment"]
 T -->|Result or failure| R
 R --> V["Outcome and verification evidence"]
 R --> O["Observability and evaluation"]
```

The diagram illustrates responsibilities and information flow, not mandatory deployment boundaries. Configuration and connected services may be implemented inside or outside the runtime. The model does not directly execute the tool; the harness coordinates execution.

## 4. The agentic loop

For the checkout defect, the model can request the discount implementation and regression test; the harness executes permitted file reads and supplies their results in subsequent model requests. The agent can reproduce the £94.50 result, request an edit, rerun the test and check whether the result is now £95. Claude Code describes its loop in terms of gathering context, acting and checking results. [Source: agentic loop](https://code.claude.com/docs/en/how-claude-code-works).

**Runtime agentic loop — model decisions and software execution**

```mermaid
flowchart TD
 A["Receive task"] --> B["Runtime assembles context"]
 B --> C["Invoke model"]
 C --> D{"Model response"}
 D -->|Tool request| E["Runtime validates request and applies relevant hooks and authorisation"]
 E -->|Authorised| F["Execute tool"]
 E -->|Rejected or denied| G["Return result, rejection or error and update context"]
 F --> G
 G --> H{"Continue within runtime limits?"}
 H -->|Yes| B
 H -->|No| I["Stop and report state or limitations"]
 D -->|Final response| J["Return response, subject to applicable completion controls"]
```

The model determines which action to request next; the runtime defines how the request is processed, including user approval if needed. The diagram abstracts away event-specific ordering, multiple tool requests, retries and other lifecycle events. Termination does not establish that acceptance criteria have been met; the team may require additional verification gates before delivery.

Conceptual language-neutral pseudocode (not an actual vendor implementation):

```text
while budget remains:
    context = runtime.assemble_context(session_state)
    response = model.generate(context)
    session_state.record(response)
    if response is final:
        if runtime.completion_controls_allow_stop(response):
            break
        continue
    for request in response.tool_calls:
        result = runtime.process_request(request)
        session_state.record(result)
```

The pseudocode abstracts request validation, hooks, permissions, context compaction, error handling and any configured completion controls into runtime operations. Actual runtimes may stop for other reasons, including errors, resource limits or human intervention. A final answer is not proof of success.

## 5. Sessions and subagents

A session provides a logical home for ongoing work, rather than being identical to the information supplied in one model request. A main agent may delegate an investigation or review to a subagent. Claude Code subagents operate within a session with their own context windows; custom subagents can have different instructions, models and tool access. [Source: custom subagents](https://code.claude.com/docs/en/sub-agents).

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

## 6. First-party and third-party harnesses

First-party and third-party describe who supplies a harness relative to the model provider, not its quality. Claude Code using Claude is a first-party combination. An independently developed runtime calling the Claude API is a standalone third-party harness. A plugin developed by another party for Claude Code is a third-party extension, but it still relies on the first-party runtime.

Building a harness from scratch includes implementing its orchestration runtime. Harness configuration adapts an existing runtime through supported settings and instructions; harness extension adds reusable capabilities or behaviours to that runtime. These categories overlap and are useful teaching labels rather than an official taxonomy. Think of a web application framework: it already handles requests, routing and lifecycle management. Developers extend it with middleware, authentication, validation and error-handling policies instead of rebuilding the framework. Likewise, custom instructions, skills and hooks extend the existing agent loop. See [Claude Code extensibility](https://code.claude.com/docs/en/features-overview) and [OpenAI's harness engineering case study](https://openai.com/index/harness-engineering/).

**Conceptual architecture — customising a first-party harness**

```mermaid
flowchart TD
 W["Team engineering workflow and requirements"] --> C["Custom configuration and third-party extensions"]
 C --> R
 subgraph H["Claude Code: first-party harness"]
  R["Runtime mechanisms available to sessions"]
  subgraph A["Session A"]
   A1["Main agent context"]
   A1 <--> A2["Optional subagent context"]
  end
  subgraph B["Session B"]
   B1["Main agent context"]
   B1 <--> B2["Optional subagent context"]
  end
  R <--> A1
  R <--> B1
 end
 R <--> M["Configured Claude model or models"]
 R <--> T["Authorised tools and execution environment"]
```

This conceptual view combines the first-party harness, team-specific configuration, sessions and optional delegated agents. It illustrates reuse of runtime mechanisms, not a single runtime process shared across sessions. Separate context scopes do not imply filesystem isolation or identical model choices. See [How Claude Code works](https://code.claude.com/docs/en/how-claude-code-works) and [Subagents](https://code.claude.com/docs/en/sub-agents).

## 7. Capabilities and controls

| Mechanism | Role | Example |
|---|---|---|
| Instructions | Guidance interpreted by the model | Follow the repository's layering conventions |
| Tools | Actions available to the model | Read, edit or run a command |
| Skills | Reusable task knowledge or procedures | Review a database migration |
| MCP | Interface for connecting to external capabilities | Retrieve an issue tracker ticket |
| Permissions | Declarative tool authorisation policy | Request approval for a remote push |
| Hooks | Handlers triggered by runtime events | Validate a requested commit |
| Sandbox | Enforced execution boundaries | Restrict filesystem or network access |
| Tests | Evidence that behaviour matches expectations | Verify a regression fix |

Sources: [Agent Skills](https://www.anthropic.com/research/equipping-agents-for-the-real-world-with-agent-skills), [MCP specification](https://modelcontextprotocol.io/specification), [permissions](https://code.claude.com/docs/en/permissions), [hooks](https://code.claude.com/docs/en/hooks), [sandboxing](https://code.claude.com/docs/en/sandboxing). Tool-specific details belong in later lessons.

## 8. Hooks versus permissions

When the runtime processes a valid tool request, it invokes applicable hooks for supported events. The model does not have to remember to call a hook. Requests rejected during validation may never reach PreToolUse. Think of a hook as an interceptor or lifecycle callback. Permissions answer whether a tool operation is authorised; hooks can inspect runtime state, automate work or influence the permission decision.

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash",
        "hooks": [
          {
            "type": "command",
            "command": "python3 guard.py"
          }
        ]
      }
    ]
  }
}
```

In this Claude Code settings example, a valid Bash request reaching PreToolUse triggers the registered handler before the command runs. Command hooks receive JSON event data on standard input. The handler can inspect tool arguments and return a supported decision (for example, ask or deny), or return no decision and leave the normal authorisation flow to continue. The matcher identifies which tool requests are relevant. See [PreToolUse](https://code.claude.com/docs/en/hooks#pretooluse). The example assumes guard.py exists; it is not a runnable security policy.

**Conceptual tool authorisation and execution**

```mermaid
flowchart TD
 A[Model requests Bash tool] --> V{Valid tool request?}
 V -->|No| N[Return rejection]
 V -->|Yes| B[Run matching PreToolUse handlers]
 B --> C{Resolve hook decisions and permission policy}
 C -->|Approval required| Q{User approves?}
 Q -->|Yes| D[Execute authorised tool]
 Q -->|No| N
 C -->|Denied| N
 C -->|Authorised| D
 D --> F{Tool execution outcome}
 F -->|Success| P[Applicable PostToolUse hooks]
 F -->|Failure| X[Applicable PostToolUseFailure hooks]
 P --> G[Return result and continue agent loop]
 X --> G
 N --> G
```

This is a simplified teaching diagram. Actual event ordering and permission decisions depend on the runtime, settings and request. A tool failure event is different from a request rejected before execution; an ordinary test failure may be reported in command output and must still be interpreted. See the [hook lifecycle and failure event documentation](https://code.claude.com/docs/en/hooks).

Example policy: allow ordinary Git inspection, require approval for remote pushes, and reject pushes to protected branches. A dynamic hook can inspect the destination and test state, but command-text matching alone is not a security boundary. Use server-side branch protection for critical remote restrictions. A command executed directly by a hook runs under the hook's execution privileges rather than the agent's ordinary tool permission path. Treat hook code as trusted software. [Sources: hook reference](https://code.claude.com/docs/en/hooks) and [GitHub protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches).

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

## 10. Practical exercise

In a disposable repository, create the checkout discount calculation and a failing regression test: £100 subtotal, 10% discount, £5 delivery; expected £95, actual £94.50. Ask a coding agent to diagnose and fix it. Observe which actions are requested, which results return to the model and what evidence establishes success. Configure a harmless PreToolUse handler that logs the tool name (not sensitive arguments), then confirm that the runtime invokes it without a model instruction. Consult the installed runtime's documentation before configuring hooks.

**Check your understanding:** (1) Who actually runs a Bash tool? (2) Does a subagent's context isolate its filesystem? (3) Should an automatic commit be triggered by every file edit? (4) Which mechanism should enforce a protected remote branch? (5) How does a session differ from a model request? (6) Is a hook automatically triggered when a Markdown ticket reaches a team-defined workflow phase?

**Answer guide:** (1) The harness runtime coordinates execution of the requested tool. (2) Not by itself. (3) No; an edit is not evidence of completion. (4) Enforce it on the server, with local permissions and validation as additional controls. (5) A session is the logical scope of ongoing work and can contain many model requests, each with assembled context. (6) No; connect explicit workflow state to supported runtime events or an orchestrator.

## Key takeaways

An agent combines model reasoning with harness orchestration. The runtime implements the agentic loop; configuration and extensions customise its behaviour. Context management, capabilities, controls and observability are architectural concerns, not a rigid formula for the harness. Harness engineering is designing and evaluating the environment that supports successful execution. Give the agent clear outcomes and sufficient autonomy, but enforce critical boundaries independently of its judgement.

## Further reading

- [Anthropic — Building effective agents](https://www.anthropic.com/research/building-effective-agents) (architectural guidance; December 2024)

- [Claude Code — How it works](https://code.claude.com/docs/en/how-claude-code-works)

- [Anthropic — Demystifying evals for AI agents](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) (January 2026)

- [Anthropic — Scaling Managed Agents](https://www.anthropic.com/research/managed-agents) (April 2026)

- [Claude Code — Subagents](https://code.claude.com/docs/en/sub-agents)

- [Claude Code — Hooks](https://code.claude.com/docs/en/hooks)

- [Claude Code — Permissions](https://code.claude.com/docs/en/permissions)

- [OpenAI — Harness engineering](https://openai.com/index/harness-engineering/) (engineering case study; February 2026)

**Next lesson:** Context engineering — how to make the right information available at the right moment.
