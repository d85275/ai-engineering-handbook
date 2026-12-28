---
name: write-lesson
description: Steps for writing a new handbook lesson, or rewriting a large part of one, with the owner's writer-and-review loop. Use when the owner asks for a new lesson, a large change to a lesson, or a lesson brought up to the standard. Not for small corrections.
---

Follow `editorial/RUNBOOK.md`. This skill runs its procedure as a loop, with the briefs in `editorial/review/`. The standard is RUNBOOK section 3 ("Tone"), and the model lesson is Module 2, Lesson 6, which the owner read line by line.

**For a new module, do this once, before the first lesson:**

- **Module outline.** Outline all lessons as one story in `editorial/drafts/`. For each lesson, write the problem at the start, the question, what the reader builds and how to check it, what is left for later, and the problem left for the next lesson. Show it to the owner and wait for approval.
- **Complete example.** Build the example for the whole module, with one working stage for each lesson. Test every stage. If a stage shows that the story does not work, change the whole outline, and show the change to the owner.

**For each lesson, the loop.** Writing and reviewing are never done by the same agent. Each agent is a new subagent, given only its brief and the paths it needs. The owner uses Claude Fable for writing and reviewing, and Claude Opus for applying findings; if a model is not available, say so and ask the owner before using another for a review.

1. **Plan.** Read the runbook, the curriculum and every published lesson of the module. Check that the contract and the outline still fit. Ask the owner again only if the question, the result or the bridge changes.
2. **Build and run.** Run every command and test that the lesson will describe. Write the success rule down before each run, in a rules file in the run evidence, and keep the logs. Report results as they come. A fix that the lesson presents must be shown to work on its own target (same messages before and after, alternating, at least 5 runs per side, its cost measured); if it is not, try other fixes with new rules, and keep only the one that passes (RUNBOOK, "A fix is in a lesson only if it is shown to work").
3. **Write.** A writer agent with [`editorial/review/writer.md`](../../../editorial/review/writer.md). Where it marks `<!-- NEEDS RUN -->`, write the rule first, make the run (prefer scoring saved runs again to a new run of the product), and send the writer the results.
4. **Full review.** A reviewer agent with [`editorial/review/reviewer.md`](../../../editorial/review/reviewer.md).
5. **Apply.** An editor agent with [`editorial/review/apply.md`](../../../editorial/review/apply.md). It checks each finding against the evidence before applying it.
6. **Repeat or close.**
   - If the review had a **must-fix**: after it is applied, go back to step 4, a full new review.
   - If the review had **no must-fix**: after its should-fix items are applied, run one check of only the changed lines with [`editorial/review/changed-lines.md`](../../../editorial/review/changed-lines.md), apply its wording, and stop.
   - If full reviews keep finding one new small must-fix in each round (after about three rounds), propose to the owner a check of only the changed lines for the last round.
7. **Module read.** When the lessons of a module have changed, one reviewer reads all of them in order for gate 7: contradictions between lessons, terms, numbers carried between lessons, every bridge, and reading times.
8. **Owner.** Give the owner the lessons with the result of each gate, every finding that was not applied and why, and every open item. The owner reads; each question of the owner becomes text (RUNBOOK section 3). Apply the owner's changes, then run a changed-lines check.
9. **Publish** only after the owner approves. Check the live page and its links.

After the owner's feedback, ask: could the same problem appear in another lesson? If so, add a line to the runbook's "Tone" and to the complaints list in `editorial/review/writer.md`.

The agents in `.claude/agents/` (`lesson-facts`, `lesson-structure`, `lesson-new-reader`) split gates 1, 2 to 5 and the new reader's read between three reviewers. Use them in addition to the full review when a lesson is new and long, or when a full review is too large for one agent.
