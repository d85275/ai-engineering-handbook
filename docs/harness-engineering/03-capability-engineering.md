# Lesson 3 — Capability engineering

**Module 1 · Harness engineering · Version 1.0.3 · Last revised 14 December 2026**

About 15 minutes. Read [Lesson 2](02-context-engineering.md) first.

The agent now has the discount rule, the right file and an accurate note about both. It may still have no way to read the bug report in your issue tracker, and it does not know the steps your team follows when a price changes.

**So what abilities does the agent need, and what is the simplest way to give it each one?** By the end of this lesson you will be able to choose between an existing command, a skill, an MCP server and a subagent, and explain why.

## 1. What can the agent already do?

The agent can already do more than people expect. Claude Code comes with tools to read and edit files, search, run shell commands and use the web ([How Claude Code works](https://code.claude.com/docs/en/how-claude-code-works)). The shell matters most here: **if you can do a job with a command-line tool, the agent can usually do it too.**

Suppose the checkout bug is recorded as a GitHub issue, and GitHub's `gh` command is installed and signed in. Then nothing needs to be added. You can say "read issue 42 and fix it". For a command the agent has not seen before, Claude Code's documentation suggests pointing it at the tool's `--help` text ([Best practices](https://code.claude.com/docs/en/best-practices)).

Microsoft's Freehand is built around this idea. It gives the model a single tool, `bash`, and reaches everything else through it ([usage guide](https://github.com/microsoft/FreeHand/blob/67a968330f376e5b3791e2778caf27cd908c5781/docs/usage.md)).

So before adding anything, ask whether a command already does the job. But being able to run any command does not tell the agent which steps *your team* expects, or in what order.

## 2. How do you teach the agent your way of working?

Without help, you explain the same steps again and again. A **skill** lets you write them down once. It is a folder with a `SKILL.md` file that says what the skill is for and what to do:

```markdown
---
name: change-pricing
description: Steps for changing how prices, discounts or delivery
  are calculated. Use when a task changes a total the customer pays.
---
1. Read docs/pricing-rules.md. If the task disagrees with it, stop and ask.
2. Write a failing test with exact amounts before changing the code.
3. Make the change, then run the checkout and refund tests.
4. In your summary, show each total that changed, before and after.
```

This example is made up, but the format is real. In Claude Code the file goes in `.claude/skills/change-pricing/` ([Skills](https://code.claude.com/docs/en/skills)).

As Lesson 2 explained, the model normally sees only the name and description until the skill is needed. That makes the **description** the most important line. It should say what the skill does *and when to use it*. "Pricing helper" would be easy to miss.

A skill can start in two ways. The agent can choose it because the task matches the description, or you can type its name, here `/change-pricing`. Claude Code's older "custom commands" are now part of skills and work the same way.

For a skill with consequences, such as deleting old customer data, you may not want the agent to choose the moment. Adding the line `disable-model-invocation: true` below the description means that only you can start it.

When is a skill the wrong choice?

- **The rule applies to every task.** Put it in `CLAUDE.md`.
- **The agent can work it out from the code.** Leave it out.

A skill adds knowledge, not access. If your bug reports are in a system that the agent cannot reach, the best instructions will not help.

## 3. How do you connect the agent to another system?

Check for a command-line tool first, as in section 1. When there is none, use **MCP**, the shared protocol that Lesson 1 introduced. An *MCP server* is a program that gives the agent access to another system, usually by offering tools. Claude Code's documentation suggests connecting one when you find yourself copying data into the chat from somewhere else ([MCP](https://code.claude.com/docs/en/mcp)).

Suppose instead that the checkout bug is recorded in a tracker with no command-line tool. An MCP server for that tracker could offer a tool that fetches a bug report. The agent asks for the tool, and the runtime sends the request to the server.

You will often use a server that someone else wrote. If you write your own, remember that its user is a model, which does not share your background knowledge of the system:

| | Hard for a model to use | Easier |
|---|---|---|
| **Name** | `get_data` | `get_bug_report` |
| **Input** | `id` | `bug_id`, described as "for example SHOP-42" |
| **Result** | Every field in the database | Title, steps to reproduce, expected and actual result |
| **Error** | `Error 400` | "No bug called 42. IDs look like SHOP-42." |

The examples are ours. They follow Anthropic's advice to describe a tool as you would to a new colleague, to name inputs clearly and to make errors say what to do next ([Writing tools for agents](https://www.anthropic.com/engineering/writing-tools-for-agents)).

**More tools are not always better.** The same article warns that too many tools, or tools that overlap, can distract an agent. A useful test comes from another Anthropic article: if a person cannot say for certain which tool fits, do not expect the agent to do better ([Effective context engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)).

Connect only servers you trust. Content that a server brings in can contain instructions meant to mislead the agent ([MCP](https://code.claude.com/docs/en/mcp)). [Lesson 4](04-control-and-safety.md) covers this risk.

The agent can now read the report, follow your steps and fix the bug. Then it checks its own work, in the same conversation that contains all the reasons it thought the fix was right.

## 4. When should another agent do the work?

When the job needs someone who has not seen the earlier reasoning, or needs different tools or a different model. Lesson 1 introduced subagents, and Lesson 2 used them to keep a large search out of the main context. You can also define your own, with a fixed role.

This is part of the reviewer from [dev-harness](https://github.com/d85275/claude-harness/blob/9facd849d8d4dac7d2635964e3e199528f443187/agents/reviewer.md), the author's plugin. The description and instructions are shortened, and two other settings are not shown:

```markdown
---
name: reviewer
description: Independent, read-only review of a finished diff.
model: sonnet
tools: Read, Grep, Glob, Bash
---
You are an independent reviewer. You did not write this change.
You are read-only: never edit, stage, commit [...]
Do not trust the implementer's report. Every "passed" claim must
be backed by evidence you can inspect, or by a rerun.
```

Each part answers one question:

| Part | Question | In this example |
|---|---|---|
| Description | When should it be used? | When a change is finished |
| Instructions | What is its job? | Check the evidence, not the claims |
| Tools | What does it need? | Reading, searching and running tests. It is not given the Edit and Write tools |
| Model | How capable must it be? | Sonnet here. For high-risk changes, dev-harness has a separate reviewer that uses Opus, a more capable model |

For the checkout fix, such a reviewer would see the change and the test result, but not the conversation that led to them.

A subagent is not free. Unless it is a fork (Lesson 2), it starts without your conversation and may need time to gather what it needs. Claude Code's documentation recommends staying in the main conversation for quick, targeted changes and for work that needs many questions and answers ([Subagents](https://code.claude.com/docs/en/sub-agents)).

You now have four forms to choose from: an existing command, a skill, an MCP server and a subagent. They overlap. A review checklist, for example, could be a skill or a subagent.

## 5. Skill, MCP server or subagent: which should you choose?

Our advice is to start from the need. If two rows would both do the job, choose the one nearer the top of the table:

| What you need | Use |
|---|---|
| The agent should always know this | `CLAUDE.md` (Lesson 2) |
| A command already does it | That command. Mention it in `CLAUDE.md` if the agent does not find it |
| The same steps, explained again and again | A skill |
| Access to a system that has no command-line tool | An MCP server |
| A check by someone who did not do the work, or a large side task | A subagent |

So a review checklist that you want applied in the current conversation is a skill. If the point is that someone *else* checks the work, it is a subagent.

The forms also work together. If the checkout bug is in the tracker with no command-line tool, the main agent starts by reading the report:

```mermaid
flowchart LR
 B["Bug report"] -->|read through MCP| A["Main agent"]
 K["change-pricing skill"] -->|gives the steps| A
 A -->|change and test result| R["Reviewer subagent"]
 R -->|findings| A
```

When a second project needs the same setup, and you do not want to correct two copies, package it as a **plugin**: one unit that can hold skills, subagents, MCP servers and hooks ([Plugins](https://code.claude.com/docs/en/plugins/overview)). dev-harness is one. For a single project, you do not need a plugin.

These ideas are not limited to Claude Code. OpenAI's documentation for Codex describes skills, MCP, subagents and plugins too, although details such as file locations differ ([Codex customization](https://learn.chatgpt.com/docs/customization/overview)).

Whatever you choose, add it when a real need appears, not in advance. Even unused, most of them take up some space. By default, Claude Code loads the names and descriptions of skills and subagents, and the tool names and instructions of MCP servers ([Extend Claude Code](https://code.claude.com/docs/en/features-overview), [Subagents](https://code.claude.com/docs/en/sub-agents)).

## Try it on your next task

Look back through your last few sessions with a coding agent.

1. What did you explain, or paste in, more than twice?
2. Use the table in section 5 to pick a form for it. Is there a simpler row that would also work?

If the answer is a skill, write it in ten lines or fewer. Then start a new session, describe a matching task without naming the skill, and see whether the agent uses the skill. If it does not, improve the description first.

## What would you do?

**Your team has a command-line tool for looking up orders. A colleague offers to build an MCP server for it so that the agent can use it. What do you suggest?**

*Suggested answer:* try the existing tool first. Show the agent its `--help` text and give it a real task. Build a server only if the agent cannot use the tool, for example because the agent runs on a machine where the tool cannot be installed.

**You have a release checklist that ends with publishing to customers. Should it be a skill, an MCP server or a subagent, and who should be able to start it?**

*Suggested answer:* a skill, because it is a set of steps used now and then. Set it so that only you can start it. Otherwise the agent could decide by itself that the time is right.

## Key takeaways

- Check what the agent can already do. An existing command is often enough.
- A skill teaches steps, MCP gives access, and a subagent gives a separate worker.
- Write descriptions with care. The model uses them to decide what to use and when.
- Fewer, clearer tools are better than many that overlap.
- Use a plugin to share a setup, not to create one.

## Next

Look again at the reviewer in section 4. It is described as read-only, and it has no Edit or Write tool. But it does have `Bash`, so it can run tests, and a shell command can also change or delete a file. Its instructions tell it not to. Nothing in the definition stops it.

**So what must the agent be prevented from doing, and what actually enforces that?** That is [Lesson 4, Control and safety](04-control-and-safety.md).

## Sources

- Claude Code: [How it works](https://code.claude.com/docs/en/how-claude-code-works) · [Best practices](https://code.claude.com/docs/en/best-practices) · [Extending](https://code.claude.com/docs/en/features-overview) · [Skills](https://code.claude.com/docs/en/skills) · [MCP](https://code.claude.com/docs/en/mcp) · [Subagents](https://code.claude.com/docs/en/sub-agents) · [Plugins](https://code.claude.com/docs/en/plugins/overview)
- OpenAI, [Codex customization](https://learn.chatgpt.com/docs/customization/overview)
- Anthropic, [Writing tools for agents](https://www.anthropic.com/engineering/writing-tools-for-agents) and [Effective context engineering for AI agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) (September 2025)
- Microsoft, [Freehand](https://github.com/microsoft/FreeHand/tree/67a968330f376e5b3791e2778caf27cd908c5781), read at commit `67a9683`
- [dev-harness](https://github.com/d85275/claude-harness/tree/9facd849d8d4dac7d2635964e3e199528f443187), read at commit `9facd84`
