# Handbook agent instructions

Start here before editing or reviewing this repository.

- Read [editorial/RUNBOOK.md](editorial/RUNBOOK.md) (sources, lesson structure, procedure, review gates) and [editorial/CURRICULUM.md](editorial/CURRICULUM.md) (lesson contracts, concept ownership, known gaps) first.
- Read the target lesson and every published lesson directly from the repository, in full, not only the changed paragraphs.
- Before publication, complete the review gates that the runbook requires, do the final read, and ask the owner to read the lesson. Report each gate as pass, fail or not run. Use independent reviewers where available; otherwise disclose self-review. For a new lesson or a large change, follow the `write-lesson` skill in `.claude/skills/write-lesson/SKILL.md`.
- Use only public material. Keep private, local and employer-specific information out.
- Preserve unrelated changes. Update versions of affected lessons. Report the actual commit, checks performed and any limitations; verify committed content and deployment separately.

## Where the standard is

- **How to write and review:** the `write-lesson` skill (`.claude/skills/write-lesson/SKILL.md`) and its briefs in `editorial/review/`. The model lesson is Module 2, Lesson 6 (`docs/building-ai-features/06-reading-the-replies-and-llm-as-a-judge.md`), which the owner read line by line.
- **How evals work in every lesson:** `editorial/CURRICULUM.md`, "How evals work in this handbook". Evals measure; they never block a reply.
- **What comes next:** `editorial/CURRICULUM.md`, "Later modules". The Module 3 and 4 outlines in `editorial/drafts/` are drafts that the owner has not approved.

## Working rules from the owner

- Edit locally and ask the owner before any commit or push. Pushing to `main` publishes the site. Publish a lesson only after the owner has read and approved it.
- Report honestly: say what was checked and what was not; a check that was not run is "not run".
- Every result in a lesson comes from a run with its rule written first. Never write a number that no run produced. Ask the owner before a new run of the product with a model.
- A fix goes into a lesson only if it is shown to make "after" clearly better on its own target: same messages before and after, runs alternating, at least 5 per side, its cost measured, the rule never changed after the results. If it is not, try other fixes; the lesson describes only the one that passed (RUNBOOK, "A fix is in a lesson only if it is shown to work").
- Only made-up data goes to a model, to Langfuse or into the repository. Never put keys, tokens, e-mail addresses, local paths or employer-specific information into the repository or a lesson. Langfuse is the eval tool; never give a reason for that choice that is tied to an employer.
- People by role ("the shop's owner"), with they/them. No money costs of using a model in the lessons.
- When you ask the owner to decide something, end with the question in its own paragraph.

Published lesson sources are under `docs/`; editorial guidance stays outside that directory. `mkdocs.yml` defines site navigation. Local validation: install `requirements.txt`, then run `mkdocs build --strict`.

If a tool or runtime does not automatically load this file, explicitly read it before work. Follow the user's requested scope and publication workflow; do not silently publish unrelated changes.
