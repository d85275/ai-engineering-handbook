# Briefs for the lesson loop

These briefs are what the writing and review agents of the [`write-lesson`](../../.claude/skills/write-lesson/SKILL.md) skill are given. Each agent gets the path of its brief and the path of the lesson, and nothing else from the author: no summary of the author's conclusions.

| Brief | Agent | Does |
|---|---|---|
| [writer.md](writer.md) | A writer | Writes or rewrites one lesson to the standard |
| [reviewer.md](reviewer.md) | A reviewer that did not write the lesson | A full review: every claim, every sentence, gates 1 to 6 |
| [apply.md](apply.md) | An editor that did not review | Checks each finding against the evidence and applies the given wording |
| [changed-lines.md](changed-lines.md) | A reviewer that did not write or apply | Checks only the lines that the last edit changed |

The loop that uses them is in [RUNBOOK.md, section 5](../RUNBOOK.md#5-procedure). The standard that all four apply is RUNBOOK section 3 ("Tone"), and the model lesson is Module 2, [Lesson 6](../../docs/building-ai-features/06-reading-the-replies-and-llm-as-a-judge.md), which the owner read line by line.

Findings files go outside the repository, in the folder where the owner keeps the run evidence. Name them `l<lesson>-<round>-<kind>.md`, for example `l7-review2.md`.
