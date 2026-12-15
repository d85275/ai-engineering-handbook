---
name: write-lesson
description: Steps for writing a new handbook lesson, or rewriting a large part of one, with a review loop. Use when the owner asks for a new lesson or a large change to a lesson. Not for small corrections.
---

Follow `editorial/RUNBOOK.md`. This skill runs its procedure as a loop. Work on one lesson at a time.

**For a new module, do this once, before the first lesson:**

- **Module outline.** Outline all lessons as one story in `editorial/drafts/`. For each lesson, write the problem at the start, the question, what the reader builds and how to check it, what is left for later, and the problem that leads to the next lesson. Include the contract of each lesson. Ask `lesson-structure` and one independent reviewer to check the story. **Stop until the owner approves the outline.** Then move the contracts to `editorial/CURRICULUM.md`.
- **Complete example.** Build the example for the whole module, with one working stage for each lesson. Test every stage. If a stage shows that the story does not work, change the whole outline, and show the change to the owner.

**For each lesson:**

1. **Plan.** Read the runbook, the curriculum and every published lesson of the module. In a module with an approved outline, list the sections of the lesson, and check that the outline still fits. Ask the owner again only if the question, the result or the bridge of a lesson changes. For any other new lesson, write the contract and the section outline, ask `lesson-structure` to check both, and **stop until the owner approves them.**
2. **Build.** Make the example, or take its stage from the module example. Run every command and test that the lesson will describe. Write down what counts as success before you run a test. Keep the logs. If the results do not support the plan, change the plan and go back to the owner.
3. **Write.** Draft the lesson from the real results.
4. **Review.** Run `mkdocs build --strict`. Then start `lesson-facts`, `lesson-structure` and `lesson-new-reader` at the same time, each as a new subagent. Give them the path of the lesson, and give `lesson-facts` the place of the logs. Do not give them your opinion, or the findings of another reviewer.
5. **Fix.** Check each finding yourself before you change the text. If you reject a finding, write down the reason. Then go back to step 4 with the reviewers whose area changed. Continue until no "must fix" finding remains.
   **Stop after three rounds.** If a "must fix" finding is still open, show the owner what is open and what you recommend.
6. **Read.** Read the final text from start to finish yourself, and look at the page and its diagrams in a browser. Then give the lesson to the owner, with the result of each gate, the findings that you rejected, and everything that was not tested.
7. **Publish** only after the owner approves. Check the live page and its links.

After the owner's feedback, ask: could the same problem appear in another lesson? If so, add one line to the reviewer that should have found it, or to the runbook.

When all lessons of the module are finished, do the full recheck in the runbook, with one independent review of the whole module.
