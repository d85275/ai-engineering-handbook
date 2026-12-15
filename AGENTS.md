# Handbook agent instructions

Start here before editing or reviewing this repository.

- Read [editorial/RUNBOOK.md](editorial/RUNBOOK.md) (sources, lesson structure, procedure, review gates) and [editorial/CURRICULUM.md](editorial/CURRICULUM.md) (lesson contracts, concept ownership, known gaps) first.
- Read the target lesson and every published lesson directly from the repository, in full, not only the changed paragraphs.
- Before publication, complete the review gates that the runbook requires, do the final read, and ask the owner to read the lesson. Report each gate as pass, fail or not run. Use independent reviewers where available; otherwise disclose self-review. For a new lesson or a large change, follow the `write-lesson` skill in `.claude/skills/write-lesson/SKILL.md`.
- Use only public material. Keep private, local and employer-specific information out.
- Preserve unrelated changes. Update versions of affected lessons. Report the actual commit, checks performed and any limitations; verify committed content and deployment separately.

Published lesson sources are under `docs/`; editorial guidance stays outside that directory. `mkdocs.yml` defines site navigation. Local validation: install `requirements.txt`, then run `mkdocs build --strict`.

If a tool or runtime does not automatically load this file, explicitly read it before work. Follow the user's requested scope and publication workflow; do not silently publish unrelated changes.
