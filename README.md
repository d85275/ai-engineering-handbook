# AI Engineering for Software Engineers

A practical handbook for software engineers who use AI agents, and who build AI features into their own products.

**Read it online: [d85275.github.io/ai-engineering-handbook](https://d85275.github.io/ai-engineering-handbook/)**

## Module 1 — Harness engineering

- [Lesson 1: Agent architecture and harness fundamentals](docs/harness-engineering/01-agent-architecture.md)
- [Lesson 2: Context engineering](docs/harness-engineering/02-context-engineering.md)
- [Lesson 3: Capability engineering](docs/harness-engineering/03-capability-engineering.md)
- [Lesson 4: Control and safety](docs/harness-engineering/04-control-and-safety.md)
- [Lesson 5: Workflow engineering](docs/harness-engineering/05-workflow-engineering.md)
- [Lesson 6: Team setup](docs/harness-engineering/06-team-setup.md), with a complete [example project](examples/README.md) and a [prompt for a guided setup](examples/guided-setup.md)
- [Lesson 7: Harness optimisation](docs/harness-engineering/07-harness-optimisation.md)

## Module 2 — Building AI features

The module builds a help desk for a made-up online shop, step by step, in an [example project](examples/helpdesk/README.md).

- [Lesson 1: Calling a model](docs/building-ai-features/01-calling-a-model.md)
- [Lesson 2: Output that code can use](docs/building-ai-features/02-output-that-code-can-use.md)
- [Lesson 3: Answers from your own data](docs/building-ai-features/03-answers-from-your-own-data.md)
- [Lesson 4: Testing a feature that varies](docs/building-ai-features/04-testing-a-feature-that-varies.md)
- [Lesson 5: Showing that a change helped](docs/building-ai-features/05-showing-that-a-change-helped.md)
- [Lesson 6: Reading the replies, and LLM-as-a-judge](docs/building-ai-features/06-reading-the-replies-and-llm-as-a-judge.md)
- [Lesson 7: Facts up front, tools for the rest](docs/building-ai-features/07-facts-up-front-tools-for-the-rest.md)
- [Lesson 8: Limits that hold](docs/building-ai-features/08-limits-that-hold.md)
- [Lesson 9: Keeping it good](docs/building-ai-features/09-keeping-it-good.md)

Each lesson includes practical examples, exercises, trade-offs and primary sources. Examples are illustrative rather than measured performance claims.

## Contributing and agent handover

Start with [AGENTS.md](AGENTS.md), then read the [editorial runbook](editorial/RUNBOOK.md) and [curriculum map](editorial/CURRICULUM.md). These define the authoring process, cross-lesson concept ownership, versioning and review requirements. Claude Code also has a [CLAUDE.md](CLAUDE.md) entry point. Agents that do not load repository instructions automatically must read these files explicitly.

## Local preview

```sh
python3 -m pip install -r requirements.txt
mkdocs serve
```

The website requires GitHub Pages to be enabled with GitHub Actions as its source.
