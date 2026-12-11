# Lesson 2 — Context Engineering

**Module 1 · Harness engineering · Context and knowledge management**

Recommended study time: 30–40 minutes, plus exercises. Prerequisite: Lesson 1.

Context engineering is the discipline of making useful, accurate information available to a model at the appropriate moment. For a coding agent, the challenge is not merely writing a better prompt; it is designing how knowledge is discovered, selected, stored, transferred, refreshed and measured. This lesson applies those ideas to ordinary software development, without requiring an AI-powered product. Building on [Lesson 1](01-agent-architecture.md), we distinguish the context management already supplied by an agent runtime from the additional context engineering that a team can design around it.

## 1. Prompt engineering, context engineering and harness engineering

| Discipline | Primary concern | Example |
|---|---|---|
| Prompt engineering | How to express instructions | Explain a bug-fixing objective clearly |
| Context engineering | What information is supplied to each model request | Retrieve relevant requirements, source files and tests |
| Harness engineering | Design and improve the overall agent execution environment, including context management | Combine tools, project knowledge, workflow guidance, controls and evaluation |

Context includes instructions, tool definitions, conversation history, retrieved documents and tool outputs. It is finite and can grow during a long task. A model's ability to use information may degrade as input grows; a large context window does not establish that every included document is useful. [Source: Anthropic, Effective context engineering for AI agents](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents).

Think of a new engineer working on a checkout bug. Giving them no architecture information risks incorrect assumptions; handing them an entire organisation's documentation wastes attention. A useful starting package is the current ticket, relevant architecture and acceptance criteria, together with a way to retrieve additional evidence.

The three disciplines overlap. Prompt engineering improves instructions; context engineering manages the broader information available to the model, including those instructions. Harness engineering designs the environment that supports both, along with capabilities, workflow, controls and evaluation.

**Diagram 1 — How the three disciplines relate**

```mermaid
flowchart TD
 subgraph H["Harness engineering — overall execution environment"]
  direction TB
  subgraph CE["Context engineering — curate model input"]
   P["Prompt engineering: task instructions"] --> C["Assembled context"]
   K["Selected project knowledge and source code"] --> C
   R["Relevant history and tool results"] --> C
   D["Available tool definitions"] --> C
  end
  C --> M["Language model"]
  M --> T["Runtime: tools, hooks and permissions"]
  T --> R
 end
```

This is a conceptual relationship between responsibilities, not a strict taxonomy or a literal implementation diagram. Prompt engineering can also be performed independently of harness development.

### How context evolves during the agentic loop

Context changes as the agent investigates and acts. A tool result can supply new evidence for the next request. The runtime manages the context passed to the model, while the team's context engineering choices influence which knowledge is available and retained.

**Diagram 2 — Context evolution during execution**

```mermaid
flowchart TD
 A[Project rules and task objective] --> C[Current model context]
 B[Tool and skill definitions] --> C
 D[Selected source and documentation] --> C
 E[Conversation and execution results] --> C
 C --> M[Model chooses next action]
 M --> T[Runtime executes permitted action]
 T --> E
```

The feedback arrow represents new execution results becoming available for subsequent model requests; it does not imply that every previous result must be retained. See [Anthropic's context engineering discussion](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents).

### Built-in context management versus custom context engineering

A coding agent such as Claude Code already gathers information using tools, supplies context to the model and manages the finite context window. It also provides mechanisms for persistent instructions, memory and subagent isolation. The model decides which information to retrieve during execution; the runtime carries out permitted requests and assembles the resulting context. Engineers do not need to build a separate context-management system merely to use these capabilities. See [How Claude Code works](https://code.claude.com/docs/en/how-claude-code-works), [Memory](https://code.claude.com/docs/en/memory), [Context window](https://code.claude.com/docs/en/context-window) and [Subagents](https://code.claude.com/docs/en/sub-agents).

| Context concern | Existing runtime capability | Possible team customisation |
|---|---|---|
| Discovery and retrieval | Model requests file searches and reads through tools | Document repository navigation and important sources of truth |
| Persistent knowledge | Supports project instructions and auto memory | Maintain concise project guidance, architecture and decision records |
| Compression | Supports context compaction | Preserve critical decisions, constraints and progress in durable records |
| Isolation | Supports subagents with separate context windows | Define specialised roles and scope their tasks and capabilities |
| Freshness | Agent can inspect current source and other accessible evidence | Define when critical claims must be revalidated; add checks where enforcement is needed |
| Measurement | Exposes context and usage information and optional telemetry | Attribute resource usage to tasks and evaluate correctness, rework and cost |

These customisations are examples, not prerequisites. Support and defaults vary by runtime and version. Memory and summaries are not guarantees of accuracy, and instructions alone do not enforce a revalidation policy. See [Monitoring](https://code.claude.com/docs/en/monitoring-usage).

**Diagram 3 — Team context design and the existing runtime**

```mermaid
flowchart TD
 A[Team context engineering] --> B[Knowledge structure and maintenance]
 A --> C[Task-specific guidance and evaluation]
 B --> D[Built-in context management]
 C --> D
 D --> E[Model request]
 E --> F[Requested tools and execution results]
 F --> D
```

**Three levels of responsibility:** the runtime manages context assembly and compaction; custom configuration provides project-specific instructions and capabilities; engineering design determines what knowledge should exist, when it should be retrieved, how it should stay current and how its effectiveness should be measured. These are conceptual responsibilities, not a claim about internal implementation boundaries.

For example, an engineer can ask an unmodified coding agent to investigate a checkout defect, and the agent can search the code and read failing tests. A team might improve that experience by maintaining a short architecture guide, recording API contracts and providing a consistent handoff format for larger tasks. This is context engineering without replacing the built-in runtime. Add such mechanisms when they solve a real problem, not simply because they are available.

## 2. Context engineering strategies and common design patterns

A strategy is a broad approach to managing context. A design pattern is a reusable arrangement that addresses a recurring problem and has identifiable trade-offs. A workflow operation, such as transferring findings between agents, may combine several patterns. These terms are useful distinctions for learning; there is no single canonical pattern catalogue established by the sources below.

### Four context engineering strategies

[LangChain's context engineering article](https://www.langchain.com/blog/context-engineering-for-agents) groups common approaches into four categories:

| Strategy | Objective | Example techniques |
|---|---|---|
| Write | Persist information outside the model's current context | Scratchpads, durable memory |
| Select | Bring relevant information into context | Search, retrieval, scoped loading |
| Compress | Reduce context volume | Summarisation, trimming |
| Isolate | Separate working contexts | Focused subagent sessions |

These categories describe what we want to achieve. They are complementary, not competing alternatives.

### Common reusable patterns

The following pattern-style explanations are grounded in practices described by [Anthropic's context engineering article](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents), [LangChain's context engineering article](https://www.langchain.com/blog/context-engineering-for-agents) and [Anthropic's Agent Skills article](https://www.anthropic.com/research/equipping-agents-for-the-real-world-with-agent-skills). They are not a formal industry-standard list.

#### Structured note-taking (externalised memory)

**Problem:** Useful discoveries and task progress must survive context resets or session changes.

**Solution:** Persist a compact, evidence-backed record outside the active context and retrieve it when needed. A task scratchpad can hold short-lived state; durable project knowledge can be reused across tasks.

**Example:** Record the checkout API contract, relevant files, unresolved questions and verification evidence in a Markdown note.

**Trade-off:** Stored interpretations may become stale or incorrect. Record their provenance and validate significant claims. Persistent storage alone does not guarantee that the right information will be retrieved.

**Strategies:** Write and Select.

#### Progressive disclosure and just-in-time retrieval

**Problem:** Loading all project knowledge at the beginning of a task is expensive and may distract the model.

**Solution:** Provide a compact index or entry point; follow references to more detailed information as the task requires it. Progressive disclosure is the organisation of access to increasing levels of detail; just-in-time retrieval is the act of obtaining the needed evidence at runtime. Context scoping determines which information is relevant.

**Example:** A repository guide points to payment architecture and relevant test conventions. The agent follows those references for a payment defect, then searches for the precise implementation.

**Trade-off:** Poor navigation or selection can hide important information. Retrieval also adds tool calls, so essential global constraints may be better loaded initially.

**Strategy:** Select.

#### Compaction and summarisation

**Problem:** A long-running task accumulates history and tool results beyond the useful working context.

**Solution:** Replace selected history with a concise representation that preserves decisions, constraints, current progress and outstanding work. Keep access to original evidence when needed.

**Example:** After a long investigation, retain the identified root cause, relevant source references, failed hypotheses and test plan rather than every raw log.

**Trade-off:** Summarisation is lossy; overly aggressive compression can omit critical details. Use the runtime's existing compaction before introducing custom mechanisms.

**Strategy:** Compress.

#### Subagent context isolation

**Problem:** Independent investigations compete for the same context and introduce unnecessary detail into the coordinator's working state.

**Solution:** Delegate a bounded task to a subagent with its own working context. Supply the objective and relevant constraints, and return a compact, evidence-backed result to the coordinator.

**Example:** Separate investigations of payment validation and inventory behaviour return findings to a main agent.

**Trade-off:** Delegation introduces coordination overhead and may duplicate investigation or omit shared requirements. Separate context is not automatically a filesystem or security boundary.

**Strategies:** Isolate, Select and Compress.

The terminology above follows documented techniques rather than claiming that every technique is a formally named design pattern. Hierarchical knowledge organisation is an information structure, and context handoff is an operation; both are covered in the following section as ways to apply the strategies.

## 3. Applying context engineering in software development

A practical application is a real engineering situation in which one or more strategies and patterns are used. It is not another category of design pattern.

### Progressive disclosure in repository navigation

Context scoping determines which information is relevant; progressive disclosure determines when to load it. A compact task description can contain everything necessary for a simple change without additional lazy-loading machinery. Use selective loading when documents are large, specialised or rarely used.

```mermaid
flowchart TD
 A[Small repository entry point] --> B[Current task]
 B --> C[Relevant architecture guidance]
 B --> D[Applicable implementation procedure]
 B --> E[Source code and tests on demand]
 A -. Not needed for current task .-> F[Unrelated documentation]
```

Illustrative repository layout:

```text
project/
  AGENTS.md
  docs/
    index.md
    architecture/
      overview.md
      frontend.md
      payments.md
    testing.md
    decisions/
  src/
  tests/
```

The entry point should identify universal rules and direct the agent to the right documents. A payment task may require payments architecture and transaction tests, but not every frontend design document. A normal Markdown link is a pointer, not necessarily an automatic import; check your runtime's loading rules.

Example entry-point content (a suggested convention, not a special runtime schema):

```markdown
# Project guidance
- Preserve public API compatibility unless authorised.
- Verify changes with relevant tests.

## Read when relevant
- Payments: docs/architecture/payments.md
- Frontend: docs/architecture/frontend.md
- Test conventions: docs/testing.md
```

Agent Skills demonstrate progressive disclosure through discoverable metadata, skill instructions and additional resources loaded when needed. [Source: Anthropic, Equipping agents with Agent Skills](https://www.anthropic.com/research/equipping-agents-for-the-real-world-with-agent-skills). OpenAI also describes replacing an overly broad repository instruction file with a compact navigation entry point in its [harness engineering case study](https://openai.com/index/harness-engineering/).

### Hierarchical knowledge management

Organise knowledge according to its scope and expected lifetime: organisation policies, project architecture, component contracts, feature requirements and task-local findings. Keep mandatory constraints available and load specialised material only when relevant. This is an information organisation strategy that supports selective retrieval, not a separate standardised pattern.

### Context handoff and resuming interrupted tasks

A handoff is the transfer of information between agents or sessions. It can use structured note-taking to preserve findings, scoping to select relevant material, summarisation to limit volume, and isolated contexts for delegated work. The receiving agent should be given access to original evidence, not merely an unverified conclusion.

For example, an investigation agent hands over a confirmed defect location, requirements, affected interfaces, test criteria, source references and open questions to an implementation agent. The implementation agent validates critical claims against current code before acting. The same approach can help a new session resume interrupted work.

```mermaid
flowchart TD
 A["Investigation agent"] --> B["Write evidence-backed findings"]
 B --> C["Select and summarise relevant context"]
 C --> D["Handoff record"]
 D --> E["Implementation agent or resumed session"]
 E --> F["Validate critical evidence"]
 F --> G["Continue task"]
```

**Diagram 4 — Handoff as a workflow operation that combines context engineering techniques.** This is an illustrative design, not a required runtime feature or a security boundary.

## 4. Context freshness and invalidation

Freshness asks whether supplied information still represents reality. Invalidation identifies knowledge that needs checking again. These concepts resemble cache consistency: source code is evidence of current implementation, while an investigation note is a cached interpretation. However, requirements and architecture decisions may describe intended behaviour; do not automatically rewrite them to match a buggy implementation.

Example: an investigation finds that CartService calculates discounts. A subsequent refactor moves that logic into PricingService. The old investigation was valid when written, but using it for a new feature can now produce an incorrect change.

```mermaid
flowchart TD
 A[Investigation at revision A] --> B[Finding: CartService owns discounts]
 C[Refactor at revision B] --> D[PricingService now owns discounts]
 B --> E[Later task reads old note]
 D --> F[Detect dependency change]
 E --> F
 F --> G[Mark stale and revalidate relevant claim]
 G --> H[Update evidence and continue]
```

### Recommended invalidation strategies

| Strategy | Mechanism | Trade-off |
|---|---|---|
| Source provenance | Record repository, revision and source references | Small documentation cost |
| Validate on use | Re-read critical symbols and contracts before changing code | Extra retrieval, but checks current reality |
| Dependency-aware checks | Identify notes affected by changes to referenced paths | More precise, but dependencies can be incomplete |
| Review-time refresh | Update affected knowledge alongside an architectural change | Requires ownership and discipline |
| Expiry policy | Recheck volatile information after a defined interval | Easy to implement, but age is not proof of staleness |

### Combining invalidation strategies in the task-completion workflow

A useful team workflow is to review the effect of a completed implementation on relevant knowledge before delivery. Do not regenerate every Markdown document after every task.

Dependency-aware checks identify **which** documents may be affected. Review-time refresh specifies **when** to update them. Validate on use checks whether critical claims are still accurate when a later task relies on them. The strategies complement each other.

For example, after moving discount calculation from CartService to PricingService, inspect the changed source and known document dependencies. The checkout and pricing architecture guides may need refreshing; unrelated authentication documentation does not. Update and verify affected knowledge alongside the implementation in the same change when appropriate. A later agent should still check critical assumptions against the current source.

```mermaid
flowchart TD
 A["Implement and verify task"] --> B["Dependency-aware checks: identify affected documents"]
 B --> C{"Any relevant knowledge invalidated?"}
 C -->|Yes| D["Review-time refresh: verify and update affected documents"]
 C -->|No| E["Keep existing documents"]
 D --> F["Deliver code and knowledge changes"]
 E --> F
 F --> G["Next task: validate critical knowledge on use"]
```

**Diagram 5 — Knowledge maintenance from one task to the next.** A documentation impact check is a useful completion step, not proof that all knowledge is fresh. Explicit source references and dependency mappings make detection more systematic; an agent reviewing a diff without such mappings can help but may miss affected knowledge. Treat requirements and design decisions as intended behaviour rather than automatically rewriting them to match code. Critical enforcement requires an appropriate check, not just a prompt.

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

These strategies are engineering design recommendations, not a standardised invalidation protocol. OpenAI's case study describes maintaining repository knowledge and reducing documentation drift; use the principle without assuming its implementation generalises to every repository. [Source](https://openai.com/index/harness-engineering/).

## 5. Measuring context efficiency

Context efficiency is not simply minimising tokens. It is obtaining correct and reliable engineering outcomes while using context and resources economically. A smaller input that causes repeated failed attempts is not necessarily more efficient.

### Context footprint versus cumulative token usage

At each request the model receives an input context. Earlier material may be included again, potentially with prompt caching. Peak context footprint is the largest observed request context; cumulative input usage sums processed input across requests. Cached input still occupies context capacity, even when it has a different billing rate. See [Claude Code context window](https://code.claude.com/docs/en/context-window) and [monitoring](https://code.claude.com/docs/en/monitoring-usage).

| Request | Strategy A: scoped context | Strategy B: extra initial documents |
|---|---:|---:|
| 1 | 10,000 | 30,000 |
| 2 | 15,000 | 35,000 |
| 3 | 20,000 | 40,000 |
| 4 | 25,000 | 45,000 |
| Cumulative input | 70,000 | 150,000 |
| Peak input | 25,000 | 45,000 |

Illustrative arithmetic only. Strategy B includes 20,000 additional tokens at every request and processes 80,000 more input tokens in total. This is not a benchmark or a billing estimate; the extra context could be justified if it improves task success.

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

Claude Code provides a context inspection command, custom status-line context and usage data, and OpenTelemetry metrics for token and cost usage. See [context window](https://code.claude.com/docs/en/context-window), [status line](https://code.claude.com/docs/en/statusline) and [monitoring](https://code.claude.com/docs/en/monitoring-usage). Check installed-version support; not every useful metric is directly available, and task-level attribution may require additional instrumentation.

### A fair experiment

Compare two context strategies on the same set of representative coding tasks. Keep the model, reasoning configuration, starting revision, acceptance criteria, permissions and execution environment consistent. Run repeated trials; record failures, timeouts and interventions as well as successes. Change one context variable at a time where possible. Do not remove security boundaries to optimise token usage.

| Example outcome (hypothetical) | Strategy A | Strategy B |
|---|---:|---:|
| Attempts | 20 | 20 |
| Successful tasks | 16 | 19 |
| Total tokens across all attempts | 3,000,000 | 2,000,000 |
| Success rate | 80% | 95% |
| Tokens per successful task | 187,500 | 105,263 (rounded) |

Formula: tokens per successful task = total tokens consumed across successful and unsuccessful attempts / number of successful tasks. In this hypothetical example, B uses fewer tokens per success, but 20 trials alone do not establish a general performance advantage. Also compare actual monetary cost, task difficulty and failure severity. When no task succeeds, report the metric as undefined rather than zero.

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

**Exercise A — Selective loading.** In a disposable repository, create a short entry point, two specialised architecture documents and a small coding task. Ask an agent to inspect and implement the task. Observe which documents it retrieves and whether the acceptance tests pass. Repeat with both architecture documents loaded initially.

**Exercise B — Freshness.** Write evidence-backed notes about a function's ownership, then move the function in a separate change. Identify affected documents using their source references, refresh the relevant notes before delivery and leave unrelated documents unchanged. Compare this with a run where the stale note is retained. Start a new session and validate the relevant symbol against current code in both cases. Observe correctness and repeated discovery work.

**Exercise C — Measurement.** Record initial context footprint and cumulative token usage where available. Compare the two loading strategies over several repeated tasks using the same model and settings. Record task correctness, cost and rework before drawing conclusions.

## 8. Check your understanding

1. Why is context scoping different from progressive disclosure?

2. When is a repeated source read justified?

3. Does a cached prompt occupy context space?

4. Why should intended requirements not be automatically rewritten to match existing code?

5. Which metric would expose a context-saving strategy that causes more failed attempts?

6. Is context handoff a strategy, pattern or workflow operation? Which techniques can it combine?

7. How do dependency-aware checks, review-time refresh and validate on use work together?

**Answer guide:** (1) Scoping determines relevance; disclosure determines loading time. (2) When validating assumptions or obtaining missing evidence. (3) Yes. (4) The implementation could be wrong. (5) Task success rate and total cost or tokens per successful task, alongside failure severity. (6) A workflow operation; it can combine note-taking, scoping, compression and isolation. (7) Identify affected knowledge, refresh it at delivery, and verify important claims when the next task uses them.

## Key takeaways

Provide the right information at the right time. Preserve reusable discoveries with provenance, keep critical claims verifiable and separate task-specific context when useful. Start simple: more documentation, more subagents and more complex retrieval do not inherently improve outcomes. Measure quality and cost together before adopting a more complex context architecture. Understand the runtime's existing capabilities before introducing custom context management; customise only where there is a meaningful engineering gap.

## Further reading

- [Anthropic — Effective context engineering for AI agents](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents) (September 2025)

- [LangChain — Context Engineering](https://www.langchain.com/blog/context-engineering-for-agents) (July 2025)

- [Anthropic — Equipping agents with Agent Skills](https://www.anthropic.com/research/equipping-agents-for-the-real-world-with-agent-skills) (October 2025)

- [OpenAI — Harness engineering](https://openai.com/index/harness-engineering/) (February 2026)

- [Claude Code — Explore the context window](https://code.claude.com/docs/en/context-window)

- [Claude Code — Monitoring](https://code.claude.com/docs/en/monitoring-usage)

**Next lesson:** Capability engineering — tools, skills, MCP and reusable agent capabilities.
