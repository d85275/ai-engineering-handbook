# Set up your own project with an agent as your guide

This prompt belongs to [Lesson 6, Team setup](https://d85275.github.io/ai-engineering-handbook/harness-engineering/06-team-setup/). The agent leads you through the four first-day parts of a shared setup, and then shows how your team's process fits the five steps from Lesson 5. You make the decisions and approve each change.

Read Lessons 4, 5 and 6 first. Otherwise, you cannot judge what the agent proposes.

## Before you start

- You need Claude Code, and a project in a Git repository.
- Commit or save your own work first. The agent will create a new branch.
- Have a document that describes how your team works, for example how you test, review and release. Remove secrets and personal data from it. If you have no such document, replace the line that starts with "Our process is described" with: "We have no process document. Ask me how we work."
- Start Claude Code in the project folder, in Manual mode: `claude --permission-mode manual`. Claude Code then asks you before most changes.

## The prompt

Replace `[FILE]` with the path of your document:

```text
Guide me through a basic Claude Code setup for this project, one step at a time.

Read the full text of these three lessons first, not a summary:
https://raw.githubusercontent.com/d85275/ai-engineering-handbook/main/docs/harness-engineering/04-control-and-safety.md
https://raw.githubusercontent.com/d85275/ai-engineering-handbook/main/docs/harness-engineering/05-workflow-engineering.md
https://raw.githubusercontent.com/d85275/ai-engineering-handbook/main/docs/harness-engineering/06-team-setup.md
Our process is described in [FILE]. Read that file first.
Then look at this project. Do not open files that may contain secrets. The names of those files are enough. Look only at this project, not at my personal files, such as the files in ~/.claude.

STEP 1. Change nothing yet. Tell me what you found:
- the command that checks the project, and whether it passes now
- the main branch, and where the repository is hosted
- any agent setup that already exists
- anything in our process that is unclear, or that does not match the project
Then ask me your questions, and wait for my answers.

STEP 2. Guide me through the four first-day parts in Lesson 6, section 2, in that order. Work on one part at a time. For each part:
1. Explain in plain words what it does, and why this project needs it.
2. Ask me about any decision that is mine.
3. Show me the exact change. Then stop and wait for my approval.
4. After I approve, make the change and commit it. Use one new branch for all four parts. Never commit to the main branch, and do not push.
5. Tell me how to check that it works.
If I must do something myself, such as protect the main branch, give me exact steps and wait until I say that I have finished.

STEP 3. When the four parts are finished, tell me:
- how to test the setup in a new session
- how our process fits the five steps in Lesson 5, section 1: Agree, Build, Check, Review, Accept. Show a table with one row for each step: who does the step in our process, what in the project supports the step now, and what is missing. If our process does not say who approves a change, or who owns the setup files, ask me.
- what we could add later (Lesson 6, section 2), and which problem would make each addition useful
If I ask for it, add the table to the README in a separate commit.

Rules for all steps:
- Keep any setup that already exists, and add to it. If something in it looks wrong, tell me. Do not change it without asking.
- Add only the four parts, and the table from STEP 3 if I ask for it. Do not turn our whole process into rules.
- Propose the smallest change that works. If it leaves a serious gap, tell me, and offer the stronger option as a choice.
- Do not copy details from the checkout example, such as its test command.
- Check each Claude Code setting in the current documentation at https://code.claude.com/docs before you propose it.
- If you are not sure about something, or could not check it, say so.
```

## When the agent has finished

1. Read every changed file on the new branch. Is each line true for your project, and would it be right for every colleague?
2. Start a new session, type `/context all`, and check that `CLAUDE.md` is listed under **Memory files**.
3. Give the agent one small, real task, and look at what it does.
4. Push the branch, open a pull request and ask a colleague to review it.
5. When the check has run on the pull request, open the rule that protects the main branch, and make sure that the check is required there.

## How we tested this prompt

On 14 December 2026, we used it on three small projects that we made up: one in JavaScript, one in Go with an existing Claude Code setup, and one without any tests. Two had a GitHub address and one had a GitLab address, but none was really on a server. We used Claude Code 2.1.346 with the Sonnet 5.5 model. We played the reader in three complete conversations in Manual mode, with a script that answered the permission questions. The script refused five commands by mistake. Each time, the agent stopped, told us, and did not try another way.

- In all three, the agent found the differences that we had planted between the process and the project. It showed each change and waited for approval. It kept the existing setup and did not change the main branch.
- It showed which steps of the process had no support yet, and asked who approves a change and who owns the setup files.
- In new sessions, the agent was refused when it tried to read the file with the keys.

Earlier tests in auto mode led to changes in the prompt. For example, the agent had proposed more protection than a first day needs.

In these tests, the agent read the lessons from files on our computer. We did not test the steps on a real GitHub or GitLab server, or with a real team. Your result can differ, so check each change yourself.
