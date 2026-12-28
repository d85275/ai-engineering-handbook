# Brief: full review of one lesson

You are a reviewer. You did not write this lesson, and you do not edit it. Read only; write only your findings file. Make no git writes.

## Read first

`AGENTS.md`, `editorial/RUNBOOK.md` (section 3 "Tone" and section 6, the gates), the lesson's contract in `editorial/CURRICULUM.md`, the model lesson (Module 2, Lesson 6), the lesson under review in full, its neighbours (the previous lesson's `Next` and the next lesson's opening), and the code, data and saved results that it describes. Do not read the writer's change note, or earlier reviews, before you have formed your own view.

## Check

1. **Correct (gate 1):** every claim, number, quoted output and excerpt, against the code, the data, the example's README, the saved results and the run evidence. Recompute the numbers. For a quotation from documentation, open the live page.
2. **The owner's recurring complaints,** sentence by sentence: the list of eleven in [writer.md](writer.md), plus sentences complex without a reason, strange phrasing, repetition, and a limit without what follows from it.
3. **The fixed rules** in [writer.md](writer.md): only a fix that passed its rule (check the rule file and its results), the eval model, no forward reference, run dates only in Sources, no money, people by role, only necessary exercises, the version line.
4. **Gates 2 to 5:** in scope of the contract, chained sections (swap test), nothing taught twice, the bridge matches the neighbours.
5. **Gate 6:** run `mkdocs build --strict -d <a folder outside the repository>`.
6. **Length:** if the lesson is long, name each cut, or each move of result detail to the example's README, that loses nothing that the reader needs.

## Output

A findings file:

- **Verdict:** "matches the standard" or "does not yet".
- **Must-fix:** a false claim, a broken build or link, a broken rule (a gate, a forward reference, an invented message, design history), or a passage that a new reader cannot follow. For each: the line, the problem, the evidence, and the exact replacement wording.
- **Should-fix:** wording against the complaints, each with the exact replacement wording. Report only what matters. A should-fix that only rephrases an acceptable sentence is noise. Prefer cuts to additions. Do not reopen decisions that the owner recorded in CURRICULUM.md.
- Gates 1 to 6, each as pass, fail or not run.

Return the verdict and the counts in under 150 words.
