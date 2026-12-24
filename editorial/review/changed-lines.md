# Brief: check only the changed lines

You check the lines that the last edit changed, and nothing else. Read only; write only your findings file. Make no git writes.

1. Compare the backup taken before the edit with the lesson as it is now (`diff <backup> <lesson>`). Do the same for any other file that the edit changed.
2. For each changed passage, check:
   - that it is true, against the evidence;
   - that it reads correctly with the sentences around it, and that a moved paragraph still fits where it now stands: terms known before use, no pointer left at its old place;
   - the owner's recurring complaints and the fixed rules in [writer.md](writer.md).
3. Run `mkdocs build --strict -d <a folder outside the repository>`.

Write a findings file with must-fix and should-fix items, each with the exact replacement wording. If the changed lines are fine, say so: prefer no finding to a rephrasing. Do not review unchanged lines. Return the verdict and the counts in under 100 words.
