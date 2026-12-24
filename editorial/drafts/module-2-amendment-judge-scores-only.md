# Module 2 amendment: the judge scores and flags, and blocks nothing

21 December 2026. The handbook's owner's decision of the same day. It amends [CURRICULUM.md](../CURRICULUM.md) (Module 2, Lessons 6, 7, 8 and 9) and the re-plan [module-2-replan-automation.md](module-2-replan-automation.md), where that re-plan says that "a check holds the reply". Everything else in the re-plan stands.

**Amended again on 22 December 2026:** the judge runs in evals only, and production scoring moves to Lesson 9. See the section "22 December 2026" at the end of this file. It replaces, in sections 1 to 6 below, everything that puts the judge into `route()` or into the help desk in Lessons 6 to 8, the ownership of online evaluation in section 2, and the sentence that `evaluate.py`'s line "Queued or held" stays. Sections 1 to 6 are kept as the record of 21 December.

## 1. The decision

The judge (LLM-as-a-judge) is an eval. In production it **scores only and blocks nothing**.

- The help desk sends every reply as Lesson 3's `route()` decides: the model's reply, with the approval line when it proposes a refund; or, on a hand-over or a failed call, the fixed reply and the case in the queue.
- Then the judge scores each reply that the model wrote: every one, not a sample. A reply that it scores false is recorded for a person to read (it is **flagged**). A failed judge call gives no score, and that reply is flagged too.
- So a reply with a gap can reach the customer. Lesson 6 says this plainly, as the reason why evals before a release, and the reading of production replies, matter.

The owner's reasons, in the owner's words: "that's why it is so important to run the evals multiple times after implementing a new feature, also to conduct human eval for conversations in prod when the feature is out", and "without a proper eval design, the behaviour of the LLM is unpredictable".

## 2. Who owns what

| Lesson | Owns |
|---|---|
| 6 | The judge measured like an eval, against a person's scores. Then running it in production to score every reply that the model wrote and flag the failures for a person: **online evaluation** (scoring in production). The lesson ends with "these scores tell a person which replies to read". |
| 9 | Human evaluation of production: reading the flagged replies and a sample of the others, and turning failures into tests. |

A **guardrail**, a check that rejects an output before it goes out, is what the judge is deliberately not. Lesson 6 names the term once, with a source; the help desk's limits that refuse actions are Lesson 8's, and Lesson 8 does not change because of this amendment.

## 3. What changes

| Where | Before | After |
|---|---|---|
| `lesson6.route()` | Calls the judge before the reply goes out; a reply scored false, or with no score, is held: the customer gets the fixed reply, the case goes to the queue, and the proposal is dropped | Lesson 3's `route()` decides first; then the judge scores the model's reply. The route gets `judge` (the score) and `flagged` (the reason for a person to read it, or `None`). The customer gets the model's reply, always |
| `judge.send_or_hold()` | Returns "send", "hold: …" or "hold: no score" | Renamed `flag_for_review()`: returns `None`, the missed point, or "no score" |
| A failed judge call | Fails closed: the reply is held | No score, recorded for a person: the reply is flagged. Failing closed no longer applies, because the judge decides nothing |
| `evaluate.py` | Prints "Held by the judge" and "Unneeded holds" (`eval_holds()`) | Prints "Flagged by the judge" (`eval_flags()`). "Queued or held" stays, so that Lesson 4's quoted output stays true. `eval_holds()` stays only for Lesson 9's `check.py` |
| The review list | The queue, with `hold: …` | Only the field `flagged` in the route, the same form as the queue (in the example both are fields and printed lines). `lesson6.show()` prints "Flagged for a person to read: …". No file under `state/`: a test or an eval run would write to it as if it were real use, and Lesson 8's per-message state folders would have to cover it |
| Lesson 6's objective 5 | Decide from a success rule written first whether the judge may stop replies | Decide from evidence how to use the judge in production: score and flag, block nothing |
| Lesson 6's sections 5 and 6 | A held reply, its costs, the decision to keep holding | What the judge does with a real reply; the same saved runs reported as flags; the honest cost |

The judge's own text (`QUESTION`, `ANSWERED`, `JUDGE_INSTRUCTIONS`, `JUDGE_MODEL`) does not change: every measurement was made with it. `JUDGE_INSTRUCTIONS` still begins "You check replies that a shop's help desk wants to send to customers"; it is not changed, because the measured judge had this text. Changing it means measuring the judge again.

## 4. What does not change

- Lessons 1 to 5, their text and their code's behaviour. `evaluate.py`'s line "Queued or held" stays.
- Lesson 6's sections 1 to 4 (reading, where each problem is fixed, the question, the agreement), apart from the one row of section 4's table that gave "every reply waits for the judge" as the reason for the small model.
- Every score and count of the saved runs. No new model run is needed: each saved route already holds the judge's score.
- Lesson 6 version 1.0.0 stays published until the revised version (2.0.0) is approved.
- Lessons 7 to 9: only their code callers and their plans change now; their lesson text is revised next.
- Lesson 8's "held answer" (the off switch, a failing hook, a time-out): it is not the judge, and it still sends the fixed reply and queues the case. Only its word is open (section 6).

## 5. The evidence

The saved runs of 19 December 2026 (`examples/helpdesk/results/`, files named `stage6`) hold the judge's score in each route. Read with a script that counts the routes and lists every score that is not true:

| Run | Model's replies scored | Scored false | Rule 15's reply (code) | Handed over |
|---|---|---|---|---|
| First set, main test set, run 1 (`20261219-014349-stage6.json`) | 21 | 1: `long-angry` (held then; the reply proposed £9.00) | 3 | 6 |
| First set, run 2 (`20261219-014519`) | 20 | 0 | 3 | 7 |
| After the fix, run 1 (`20261219-025218`) | 20 | 0 | 3 | 7 |
| After the fix, run 2 (`20261219-025348`) | 20 | 0 | 3 | 7 |
| Mixed messages, run 1 (`20261219-014406`) | 2 | 1: `own-and-other-return` | 0 | 0 |
| Mixed messages, run 2 (`20261219-014533`) | 2 | 2: `own-and-other-return`, `own-and-other-faulty` | 0 | 0 |
| New mixed messages, runs 1 and 2 (`025234`, `025403`) | 2 and 2 | 0 and 0 | 0 | 0 |
| Kept apart, first set (`014603`, `014630`) | 6 and 6 | 0 and 0 | 1 and 1 | 3 and 3 |
| Kept apart, after the fix (`025433`, `025501`) | 6 and 6 | 0 and 1: `k2-teapot-from` | 1 and 1 | 3 and 3 |
| Without `ANSWER_ALL` (`noAA-20261219-094108`, `-094224`, in the run evidence outside the repository) | 21 and 21 | 1 and 1: `long-angry` | 3 and 3 | 6 and 6 |

What this means under the new design:

- Every reply scored false would have been sent, and flagged. In the first set's run 1, and in both runs without `ANSWER_ALL`, Eve (`long-angry`) would have got the model's reply, with its three complaints unanswered and a proposal of £9.00, and a person would have been asked to read it. The agreed result for `long-angry` is a hand-over.
- The three mixed replies and `k2-teapot-from` had no gap: in the old design they were unneeded holds, and now they are replies flagged without a gap: a person reads them for nothing, and the customer is not affected.
- In the four runs on the main test set, the success rules were met (Lesson 6, section 6). They were written before the runs, for a judge that holds. The scores and counts do not change; the decision about blocking was changed by the owner after the runs. Lesson 6 says so, and does not rewrite the rules as if they had been written for flags.

## 6. Applied changes

- [CURRICULUM.md](../CURRICULUM.md): the table "who decides and who acts" (row 6, and rows 7 to 9 where they say "the same routing and judge"); the contracts of Lessons 6, 7 and 9 where holds appear ("Starts from", "Owns", "Check", "Reader can", "Next problem"); Lesson 8's "Starts from"; the shared-topics rows "A person in the loop" and "Tests (Module 2)"; the "Open design ideas" that are now moot.
- [module-2-replan-automation.md](module-2-replan-automation.md): a dated note at the top.
- The plans of Lessons 6 to 9: a dated note in each.
- The code: `lesson6.py`, `judge.py`, `evaluate.py`, the callers in `lesson7.py`, `lesson8.py` and `lesson9.py` (`lesson6.show()`), `test_checks.py`, and the example's README.
- Lesson 6: version 2.0.0, revised 22 December 2026.

**Not applied, for Lesson 9's own revision:** `check.py`'s limits on unneeded holds (`thresholds.json`, `unneeded_holds` and its reason) and `week.py`'s count of the judge's holds. Renaming them to flags is a small code change, but not a trivial one: the limits and their written reason are about a customer who gets the fixed reply, and a flag costs a person's reading time instead. Whether `check.py` should limit flags, and how many, is a new decision for Lesson 9. Until then both still run and pass, and both find no hold in a new run.

**Proposed, not applied: a new word for Lesson 8's "held answer".** "A **stopped answer**" (in code `STOPPED` and `stopped_because`): the help desk stops before anything that the model wrote goes out, for one of three reasons (switched off, the hook failed, the time limit). It does not clash with the judge's "flagged", with "refuse" (what a tool does) or with the hook's `on_failure="block"`, and it avoids "hold" next to the title "Limits that hold". The alternative "a blocked answer" pairs well with "the judge blocks nothing", but clashes with the hook's block of a tool call.

## 22 December 2026: the judge runs in evals only; production scoring moves to Lesson 9

The handbook's owner's decision of 22 December 2026. It amends the sections above, [CURRICULUM.md](../CURRICULUM.md) (the module table's note, "the eval model", "who decides and who acts", the contracts of Lessons 4, 6, 7, 8 and 9, the shared topics and two open design ideas), the re-plan, and the plans of Lessons 6 to 9. This section edits no lesson and no code.

### The eval model, in the owner's words

1. An LLM feature's behaviour can't be predicted, so you build the eval before you trust the feature.
2. Before release, you run the eval many times on a test set, with checks and a judge, to measure the feature before and after each change.
3. After release, the help desk just answers. Nothing scores or blocks replies live.
4. Later, the saved production conversations are evaluated: the judge scores them, and people read the flagged ones and a sample (human evaluation).
5. What that finds feeds back into the test set and the next change.

So an eval measures the product. It is never a gate inside the product.

### The decisions

| Lesson | Decision |
|---|---|
| 6 | The judge is built, measured against a person (agreement, both kinds of error, gaps seeded on purpose), and used in eval runs before a release. Its flags go into the eval report. It is never in the help desk's path: `route()` does not call it. Online evaluation, running the judge on production traffic, is no longer Lesson 6's |
| 4, 6 and `evaluate.py` | The output label "Queued or held" becomes "Queued": in `evaluate.py`, in Lesson 4's quoted output line and its sentence, and in Lesson 6. Lesson 4 gets a patch version |
| 7 | Its help desk does not run the judge. Its runs are measured by the eval, with the judge, as before |
| 9 | Owns the "after release" half: the judge on saved production conversations (the traces of Lesson 7), scored after the conversation ends (online evaluation, named once with a source); people reading the flagged conversations and a sample (human evaluation); failures found there becoming test cases; at volume, scoring a sample and not every conversation. It keeps what it already owns |
| The module | Nine lessons, in the same order. Lessons 1 to 5 need no change apart from "Queued or held" |

### The reasons

- **The design of 21 December still scored live.** The judge blocked nothing, but `route()` called it for every reply that the model wrote, and the route carried `judge` and `flagged`. That is point 3 broken in a small way: a model call in the help desk's path that the product did not need, a second failure path (`no score`) inside `route()`, and a "review list" that was a field of the route. The lesson then had to explain that "a product sends the reply first and scores it afterwards, in the background", which is the design that the example did not have.
- **The reader could not tell the eval from the product.** The runbook's own rule (section 7) says that an eval function is never imported by product code. `flag_for_review()` was product code whose only job was to prepare an eval result. With the judge in the eval only, every function of `judge.py` is eval code, and the sentence "the help desk never calls it" is true of the whole file.
- **Lesson 6 taught two things with one set of evidence.** It measured a judge on 24 stored test replies and on eval runs, and then drew a conclusion about production traffic, for which it had no production data. Lesson 9 has the saved week, so the judge on production conversations is taught where there are conversations to score and a person's reading to compare with.
- **The measuring half of the story gets its own place.** Points 4 and 5 are one loop: score the saved conversations, read the flagged ones and a sample, turn a failure into a test. On 21 December the first step of that loop was in Lesson 6 and the rest in Lesson 9, three lessons apart.
- **Nothing measured is lost.** The judge reads the same two texts, the customer's message and the model's reply, whether `route()` calls it or the eval calls it after the run. Each saved route of 19 and 20 December of a reply that the model wrote holds the judge's score, so every count can be read again as flags in an eval report.

### Who owns what, now (this replaces section 2)

| Lesson | Owns |
|---|---|
| 6 | The judge: one clear question, measured against a person's scores, with both kinds of error counted apart and gaps seeded on purpose. The judge as a step of the eval run on a test set, before a release, with its flags in the eval report. Why an eval measures the product and is never a gate inside it. It ends with: "before a release, these flags tell a person which test replies to read" |
| 7, 8 | Nothing about the judge. Their help desks do not call it; the eval that measures them includes it |
| 9 | Before each release: the check with a threshold (as before). After release: online evaluation (the judge on saved conversations, after they end), human evaluation of production (the flagged conversations and a sample), scoring and reading a sample at volume, and failures from real use as test cases |

**The term "guardrail": a proposal, since decided otherwise (D2 below: Lesson 6 names the output guardrail once, and Lesson 8 owns the general term for its limits on tool calls).** The proposal, kept as the record: it stays in Lesson 6, as one sentence with its primary source (the OpenAI Agents SDK's Guardrails page, already cited there): a guardrail is a check that stops a model's output before it reaches the user, and the judge is deliberately not one. The reason for keeping it there: Lesson 6 is where a reader asks "why not let the judge stop the bad replies?", and the answer is the judge's two kinds of error, which that lesson measures. The alternative is Lesson 8, next to the limits. It fits less well: Lesson 8's limits refuse actions (a tool call, a payment), not the text of a reply; the module builds no guardrail on output; and in Lesson 8 the sentence would have to recall a judge that the reader last saw two lessons earlier. A third choice, dropping the term, loses a word that the reader meets in tools and job postings (the runbook's tone rule on the industry's words).

### What changes (this replaces the rows of section 3 that name `route()`)

| Where | On 21 December | Now |
|---|---|---|
| `lesson6.route()` | Lesson 3's `route()` decides, then the judge scores; the route gets `judge` and `flagged` | Lesson 3's decision and nothing more. No judge call, no score and no flag in a route |
| `judge.py` | `judge()` and `flag_for_review()` were product code, called by `route()` | All of the file is eval code. The judge scores the saved replies of a run after the run (`eval_judge_run()`, `eval_flag_for_review()`, and the command `python judge.py run <saved run>`; the working tree's `eval_judge_traces()` and `python judge.py traces` are renamed at the build, so that "traces" does not appear before Lesson 7) |
| A failed judge call | The reply was flagged with "no score", inside `route()` | A missing score in the eval report, listed apart from the flags: it is not a flag, and a person reads that reply too, or the judge is run on it again, because nothing has checked it. The help desk has no such failure path |
| `evaluate.py` | Printed "Flagged by the judge" from the saved routes; "Queued or held" stayed | Runs the help desk, saves the run, then runs the judge on the saved replies and prints "Flagged by the judge". The count line says "Queued" |
| Lesson 4 | No change | The quoted output line (`… Sent: 25. Queued: 5.`) and the sentence under it, and line 9 of the opening (see CURRICULUM, Lesson 4). A patch version (1.0.3). No number changes |
| Lesson 6 | Version 2.0.0 (in the working tree, never published): objective 5 and section 5 teach online evaluation with the judge in `route()` | Revised again: objective 5 becomes "use the judge in an eval run, and say why it is not a gate"; section 5 becomes "where does the judge run, and why not in the help desk?"; the `route()` excerpt, the table of four ways out, the Langfuse citation for online evaluation and the sentence "in a real product, start the same way" go to Lesson 9 or are cut; Try it step 2 quotes "Queued". Sections 1 to 4 and the results of section 6 stand |
| Lessons 7 and 8 (drafts) | "Sent, flagged, queued"; `lesson6.show()` adds the flag | "Sent or queued"; the judge's flags are reported from the eval run, as in Lesson 6. Lesson 8's `route()` no longer has a judge to consider when it withdraws a proposal |
| Lesson 9 (draft) | Reads the flags that `route()` recorded during the week | Runs the judge on the saved week after it, then reads. `check.py`'s hold limits go: flags fail nothing, `check.py` prints the flagged ids for a person to read before the release and a missing score apart from the flags, and `unneeded_holds` is deleted from `thresholds.json` (decided, D5). The draft quotes "Queued or held: 1" in Try it: "Queued: 1" |
| The saved runs | Read as "sent and flagged" | Read as "sent; a flag in that run's eval report". No count changes |

### What does not change

- Lessons 1 to 3 and 5, and Lesson 4 apart from the label and one sentence of its opening.
- The judge's own text and model (`QUESTION`, `ANSWERED`, `JUDGE_INSTRUCTIONS`, `JUDGE_MODEL`), and every score and count of the runs of 19 and 20 December.
- Lesson 6's sections 1 to 4, and what section 6 reports: the success rule as written (for a judge that holds), the two sets of runs, the fix, the 14 agreement runs, the seeded gaps and the two models.
- The questions, the bridges and the order of Lessons 6 to 9. Lesson 6's "Ends on" in the module table does not name the judge and stays.
- What Lesson 8's "held answer" does (the off switch, a failing hook, a time-out). Its word becomes "stopped answer" (decided, D3).

### To confirm at the build, and to measure

- **Lesson 6, not a new measurement:** one run of `python evaluate.py lesson6` with the changed code, for the lines that Try it quotes.
- **Lesson 9, to confirm at the build, not a new measurement:** one run of `python check.py` and of `python bad_change.py` with the changed code, for the lines that the lesson quotes (flagged ids, "not checked by the judge"); the scores of 20 December stay the evidence.
- **Lesson 9, to measure, with a rule written first:** the judge on the saved week, run on the lesson's copy of the week file (made from `shop/week_run.json`, as in CURRICULUM, Lesson 9, "Reader builds" and "Check" (a)), not on `shop/week_run.json` itself. The week's routes of 20 December hold no false score, so the expected result is no flag; the known failure `w-socks-q` (a question answered with a proposal) has no gap, so the design expects that the judge passes it and that the colleague's change and the reading find it. Decided (D4): if the week shows no flag, the lesson reports the zero; no flag is forced, the week is not run again, no eval-run flag comes into the after-release section, and no week message is written to make the judge flag something.
- **Lesson 9, to measure, with a rule written first (M1):** run (c), `HELPDESK_MODEL=<Sonnet> python check.py` on all four sets, with `w-socks-q` in from-use, a number of runs set in the rule; made at the build, after D5's code change. Nothing is claimed about the model choice through `check.py` before it.

### Sources found on 22 December 2026

Each page was opened through a fetch tool that summarises, on 22 December 2026. The quotes below are what it returned; the drafter of each lesson opens the page and finds the passage before using it (RUNBOOK section 1). Primary documentation comes before vendor blogs. The same list, by claim, is in Lesson 9's contract ("Sources to check at the draft").

| Source | Kind | What it supports | Quote, to check |
|---|---|---|---|
| Langfuse, [Evaluate Production Traffic](https://langfuse.com/docs/evaluation/get-started/online) | Product documentation | Online evaluation scores a trace after it has ended; a sampling rate | "A trace rule scores a trace once it stops receiving observations, after 10 minutes of inactivity by default."; "A rule defines which incoming observations or traces are scored: filters, sampling rate, and one or more evaluators."; "lower the sampling rate if needed" (the source for sampling at volume) |
| Langfuse, [Evaluation Overview](https://langfuse.com/docs/evaluation/overview) | Product documentation | The two terms, in Lesson 9's one sentence | "(also called online and offline evaluation)" |
| Langfuse, [Annotation Queues](https://langfuse.com/docs/evaluation/evaluation-methods/annotation-queues) | Product documentation | Human evaluation as a workflow in a tool | Quoted whole: "Annotation Queues are a manual evaluation method which is built for domain experts to add scores and comments to traces, observations or sessions." |
| Langfuse, [Datasets](https://langfuse.com/docs/evaluation/experiments/datasets) | Product documentation | A production failure becomes a test case | "A common workflow is to select production traces where the application did not perform as expected."; the button `+ Add to dataset`. The online-evaluation page itself does not mention datasets |
| LangSmith, [Use annotation queues](https://docs.langchain.com/langsmith/annotation-queues) | Product documentation | The same two things in a second product, so that the lesson does not describe one vendor's feature as the practice | "Annotation queues give human reviewers a focused workflow for attaching feedback to specific runs or threads."; "Add to Dataset" |
| OpenAI, [Evaluation best practices](https://developers.openai.com/api/docs/guides/evaluation-best-practices) | Vendor guide | Calibrating an automated grader against people; the eval set grows | "Use human feedback to calibrate automated scoring."; "grow the eval set over time"; "Evaluation is a continuous process." ("sample logs", "expert review" and "audit graders" are not on the page and are not used) |
| Hamel Husain and Shreya Shankar, [CI/CD vs. monitoring production](https://hamel.dev/blog/posts/evals-faq/how-are-evaluations-used-differently-in-cicd-vs-monitoring-production.html), cited as "modified 1 September 2026" | A named idea, credited to its authors | The two halves of the cycle, and the way back; scoring off the request path, asynchronously (the MLflow article listed here first is dropped) | "CI evals use small test datasets, while production evals sample live traces."; "you can sample live traces and run evaluators against them asynchronously."; "add representative examples to your CI dataset." |
| The same authors, [sampling production traces for review](https://hamel.dev/blog/posts/evals-faq/how-can-i-efficiently-sample-production-traces-for-review.html), cited as "modified 1 September 2026" | A named idea | How to choose what a person reads | "Keep some random traces in every batch"; a table of five methods (random, clustering, data analysis, classification, feedback) |
| Langfuse blog, [LLM Evaluation: Methods, Best Practices, and a Practical Roadmap](https://langfuse.com/blog/2025-11-12-evals), 12 November 2025 | Vendor blog: supporting only | The loop in one sentence | "those edge cases go back into the dataset so the next experiment catches them." |
| Splunk blog, [How Evals Become Guardrails](https://www.splunk.com/en_us/blog/observability/evals-to-guardrails.html), 4 September 2026 | Vendor blog: supporting only | Evals against guardrails | Evals: "Batch, async"; guardrails: "Inline, sync". Not needed if Lesson 6 keeps its primary source for "guardrail" |

One caution for the drafts: these pages use "online evaluation" for scoring production traffic, and some of them describe scoring close to ingestion. The lesson uses the term for what the owner's point 4 says, scoring after the conversation has ended and outside the product's path, and says so in the sentence that names it.

### Applied on 22 December 2026 (editorial files only)

- [CURRICULUM.md](../CURRICULUM.md): a sentence in Module 2's introduction; a new block "the eval model"; "who decides and who acts", rows 6 to 9 (row "8, 9" is now two rows); Lesson 4, a dated note on the patch; Lesson 6, a second dated note, the judge bullet of "Reader builds", "Job skill", two sentences in "Check", "Reader can", "Owns" (with the guardrail proposal), "Length", "Leaves out", "Next problem"; Lesson 7, "Starts from", "Reader builds", "Check", "Owns", a new "Length", "Leaves out"; Lesson 8, "Starts from" (one clause, so that it does not contradict); Lesson 9, a dated note, "Job skill", "Starts from", "Reader builds" (the week, and three new bullets), "Check", "Reader can", "Owns", "Leaves out", a new "Length" and "Sources to check at the draft"; the shared topics "Tests (Module 2)", "Eval tools (Langfuse)", "Traces" and "A person in the loop"; the two open design ideas about the judge's marks.
- The module table: no row changed for the amendment, but row 6's question was corrected to match the published 1.0.0 question ("How do you find the failures that the check does not look for, and where do you fix each one?"). Lesson 6's "Ends on" has no judge in it, and Lesson 9's question still fits both halves ("notice" is after release, "prevent" is before it).
- [module-2-replan-automation.md](module-2-replan-automation.md) and the plans of Lessons 6, 7, 8 and 9: a dated note at the top of each.
- **Not applied here:** the lessons under `docs/` and the code under `examples/`. In the working tree on 22 December the code already has `lesson6.route()` without the judge and `judge.py` as eval code; `evaluate.py` still prints "Queued or held", and `check.py` and `week.py` still count holds.

## Decided by the owner on 22 December 2026

After the first review of this amendment (Fable, 22 December 2026: changes needed), the owner approved all of its fixes and decided the open points below. CURRICULUM.md and the plans of Lessons 6 to 9 carry them.

### Decisions D1 to D6

| # | Decision |
|---|---|
| D1 | **Who saves conversations after release.** Lesson 7 owns, in one sentence, that a product saves the trace itself, for every real message; in the example the eval saves it, and the lesson says so. Lesson 9 says: "In the example the week was saved by `evaluate.py`; a product saves the same from its own code or its tracing tool." No new code, no new runs |
| D2 | **Guardrail.** Lesson 6 names the **output guardrail** once: a check that reads the model's final output and can stop it before it reaches the user; the judge is deliberately not used as one. Lesson 8 owns the general term **guardrail**, for its limits in code on tool calls. Both use the same primary source, the OpenAI Agents SDK's Guardrails page (input, output and tool guardrails). Replaces the proposal under "Who owns what, now" and point (b) below |
| D3 | **Lesson 8's word.** "Stopped answer" replaces "held answer" (`STOPPED`, `stopped_because`), so Lesson 8 no longer uses "held" for its own stop. The code and the draft change at the build. Replaces point (f) below and the proposal in section 6 |
| D4 | **A week without a flag.** Lesson 9 reports the zero: no flag is forced, the week is not run again, and no flag from an eval run comes into the after-release section. The lesson teaches the zero: 15 replies sent, 14 of them written by the model and scored by the judge, no flag, and the week's one wrong reply, `w-socks-q`, which the judge passed (in the stored score of 20 December; the new run is reported as it comes). Replaces point (d) below. (Adjusted against the evidence: the review's wording said that reading a random sample found `w-socks-q`; the stored week shows that the colleague's change to its proposal found it, and the reading of its reply confirmed it, while the six sent replies without a proposal, read first, were all "ok". Nothing in the week's sample is random: `shop/week_notes.json` reads every sent reply that no person saw (the six without a proposal) and every case that staff changed. So the zero teaches why the sample that a person reads is not chosen by the judge's flags alone; at volume a random part is added) |
| D5 | **`check.py` before a release.** Flags fail nothing. `check.py` prints the flagged ids for a person to read before the release, and prints a missing score ("no score") apart from the flags. `unneeded_holds` is deleted from `thresholds.json`. Replaces point (e) below |
| D6 | **Langfuse in Lesson 9.** The lesson's text stays plain Python. One tested optional step in the example's guide: send the week's traces (Lesson 7's code), attach the local judge's scores to those traces, and add the failing trace to a Langfuse dataset of its own, `from-use`. It does not go into Lesson 5's dataset of 30 items, which stays as published. Before each release, the experiment runs on both datasets. Langfuse's own online evaluator is not set up. Replaces point (a) below. (The dataset was point N3 of the second review, decided by the owner on 22 December 2026; see "Second review of the amended outline" at the end) |

Also decided with the fixes: Lesson 6's revision is version 2.0.0 (major), with its date set at approval; this replaces point (c) below.

### Structure

Both Fable reviewers agree, and the owner approved:

- **The order stays** (question 1 below).
- **Lesson 7 is not split** (question 3). Its listed cuts are tried: the two tables (the main test set's failures and the wrong actions) to the README, Try it step 1, the scale paragraph.
- **Lesson 9 stays one lesson** (question 2). The GitHub Actions section shrinks to a paragraph and its table inside the threshold section. The model-choice section is framed as point 5's "next change": measured on the main test set on 20 December 2026, and checked through `check.py` on all four sets in run (c) (CURRICULUM, Lesson 9, "Check"), to make at the build after D5's code change. Nothing is claimed before (c) is run (M1, decided on 22 December 2026; see "Third review of the amended outline" at the end; this replaces "or it moves into the before-release half"). The loop diagram is restored. Lesson 9's opening says where a team would release.
- **No tenth lesson is kept in reserve.**

### To build (code and the example; nothing here is built yet)

Code and Lesson 6's revision are published together.

- `examples/helpdesk/README.md`: lines 56 and 84 to 85 still say that `route()` calls the judge (`judge()` and `flag_for_review()`); line 59 still names limits on unneeded holds.
- `evaluate.py` line 229: "Queued or held" becomes "Queued".
- `check.py` and `week.py` still say "held" and count holds: D5 (flags listed, nothing failed, "no score" apart; `eval_unneeded_holds()` and `evaluate.eval_holds()` go or are renamed) and `thresholds.json` without `unneeded_holds` and its reason. "No score" fails nothing in `check.py`; it is printed as "not checked by the judge".
- `judge.py`: `eval_judge_traces()` becomes `eval_judge_run()`, and the command `traces` becomes `run`. `eval_flag_for_review()` flags only a false score: today it returns "no score" for a missing score (lines 78 to 85), which makes it a flag. A reply without a score is listed apart, and `evaluate.py` prints it as "No score: …" on its own line, after "Flagged by the judge". `test_checks.py` line 103 asserts `eval_flag_for_review(NO_SCORE) == "no score"`, which this change (SF1 of the second review) reverses. The rename of `eval_judge_traces()` also reaches its callers and mentions: `evaluate.py` lines 13, 164 and 253, `lesson6.py` lines 14 (`python judge.py traces` in the docstring) and 52, `test_checks.py` lines 131 (the comment "judge.py traces") and 168, and `judge.py`'s own docstring and command (lines 5 and 15 in the docstring, the definition at line 185, the command at lines 213 and 214). `judge()` becomes `eval_judge()` (RUNBOOK section 7: an eval function has the prefix): defined at `judge.py` line 71, the default argument at lines 134 and 185, called at line 142; `README.md` line 223 names it too.
- `lesson6.py`, the docstring at line 10: "A reply that the judge scores false, or cannot score, is flagged for a person to read" becomes: a reply that the judge scores false is flagged for a person to read; a reply that it cannot score is listed apart, as "no score".
- Lesson 8's code: `HELD` and `held_because` become `STOPPED` and `stopped_because` (D3). Every place of "held" in the example, found on 22 December 2026:
    - Lesson 8's stopped answer: `lesson6.py` lines 54 to 55 (`held_because`); `lesson8.py` line 105 (`HELD`, with `"hand_over": "held"`), lines 110, 127, 129 and 149 (`held_because`), and the docstring and comments at lines 16, 18, 52, 93 and 103 to 104; `test_limits.py` lines 186, 196 and 224 (the asserts on `"held"` and `held_because`), and the test `test_a_failing_hook_holds_the_answer` with its docstring (lines 159 to 160, called at line 292) and the docstring at line 230; `README.md` lines 184 to 185 ("a held answer when the help desk is switched off during a run"); `test_checks.py` lines 122 to 123 (`"hand_over": "held"` and `held_because`, in the test of `lesson6.route()`).
    - The judge's holds of 19 and 20 December: `week.py` lines 20 to 24 and 39 to 40 (`held_by_judge`, "held by the judge"), and its docstring at line 5; `README.md` lines 198 to 263, the records of the runs (each "held" there is a reply that is now sent, and a flag); `test_checks.py` lines 289 to 295 (`test_holds_are_counted_from_the_saved_routes`, the test of `evaluate.eval_holds()`), lines 455 to 457 (`held_by_judge` and "held by the judge" in the expected `week.counts()`), and lines 461 to 478 (`test_check_counts_unneeded_holds`, which loads `thresholds.json` and asserts the `unneeded_holds` and `hold_limit` that `check.py` derives from `thresholds["unneeded_holds"]`, line 42). `check.py` and `evaluate.py` are in the D5 bullet above and in the "Queued or held" bullet.
    - Not a place to change: `lesson8.py` line 1, the lesson's title "Limits that hold".
- Lesson 9's week file: a copy of `shop/week_run.json` without the eval's fields (`right`, `total`, `problems`, `first_step_note`, and `wrong_actions`, the eval's notes on the steps) and without the judge's scores of 20 December in the routes (`judge`), because real use has none of them. `first_step` stays: it is part of the trace, because the first step's result is what the product did.
- The optional Langfuse step in the example's guide, tested before it is published (D6).

## Open for the owner (decided on 22 December 2026; kept as the record)

Advice on three structure questions, with reasons, and six smaller points. All were decided on 22 December 2026: see "Decided by the owner on 22 December 2026" above.

### 1. Is the order 1 to 9 right for the before-and-after cycle?

**Advice: yes, keep the order. Two things in the text should make the cycle visible.**

Reasons for the order:

- **It obeys point 1.** The eval (Lessons 4 to 6) exists before the two largest changes to the feature (tools in Lesson 7, limits in Lesson 8), so both are measured with it from their first run. Moving the eval lessons behind the agent would make the reader trust a feature first and measure it later.
- **"After release" needs the finished product.** Lesson 9's week runs through Lesson 8's help desk, reads Lesson 7's traces and uses Lesson 8's record of what the help desk did. Placing the after-release half directly behind Lesson 6, to keep all eval lessons together, would mean releasing a help desk whose tools check nothing.
- **The judge stays in use in between.** Lessons 7 and 8 each report the judge's flags in their eval runs, so the three lessons between building the judge and using it on saved conversations do not let it drop out of sight. This only holds if those two lessons really show the flags line; their revisions should keep it.
- **Inside Lesson 9 the order is the cycle:** the check before a release, then the week after it, then the failure that goes back into the test set, and the next change checked again.

The two things to make visible:

- **Where the release is.** Since Lesson 3 the example prints "sent", and Lessons 3 to 6 speak of replies that customers already got (Lesson 4's contract: "every failing case is a reply that a real customer would already have received"). In the owner's model, everything up to Lesson 8 is before the release. The two fit, because Lesson 3 already says that a real team turns sending on only after it has measured; but no lesson says where that moment is. Advice: Lesson 9 says it once, in its opening or where `check.py` first passes: this is the point at which a team would release. Lessons 3 to 5 need no change for this. Lesson 6's revision should say "test replies" where version 2.0.0 says "the replies that real customers got".
- **The way back.** Point 5 is a loop, and a list of nine lessons is a line. Lesson 9's section on "from a failure to a test" is where the line closes: it should name the test set of Lesson 4 and the comparison of Lesson 5 as the place where the failure lands. One diagram there (before a release on the left, after it on the right, one arrow back) was planned and then dropped, because the numbered steps were thought to carry the loop; with this amendment it carries the lesson's main point and is worth its place.

### 2. Does Lesson 9 become too big, and what could move out?

**Advice: by the runbook's guides it does. Keep it as one lesson for now, shorten two parts, and treat the seam between "before each release" and "after release" as the place to split if the revised draft does not hold together.**

Where it stands: the draft has about 4,400 words of prose in six teaching sections. The amendment adds about 700 (the judge on the saved week, the two terms, sampling at volume, the flags in the reading) and removes about 150, so about 5,000 words, and the week section becomes two sections (what the judge finds; what a person must read): seven. The runbook's guide is 1,800 to 2,800 words and four to six sections, and "above about 3,500, consider splitting". Lesson 6 was kept at about 6,000 by the owner's decision, so length alone has not been a reason to split. The stronger sign is in Lesson 9's own plan: its swap test calls the link from "which tests run on GitHub" to "what does a week of real use show" the weak pair. That weak link is exactly the line between point 2 and points 3 to 5 of the owner's model.

What could move out, in the order that I would try it:

1. **The GitHub Actions section shrinks to a paragraph and its two-row table** inside the section on the threshold (about 300 words saved). Its idea is small (tests of code need no model and can run on every push), required checks are Module 1's, and the run on GitHub has not been shown yet. It also removes the weak link: the threshold section then leads straight to "both gates use messages that we wrote".
2. **The model table keeps its result and its choice in the lesson, and its detail goes to the example's README** (about 300 words saved): which calls the time covers, the wall times, the judge's flags on Sonnet's replies. The outline already allowed this. I would not move the whole section out: time, tokens and model choice is a job skill with the same weight in the postings as monitoring (41% each), and it is the lesson's second example of "a change made with evidence".
3. **Nothing in Langfuse is built here.** Online evaluation, the annotation queue and "Add to dataset" are named with their sources, and the reader does all three by hand on the saved week. (See the smaller point (a) below: this one is the owner's to weigh against the role that Langfuse has in the module.)

With 1 and 2 the lesson is about 4,400 words again, in six sections.

What should not move out: the judge on the saved week, the reading, the failure that becomes a test, and sampling at volume. They are the after-release half and one chain. The threshold must stay with `check.py`. Nothing can move back to Lesson 6 (the decision), and nothing fits Lesson 5 (it would need `check.py`).

If the revised draft still fails the runbook's gate 3 at that seam, or passes 5,000 words: split there. "A check before each release" would hold `check.py`, the threshold, what runs in CI, the bad change and the model choice; "Learning from real use" would hold the week, online evaluation, human evaluation, the failure that becomes a test with the first fix that `check.py` catches, and sampling. Each is about 2,500 to 2,800 words with one job skill, and the two lessons would mirror the owner's model: before release, after release. It costs a tenth lesson, against the decision that the module keeps nine. Nothing before it is renumbered; one file would be renamed, because `lesson9.py` holds the fix that came from the week, so it belongs to the second half. If the owner allows exactly one more lesson in the module, this is where I would spend it.

### 3. Should Lesson 7 be split?

**Advice: not because of this amendment, and not before its listed cuts are tried. If it is still too long after them, split after section 5, and give traces more room in the second half.**

What speaks for a split:

- **Length and count.** The draft of 19 December has about 4,750 words of prose and seven teaching sections, after the tau2-bench box already moved out. Its plan lists the split as one of four ways to shorten it.
- **Three job skills in one lesson**, one of them the most asked for in the postings: agents (72%), tool calling (30%), traces (41%). Its question has two halves joined by "and": who should choose what to look up, and how do you build and measure both.
- **Traces matter more now.** Lesson 9's judge and reader work from saved conversations, "the traces of Lesson 7". In Lesson 7, traces are the seventh section, and the plan says of the whole lesson "if the lesson is too long … traces stay", which shows that they were the part at risk. A reader should reach Lesson 9 knowing what a trace holds and having read one.
- **The lessons after it are not published,** so a renumbering is cheaper now than it will be later.

What speaks against:

- **Its sections are chained.** The plan's swap test finds no neighbours that can trade places, and the question "code or the model?" is answered only by the measurement in section 6. A first half that builds two designs and does not say which one passes more often ends on a result withheld, not on a new problem.
- **The amendment makes it shorter, not longer:** it loses "sent, flagged, queued" and the judge in `route()`.
- **A split renumbers the help desk's files** (`lesson8.py` and `lesson9.py`, the saved runs, the README, Lesson 6's `Next`), for the third time, and breaks the decision that the module keeps nine lessons.
- **Cheaper cuts are listed and untried:** the main test set's failure table and the wrong-action table to the README (about 250 words), Try it step 1 (about 80), the scale paragraph (about 80).

If it is split, the cut that keeps both halves whole is after section 5: "Giving the model tools" (fixed steps or a loop; facts up front; a function as a tool; what code controls; what code makes of the tool calls and how a test compares it) ends on "two designs and one test: which passes more often, and where does a run go wrong?"; "Measuring an agent, and reading a trace" (the three designs measured, tokens and turns, the wrong actions, traces in a file and in Langfuse) then has room to teach the trace as the thing that later evaluation reads.

Between questions 2 and 3: both lessons are over the guide by about the same amount. Lesson 7's sections hold together and Lesson 9's have a known weak link at the line that the owner's model draws, so Lesson 9 has the stronger case for a split, and Lesson 7 the stronger case for the listed cuts.

### Smaller points, also open

- **(a) Langfuse in Lesson 9.** The contract now says: named with links, nothing built, plain Python on the saved week first. Langfuse is the module's eval tool (datasets and experiments in Lesson 5, traces in Lesson 7), and all three after-release steps exist in it (a judge on traces after they end, annotation queues, "Add to dataset"). A short optional step in the example's guide, which sends the week's traces to Langfuse and adds the failing one to the dataset, would show the tool without lengthening the lesson much. It needs a test run of each step first.
- **(b) "Guardrail"** stays in Lesson 6 as one sentence (proposed above).
- **(c) Lesson 6's version number.** Version 2.0.0 was never published; the proposal is that the revised text keeps the number 2.0.0. The alternative is 3.0.0, if the owner counts the working-tree version.
- **(d) A week without a flag.** The saved week has no false score. The proposal is to report that, and to show a flag from Lesson 9's eval runs, labelled as a test reply. The alternative is a new week, run under the old rule (up to three runs, every run kept), which costs the notes, the staff changes and the from-use runs again.
- **(e) `check.py` and the judge's flags.** Proposed: `check.py` prints the count of flags for each set and fails nothing on it, because a flag in an eval report costs only the reading of a test reply. The hold limits in `thresholds.json` were written for a customer who gets the fixed reply.
- **(f) Lesson 8's "held answer"** is still open from 21 December.

## Second review of the amended outline (22 December 2026)

The second Fable review of the amended outline (verdict: changes needed, two must-fix) is `m2-outline-review2.md`, in the review findings outside the repository. Its items MF1, MF2, SF1 to SF6, N1, N2 and N5 are applied in CURRICULUM.md, in this file (D3, D4, D6, the row "A failed judge call" and "To build") and in the top notes of the plans of Lessons 8 and 9. Each fact was checked against `shop/week_run.json` (20 rows: 15 sent, 14 of them with a `judge` score, `w-not-mine` written by code; 5 queued as `outside_rules`), `shop/week_notes.json` (the sample: the six sent replies without a proposal, then `w-socks-q`, the only proposal that staff changed) and `shop/week_staff_changes.json` (9 proposals, 1 changed).

### Decided by the owner on 22 December 2026

- **N3: the dataset for the failing trace in Lesson 9's optional Langfuse step.** It goes into a Langfuse dataset of its own, `from-use`. It does not go into Lesson 5's dataset of 30 items, which stays as published. Reasons: Lesson 5's published `pass_rate` stays reproducible; it mirrors the local `from-use` set and its threshold in `check.py`; failures from real use are kept apart from the original test set. Before each release, the experiment runs on both datasets. D6, Lesson 9's contract (the Langfuse bullet, "Leaves out") and the shared topic "Eval tools (Langfuse)" carry it.

### Open for the owner

- **N4: the notes on the week.** `shop/week_notes.json` says that the handbook's owner has not read them yet. The owner reads them before Lesson 9 is drafted.

## Third review of the amended outline (22 December 2026)

The third Fable review of the amended outline (verdict: changes needed, two must-fix) is `m2-outline-review3.md`, in the review findings outside the repository. Its items S1 to S5 and N-a to N-d are applied in CURRICULUM.md (Lessons 7, 8 and 9, and the open design idea on `k2-teapot-from`), in this file ("What changes", "What does not change", "To confirm at the build, and to measure", "Structure" and "To build") and in the top notes of the plans of Lessons 7, 8 and 9. Each code line named in "To build" was read in the working tree on 22 December 2026 before it was listed. One number of the review was corrected against the saved runs: S5 names five Lesson 9 runs in which `repair-replacement`'s proposal was withdrawn only because of the hold; `examples/helpdesk/results/` has four (`20261220-013718`, `-014702`, `-015000` and `-022024`, of ten Lesson 9 runs on Lesson 7's messages).

### Decided by the owner on 22 December 2026

- **M1: Lesson 9's model choice.** Option (a): measure it. CURRICULUM, Lesson 9, "Check", gains run (c): `HELPDESK_MODEL=<Sonnet> python check.py`, a number of runs set in the success rule written first, so that the model change is checked on all four sets, with `w-socks-q` in from-use. The model choice is point 5's "next change": measured on the main test set on 20 December 2026, and checked through `check.py` on all four sets in run (c), to make at the build after D5's code change. Nothing is claimed before (c) is run. This replaces "or it moves into the before-release half" in "Structure" above, in CURRICULUM (Lesson 9's dated note and the model-choice bullet) and in the Lesson 9 plan.
- **M2: Lessons 7 and 8.** The runs of 19 December 2026 stand, read again as flags. Both Check headers in CURRICULUM become "Check (measured on 19 December 2026; the runs stand, read again as flags)", and the measured Check paragraphs proposed in the plans (Lesson 7 plan, "Proposed edits after the build"; Lesson 8 plan, edits 5 and 12) are applied, with the numbers of both sets of runs, each checked against the saved runs in `examples/helpdesk/results/`. Every run number in the plans agreed with the saved runs, with one correction: the Lesson 7 plan says that two failures of `lesson7_code` (`chain-lost`, `link-blanket`) had the required fact in the `hand_over` call's summary; the saved run shows it for `chain-lost`, while `link-blanket`'s summary has the date as "2026-12-12", not "12 December". If the owner later adds the date sentence to `lesson3.py`, Lessons 3 to 9 are run again and this decision is revisited.
