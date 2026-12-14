# AI Engineering for Software Engineers

A practical handbook for engineers who use AI agents in everyday software development.

## Module 1 — Harness engineering

- [Lesson 1: Agent architecture and harness fundamentals](docs/harness-engineering/01-agent-architecture.md)
- [Lesson 2: Context engineering](docs/harness-engineering/02-context-engineering.md)
- [Lesson 3: Capability engineering](docs/harness-engineering/03-capability-engineering.md)
- [Lesson 4: Control and safety](docs/harness-engineering/04-control-and-safety.md)
- [Lesson 5: Workflow engineering](docs/harness-engineering/05-workflow-engineering.md)

Upcoming: team setup and harness optimisation.

Each lesson includes practical examples, exercises, trade-offs and primary sources. Examples are illustrative rather than measured performance claims.

## Contributing and agent handover

Start with [AGENTS.md](AGENTS.md), then read the [editorial runbook](editorial/RUNBOOK.md) and [curriculum map](editorial/CURRICULUM.md). These define the authoring process, cross-lesson concept ownership, versioning and review requirements. Claude Code also has a [CLAUDE.md](CLAUDE.md) entry point. Agents that do not load repository instructions automatically must read these files explicitly.

## Local preview

```sh
python -m pip install -r requirements.txt
mkdocs serve
```

The website requires GitHub Pages to be enabled with GitHub Actions as its source.
