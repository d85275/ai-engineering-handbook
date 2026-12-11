# Lesson 2 — Context Engineering

**Module 1 · Harness engineering · Context and knowledge management**

Recommended study time: 30–40 minutes, plus exercises. Prerequisite: Lesson 1.

Context engineering is the discipline of making useful, accurate information available to a model at the appropriate moment. For a coding agent, the challenge is not merely writing a better prompt; it is designing how knowledge is discovered, selected, stored, transferred, refreshed and measured. This lesson applies those ideas to ordinary software development, without requiring an AI-powered product. Building on [Lesson 1](01-agent-architecture.md), we distinguish the context management already supplied by an agent runtime from the additional context engineering that a team can design around it.

## 1. Prompt engineering versus context engineering

| Discipline | Primary concern | Example |
|---|---|---|
| Prompt engineering | How to express instructions | Explain a bug-fixing objective clearly |
| Context engineering | What information is supplied to each model request | Retrieve relevant requirements, source files and tests |
| Harness engineering | Design and improve the overall agent execution environment, including context management | Combine tools, project knowledge, workflow guidance, controls and evaluation |

Context includes instructions, tool definitions, conversation history, retrieved documents and tool outputs. It is finite and can grow during a long task. A model's ability to use information may degrade as input grows; a large context window does not establish that every included document is useful. [Source: Anthropic, Effective context engineering for AI agents](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents).

Think of a new engineer working on a checkout bug. Giving them no architecture information risks incorrect assumptions; handing them an entire organisation's documentation wastes attention. A useful starting package is the current ticket, relevant architecture and acceptance criteria, together with a way to retrieve additional evidence.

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

## 2. A design-pattern vocabulary

LangChain's engineering article organises context management into four categories: write, select, compress and isolate. This is a useful taxonomy, not a formal industry standard. [Source: Context Engineering](https://www.langchain.com/blog/context-engineering-for-agents). The expanded pattern names below are teaching labels for related approaches.

| Category | Purpose | Familiar analogy |
|---|---|---|
| Write | Preserve knowledge outside the current request | Persistent storage |
| Select | Retrieve relevant information | Query and lazy loading |
| Compress | Retain important information in fewer tokens | Lossy compression |
| Isolate | Separate independent task contexts | Execution scopes |

### Pattern 1 — Externalised memory

Store verified investigation results, decisions or progress notes in a repository document or other durable store. For example, a discovery agent records the location of a checkout API and its error-handling contract so that a future agent can resume investigation. Preserve references to original evidence. Risk: incorrect or outdated notes can mislead every subsequent reader.

### Pattern 2 — Progressive disclosure

Use a small, discoverable entry point that directs the agent to detailed resources only when needed. Risk: a missing or unclear pointer may prevent the agent from finding essential requirements. [Source: OpenAI, Harness engineering](https://openai.com/index/harness-engineering/).

### Pattern 3 — Just-in-time retrieval

Fetch missing evidence when a task requires it: search for a symbol, inspect a relevant test or query an issue tracker. Avoid retrieving broad result sets without a reason. Progressive disclosure structures access to knowledge; just-in-time retrieval determines when to fetch it.

### Pattern 4 — Context isolation and scoping

Assign a focused task to a worker with relevant context rather than sharing an entire investigation transcript. Have it return concise findings and evidence. Separate contexts help contain unrelated information; they can also increase coordination overhead, repeat work and lose details during handoff. [Source: Claude Code subagents](https://code.claude.com/docs/en/sub-agents).

### Pattern 5 — Context compression

Distil long logs or investigation history into summaries that retain constraints, conclusions, evidence and unresolved issues. Runtime compaction is another form of compression. Compression is lossy: keep references to original material so that critical details can be recovered.

### Pattern 6 — Hierarchical context

Organise information by scope and lifetime: organisation policy, project architecture, feature requirements and task-local observations. Load the levels required by the current task rather than combining everything into one document.

### Pattern 7 — Context handoff

Transfer the current objective, decisions, dependencies, verification criteria and unresolved questions when changing agents or sessions. A handoff should enable continuation without assuming the recipient inherits all prior conversation history. Treat claims as evidence-backed or unverified, not automatically true.

Anthropic discusses retrieval, compaction, structured note-taking and subagent-based approaches in [Effective context engineering](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents).

## 3. Progressive disclosure in practice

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

**Exercise B — Freshness.** Write a short evidence-backed note about a function's ownership. Move the function in a separate commit, then start a new session using the note. Require the agent to validate the relevant symbol against current code. Observe whether the outdated assumption is detected before implementation.

**Exercise C — Measurement.** Record initial context footprint and cumulative token usage where available. Compare the two loading strategies over several repeated tasks using the same model and settings. Record task correctness, cost and rework before drawing conclusions.

## 8. Check your understanding

1. Why is context scoping different from progressive disclosure?

2. When is a repeated source read justified?

3. Does a cached prompt occupy context space?

4. Why should intended requirements not be automatically rewritten to match existing code?

5. Which metric would expose a context-saving strategy that causes more failed attempts?

**Answer guide:** (1) Scoping determines relevance; disclosure determines loading time. (2) When validating assumptions or obtaining missing evidence. (3) Yes. (4) The implementation could be wrong. (5) Task success rate and total cost or tokens per successful task, alongside failure severity.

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
