# Curriculum and concept ownership

This is the editorial map for the handbook, not an industry taxonomy. Planned lessons are not yet published. A concept's owner teaches it in depth; other lessons may name it, use it as a prerequisite or link to it, but should not repeat its detailed explanation, diagram or exercise without a distinct learning objective.

## Audience and outcome

Software engineers using coding agents in ordinary development. Build transferable engineering judgement: architecture, design trade-offs, reliable delivery, evaluation and technical leadership. No AI-product development experience assumed.

## Module 1 — Harness engineering

| Lesson | Status and source | Primary learning outcome | Owns |
|---|---|---|---|
| 1 — Agent architecture and harness fundamentals | Published: [source](../docs/harness-engineering/01-agent-architecture.md) | Explain how a model, harness, runtime, session and tools cooperate; identify where teams can customise the environment. | Harness definition; architecture and architectural concerns; model vs runtime; agentic loop; session and delegation fundamentals; first-party vs third-party; foundational distinction between workflow states and runtime events. |
| 2 — Context engineering | Published: [source](../docs/harness-engineering/02-context-engineering.md) | Design, maintain and evaluate the information available to a coding agent. | Prompt vs context vs harness engineering comparison; assembled context vs context window; context evolution; context-management categories, project strategies, patterns and implementations; retrieval and progressive disclosure; context isolation as an information-management technique; handoff; freshness/invalidation; context-specific efficiency experiments. |
| 3 — Capability engineering | Planned | Choose and design reusable agent capabilities. | Tools and schemas; MCP; skills; commands; plugins/extensions; subagents as specialised capabilities; capability selection, composition and trade-offs. |
| 4 — Control and safety | Planned | Design controls that enforce execution boundaries and critical invariants. | Detailed permissions and hook semantics; sandboxing; trust boundaries; policy enforcement; security limitations and defence in depth. |
| 5 — Workflow engineering | Planned | Design dependable task progression and feedback. | Workflow orchestration and state; task decomposition and dependencies; handoffs as workflow transitions; acceptance criteria; review and verification gates; recovery, retries and escalation. |
| 6 — Harness optimisation | Planned | Evaluate and improve the overall agent environment using evidence. | Evaluation-driven development; deterministic checks and model judges; evaluation datasets; baselines, ablations, cost, latency, reliability and observability. |

Lesson 1 already contains introductory hook, permission, workflow and recovery examples. Keep them as foundations of architecture, not full implementation guides. When developing Lessons 3–6, inspect those existing sections first; move or shorten material if a later lesson would otherwise reteach it. Lesson 2 may refer to the Lesson 1 agentic loop without rebuilding its architecture diagram. Lesson 2 owns context-specific evaluation; Lesson 6 should generalise evaluation to whole-agent outcomes rather than duplicate those examples.

## Recurring fictional example

A checkout discount must apply to merchandise subtotal before delivery. With a £100 subtotal, 10% discount and £5 delivery, the expected total is £95. The buggy CheckoutService discounts £105 by £10.50 and returns £94.50. A later, separate refactor moves discount calculation to PricingService without changing the business rule. Introduce that refactor only when teaching freshness or when another lesson specifically needs it.

Use the example when it clarifies a concept. A new example is appropriate if checkout is a poor fit; explain the distinct purpose. Reusing the problem is intentional continuity, not permission to duplicate the explanation. All examples are fictional unless explicitly sourced.

## Updating the curriculum

Before adding or moving a concept, identify its owner and prerequisites. Inspect both published lessons and this map. Resolve overlap before drafting; if ownership changes, update the map and affected lessons together. Use links instead of repeated tutorials. Maintain the distinction between introductory prerequisites, purposeful reinforcement and redundant teaching.
