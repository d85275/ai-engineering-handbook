# Handbook agent instructions

Start here before editing or reviewing this repository.

- Read [editorial/RUNBOOK.md](editorial/RUNBOOK.md) and [editorial/CURRICULUM.md](editorial/CURRICULUM.md) first. They define the editorial workflow, quality gates, lesson ownership, recurring example and versioning.
- Read current lesson files directly from the repository. Review the full proposed lesson and all related lessons, not only the changed paragraphs. With the current small handbook, read all published lessons.
- Before publication, complete the technical, internal consistency, cross-lesson overlap, educational, diagram/example and regression reviews in the runbook. A missing check is not a pass. Use independent reviewers where available; otherwise disclose structured self-review.
- Keep factual claims linked to verified primary sources; distinguish engineering recommendations and fictional examples from established facts. Keep public material free of private or employer-specific information.
- Preserve unrelated changes. Update versions of affected lessons. Report the actual commit, checks performed and any limitations; verify committed content and deployment separately.

Published lesson sources are under `docs/`; editorial guidance stays outside that directory. `mkdocs.yml` defines site navigation. Local validation: install `requirements.txt`, then run `mkdocs build --strict`.

If a tool or runtime does not automatically load this file, explicitly read it before work. Follow the user's requested scope and publication workflow; do not silently publish unrelated changes.
