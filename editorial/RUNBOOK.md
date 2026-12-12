# Handbook editorial runbook

**Version 1.0.1 · Last revised 12 December 2026**

This is the repository's maintained authoring and review procedure. It applies to new lessons, revisions, diagrams, exercises and answers. Follow [the curriculum map](CURRICULUM.md) for scope. The goal is a coherent handbook, not a collection of independently plausible articles.

## 1. Plan and establish scope

- Read the current repository entry point, curriculum map, target lesson in full, and all relevant published lessons. For the current small handbook, read every published lesson before an editorial revision. Do not rely on cached excerpts, previous chat summaries or a README alone.
- Record the requested change, affected concepts, owner lesson, prerequisites, intended learning outcome and acceptance criteria. Determine whether an existing explanation should be linked, moved, shortened or removed instead of repeated.
- Preserve unrelated material and respect the user's explicit scope. Treat feedback to discuss a change differently from an instruction to publish it. When asked to update the handbook, make the requested changes; do not silently alter unrelated lessons.
- Use the current branch revision as the base. If another edit intervenes, inspect and reconcile the changes rather than overwriting them.

## 2. Draft the content

- Teach the concept before introducing classifications, implementations or exceptions. Section headings should answer the reader's learning question; build from definition to mechanism, application, trade-offs and evaluation.
- Use clear professional English, portable software-engineering examples and practical decisions. Use the recurring fictional checkout example where helpful. Avoid private repository settings, employer information, personal details and unnecessary stack-specific examples.
- Distinguish definitions, conceptual models, documented vendor behaviour, engineering recommendations and hypothetical examples. Do not present a teaching taxonomy as an official standard.
- Every factual technical claim must be supported by a credible linked source. Prefer primary documentation, specifications and original research; verify the actual passage and relevant version. A link alone does not prove a claim. Mark limitations and uncertainty; remove or qualify unsupported claims. Do not invent citations, results or benchmark data.
- Explain what the existing runtime already provides before recommending custom infrastructure. Distinguish model decisions, runtime execution, guidance and enforced controls.
- Give every diagram one explicit learning objective. Label what starts the flow, what arrows mean, which responsibilities belong to which actor, and whether it is a conceptual example or a real implementation. Avoid diagrams that simply restate another lesson's architecture.
- Explain when a technique is useful, when it is unnecessary, what can fail and how to evaluate it. Align examples, exercises and answer keys with the definitions.

## 3. Review the whole candidate, not just the diff

Complete the following gates **before publication**. A checked item needs evidence. A review that cannot be performed is not a pass.

| Gate | Required check and evidence |
|---|---|
| Technical accuracy | Check material factual claims against original sources; record sources inspected and any unresolved claims. Verify vendor-specific semantics and version assumptions. |
| Internal consistency | Read the complete proposed lesson, including unchanged sections, headings, captions, tables, exercises and answers. Check consistent definitions and arithmetic. |
| Handbook consistency and duplication | Compare candidate sections with every related published lesson and the curriculum map. For each concept, identify its owner, where it is introduced and where it is applied. Flag repeated explanations, diagrams and examples that teach the same objective; prefer a link or a shorter prerequisite recap. |
| Educational quality | Read the complete heading outline in order, then inspect transitions between sections. Check the lesson's outcome, prerequisites, progression, clarity, depth and practical trade-offs. Place definitions before dependent material, examples after the necessary concepts, and concluding roadmaps after the main teaching and exercises. Ask why each section exists and why it is located there. After replacing or moving content, reassess its position rather than assuming the original location still fits. Remove filler and redundant summaries. |
| Diagrams and examples | Inspect information flow, actor responsibilities, labels, scenario continuity and computed values. Compare every diagram with its surrounding prose. Render Mermaid and visually inspect the changed diagrams when available. |
| Regression and build | Review the full diff; confirm unrelated content is preserved, links and code fences are intact, versions are updated and navigation is correct. Run `mkdocs build --strict` where possible. Do not equate a passing build with factual or editorial correctness. |

### Cross-lesson overlap check (mandatory)

Construct a compact comparison during the review:

| Candidate concept or section | Owner lesson | Existing explanation elsewhere | Action |
|---|---|---|---|
| Example: prompt vs context vs harness engineering | Lesson 2 | Earlier comparison in Lesson 1 | Keep the full comparison in Lesson 2; reference it from Lesson 1. |
| Example: agentic loop vs evolving input | Lessons 1 and 2 respectively | Both discuss successive requests | Keep the loop in Lesson 1 and the changing information in Lesson 2; link instead of duplicating the loop. |

This is not a text-similarity test. The same idea can be repeated in different words, and repeated terms can be legitimate. Assess learning objectives and concept ownership. Intentional recap or practice must add value and should be brief. If the comparison exposes a wider curriculum problem, resolve it within scope or report the blocker before publishing.

### Independent review

Where the environment supports genuinely separate reviewers, use independent reviews of the full candidate and related lessons: one for source accuracy and architecture, one for curriculum and pedagogy, and one for examples/diagrams/regression where justified. Give each reviewer the current source, candidate, requirements and this runbook. Require specific locations, severity and recommended corrections; the author must resolve findings and re-review affected sections.

If independent reviewers are unavailable, conduct separate structured self-review passes and disclose that limitation. Do not claim to have spawned reviewers or run checks that were not actually performed. Do not make the learner responsible for catching defects.

## 4. Version and publish

Each published lesson has a visible independent version and revision date, for example `Version 1.0.0 · Last revised 12 December 2026`. Use the actual revision date.

- Patch: corrections, wording, diagram fixes and removal of redundant material without changing the core learning framework.
- Minor: substantive new explanations, examples or sections that preserve the core framework.
- Major: fundamental changes to the lesson's conceptual framework or learning contract.
- New reviewed lessons start at 1.0.0. Do not bump unaffected lessons. This is an editorial versioning convention, not a claim of API compatibility.

Resolve blocking review findings first. For substantive edits, prefer a branch and pull request with review evidence when that workflow is available and authorised; follow the user's requested publication workflow. If only direct commit is authorised, use the same review gates before committing. If a necessary check is unavailable, disclose the exact limitation and do not represent the result as fully reviewed; do not bypass existing required checks.

After publication, fetch the committed files and verify their intended contents, versions and affected links. Check CI and website deployment separately when accessible. The existing site build checks Markdown/site configuration, not conceptual quality. Never infer deployment or rendered diagram success from a commit alone.

## 5. Report review evidence

Include a concise delivery record in the PR description or final response:

- Change scope, lesson versions and commit/PR link.
- Cross-lesson review: which lessons were inspected, overlap findings and how each was resolved.
- Technical sources actually inspected; unresolved uncertainties.
- Full candidate review, diagram/rendering checks, numerical checks, build/CI status, and reviewer mode (independent or structured self-review).
- Explicitly list unperformed checks and blockers. Use pass / fail / not run, not a blanket “verified”.
- Identify any changes outside the explicit request and why they were necessary.

Repository instructions and this runbook are guidance, not enforcement. Automated checks can enforce mechanical invariants, and required human or independent reviews can provide stronger process controls. No checklist, model review or passing CI build guarantees a perfect lesson. Improve the runbook when an editorial defect exposes a missing gate.
