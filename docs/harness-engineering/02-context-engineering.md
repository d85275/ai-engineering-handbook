# Lesson 2 — Context Engineering

**Module 1 · Harness engineering · Context and knowledge management**

**Version 1.0.0 · Last revised 12 December 2026**

Recommended study time: 30–40 minutes, plus exercises. Prerequisite: Lesson 1.

Building on [Lesson 1](01-agent-architecture.md), this lesson explains how to improve the information available to a coding agent. You will learn how to use existing context management mechanisms, organise repository knowledge, select relevant documents, preserve useful findings, keep them current and evaluate the results.

### Running example — a checkout discount defect

Throughout this lesson, we use a single fictional software engineering task to explore context engineering.

**Requirement:** Apply a 10% discount to the merchandise subtotal before adding the delivery charge.

**Problem:** CheckoutService incorrectly applies the discount to the total, including delivery.

| Calculation | Expected | Actual |
|---|---:|---:|
| Subtotal | £100 | £100 |
| Delivery | £5 | £5 |
| Discount | £10 | £10.50 |
| Final price | £95 | £94.50 |

**Developer's task:** Investigate the root cause, fix the implementation and verify the result.

**Key learning question:** How can we ensure the coding agent receives the right information at the right time to complete this task effectively?

## 1. What is context engineering?

**Context engineering** is the practice of designing and managing the information supplied to a model at each invocation so that it can perform its task effectively. It involves choosing what to include, when to retrieve additional information, what to retain and how to keep that information relevant and accurate within a finite context window. [Source: Anthropic, Effective context engineering for AI agents](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents).

For the checkout bug, this means making the discount business rule, relevant architecture, implementation evidence and regression test results available when they are needed. The objective is not simply to give the agent more information, but to give it useful information.

### 1.1 Prompt engineering vs context engineering vs harness engineering

| Discipline | Primary concern | Example |
|---|---|---|
| Prompt engineering | How to express instructions | Explain a bug-fixing objective clearly |
| Context engineering | What information is supplied to each model request | Retrieve relevant requirements, source files and tests |
| Harness engineering | Design and improve the overall agent execution environment, including context management | Combine tools, project knowledge, workflow guidance, controls and evaluation |

These disciplines overlap: instructions are part of context, and context management is a concern of harness engineering. For example, a clearer bug report improves the prompt; a discoverable discount specification improves context; an enforced regression-test gate is a harness control. A large context window does not make every included document useful. [Source: Anthropic, Effective context engineering for AI agents](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents).

### 1.2 What information does the model receive?

In an interactive task, the developer submits a request. The existing runtime prepares the context for a model invocation. Instructions, selected information and available tool definitions are potential inputs, not a fixed sequence of steps or a list of documents that must all be read initially.

**Diagram 1 — From a developer task to model context**

```mermaid
flowchart TD
 U["Developer: Fix the checkout discount bug"] --> C["Context for this model request"]
 I["Built-in system instructions"] --> C
 P["Project guidance: coding rules"] --> C
 K["Selected knowledge: discount rule and architecture, if retrieved"] --> C
 T["Available tool definitions: search, read, edit, shell"] --> C
 S["Relevant session history and previous results, if any"] --> C
 C --> M["Claude model"]
```

The user task starts the interactive work in this example; some instructions and tool metadata can already be loaded before the user submits it. The other arrows show possible information sources, not additional triggers. The runtime assembles the request. The model can request project knowledge and source code later; not every source in the diagram must appear in the first request. See [How Claude Code works](https://code.claude.com/docs/en/how-claude-code-works) and [Effective context engineering](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents).

### 1.3 How context evolves during a session

| Concept | Meaning |
|---|---|
| Session | The logical scope of ongoing interaction and associated working state |
| Assembled context | The information actually supplied for a particular model request |
| Context window | The model's finite capacity for context |

These are different: one session can contain many model requests. The context for each request can change as the agent retrieves information, obtains tool results and retains or compresses earlier material. Not all stored session history must be included in every request.

**Diagram 2 — One session, evolving model context**

```mermaid
flowchart TD
 A["Initial request: task, applicable instructions and tools"] -->|Retrieve relevant files and rule| B["Later request: retained context plus CheckoutService code and discount rule"]
 B -->|Run existing regression test| C["Later request: retained context plus failure: actual £94.50, expected £95"]
 C -->|Edit calculation and rerun test| D["Later request: retained context plus changes and passing result £95"]
 D --> E["Model reviews evidence and reports outcome"]
```

These snapshots show selected stages of the same session, not consecutive API calls. Each arrow can encompass multiple model requests and tool executions. Earlier information can be retained, selected or compressed. The diagram focuses on what changes in the model input, not the detailed agentic loop. See [Claude Code context window](https://code.claude.com/docs/en/context-window).

### 1.4 Built-in context management versus custom context engineering

Coding agents such as Claude Code already provide fundamental context management mechanisms, including file retrieval, context assembly, compaction, persistent instructions and separate subagent contexts. Context engineering does not require implementing these mechanisms from scratch.

Engineers design how those mechanisms are used in their project: what knowledge to maintain, how to organise it, when to retrieve it, how to keep it accurate and how to evaluate it. Understanding the existing runtime is a prerequisite, not the entirety of context engineering.

See [How Claude Code works](https://code.claude.com/docs/en/how-claude-code-works), [Memory](https://code.claude.com/docs/en/memory), [Context window](https://code.claude.com/docs/en/context-window) and [Subagents](https://code.claude.com/docs/en/sub-agents).

| Context concern | Existing runtime capability | Possible team customisation |
|---|---|---|
| Discovery and retrieval | Model requests file searches and reads through tools | Document repository navigation and important sources of truth |
| Persistent knowledge | Supports project instructions and auto memory | Maintain concise project guidance, architecture and decision records |
| Compression | Supports context compaction | Preserve critical decisions, constraints and progress in durable records |
| Isolation | Supports subagents with separate context windows | Define specialised roles and scope their tasks and capabilities |
| Freshness | Agent can inspect current source and other accessible evidence | Define when critical claims must be revalidated; add checks where enforcement is needed |
| Measurement | Exposes context and usage information and optional telemetry | Attribute resource usage to tasks and evaluate correctness, rework and cost |

These customisations are examples, not prerequisites. Support and defaults vary by runtime and version. Memory and summaries are not guarantees of accuracy, and instructions alone do not enforce a revalidation policy. See [Monitoring](https://code.claude.com/docs/en/monitoring-usage).

**Diagram 3 — What the team designs and what the runtime manages**

```mermaid
flowchart TD
 subgraph TEAM["Team context design"]
  K["Reusable knowledge: checkout architecture, discount rules, testing conventions"]
  T["Task-specific guidance: defect, scope, acceptance criterion"]
 end
 K --> R["Built-in runtime: assemble context and execute retrieval requests"]
 T --> R
 R --> M["Model context for the checkout task"]
 M --> A["Model reasons and requests relevant information"]
 A -->|Requested files and other evidence| R
```

The two team inputs are complementary, not successive steps. The runtime automatically loads applicable instructions and manages context; during investigation, the model decides which additional evidence to request, guided by the task and available configuration. The runtime executes permitted retrieval requests and supplies results. Automatic loading rules and explicit references can also influence selection. These mechanisms do not guarantee that documentation is accurate or that all relevant evidence is found. Section 5 explains how to evaluate the team's choices.

## 2. Context management categories, strategies and design patterns

Context engineering involves several kinds of information-management operations. To design a useful strategy, an engineer must decide what information to manage, when and why, and which mechanisms to use. Simply naming an operation does not specify those decisions.

### 2.1 Four categories of context management

[LangChain's context engineering article](https://www.langchain.com/blog/context-engineering-for-agents) (2 July 2025) describes Write, Select, Compress and Isolate as broad strategies and groups them into four general categories. Here we use **categories** to distinguish these action-oriented labels from a concrete engineering strategy for a project.

| Category | Action | Example engineering strategy for the checkout task |
|---|---|---|
| Write | Persist information outside the active model context | Preserve verified investigation findings and source references so later tasks can reuse them |
| Select | Bring relevant information into model context | Retrieve documents based on ticket scope, component responsibilities and discovered dependencies |
| Compress | Reduce context volume while retaining useful information | Summarise investigation logs while preserving the discount rule, root cause and test evidence |
| Isolate | Separate working contexts | Delegate independent investigations into the implementation and business rules when task complexity justifies it |

These categories can be combined; they are not sequential stages or mutually exclusive alternatives.

### 2.2 From category to implementation

The following distinctions are a teaching framework for reasoning about context design, not a formal industry taxonomy or a mandatory sequence of architectural decisions.

| Level | Question it answers | Checkout example |
|---|---|---|
| Category | What kind of context-management operation is needed? | Select |
| Engineering strategy | What should we do, when and why? | Load specialised documentation when it becomes relevant to the task, while keeping mandatory constraints available |
| Design pattern | What reusable solution addresses the recurring problem? | Progressive disclosure through a compact navigation entry point and detailed references |
| Implementation | How do we realise that solution in this environment? | A CLAUDE.md entry point links to an architecture overview and specialised checkout and pricing documents; the agent retrieves relevant files using existing tools |

A category identifies the kind of operation. A strategy specifies the engineering approach. A pattern describes a reusable solution with applicability and trade-offs. An implementation adapts that solution to the repository and runtime.

For example, the Select category does not by itself tell us which documents to retrieve, when to retrieve them or how to assess their relevance. A selective-loading strategy answers those questions. Progressive disclosure is one way to implement that strategy; explicit document references or other retrieval approaches may also be appropriate. Section 3 explains how the ticket, scope and architecture overview work together.

A workflow operation such as context handoff may combine several categories, strategies and patterns. There is no requirement to use every category for every task.

### 2.3 Common reusable patterns

The following pattern-style explanations are grounded in practices described by [Anthropic's context engineering article](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents), [LangChain's context engineering article](https://www.langchain.com/blog/context-engineering-for-agents) and [Anthropic's Agent Skills article](https://www.anthropic.com/research/equipping-agents-for-the-real-world-with-agent-skills). They are not a formal industry-standard list.

#### Structured note-taking (externalised memory)

**Problem:** Useful discoveries and task progress must survive context resets or session changes.

**Solution:** Persist a compact, evidence-backed record outside the active context and retrieve it when needed. A task scratchpad can hold short-lived state; durable project knowledge can be reused across tasks.

**Example:** Record the discount rule, CheckoutService source reference, failing £94.50 test, unresolved questions and later verification evidence in a Markdown note.

**Trade-off:** Stored interpretations may become stale or incorrect. Record their provenance and validate significant claims. Persistent storage alone does not guarantee that the right information will be retrieved.

**Related categories:** Write and Select.

#### Progressive disclosure

**Problem:** Loading all project knowledge at the beginning of a task is expensive and may distract the model.

**Solution:** Provide a compact index or entry point; follow references to more detailed information as the task requires it. Progressive disclosure structures access to increasingly detailed information. Just-in-time retrieval is a supporting technique: obtain the needed evidence when it is relevant. Context scoping determines which information is relevant.

**Example:** For the checkout defect, a repository guide points to checkout and pricing architecture and test conventions. The agent follows the relevant references, then searches for the precise calculation.

**Trade-off:** Poor navigation or selection can hide important information. Retrieval also adds tool calls, so essential global constraints may be better loaded initially.

**Related category:** Select.

#### Context compaction

**Problem:** A long-running task accumulates history and tool results beyond the useful working context.

**Solution:** Compact selected history using summarisation while preserving decisions, constraints, current progress and outstanding work. Summarisation is the supporting technique; compaction is the context-management process that uses it. Keep access to original evidence when needed.

**Example:** Retain the discount-on-delivery root cause, relevant source references, failed hypotheses and expected £95 regression result rather than every raw checkout log.

**Trade-off:** Summarisation is lossy; overly aggressive compression can omit critical details. Use the runtime's existing compaction before introducing custom mechanisms.

**Related category:** Compress.

#### Subagent context isolation

**Problem:** Independent investigations compete for the same context and introduce unnecessary detail into the coordinator's working state.

**Solution:** Delegate a bounded task to a subagent with its own working context. Supply the objective and relevant constraints, and return a compact, evidence-backed result to the coordinator.

**Example:** For a more complex checkout defect, one subagent can investigate the discount implementation while another checks the intended discount rule and regression tests. Both return evidence to the coordinator. For this simple example a single agent may be sufficient.

**Trade-off:** Delegation introduces coordination overhead and may duplicate investigation or omit shared requirements. Separate context is not automatically a filesystem or security boundary.

**Related categories:** Isolate, Select and Compress.

The terminology above follows documented techniques rather than claiming that every technique is a formally named design pattern. Hierarchical knowledge organisation is an information structure, and context handoff is a workflow operation; both are covered in the following section as ways to apply the categories and strategies.

## 3. Applying context engineering in software development

The following examples apply the categories, strategies and patterns from Section 2 to repository navigation, knowledge organisation and handoff.

### Progressive disclosure in repository navigation

Apply the Select category using a selective-loading strategy and a progressive disclosure pattern. The repository provides a navigation map; the agent retrieves detailed knowledge as the investigation warrants it. A compact task description may already suffice for a simple change.

### How does the agent select documents?

A useful selection process combines three inputs: the ticket describes the objective and acceptance criteria; the defined scope identifies likely components and boundaries; and the architecture overview or documentation index maps responsibilities and dependencies to relevant knowledge. The agent can discover additional dependencies by inspecting source code and tests. A scope is not necessarily a complete list of relevant files.

| Selection approach | How it works | Trade-off |
|---|---|---|
| Explicit | The ticket lists known relevant documents | Predictable starting point; can miss unforeseen dependencies |
| Model-driven | The model selects documents using the ticket, scope, index and investigation | Flexible; depends on the quality of navigation and model judgement |
| Hybrid | The ticket supplies known references and the model discovers additional relevant evidence | A useful default for nontrivial tasks; still requires validation |

The hybrid approach is a recommendation, not a mandatory vendor workflow. Keep universal constraints available; do not make the agent discover safety or required project rules only by chance.

**Diagram 4 — Selecting documents for the checkout task**

```mermaid
flowchart TD
 A["Ticket: fix discount bug; scope: checkout and pricing"] --> B["Read project guidance and architecture overview"]
 B --> C["Retrieve checkout.md, pricing.md and testing.md"]
 B -. Defer unless relevant .-> D["authentication.md and notifications.md"]
 C --> E["Inspect discount source code and regression tests"]
 E --> F{"New relevant dependency found?"}
 F -->|Yes| G["Retrieve additional evidence"]
 F -->|No| H["Continue with sufficient context"]
 G --> E
```

The example shows how an agent can use the task and repository navigation to select information, not a fixed retrieval algorithm. The investigation can reveal further dependencies, so retrieval may repeat. Deferred documents remain discoverable when needed.

Illustrative repository layout:

```text
project/
  CLAUDE.md
  docs/
    index.md
    architecture/
      overview.md
      checkout.md
      pricing.md
      authentication.md
      notifications.md
    testing.md
    decisions/
  src/
  tests/
```

For Claude Code, a project instructions file can direct the agent to the architecture overview. Runtimes may support different instruction-file conventions. In Claude Code, a plain Markdown path or link can serve as a pointer for on-demand retrieval, whereas the documented `@path` import loads the referenced content with the instruction file. Do not use eager imports for documents intended to be retrieved selectively. [Source: Claude Code, Store instructions and memories](https://code.claude.com/docs/en/memory).

Example entry-point content (a suggested convention, not a special runtime schema):

```markdown
# Project guidance
- Preserve public API compatibility unless authorised.
- Verify changes with relevant tests.

## Navigate the repository
- Component responsibilities: docs/architecture/overview.md
- Checkout: docs/architecture/checkout.md
- Pricing: docs/architecture/pricing.md
- Test conventions: docs/testing.md
```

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

The architecture overview can map additional dependencies that the ticket author did not anticipate. The model uses the known references and requests further information when the investigation warrants it. If a necessary change exceeds the authorised scope, seek clarification rather than silently expanding the task.

Agent Skills demonstrate progressively loaded information through discoverable metadata, instructions and additional resources. [Source: Anthropic, Equipping agents with Agent Skills](https://www.anthropic.com/research/equipping-agents-for-the-real-world-with-agent-skills). OpenAI describes replacing an overly broad repository instruction file with a compact navigation entry point in its [harness engineering case study](https://openai.com/index/harness-engineering/).

### Hierarchical knowledge management

Apply Write and Select by organising knowledge according to its scope and expected lifetime. In the checkout example, project-wide testing rules belong in common guidance, the discount rule belongs in authoritative business documentation, component responsibilities belong in architecture documents, and the failing £94.50 test output belongs in task-local findings. Keep mandatory constraints available; retrieve specialised knowledge when relevant. This is an information organisation strategy, not a separate standardised pattern.

### Context handoff and resuming interrupted tasks

A handoff is the transfer of information between agents or sessions. It can use structured note-taking to preserve findings, scoping to select relevant material, summarisation to limit volume, and isolated contexts for delegated work. The receiving agent should be given access to original evidence, not merely an unverified conclusion.

For a larger version of the checkout task, an investigation agent can hand over the discount-on-delivery root cause, source references, acceptance criterion and remaining questions. The implementation agent validates the findings and reruns the regression test. The same approach can help a new session resume interrupted work.

**Diagram 5 — Checkout context handoff**

```mermaid
flowchart TD
 A["Investigation agent: locate incorrect discount"] --> B["Write findings with CheckoutService source reference"]
 B --> C["Select root cause, discount rule and expected £95 result"]
 C --> D["Compact handoff record"]
 D --> E["Implementation agent or resumed session"]
 E --> F["Validate current code, fix and test"]
```

Handoff is a workflow operation combining writing, selection and compression, with isolation when using separate agents. It is not a required runtime feature or security boundary.

## 4. Context freshness and invalidation

Freshness asks whether supplied information still represents reality. Invalidation identifies knowledge that needs checking again. These concepts resemble cache consistency: source code is evidence of current implementation, while an investigation note is a cached interpretation. However, requirements and architecture decisions may describe intended behaviour; do not automatically rewrite them to match a buggy implementation.

Continuing the checkout example: after the bug fix, an investigation note correctly records that CheckoutService calculates the discount. A subsequent refactor moves that responsibility into PricingService without changing the business rule. The old note is now stale even though the expected checkout price remains £95.

**Diagram 6 — When previously accurate knowledge becomes stale**

```mermaid
flowchart TD
 A[Revision A: CheckoutService owns discount calculation] --> B[Verified investigation note]
 B --> C[Revision B: move calculation to PricingService]
 C --> D[Old note still names CheckoutService]
 D --> E[Revalidate ownership and update affected note]
```

The change in implementation ownership, not the unchanged business rule, invalidates the recorded finding.

### Supporting mechanisms and freshness policies

| Approach | Role | Mechanism and trade-off |
|---|---|---|
| Source provenance | Supporting mechanism | Record repository, revision and source references. Helps trace evidence but does not itself invalidate or verify a claim. |
| Validate on use | Revalidation strategy | Re-read critical symbols and contracts before relying on them. Adds retrieval work. |
| Dependency-aware checks | Invalidation strategy | Flag notes potentially affected by changed source or contracts. Depends on accurate dependency information. |
| Review-time refresh | Maintenance policy | Revalidate and update affected knowledge alongside implementation changes. Requires ownership. |
| Expiry policy | Revalidation trigger | Recheck volatile information after a defined interval. Age alone does not prove staleness. |

### Combining invalidation strategies in the task-completion workflow

A useful team workflow is to review the effect of a completed implementation on relevant knowledge before delivery. Do not regenerate every Markdown document after every task.

Dependency-aware checks identify **which** documents may be affected. Review-time refresh specifies **when** to verify and update them. Validate on use checks critical claims when a later task relies on them. Source provenance supports all three. These approaches complement each other.

For example, after moving discount calculation from CheckoutService to PricingService, inspect the changed source and known document dependencies. The checkout and pricing architecture guides may need refreshing; unrelated authentication documentation does not. Update and verify affected knowledge alongside the implementation in the same change when appropriate. A later agent should still check critical assumptions against the current source.

**Diagram 7 — Knowledge maintenance from one checkout task to the next**

```mermaid
flowchart TD
 A["Complete refactor: CheckoutService to PricingService"] --> B["Dependency-aware checks: assess source references"]
 B --> C["Affected: checkout.md and pricing.md"]
 B --> D["Unaffected: authentication.md"]
 C --> E["Review-time refresh: update and verify"]
 D --> F["Keep unchanged"]
 E --> G["Deliver code and relevant documentation"]
 F --> G
 G --> H["Next task: validate critical claims on use"]
```

A documentation impact check is a useful completion step, not proof that all knowledge is fresh. Explicit source references and dependency mappings make detection more systematic; an agent reviewing a diff without such mappings can help but may miss affected knowledge. Treat requirements and design decisions as intended behaviour rather than automatically rewriting them to match code. Critical enforcement requires an appropriate check, not just a prompt.

Suggested illustrative metadata:

```yaml
claim: PricingService owns discount calculation
source: src/pricing/discount-service  # illustrative source path
verified_revision: example-commit-id
status: verified_at_revision
recheck_when:
  - pricing API changes
  - referenced implementation changes
```

Do not present a commit ID or timestamp as proof that a claim is correct. It identifies the revision against which evidence was examined. A change to a referenced file is a signal to revalidate; unchanged files also do not guarantee freshness when external contracts or dependencies change.

These approaches are engineering design recommendations, not a standardised invalidation protocol. OpenAI's case study describes maintaining repository knowledge and reducing documentation drift; use the principle without assuming its implementation generalises to every repository. [Source](https://openai.com/index/harness-engineering/).

## 5. Measuring context efficiency

Context efficiency is not simply minimising tokens. It is obtaining correct and reliable engineering outcomes while using context and resources economically. A smaller input that causes repeated failed attempts is not necessarily more efficient.

### Context footprint versus cumulative token usage

At each request the model receives an input context. Earlier material may be included again, potentially with prompt caching. For this comparison, **peak input footprint** is the largest observed input-token count for a single request; **cumulative input usage** sums the input-token counts across requests. Neither is the model's configured context-window limit. Count cached input as well as fresh input; caching may change cost without reducing the size of model input. See [Claude Code context window](https://code.claude.com/docs/en/context-window) and [monitoring](https://code.claude.com/docs/en/monitoring-usage).

| Request | Scoped context | Extra initial documents |
|---|---:|---:|
| 1 | 10,000 | 30,000 |
| 2 | 15,000 | 35,000 |
| 3 | 20,000 | 40,000 |
| 4 | 25,000 | 45,000 |
| Cumulative input | 70,000 | 150,000 |
| Peak input | 25,000 | 45,000 |

Illustrative arithmetic for four requests in the checkout task. The extra-documents approach includes 20,000 more input tokens at every request, giving 80,000 more cumulative input tokens. This assumes the extra material remains in context across these requests. It is not a benchmark or billing estimate; additional context could be justified if it improves task success.

### Useful measurements

| Metric | Interpretation |
|---|---|
| Initial and peak context footprint | Capacity pressure |
| Cumulative input and output tokens | Total model work; distinguish cache read/write and fresh input |
| Compaction frequency | Context pressure and potential information loss |
| Repeated source retrieval | Investigation signal, not automatically waste |
| Acceptance-test and task success rates | Correctness and reliability |
| Cost and duration per successful task | Resource efficiency |
| Human intervention and review rework | Delivery burden |

In Claude Code, `/context` provides a breakdown of current context usage, the status line exposes context and usage fields, and optional OpenTelemetry monitoring exposes token and cost metrics. For cumulative input from the documented telemetry fields, sum fresh input, cache-read input and cache-creation input; do not count a cache token twice. Use request-level observations for peak input footprint and aggregate the relevant requests (including delegated work) for task-level resource usage. See [context window](https://code.claude.com/docs/en/context-window), [status line](https://code.claude.com/docs/en/statusline) and [monitoring](https://code.claude.com/docs/en/monitoring-usage). Check installed-version support and metric semantics. Task-level attribution, correctness and review effort may require additional instrumentation.

### A fair experiment

Compare two context strategies on the same set of representative coding tasks. Keep the model, reasoning configuration, starting revision, acceptance criteria, permissions and execution environment consistent. Run repeated trials; record failures, timeouts and interventions as well as successes. Change one context variable at a time where possible. Do not remove security boundaries to optimise token usage.

The next table is a separate hypothetical evaluation of two project-level approaches: unstructured retrieval versus guided retrieval using a compact repository map. It does not reuse the four-request comparison above.

| Example outcome (hypothetical) | Unstructured retrieval | Guided retrieval |
|---|---:|---:|
| Attempts | 20 | 20 |
| Successful tasks | 16 | 19 |
| Total tokens across all attempts | 3,000,000 | 2,000,000 |
| Success rate | 80% | 95% |
| Tokens per successful task | 187,500 | 105,263 (rounded) |

Formula: tokens per successful task = total tokens consumed across successful and unsuccessful attempts / number of successful tasks. In this hypothetical example, guided retrieval uses fewer tokens per success, but 20 attempts per approach do not establish a general performance advantage. Also compare actual monetary cost, task difficulty and failure severity. When no task succeeds, report the metric as undefined rather than zero.

An ablation experiment removes or changes one context component and compares results. Try a shorter project overview or a different retrieval policy, keeping required constraints intact. Token count is observable; the usefulness of a particular context fragment requires an outcome-based experiment or careful qualitative analysis.

## 6. Common context engineering anti-patterns

| Anti-pattern | Why it can fail | Better approach |
|---|---|---|
| Context dumping | Unrelated documents consume context and may obscure useful evidence | Start with essential constraints; retrieve relevant details on demand |
| Over-compression | Summaries can omit important requirements, exceptions or unresolved issues | Preserve critical facts and links to original evidence |
| Stale context | Previously correct notes may no longer reflect the implementation | Record provenance and revalidate important claims |
| Over-isolation | Workers may miss shared contracts or repeat discovery | Give each worker sufficient task context and access to necessary shared knowledge |
| Excessive documentation | Duplicated or unowned knowledge can drift | Maintain concise, authoritative documents with clear ownership |
| Premature optimisation | Fewer tokens may coincide with more failures or rework | Compare correctness, cost and interventions on representative tasks |
| Reinventing built-in capabilities | Extra infrastructure can increase maintenance without improving outcomes | Start with the existing runtime; extend it when observed gaps justify doing so |

These are engineering recommendations, not measured rankings of failure causes. The trade-offs follow from the retrieval, compression and isolation strategies discussed in [Effective context engineering for AI agents](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents) and the repository knowledge practices described in [Harness engineering](https://openai.com/index/harness-engineering/).

## 7. Practical exercises

**Exercise A — Selective loading.** In a disposable repository, recreate the checkout discount defect with a regression test, a short entry point, checkout and pricing architecture documents and unrelated authentication guidance. Compare model-driven selection with a ticket containing explicit starting references. Observe which documents are retrieved, whether the acceptance tests pass and whether additional dependencies are discovered. Repeat with all documents initially loaded.

**Exercise B — Freshness.** Write evidence-backed notes about CheckoutService owning discount calculation, then move the calculation to PricingService in a separate change. Identify affected documents using their source references, refresh the relevant notes before delivery and leave unrelated documents unchanged. Compare this with a run where the stale note is retained. Start a new session and validate the relevant symbol against current code in both cases. Observe correctness and repeated discovery work.

**Exercise C — Measurement.** Compare scoped context with loading all project documents initially, using repeated checkout-task trials from the same starting revision and model settings. Record fresh and cached input, output tokens, peak input footprint, correctness, cost and rework across all attempts, including failures. Calculate tokens per successful task before drawing conclusions.

## 8. Check your understanding

1. Why is context scoping different from progressive disclosure?

2. When is a repeated source read justified?

3. Does a cached prompt occupy context space?

4. Why should intended requirements not be automatically rewritten to match existing code?

5. Which metric would expose a context-saving strategy that causes more failed attempts?

6. Is context handoff a strategy, pattern or workflow operation? Which techniques can it combine?

7. How do dependency-aware checks, review-time refresh and validate on use work together?

8. How is a session different from the context for a model request?

9. How can a ticket, scope and architecture overview work together to guide document selection?

10. Why is Select a context management category rather than a complete project-specific strategy? Give an example of a strategy, pattern and implementation.

**Answer guide:** (1) Scoping determines relevance; progressive disclosure structures access to increasingly detailed information, and just-in-time retrieval obtains it when needed. (2) When validating assumptions or obtaining missing evidence. (3) Yes. (4) The implementation could be wrong. (5) Task success rate and total cost or tokens per successful task, alongside failure severity. (6) A workflow operation; it can combine note-taking, scoping, compression and isolation. (7) Use source references to flag potentially affected knowledge, verify and refresh it at delivery, and revalidate important claims when the next task uses them. (8) A session spans ongoing work and can contain multiple requests, each with its own assembled context. (9) The ticket provides the objective and acceptance criteria, scope narrows the investigation, and architecture maps components and references; the model retrieves additional evidence when relevant. (10) Select identifies an operation but does not specify what to retrieve, when or why. A strategy might load specialised knowledge on demand; progressive disclosure is a reusable pattern, and a repository guide with links to component documents is one implementation.

## Key takeaways

Context engineering is the design of useful model input, not merely the implementation of a new runtime. Choose project-specific strategies for writing, selecting, compressing and isolating information; use reusable patterns when they solve a recurring problem. Keep durable knowledge traceable and fresh, and validate important claims when they are used. Evaluate correctness and resource use together before adding complexity.

## Further reading

- [Anthropic — Effective context engineering for AI agents](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents) (September 2025)

- [LangChain — Context Engineering](https://www.langchain.com/blog/context-engineering-for-agents) (July 2025)

- [Anthropic — Equipping agents with Agent Skills](https://www.anthropic.com/research/equipping-agents-for-the-real-world-with-agent-skills) (October 2025)

- [OpenAI — Harness engineering](https://openai.com/index/harness-engineering/) (February 2026)

- [Claude Code — Explore the context window](https://code.claude.com/docs/en/context-window)

- [Claude Code — Monitoring](https://code.claude.com/docs/en/monitoring-usage)

**Next lesson:** Capability engineering — tools, skills, MCP and reusable agent capabilities.
