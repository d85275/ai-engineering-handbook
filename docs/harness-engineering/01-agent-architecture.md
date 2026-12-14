# Lesson 1 — Agent architecture and harness fundamentals

**Module 1 · Harness engineering · Version 2.0.5 · Last revised 14 December 2026**

About 15 minutes. No earlier lesson needed.

You ask a coding agent to fix a bug. A few minutes later it has read the code, changed a file and run the tests. Yet the language model inside it can only produce output from the input it is given. It cannot open a file.

**So what turns a language model into an agent that can do work?** By the end of this lesson you will be able to follow one request through the system and say which part is responsible for each step.

## 1. What can a model do on its own?

We will use one fictional bug throughout the module. A shop offers 10% off merchandise, but not off delivery. For £100 of goods and £5 delivery, the customer should pay **£95**. The code in `CheckoutService` applies the discount to the full £105, so the customer pays **£94.50**.

Describe this bug to a model with no tools and it can explain the likely mistake, or even suggest a fix. But it has not seen your code, so it is guessing. It also cannot change the file or check that the fix works.

What a model *can* do is ask. If it is told that a "read file" tool exists, it can reply with a structured request: *use this tool, with this file name*. The model does not run the tool itself. Other software does, and sends back the result ([Claude tool use](https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview)).

A request is still only output. Until some other software acts on it, nothing happens.

## 2. What surrounds the model?

That other software is the **harness**. Claude Code is one: its documentation describes it as the layer around the model that provides the tools and manages the context the model sees ([How Claude Code works](https://code.claude.com/docs/en/how-claude-code-works)). In this handbook, **context** has a precise meaning: everything the model is given for one request, such as instructions, the conversation, files and tool results.

```mermaid
flowchart LR
 U["You"] -->|task| R
 subgraph H["Harness"]
  S["Settings and extensions"] --> R["Runtime"]
  R -->|run| T["Tools"]
  T -->|result| R
 end
 R -->|context| M["Model"]
 M -->|reply or tool request| R
 T -->|act on| P["Your project"]
```

The model never touches your project directly. Every action on your project passes through the runtime. The boxes show responsibilities; some tools may run as separate programs or services.

| Part | What it does | In the checkout task |
|---|---|---|
| Model | Decides what to do next | Asks to read `CheckoutService` |
| Tool | Performs one kind of action | Reads the file |
| Runtime | The running program: calls the model, runs tools, returns results | Passes the request to the tool and the file to the model |
| Harness | The runtime with its tools, settings and extensions | Claude Code, as set up for this project |
| Agent | The model and harness working together | What you experience as "the coding agent" |

People often use "harness" and "runtime" loosely. Here, the runtime is the part that runs, and the harness is the whole environment. **Harness engineering** is designing and improving that environment.

The diagram shows who talks to whom. It does not show how one question to the model becomes a finished fix.

## 3. How do the parts complete a task?

They repeat a cycle. The runtime sends the model what it needs to know. The model replies with a tool request or a final answer. If it is a tool request, the runtime handles it, adds the result to the conversation and sends that to the model again. This is the **agentic loop**.

| Pass | Model replies | Runtime does | Tool returns |
|---|---|---|---|
| 1 | "Read `CheckoutService`" | Checks the request, runs the tool | The source code |
| 2 | "Discount is applied to £105. Edit the calculation" | Asks for your approval, then runs the tool | File changed |
| 3 | "Run the checkout test" | Checks the request, runs the tool | Pass: total is £95 |
| 4 | "Fixed. The discount now applies to goods only" | Sees no tool request, so it stops | — |

This run is illustrative, and the path varies. Approval varies too. Here, you approve the edit yourself. But new terminal sessions of Claude Code now start in a mode that normally allows edits inside your project without asking ([Permission modes](https://code.claude.com/docs/en/permission-modes)).

Nobody scripted those four passes. The model chose each step after seeing the last result. If the test had failed, the failure would have been the input to another pass.

The loop ends when the model stops asking for tools, or earlier, if there is an error, a limit is reached or you stop it ([How the agent loop works](https://code.claude.com/docs/en/agent-sdk/agent-loop)). **Stopping is not proof of success.** If the model had skipped the test in pass 3, the loop would still have ended with a confident answer. The evidence here is the £95 result, not the message.

### Hooks: your code, run by the loop

Claude Code's runtime announces certain moments as it works, such as "a tool is about to run" or "a session has started". A **hook** is something you register to run at one of those moments, often a small script. For example, a hook could write every command the agent runs to a log file.

The runtime triggers the hook, so the model does not have to remember it ([Claude Code hooks](https://code.claude.com/docs/en/hooks)). [Lesson 4](04-control-and-safety.md) shows how to write hooks and use them to stop unsafe actions.

### One task, many requests

This small fix took four separate requests to the model. By default, Claude's API does not remember earlier requests, so each one must include whatever the model still needs from the conversation ([Messages API](https://platform.claude.com/docs/en/build-with-claude/working-with-messages)). So some part of the harness has to keep the conversation.

## 4. What connects many requests into one task?

A **session** does. Here the word does not mean a login. It is one continuing conversation with the agent: your messages, the model's replies and the tool results. A **model request** is a single call to the model during that conversation. The checkout fix was one session and four model requests.

Claude Code saves each session on your machine, so you can resume it later (by default, [for 30 days](https://code.claude.com/docs/en/sessions)). A *new* session starts without the earlier conversation ([How Claude Code works](https://code.claude.com/docs/en/how-claude-code-works)). Explain the discount rule today, start a new session tomorrow, and the agent will not know it unless it was saved somewhere, such as in a project file.

A session can also hand part of its work to a **subagent**: a helper that runs its own loop with its own context and returns a summary ([Subagents](https://code.claude.com/docs/en/sub-agents)). For example, a subagent could search a large codebase for every use of the discount.

The loop, the tools and the session all come with a product like Claude Code. You do not have to build them. What is left for you is to adapt the harness to your project.

## 5. Which parts of the harness can you change?

You can work at three levels:

- **Configure** an existing harness through its settings and instructions.
- **Extend** it with new abilities or checks.
- **Build** your own runtime from scratch, which makes you responsible for the loop, sessions and tool handling. Toolkits such as the [Claude Agent SDK](https://code.claude.com/docs/en/agent-sdk/overview) sit in between: they supply those parts for an agent you design.

Our advice is to start with the first two, and build only when they cannot do the job. Here is what Claude Code lets you change. Each addition mainly changes what the agent knows, what it can do, or what it is allowed to do. You need only the plain meaning for now; a later lesson covers each one.

| You can add | What it is | Mainly changes what the agent | Taught in |
|---|---|---|---|
| Project instructions | A file of guidance the model sees in every session, such as `CLAUDE.md` | Knows | [Lesson 2](02-context-engineering.md) |
| Skills | Reusable know-how that the agent loads when a task needs it | Can do | [Lesson 3](03-capability-engineering.md) |
| MCP servers | Connections to outside systems, such as an issue tracker, through a shared protocol, the [Model Context Protocol](https://modelcontextprotocol.io/specification) | Can do | [Lesson 3](03-capability-engineering.md) |
| Custom subagents | Helpers with their own role, model and tools | Can do | [Lesson 3](03-capability-engineering.md) |
| Permissions | [Rules](https://code.claude.com/docs/en/permissions) that allow a tool request, refuse it or ask you first | Is allowed to do | [Lesson 4](04-control-and-safety.md) |
| Hooks | Your own code, run at set moments (section 3) | Is allowed to do | [Lesson 4](04-control-and-safety.md) |
| Sandbox | [Operating system limits](https://code.claude.com/docs/en/sandboxing) on which files a shell command can change and which sites it can connect to; off by default | Is allowed to do | [Lesson 4](04-control-and-safety.md) |

A **plugin**, also covered in [Lesson 3](03-capability-engineering.md), bundles several of these into one package ([Extend Claude Code](https://code.claude.com/docs/en/features-overview)). [dev-harness](https://github.com/d85275/claude-harness/tree/9facd849d8d4dac7d2635964e3e199528f443187), the author's plugin, is a real example. It adds subagents that implement and review work, commands you type to start them, and hooks that check risky actions. It contains no agentic loop of its own: Claude Code still runs the agents.

With this many things to add, it is tempting to add them all.

## 6. How much harness do you need?

Two real projects answer this in opposite ways. They also show two common labels, which this handbook uses as follows. A **first-party** harness comes from the model's own provider, such as Claude Code running Claude. A **third-party** harness comes from someone else, such as Microsoft's Freehand running Claude. dev-harness is a third-party *extension* to a first-party harness. The labels say who made something, not how good it is.

| | dev-harness | Freehand (Microsoft) |
|---|---|---|
| Approach | Extends Claude Code | Replaces Claude Code with a separate, very small harness |
| Gives the model | Set roles, a ticket process and checks on risky actions | About 200 words describing its environment, and one `bash` tool |
| Its main idea | Clear scope and independent review catch mistakes | A strong model decides better than preset rules |
| Its limit | More steps, and checks that can miss a risky command hidden in a script | No sandbox or approval prompt |

Freehand's authors report that it scored higher than the first-party harnesses with the strongest models. They tested three weaker models on only one *benchmark* (a fixed set of test tasks), and there Freehand scored lower ([paper](https://arxiv.org/abs/2612.02442), [repository](https://github.com/microsoft/FreeHand/tree/67a968330f376e5b3791e2778caf27cd908c5781)). [Lesson 7](07-harness-optimisation.md) looks at how to judge such claims.

Anthropic's advice for building with language models is to find the simplest solution and add complexity only when needed ([Building effective agents](https://www.anthropic.com/research/building-effective-agents)). In practice: start with the defaults, watch where the agent fails, and find the part responsible before you add anything.

| What you see | Likely place to look |
|---|---|
| It discounts delivery because nobody told it the rule | The information the model received |
| It cannot check the price because it has no way to run the tests | The tools available |
| It pushed a change that you wanted to approve first | The runtime's permissions |
| It had the rule, code and test result, and still drew the wrong conclusion | The model |

Being able to tell which part is responsible is the point of this lesson.

## Try it on your next task

Next time you give your coding agent a small task, look back through the session and answer two questions:

1. Pick one step. What did the model ask for, what ran it, and what came back?
2. What shows that the task is done: a result you can check, or only the agent's word?

## What would you do?

**A teammate wants to build a harness from scratch so that the agent follows your review checklist. What do you suggest?**

*Suggested answer:* extend the one you have. Project instructions, a skill or a reviewing subagent can carry the checklist. Building one from scratch would also make your team responsible for the loop, sessions and tool handling, and none of those is the problem.

## Key takeaways

- A model decides and asks. The runtime acts on its behalf. Together, the model and harness form the agent.
- The agentic loop repeats until the model stops asking for tools. Ending is not the same as succeeding.
- A session is one continuing conversation, and usually contains many model requests.
- You can usually configure or extend a harness instead of building one. Add only what a real failure shows you need.

## Next

In every pass of the loop, the model could work only from what the runtime sent it. It found the checkout bug because the right file was in front of it. With the wrong file, or forty extra ones, the same model could have failed.

**So what should the model be given, and when?** That is [Lesson 2, Context engineering](02-context-engineering.md).

## Sources

- Claude Code: [How it works](https://code.claude.com/docs/en/how-claude-code-works) · [Agent loop](https://code.claude.com/docs/en/agent-sdk/agent-loop) · [Agent SDK](https://code.claude.com/docs/en/agent-sdk/overview) · [Sessions](https://code.claude.com/docs/en/sessions) · [Extending](https://code.claude.com/docs/en/features-overview) · [Subagents](https://code.claude.com/docs/en/sub-agents) · [Hooks](https://code.claude.com/docs/en/hooks) · [Permissions](https://code.claude.com/docs/en/permissions) · [Permission modes](https://code.claude.com/docs/en/permission-modes) · [Sandboxing](https://code.claude.com/docs/en/sandboxing)
- Claude API: [Tool use](https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview) · [Working with messages](https://platform.claude.com/docs/en/build-with-claude/working-with-messages)
- [Model Context Protocol specification](https://modelcontextprotocol.io/specification) (version 2026-07-28 when read)
- Anthropic, [Building effective agents](https://www.anthropic.com/research/building-effective-agents) (December 2024)
- Microsoft, [Freehand](https://github.com/microsoft/FreeHand/tree/67a968330f376e5b3791e2778caf27cd908c5781), read at commit `67a9683`, and its [paper](https://arxiv.org/abs/2612.02442) (December 2026)
- [dev-harness](https://github.com/d85275/claude-harness/tree/9facd849d8d4dac7d2635964e3e199528f443187), read at commit `9facd84`
