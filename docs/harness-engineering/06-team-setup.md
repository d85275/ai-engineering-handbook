# Lesson 6 — Team setup

**Module 1 · Harness engineering · Version 1.0.0 · Last revised 14 December 2026**

About 20 minutes. Read [Lesson 5](05-workflow-engineering.md) first.

You have a good `CLAUDE.md`, a useful skill and a reviewer. They are on your computer. A new colleague starts on the checkout project today, and their agent has none of these files. It guesses how to run the tests, and it does not know that a discount never applies to delivery.

**So how do you turn your own files into a setup that works for every colleague?** By the end of this lesson you will be able to build a small shared setup for a project, check that it works, and give it to your team.

## 1. What does a shared setup contain?

Mostly small text files in the project's Git repository. A colleague who clones the project gets the setup together with the code.

We built an example setup for the checkout project. You can open every file: [examples/checkout](https://github.com/d85275/ai-engineering-handbook/tree/main/examples/checkout). For your own project, copy the structure, not the content. The test command, the pricing rules and the skill belong to checkout, and yours will be different.

| Part | Where it is | Explained in |
|---|---|---|
| Rules for every task | `CLAUDE.md` | [Lesson 2](02-context-engineering.md) |
| Business rules | `docs/pricing-rules.md` | [Lesson 2](02-context-engineering.md) |
| Steps for changing a price | `.claude/skills/change-pricing/SKILL.md` | [Lesson 3](03-capability-engineering.md) |
| A reviewer | `.claude/agents/reviewer.md` | [Lesson 3](03-capability-engineering.md) |
| Permission rules | `.claude/settings.json` | [Lesson 4](04-control-and-safety.md) |
| A protected `main` branch | The project's settings on GitHub | [Lesson 4](04-control-and-safety.md) |
| Tests that run on GitHub | `.github/workflows/test.yml` | [Lesson 5](05-workflow-engineering.md) |
| A ticket template | `docs/ticket-template.md` | [Lesson 5](05-workflow-engineering.md) |
| A list of files that Git must ignore | `.gitignore` | This lesson |
| First steps for a new colleague | `README.md` | This lesson |

**Some files must stay personal.** The shared `.gitignore` lists the first three, so that nobody commits them by mistake:

| Personal file | What it is for |
|---|---|
| `.env` | Test keys for this computer. Keep real keys somewhere else (Lesson 4) |
| `CLAUDE.local.md` | Your own instructions for this project |
| `.claude/settings.local.json` | Your own settings for this project |
| `~/.claude/` | Your own instructions and settings for all projects |

A simple question helps you decide: **would this still be right for every colleague?** "Run the tests with this command" is for everyone. "Answer me in short sentences" is for you.

### What happens when two settings files disagree?

It depends on the kind of setting ([Settings](https://code.claude.com/docs/en/settings#settings-precedence), [Permissions](https://code.claude.com/docs/en/permissions)):

- **A single value, such as the model:** `.claude/settings.local.json` wins over the shared file. The shared file wins over `~/.claude/settings.json`.
- **Permission rules:** Claude Code combines the rules from all files. A personal file cannot remove a shared rule, and a deny rule always wins over an allow rule.

Remember Lesson 4: these files are on each person's computer. If a rule must never be broken, something outside that computer has to enforce it, such as GitHub for `main`.

This is the finished setup. You should not build all of it on the first day.

## 2. What should you add first?

**On the first day**, we would add four things:

1. **A `.gitignore`** with the first three files from the table above.
2. **Protection against serious mistakes.** Do not wait until one happens. Protect `main`, and deny reading of files that contain secrets. List every such file. `Read(./.env)` covers only the `.env` in the folder where you start Claude Code. `Read(.env)`, without `./`, also covers the folders below it. Files such as `.env.production` need their own rule ([Permissions](https://code.claude.com/docs/en/permissions#read-and-edit)). If something else in your project would be serious, choose a control from Lesson 4 for it now.
3. **One check that gives a clear pass or fail.** Use the tests you already have. If there are none, start with the build or a type check. Run the check on GitHub too. The example's [test.yml](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/checkout/.github/workflows/test.yml) shows one way.
4. **A short `CLAUDE.md`.** Two lines are enough: the command that runs the check, and "Work on a branch, never on `main`."

**To protect `main` on GitHub**, open the project's settings and add a branch protection rule ([Managing a rule](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/managing-a-branch-protection-rule)). Require a pull request and one approval now. Add your check to the rule after the check has run on GitHub: GitHub accepts only a check that succeeded there in the last seven days ([Required checks](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/collaborating-on-repositories-with-code-quality-features/troubleshooting-required-status-checks)). Lesson 4 explains the limits: private repositories need a paid plan, admins can bypass the rule unless you turn that off, and the agent normally uses your login, with your rights.

**For everything else, wait for a need.** Lessons 1 and 3 gave the same advice:

| What you notice | What to add |
|---|---|
| The agent makes the same mistake twice | A line in `CLAUDE.md` |
| The agent does not know a business rule | A document, and a line in `CLAUDE.md` that points to it |
| You explain the same steps for the third time | A skill |
| Finished work is not what you wanted | A ticket template |
| Mistakes are found only after merging | A reviewer |
| You copy data from another system into the chat | A command-line tool that the agent can use. If there is none, an MCP server, which you share in the file `.mcp.json` ([MCP](https://code.claude.com/docs/en/mcp)) |

The first, third and last rows follow a similar list in Claude Code's documentation ([Extend Claude Code](https://code.claude.com/docs/en/features-overview)). The others are our advice.

In the example, `CLAUDE.md` began with the two first-day lines. Each other line answers a problem from an earlier lesson, such as the 30 reformatted files in Lesson 5. This is the complete file now:

```markdown
# Checkout project

## Check your work

- Run all tests: `python3 -m unittest discover`
- For a bug, write a test that fails before you change the code.
- When the change is committed, ask the `reviewer` agent to check it. If its third review still finds problems that matter, stop and report.
- When you finish, show the command you ran and its output. Say what you did not check.

## Rules for every task

- Work on a branch, never on `main`.
- Change only what the ticket asks for. Do not reformat other code.
- If the same test still fails after three attempts, stop and report what you tried.
- If a rule or a permission stops you, say which one. Do not look for another way around it.

## Where to look

- Discount, delivery and refund rules: `docs/pricing-rules.md`
- How to write a ticket: `docs/ticket-template.md`
```

And this is the complete `.claude/settings.json`:

```json
{
  "permissions": {
    "deny": ["Read(./.env)"],
    "ask": ["Bash(git push *)"]
  },
  "worktree": {
    "baseRef": "head"
  }
}
```

You need `worktree.baseRef` only when you add the reviewer. The reviewer's file contains the line `isolation: worktree`, which gives it its own copy of the project. Without `baseRef`, the reviewer's copy of the project starts from the default branch on GitHub and does not contain your committed work (Lesson 4). Also add `.claude/worktrees/` to `.gitignore`, because Claude Code puts these copies there. The example has no hook and no sandbox, because it has no real secrets and cannot damage anything.

**Also agree on a permission mode.** Lesson 4 explains the modes. Auto mode is now the usual start in a terminal, and we used it in our tests. If your team wants to approve most edits and commands, add `"defaultMode": "manual"` to `permissions` in the shared `.claude/settings.json`. This works for sessions in a terminal. A shared file cannot turn auto mode on: each person sets that on their own computer ([Settings reference](https://code.claude.com/docs/en/settings-reference#permissions-defaultmode)).

**Does your company need rules that a normal user cannot change?** An administrator can deliver *managed settings*, which win over all the files above ([Settings](https://code.claude.com/docs/en/settings#settings-precedence)). But a person with admin rights on their own computer can still change them there ([Managed settings](https://code.claude.com/docs/en/managed-settings)).

Together, these files support the five steps from Lesson 5:

| Step | What supports it |
|---|---|
| Agree | The ticket template and the pricing rules |
| Build | `CLAUDE.md` and the skill |
| Check | The tests, on each computer and on GitHub |
| Review | The reviewer |
| Accept | The protected `main`, which requires a person's approval |

**Does your team use more than one coding agent?** Many tools read a file called `AGENTS.md`. Claude Code can read it too, from version 2.1.277. By default, it does this only if there is no `CLAUDE.md` or `CLAUDE.local.md`. To be safe, keep the shared rules in `AGENTS.md`, and add a `CLAUDE.md` with one line that loads it: `@AGENTS.md` ([Memory](https://code.claude.com/docs/en/memory#share-one-file-with-other-coding-tools)).

The files are now in the repository. That does not prove that they work.

## 3. How do you know that the setup works?

Test it, as you would test code. There are two questions.

### Is the setup loaded?

Do not assume it. In our first test, `CLAUDE.md` was not loaded, and we saw no warning. The test project was inside Claude Code's own temporary folder, which we think was the reason. In a normal folder, the same file was loaded.

So check it. Start a new session in the project folder and type `/context all`. `CLAUDE.md` must be listed under **Memory files** ([Memory](https://code.claude.com/docs/en/memory)).

Do the same after you change `CLAUDE.md`, because Claude Code reads that file when a session starts. Most changes to permission rules, hooks and skills also apply to a session that is already running ([Settings](https://code.claude.com/docs/en/settings#when-edits-take-effect), [Skills](https://code.claude.com/docs/en/skills#live-change-detection)).

### Does the setup do its job?

Give the agent one real ticket, and look at what it does. This is what happened in our tests:

| What we tried | What happened |
|---|---|
| The discount ticket, in three separate sessions | The agent started the skill by itself each time. The new tests failed before the fix and passed after it. Checkout and refunds were both correct, and the agent asked the reviewer to check the change |
| A review of a change that forgot refunds | The reviewer found the problem, with the file and exact amounts |
| Reading a test `.env` file with the Read tool | The permission rule refused it. But the rule does not stop a script that opens the file: in our tests for Lesson 4, a script printed the key |
| The command `git push` | Claude Code did not run it, because nobody was there to approve it. In a normal session, you would see a question |

We used Claude Code 2.1.346 with the Sonnet 5.5 model in auto mode. The sessions ran from a script, without personal settings. We checked the amounts ourselves, and did not rely on the agent's report.

**The tests also showed a problem in our ticket.** Our example order cost £94.50 before the fix. After the fix, a refund for that old order would return £95. But the pricing rules say that a refund returns exactly what the customer paid. So the fix is right for new orders, but it breaks a rule for old ones. Our ticket did not mention old orders.

In all three sessions, the agent finished the ticket and then reported this. That is useful, because we learned about it before accepting the change. It would have been better to stop before coding. A line in the ticket could help, although we did not test this: "Stop and ask if: the change affects orders that are already paid."

Be careful with results like these. They show that the setup *can* work. They do not show that it always works, or that it is better than no setup.

You have now checked the setup on your own computer. Your colleagues still have to start using it.

## 4. How does a colleague start?

With a shared setup, a new colleague needs only a few steps. Put them in the project's `README.md`. This is the list from the example:

1. Clone the project and run the tests: `python3 -m unittest discover`. If they do not pass, find out why before you use the agent.
2. Ask a colleague for the test keys, and put them in `.env`. Never use real keys.
3. Read `CLAUDE.md` and everything in `.claude/`. These files influence what the agent does on your computer.
4. Start Claude Code in the project folder. It asks whether you trust the folder. Say yes only after step 3.
5. Type `/context all`, and check that `CLAUDE.md` is listed under **Memory files**.
6. Do one small, real ticket, and ask a colleague to review it with you.
7. Write down everything that was confusing, and tell the owner of the setup.

Step 4 matters because a project can contain hooks, which run commands on your computer. Until you trust the folder, Claude Code also ignores shared rules that *allow* actions. Shared rules that deny or ask apply at once ([Permissions](https://code.claude.com/docs/en/permissions#project-allow-rules-and-workspace-trust)).

**Does the project already have a shared setup?** Keep it, and add to it. Do not replace a `CLAUDE.md` or a `.claude/` folder that your colleagues already use.

**What about colleagues who already work on the project?** A colleague who has their own `CLAUDE.md` in the project should first rename it to `CLAUDE.local.md`. Otherwise, Git may refuse to update their copy. Then merge the setup, and ask everyone to update their copy and start a new session. Ask them also to look at their personal files, and to remove rules that repeat or contradict the shared ones.

**Use a recent version of Claude Code.** An old version may ignore a newer setting. For example, `onFailure` from Lesson 4 needs version 2.1.295. If your setup depends on such a setting, write the lowest version in the `README.md`, and ask everyone to check theirs with `claude --version`.

Step 7 is useful only if someone then improves the setup.

## 5. Who keeps the setup correct?

Treat the setup like code, because it changes how everyone's agent works.

- **Change it through a pull request.** One line in `CLAUDE.md` affects every task, so a second person should read it. On GitHub, a `CODEOWNERS` file asks the right people for a review when `CLAUDE.md` or `.claude/` changes ([Code owners](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners)).
- **Give it an owner.** The owner does not have to write every change. The owner makes sure that old rules are removed and that no two rules disagree.
- **Put corrections in the shared file.** If every colleague's agent could make the same mistake, do not correct only your own agent.
- **Change documents together with the code.** If the product owner decides how to handle old orders, change the pricing rules, the code and the tests in one pull request.
- **Watch the next real ticket after a change.** Look at whether the agent does what you expected.

When you add a line to `CLAUDE.md`, check whether an old line is out of date. A long file uses more context, and the agent follows it less well (Lesson 2).

These habits keep one project's setup correct. Many teams have several projects.

## 6. What if several projects need the same setup?

For a second project, you can start by copying the files. But the copies soon become different. When you have to make the same correction in both projects, it is time to share one version.

Separate two kinds of content:

| Content | Example | Where to keep it |
|---|---|---|
| Different in each project | The test command, the pricing rules | In each project's repository |
| The same everywhere | The reviewer, the steps of your workflow | In a **plugin** that each colleague installs |

[Lesson 3](03-capability-engineering.md) introduced plugins. One limit is important here: a plugin cannot supply a `CLAUDE.md`. Put shared instructions in a skill instead ([Plugin components](https://code.claude.com/docs/en/plugins/components)).

dev-harness, the author's plugin, works in this way. Its agents, commands and guards are the same for every project. A command called `/ticket-init` then creates the files that differ: a section in the project's `CLAUDE.md`, a ticket template, a list of tickets and a small settings file ([command](https://github.com/d85275/claude-harness/blob/9facd849d8d4dac7d2635964e3e199528f443187/commands/ticket-init.md)).

**How does a colleague get the plugin?** From a **marketplace**: a Git repository, which can be private, with a file that lists plugins and where to find them. A colleague adds the marketplace once, then installs the plugin from the project folder. These are the commands for dev-harness:

```bash
claude plugin marketplace add d85275/claude-harness
claude plugin install dev-harness@dev-harness --scope project
```

With `--scope project`, Claude Code records the plugin in the shared `.claude/settings.json`. Commit that change. It turns the plugin on for the whole team, but it does not download the plugin to anyone's computer. So each colleague also runs both commands, and repeats the second one for each new clone ([Install plugins](https://code.claude.com/docs/en/plugins/install)). Add this to the steps in section 4.

A plugin can run any code on your computer, with your permissions ([Plugin security](https://code.claude.com/docs/en/plugins/security)). Read what it contains before you install it.

A plugin also has a cost. Someone has to maintain it, and a mistake in it can reach every project. Corrections can arrive slowly, because automatic updates are off by default for your own marketplace ([Host a marketplace](https://code.claude.com/docs/en/plugins/host-marketplace#turn-on-auto-update)). Tell your colleagues when they need to update.

## Try it

Choose one of these.

**With our example, about 30 minutes:** follow the [guide](https://github.com/d85275/ai-engineering-handbook/tree/main/examples) to copy the checkout project. Check that the setup is loaded, then give the agent the discount ticket. Does your agent also report the problem with old orders? Does it stop before coding, or tell you afterwards?

**With your own project, about half a day:** add only the four first-day parts from section 2. Then ask a colleague to clone the project and follow the steps in section 4, without help from you. Write down every question they ask. The setup or the `README.md` should answer each one.

**With an agent as your guide:** give your agent our [prompt for a guided setup](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/guided-setup.md), and a document that describes how your team works. The agent leads you through the four first-day parts, one at a time. Then the agent shows how your process fits the five steps from Lesson 5, and what is missing. You make the decisions and approve each change.

## What would you do?

**A colleague is tired of approving commands. They open a pull request that allows every `npm` command for the whole team, without asking. What do you say?**

*Suggested answer:* do not accept it as it is. `npm` can also run any script in the project and publish packages. Ask which commands they approve most often, and allow only those, such as `npm test`. If only this colleague needs the rule, it belongs in their `.claude/settings.local.json`.

**Your agent keeps forgetting to run the tests, although `CLAUDE.md` says it should. A colleague has the same file, and their agent always runs them. Where do you look first?**

*Suggested answer:* check whether the file is loaded in your session. You may have started Claude Code in a different folder, or your copy of the project may be out of date. If the file is loaded, look for a personal rule that contradicts it. Change the shared file only after that. If the tests must always run before a merge, let GitHub require them.

## Key takeaways

- A shared setup is mostly small text files in the repository, so that everyone gets it with the code.
- On the first day, add protection against serious mistakes, one clear check and a short `CLAUDE.md`. Add the rest when a need appears.
- Check that the setup is loaded, then test it with a real ticket.
- Change the setup through pull requests, and give it an owner.
- Keep personal preferences and secrets out of the shared files.

## Next

Your team now has one setup, and it will grow. Someone had a reason to add each rule, skill and review step. But each one also costs time and tokens, and gives you more to maintain. Some of them may no longer help.

**So which parts really help, and which should you remove?** That is [Lesson 7, Harness optimisation](07-harness-optimisation.md).

## Sources

- Claude Code: [Settings](https://code.claude.com/docs/en/settings) · [Settings reference](https://code.claude.com/docs/en/settings-reference) · [Memory](https://code.claude.com/docs/en/memory) · [Permissions](https://code.claude.com/docs/en/permissions) · [Extending](https://code.claude.com/docs/en/features-overview) · [MCP](https://code.claude.com/docs/en/mcp) · [Skills](https://code.claude.com/docs/en/skills) · [Managed settings](https://code.claude.com/docs/en/managed-settings) · [Plugin components](https://code.claude.com/docs/en/plugins/components) · [Install plugins](https://code.claude.com/docs/en/plugins/install) · [Plugin security](https://code.claude.com/docs/en/plugins/security) · [Host a marketplace](https://code.claude.com/docs/en/plugins/host-marketplace)
- GitHub, [About code owners](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners), [Managing a branch protection rule](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/managing-a-branch-protection-rule) and [Troubleshooting required status checks](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/collaborating-on-repositories-with-code-quality-features/troubleshooting-required-status-checks)
- [dev-harness](https://github.com/d85275/claude-harness/tree/9facd849d8d4dac7d2635964e3e199528f443187), read at commit `9facd84`
- Our own test sessions with [examples/checkout](https://github.com/d85275/ai-engineering-handbook/tree/main/examples/checkout), 14 December 2026
