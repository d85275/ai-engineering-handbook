# Handbook editorial runbook

**Version 2.9.0 · Last revised 27 December 2026**

How every lesson is planned, written, reviewed and published. [CURRICULUM.md](CURRICULUM.md) says *what* each lesson teaches; this file says *how* to produce it.

A lesson is ready when all five are true:

1. **Correct**: every factual claim is supported by a source someone opened.
2. **In scope**: every section serves this lesson's question and nothing else.
3. **Chained**: each section creates the need for the next.
4. **Unique**: nothing is taught twice, within the lesson or across lessons.
5. **Bridged**: it starts where the previous lesson ended and ends on the question the next one answers.

## 1. Sources

The handbook draws on four kinds of source. Each supports a different kind of claim.

| Source | Use it for | Do not use it for |
|---|---|---|
| Official documentation: [Claude Code](https://code.claude.com/docs/en/overview), [Anthropic engineering articles](https://www.anthropic.com/engineering), [Codex](https://developers.openai.com/codex/llms.txt), [OpenAI harness engineering](https://openai.com/index/harness-engineering/), specifications such as [MCP](https://modelcontextprotocol.io/specification) | How a product behaves; definitions | Claims about other products |
| [dev-harness](https://github.com/d85275/claude-harness), the author's public plugin | A real worked example: "one way to do this, and what it cost" | Proof that a practice is best, or how Claude Code itself behaves |
| [Freehand](https://github.com/microsoft/FreeHand) and its [paper](https://arxiv.org/abs/2612.02442) | The opposing design: fewer presets, more left to the model | Settled fact. Its benchmark results are the authors' own; always say so |
| Other articles | Named ideas, credited to their author | Product behaviour |

Rules:

- **Open the source and find the passage.** A working link, a search summary or a news article is not verification.
- **Read past the overview.** An overview page can be correct but leave out newer defaults, exceptions and version limits. For any claim about a default, a limit or what is protected, also open the reference or setup page that the overview links to.
- **Official documentation wins** when sources disagree about product behaviour. When dev-harness and a vendor document disagree, recheck and correct the lesson, not the quote.
- **Vendor behaviour has a version.** Where behaviour depends on a version or setting, say which. Claude Code and Codex are different products: never generalise from one to "coding agents" without checking both.
- **Pin repository examples to a commit**, for example `https://github.com/d85275/claude-harness/blob/<commit>/docs/guards.md`, so the example cannot change under the text.
- **Simplify harness excerpts** to the part that teaches. Say that the excerpt is shortened and link the full file. Name what was removed only when its absence could mislead the reader. Only public repository content may be used: no local settings, employer information or personal details.
- **Label the kind of statement** when it is not obvious: documented behaviour, author's recommendation, dev-harness practice, or fictional example. Never invent a result, number or citation.

## 2. Lesson contract

Before drafting, complete the lesson's contract in [CURRICULUM.md](CURRICULUM.md):

| Field | Meaning |
|---|---|
| Question | The one question the lesson answers |
| Starts from | What the reader already knows, and the lesson that taught it |
| Reader can | One observable outcome |
| Owns | Concepts taught in full here and nowhere else |
| Leaves out | Nearby concepts, each with the lesson that owns it |
| Ends on | The problem still unsolved, which is the next lesson's question |

If the contract cannot be written, the lesson is not ready to draft. If a draft breaks the contract, change the draft, or change the contract first and recheck the neighbouring lessons.

## 3. Lesson structure

Every lesson uses this order. Only the numbered teaching sections vary.

```markdown
# Lesson N — Title

**Module · Version X.Y.Z · Last revised D Month YYYY**

Study time and prerequisites (one line).

Opening: the problem the previous lesson left, this lesson's question,
and what the reader will be able to do. One or two short paragraphs.

## 1. … ## n.        Teaching sections
## Common mistakes    Optional. Only mistakes not already covered as trade-offs
## Try it             Optional practice. See "Practice and questions"
## What would you do? Optional. Situations to reason through, with answers
## Key takeaways      Three to five points; nothing new
## Next               The bridge: what is still unsolved, and the next lesson
## Sources            Every source cited, once, with its date if it has one
```

### Length

Aim for 1,800 to 2,800 words of prose, counted with `python3 editorial/tools/prose_words.py <file>` (it leaves out code and tables), and four to six teaching sections. This is a guide, not a limit or a target to fill. Clarity comes first: never remove an explanation the reader needs to save words. If a lesson goes over, check whether anything is repeated or out of scope. If nothing is, leave it longer. Above about 3,500 words, consider splitting it. State the reading time at about 150 words of prose a minute, rounded to 5 minutes (about 4,100 words: about 25 minutes; about 6,100: about 40), and add the time for the exercises in Try it if they take more than a few minutes. These times are estimates. Result detail that the reader does not need to follow the argument (full tables of runs, lists of every refusal) goes to the example's README, in a section "Lesson N results", and the lesson links to it.

### Teaching sections

- **One section, one question.** Be able to write it down. Two questions means two sections; no question means delete it.
- **Name the subject.** A heading or table label must make sense on its own. Write "What can the agent already do?", not "What can it already do?"
- **Be concrete.** Say exactly what happens, to what, and who does it. "It limits which files a command can change" is clear; "it stops a command reaching too far" is not. If a word has another common meaning, such as *sandbox*, *context* or *session*, say which one is used here.
- **Order inside a section:** problem, concept, example, trade-off or limit. Define a term before using it.
- **Use the recurring example** unless it fits badly: checkout in Module 1, the shop help desk in Module 2 (see CURRICULUM.md). State its figures in full once per lesson at most; after that, refer to it.
- **One diagram, one point** the prose cannot make as easily. Say what starts the flow and what the arrows mean. When the point is who does what, such as code and model, show each side apart. A Mermaid sequence diagram needs the first line `%%{init: {"themeVariables": {"signalColor": "#8c8c8c"}}}%%`; without it, its arrowheads are dark on the dark theme.
- **Dates and versions of our runs go in Sources.** The text says "our run"; Sources says when, and with which versions.
- **Every result comes from a run with a rule written first.** Write the success rule, or "report only" with what will be reported, in the rules file of the run evidence before the run, and report the result as it comes. When only a scorer changed (a judge's model or text), score the saved runs again instead of running the product again, and say so in Sources. Never write a number that no run produced.
- **A fix is in a lesson only if it is shown to work** (owner, 26 and 27 December 2026). Name its target: which messages and which result it should improve, and what it must not make worse; measure it on that target, not always on the check's score. Run the same messages before and after, alternating in one script, at least 5 runs per side (more when the effect is near run-to-run variation), and measure the cost on the other sets. A rule is never changed after its results are seen: a new attempt gets a new rule. If "after" is not clearly better, try other fixes, each with its own rule; the lesson describes only the fix that passed (the others at most in one Sources line and the example's README). If none passes, the lesson says that the change did not help, or the change is removed. A change to the judge is scored on the saved runs of every lesson that states the judge's flags before it goes in.
- **Evals measure; they never block.** Follow CURRICULUM's "How evals work in this handbook": an eval runs before and after each change, nothing scores or stops a reply after release, and saved conversations are scored later. A limit in code that refuses an action is a different thing, and is taught as one.
- **Say what the product already does** before recommending anything custom, and when the technique is not worth using.
- **Do not point ahead.** Avoid "section 5 explains this" or "Lesson 6 uses more": explain enough where the reader meets it, or move the material. Pointers to later lessons only where the contract needs them, such as a warning, and in `Next`.

### Tone (learned from the owner's comments while reading Module 2)

The owner reads as a new reader and asks short, direct questions: "what does this mean?", "who is the owner here?", "why replace and not edit the file?", "is this a failure?". Write so that these questions do not arise, and when one does, answer it in the text.

- **Claim only what was measured.** A heading or sentence says what the test found, not more: "How often does the help desk pass the check?", not "How often is it right?", when only a code check was run.
- **Say what was expected, next to what happened.** A failure is shown with what the customer got and what the owner expected, and why: "Ana's bag is faulty and was delivered 28 days ago, so rule 7 gives £48.00; the help desk handed the case over instead."
- **Plain cause and effect, in the reader's words.** "Ana gave her phone number but no order number, so code looked up no order", not a label such as "the prompt contained no order". Name who did it: code or the model.
- **Be honest about what we do not know.** "We do not know why the model hands this case over" is better than "no place that we know". Give the reason for every limit, or say plainly that there is none.
- **Compare with a real product.** When the example does something only to keep the lessons apart (two rules files, versions of the help desk side by side), say what a team would do instead: edit the file on a feature branch, and compare the status quo (the main branch) with the branch.
- **Use the industry's words.** Name the term that a reader will meet in tools and job descriptions ("LLM-as-a-judge", "code-based grader", "regression test"), once, where the idea first appears.
- **Tell the reader what comes next and why it matters.** When a lesson leaves a problem open on purpose, `Next` says that the next lesson fixes it ("you make the changes in a new version, Lesson 5's help desk").
- **Show results so they can be seen at a glance.** A table rather than raw output where it is clearer; ✅ and ❌ for right and wrong, without a legend, and only for one message or answer: a table of success rules says "Met" or "Not met" in words, and next to a score it says how many passed and how many failed, so that "Met" never reads as "all passed"; the score row at the bottom; the explanation under the table, not inside its cells. The text around a table, a diagram, a code excerpt or printed output says only what the reader cannot see in it (a pattern across rows, a cause, a result that the table hides, why the code does what it does); it never retells the rows or the lines. A table that only repeats the text or the code goes.
- **Do not explain the obvious.** No legend for ✅ and ❌, no sentence that repeats a heading, and no sentence that tells the reader what earlier lessons have already made clear, such as that test replies reach no customer. Say it only where it changes a conclusion, and say it there.
- **People by role.** "The shop's owner", never "she" or "a made-up person". Customers keep their names and pronouns.
- **Pin down every word that can mean two things.** "Owner" (the shop's owner, not the company), "fact", "entry", "£6.40" (a proposal, not a payment), "draft". Say once what the word means here.
- **Names say what a thing is for.** A function or variable is named for its job ("answer", not "draft", once replies are sent; `FIRST_STEP_INSTRUCTIONS`, not `EXTRACT`). If a name no longer fits, rename it in the code, not only in the text.
- **Explain each design choice, and prefer the simple one.** When code does something in a way that a reader would not expect (`replace`, `join`, a second file), give the reason, or change the code to the simple way.
- **Every Try it step gives the reader something new.** A step that only repeats the lesson's run on the reader's computer is not worth its time.
- **A reader's question becomes text.** When the owner asks "why?" while reading, the answer goes into the lesson in one or two sentences, where the question arose.
- **Every sentence is understandable with only what came before it.** Do not use a phrase that stands for a later section's result ("the changes that reading the replies asked for"); say it in plain words, or leave it out. This matters most in the opening, the objectives and the first section.
- **Teach the design as it is now.** Do not tell how the example's design changed while the lesson was made: the reader cannot see earlier versions. Where honesty about the evidence requires it, say in Sources that runs used an earlier version, and keep the details in the example's README or the editorial record.
- **Show the test message where it is mentioned.** When the text refers to a test message, quote it or say in a few words what it asks, where it is mentioned; do not rely on the reader remembering its id. Use a real message from the test set, not an invented one.
- **One idea to a sentence, unless there is a reason.** A sentence that carries a definition, a condition and an exception at once becomes two or three. Say what each part does, not only where it sits ("the check compares the answer with its agreed result", not "next to the check"). Do not state a result before the reader has seen what produced it, and do not claim more than the lesson measures.
- **After a limit, say what follows from it.** "It does not read the rest of the reply" is followed by "so a reply can pass and still be wrong". A shortcut such as "reads no other sentence" is not enough.
- **A heading names the question that the section answers, with its subject and its result.** "What is wrong in the replies that passed the test?", not "What do the replies say that the test did not check?".
- **An objective names a skill that the reader could not use before the lesson.** If anyone could already do it ("read replies"), name the method and its industry term instead ("find the failures that your tests miss, by reading the replies that passed: error analysis").
- **No word twice in one sentence when a shorter form works, and every number says what it counts.** "Lesson 5's, with the changes…", not "Lesson 5's help desk … this lesson's help desk"; "about 15 minutes for the exercise in section 1", not "about 15 more".

### Practice and questions

Include practice only when doing it teaches something that reading cannot, and keep its setup smaller than the lesson. Prefer observing the reader's own next task over building a sample project. A hands-on exercise is worth its setup where the skill is in the doing, such as writing a hook and seeing it block a command.

Questions are optional, at most three. Each must ask the reader to apply an idea to a new situation. Drop any question that only asks for a definition or that the practice already covers.

### Leading to the next section

The end of a section should expose a limit, consequence or open question that the next section takes up.

- Good: "The runtime can now run any tool the model asks for. Nothing yet decides whether it should." The next section is about permissions.
- Weak: "Now let us look at permissions." It announces the next section without giving a reason for it.

Do not add a stock transition sentence to every section. If the link is hard to write, the order is probably wrong: move the section.

**Swap test:** if two neighbouring sections could trade places and nothing would break, they are not chained. Parallel items, such as a set of patterns, are the exception: put them under one section that says why they belong together.

### Bridging lessons

The opening and `Next` are a pair. Lesson N's `Next` poses the question; lesson N+1's opening picks up the same question in different words, in at most two sentences of recap. `Next` must not start teaching the next lesson.

## 4. No duplicate content

Duplication means teaching the same point twice, even in different words. Each concept has one owner in CURRICULUM.md. Everywhere else it may appear only as:

| Form | Limit |
|---|---|
| **Mention** | The term, a plain definition of one or two sentences the first time the handbook uses it, and a link to the owning lesson (or its number, if unpublished) |
| **Recap** | At most two sentences, only when the next paragraph depends on it |
| **Application** | Uses the concept to teach something this lesson owns, without explaining it again |

Beyond these forms, never repeat a definition, diagram, comparison table or exercise objective.

A reader must never meet a term that this lesson or an earlier one has not explained. Saying what something is belongs where it first appears; teaching how to use it belongs to its owner.

Some topics, such as subagents and hooks, span several lessons. CURRICULUM.md splits each into facets with one owner per facet. If a needed facet is missing, add it there before writing.

Within a lesson, the same rule applies between sections. Usual offenders: a pattern defined and then redefined when applied; "common mistakes" that repeat the trade-offs; takeaways that introduce or re-argue material; disclaimers restated under every table.

When material belongs to a lesson that is not written yet, **move** it to `editorial/drafts/`, where it is not published. When that lesson is written, reuse the draft and delete it. Do not write a second version.

## 5. Procedure

For a new lesson, a large change, or a lesson brought up to the standard, use the `write-lesson` skill in `.claude/skills/`. It runs these steps as a loop with separate agents for writing, reviewing and applying, each given a brief from [`editorial/review/`](review/README.md): a must-fix in a review leads to a full new review; a review without a must-fix ends with a check of only the changed lines. The model lesson for the standard is Module 2, Lesson 6.

For a new module, first outline all lessons as one story, and let the owner approve that outline. Then build and test the complete example, with one version for each lesson, in a file named after the lesson (`lesson1.py`, `lesson2.py`, …). Only then write the lessons, one by one.

1. **Read** both editorial files, the target lesson and every published lesson from the current branch, not from memory or an earlier summary.
2. **Contract.** Write or confirm it (section 2).
3. **Outline.** List the sections as the table below. Fix scope, order and overlap here, where it is cheap. For a new lesson, show the contract and the outline to the owner, and wait for approval. In a module with an approved outline, ask again only if the question, the result or the bridge of a lesson changes.
4. **Draft** to the structure in section 3. If the lesson has an example or a test, build and run that first, and write from the real results.
5. **Review** the whole lesson through the gates in section 6, fix the findings and rerun the affected gates, as the `write-lesson` skill says. If full reviews keep finding a new small must-fix after about three rounds, show the owner what is open and propose a check of only the changed lines.
6. **Final read.** After the last edit, read every lesson that will be published from start to finish, as one text. Having written or edited a passage does not count as reading it. If any text changes afterwards, read that section again.
7. **Ask the owner** to read it. Show only a lesson that has passed every gate, or say which check could not be run. If the owner's feedback changes the content, repeat the affected gates.
8. **Publish** as in section 7.

| Section | Question it answers | Owned concept | Why the next section follows |
|---|---|---|---|
| 3. Example section | … | … | … |

For a small correction, skip steps 2 to 4, but still run gates 1 and 6 and any other gate the change touches. Gate 7 is needed only for a new lesson or a changed contract.

## 6. Review gates

Review the complete lesson, not only the diff. Each gate needs its evidence; a check that was not done is "not run", never "pass".

| # | Gate | How to check | Evidence | Fails when |
|---|---|---|---|---|
| 1 | **Correct** | List each factual claim. Open its source and find the passage. Recompute every number. | Claim table: claim, source, passage, result | A claim has no supporting passage and is not labelled as opinion or fiction |
| 2 | **In scope** | Match every section to the contract's "Owns". | Section table from step 3, updated to the final text | A section teaches something owned elsewhere, or serves no part of the contract |
| 3 | **Chained** | Read only the headings, then only the first and last paragraph of each section. Apply the swap test. Check that every term is explained here or in an earlier lesson before it is used, and that no sentence is vague or can be read two ways. | "Why the next section follows" filled in for every section | A link is missing or only announces the next topic, a term is used before it is explained, or a sentence is vague or can be read two ways |
| 4 | **Unique** | Compare each section with every other section and every published lesson, by meaning, not wording. | Overlap table: concept, owner, where else it appears, form, action | Anything beyond a mention, recap or application |
| 5 | **Bridged** | Read the previous lesson's `Next`, this opening, this `Next` and the next lesson's opening in sequence. | The four passages, or the contract line if a neighbour is unpublished | The question changes between a `Next` and the opening it leads to |
| 6 | **Works** | Run `mkdocs build --strict`, look at each rendered diagram, open the links, and check that exercises, answers and text agree. | Build result and list of checks | Broken build, link or diagram; contradictory example; practice or a question that breaks the rules in section 3 |
| 7 | **On course** | For a new lesson or a changed contract, read all published lessons in order, as a new reader would. Compare them with the module table in CURRICULUM.md. | One paragraph: what the module now teaches, whether the order still works, and any change needed to an earlier or planned lesson | The lessons no longer form one argument, two lessons answer the same question, or a later plan no longer follows |

Use separate reviewers when available: `lesson-facts` for gate 1 and the commands in gate 6, `lesson-structure` for gates 2 to 5 and 7, and `lesson-new-reader` for clarity in gate 3. Give them the path of the lesson, not the author's conclusions. The new reader gets no editorial files. Otherwise do separate passes yourself and report it as self-review. Fix findings and rerun the affected gates.

`lesson-structure` also lists every limit that the lesson or its plan states about its own example code, and applies the rule for such limits in section 7.

A build proves only that the site builds. Gates 1 to 5 and 7 need a reader.

## 7. Version, publish, report

Each lesson has its own version and revision date:

- **Patch:** corrections, wording, removed repetition.
- **Minor:** new or moved teaching material within the same contract.
- **Major:** the contract's question or outcome changes.

New lessons start at 1.0.0. Do not change the version of a lesson that was not edited. These levels are an editorial convention.

Files in `examples/`, including the prompt for a guided setup, are tested material. State when and with which Claude Code version they were tested. When Module 1's Lesson 4 or 6 changes in a way that affects them, test them again.

In `examples/`, the name of a function must show whether it is part of the product or only of a test. A product function runs for every real user; a test or eval function runs only in a test and is never imported by product code. Give test and eval functions a prefix that says so, such as `eval_` or `test_`, and never a name that differs from a product function by one letter or one ending (such as `check()` next to `checked()`). When a lesson first shows a test or eval function, say in one sentence that the product never calls it.

A limit that a lesson states about its own example code ("it does not check X", "it does not compare Y") must give its reason: why the code leaves this out. If there is no reason, or only a weak one, and the fix is small, fix the code, not the text. A stated limit without a reason is a design gap, not a teaching point.

A dataset in an eval tool is a copy of the agreed results in the repository. When the agreed results change, including a change of lesson numbers in them, upload the dataset again before you run an experiment. A stale copy tests against the old results, and the experiment still finishes and reports a score.

Publish only what was asked for, preferably through a pull request. Pushing to `main` deploys the site. Afterwards, check the committed files, the workflow run and the live page separately; one does not prove another.

Report in the pull request or final message:

- What changed, with lesson versions and the commit or pull request.
- Each gate as **pass**, **fail** or **not run**, with its evidence table and whether review was independent or self-review.
- Each lesson on its own line as **read in full** or **not read in full** after the last edit.
- Claims still uncertain, and anything changed outside the request.

When a defect reaches a published lesson, fix it and ask which gate should have caught it. Change the runbook only if the gate was missing or unclear.

### Full recheck

Products change after a lesson is published. Run gate 1 in full on **every** published lesson, not only on changed text:

- once when the last lesson of a module is finished;
- before any larger update of the module.

Open the current version of each source again, including the latest commits of dev-harness and Freehand. Include the reference pages behind each overview, not only the pages that the lesson cites. Look for behaviour, defaults, names and versions that have changed, and for links that now lead somewhere else. Then run gate 7. Update the version of each lesson that changes, and report the lessons that were checked and needed no change.
