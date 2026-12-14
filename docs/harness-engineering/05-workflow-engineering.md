# Lesson 5 — Workflow engineering

**Module 1 · Harness engineering · Version 1.0.1 · Last revised 14 December 2026**

About 20 minutes. Read [Lesson 4](04-control-and-safety.md) first.

You ask the agent to fix the checkout discount. It replies: "Fixed. All tests pass." It read no secrets and pushed nothing to `main`. Later you find two problems. Refunds still use the wrong calculation: the tests passed because no test covers refunds. The agent also reformatted 30 files that have nothing to do with the discount. Every action was allowed, but you cannot accept the result.

**So how do you get from a request to a change that you can accept?** By the end of this lesson you will be able to design the steps for a task, and say what must be true before each step is finished.

## 1. Why is the agentic loop not enough?

In [Lesson 1](01-agent-architecture.md), the agentic loop ended when the model stopped asking for tools. That means the model *thinks* the work is done. It does not mean that the work is what you wanted.

A **workflow** is the series of steps that a task goes through, and what must be true before the task moves to the next step. The model chooses its actions inside a step. You design the steps. This lesson uses five:

| Step | The step is finished when |
|---|---|
| 1. Agree | You and the agent have a written description of the result |
| 2. Build | The change is complete, and contains nothing outside that description |
| 3. Check | There is evidence for every result that you agreed on |
| 4. Review | Another agent has reviewed the change, and every problem that matters is fixed |
| 5. Accept | You have looked at the change and approved it |

```mermaid
flowchart LR
 A["1. Agree"] --> B["2. Build"]
 B --> C["3. Check"]
 C --> D["4. Review"]
 D --> E["5. Accept"]
 C -->|check fails| B
 D -->|problem found| B
 E -->|problem found| B
 E -->|description was wrong| A
```

The agent makes many passes through the agentic loop in step 2, and more in steps 3 and 4.

In the story above, step 1 was missing. Nobody had written down that refunds were included, so the agent did not fix them and did not write a test for them. Nobody had said that other files should not change.

Two notes on words. "Workflow engineering" is this handbook's name for designing these steps, not an established term. And in *Building effective agents*, Anthropic uses "workflow" for something narrower: a system where code decides the order of the steps ([Building effective agents](https://www.anthropic.com/research/building-effective-agents)). In this lesson, a person, an agent or code can move the task to the next step.

## 2. What should you agree on before coding starts?

Write down five things. For the checkout bug, they are:

```markdown
Goal: the discount applies to goods, never to delivery.
Included: the checkout total, and refunds.
Not included: other behaviour changes, and reformatting.
Done when:
- £100 of goods, 10% off and £5 delivery cost £95.
- Refunding that whole order returns £95.
- A test covers each case, and all existing tests pass.
Stop and ask if:
- docs/pricing-rules.md does not say how to refund part of an order.
- The same test still fails after three attempts.
```

This lesson calls that text the **agreement**. The "Done when" lines matter most. They turn "fix the discount" into something that anyone can check. OpenAI's guide for Codex also recommends telling the agent what must be true before the task is complete ([Codex best practices](https://learn.chatgpt.com/guides/best-practices)).

The agreement can be the text of a ticket. Two things keep it short and useful:

- **Link to what the agent needs**, such as `docs/pricing-rules.md`.
- **Move rules that apply to every task** into your project instructions ([Lesson 2](02-context-engineering.md)). "Stop after three failed attempts" and "do not reformat other files" are good examples. Then you do not have to repeat them in each ticket. The example above includes them only because it has to make sense by itself.

You do not have to write the agreement alone. Claude Code's documentation suggests asking the agent to interview you until it has enough information to write it ([Best practices](https://code.claude.com/docs/en/best-practices#brainstorm-with-claude-first)). You can also use **plan mode**, in which Claude Code explores the project and proposes a plan first. Plan mode usually blocks file edits until you approve, but a shell command that runs during planning can still change files ([Permission modes](https://code.claude.com/docs/en/permission-modes#analyze-before-you-edit-with-plan-mode)). In both cases, read the result and correct it. A wrong line in the agreement becomes wrong code later.

**Keep each task small enough that you can review the whole change carefully.** Anthropic found that agents on long projects tended to do too much at once, and that asking for one feature at a time was critical ([Harnesses for long-running agents](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents)). Our simple guide: if "Done when" needs ten lines, you probably have several tasks.

dev-harness, the author's plugin, adds something before the agreement. The agent must first write down what the code does today, with file and line ([planning](https://github.com/d85275/claude-harness/blob/9facd849d8d4dac7d2635964e3e199528f443187/docs/planning.md)). This is the habit from Lesson 2, and it can reveal wrong assumptions before any code is written.

Now you and the agent both know what "done" means. But the agent also needs a way to find out whether the work has reached that point.

## 3. How can the agent check its own work?

Give the agent something to run that answers *pass* or *fail*. Claude Code's documentation explains why: without a check, the agent can only stop when the work *looks* done, and you have to find every mistake yourself ([Best practices](https://code.claude.com/docs/en/best-practices#give-claude-a-check-to-run)).

The right check depends on the change:

| Type of change | A check the agent can run |
|---|---|
| A bug | A test that fails before the fix and passes after it |
| A calculation, such as the discount | A test with exact amounts, such as £95 |
| A change to many files | The build, type checks and existing tests |
| A page or screen | A browser screenshot, compared with the design |

The first row is useful for the checkout. If the new test passes *before* the fix, it does not test the bug.

Writing the test before the code is also the idea behind **test-driven development** (TDD): write a test for the next small piece of behaviour, write code until the test passes, then improve the structure of the code, and repeat ([Martin Fowler](https://martinfowler.com/bliki/TestDrivenDevelopment.html)). In our opinion, TDD suits agents, because the test says what "done" means before the agent writes the code. You do not have to use TDD for everything. But for a bug, ask for the failing test first, and look at it before the agent starts the fix.

A screenshot is a weaker check than the others in the table, because it does not give a clear pass or fail. The agent judges it, so look at the screenshot yourself too.

You can decide who makes sure that the check runs. From weakest to strongest:

1. **The model:** you write "Run the checkout tests. If they still fail after three attempts, stop and tell me."
2. **Claude Code:** a `Stop` hook ([Lesson 4](04-control-and-safety.md)) runs the check when the agent tries to finish, and sends the agent back if the check fails. This is not absolute. By default, Claude Code lets the agent finish after the hook has sent it back eight times in a row without a tool call in between ([Hooks](https://code.claude.com/docs/en/hooks#stop-input)). The hook also runs when the agent stops to ask you a question, or to report that it is stuck, so the script has to allow both. That is not easy to write. If you are not sure, let the server run the check instead.
3. **The server:** the change cannot be merged until the check passes there. Lesson 4 explains the limits of this.

**Ask for evidence, not a summary.** "All tests pass" is only a sentence. The command and its output are evidence. The agent should also say what it did *not* check. dev-harness asks the agent that makes a change to sort its checks into three groups: verified, not run, and not possible to run in the agent's environment ([implementer](https://github.com/d85275/claude-harness/blob/9facd849d8d4dac7d2635964e3e199528f443187/agents/implementer.md)).

A check that the agent runs has two weaknesses:

- **The agent can change the check.** If the agent edits the test to expect £94.50, the wrong total that the bug produces, the test passes and the bug stays. So when you look at a change, look first at what happened to the tests.
- **The same agent wrote the code and the test.** If it misunderstood the rule, both can be wrong in the same way.

The second weakness needs someone who did not write the code.

## 4. Who else should check the work?

Start with a **reviewer**: an agent that did not write the change. [Lesson 3](03-capability-engineering.md) showed how to define one. Give the reviewer three things:

- the agreement
- the change itself
- the evidence, such as commands and their output

We recommend leaving out the explanation from the agent that wrote the change. The reviewer should reach its own conclusion. As Lesson 3 showed, the reviewer in dev-harness is told to check the evidence, not the report.

**Ask for two kinds of problem:** anything that breaks the agreement, and any behaviour that is wrong. Leave style out. Claude Code's documentation warns that a reviewer who is asked to find problems will always find something ([Best practices](https://code.claude.com/docs/en/best-practices#review-against-your-spec)).

An example from our own work: separate agents check the lessons in this handbook before we publish them. In a draft of Lesson 4, we wrote that an example guard would block a push if its check failed. A reviewing agent ran the script and found that the push went through when Git itself failed.

Then it is your turn. Read the change itself, not only the reviewer's findings. Start with the tests that changed, then the code that handles money, personal data or access. A reviewing agent can compare the change with the agreement, but it cannot tell you whether the agreement was right. So answer these questions yourself:

| Question | Why it needs you |
|---|---|
| Does this solve the real problem? | You know why the task was asked for |
| Was anything missing from the agreement? | The agents worked from what was written |
| Can I explain this change to a colleague? | You are responsible for it after it is merged |
| What happens if it is wrong? | You decide how much risk is acceptable |

Not every team has a person review every change. OpenAI describes a project in which people *may* review changes but do not have to, and agents do almost all of the reviewing. The article also warns that letting an agent take a change from the first prompt to the merge depends on that project's structure and tools, and should not be expected to work elsewhere without similar investment ([Harness engineering](https://openai.com/index/harness-engineering/)). For prices, payments and personal data, we recommend that a person always reviews the change.

If you or the reviewer find a problem, the change goes back to the agent that wrote it. This cycle of fixing and reviewing can repeat many times, so it needs a limit.

## 5. What should happen when a step fails?

Decide this before you start. Otherwise an agent can try the same wrong idea again and again. These are the rules we recommend:

| What happened | What should happen next |
|---|---|
| A check fails | The agent reads the error, fixes the code and runs the check again |
| The same check still fails after three attempts | The agent stops and reports what it tried |
| You have corrected the agent twice, and the same problem is still there | Stop correcting. Start a new session with a better description that includes what you learned |
| The third review still finds problems that matter | The work stops, and you decide what to do |
| The agreement does not answer a question | The agent asks you. It does not guess |
| A permission rule or hook refuses an action | If the message says what to do instead, such as "create a branch", the agent does that. Otherwise it stops and tells you which rule refused the action. It does not try the same action in another way |
| A check cannot be run | The agent reports it as "not run", never as "passed" |

The numbers are starting points, not laws. The advice to stop after two corrections comes from Claude Code's documentation: a third correction mostly adds to a conversation that already contains two failed attempts ([Best practices](https://code.claude.com/docs/en/best-practices#steer-the-session)). The limit of three reviews comes from dev-harness ([review command](https://github.com/d85275/claude-harness/blob/9facd849d8d4dac7d2635964e3e199528f443187/commands/review.md)).

When work stops, do two things before someone continues:

- **Save what was learned** in a short handoff note, as in Lesson 2: what was tried, what the evidence shows and what is still unknown. Whoever continues should check its main claims first.
- **Decide what to do with the unfinished code.** A new session starts with an empty conversation, but the failed edits are still in your project. If the approach was wrong, first go back to the commit you made before the agent started.

**Who makes sure that these rules are followed?** If they are only written in `CLAUDE.md`, they are instructions, and the agent may not follow one. If a step must never be skipped, use a control from Lesson 4. For example, the server can refuse to merge a change that nobody has approved.

All of this takes time. For a small, low-risk task, it is too much.

## 6. How much process does a task need?

Ask the question from Lesson 4: if this goes wrong, how bad would it be? The worse the answer, the more you do at each step. Here are three tasks, from low risk to high risk:

| Task | If it goes wrong | What we would do |
|---|---|---|
| **Low risk:** correct a spelling mistake | Someone sees a spelling mistake | Ask for it in one sentence. Look at the change and accept it |
| **Medium risk:** fix the checkout discount | Customers pay the wrong amount | Write the agreement. Have a test for each case. Let another agent review the change, then read it yourself |
| **High risk:** change how payments are stored | Payment data could be lost | Do everything from the medium-risk task. Also ask the agent for a written plan, and have a second person approve it before coding starts. Try the change first on a test database with invented customer data. Ask a person who knows payments to review the change |

The limits from section 5 apply to the medium-risk task. For the high-risk task, be stricter: the agent should stop and ask as soon as anything differs from the approved plan.

### What does a complete workflow look like?

dev-harness is one example. This is what it does for a normal ticket:

| Step | In dev-harness |
|---|---|
| Agree | `/plan` drafts the task with "done" criteria. After you approve the draft, it is saved as a ticket |
| Build | `/start-ticket` gives one agent its own copy of the project. The agent finishes with one commit |
| Check | The agent records each command and its result |
| Review | `/review` starts a separate reviewer. After three rounds with problems, it stops and asks you |
| Accept | When the reviewer accepts, `/close-ticket` adds the commit to the `main` branch on your computer. It never pushes |

Compare the last row with section 4. In dev-harness, the reviewer's approval is enough to add the commit to your local `main`. Your own decision comes later, before you push. If you want to look at each change earlier, add that step yourself.

dev-harness also adjusts the amount of process. For a small, low-risk ticket, the main session reviews the change without a separate reviewer, and it may have written the change too. A high-risk ticket gets a reviewer that uses a stronger model ([agents](https://github.com/d85275/claude-harness/blob/9facd849d8d4dac7d2635964e3e199528f443187/docs/agents.md)).

You do not need a plugin to begin. A written agreement, a test and a second session for the review are enough.

### Can several tasks run at the same time?

Yes, if they do not depend on each other. Give each task its own copy of the project (Lesson 4), so that one agent does not overwrite another agent's work. If two tasks change the same code, you may still have to resolve a conflict when you merge them. And you still have to accept every result, so start only as many tasks as you can review.

## Try it on your next task

Choose a task that changes how your software behaves. Before you start, write the five parts of the agreement: goal, included, not included, done when, and stop and ask if.

Give the agreement to the agent with the task. When the agent finishes, ask for the evidence for each "Done when" line. Then ask yourself which line was missing or unclear, and write it better next time.

## What would you do?

**A test that existed before this task now fails only sometimes. The agent has tried to fix it three times, and now suggests skipping the test so that the task can be finished. What do you do?**

*Suggested answer:* do not accept the skip as part of this task. It changes what "done" means, and that is your decision. First find out whether this change caused the problem: run the test several times on the code from before the change. If it also fails there, make the unreliable test its own task, and decide whether you can accept this change before that test is fixed. If it does not, the change probably caused it, so the task is not finished.

**A reviewer returns 14 findings. Three are about wrong totals, and eleven are about names and style. The agent that wrote the change offers to fix all of them. What do you say?**

*Suggested answer:* ask for proof of the three wrong totals, such as a failing test, because a reviewer can also be wrong. Then have those three fixed. Leave the other eleven out of this change, because every extra edit is more for you to review. If some of the style points matter to your team, add them to your automatic formatting or style checks.

## Key takeaways

- The agentic loop ends when the model stops asking for tools. A workflow says what must be true before you accept the work.
- Write down what "done" means before coding starts, and keep each task small enough to review.
- Give the agent a check that answers pass or fail, and ask for evidence.
- Have an agent that did not write the change review it. Then read the change yourself, and decide whether it solves the real problem.
- Set a limit for failed attempts, and use less process for small, low-risk tasks.

## Next

You now know the parts: what the agent should know, what it can do, what limits it, and how its work becomes a change that you accept. But so far, each part is an example in a lesson. If a new colleague starts on the checkout project tomorrow, their agent will have none of them.

**So how do you put the parts together into one setup that your whole team can use?** That is [Lesson 6, Team setup](06-team-setup.md).

## Sources

- Claude Code: [Best practices](https://code.claude.com/docs/en/best-practices) · [Permission modes](https://code.claude.com/docs/en/permission-modes) · [Hooks](https://code.claude.com/docs/en/hooks)
- OpenAI, [Codex best practices](https://learn.chatgpt.com/guides/best-practices) and [Harness engineering](https://openai.com/index/harness-engineering/) (February 2026)
- Anthropic, [Building effective agents](https://www.anthropic.com/research/building-effective-agents) (December 2024) and [Effective harnesses for long-running agents](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents) (November 2025)
- Martin Fowler, [Test-driven development](https://martinfowler.com/bliki/TestDrivenDevelopment.html) (December 2023)
- [dev-harness](https://github.com/d85275/claude-harness/tree/9facd849d8d4dac7d2635964e3e199528f443187), read at commit `9facd84`
