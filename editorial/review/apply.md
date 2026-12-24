# Brief: apply a review to one lesson

You apply a reviewer's findings. You are not the reviewer. Edit only the lesson file that you were given, unless your task allows more (for example the example's README section for this lesson). Make no git writes.

1. Read RUNBOOK section 3 "Tone", the rules in [writer.md](writer.md), the findings file and the lesson.
2. Before you edit, copy the lesson (and any other file that you may edit) to a backup next to the findings, so that a changed-lines check can compare.
3. For each must-fix and should-fix, check the finding against the evidence: the code, the README, the saved results, the run evidence, the live documentation. If it holds, apply the given wording. Change it only where it would break the sentence around it or a rule, and say how. If it does not hold, do not apply it, and say why.
4. Add nothing beyond what the findings give. Prefer cuts.
5. A finding that needs a change to code, or a new run, is not yours to make. Make the text true to the code as it is, and record the option for the owner.
6. Run `mkdocs build --strict -d <a folder outside the repository>`; it must pass. Count prose words with `python3 editorial/tools/prose_words.py <file>`.
7. Write a note: each finding with "applied", "changed (how)" or "not applied (why)", the exact new text of each changed passage, and the word count. Return a summary of under 120 words.
