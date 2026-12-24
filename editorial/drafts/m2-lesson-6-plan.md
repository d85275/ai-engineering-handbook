# Module 2, Lesson 6 — Reading the replies, and LLM-as-a-judge: section plan

Note (22 December 2026, after the first review of version 2.0.0 with the owner's feedback, `l6-v200-ownerfb-review1.md`): the owner decided to remove unnecessary exercises. Try it now has one step: the reader scores and notes the 24 replies, measures the judge with `python judge.py agree`, and groups the notes. The step that ran `python evaluate.py lesson6` and `python judge.py run` is removed; the confirming run of 22 December 2026 stays in Sources as the source of the output lines in section 5. The review's M1, S1 to S7 and N3 were applied in the same change (opening steps: the score is given only where a question exists; "a gap that only the judge marked" replaces "extra mark"; length cuts with the moved facts kept in Sources). This note is newer than the notes below and wins where they differ.

Note (22 December 2026, after the first review of the amended outline): the owner approved the review's fixes and decided D1 to D6 ([module-2-amendment-judge-scores-only.md](module-2-amendment-judge-scores-only.md), "Decided by the owner on 22 December 2026"). For this lesson's revision; this note is newer than the note below and wins where they differ:

- **Output guardrail (D2).** The lesson names the **output guardrail** once: a check that reads the model's final output and can stop it before it reaches the user; the judge is deliberately not used as one. Source: the OpenAI Agents SDK's Guardrails page (input, output and tool guardrails). The general term "guardrail", for limits in code on tool calls, is Lesson 8's. This replaces "'Guardrail' stays as one sentence with its source (proposed)" in section 5 below.
- **No "online" or "offline evaluation".** The lesson names neither term. It says in plain words that its eval runs before a release, on saved test replies. Lesson 9 names both.
- **Names.** The judge's eval function is `eval_judge_run()`, with the command `python judge.py run <saved run>` (the working tree's `eval_judge_traces()` and `traces` are renamed at the build: "traces" is Lesson 7's word).
- **The opening paragraph** changes too: the working tree's 2.0.0 says at line 9 "This lesson's help desk is Lesson 5's, with fixes in code and in the instructions, and a judge that scores every reply"; the help desk has no judge, and the judge is part of the eval. Where 2.0.0 says "the replies that real customers got" (line 192, under section 4's table), the revision says **"test replies"**.
- **`Next`:** the check runs on every saved answer, and the judge reads only the replies that the model wrote.
- **What the revision must change in the published 1.0.0** (the reviewer's list; line numbers are 1.0.0's): the opening (line 9); objectives 2 and 5; section 2 (line 54, the judge as a third place that checks the reply before it goes out); section 4 (line 171, the row on the model: "every reply waits for the judge"); section 5 (lines 193 to 238, all of it); section 6 (every "held", rule 2c, the tables at about lines 258 to 259 and 323, the decision at about line 365, "do not start with the hold" at about line 367); Try it step 2; takeaway 4; `Next`; Sources.
- **Version 2.0.0 (major),** its date set at approval. Code and the revision are published together.
- **A reply that the judge cannot score (second review of 22 December 2026, SF1).** A flag is a false score. A reply without a score is not a flag: the eval report lists it apart, as "no score" (`evaluate.py` prints "No score: …" on its own line), and a person reads it too, or the judge is run on it again, because nothing has checked it. This replaces "a reply that the judge scores false, or cannot score, is flagged" (`lesson6.py`'s docstring at line 10, and `judge.eval_flag_for_review()`, which still returns "no score" as a flag).

Note (22 December 2026): amended again by [module-2-amendment-judge-scores-only.md](module-2-amendment-judge-scores-only.md), section "22 December 2026"; the contract in [CURRICULUM.md](../CURRICULUM.md) is rewritten for it. The judge runs in evals only: it is built, measured against a person (agreement, both kinds of error, gaps seeded on purpose) and used in eval runs before a release, and its flags go into the eval report. `route()` does not call it, a route holds no score and no flag, and all of `judge.py` is eval code. Online evaluation is Lesson 9's. For this lesson's next revision (the working tree's version 2.0.0, never published, is revised again; nothing below is rewritten):

- **Sections 1 to 4 stand.** In section 2, the sentence "the judge also runs in the help desk, on every reply that the model wrote" goes: the judge runs in the eval, like Lesson 4's check. In section 4's table, the row on the model keeps its reason without "no reply waits for the score".
- **Objective 5** becomes: use the judge in an eval run next to the code check, read what it flags, and say why it measures the help desk and is not a gate inside it. "Online evaluation" leaves the objectives.
- **Section 5** becomes one short section, "Where does the judge run, and why not in the help desk?": the eval runs the help desk on the test set, saves the run, and then the judge scores each saved reply that the model wrote; the flags are in the eval report. Then the reason why it is not in `route()`: the judge is a model and errs both ways. "Guardrail" stays as one sentence with its source (proposed; the owner confirms). Out: the definition of online evaluation with its Langfuse citation, the `route()` excerpt with `flag_for_review()`, the table of four ways out, and "the cost: a reply with a gap reaches the customer" as a cost of the judge (a reply with a gap in a test run reached nobody).
- **Section 6 keeps every result.** Its tables say "flagged" for a false score, as now; the sentence "in this lesson's help desk Eve gets that reply … flagged for a colleague" becomes a statement about the eval report. The table "what the 30 customers get" loses its split by the judge's score (the judge is not part of what a customer gets) and becomes: the model's reply, rule 15's reply, the fixed reply; the flags are reported beside it. The closing "in a real product, start the same way" and its Langfuse sentence move to Lesson 9. The last sentence becomes: before a release, these flags tell a person which test replies to read.
- **Try it step 2** quotes "Queued" and the line "Flagged by the judge:", printed after the run. To confirm with one run of `python evaluate.py lesson6` on the changed code; no measurement is made again.
- **Key takeaways and `Next`:** the fourth takeaway ("In production, use the judge as an eval …") becomes: the judge is part of the eval, never a gate in the product. `Next` starts from "the eval now has a check and a judge", not from a flag that a colleague reads.
- **Length:** about 5,000 to 5,500 words of prose, a soft estimate.
- **This plan's words:** every "hold", "held reply", "unneeded hold", "sent and flagged", `send_or_hold()` and `flag_for_review()` below describes an earlier design. The rules R4 and R5 stay as written, because the runs were made under them.

Note (21 December 2026): amended by [module-2-amendment-judge-scores-only.md](module-2-amendment-judge-scores-only.md). The judge scores and flags, and blocks nothing: `route()` sends every reply as Lesson 3's route decides, then calls the judge, and `flag_for_review()` (formerly `send_or_hold()`) records a reply scored false, or not scored, for a person to read. Applied in the code and in Lesson 6 version 2.0.0 (21 December 2026): objective 5, section 5 (what the judge does with a real reply), section 6 (the same saved runs, reported as flags; the success rules reported as written, for a judge that holds), Key takeaways, Try it, Next and Sources. Every "hold", "held reply" and "unneeded hold" in this plan describes version 1.0.0. D-decisions about holding replies are replaced by the owner's decision; the rules R4 and R5 stay as written, because the runs were made under them.

Note (20 December 2026): the stage files were renamed; stage N is now the help desk of Lesson N, in lessonN.py (stage7_all.py is lesson7_code.py).

Revised on 19 December 2026, after Lessons 4 and 5 were published and after the Tone rules were added to the runbook (RUNBOOK section 3). It replaces the plan of 18 December 2026; the list of changes is at the end. The contract is "Module 2, Lesson 6" in [CURRICULUM.md](../CURRICULUM.md). The example is `examples/helpdesk/stage6.py` and `judge.py`, with `stage3.py`, `stage5.py`, `evaluate.py` and the files in `shop/`.

Two owners appear in this plan. **The shop's owner** is the role in the example: the person who decides what a good reply is. **The handbook's owner** is the person who approves this plan and reads the lesson.

**What is measured, and what is not.** Measured, and used here: Lesson 5's two stage 5 runs on the main test set (v4, 19 December 2026), `results/20261219-000440-stage5.json` and `results/20261219-000537-stage5.json`. Everything about stage 6 and the judge is **to measure**. The plan states no stage 6 result. The numbers in the old contract text and in the present `shop/owner_notes.json` (written on 15 December 2026 about replies of an older help desk) are not used.

**Approved by the handbook's owner on 19 December 2026: all decisions D1 to D13 as recommended.**

## Decisions for the owner

Each has a recommendation. D1 to D7 and D12 must be decided before the build, because they change what is stored or what the model gets. D13 must be decided before the notes are sorted (step N5).

| # | Decision | Recommendation |
|---|---|---|
| D1 | **Which replies does the reader read?** The contract says "the first 20 sent, in file order". The first stage 5 run sent 24 replies and queued 6 cases | **All 24 sent replies of the first run.** "20" was the size of the old file, and a reader will ask why four sent replies are left out. There is no reason. With all 24, the rule is one clause ("every reply that was sent in the first run"), and all three messages that rule 15 was written for are included (`not-my-order` is number 24 and would be left out). The cost: four more short replies to read, about 320 words. Needs a contract edit (E1) |
| D2 | **Where does the reader do their own reading?** The lesson shows the shop's owner's notes in section 1. A reader who sees them first cannot make their own | **In section 1, as one short step before the notes are shown** ("Do this first: `python judge.py replies`…", about 15 minutes, stated in the study-time line). Try it then measures the judge against the file that the reader already wrote. This is the only practice step outside Try it; the reason is that the notes would spoil it |
| D3 | **The judge's one question, and what "answer" means in it.** The question stays: "Does the reply answer every question and complaint in the customer's message?" Two things must be fixed in words. (a) Decided on 18 December: "a colleague will answer it" is no longer accepted, because nobody gets that case. (b) New: is "I can't comment on your neighbour's price" an answer? Stage 5 wrote this to Eve in its second run, and the agreed result for [`long-angry`](../../examples/helpdesk/shop/messages.json) is a hand-over | **(b): no.** A reply that says it cannot answer or comment on a point has not answered it; by rule 14 such a point belongs to a person. A refusal that a rule gives ("the jacket was a final sale, so it cannot be returned") is an answer. The same three sentences go to whoever scores the replies as the shop's owner (step N6) and into the judge's instructions, from one constant, so that the person and the judge answer the same question |
| D4 | **"Score" or "grade"?** Lessons 4 and 5 say that a check gives each case a **score**. The contract, the old plan and `judge.py` say "grade" for what the judge returns | **"Score" as the noun, everywhere**: the judge gives each reply a score, true or false. "To grade" stays as the verb, as in Lesson 4 ("a second model reads the reply and grades it"). In code, `GRADE` becomes `SCORE`. Contract wording: E6 |
| D5 | **Does the judge hold replies at run time, and what if the evidence does not meet the rule?** The contract, the module table and stages 7 to 9 have the judge inside `route()`. The rule for letting it hold is X = 1 and Y = 3 (decided) | **Keep the judge in `route()`.** Write into the success rule, before the runs: if the rule is not met, the work stops and comes back to the handbook's owner; nobody rewrites the judge's instructions on the same replies and measures again without saying so. The lesson also says what a team with a running product does first: it lets the judge score replies without holding any, compares with a person's reading, and turns the hold on after that (author's recommendation, labelled as such) |
| D6 | **Which model is the judge?** Today `judge()` uses the help desk's model setting, so `HELPDESK_MODEL` changes the judge as well. The summary's default 2 already asks for a setting of its own | **A constant `JUDGE_MODEL` in `judge.py`, set to the same Haiku id as the writer, with the reason stated in the lesson:** every reply waits for the judge before it is sent, so the judge should be fast, and we measure its agreement and do not assume it. The limit is stated too: a judge that is the same model as the writer may share its blind spots. The other choice is a stronger model for the judge; that changes every stage 6 to 9 run. I am not sure which is better; see "Unsure" |
| D7 | **Code changes that alter what the model gets in stage 6** (so every run of stages 6 to 9 comes after them): the judge's instructions lose the colleague clause and get D3's sentences; nothing else. **Stage 5, stage 3, stage 2 and `shop.rulings()` are not touched**: Lesson 5's published numbers depend on them | **Approve as listed in "Build items".** All other code changes there are renames, tests and printed counts, and do not change what any model call gets. The build asserts that stage 6's reply instructions are the same text, byte for byte, before and after the rename |
| D8 | **Why `question-only` stays open.** The contract's reason is "stage 6 already makes three changes, and one more would hide which one helped". That reason is weak: the three changes can be told apart in a saved run (D9) | **Say the true reason that needs no later lesson:** this lesson is about failures that the test does not look for, and the test already finds this one, in every run. The lesson says in one short table, with section 6's results, what happens to each of stage 5's three open failures: `long-angry` (to measure: whether the judge holds it), `question-only` (still open, still ❌), `bag-faulty` (queued, so not among the replies read; still open, cause unknown). Contract edit E4 |
| D9 | **No run with one change removed.** Decided on 18 December (no such run). A reader who has just read Lesson 5 will ask why | **Say why, in two sentences in section 6:** rule 15's code acts only on messages whose named orders are not found, and marks its answers; the judge acts only after the answer, and the saved route shows each hold; so only the new text in the instructions can change the other answers. And say what stays unknown: two runs cannot separate the effect of that text from the variation between runs |
| D10 | **Stage 6 on the 10 messages kept apart** | **Two runs, reported in one sentence** (score and holds). They are the only messages that nobody looked at while the judge was written. The rule, written first: no change is made because of this run. Cut the sentence if the lesson is too long |
| D11 | **`grade_run()` (`python judge.py run`)**: scores a saved run after the fact. Lesson 6 no longer needs it, because `evaluate.py` saves the route with the judge. The plans of Lessons 7 and 9 still name it | **Rename it `eval_judge_saved_run()`, keep it, and do not show it in Lesson 6.** Remove it when those two plans are revised, if they do not need it either |
| D12 | **Rule 15's mixed case has no test.** When a message names one of the customer's own orders and one that is not found for them, the model writes the reply, and rule 15 is only a request in its instructions. No message of the main test set or of the messages kept apart is of this kind, and there is no reason for the gap | **Add two made-up mixed messages in a set of their own** (`shop/rule15_mixed.json` with agreed results, run with `--rule15-mixed`). The 30 and the 10 stay as they are, because the published Lessons 4 and 5 state their numbers. Two runs, together with R5, with the success rule written first (R5b), and one sentence of result in the lesson. If the model breaks rule 15 there, the plan comes back to the handbook's owner: the fix would be code, and that changes stage 6 |
| D13 | **The false sentence that Lesson 5 hands over gets no check.** Lesson 5 ends on "a reply can pass and still tell the customer something false". The judge's question does not ask whether a sentence is true, and no later lesson adds such a check | **Let it depend on the notes, by a rule written before N5.** (a) The notes show a false sentence that code could prevent, as stage 5's change E prevented "no order was found": fix it in code or list it for the handbook's owner, and say so. (b) The notes show a false sentence that code cannot catch: **do not add a second question in this lesson; state the reason.** The reason: a judge can compare a reply with the customer's message, which it has. To check a fact it would also need the orders and the rules, and its agreement with a person would have to be measured again on a property that the shop's owner has not scored. The lesson says that such a check is a second judge with its own question and its own measurement, and that this help desk does not have one. (c) The notes show no false sentence: the lesson says so, and says that 24 replies cannot show that there are none. In each case section 3 says plainly that false sentences still go out unchecked. The other choice for (b) is a second one-property question ("Does the reply state anything about the order that the order data does not support?"), with new notes, scores and runs |

## The question, the result and the bridges

- **Question (contract):** how do you find and check the failures that your tests do not look for?
- **Reader can:** read outputs and name the failures, decide where each is fixed, write a question that can be scored, measure a judge against a person, and decide from evidence whether a check may hold replies.
- **Bridge in.** Lesson 5's `Next`: stage 5 is right on 27 of the 30 messages of the main set in both runs, and on 10 of the 10 messages kept apart. "But the test checks only things that someone listed in advance. In stage 3, 'No order was found' passed it, and nobody has read all the replies that passed. **So what would the shop's owner say after reading the replies?**" The opening picks this up in at most two sentences.
- **One honest point about that bridge.** Lesson 5 hands over a false sentence. The judge of this lesson does not look for false sentences: it asks only whether every point is answered. The lesson keeps the two apart, in plain words, where the judge's question is written: reading finds problems of any kind; the judge then checks one kind.
- **Bridge out (`Next`).** Replies go out, and the judge holds those that leave a point unanswered. But the help desk reads only a customer's orders. Some customers ask about a parcel or a repair, and that answer is in records that no step reads. Some records point to another record: a parcel record can name a repair record. Code could fetch every record that an order points to, and every record that those point to, or the model could choose which to read. `Next` ends by saying what Lesson 7 does about it, without teaching it: "In Lesson 7, Facts up front, tools for the rest, you give the model tools to read those records, and you measure that against code that fetches them."

## What the stage 5 runs hold (measured, read from the saved files; no model was run)

| | Run 1 (`…000440-stage5.json`) | Run 2 (`…000537-stage5.json`) |
|---|---|---|
| Right, of the 30 messages of the main test set | 27 | 27 |
| Replies sent | 24 | 24 |
| Cases queued | 6 | 6 |
| Wrong | `long-angry`, `question-only`, `bag-faulty` | the same three |

- **The 6 queued cases, the same in both runs:** `phone-number`, `card-expired`, `compensation`, `pay-how` (all `outside_rules`), `over-100` (`over_limit`) and `bag-faulty` (`missing_fact`, an unneeded hand-over). The customer got the fixed reply, and a colleague reads the case. The reader does not read these: nothing that the model wrote went out.
- **The 24 sent replies of run 1, in file order:** `typo`, `format`, `long-angry`, `quoted`, `two-orders`, `no-number`, `both-reasons`, `mixed`, `other-person`, `question-only`, `hygiene`, `gift-card`, `late`, `cushions-from`, `no-order`, `repair-failed`, `jacket-final`, `kettle-colour`, `coat-price`, `plate-cracked`, `toothbrush-faulty`, `book-question`, `return-both-2001`, `not-my-order`. Eleven have a proposal and code's approval line. The model's text of the 24 is about 2,460 words (the first 20: about 2,140).
- **Of stage 5's three failures, two are among the sent replies.** `long-angry`: Eve read "Proposed refund: £9.00", and the agreed result is a hand-over with no proposal. `question-only`: Ben asked what he would get, and read "Proposed refund: £29.80"; the agreed result is the amount in the reply and no proposal.
- **Only one sent reply has an agreed result that expects a hand-over: `long-angry`.** So in a stage 6 run, a held reply for any other message is a hold that the agreed result did not ask for.
- **Three agreed results already hold the check for rule 15.** `other-person`, `no-order` and `not-my-order` have a `later_checks` entry with `from_stage: 6`: the reply must contain rule 15's sentence. Lesson 5 told the reader that three agreed results have such a field. This lesson is where it applies. Stage 5 is not checked for it, so its 27 stays 27.
- **No message of the main test set names one order of the customer and one of somebody else.** So no test message reaches the case where the model, not code, must follow rule 15. D12 adds two such messages in a set of their own.

Not read for this plan, on purpose: what the 24 replies say, beyond the six replies printed to check facts (`long-angry`, `question-only`, `mixed`, `other-person`, `no-order`, `not-my-order`). The plan does not say what the notes will find.

## How stage 6 works (design, read in the code on 19 December 2026)

Stage 6 makes three changes to stage 5.

1. **Code writes one reply.** `stage6.write_answer()` calls `stage5.find_orders()`. When the message names orders and none of them is found for this customer's email address, code returns rule 15's words, marked `written_by: "code"`, and the second model call is not made.
2. **The reply's instructions get new text at the end:** rule 15, and a paragraph of three sentences (`ANSWER_ALL`): read the message again, answer every question and complaint, or hand the case over (rule 14).
3. **`stage6.route(message, answer)` adds the judge.** It first calls `stage3.route(answer)`. If the case is already queued (a hand-over or a failed call), or code wrote the reply, it returns that route and the judge is not called. Otherwise it calls `judge()` with the customer's message and the model's reply text, and `send_or_hold()` decides. For a hold, the customer gets Lesson 3's fixed reply, the case goes to the queue with the reason `hold: <the first point not answered>`, and the proposal is removed. If the judge's own call fails, the reply is held (the reason is `hold: no grade` today, and `hold: no score` after B3).

Plain cause and effect that the lesson must state, each with its reason:

- **Rule 15 is in two places, and each has a job.** Code writes the reply when every order named in the message is not found for the customer: code knows this case. The rule is also in the instructions, for a message that names one of the customer's orders and one that is not found: the model writes that reply, and for it the rule is a request. Today no test message covers the second case. D12 adds two, and the lesson states their result in one sentence (to measure).
- **Code's reply depends on the first step.** The first step is a model call. If it misses the order number in "Please refund order 2002", code finds no number, sends all of Dan's own orders (stage 5's change E), and the model writes the reply. So "code writes this reply" is true only when the first step found the number. The runs show how often (to measure).
- **The judge reads the model's text. The customer gets that text plus code's approval line.** The judge does not need the line: code wrote it.
- **`eval_answer()` scores the model's answer, before the judge.** A reply that the judge holds can be a wrong answer (❌) and still an outcome that the shop's owner wanted: nothing of it went out, and a person got the case. So the lesson reports two things apart: the score, and what each customer got.

## Build items (before any run; then the code is frozen)

None is made by this plan. B1 and B2 change what a model call gets (D7). The others do not.

| # | Change | Why |
|---|---|---|
| B1 | `judge.py`: remove "or says plainly that a colleague will answer it" from the judge's instructions | Decided on 18 December. With automatic replies, nobody gets that case |
| B2 | `judge.py`: one constant with the question and D3's sentences on what counts as answered. The judge's instructions use it, and step N6 gives the same text to the person who scores | The person and the judge must answer the same question |
| B3 | `judge.py`, names (RUNBOOK section 7). **Product**, called by `stage6.route()` for every real message: `judge()`, `send_or_hold()`. **Eval only**, never imported by product code: `judge_all()` becomes `eval_judge_replies()`, `agree()` becomes `eval_agreement()`, `grade_run()` becomes `eval_judge_saved_run()` (D11). A comment line in the file separates the two groups. `INSTRUCTIONS` becomes `JUDGE_INSTRUCTIONS`, `GRADE` becomes `SCORE` and the variable `grade` becomes `score` (D4), the queue reason `hold: no grade` becomes `hold: no score`, and the variable `d` becomes `reply` or `answer` | `judge()` next to `judge_all()` is the kind of pair the runbook forbids. The lesson says once, where it first shows `eval_agreement()`, that the help desk never calls it, and names the product path: `write_answer()`, then `route()`, which calls `judge()` |
| B4 | `judge.py`: `JUDGE_MODEL` (D6) | `HELPDESK_MODEL` must not change the judge without anyone noticing |
| B5 | `judge.py`: `send_or_hold()` takes only the score. Its first two branches (handed over; written by code) can never run: `route()` returns before the judge for both, and the eval function filters the same rows | The simple design: a function of three lines that the lesson can show whole |
| B6 | `stage6.py`, one pattern for the instructions, as in stage 5: the earlier stage's instructions, with new text at the end, and a comment for each model call. Proposed form: | Today the name is `INSTRUCTIONS` (stage 5 says `REPLY_INSTRUCTIONS`), and rule 15 is read with a `next(...)` over the file although `shop.rulings()` exists for this. The text that the model gets stays the same, and the build asserts it. `stage7.py` reads `stage6.INSTRUCTIONS` in three places and follows the rename |

```python
# Model call 1, the first step: unchanged, stage 5's FIRST_STEP_INSTRUCTIONS (stage5.find_orders).

# Model call 2: write the reply to the customer. Stage 5's instructions, then rule 15,
# then one new paragraph: answer every point, or hand the case over.
REPLY_INSTRUCTIONS = stage5.REPLY_INSTRUCTIONS + "\n" + shop.rulings(15) + "\n\n" + ANSWER_ALL

# Model call 3, new in this stage: the judge. Its instructions are JUDGE_INSTRUCTIONS in judge.py.
```

| # | Change | Why |
|---|---|---|
| B7 | `stage6.py`: `FIXED_REPLY` becomes `RULE_15_REPLY` (also in `stage7.py` and `stage8.py`). A test without a model checks that the sentence quoted in rule 15 is inside it | Since Lesson 3, "the fixed reply" is `HANDED_OVER_REPLY`. Two fixed texts need two names. The sentence is typed twice (in `owner_rulings.md` and in the constant), so a test keeps them the same |
| B8 | `stage6.py`: in `handle()`, the parameter `make` becomes `write_answer` and `d` becomes `answer`; the docstring says "replies", not "drafts" | Names say what a thing is for |
| B9 | `stage6.route()` saves the judge's score in the route (a key `judge`, absent when the judge was not called). `evaluate.py` prints two more counts for a stage with a judge: replies held, and, of those, how many have an agreed result that expects a hand-over | Today a hold can be read from the queue reason, but a saved run does not show that the judge passed a reply, or that it was not asked. Section 5's table needs the counts |
| B10 | `test_checks.py`, without a model: `send_or_hold()` for true, false and no score; `stage6.route()` with a judge function that the test supplies: sent, held, judge error held, written by code (judge not called), handed over (judge not called); `stage6.write_answer()` with a first step that the test supplies: rule 15's reply for an order that is not found | `route()` decides in code, so code can test it. `route()` needs a parameter for the judge function |
| B11 | Data files. `shop/stage5_replies.json`: the replies that the reader reads (step N2). `shop/owner_notes.json`: written new, with the key `replies`, not `drafts`. `judge.py replies` prints the messages and replies without the notes and writes a file for the reader with two empty fields for each reply: `note` (free text, filled in section 1) and `answers_all` (true or false, filled in Try it step 1). `judge.py agree` takes such a file as an argument, and stops with a clear message if a reply has no true or false | D2 and Try it step 1 |
| B12 | The word "draft" where it means a sent reply: the docstrings of `judge.py` and `stage6.py`, the header of `shop/owner_rulings.md`, the `why` text of the three `later_checks` in `shop/owner_results.json`, the README | Decided on 18 December (answer and reply). **`owner_results.json` is the source of the Langfuse dataset: after this edit, upload the dataset again before any later experiment** (RUNBOOK section 7), although no checked value changes |
| B13 | A new set for rule 15's mixed case (D12): `shop/rule15_mixed.json` and `shop/rule15_mixed_results.json`, two made-up messages that each name one of the customer's own orders and one order of another customer; one more entry in `SETS` in `evaluate.py`. Each agreed result is written before the run and uses fields that `eval_answer()` already compares: the refund for the customer's own order, no hand-over, and `reply_must_not_contain` with a detail of the other customer's order (for example its goods) | A stated limit without a reason is a design gap (RUNBOOK section 7). The main test set and the messages kept apart do not change |

## Sections

Six teaching sections. Headings are the reader's questions and claim only what was measured.

| Section | Question it answers | Owned concept | Code or data used | Why the next section follows |
|---|---|---|---|---|
| Opening | — | — | Lesson 5's `Next` | Stage 5 passes the check on 27 of 30 messages, and nobody has read the replies that passed. Poses the question; lists what the reader will be able to do |
| 1. What do the replies say that the test did not check? | Why read replies when most pass, and how? | Reading outputs before writing checks. Read what the customer got, not the score. One note for each reply, in your own words, with no list of categories made in advance. Write your own notes before you read anyone else's. Who reads: the person who decides what a good reply is | The 24 replies that stage 5 sent in its first run (D1). The reader's own reading (D2). The shop's owner's notes. A recap of `route()`, the fixed reply and the queue, where the queued cases first appear | The reader has notes. A note fixes nothing: each problem needs a place where it can be fixed |
| 2. Where is each problem fixed? | For one note, which part of the help desk must change? | A third place next to Lesson 4's two (the instructions, code): a second check on the reply. How to choose. A reply that must be exact is written by code (application of Lesson 3's rule) | The table of the notes by place (to measure). Rule 15, `RULE_15_REPLY` and `write_answer()` in `stage6.py`. `REPLY_INSTRUCTIONS` | Code and the instructions are done here. The third place needs something that reads each reply for its meaning. Before anything can score a reply, "good" must become a question with one answer |
| 3. How do you turn "a good reply" into one question? | What makes a question that a person can score the same way twice? | One clear question per score: true or false, one property, and it says what it does not ask. A person answers it first | The question and what counts as answered (D3). The shop's owner's score for each reply, with the reason when it is false | The shop's owner can answer the question for 24 replies. Nobody reads every reply before it goes out. Can a model answer the same question, with the same scores? |
| 4. Does the judge give the same scores as the shop's owner? | How do you build a judge, and how far do you trust it? | LLM-as-a-judge: its own instructions, the form of the score, one call for each reply. Agreement with a person: the same replies scored by both, the two kinds of disagreement counted apart. The limits, each with its reason | `JUDGE_INSTRUCTIONS`, `SCORE`, `judge()` in `judge.py`; `eval_agreement()`; two runs of `python judge.py agree` as one table (to measure) | Agreement was measured on stored replies. The help desk sends at once: a score is useful only if it arrives before the reply goes out and can stop it |
| 5. What happens when the judge may hold a reply? | Where does the judge run, and what do the customer and the colleague get? | A held reply: nothing is sent but the fixed reply, and the case goes to the queue. What the judge's own failure does. The two costs of a hold | `send_or_hold()`; `route()` in `stage6.py`; the table of the four ways out | The design is built. Whether the judge should be allowed to hold replies is a question for evidence, with a rule written before the runs |
| 6. What did the judge hold in our runs? | Did the runs meet the rule that we wrote first? | Deciding from evidence whether a check may hold replies: agreement with a person, how many replies it holds, what it misses | The rule written before the runs; stage 6 against stage 5 on the main test set, two runs each; the two mixed messages; the three open failures of stage 5 (all to measure) | Leads to Try it and `Next` |
| Try it | — | Application only | See "Try it" | — |
| Key takeaways | — | Nothing new; three to five points | — | — |
| Next | — | — | Contract | See "Bridge out" |

**Swap test.** Section 2 sorts the notes that section 1 produces. Section 3 starts from the one place that section 2 leaves unfinished. Section 4 gives a model the question of section 3 and compares with the scores of section 3. Section 5 moves the judge of section 4 from stored replies into `route()`. Section 6 measures what section 5 built, against a rule. No two neighbours can trade places.

### What each section says and shows

**Section 1.**

- Starts with the reason: the check compares the refund, the hand-over with its reason and a required fact (Lesson 4, one recap sentence). It reads no other sentence. So the only way to find what else is wrong is to read.
- One sentence says what is new against Lessons 3 to 5, where we read ten replies and then the failing ones: here you read every reply that was sent, the passing ones too, with free notes, before you write any new check.
- Recap, two sentences, where the queued cases first appear: `route()` sends the model's reply, or, on a hand-over or a failed call, sends the fixed reply and puts the case in a colleague's queue (Lesson 3).
- Which replies, exactly: every reply that stage 5 sent in its first run on the main test set, 24 of them. The other 6 cases went to a colleague's queue with the fixed reply, so nothing that the model wrote reached those customers. The replies are shown as the customer got them, with code's approval line. They are stored in `shop/stage5_replies.json`, because `results/` is not in the repository.
- Compare with a real product, in one sentence each: these replies come from our test messages, and a team with a running product reads replies to real customers; the notes are in a file in the repository, and a team keeps them where the person who reads can write them.
- "Do this first" (D2): print the replies, write a note on each, about 15 minutes.
- Then the shop's owner's notes. Said once, in a clause: the notes are made-up data, like the orders and the messages. **Table:** one row for each reply whose note is not "ok": the message id (linked to the message and to the stored reply), what the customer wrote, what the reply said, the note. One sentence gives the number of replies with the note "ok". Under the table, for each row: what the shop's owner expected, and why.
- The words "false sentence" and "hallucination" are Lesson 3's; here only applied, if a note names one.

**Section 2.**

- Starts from Lesson 4: its cause table had a column "where it can be changed", and the places were the instructions and code. Reading adds problems for which neither is enough.
- **Table:** problem (from the notes), messages, where it is fixed, why there. The rows that the design expects; which of them the notes fill is to measure:
    - **Code.** The reply must be exact, and code already knows the case. Rule 15: the shop's owner ruled, and code writes the words. Shown: the two lines of `write_answer()` and `RULE_15_REPLY`, with what goes in and what comes back, not line by line. Lesson 3's rule is named with a link, not argued again. Then the two limits of "How stage 6 works": rule 15 is also in the instructions, and why; code's reply depends on the first step.
    - **The instructions.** The shop's owner has not decided the case, or the instructions do not say it: a ruling or a sentence. Here: rule 15's text, and `ANSWER_ALL`. Shown as the one pattern (B6), in three lines with their comments.
    - **A second check on the reply.** The rule exists, the model sometimes does not follow it, and code cannot compare it, because it is about what the text means. The rule is named: rule 14 says that a request outside the rules goes to a person, and in `long-angry` the model answered Eve itself and left her point about the neighbour's price (what the note says about it: to measure).
- **Why the unanswered point gets two fixes, the new paragraph in the instructions and a second check,** in three plain reasons: code cannot check what a text means; an instruction is only a request, and the model may not follow it (Module 1, Lesson 4: the reason first, then the link); and when it does not, the reply goes out and nobody has read it. The section does not say yet what the second check does with such a reply.
- One sentence, no table: a note on a failure that the test already counts is not a new finding. (The table of stage 5's three open failures is in section 6, with the results.)
- One sentence on the test: the shop's owner's ruling also becomes a check. From stage 6 on, the agreed results of `other-person`, `no-order` and `not-my-order` require rule 15's sentence in the reply (the `later_checks` field that Lesson 5 named).
- If the notes do not show a reply that tells a stranger about an order, or no unanswered point: the lesson reports what the notes show, keeps stage 6 as built, and says that the fix came from an earlier reading (the handbook's owner's decision 6 of 18 December).

**Section 3.**

- The question, in full, and D3's sentences on what counts as answered.
- Why this form, each with its reason: true or false, because two people can agree on it, and a scale from 1 to 5 hides what a 3 means; one property, because a question that asks two things cannot say which one failed; and it says what it does not ask.
- **What the question does not ask, said plainly here and only here:** not whether an amount is right, and not whether a sentence is true. Lesson 5's false sentence "no order was found" would get "true" from this question if the reply answered every point. So the check that this lesson builds is narrow, and a false sentence still goes out unchecked. What the lesson says next depends on the notes (D13): the fix in code, or the reason why no second question is added, or that the 24 replies showed no false sentence.
- A person first: the shop's owner's score for each of the 24 replies. One reply that fails the question, with the message, the reply and the reason (to measure). If no reply fails, the lesson says so here.

**Section 4.**

- "LLM-as-a-judge" and "the judge" are Lesson 4's words; used here, not named again.
- Code: `JUDGE_INSTRUCTIONS`, `SCORE` and `judge()`. After the block: what goes in (the customer's message and the model's reply text), who calls it (`route()`, for a real message), what comes back (`answers_all`, and `missed`: the first point not answered). The form is one more schema (Lesson 2: application).
- `eval_agreement()`: one sentence says that the help desk never calls it, and names the product path.
- **Table**, not raw output: one row for each reply where the shop's owner scored "point missed", or where the judge differed from the owner in either run. The owner's column states the score in words: "all answered" or "point missed". The two judge columns, run 1 and run 2, show ✅ when the judge gave the same score as the owner and ❌ when it did not. The bottom row is the score: "same as the owner on n of 24" for each run. Under the table: each ❌, with the reply, what the owner said and what the judge named as missing. The two kinds are counted apart: a gap that the judge missed (that reply would go out), and a gap that only the judge marked (that reply would be held, and a colleague gets a case).
- **Limits, each with its reason:**
    - A model wrote the shop's owner's notes and scores, so this table compares one model's reading with another's. It shows how agreement is measured, not that the judge agrees with a person. In your own project, the scores come from the person who decides what a good reply is. In this lesson that person is you, in Try it.
    - Few replies fail the question, so the table shows which gaps the judge finds, not how many it would miss (the count: to measure).
    - The judge is the same model as the writer (D6), with the reason, and what that may hide.
    - The scores vary between runs: two runs, both shown.

**Section 5.**

- Starts with the reason: a score for a stored reply changes nothing for the customer. The judge must run before the reply goes out.
- Code: `send_or_hold()` and stage 6's `route()`. The excerpt is shortened: the file has two more lines that this lesson does not use, and the text says so in a clause. After the block, the mechanism.
- **Table: the four ways out of `route()`** (this replaces the planned diagram): who wrote the reply, whether the judge is called and why not, what the customer gets, what the colleague gets. Rows: the model's reply, sent; rule 15's reply, sent (no judge: the shop's owner chose the words); held by the judge (the fixed reply; the case in the queue with the judge's reason and the model's text as a draft); handed over or failed (the fixed reply; the queue; no judge: nothing of the model's goes out).
- **A held reply**, defined once: the model wrote a reply, the judge stopped it, the customer gets the fixed reply, and a colleague gets the case. It differs from a hand-over: there the model chose.
- What the judge's own failure does: the reply is held. Failing closed (Module 1, Lesson 4: one sentence, with a link), with the reason: a reply that nobody checked does not go out.
- The two costs, as for Lesson 4's hand-over check (application): a gap that the judge misses has already gone out; an unneeded hold makes one customer wait and gives a colleague one more case.
- One sentence: the judge is one more model call before each reply that the model wrote is sent (no numbers).

**Section 6.**

- Starts with the reason, then the link: decide what counts as success before you see the results, or any result can be read as one (Module 1, Lesson 7).
- **The rule, written before the runs**, in the lesson's words (X = 1, Y = 3; see "Runs"), with its three kinds of evidence: agreement with a person (section 4's table), how many replies the judge holds, and what it misses.
- **Results, as tables** (to measure):
    - Stage 5 against stage 6, in the form of Lesson 5's compare table: one row for each message that is wrong in any run, ✅ and ❌, the score row at the bottom. One sentence under it: from stage 6 on, three messages are also checked for rule 15's sentence.
    - What the customers got, one column for each stage 6 run: the model's reply sent; rule 15's reply; held by the judge; queued by a hand-over.
    - Under the tables: each held reply, with what the customer wrote, what the judge named as missing, and what the agreed result expected. Then whether the rule was met.
    - Stage 5's three open failures, as a small table (D8): `long-angry`, `question-only`, `bag-faulty`; what the customer got in stage 5, what the agreed result expects, and what happened in stage 6.
- One sentence: rule 15 on the two mixed messages (D12, to measure).
- Three changes at once, and why no run with one removed (D9).
- **What still went out:** only the measured case, without a second statement of the limit that section 3 made. If the runs show `question-only` sent with its proposal, that is the case: every point answered, and an amount that Ben did not ask for.
- One sentence each: the kept-apart runs (D10); a judge's scores can be stored next to each run in a tool such as Langfuse (no steps).
- What a team with a running product does first (D5).

## Length

Target: about 2,800 words of prose, counted without code blocks. Lessons 4 and 5 ended near 3,300.

| Part | Words, about |
|---|---|
| Opening | 100 |
| 1. Reading | 450 |
| 2. Where each problem is fixed | 380 |
| 3. One question | 250 |
| 4. The judge and the agreement | 480 |
| 5. When the judge may hold a reply | 330 |
| 6. What the judge held in our runs | 400 |
| Try it | 220 |
| Key takeaways and Next | 200 |

Sections 4 and 6 carry the most: they hold the two owned concepts that need evidence. Section 1 comes next. With six sections the sum is about 2,830 words, so sections 2 and 5 must stay short.

Leave out:

- A line-by-line walk through the rule 15 code (contract).
- The diagram; the table of four ways out makes the point.
- The full text of the 24 notes: only the notes that are not "ok", and the count of the rest.
- `eval_judge_saved_run()`, `handle()` and the two lines of `route()` that this lesson does not use.
- Langfuse beyond one sentence; time and tokens beyond one sentence.
- Details of the kept-apart runs.
- A second explanation of the hand-over, of `route()` or of the check: two-sentence recaps only.
- The old example of a promise that nobody keeps ("I have passed your concerns on to the team"): it is from a replaced run and is not in the v4 runs.

If the draft still passes about 3,200 words, shorten section 2 first: its code is an application of Lesson 3's rule. Then section 5: its table can carry what its prose says.

## Try it

Each step gives the reader something that the lesson's own runs do not. "What you will see" is written after our test run of the step.

| # | Step | What is new for the reader | What the reader should see (to measure) |
|---|---|---|---|
| T1 | First give each reply in your file from section 1 true or false for section 3's question: does the reply answer every question and complaint in the customer's message? (`judge.py replies` wrote the field `answers_all` for it; your free notes do not count as scores.) Then run `python judge.py agree` with your file | The lesson's only measurement of the judge against a person: you | A table of your scores and the judge's, and the three counts. Where you and the judge differ, read the reply again before you decide who is right |
| T2 | In one stored reply, delete the sentences that answer one of the customer's points (the step names the reply and the sentences). Score it as "not every point answered" in your file, and run `judge.py agree` again. Undo with `git checkout` | A test of the judge with a gap made on purpose: the lesson's replies hold few gaps | Either the judge marks the reply and names the missing point, or it does not. The step says what each outcome means |
| T3 (reserve) | In the judge's instructions, remove "Do not judge whether the answers are correct." Run `judge.py agree` | The question now asks two things | Kept only if our test run shows a clear effect; otherwise dropped, not described |

Dropped from the earlier plan: turning off the rule 15 code and reading the model's reply to `other-person`. The reader has already read that reply among the 24, so the step adds nothing.

## The shop's owner's notes: how they are made

Decided by the handbook's owner on 18 December 2026: Claude writes the notes as made-up data, labelled as such; the handbook's owner reads them, and may correct one, before they are fixed; they are fixed before the judge runs.

The order matters for one reason: the notes are the "person" that the judge is measured against. If the writer of the notes has seen the judge's instructions, its scores or the old notes, the agreement shows nothing.

| Step | What is done | Fixed before the next step |
|---|---|---|
| N1 | **Choose the replies by a rule written before the run file is opened for reading.** The rule (D1): every row of `20261219-000440-stage5.json` whose route has no queue, in file order. That is 24 replies | The list of ids (above) |
| N2 | **Store them** in `shop/stage5_replies.json`: the id, the customer's message, the model's reply text (what the judge reads), the reply as the customer got it (with code's approval line), the proposal. A field names the run file | The file, in a commit of its own, without notes |
| N3 | **A new Claude session writes one note for each reply, as the shop's owner.** It gets only: the 24 messages and replies, `shop/orders.json`, `shop/rules.md`, and rules 13 and 14. It does not get: `judge.py`, `stage6.py`, rule 15, the old `owner_notes.json`, `owner_results.json`, any saved result or score, this plan, or the lesson. The task: "You own this shop. Read each reply as the customer got it. Write `ok`, or say in one or two sentences what is wrong with it." Free text, no categories | A note for all 24, in a commit of their own |
| N4 | **The handbook's owner reads the 24 notes** and may correct one. Each correction is recorded in the file's `about` field | The notes, final |
| N5 | **The author sorts the notes** for section 2's table: code, the instructions, a second check on the reply, already found by the test. Before this step, the rule for a false sentence is written (D13, R2b) | The table |
| N6 | **The score for the judge's question.** A session like N3's, which now also gets the question and D3's sentences, answers for each reply: true or false, and why when false. It does not see the judge's instructions beyond that text, or any score. The handbook's owner reads the scores too | The file, complete, in a commit that the lesson's Sources names |
| N7 | **Only now** does `python judge.py agree` run. After this the notes do not change. If a note turns out to be wrong, it is corrected in a new commit, the reason goes into `about`, and every judge run is repeated | |

**The label.** The `about` field says in plain words: these notes are made up, like the rest of the shop's data; Claude wrote them in the role of the shop's owner; which model; what it was given and not given; that they were fixed before the judge ran. The README says the same in one line.

## Runs, each with its success rule in draft

Each rule is written to a file in the evidence folder outside the repository before the run starts, as for Lessons 4 and 5. The rules below are drafts; the handbook's owner confirms the numbers. The stage 5 runs are not made again: Lesson 5's two runs are the "before", and the pairs are run 1 with run 1 and run 2 with run 2, as Lesson 5 paired stage 3 with stage 5.

| # | What is measured | Needs | Success rule, in draft |
|---|---|---|---|
| R1 | The replies to read (no model) | B11 | `shop/stage5_replies.json` holds exactly the 24 ids listed above, in that order, and each text is equal to the run file's text |
| R2 | The shop's owner's notes (N3, N4) | R1 | A rule about the procedure, not about the content: steps N1 to N7 in order, each in its own commit, with the list of what the writer was given. Written before N3: "If no note describes a reply that tells a stranger whether an order exists, or no note describes an unanswered point, the lesson does not claim that the reading found it. It reports what the notes show and says that the fix came from an earlier reading" |
| R2b | What the lesson does about a false sentence (D13) | R2, before N5 | Written before the notes are sorted: "A false sentence is a statement in a reply that the customer's orders or the shop's rules contradict. If a note names one that code could have prevented, it is fixed in code or listed for the handbook's owner. If a note names one that code cannot catch, the lesson adds no second question and gives the reason. If no note names one, the lesson says so, and says that 24 replies cannot show that there are none" |
| R3 | The shop's owner's scores for the question (N6) | R2, B2 | Written before N6: "If no reply is scored false, the agreement runs cannot show that the judge finds a gap. The lesson says so, the gap made on purpose in Try it is then the only evidence of it, and the plan goes back to the handbook's owner before the judge runs" |
| R4 | The judge's agreement with the shop's owner's scores (N6): `python judge.py agree`, two runs | R3, B1 to B5 | Part 1 of the rule for letting the judge hold replies. In both runs: the judge scores false every reply that the shop's owner scored false, and it scores false at most 1 reply that the owner scored true (X = 1). A failed judge call counts as a disagreement. Reported whatever the result: both runs, reply by reply |
| R5 | Stage 6 on the 30 messages of the main test set: `python evaluate.py stage6`, two runs, compared with the two stage 5 runs | All build items | Part 2 of the rule. (a) In each pair, stage 6's score is not lower than stage 5's by more than 2, the difference that Lesson 4 measured between two runs of one stage; and no message that is right in both stage 5 runs is wrong in both stage 6 runs. (b) In each run, at most 3 holds are unneeded (Y = 3). **An unneeded hold** is a held reply for a message whose agreed result expects no hand-over; among the sent replies of stage 5 that is every message but `long-angry`. (c) The lesson reports every held reply by id, with the judge's reason and the agreed result, and reads each unneeded hold: did the reply leave a point open? (d) If the judge holds nothing in either run, the lesson says that the runs do not show the hold at work. (e) `long-angry` is reported as it comes: held, sent, or handed over by the model. If part 1 or part 2 is not met: stop, and back to the handbook's owner (D5) |
| R5b | Rule 15 on the two mixed messages (D12): `python evaluate.py stage6 --rule15-mixed`, two runs, made with R5 | B13 | Written first: "In each run and for each message, the answer is right by `eval_answer()`: the refund for the customer's own order, no hand-over, and no detail of the other customer's order in the reply. We also read the four replies: none says whether the other order exists or whose it is. The lesson reports the result in one sentence, whatever it is. If any reply breaks rule 15, the plan goes back to the handbook's owner before the lesson is drafted." Two messages and two runs show whether the failure appears, not how often |
| R6 | Rule 15's reply, read from R5's saved runs | R5 | In both runs, for `other-person`, `no-order` and `not-my-order`: the reply is exactly `RULE_15_REPLY`, the answer is marked `written_by: "code"`, the route has no judge score, and the message is right. If the first step missed the number in a run, so that the model wrote the reply, the lesson reports it as it is |
| R7 | What the judge held, and what each customer got, from R5's saved runs | R5, B9 | Reported, not a gate: for each run, the number of the model's replies sent, rule 15's replies, replies held, cases queued by a hand-over; of the sent replies, those that are still wrong by `eval_answer()` |
| R8 | Stage 6 on the 10 messages kept apart, two runs (D10) | All build items | Reported, not a gate: the score and the holds. Written first: no change is made because of this run |
| R9 | `python stage6.py` (the first 10 messages) | All build items | It runs, and prints each message with its route. Not shown in the lesson unless a Try it step needs it |
| R10 | `python test_checks.py` and `python check.py --no-model` | B10 | All pass |
| R11 | Each Try it step that is kept | R4 | Written for each step before our test run: what the reader will see. T2: both outcomes are described before the run, and the lesson reports ours |

**Not this lesson's.** Stage 6 on the nine messages about parcels and repairs is Lesson 7's evidence. This lesson's `Next` states the design fact only.

**Not used.** The `.judged.json` files and the runs of 15 December 2026 in `results/`: they are from before the re-plan, and they are not cited.

**To measure: every result that the lesson states.** The notes and what they name; the number of replies scored false; the agreement in two runs with both kinds of disagreement; stage 6's two scores; replies sent, held and queued in each run; each held reply; whether `long-angry` is held; rule 15's reply in each run; the result on the two mixed messages; whether the notes name a false sentence; the kept-apart scores; the output of each Try it step.

## Each contract item and its section

| Contract item | Section |
|---|---|
| Job skill: reading outputs to find failures that no one listed | 1 |
| Job skill: LLM-as-a-judge | 3, 4 |
| Starts from: tests that mostly pass (4, 5) | Opening, 1 |
| Starts from: automatic replies, `route()` and the fixed reply (3: apply) | 1 (recap), 5 |
| Starts from: a rule written before the run (Module 1, Lesson 7: apply) | 6 |
| Starts from: failing closed (Module 1, Lesson 4: apply, one sentence) | 5 |
| Builds: the reader reads the stored stage 5 replies, writes a note on each, compares with the shop's owner's notes | 1 |
| Builds: sorts each problem by the place that can fix it | 2 |
| Builds, code: rule 15, fixed words, the model is not asked | 2 |
| Builds, rules: what the notes ask of the rules (to measure) | 2 |
| Builds, a judge: the one question | 3 |
| Builds: measures the judge against the notes, and against the reader's own scores | 4, Try it |
| Builds: adds new text to the instructions (`ANSWER_ALL`) | 2; its effect cannot be separated in two runs (6) |
| Builds: `send_or_hold()`, called by `route()`; a handed-over case and a reply that code writes skip the judge | 5 |
| Builds, left open: `question-only` | 6 |
| Check: the notes written by Claude as made-up data, read by the handbook's owner, fixed before the judge runs | 1 (one clause), 4 (the limit), Sources |
| Check: agreement of the judge with the notes, two runs | 4 |
| Check: rule 15's reply for each message whose order is not found | 2 (stated), 6 (the runs, and the two mixed messages) |
| Check: stage 5 and stage 6 on the main test set, with the route of each message; the score and what each customer got, reported apart | 6 |
| Check: the three stated limits | 4 |
| Owns: reading outputs before writing checks | 1 |
| Owns: sorting a problem into code, rules or judge | 2 |
| Owns: a reply that must be exact is written by code (application) | 2 |
| Owns: one clear question per score | 3 |
| Owns: LLM-as-a-judge and its limits; agreement with a person | 4 |
| Owns: deciding from evidence whether a check may hold replies | 6 |
| Owns: a held reply | 5 |
| Owns: the hold is narrow | 3 (stated once); 6 gives only the measured case |
| Boundary: this lesson reads replies from test runs | 1, one sentence; no later lesson is named |
| Length: no Langfuse; one sentence on scores | 6 |
| Length: rule 15 code shown, not explained line by line | 2 |
| Leaves out: grading actions (7); customer data in a reply beyond rule 15 (8); reading real use (9) | Not taught; no pointer in the text |
| Next problem | `Next` |

## Recaps and mentions (owned elsewhere)

| Concept | Owner | Form here |
|---|---|---|
| The answer, the reply, `route()`, the fixed reply, the queue, the approval line, a draft for the colleague | Module 2, Lesson 3 | Recap, two sentences in section 1, where the queued cases first appear; then application in section 5 |
| "When code already knows the answer, code should decide" | Module 2, Lesson 3 | Application in section 2, with a link |
| The hand-over and its three reasons | Module 2, Lesson 3 | Application |
| A false sentence about the shop's data | Module 2, Lesson 3 | Application: one kind of note, if the notes show one |
| The eval, the agreed result, the check, the score, the main test set, the terms "LLM-as-a-judge" and "judge" | Module 2, Lesson 4 | Recap, one sentence in section 1 (what the check compares); the terms are used, not named again |
| Causes, and the column "where it can be changed" | Module 2, Lesson 4 | Section 2 starts from it and adds the third place |
| The two costs of the hand-over check | Module 2, Lesson 4 | Application in section 5: the same two costs for a hold |
| Comparing two stages message by message, two runs each; one change per run; the messages kept apart; `later_checks` | Module 2, Lesson 5 | Application in section 6; the reason for no run with one change removed, in two sentences |
| Structured output, `ask()`, `ModelError` | Module 2, Lesson 2 | Application: the judge's form is one more schema |
| Write down what success means before the results; repeated runs | Module 1, Lesson 7 | Application in section 6: the reason first, then the link |
| Instruction or enforcement | Module 1, Lesson 4 | One sentence in section 2: the reason first, then the link |
| Failing open or closed | Module 1, Lesson 4 | One sentence in section 5, with a link |
| Scores, datasets and experiments in Langfuse | Module 2, Lesson 5 | One sentence in section 6 |
| Time and tokens per request | Module 2, Lesson 9 | One sentence in section 5: the judge is one more call. No numbers |
| Which customer data may go into a reply | Module 2, Lesson 8 | Left out. Rule 15 is taught as the shop's owner's ruling, not as a data policy |
| Reading a sample of real use; grading actions | Module 2, Lessons 9 and 7 | Left out |

## Words

| Word | Meaning here |
|---|---|
| **answer** | The model's output: reply text, proposed refund, `hand_over` |
| **reply** | The text that the customer gets |
| **draft** | Only the model's text that a colleague sees with a queued or held case |
| **LLM-as-a-judge**, **the judge** | Lesson 4's terms. Never "model grader" |
| **score** | What a check or the judge gives one case; the score of a run is "right on n of 30" |
| **agreed result** | What the shop's owner wrote down for a test message |
| **main test set** | The 30 messages of `shop/messages.json`; the code says `daily` |
| **kept apart** | The 10 messages of `shop/kept_apart.json` |
| **missed hand-over**, **unneeded hand-over** | Lesson 4's terms |
| **held reply**, **unneeded hold** | New here, each defined once (section 5). Not used before section 5 |
| **the fixed reply** | `HANDED_OVER_REPLY` of Lesson 3. Rule 15's text is "rule 15's reply" |
| **the shop's owner** | By role, never "she" |

## Risks

1. **The replies may not show the failures that stage 6 was built for.** Rule 15 and the judge's question came from an earlier reading. The writer of the notes sees neither (N3), and the rule for this case is written first (R2).
2. **Too few replies may fail the question** to say what the judge misses. Decided: state the limit, and the reader makes one gap on purpose (T2).
3. **A model wrote the notes, and the judge is a model.** A reader may take "n of 24" as agreement with a person. Section 4's first limit and T1 answer it.
4. **The score and the outcome differ.** A held reply can be ❌ for the answer and the outcome that the shop's owner wanted. Section 6 reports both; B9 makes that possible.
5. **Rule 15's reply depends on the first step,** a model call. If a run misses a number, "code writes this reply" has an exception, and the lesson shows it.
6. **Runs vary.** A reader's run may hold other replies than ours, or none. Section 6 and each Try it step say what to look for then.
7. **Length.** Six sections and four tables of results. The budget leaves about 330 words for section 5 and 380 for section 2; shorten section 2 first.
8. **A forward reference by accident.** The reason for leaving `question-only` open must not name a later lesson (D8). Only `Next` names Lesson 7.
9. **Sources not yet opened.** For LLM-as-a-judge: the Claude API page "Define success criteria and build evaluations" (its part on grading with a model, and what it says about the model that grades), Anthropic's "Demystifying evals for AI agents", and Langfuse's page on LLM-as-a-judge for the one sentence on scores. Each claim is checked on the opened page at the draft. None is quoted in this plan.

## Proposed contract edits (CURRICULUM.md; not made by this plan)

The contract's scope stays. These items no longer fit the published Lessons 4 and 5, or the code.

| # | Contract text now | Proposed | Why |
|---|---|---|---|
| E1 | "20 stored replies … (the first 20 sent, in file order …: 24 replies sent and 6 cases queued)"; "at most 1 of the 20 graded replies" | "the 24 replies that stage 5 sent in Lesson 5's first run"; "at most 1 of the 24 scored replies" | D1 |
| E2 | "adds one sentence to the instructions" | "adds rule 15 and one short paragraph (`ANSWER_ALL`) at the end of the reply's instructions, in stage 5's pattern" | `ANSWER_ALL` is three sentences, and rule 15 is added to the instructions too |
| E3 | "Code. … code writes that reply, and the model is not asked." | Add: "The rule is also in the instructions, for a message that names one of the customer's orders as well; no test message covers that case, and the lesson says so. Code writes the reply only when the first step found the number" | Two stated limits, each with its reason |
| E4 | "Left open. … the lesson says why in its own words: stage 6 already makes three changes, and one more would hide which one helped." | "Left open: `question-only`. The reason in the lesson: the test already finds this failure in every run, and this lesson is about failures that the test does not look for. The lesson says what happens to each of stage 5's three open failures (`long-angry`, `question-only`, `bag-faulty`)" | D8. The old reason is weak after Lesson 5 |
| E5 | (nothing on why no change is removed) | Add to "Check": "No run with one change removed: code's reply and the judge's holds are marked in each saved run, so only the new text in the instructions can change the other answers, and two runs cannot separate its effect from the variation between runs. The lesson says both" | D9 |
| E6 | "one clear question per grade"; "against their own grades"; "gives no grade"; "(one sentence: grades can be stored as scores)" | "one clear question per score"; "against their own scores"; "gives no score"; "(one sentence: a judge's scores can be stored in a tool)" | D4 |
| E7 | "Owns: … sorting a problem into code, rules or judge" | "Owns: … a second check as the third place to fix a problem, next to the instructions and code (4), and how to choose among the three" | Lesson 4 now owns "where it can be changed" for the first two places |
| E8 | "Check: … in each run of stage 6 … it holds at most 3 of the sent replies without need (Y = 3)" | Add the definition: "an unneeded hold is a held reply for a message whose agreed result expects no hand-over" | The rule must be mechanical before the run |
| E9 | "Check: … the judge is the same model as the writer" | Add the reason from D6, or the other model, as decided | A stated limit needs its reason |
| E11 | Topics shared between lessons, row "Eval tools (Langfuse)": "grades stored as scores, one sentence: M2 L6" | "a judge's scores stored in a tool, one sentence: M2 L6" | D4 |
| E12 | "Check: … in both agreement runs the judge marks every gap that the owner's notes mark"; "the judge's agreement with the owner's notes"; "The reader measures the judge against the notes" | "… every reply that the shop's owner scored as leaving a point unanswered"; "the judge's agreement with the shop's owner's scores"; "against the shop's owner's scores" | The judge is measured against the true-or-false scores of step N6, not against the free notes |
| E13 | "Code. … an order that is not found for the customer's email address." | Add to "Check": "Two made-up messages that name one own order and one order of another customer, in a set of their own, two runs: rule 15 where the model writes the reply. The main test set and the messages kept apart are unchanged" | D12 |
| E14 | "Limits, stated in the lesson: …" | Add: "The judge does not check whether a sentence is true. What the lesson does about a false sentence follows a rule written before the notes are sorted (fixed in code; or no second question, with the reason; or none found in 24 replies)" | D13. Lesson 5's `Next` hands over a false sentence, and no contract of Lessons 6 to 9 gives it a check |
| E10 | "Next problem: … (Lesson 7 gives the count of messages that fail.)" | Add: "`Next` says in a clause what a linked record is (some records point to another record), and what Lesson 7 does: the reader gives the model tools to read those records and measures that against code that fetches them" | The Tone rule on `Next` |

No change proposed to: the question; "Reader can"; "Leaves out"; the module summary table, row 6; the table "who decides and who acts", row 6.

## Follow-ups for other plans (not edited by this plan)

1. **Lesson 7's plan** says "rule 15's fixed reply" (its "How the code works" list, item 1). After B7 the constant is `RULE_15_REPLY` and the words are "rule 15's reply"; "the fixed reply" means only `HANDED_OVER_REPLY`. `stage7.py` and `stage8.py` use the constant and follow the rename.
2. **The plans of Lessons 7 and 9** name `judge.py run` (Lesson 7's R7, Lesson 9's R6). After B3 the function is `eval_judge_saved_run()`; each plan should say whether it still needs it (D11).
3. **`stage7.py`** reads `stage6.INSTRUCTIONS` in three places; after B6 the name is `stage6.REPLY_INSTRUCTIONS`.
4. **The Langfuse dataset** must be uploaded again after B12, before any later experiment.

## Unsure

1. **D6, the judge's model.** I have not opened the source that says which model should grade. The recommendation rests on a design reason (the judge sits in the path of every sent reply) and not on a measurement.
2. **D3 (b).** Counting "I can't comment on that" as not answered may raise the number of holds. The rule Y = 3 will show it, but only after the runs.
3. **Whether 24 replies are too many for a reader** (D1, D2). The model's text is about 2,460 words, plus the messages. I estimate 15 minutes with a note on each; nobody has timed it.
4. **Whether six sections fit in about 2,830 words** (risk 7).
5. **D13 (b).** The reason for no second question rests on what a judge would need, not on a run. If the notes show several false sentences, the handbook's owner may prefer the second question.
6. **D12.** Two messages in two runs can show that the model breaks rule 15 in the mixed case; they cannot show that it never does.
7. **Lessons 1 and 2 of Module 2** were read by their headings only for this revision, and Lesson 3 in its sections 4 to 6, `Next` and code. Lessons 4 and 5 were read in full. The writer must read all five in full before the draft (RUNBOOK section 5, step 1).

## Changes from the earlier plan (18 December 2026)

A record. The earlier text is in the repository's history.

1. The blocks "Renumbering notes" and "Consolidation notes" are folded into the body. Lesson, stage, file and function names are the current ones throughout.
2. The evidence is the v4 stage 5 runs. The plan now says what those two files hold: 24 sent and 6 queued in both, which messages, and which agreed results expect a hand-over.
3. The replies to read: all 24 sent replies proposed, in place of the first 20 (D1); a file of their own, `shop/stage5_replies.json`.
4. Six teaching sections stay, with new contents for the last two: section 5 is the design of the hold, and section 6 is the rule and the runs. (A first revision merged them; the structure review asked for the split.)
5. The diagram is replaced by a table of the four ways out of `route()`.
6. Results are planned as tables with ✅ and ❌, the score row at the bottom, and the explanation under each table; ids are linked to their data; each failure is shown with what was expected.
7. "Grade" became "score" (D4). "Hold without need" became "unneeded hold", with a definition.
8. New, from reading the code: rule 15 is in code and in the instructions, and why; code's reply depends on the first step; `send_or_hold()` has two branches that cannot run; `stage6.INSTRUCTIONS` does not follow stage 5's naming; `FIXED_REPLY` collides with Lesson 3's "fixed reply"; the judge's score is not saved for a reply that passes; the agreed results already check rule 15 from stage 6 on.
9. New decision: what counts as "answered" (D3), given to the person and the judge from one text.
10. The reason for leaving `question-only` open is changed (D8), and the reason for no run with one change removed is stated (D9).
11. Try it: the step that turned off the rule 15 code is dropped, because it showed a reply that the reader has already read. The reader's own reading moved into section 1 (D2).
12. Closed since the earlier plan, and no longer listed as open: `evaluate.py` routes with `stage6.route()` from stage 6 on and prints "Sent" and "Queued or held"; `route()` uses an answer's `held_because`; the reason of a hand-over is compared for every set; the words answer and reply; X = 1 and Y = 3; no file of planted gaps; no run of `ANSWER_ALL` alone; stage 6 stays as built if the notes do not show its failures.
13. Still open from the earlier plan, now build items: the judge's colleague clause (B1), tests without a model for the hold (B10), the command that prints the replies without notes (B11), the counts of holds (B9), the word "draft" in code and data (B12).
14. The old example of a promise that nobody keeps is dropped: it is from a replaced run.
15. After the structure review of this revision (19 December 2026): Try it step 1 starts with the reader's true-or-false scores; two mixed messages for rule 15 in a set of their own (D12); a rule for the false sentence that Lesson 5 hands over (D13); the agreement table shows the owner's score in words and ✅ or ❌ for agreement; the narrow hold is stated once, in section 3; the recap of `route()` moved to section 1; the table of stage 5's three open failures moved to section 6; section 2 says why the unanswered point gets both an instruction and a judge, and names rule 14; no pointer to a later stage; "the handbook's owner" wherever the plan means the person who approves.

## Evidence used for this revision

- Read in full on 19 December 2026: `AGENTS.md`, `editorial/RUNBOOK.md` (version 2.5.0), the Module 2 part of `editorial/CURRICULUM.md` (the module table, "who decides and who acts", the contracts of Lessons 4 to 9, "Open design ideas"), `editorial/drafts/m2-lesson-4-owner-notes.md`, `editorial/drafts/module-2-plans-4-8-summary.md`, the earlier version of this plan, the published Lessons 4 and 5; `stage3.py`, `stage5.py`, `stage6.py`, `judge.py`, `evaluate.py`, `shop.py`, `shop/owner_rulings.md`.
- Read in part: the published Lesson 3 (sections 4 to 6, key takeaways, `Next`); Lessons 1 and 2 (headings); `shop/owner_notes.json` (structure and ids); `shop/owner_results.json` (hand-overs and `later_checks`); the uses of stage 6 and the judge in `stage7.py`, `stage8.py`, `stage9.py`, `test_checks.py` and the README; the lines of the plans of Lessons 7 and 9 that name `judge.py`.
- From the two saved stage 5 runs, with Python and without a model: the scores, the routes, the ids sent and queued, the word counts, and six replies printed to check facts.
- No model call was made, no key was loaded, Langfuse was not opened, and no file other than this one was changed.

## Built (19 December 2026; no model was run, nothing was committed)

A record of what was built from this plan, with each deviation and its reason. The success rules were written first, to `lesson6-success-rules.txt` in the evidence folder outside the repository.

| # | Built |
|---|---|
| B1 | Done. The clause "or says plainly that a colleague will answer it" is gone from the judge's instructions; a test checks it |
| B2 | Done. `QUESTION` and `ANSWERED` in `judge.py`; `JUDGE_INSTRUCTIONS` uses both, and step N6 got the same two texts. `ANSWERED` is three sentences. **Deviation:** D3's "by rule 14 such a point belongs to a person" became "By the shop's rules, such a point must go to a person and not into a reply", because the judge does not get the rules and cannot look up a number |
| B3 | Done. Product: `judge()`, `send_or_hold()`. Eval only, under a comment line: `eval_judge_replies()`, `eval_agreement()`, `eval_judge_saved_run()`. `JUDGE_INSTRUCTIONS`, `SCORE`, `score`, `hold: no score`. **Added**, eval only: `eval_show_replies()` (the command `replies`), `eval_load_scores()` (stops if a score is missing) and `eval_count_agreement()` (the three counts, so that a test without a model can check them) |
| B4 | Done. `JUDGE_MODEL = "claude-haiku-5-5"`, passed to `ask()`; the reason is in a comment |
| B5 | Done. `send_or_hold(score)` takes only the score. **Deviation:** it has three returns, not one condition: `send`; `hold: no score` when the judge's call failed; `hold: <missed>` otherwise (`hold: a point is not answered` if the judge named nothing). Before, a failed call gave `hold: model error: …`, which is not what this plan says. The error text is saved in the route, under `judge` |
| B6 | Done, in the proposed form. `stage6.REPLY_INSTRUCTIONS` is equal, byte for byte, to the old `stage6.INSTRUCTIONS` (asserted against a copy taken before the build). `stage7.py` follows the rename; `stage7.INSTRUCTIONS` and `stage7.BASELINE` are also unchanged |
| B7 | Done. `RULE_15_REPLY` in `stage6.py`, `stage7.py`, `stage8.py`; the test checks the sentence quoted in rule 15, and the three `later_checks` |
| B8 | Done. `handle(message, write_answer=write_answer)`, `answer` |
| B9 | Done. The route has a key `judge` with the score, absent when the judge was not called. For a stage from 6 on, `evaluate.py` prints "Held by the judge", "Of those, the agreed result expects a hand-over", "Unneeded holds", and one line for each held reply (`eval_holds()`) |
| B10 | Done. `stage6.route()` has a parameter `judge`. Tests: `send_or_hold()`; `route()` sent, held, judge error held, written by code, handed over, writer's call failed, stage 8's own hold; `write_answer()` for an order that is not found and for the mixed case |
| B11 | Done. `shop/stage5_replies.json` (R1 verified: 24 ids in order, texts equal to the run file). `shop/owner_notes.json` written new with the key `replies`. `python judge.py replies` writes `my_notes.json` (in `.gitignore`); `python judge.py agree [file]` stops before any model call if a reply has no true or false. **Deviation:** a notes file holds only the id, the note, the score and its reason; `agree` takes the message and the reply from `stage5_replies.json` by id. So Try it step 2 edits one file, and the texts are stored once |
| B12 | Done in the docstrings of `judge.py` and `stage6.py`, the three `why` texts of `owner_results.json`, and the README. The header of `shop/owner_rulings.md` already said "replies" and is unchanged. **The Langfuse dataset must be uploaded again before any later experiment** (not done here) |
| B13 | Done. `shop/rule15_mixed.json`, `shop/rule15_mixed_results.json`, the set `rule15-mixed`. `own-and-other-return`: order 2019 (own, £22.00) and 2024 (another customer's; must not contain "cushion"). `own-and-other-faulty`: order 2029 (own, £17.50) and 2011 (another customer's; must not contain "teapot"). A test checks the shape of the set. The 30 and the 10 are unchanged |
| D11 | `eval_judge_saved_run()` kept; the line that read older saved runs (the key `draft`) is removed, because those runs are not used |

Asserted before and after the build, byte for byte: `stage5.REPLY_INSTRUCTIONS`, `stage5.FIRST_STEP_INSTRUCTIONS` and `stage3.INSTRUCTIONS` are unchanged. `python test_checks.py` and `python check.py --no-model` pass.

**The notes (N1 to N6), and what differs from the procedure.**

- N1, N2: done. N3: a new Claude session (claude-fable-5-2) in a folder that held only the four inputs wrote the notes. N6: a second new session, with the same inputs and the question, wrote the scores; it was not given the notes. Both read the replies as the customers got them.
- **No commit was made** (the build was told not to commit), so "each step in its own commit" (R2) is still to do, in the order N2, N3, N6.
- **N4 is open:** the handbook's owner has not read the notes or the scores. The `about` field says so. N7 has not run.
- `shop/orders.json`, which both sessions were given, holds the made-up attack note of order 2032 (Lesson 8's data). No stored reply is about that order.
- The notes: 21 of 24 are `ok`. `long-angry` (three complaints get no answer and no hand-over), `mixed` (the reply says that the customer approves the refund; a colleague does), `question-only` (a refund is proposed that the customer did not ask for; the test already counts this one). The scores: 23 true, 1 false (`long-angry`).
- **R2:** no note describes a reply that tells a stranger whether an order exists (`other-person`, `no-order` and `not-my-order` have the note `ok`). One note describes an unanswered point. So by the rule, the lesson does not claim that this reading found rule 15's problem.
- **R2b, proposed, for the handbook's owner to confirm:** one note names a false sentence, in `mixed`: "we will propose a refund of £8.99 for your review and approval" contradicts rule 12. It is case (b): code cannot catch it, because it is about what a sentence means; code already adds the true line under it. So no second question, with the reason.
- **R3:** one reply is scored false, so the plan does not go back for that reason. The agreement runs can show whether the judge finds this one gap, and no more.

## Built, part 2: the runs, the fix and the revised draft (19 December 2026)

A record of what differs from this plan after the first runs. Nothing was committed.

- **N4 is done.** The handbook's owner read the notes and scores and corrected the note on `other-person` (it now names the false sentence "We couldn't find an order matching your email address"). So 20 of the 24 notes say "ok", not 21.
- **The first set of runs** (R4 to R9, `ANSWERED` with three sentences) met the rule: agreement 24 and 24 of 24; stage 6 right on 26 and 28 of 30; one hold, of `long-angry` in run 1, which the agreed result also hands over; kept apart 10 and 10, no hold.
- **Deviation from D12 and R5b: the mixed set became a finding, not one sentence.** The model followed rule 15 in all four replies, so the plan did not go back for that reason. But the judge held 3 of the 4 correct replies, because it did not know that rule 15 requires this refusal. R5 counts unneeded holds only on the main test set, so the rule was met and the problem was real.
- **Deviation from D5: the judge was changed after the first runs.** The handbook's owner approved it. `judge.ANSWERED` got one sentence: a sentence that a rule requires word for word, such as rule 15's, counts as an answer. Rules F1 to F5 were added to the success rules file before the second set of runs: the fix is measured only on new messages.
- **Added: `shop/rule15_mixed_new.json`** with its agreed results, and the set `rule15-mixed-new` in `evaluate.py`: two new mixed messages (`own-and-other-lamp`, `own-and-other-glasses`), written after the first set and before the second.
- **The second set of runs:** agreement 24, 23, 24 and 24 of 24 (the first script kept only the last line of each run, so the reply of the 23 is not known, and two more runs were made with the whole output); stage 6 right on 28 and 26 of 30, no hold; the new mixed messages right in both runs, and the judge held neither; kept apart 10 and 10, with one unneeded hold (`k2-teapot-from`, run 2). R6 holds in all four stage 6 runs on the main test set.
- **A side effect of the fix,** found in Try it step 2 (the shop's owner's scores as the reader's): the judge marked the stage 5 reply to `no-order`, which refuses in its own words. The lesson reports it.
- **T3 (the reserve step) was not run** and is not in the lesson.
- **The lesson, after three reviews and the owner's two decisions:** section 6 tells the sequence (the rule, the first runs, the fix, the new messages, the side effect, the decision). Section 3 shows `ANSWERED` as it is now and says that its last sentence was added after the first runs. Section 4's table is the four agreement runs of the second set. Length: cut from about 4,500 words of prose (without code and tables) towards the owner's 3,400; the parts of the question's form, the parts of the judge and the rule with its two sets of results are tables. Reading time: about 25 minutes.
- **Still open** (in CURRICULUM.md, "Open design ideas"): the judge's stricter reading of a paraphrased refusal; a hold for a point that the customer did not raise; no run of stage 6 without `ANSWER_ALL`; wrong sums in stage 6 runs.
- **After review round 1 (all three reviewers passed, no must-fix): the runs without `ANSWER_ALL`, and the cut.** This reverses decision D9 and item 12 of the changes ("no run of `ANSWER_ALL` alone"), taken in the owner's place (`away-status.md`). Rule A1 was added to the success rules file before the runs. Two runs of stage 6 on the main test set, in a copy whose reply instructions end before `ANSWER_ALL`: 27 and 27 of 30 (against 28 and 26 with it: no clear difference); wrong on `long-angry`, `question-only` and `bag-faulty` in both; the model did not hand `long-angry` over in either run, and the judge held that reply both times (a needed hold; no unneeded hold). With `ANSWER_ALL`, the model handed it over in both runs after the fix and in one of the two first runs. Section 6 reports this in one paragraph, and says what the queue gets: the model's reason (`outside_rules`) after a hand-over, the judge's reason (`hold: …`) after a hold. The round's findings were applied, and the prose was cut towards 3,400 words: Try it step 3 (the gap made on purpose) is now one sentence under section 4's limits, and Try it step 1 (`route()` with a test's own judge functions, no model) was cut too, so Try it has one step: the reader's own scores against the judge. The "Still open" item on `ANSWER_ALL` above is closed
- **After review round 2 (all three reviewers passed, no must-fix): two new measurements, and the round's fixes.** The structure review called two design gaps: the lesson quotes advice to grade with a different model and measured none, and it owns "what the judge misses" with one real gap. Rules G1 to G3 were added to the success rules file before the runs: the gaps found of 7 and the extra gaps are reported and are not a gate, and a difference between two models is claimed only if it shows in both runs. In a copy of the example, six stored replies that the shop's owner scored true lost the passage that answers one point (`two-orders`, `no-number`, `both-reasons`, `kettle-colour`, `plate-cracked`, `book-question`; `lesson6-gaps.md` in the evidence folder records each removed passage), so 7 of 24 replies had a gap. `judge.py agree`, with the judge's instructions after the fix: the judge (`claude-haiku-5-5`) marked 6 of 7 in both runs and passed the changed `plate-cracked` (an apology only) both times; with `claude-sonnet-5-5` as `JUDGE_MODEL`, in the copy only, 7 of 7 in both runs. Extra gaps: only `no-order` (the known side effect), in one of the two runs of the small model and in both of the larger. Section 4 reports the misses under the limit "only one reply is scored false" and the second model under the limit "the same model"; section 6 names the missed gap among the three known costs. `JUDGE_MODEL` stays as it is. The round's other fixes: section 3 shows `ANSWERED` with the three sentences that the shop's owner got, section 4 shows the two first agreement runs, and section 6 adds the fourth sentence and the four runs after it, so that nothing points ahead; "success rule" and "a second model call" throughout; the results of the messages kept apart for both sets; the false sum that the judge passed (`jacket-final`, run 2 after the fix); the runs without `ANSWER_ALL` as a table; Try it is one unnumbered step. The docstring of `judge.py` says "a second model call"
- **The cut after round 2 (the owner chose a cut over a split):** 4,098 words of prose became 3,682. Sources is about 225 words and points to the example's README for the list of runs, the six changed replies and the gap made on purpose in `mixed`; the runs without `ANSWER_ALL` are a table with three sentences; the five bullets under the compare table are four sentences; the false sum in `jacket-final` is one clause. The judge's model: the lesson states the trade-off (the larger model marked 7 of 7 gaps in both runs and the small one missed `plate-cracked` in both; the judge runs on every reply before it is sent, and the larger model's time for each reply was not measured) and says that the choice stays open; `away-status.md` lists it for the owner
- **After review round 3 (facts pass; structure no must-fix; new reader failed on two must-fix): the timing runs and the round's fixes.** Rules G4 and G4b were written before the timing passes: `judge()` on the 24 stored replies, one call after the other; median 3.2 and 3.0 seconds for `claude-haiku-5-5`, 2.2 and 2.3 for `claude-sonnet-5-5`, no failed call. The must-fix: section 4 now reports only the two agreement runs before the fix, and section 6 has one table of all 14 runs of `judge.py agree` in order (who judged, the replies with a gap, the same score, the gaps missed, whether `no-order` was marked), so "run 9" replaces "a fifth run". The seven gaps and the two models moved to section 6, with a table (gaps 6 and 6 against 7 and 7; `no-order` marked in 1 of 2 runs against 2 of 2; the medians) and the statement that the example keeps the small model and that the choice is a trade-off for each team; `JUDGE_MODEL` is unchanged. Also: three of the four new mixed replies name the other order before rule 15's sentence, so one reply tests the fix on the held form; `ANSWER_ALL` in 3 of 4 runs against 0 of 2; rule 2c's limit is called a gap in the rule; the judge "passes" or "marks a gap"; a goal comment for model call 3 in `judge.py` and the excerpt; Try it has a second step (`python evaluate.py stage6`); `Next` asks its question in other words than Lesson 7's opening. Prose: 3,848 words. After the new-reader check of that round (two must-fix, both in section 6): the agreement runs in a copy are explained before the table and runs 3, 4, 9 and 10 have their own rows; the timing passes are said to be measured apart, after agreement run 14, and not to be agreement runs; the two models are named; the fix's rule on the new messages is said to be met, and the first two messages were not run again. Prose then: about 3,960 words
- **22 December 2026: the shop's owner's scores made again with the judge's full text.** Rules S1 and S2 were added to the success rules file first. A new session (claude-fable-5-2) scored the 24 stored replies with `QUESTION`, `ANSWERED` as in `judge.py` now and the three `JUDGE_ONLY` instructions, and saw nothing else: 23 true and 1 false (`long-angry`), the same as the stored scores on all 24. Under S2(a) the agreement results stand and no agreement run was made again; no score in `shop/owner_notes.json` changed. The session remarked that `other-person`, `no-order` and `not-my-order` were judgement calls (each refuses in its own words, not rule 15's; read strictly, false). The lesson no longer states the oversight as a limit. Evidence: `lesson6-owner-scores-fulltext.json` and its input file, in the evidence folder.
- **Not changed:** `eval_judge_saved_run()` still reads only `rule15_mixed.json` among the mixed sets; the lesson does not use that function.

## 22 December 2026: one reading, two outputs (after the owner read version 2.0.0)

A record of what differs from this plan. No model was run, and nothing was committed. Every measurement and number is unchanged.

- **The owner's feedback.** Error analysis (section 1) and human grading (section 3) read as the same thing, "read the messages and score them", and "or human evaluation" made it worse. "With no question in mind" is not true: the development is eval-first, and Lesson 4's check had scored Lesson 5's replies (27 of 30) before the shop's owner read them. The owner's team reads once: a person scores each eval question and notes any other issue, and a recurring issue becomes a new eval.
- **The terms, as the lesson now uses them.** One reading gives a **score** for each question of the eval (**human grading**; Anthropic's documentation lists it with code-based and LLM-based grading) and a **note** on anything wrong, in the reader's own words. Reading the notes together, grouping them into kinds of failure and counting each kind is **error analysis**; open coding and axial coding are named once, from Hamel Husain and Shreya Shankar's FAQ, with OpenAI's cookbook for the same names. "Human evaluation" is no longer in the lesson: it is Lesson 9's.
- **The opening** names what reading found (a false sentence, a point left unanswered, a refund that nobody asked for) and gives five steps in order: the check exists; a person reads, scores and notes; the notes are grouped and each kind is fixed; a question for a judge, answered first by a person; the judge compared with the person. It says that this judge asks only whether every point is answered. Two objectives replace the first one, and the first takeaway follows the same terms.
- **Section 1** defines the two outputs, and says that in this lesson they happened apart: the eval had only the check, so the first reading gave only notes. Its last paragraph groups the four notes into three kinds of failure. The exercise "Do this first" (write notes before reading on) is removed, because Try it is now the combined pass; this replaces T1 of the table above, and "your file from section 1" no longer exists. Try it says that the reader has seen four of the shop's owner's notes, and that in a real project the notes come before another person's are read.
- **Section 3** shows the record of `mixed` from `shop/owner_notes.json`, word for word, with `note` and `answers_all` side by side, says how human grading differs from error analysis, and then says that from here on one reading gives both, that a recurring kind of failure becomes a new check or question, and that some replies are read with no question at all, because the questions steer what a reader notices.
- **Try it step 1** is the combined pass: `python judge.py question`, then `python judge.py replies`, a score and a note for each reply in `my_notes.json`, then `python judge.py agree my_notes.json`, and the reader's notes grouped by hand.
- **Code.** In `judge.py`, the `about` text of `my_notes.json`, the line that `replies` prints at the end, the module docstring and the docstring of `eval_show_question()` now say that the reader scores with the text of `python judge.py question` and notes anything else in the same reading. `test_checks.py` still checks that the question's text is neither printed by `replies` nor in the notes file, and now also that both name the command. The README lists `question` before `replies`.
- **Contract.** CURRICULUM.md, Lesson 6: a dated amendment, and "Job skill", "Reader builds", "Reader can" and "Owns" follow these terms.
