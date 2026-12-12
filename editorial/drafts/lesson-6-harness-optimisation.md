# Lesson 6 draft material — Harness optimisation

Raw text moved out of Lesson 2 (version 1.0.0, commit `df4478b`) on 12 December 2026. Not published and not yet reviewed. Reuse it under the Lesson 6 contract in [CURRICULUM.md](../CURRICULUM.md), check its sources again, then delete this file. Headings and cross-references are unchanged.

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

