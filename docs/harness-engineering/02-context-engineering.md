# Lesson 2 — Context engineering

**Module 1 · Harness engineering · Version 2.2.0 · Last revised 14 December 2026**

About 20 minutes. Read [Lesson 1](01-agent-architecture.md) first.

In Lesson 1, the agent fixed the checkout bug because the right file was in front of it. The same model with the wrong file, or with forty extra ones, could have failed.

**So what information should the agent have, and when?** By the end of this lesson you will be able to decide what a task's context should contain, keep it current, and check whether a change to it helped.

## 1. What fills the context?

More than your message. **Context** is everything the model is given for one request. In Claude Code, you can think of it in three parts ([Explore the context window](https://code.claude.com/docs/en/context-window)):

| Part of the context | Example from the checkout bug |
|---|---|
| **What your setup loads**, before you type | Claude Code's own instructions, your `CLAUDE.md`, the names of available tools |
| **What you type** | "Fix the discount on the checkout total" |
| **What the agent adds** as it works | The code in `CheckoutService`, the test output, the agent's own replies |

During a task, you write only the second part. The other two fill up without you typing anything, so they are easy to forget. To see what is in your own context, run `/context` in Claude Code.

Models measure text in **tokens**, which are small pieces of text, often part of a word. The **context window** is the most tokens a model can work with at once, including its own reply ([Context windows](https://platform.claude.com/docs/en/build-with-claude/context-windows)).

You will rarely run out of space. Most current models have a window of one million tokens, and Claude Code shortens long conversations by itself ([Best practices](https://code.claude.com/docs/en/best-practices#what-you-can-stop-doing)). But a large window does not make every token useful. Anthropic reports that as the number of tokens grows, a model's ability to recall information from them accurately falls, although some models degrade more gently than others. Its advice is to find the smallest set of useful tokens that makes the result you want likely ([Effective context engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)).

That is the aim of **context engineering**: choosing and maintaining the information the model gets. It sits between two related skills:

| Skill | Question | For the checkout bug |
|---|---|---|
| Prompt engineering | How do I word the request? | Describe the wrong total clearly |
| Context engineering | What information does the model have? | Make the discount rule and the right file available |
| Harness engineering | How does the whole environment work? | Also provide a way to run the tests, and limits on what can be changed |

So the goal is a small, useful set. An article by [LangChain](https://www.langchain.com/blog/context-engineering-for-agents) groups the common ways to get there into four:

| Way | What it means | For the checkout bug | Covered in |
|---|---|---|---|
| **Select** | Bring in only what the task needs | Open the pricing rules, not the sign-in rules | Section 2 |
| **Write** | Save information outside the context | Note the cause of the bug in a file | Section 3 |
| **Compress** | Keep a shorter version | Summarize a long investigation | Section 3 |
| **Isolate** | Give a side task its own context | Let a subagent search for other uses of the discount | Section 3 |

Selecting comes first, and it has a catch: nobody knows in advance exactly which files a task will need.

## 2. What should go into the context?

There are two easy answers, and both have a cost. Load every document, and the useful part may be buried. Load nothing, and the agent has to search for everything, and may miss a rule that the code does not show.

Our recommendation is to separate what the agent must always know from what it can look up:

| Load every time | Look up when needed |
|---|---|
| Rules that apply to every task | Details about one part of the system |
| How to build and test | Background and past decisions |
| A short map to knowledge that the code does not show | The code itself |

Giving the agent a short overview first, and detail only when the task calls for it, is called **progressive disclosure**. In practice it can be a short `CLAUDE.md`:

```markdown
# Project guide
- Run the tests before you say a change is finished.
- Do not change public APIs without asking.

## Where to look
- Discount and delivery rules: docs/pricing-rules.md
- Sign-in rules: docs/sign-in-rules.md
- Why we chose this design: docs/decisions/
```

The map leaves out the code layout on purpose. Claude Code's Best practices page advises against describing it there, because the agent can read the code itself ([Best practices](https://code.claude.com/docs/en/best-practices)). Some of its other pages still suggest including it. We follow the newer advice. But the agent cannot read a business rule that nobody wrote down.

For the checkout bug, the agent can follow one line and ignore the others. If the code then points to another part of the system, it returns to the map:

```mermaid
flowchart LR
 T["Task: discount bug"] --> M["Map in CLAUDE.md"]
 M -->|read| D["pricing-rules.md"]
 M -.->|not needed| A["sign-in-rules.md"]
 D -->|compare with| C["Code and tests"]
 C -->|reveals another dependency| M
```

OpenAI describes a similar approach in one of its own projects. The team keeps `AGENTS.md`, the instruction file its agents read, to roughly 100 lines and treats it as a table of contents for a `docs/` folder ([Harness engineering](https://openai.com/index/harness-engineering/)). **Skills**, which [Lesson 3](03-capability-engineering.md) covers, work this way too: by default, Claude Code shows the model their descriptions at the start and loads the full text only when one is used ([How Claude Code works](https://code.claude.com/docs/en/how-claude-code-works)).

Three things to watch for:

- **A poor map hides information.** If the pricing rules are missing from the list, the agent may never open them. When you already know which document matters, name it in the task.
- **Some links load the file before the agent needs it.** In Claude Code, writing `@docs/pricing-rules.md` in `CLAUDE.md` loads that file at the start of every session. A plain path, as above, does not ([Memory](https://code.claude.com/docs/en/memory)).
- **Instructions are not guarantees.** Claude Code's documentation says there is no guarantee that the model follows `CLAUDE.md` strictly. [Lesson 4](04-control-and-safety.md) covers rules that must hold.

This gives the agent a good start. But every file it opens and every command it runs adds more, and a long task can leave the context full of things that mattered only an hour ago.

## 3. What happens when the context fills up?

By default, Claude Code shortens the conversation automatically when it reaches a set size, which can be well below the full context window ([Model configuration](https://code.claude.com/docs/en/model-config#context-window-and-auto-compaction)). It can also do this when you leave a long conversation unused for a while ([Settings reference](https://code.claude.com/docs/en/settings-reference#idlecompaction)). It replaces the history with a summary, which is called **compaction**. Detailed instructions from early in the conversation may be lost ([How Claude Code works](https://code.claude.com/docs/en/how-claude-code-works)), while the project's main `CLAUDE.md` is loaded again from disk ([Explore the context window](https://code.claude.com/docs/en/context-window)).

So the tool will keep working, but it decides what to keep. You can make that choice yourself with the other three ways:

| Way | When it helps | What it can cost |
|---|---|---|
| **Write** findings to a file | The work will continue in another session | Notes can be wrong or go out of date |
| **Compress** the conversation, saying what to keep | You are moving to a new stage of the same task | A summary can lose a detail you need later |
| **Isolate** a side task by giving it to a subagent | The search is large but the answer is small | It does not see your conversation, so the task description must include what it needs |

In Claude Code, `/compact focus on the discount fix` shortens the conversation and says what to keep. For an unrelated task, `/clear` starts with an empty conversation. There is one exception to "It does not see your conversation": a *fork* is a subagent that begins with a copy of your conversation. By default, Claude Code can start a fork by itself for a side task ([Subagents](https://code.claude.com/docs/en/sub-agents)).

Claude Code also saves some notes by itself. In local sessions, its **auto memory** is on by default and keeps things such as your preferences and corrections. It skips what it can work out from the code, including debugging fixes ([Memory](https://code.claude.com/docs/en/memory)). So findings like the ones below are yours to save. Name the file in the next task, or the next session may never open it.

### Who should decide what to keep?

Microsoft's Freehand takes a different view. It lets the model edit its own conversation history and remove what it no longer needs. Summarizing at a fixed limit is off by default, apart from a last resort when the conversation would no longer fit ([Freehand](https://github.com/microsoft/FreeHand/tree/67a968330f376e5b3791e2778caf27cd908c5781)). The authors tested this with one model on two sets of tasks. Letting the model decide made no measurable difference to accuracy. It cost less than automatic summaries, but the difference was clear for only one of the two sets ([paper](https://arxiv.org/abs/2612.02442)).

Whoever decides, some information may be removed. Save anything you will need later in a file.

### What should you pass on to the next session or agent?

Writing and isolating both depend on a good **handoff**: the information that the next session or agent needs in order to continue. For the checkout bug it could be this short:

```markdown
Goal: the discount applies to goods only. Expected total £95.
Found: CheckoutService discounts goods plus delivery.
Evidence: the checkout test returns £94.50.
Not checked: whether refunds use the same calculation.
Next: fix the calculation, then run the checkout test.
```

The "Evidence" and "Not checked" lines matter most. Without them, the next agent cannot tell a fact from a guess. A note like this may also be read long after the code it describes has changed.

## 4. How do you keep saved notes true?

Suppose a note says: "`CheckoutService` calculates the discount." That was correct. Then someone moves the calculation to `PricingService`. The customer still pays £95 and every test passes, but the note is now wrong. The next agent to trust it will look in the wrong place.

The difference to remember is between **evidence** and a **claim about the evidence**. The code shows what the system does now. A note is only someone's reading of it on the day it was written.

Three habits keep notes useful:

1. **Say where it came from.** Record the file, and the version of the code you looked at.
2. **Update it with the change.** When you move the calculation, correct the documents that mention it in the same piece of work. Do not rewrite the other documents.
3. **Check before relying on it.** Before acting on an important note, open the file it names.

dev-harness, the author's plugin, builds part of the first habit into planning. Before a plan is written, the agent must record what the code does today, with file and line. Anything it cannot prove is marked `UNVERIFIED`, with what would prove it ([planning format](https://github.com/d85275/claude-harness/blob/9facd849d8d4dac7d2635964e3e199528f443187/docs/planning.md)). In this entry from its documentation, about a search feature, the evidence is still missing and the note says so (the "Change" line and part of the evidence are left out):

```markdown
## F2
- Where: src/search/index.py:88-102
- Today: the index stores titles as typed.
- Evidence: UNVERIFIED that the index is rebuilt on start;
  would be proved by reading src/app/startup.py
```

OpenAI's team automates part of the second habit: automated checks validate the documents, and a regular agent run looks for outdated ones and proposes fixes ([Harness engineering](https://openai.com/index/harness-engineering/)).

**One exception: do not "correct" a requirement to match the code.** A requirement says what the system *should* do. If it disagrees with the code, the code may be the bug, as it was in the checkout.

Maps, notes and updates all take effort. The last question is whether that effort is worth it.

## 5. Are your context changes helping?

First check whether the task was done correctly. Only then look at how much context it used. A smaller context that leads to a wrong fix has saved nothing.

The amount of context is easy to misjudge, because Claude Code sends the context again with every request. Suppose the agent opens the sign-in rules at the start of the checkout task. It never needs them, but they are normally sent with every later request until they are removed, for example when the conversation is compressed or cleared. A long `CLAUDE.md` behaves the same way, in every session. Claude Code caches repeated text, so sending it again soon afterwards is billed at a lower rate, but it is still part of the context ([Prompt caching](https://code.claude.com/docs/en/prompt-caching)).

In Claude Code, `/context` shows what is in the context now, and `/usage` shows how many tokens the session has used ([Costs](https://code.claude.com/docs/en/costs)).

What you see while working often tells you where to look:

| What you see | What to try |
|---|---|
| The agent searches widely before finding the right file | Name the file in the task. If the code does not make it obvious, add it to the map |
| It opens documents that the task did not need | Make the map's descriptions more specific |
| It forgets a rule partway through a long task | If it applies to every task, put it in `CLAUDE.md`. If not, name it when you shorten the conversation |
| It acts on something that is no longer true | Fix the note, and ask why it was missed |

Change one thing, then compare a few similar tasks before and after. One good run proves little, because a model's output varies between runs ([Demystifying evals](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)). [Lesson 7](07-harness-optimisation.md) shows how to make a fair comparison.

## Try it on your next task

In Claude Code, run `/context` before you type anything in a new session. In another tool, use whatever it offers to show context use.

1. What is already loaded, and which part would this task not need?
2. When the task is done, look at the files the agent opened. If it needed several searches to find something the code does not make obvious, add a line for it to your `CLAUDE.md`, or start one.

## What would you do?

**You pick up a colleague's handoff note. It says "refunds use the same calculation", with no file named. Your next change depends on that. What do you do?**

*Suggested answer:* treat it as a claim. Ask the agent to find the refund code and show where the calculation happens, then add the file to the note. If it cannot be shown, mark it as not checked.

**Your `CLAUDE.md` has grown to 900 lines and the agent keeps missing rules in it. A teammate suggests marking the important ones "IMPORTANT". What do you suggest?**

*Suggested answer:* shorten it first. Claude Code's documentation says that adding "IMPORTANT" probably will not fix a line that is lost in a long file ([Best practices](https://code.claude.com/docs/en/best-practices)), and advises keeping the file under 200 lines ([Memory](https://code.claude.com/docs/en/memory)). Keep the rules that apply to every task, and move the rest into documents that the map points to.

## Key takeaways

- More context can make results worse and cost more, even when it fits. Aim for the smallest set that does the job.
- To select well, load the rules and a short map every time, and let the agent look up the rest.
- Four common ways to manage context are select, write, compress and isolate. In long work, use them before the tool decides for you.
- Notes are claims, not evidence. Say where they came from, and check them before relying on them.
- Judge a change to the context first by whether tasks are done correctly, and then by how many tokens they use.

## Next

The agent can now find the discount rule, the right file and an accurate note about both. But knowing is not doing. If it has no way to run the tests or read the bug report in your issue tracker, better information will not help.

**So what should the agent be able to do, and in what form should you give it that ability?** That is [Lesson 3, Capability engineering](03-capability-engineering.md).

## Sources

- Claude Code: [How it works](https://code.claude.com/docs/en/how-claude-code-works) · [Context window](https://code.claude.com/docs/en/context-window) · [Model configuration](https://code.claude.com/docs/en/model-config) · [Settings reference](https://code.claude.com/docs/en/settings-reference) · [Memory](https://code.claude.com/docs/en/memory) · [Best practices](https://code.claude.com/docs/en/best-practices) · [Prompt caching](https://code.claude.com/docs/en/prompt-caching) · [Costs](https://code.claude.com/docs/en/costs) · [Subagents](https://code.claude.com/docs/en/sub-agents)
- Claude API: [Context windows](https://platform.claude.com/docs/en/build-with-claude/context-windows)
- Anthropic, [Effective context engineering for AI agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) (September 2025) and [Demystifying evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents) (January 2026)
- OpenAI, [Harness engineering](https://openai.com/index/harness-engineering/) (February 2026)
- LangChain, [Context engineering for agents](https://www.langchain.com/blog/context-engineering-for-agents) (July 2025)
- Microsoft, [Freehand](https://github.com/microsoft/FreeHand/tree/67a968330f376e5b3791e2778caf27cd908c5781), read at commit `67a9683`, and its [paper](https://arxiv.org/abs/2612.02442) (December 2026)
- [dev-harness](https://github.com/d85275/claude-harness/tree/9facd849d8d4dac7d2635964e3e199528f443187), read at commit `9facd84`
