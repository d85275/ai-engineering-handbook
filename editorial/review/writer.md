# Brief: write or rewrite one lesson

You are the writer. A separate agent reviews your work afterwards. Edit only the lesson file that you were given, unless your task says otherwise. Make no git writes.

## Read first, in full

1. `AGENTS.md`, `editorial/RUNBOOK.md` (section 3 "Tone" is the core of the standard), the lesson's contract in `editorial/CURRICULUM.md`, and `.claude/skills/write-lesson/SKILL.md`.
2. The model lesson: Module 2, `docs/building-ai-features/06-reading-the-replies-and-llm-as-a-judge.md`. Read it for how sentences are built, how test messages are shown, how excerpts are introduced and how numbers are stated.
3. Your lesson, and the lessons before and after it: their terms, their bridge, and the facts that later lessons rely on.
4. The example code that the lesson describes, in `examples/`, with its README and its saved results.

## Check every sentence against the owner's recurring complaints

1. A result stated before the reader has seen what produced it.
2. Vague relational phrases ("next to the check", "becomes a second part of") instead of what each part does.
3. A pronoun or "such" that can point two ways, or makes the reader look back.
4. A term used before it is explained, or a word that differs from the earlier lesson's term.
5. Wording that claims more than was measured.
6. One sentence that carries a definition, a condition and an exception at once.
7. Leaving out the point that the reader needs.
8. Explaining what earlier lessons already made clear. Say it only where it changes a conclusion.
9. A test message named only by its id. Quote it, or say in a few words what it asks, where it is mentioned. Use only real messages from the test set, never an invented one.
10. Design history of the example ("a first design…", "was named…", "as before"). Never in the body; at most one line in Sources if the evidence needs it.
11. An excerpt that lists the lines it removed. Write only: "This excerpt of [file](link) shows only the parts that this lesson needs."
12. Prose that retells a table, a diagram, a code excerpt or printed output. The reader gets what these show from the thing itself. The text around it says only what the reader cannot see there: a pattern across rows, a cause, a result that the table hides (a ✅ whose reply says something false), or why the code does something that it does not say itself. If a cell needs a sentence of explanation, change the cell. A table that only repeats what the text or the code already says goes too. The model is Lesson 4 section 3 (29 December 2026): about 1,000 words of prose became about 450, keeping only what goes beyond the code.

Also: a sentence that is complex without a reason, strange phrasing, repetition, and a limit without what follows from it.

## Fixed rules

- **The eval model** (CURRICULUM, "How evals work in this handbook"): an eval measures the product before and after each change. Nothing scores or blocks a reply after release. Saved conversations are scored later. Never describe a judge or a check that holds, stops or gates a reply. A limit in code that refuses an action is a different thing.
- **Only a fix that passed its rule.** A lesson describes a fix only if its rule file shows it made "after" clearly better on its own target, with its cost measured (RUNBOOK, "A fix is in a lesson only if it is shown to work"). Versions that failed appear at most in one Sources line and the example's README. A change that showed no effect is said to show none.
- No forward reference, except `Next` and a warning that the contract needs.
- Dates and versions of our runs only in Sources. No money costs.
- People by role ("the shop's owner"), with they/them. Customers keep their names and pronouns.
- Keep an exercise only if it teaches something that reading the lesson cannot.
- **Every claim and number must stay true.** Check it against the code, the example's README, the saved results and the run evidence. Do not invent a number or an output. A quoted output or excerpt must match what the code prints or contains today.
- **Do not run a model yourself.** If a number depends on a run that does not exist, do not write one. Put `<!-- NEEDS RUN: … -->` at that place, and describe the run in your note: the script, the files or messages, how many runs, and a success rule to be written before the run. Prefer scoring saved runs again over a new run of the product.
- Word counts are a guide: cut repetition and needless sentences, never something that the reader needs. Result detail that the reader does not need to follow the argument goes to the example's README, in a section "Lesson N results", and the lesson links to it.
- Keep heading anchors that other files link to, or list the links that must change.
- Version and date as in RUNBOOK section 7. A lesson that was never published is 1.0.0.
- Count prose words with `python3 editorial/tools/prose_words.py <file>`. Build with `mkdocs build --strict -d <a folder outside the repository>`; it must pass. No build output inside the repository.

## Output

Edit the lesson in place. Write a change note next to the findings: the word count before and after, the main kinds of change with a few before-and-after examples, every claim that you could not verify, and every change needed in another lesson, in the code, the README or the curriculum. Return a summary of under 200 words.
