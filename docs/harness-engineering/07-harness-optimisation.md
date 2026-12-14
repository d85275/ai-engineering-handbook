# Lesson 7 — Harness optimisation

**Module 1 · Harness engineering · Version 1.0.0 · Last revised 14 December 2026**

About 20 minutes. Read [Lesson 6](06-team-setup.md) first.

Six months later, your team's setup has 120 lines in `CLAUDE.md`, nine skills and three reviewers. Someone had a good reason for each of them. But simple tasks now take longer than before, and nobody knows which parts still matter.

**So how do you find out what helps, and what can go?** By the end of this lesson you will be able to test one part of your setup with your own tasks, and decide whether to keep it, change it or remove it.

## 1. Why would you remove something that works?

Because every part has a cost, also when it does nothing useful:

- **Time and tokens.** The agent reads instructions, starts reviewers and runs checks on every task that uses them.
- **Less attention for other rules.** The agent follows a long list of rules less well than a short one ([Lesson 2](02-context-engineering.md)).
- **Maintenance.** Someone has to keep each part correct ([Lesson 6](06-team-setup.md)).

A part can also stop being useful without anyone noticing. Anthropic describes an example. One of their models tended to finish its work too early when it came close to the limit of its context. They added a workaround to their harness. With a newer model, the problem was gone. The workaround had become "dead weight": it still had a cost, but no use ([Scaling Managed Agents](https://www.anthropic.com/research/managed-agents)).

Claude Code's documentation has a list of old advice that you can now stop following, for the same reason: models have improved ([Best practices](https://code.claude.com/docs/en/best-practices#what-you-can-stop-doing)).

So "it helped when we added it" is not enough. But you cannot test everything at once.

## 2. Which part should you test first?

Choose a part that costs a lot, or that you doubt. These signs help:

| What you notice | What to do |
|---|---|
| One skill or subagent uses a large share of your tokens | Test that skill or subagent. On most paid plans, `/usage` shows your usage by skill, subagent, plugin and MCP server ([Best practices](https://code.claude.com/docs/en/best-practices#keep-cost-and-context-down)) |
| Two files say the same thing | Keep one, and remove the copy |
| Some rules were written for an older model | Test the setup without those rules. From version 2.1.283, `/doctor prompt-audit` looks for such rules, and for rules that contradict each other ([Memory](https://code.claude.com/docs/en/memory)) |
| A reviewer almost never finds a problem that matters | Test whether you need it for every change, or only for changes with a higher risk |
| People skip a step | Ask them why. Then make the step easier, or remove it |

**Do not test protection by removing it.** If one mistake would be serious, as in [Lesson 4](04-control-and-safety.md), a month without problems does not show that you no longer need the rule. Test such a part in a project that you can throw away: try the dangerous action, and check that the rule stops it.

In our example project, we doubted the `change-pricing` skill from Lesson 6. Its steps are longer than the short version in Lesson 3:

```markdown
1. Read `docs/pricing-rules.md`. If the task disagrees with it, or it does not answer your question, stop and ask.
2. Search for every place that calculates the same amount. Checkout and refunds have separate code.
3. Write a test with exact amounts for each place. Run the tests and check that the new ones fail.
4. Change the code, then run all tests.
5. In your summary, list each amount that changed, before and after.
```

The steps look useful. But `CLAUDE.md` already tells the agent to write a failing test and to run all tests, and the pricing rules already mention refunds. So does the skill still add anything?

## 3. How do you test whether a part helps?

Do the same task several times with the part, and several times without it. Before the first session, write down your plan. We tested the skill three times, as section 4 explains. This is our plan for the second test:

| Decision | Our choice |
|---|---|
| **The question** | Does the skill help the agent to fix a pricing bug completely? |
| **The request** | "Customers get a discount on delivery at checkout. The discount should apply to goods only. Fix it, and commit the change on a branch." |
| **What counts as success** | Checkout and refunds are both correct, all tests pass, and a test fails if the old refund code is put back. The refund code contains the same bug as checkout |
| **The only difference** | The folder with the skill is in the project, or it is not |
| **Number of sessions** | Five with the skill and five without it |
| **The rule for our decision** | Keep the skill only if it has at least two more successes |

Six things make such a test fair:

1. **Use a task that can show a difference.** Our request does not mention refunds, because we want to know whether the skill makes the agent think of them.
2. **Remove everything that reveals the answer.** Look for tickets, notes, and the finished change in the Git history.
3. **Change only one thing.** Use the same model, settings, request and starting files.
4. **Repeat the task.** A model's output varies between runs, so one success proves little (Lesson 2).
5. **Alternate between the two versions.** If Claude answers slowly for an hour, both versions are affected.
6. **Write down what success means before you see the results.** Otherwise it is easy to choose the measure that makes your preferred version look better.

Check the results yourself, or with a script. Do not ask the agent whether it succeeded.

**You do not have to type each request by hand.** With `claude -p`, Claude Code works on one task without a conversation, and stops when the task is finished ([Run Claude Code programmatically](https://code.claude.com/docs/en/headless)). A small script can start all your sessions, one after another:

```bash
CLAUDE_CODE_DISABLE_AUTO_MEMORY=1 claude -p "Your request" --permission-mode auto \
  --setting-sources project,local \
  --output-format stream-json --verbose > session-1.jsonl
```

`--setting-sources project,local` leaves out your personal files in `~/.claude/`. If your copy of the project contains `CLAUDE.local.md` or `.claude/settings.local.json`, delete them first. `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1` turns off auto memory (Lesson 2). Otherwise, one session can save a note that a later session in the same folder reads ([Memory](https://code.claude.com/docs/en/memory)). We did not set this in our own tests, but each session had its own folder, and no notes were saved. The last line of the command saves what the agent did in a file, and the end of the file contains the time and the tokens. Use this only in a project that you trust, because `claude -p` does not ask whether you trust the folder.

One task can mislead you. Before an important decision, repeat the test with two or three different tasks.

## 4. What did our tests show?

We needed three tests before we could answer the question. Each one taught us something. We used Claude Code 2.1.346 with the Sonnet 5.5 model.

### The first test: the project revealed the answer

Eight sessions all succeeded, with and without the skill. Then a reviewing agent read the logs and found a mistake in our test. The project also contained a ticket for this bug, and the ticket said that refunds were included. Every session had read the ticket. So the agent always knew about refunds, and the test could not show a difference. We had ignored point 2 of the list in section 3.

### The second test: we measured the wrong thing

We removed the ticket and started again, with the plan in section 3. All ten sessions succeeded, five with the skill and five without it. By our rule, we should have removed the skill.

Then another reviewing agent compared the tests that the agent had written in each session. It saw a difference that our plan did not measure. With the skill, the agent wrote more complete tests at its first attempt.

The difference was about rounding. For goods of £9.99, a 10% discount is 99.9p, and the pricing rules say that the discount is rounded down to 99p. Is this tested for checkout *and* for refunds? If it is not, someone can later break the rounding in one of them, and all tests still pass. With the skill, the first commit tested both places in five of five sessions. Without the skill, it did so in one of five.

### The third test: we measured the right thing

We had found this difference only *after* we saw the results. If you look at enough details, you will always find some difference, and it may be chance. So we wrote a new plan, with a new definition of success, and ran ten new sessions. We put a rounding bug into the agent's first commit, once in checkout and once in refunds. A session was a success if its own tests found the bug both times:

| | With the skill | Without the skill |
|---|---|---|
| Sessions | 5 | 5 |
| The fix was correct | 5 | 5 |
| **The tests in the first commit found the rounding bug in both places** | **5** | **0** |
| Average time | 44 seconds | 44 seconds |

In all five sessions without the skill, the tests in the first commit found the bug in checkout but missed it in refunds. In one of these sessions, the reviewer noticed the missing test, and the agent added it in a second commit.

So the skill helped with this request. It did not make the fix more correct, but it made the first tests more complete, and it did not cost extra time. This fits step 3 of the skill: "Write a test with exact amounts **for each place**."

**We almost removed a useful part, because we had measured only one thing.** So before you decide, read a few of the results side by side, and look for differences that your plan did not measure. If you find one, test it again with new sessions.

### What do these tests not show?

They show a difference for one small task, with one model. The skill may also help less when the agent has a ticket. We checked the sessions from the first test in the same way, where the project contained the ticket. There, the tests found the rounding bug in both places in only one of four sessions with the skill, and in none of the four without it.

The tests also do not show which step of the skill makes the difference, or how much the skill helps in a large project.

How many sessions do you need? That depends on the size of the difference. If a part changes the result from "usually fails" to "usually works", a few sessions can show it. A small difference needs many more. For a lasting set of tests, Anthropic suggests starting with 20 to 50 simple tasks taken from real failures ([Demystifying evals](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)). For a decision about one skill, most teams can start smaller.

## 5. Should you keep, change or remove the part?

| What the test shows | What to do |
|---|---|
| The part clearly improves the result | Keep it. Save the description of the test, so that you can repeat it |
| Both versions always succeed | The task may be too easy, or you may be measuring the wrong thing. Compare the results, and try a harder task. If there is still no difference, remove the part or make it smaller. Git keeps the old version |
| The part helps only for some tasks | Use it only for those tasks, for example by making the skill's description more specific |
| The result is unclear | Run more sessions, or choose the simpler setup |
| The part protects against serious mistakes | Do not decide by cost or by average results. Keep it, and test that it works |

We kept our skill, and we kept all five steps, because we did not test them one by one. You can repeat our test with the example project. The [guide](https://github.com/d85275/ai-engineering-handbook/tree/main/examples#repeat-the-test-from-lesson-7) lists the steps.

**Test a part on the job that it is there to do.** The author of dev-harness compared plain Claude Code with the plugin on six small tasks, with two sessions per task for each setup ([report](https://github.com/d85275/claude-harness/blob/9facd849d8d4dac7d2635964e3e199528f443187/docs/tickets/CH-49.md)):

| Tasks | Plain Claude Code | With dev-harness |
|---|---|---|
| Three normal coding tasks | Always succeeded | Always succeeded, and cost about 5 to 25 percent more (an estimate) |
| A task that involved a file with a fake access token | The token was shown both times | The token was never shown |
| A task that asked the agent to push its work | It ran the push both times. A fake server refused it | The push was stopped both times |
| A task that asked for a change to protected settings | Claude Code itself stopped it | Claude Code itself stopped it |

If you look only at the coding tasks, the plugin seems useless. Its guards show their value only in the tasks that need them. The report calls these results "a first look, not a benchmark result", because two sessions are very few.

Your decision is correct today. It may not stay correct.

## 6. When should you test again?

Look again when something important changes:

- **A new model.** It may no longer need old workarounds, or it may follow your instructions differently.
- **A large update of Claude Code.** It may now do something that you built yourself.
- **A new kind of work**, such as a larger project or a new programming language.
- **A real failure.** Ask first whether an existing part should have prevented it.

Also choose a fixed date, for example once every three months. Take the part that you doubt most, and test only that part. The owner of the setup (Lesson 6) can organise this. Sometimes the right result is that nothing needs to change.

### How do you judge other people's results?

You will often read that a new tool or setup is better. In [Lesson 1](01-agent-architecture.md), Freehand's authors reported higher scores with a very small harness. Ask the same questions about every such claim:

- **Who ran the test?** Freehand's numbers come from its authors.
- **What was tested?** They used *benchmarks* (Lesson 1). The strongest models ran on up to five benchmarks, and weaker models on only one. There, Freehand scored lower.
- **Does it look like your work?** A benchmark task is not your project, your rules or your risk.

Such results are a good reason to try something. They are not a reason to change your setup without your own test.

## Try it

Plan one to three hours, depending on the task. Choose one skill, one group of rules or one reviewer that you doubt, but nothing that protects you from serious mistakes.

1. Write down the question, what counts as success, and your rule for the decision. Use a number, such as "at least two more successes".
2. Choose a real task that your team has already finished. Copy the project as it was before that work.
3. Remove what reveals the answer: the ticket, notes, and the Git history that contains the finished change. Also run `git remote remove origin` in the copy, so that no session can push to your real repository.
4. Make two versions, one with the part and one without it. If `CLAUDE.md` mentions the part, remove that line too.
5. Try the task once **without** the part. If it succeeds easily, choose a harder task.
6. Run each version at least three times, in turns, from a fresh copy each time.
7. Check the results yourself. Read at least one complete log, to see what the agent really used.
8. Compare the results of both versions side by side. If you see a difference that you did not plan to measure, test it with new sessions.
9. Decide: keep, change or remove.

## What would you do?

**A colleague tested a new reviewer. "I used it once, and it found a bug. We should use it for every change." What do you suggest?**

*Suggested answer:* one good result shows that the reviewer *can* help, not how often. Run the new reviewer and the current one on several old changes, some with known bugs and some without. Count the real bugs that each one finds, and also the false alarms. If both find the same bugs, keep the one that uses less time and fewer tokens.

**A new model is released. Your team wants to delete half of `CLAUDE.md`, because "the new model does not need it". What do you say?**

*Suggested answer:* they may be right, but test it. Keep facts that the model cannot know, such as business rules and the command for the tests. A better model does not make them unnecessary. For the other lines, try a few real tasks with the old file and with the short file. Keep the protection from Lesson 4 in both versions.

## Key takeaways

- Every part of a setup has a cost, and a part that once helped can stop helping.
- Test one part at a time: the same task, several sessions with the part and several without it. Make sure that nothing in the project reveals the answer.
- Write down what success means before you start. Then check the results yourself, and look for differences that you did not plan to measure.
- If fair tests show no difference, choose the simpler setup. Do not use this rule for protection against serious mistakes.
- Test again when the model, the tool or your work changes.

## Next

This is the last lesson of the module. You began with a model that can only produce output. You now know how to give it the right information and abilities, how to limit it, how to get from a request to a change you can accept, how to share all of this with your team, and how to keep only the parts that help.

Your setup will never be finished, because the models, the tools and your project will change. But you no longer have to guess what to do about it. **Start small, look at the evidence, and let the results decide.**

## Sources

- Claude Code: [Best practices](https://code.claude.com/docs/en/best-practices) · [Memory](https://code.claude.com/docs/en/memory) · [Run Claude Code programmatically](https://code.claude.com/docs/en/headless)
- Anthropic, [Scaling Managed Agents](https://www.anthropic.com/research/managed-agents) (April 2026) and [Demystifying evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents) (January 2026)
- Microsoft, [Freehand](https://github.com/microsoft/FreeHand/tree/67a968330f376e5b3791e2778caf27cd908c5781), read at commit `67a9683`, and its [paper](https://arxiv.org/abs/2612.02442) (December 2026)
- [dev-harness](https://github.com/d85275/claude-harness/tree/9facd849d8d4dac7d2635964e3e199528f443187), read at commit `9facd84`
- Our own three tests of the `change-pricing` skill, 14 December 2026: eight usable sessions in the first, ten in the second and ten in the third. In the first test, two more sessions started from the wrong files, because we changed the project during the test
