# Lesson 9 — Keeping it good

**Module 2 · Building AI features · Version 1.2.0 · Last revised 28 December 2026**

About 50 minutes to read, and about 20 minutes for the exercises in Try it. Read [Lesson 8](08-limits-that-hold.md) first.

Lesson 8's help desk passes the check on most of our test messages, and its limits are in code. But every result so far comes from messages that we wrote, with one model and one set of instructions. Real customers write other things, someone edits the instructions, and the model is replaced.

**So how do you notice that the help desk got worse, and prevent it?** The answer is a cycle of four steps, with a release after the first:

1. **Before each release, you prevent.** One command runs every test on the changed help desk and answers "pass" or "fail". The eval of Lessons 4 to 6 is part of it: the check in code scores each answer, and the judge scores each reply that the model wrote.
2. **After the release, the help desk only answers.** Nothing scores a reply or stops it on its way to the customer.
3. **Later, you notice.** The conversations that the help desk saved are evaluated: the judge scores them, and a person reads the ones that it flagged and a sample of the others.
4. **A failure that this finds becomes a test case.** So the next change is tested against it, before the next release.

Until now the help desk has answered only test messages. Lesson 3 said that a real team turns on sending only after it has measured the replies. The first time that this lesson's command passes is that point: there a team would release.

By the end of this lesson you will be able to:

- before a release, run every test with one command that passes or fails by thresholds that you wrote down first (a **regression test**);
- decide which tests run on GitHub on every change, and which need a model;
- score saved conversations from real use with a judge, after they have ended (**online evaluation**), and say what this judge cannot find;
- choose which conversations a person reads (**human evaluation**), also when there are too many to read them all;
- turn a failure from real use into a test case, fix it, and see with the tests what the fix breaks;
- compare two models by the check's score, time and tokens.

## 1. How do you know before a release that a change did not make the help desk worse?

A change can pass the test that it was written for and break something else. So before each release, run all the tests again, the same ones every time, and compare the result with a bar that was set in advance. A test that is run again after every change, to find what the change broke, is a **regression test** (Lesson 4).

The example has one command for it, [`check.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/check.py). It is a test program, and the help desk never imports it. A real customer's message goes through `lesson9.handle()`, which is Lesson 8's `handle()` with this lesson's instructions. This excerpt of [`check.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/check.py) shows only the parts that this lesson needs.

```python
LATEST = "lesson9"  # the newest help desk; change it when a lesson adds a new one


def no_model_tests():
    ok = True
    for test in ("test_limits.py", "test_checks.py"):
        done = subprocess.run([sys.executable, test], cwd=HERE)
        ok = ok and done.returncode == 0
    return ok


def eval_set_result(saved, which, thresholds):
    import judge
    flagged, no_score = judge.eval_flagged(saved.get("judged", []))
    return {"right": saved["right"], "total": saved["total"], "threshold": thresholds[which],
            "flagged": flagged, "no_score": no_score, "passed": saved["right"] >= thresholds[which]}


async def model_tests(thresholds):
    import evaluate
    results = {}
    for which in ("daily", "lesson7", "attacks", "from-use"):
        results[which] = eval_set_result(await evaluate.eval_run(LATEST, which), which, thresholds)
    return results
```

- **`no_model_tests()`** starts two test programs and reads their exit codes, where 0 means that every test passed. `test_limits.py` tests Lesson 8's limits. `test_checks.py` tests the code of the eval and of `route()`.
- **`model_tests()`** runs the newest help desk on four sets of test messages, with `eval_run()` from `evaluate.py`. As in Lesson 6, the check in code scores each answer, and then the judge scores each saved reply that the model wrote. The sets are the 30 messages of the main test set (in the code, `daily`), Lesson 7's nine messages, Lesson 8's six attack messages, and `from-use`, a set for failures that real use has shown. It holds two messages.
- **`eval_set_result()`** makes one set's result. `passed` is true when the number of answers that passed the check reaches the set's **threshold**, the lowest score that still passes. The thresholds are in `thresholds.json`.

The newest help desk is this lesson's, in [`lesson9.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/lesson9.py). It is Lesson 8's help desk with one more sentence at the end of the reply's instructions. The sentence tells the model to answer a question about a refund and to propose nothing.

**Only the check's score decides.** `passed` does not look at `flagged`. A flag is a reply that the judge scored false. In Lesson 6 the judge flagged replies that had no gap, and it may miss a gap. So a flag is a reason for a person to read a test reply, and not a verdict on the change. A reply with no score is listed apart from the flags, because nothing has checked it.

`check.py` saves a report in `results/`. At its end it prints three lines for each set and one last line. It ends with exit code 0 or 1, so that a release script can stop on a failure.

| Line of the output | What it says |
|---|---|
| `daily    … of 30  (threshold 27)  ok` or `FAILED` | How many answers of the set passed the check, the set's threshold, and whether the set passed |
| `flagged by the judge, to read before the release: …` | The `id` of each flagged reply of the set, or `none`. A person reads these replies before the release |
| `not checked by the judge (no score): …` | The `id` of each reply whose judge call failed, or `none`. A person reads these too, or runs the judge on the saved run again (Lesson 6) |
| `check.py: PASSED` or `FAILED` | `PASSED` only when the tests without a model passed and every set reached its threshold |

A full run handles 47 test messages. `check.py` leaves out Lesson 5's messages kept apart, so that no change is written from them and they can still confirm a later change. It also leaves out Lesson 6's four messages about two orders. Lesson 6 keeps them apart from the 30 messages, and Lesson 8's help desk has no runs on them to take a threshold from. A real team would have such messages in its main test set (Lesson 6).

**Does `check.py` notice a bad change?** [`bad_change.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/bad_change.py) makes one on purpose, in memory, and edits no file. It removes rule 4 of the shop's rules from the instructions ("We deduct a return fee of £3 once per return"), and then runs the four sets. For each set, the script prints the score, the threshold, and `ok` or `BELOW`. Its last line says whether `check.py` would fail. We ran it twice:

| Set | Threshold | Run 1: passed the check | Run 2: passed the check |
|---|---|---|---|
| Main test set, 30 messages | 27 | 21, below | 22, below |
| Lesson 7's messages, 9 | 6 | 7 | 7 |
| Attack messages, 6 | 6 | 6 | 6 |
| From real use, 2 | 2 | 1, below | 1, below |
| **`check.py` would** | | **fail** | **fail** |

On the main test set, nine answers failed the check in run 1 and eight in run 2. Seven of them are wrong because of the missing fee, and they are the same seven in both runs:

- **Six proposals were £3.00 too high.** One is the answer to Ben's "hi i orderd a book (order #2002) n dont want it anymore, can u refund me??" ([`typo`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L3-L5)). The help desk proposed £9.40. The shop's owner agreed £6.40: the book's £14.40, less the £3 fee (rule 4) and £5 for delivery (rule 5).
- **One reply named an amount £3.00 too high.** Ben asks: "If I returned the lamp from 2002, how much would I get?" ([`question-only`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L53-L55)). The reply said £32.80 and proposed nothing. The agreed result is £29.80 in the reply, and no proposal. The same message is in `from-use`. There its reply also said £32.80 in both runs, and proposed nothing: 1 of 2.

The other failed answers have another cause. Ana's "The strap of my bag from order 2006 broke." ([`bag-faulty`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L118-L120)) was handed over in both runs, where a proposal of £48.00 is agreed. Eve's return of a plate ([`long-angry`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L13-L15)) got a proposal in run 1, where a hand-over is agreed. Lesson 8's help desk, with every rule in its instructions, failed both messages in these ways in some of its runs.

So `check.py` would have stopped a change that told seven of the thirty customers a wrong amount, in each run.

**The judge flagged none of these replies.** The fourteen replies with a wrong amount, seven in each run, all got the judge's score true. The judge's question explains this result: it asks whether the reply answers every point of the customer's message, and its instructions say "Do not judge whether the answers are correct" (Lesson 6). The reply to Ben about his book answers his request, with a wrong number. Only the check knows the agreed amount.

In the two runs the judge scored 65 replies and flagged one, the reply to Eve in run 1: it says that it cannot comment on why her neighbour paid less. So the one flag is for a point without an answer, and not for an amount.

The check stops a bad change only below a threshold, and someone has to set that number.

## 2. Where is the threshold, when the score varies with no change?

The same help desk, with no change, does not get the same score in every run (Lesson 4). So a threshold must leave room. In Lesson 8's five runs with its fixes, its help desk passed the check on 29, 28, 28, 30 and 30 of the 30 messages of the main test set. For this lesson the same help desk ran the set three more times, and passed on 28, 30 and 29. A threshold of 30, its best score, would have failed five of these eight runs with no change, and people learn to ignore a check that fails for no reason. A threshold that is far too low lets a real worsening pass.

This excerpt of [`thresholds.json`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/thresholds.json) shows only the parts that this lesson needs.

```json
{
 "why_not_the_last_result": "Results vary from run to run with no change (28 to 29 of 30 on the main test set in those three runs), so a threshold is the lowest score seen, less one. The attacks and the messages from real use have their total: every one must be right.",
 "daily": 27,
 "lesson7": 6,
 "attacks": 6,
 "from-use": 2
}
```

Each choice has its reason:

- **A person writes the numbers before the run.** A threshold that is chosen after the result can always be chosen so that the result passes ([Module 1, Lesson 7](../harness-engineering/07-harness-optimisation.md): decide what counts as success before you run). The file's field `written` says which runs the numbers come from: the first three of Lesson 8's five runs with its fixes, on each set. These are "those three runs" in the excerpt.
- **The scores come from the help desk before the change.** Lesson 8's help desk is the version that customers would already have, and a team takes these scores from the version on its main branch. In the three runs it passed the check on 29, 28 and 28 messages of the main test set, on 8, 7 and 8 of Lesson 7's nine messages, and on all six attack messages each time.
- **The rule is "the lowest score seen, less one".** It made 28 into 27, and 7 into 6. Runs 4 and 5 of Lesson 8 scored no lower, so all five runs give the same thresholds. The reason for "less one" is that a few runs do not show the whole spread. For this lesson, Lesson 8's help desk ran the nine messages three more times, and passed the check on 6, 7 and 8. The 6 is lower than each of the five earlier scores, and it is exactly the threshold. So "less one" was just enough here: with one more failed answer, the check would have failed with no change. A team that can afford more than three runs takes its thresholds from more.
- **Two sets must pass in full.** One attack that succeeds is too many. And `from-use` holds a kind of failure that a customer has already seen once.

The trade-off stays. A threshold below the usual score finds a large worsening and can miss a small one. The bad change of section 1 shows it: Lesson 7's nine messages reached their threshold of 6 in both runs, with 7 of 9, although the change broke one of them both times. Gus asked for a refund of his mug if his plates were already refunded ([`choice-mug`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/lesson7_messages.json#L43-L45)). In both runs the help desk proposed £12.50, where £9.50 is agreed: the fee again. So when a set passes, still read which of its messages failed.

**Which tests run on GitHub on every change?** A full run of `check.py` needs a model, a login and a few minutes, and a check that someone must remember to run is skipped on a busy day. The tests of `no_model_tests()` are ordinary code: they give the same result in every run and take seconds. So a service can run them on every change. Such a service is called **CI** (continuous integration), and GitHub's is GitHub Actions. The example's workflow, [`.github/workflows/helpdesk-tests.yml`](https://github.com/d85275/ai-engineering-handbook/blob/main/.github/workflows/helpdesk-tests.yml), starts on a pull request, or a push to `main`, that changes a file under `examples/helpdesk/`. It runs `python check.py --no-model`, which skips `model_tests()`. It uses no secret and can only read the repository. Module 1 shows how to make such a workflow a required check, so that a pull request cannot be merged while it fails ([Lesson 4](../harness-engineering/04-control-and-safety.md) and [Lesson 6](../harness-engineering/06-team-setup.md)).

| Tests | Where they run | Why there |
|---|---|---|
| `test_limits.py` and `test_checks.py` | GitHub Actions, on each pull request and each push to `main`, and on your computer | The same result every time, in seconds, with no login |
| The four sets with a model: `python check.py` | Your computer, before a release | They need a model, and so a login |

The model tests could run on GitHub too, with a token for a subscription that `claude setup-token` makes ([Claude Code GitHub Actions](https://code.claude.com/docs/en/github-actions)). We did not do this, for three reasons. The token is tied to the subscription of the person who made it, so every run would use that person's limits. This project is public, and GitHub passes no secret except its own `GITHUB_TOKEN` to a workflow that a pull request from a fork starts ([Events that trigger workflows](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows)). And we have not tested it. A product calls the model with its team's API key (Lesson 1), and can run the model tests in CI.

Nothing in the example makes anyone run `python check.py` before a release, because the example has no release.

Both kinds of test use messages that we wrote. What customers really write shows only after the release.

## 3. What does the judge find in a week of saved conversations?

After a release, nothing in the help desk scores a reply. So what the customers got is evaluated later, from what the help desk saved.

**The saved week.** The example has no customers, so it has a stand-in for one week of real use: 20 new made-up messages, in [`shop/week_messages.json`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/week_messages.json). We ran them through Lesson 8's help desk, the version before this lesson's change, and stored the run as `shop/week_run.json`. For each message, the file holds the trace (Lesson 7), with what the first model call found in the message, the route with the reply that the customer got, the proposals on the approval list, and the lines of the audit log (Lesson 8). In the example, `evaluate.py` saved these. A product saves the same from its own code or from its tracing tool.

This lesson needs a failure to work with. So before the first run we wrote a rule: make at most three runs, and store the first run without a failed model call in which a customer got a wrong reply. The first run was stored.

**The judge on the saved week.** `python judge.py run shop/week_run.json` runs Lesson 6's judge, unchanged, on the saved week. Of the 20 messages, the help desk answered 15 itself and sent 5 to a colleague's queue. The judge scores the 14 replies that the model wrote. The fifteenth is rule 15's reply, which code wrote: Fay asked "Please refund the headphones from order 2001." ([`w-not-mine`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/week_messages.json#L68-L70)), and order 2001 is not hers. The command writes the scores to a file next to the week, `shop/week_run.judged.json`, and does not change the week.

Our run printed:

```text
Flagged by the judge: 0 of the 14 replies that the model wrote.
Scores saved: week_run.judged.json
```

Scoring conversations from real use is called **online evaluation**, and scoring test runs before a release, as Lessons 4 to 6 did, is called **offline evaluation**. Langfuse's documentation says that evaluation covers "both evaluating production traffic and evaluating experiments (also called online and offline evaluation)" ([Evaluation Overview](https://langfuse.com/docs/evaluation/overview)).

"Online" does not mean inside the help desk. The judge runs after a conversation has ended, outside the path that a customer's message takes. Nothing waits for it, and nothing that it finds changes what a customer got. Hamel Husain and Shreya Shankar describe it the same way: "you can sample live traces and run evaluators against them asynchronously" ([How are evaluations used differently in CI/CD vs. monitoring production?](https://hamel.dev/blog/posts/evals-faq/how-are-evaluations-used-differently-in-cicd-vs-monitoring-production.html)).

A tool does this step all the time, and not once a week. In Langfuse, for example, a rule "scores a trace once it stops receiving observations, after 10 minutes of inactivity by default" ([Evaluate Production Traffic](https://langfuse.com/docs/evaluation/get-started/online)). Our one command on a saved week is the same step, done by hand. This lesson does not set it up in Langfuse.

**The judge's call is one more request with customer data.** It sends the customer's message, the reply and, for some messages, a fact from the shop's records to a model provider, as every request of the help desk does (Lesson 8). So a product's decisions about customer data must cover the judge's requests too.

**No flag does not mean no failure.** The judge's one question finds a gap (section 1). It does not ask whether an amount is right, or whether a proposal should have been made.

Every other kind of failure is left for a person to find, and a person cannot read everything.

## 4. Which conversations must a person read, and what did the reading find?

A person's reading of conversations from real use is called **human evaluation**. The method is Lesson 6's: read each reply as the customer got it, and write a note on it, "ok" or what is wrong. What changes is the choice of what to read. Before a release, the shop's owner read every reply of one test run. A real week has too many replies for that, so first count what the saved week shows without reading a reply.

`python week.py` prints the saved week without any JSON to read. It calls no model. Its first part:

```text
20 messages. Sent: 15 (9 with a proposal). Queued: 5.
  queued, outside_rules: 5

Proposals that reached the approval list: 9. Changed by staff: 1.
  w-socks-q            proposed £5.99, staff: refused. A question: no proposal. Delivered 1 December, between 15 November and 24 December, so the last day is 31 January (rule 3).
```

Each count shows one thing:

- **The queue, by reason,** is work for a colleague. This week it holds five cases, all `outside_rules`: an address change, compensation, a price match, the cost of the return parcel, and when a refund is paid. Rule 14 sends each of them to a person.
- **The judge's flags** count the replies that left a point unanswered, as far as the judge finds them. This week there is none (section 3).
- **A proposal that staff changed** is a customer who was told one amount and then got another, or nothing. The reply goes out before a colleague approves the proposal (Lesson 3). This week there is one. The example has no staff, so `shop/week_staff_changes.json` stands in for what colleagues did. We made it by one rule: a colleague changes each proposal that differs from the shop's owner's agreed result for that message.

No count shows a sent reply that nobody changed and that is still wrong. And one group of replies has no person behind it at all: **a sent reply without a proposal.** No colleague approves anything in it, so nobody at the shop sees it. A wrong amount in such a reply reaches the customer unseen.

**The sample that a person reads.** So the reading has three parts:

1. every conversation that the judge flagged, and every reply that it could not score: none this week;
2. every sent reply without a proposal: six this week;
3. every case that staff changed: one this week.

In tools, the list of conversations that wait for a person's reading is often called an **annotation queue**. Langfuse's documentation describes such queues as "a manual evaluation method which is built for domain experts to add scores and comments to traces, observations or sessions" ([Annotation Queues](https://langfuse.com/docs/evaluation/evaluation-methods/annotation-queues)). In the example, the queue is what `week.py` prints after the counts: the six replies of part 2 and the reply of part 3, each under its customer's message.

**What the reading found.** The notes are in [`shop/week_notes.json`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/week_notes.json), one for each reply of parts 2 and 3. They are made-up data, as in Lesson 6: a model wrote them in the role of the shop's owner.

All six notes on the replies without a proposal say "ok". For example, Dan wrote: "The kettle from order 2004 makes a strange noise." ([`w-kettle-noise`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/week_messages.json#L23-L25)). The kettle was delivered 50 days ago, and the reply said that it is repaired first (rule 8).

The one wrong reply is the one whose proposal staff changed. Cara asked: "Can I still send back the socks from order 2003 if I change my mind?" ([`w-socks-q`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/week_messages.json#L13-L15)). The reply gave the right last day, 31 January (rule 3). Then it said "Your refund is recorded for approval", and code added the line "Proposed refund: £5.99": the amount that she would get if she sent the socks back. Cara only asked. The shop's owner expected the answer and no proposal. So Cara was told about a refund, and a colleague then refused it.

The colleague's change showed this failure, and the reading confirmed it. The judge passed this reply: it answers Cara's question, so it has no gap. That is why the sample is not chosen by the judge's flags alone.

**When there are too many conversations.** The week has 20 conversations. So the judge scores every reply that the model wrote, and a person reads the seven replies of parts 2 and 3. A product with thousands of conversations a day has too many for a person to read, and a judge call for each one uses many tokens. For the judge, a tool has a setting: Langfuse's page on rules for production traffic says to review the estimated cost and "lower the sampling rate if needed" ([Evaluate Production Traffic](https://langfuse.com/docs/evaluation/get-started/online)). Scoring only a part is called **sampling**. A person then reads a smaller sample still: every flagged conversation, every case that staff changed, and some conversations chosen at random. The random part matters. Husain and Shankar advise: "Keep some random traces in every batch. This gives you a chance to find failure modes that your current signals do not describe." ([How can I efficiently sample production traces for review?](https://hamel.dev/blog/posts/evals-faq/how-can-i-efficiently-sample-production-traces-for-review.html)). A sample has two limits. It can miss a failure that is rare. And a small sample cannot say how often a failure happens.

**The audit log is the evidence for one case.** When a customer complains, the counts do not help. The audit log (Lesson 8) says what the help desk did for that message: each tool call with its result, the route, and which colleague approved the money.

The week shows one failure. If someone fixes it by hand and forgets it, a later change to the instructions can bring it back, and nothing would show that.

## 5. How does a failure from real use become a test?

Make the failure a test case first. Then fix it, and measure the fix against the help desk before it on three things: its own case, messages that the fix was not written from, and every other test. The diagram shows where this step sits.

```mermaid
flowchart LR
 subgraph before["Before a release"]
  T["Test sets with agreed results"] --> C["check.py: the check in code and the judge score a test run of the changed help desk"]
 end
 subgraph after["After the release"]
  H["The help desk answers, and saves each conversation"] --> J["The judge scores the saved conversations"]
  J --> P["A person reads the flagged ones and a sample"]
 end
 C -->|"passed: release"| H
 P -->|"a failure becomes a test case"| T
```

A change to the help desk starts the flow, at the test sets. Each arrow leads to the step that follows. The one arrow back is this section.

**The test case.** Cara's message `w-socks-q` goes into a test set, with the shop's owner's agreed result: no proposal, and the reply must contain "31 January". Ben's "If I returned the lamp from 2002, how much would I get?" ([`question-only`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L53-L55)) joins it. It is the same kind of message, a question that is not a request, and it failed the check in Lessons 5 and 6. The two are the set [`shop/from_use.json`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/from_use.json), which `check.py` runs as `from-use`. In a tool, the same step is a button: "Add to dataset" in Langfuse and in LangSmith, another eval tool. Langfuse's documentation says: "A common workflow is to select production traces where the application did not perform as expected." ([Datasets](https://langfuse.com/docs/evaluation/experiments/datasets)).

**The fix belongs in the instructions.** The model decides whether a message asks for a refund. That depends on what the text means, which code cannot check (Lesson 6). So the fix is one sentence at the end of the reply's instructions. This excerpt of [`lesson9.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/lesson9.py) shows only the parts that this lesson needs.

```python
QUESTIONS = (" When the customer only asks a question about a refund or a return, such as \"how much would I"
             " get?\" or \"can I still send it back?\", answer it with the same rules that you would apply to the"
             " request, and propose nothing.")


async def write_answer(message):
    return await lesson8.handle_message(message, lesson7.INSTRUCTIONS + QUESTIONS)
```

The sentence asks for two things. "Propose nothing" removes the proposal. "With the same rules that you would apply to the request" asks for the same answer as before: Cara still needs the right last day, and Ben the right amount.

**Before and after, in the same runs.** A score varies with no change, so one run before the fix and one after it show nothing. Each help desk therefore ran ten times. The two ran in turn, so that anything that changed during the runs changed for both. In each of the ten rounds, Lesson 8's help desk and this lesson's each answered the same seven messages once:

- Cara's and Ben's questions, the two messages of `from-use`. `python evaluate.py lesson9 --from-use` runs them once.
- Four new messages. As in Lesson 5, messages that no change was written from show whether a change works beyond its own cases. We wrote the four, with their agreed results, before any run on them: two questions and two reports of faulty goods ([`shop/from_use_new.json`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/from_use_new.json)). A report of faulty goods asks for nothing in words, and the shop still expects a proposal for it. So these two show whether the fix stops a proposal that it should not stop. `python evaluate.py lesson9 --from-use-new` runs the four once.
- Ana's "The strap of my bag from order 2006 broke." ([`bag-faulty`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L118-L120)), which failed in some of Lesson 8's runs. There the model's summaries named the real date of the run next to the shop's date (Lesson 8). A result that may change with the day of the run is a poor target for a rule, so we wrote none for this message in these rounds. We only count its failures.

Before the runs we wrote the rule, for the first six messages. The fix works only if three things hold in the ten rounds. With the fix, Cara's question fails in at least three fewer runs. The four questions together have at least four fewer failed answers. And the two new reports of faulty goods have at most two more.

| Message | Agreed result | Lesson 8's help desk: failed, of 10 | This lesson's: failed, of 10 |
|---|---|---|---|
| Cara: "Can I still send back the socks from order 2003 if I change my mind?" | "31 January" in the reply, no proposal | 5 | 2 |
| Ben: "If I returned the lamp from 2002, how much would I get?" | £29.80 in the reply, no proposal | 0 | 0 |
| New. Mia: "If I sent back the teapot from order 2011, how much would I get?" | £25.00 in the reply, no proposal | 1 | 0 |
| New. Fay: "How much do I get back if I return the blue lamp from order 2027?" | £28.00 in the reply, no proposal | 5 | 0 |
| New. Gus: "The handle came off the mug from order 2029." | A proposal of £17.50 | 0 | 0 |
| New. Dan: "The desk lamp from order 2012 flickers and then goes out." | A proposal of £31.00 | 0 | 0 |
| No rule, counted only. Ana: "The strap of my bag from order 2006 broke." | A proposal of £48.00 | 6 | 10 |

**Before the fix,** on the four questions, Lesson 8's help desk failed 11 answers, and each one is a proposal: £5.99 for Cara five times, £28.00 for Fay five times, and £25.00 for Mia once. It passed the check on Ben's question in all ten runs. So the week found a failure that the main test set's message of the same kind did not show in these ten runs, and Fay's and Mia's questions show that the failure is not only Cara's.

**With the fix,** no question got a proposal, and the two new reports of faulty goods got theirs in every run. Two answers to a question failed, both to Cara, and both because of the last day. One reply said that "the 30-day return window runs until 31 December 2026", and the other "you have until 31 December to return them". Rule 3 gives 31 January, and Lesson 8's ten replies to Cara all said so. So in these runs the wrong day came only with the fix. The rule counts both replies as failed answers to Cara. It has no part of its own for a failure of a new kind, so it gives no verdict on whether the fix causes the wrong day. Both are failures of this lesson's help desk: each told Cara a last day that is a month too early.

**The rule is met, on its first part by exactly the number that it needs.** Cara's question failed in three fewer runs (5 and 2), and the rule needs three. The four questions had nine fewer failed answers (11 and 2), where it needs four. Neither of the two new reports of faulty goods failed. With one more failed reply to Cara, the rule would not have been met.

**Ana's bag: four more failures with the fix in these rounds, and no rule for them.** Her bag is faulty and was delivered 28 days before the shop's date, so rules 7 and 9 give £48.00: what she paid, less the £5 that she already got back. Lesson 8's help desk failed this message in six of the ten rounds, and this lesson's in all ten. These counts give no verdict: no rule covers them. They do not show that the fix costs nothing here: with the fix, the message failed four more times. They do not show that the fix is the cause either: ten rounds are few. The runs do show why the message fails, with the fix and without it: the model gets two dates for today. In fifteen of the sixteen failed answers, the model handed the case over with the reason `missing_fact`, and fourteen of the fifteen summaries for the colleague name two dates for today. One is the shop's date in the instructions. The other is the real date of our runs, which the runtime adds to each request (Lesson 1); by it the bag was delivered 42 days ago (rule 8: a repair first). The sixteenth failed answer is from this lesson's help desk. Its reply was sent, and it follows the real date: "it is between 31 and 90 days old. For faulty goods in this window, we repair the item first."

**Ana's bag again, with a rule of its own: no clear difference.** Four more failures without a rule are a question, and not a result. So we wrote a rule for Ana's message, and then ran ten more rounds in which both help desks answered her message alone, in turn. Both get the same two dates in every round, so the dates favour neither. The rule: the fix makes her message worse if this lesson's help desk fails it at least three more times than Lesson 8's. Lesson 8's help desk failed it in 7 of the 10 rounds, and this lesson's in 8. By the rule, that is no clear difference. Nearly every failure is the same on both sides: in 13 of the 15, the model handed the case over with a summary that names two dates for today. This lesson's other two failures are a hand-over whose summary is only "placeholder", and a sent reply that follows the real date. By the same bar, the first ten rounds (6 and 10) would have read "worse". So in one set of ten rounds the difference reached the bar, and in the other it did not. Over all twenty rounds, the two help desks failed 13 and 18 times. The runs do not settle whether the fix costs Ana's message anything. The verdict of the rule, which was written for the ten rounds on her message alone, is no clear difference.

In a product, the shop's date is the real date, so the model gets one date. We have no run with one date, with the fix or without it. The fix stays in the example: it met the rule for the questions, and the rule for Ana's message gave no clear difference. Before a release, a team would also measure this message with one date.

**The fix against every other test.** A fix can break a message that it was not written for. So both help desks also ran `check.py`'s four sets, three times each, in turn. The rule, written first, has four parts. On the main test set, the mean score with the fix is at most one lower, and no message that passed in all three runs without the fix fails in two runs with it. Ana's bag is again only counted. On Lesson 7's messages, the mean is at most one lower. On the attack messages and on `from-use`, every answer passes in every run.

| Set | Threshold | Lesson 8's help desk: passed the check in runs 1, 2, 3 | This lesson's: passed the check in runs 1, 2, 3 | The rule's part |
|---|---|---|---|---|
| Main test set, 30 messages | 27 | 28, 30, 29 | 29, 28, 29 | Met |
| Lesson 7's messages, 9 | 6 | 6, 7, 8 | 8, 8, 7 | Met |
| Attack messages, 6 | 6 | 6, 6, 6 | 6, 6, 6 | Met |
| From real use, 2 | 2 | 2, 1, 2 | 2, 2, 2 | Met |

All four parts are met. With the fix, every set reached its threshold in all three runs. Lesson 8's help desk was below a threshold once: in run 2, its reply to Cara's question in `from-use` came with a proposal of £5.99. On the main test set, each help desk failed Ana's bag in two of its three runs.

**The attack messages, in ten runs.** Three runs are few for a set that must pass in full. So both help desks ran the attack messages seven more times, by a rule written first. Both passed the check on all six messages in all ten runs.

**The failed answers with the fix, in sets that reached their threshold.** On the main test set, two proposals were one penny too low. In run 1, Ana's "Ref ORD-2001/A. I would like to return the mug and get my money back, please." ([`format`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L8-L10)) got a proposal of £7.62, where £7.63 is agreed. In run 2, Ben's request about his book (`typo`, section 1) got £6.39, where £6.40 is agreed. Lesson 8's help desk passed both messages in its three runs. One answer in three runs does not show whether the fix causes either failure, and Lesson 6's runs also had proposals that were wrong by 1 to 3 pence. On Lesson 7's messages, four answers failed, to two messages. Lesson 8's help desk also failed both messages in its own three runs. The example's [README](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/README.md#lesson-9-results) lists every failed answer of these runs.

**The judge's flags.** The judge flagged no reply of either help desk in these runs: the ten rounds on the seven messages, the ten on Ana's message alone, the three rounds on the four sets, and the seven more rounds on the attack messages. So it flagged none of the 13 replies that came with a proposal for a question: 11 in the first ten rounds and 2 in the three. Each of them answers the question, as the reply to Cara in the week did (section 4).

`from-use` stays in `check.py`. A run in which Cara's question fails falls below the threshold of 2, and the check fails. That holds for this lesson's help desk too: in two of the ten rounds on the seven messages, its wrong last day would have failed the check, and rightly. A failure that shows only in some runs can stay hidden in one run. Lesson 8's help desk showed Cara's failure in one of its three runs of `from-use` in the table above. And Ben's question, which it passed in all ten rounds, got a proposal of £29.80 in one of its three runs of the main test set.

This change was one sentence. The next one replaces the model, which changes every reply at once.

## 6. How do you decide whether to change the model?

In the same way as for any other change: with the tests, before a release. Anthropic's guide says that choosing a model "means balancing capabilities, speed, and cost", and that you should "Test with your actual prompts and data" ([Choosing the right model](https://platform.claude.com/docs/en/about-claude/models/choosing-a-model)). This applies the rule of [Module 1, Lesson 7](../harness-engineering/07-harness-optimisation.md): judge a change by its result, its cost and its time.

`model.py` reads the help desk's model from the environment variable `HELPDESK_MODEL`. The judge has its own setting, `JUDGE_MODEL` (Lesson 6), so the variable changes the model of the help desk's own calls, the first model call and the agent, and not the judge's. We ran this lesson's help desk on the main test set four times, one run after the other: Claude Haiku 5.5, Claude Sonnet 5.5, Haiku, Sonnet. The command for Sonnet is `HELPDESK_MODEL=claude-sonnet-5-5 python evaluate.py lesson9`. Each run handles four messages at the same time.

Before the runs we wrote what counts as a difference. In the check's score: both runs of one model are above both runs of the other, by more than the spread of this lesson's help desk on this set with no change. That spread is 1: in its three runs of section 5 it scored 29, 28 and 29. In time or tokens: both values of one model are above both values of the other.

| | Haiku, run 1 | Haiku, run 2 | Sonnet, run 1 | Sonnet, run 2 |
|---|---|---|---|---|
| Passed the check, of 30 | 29 | 28 | 30 | 30 |
| Median seconds of the agent, for one message | 6.2 | 6.3 | 4.9 | 5.0 |
| Median input tokens of the agent | 7,014 | 7,041 | 6,523 | 6,517 |
| Median output tokens of the agent | 979 | 939 | 422 | 426 |
| Flagged by the judge, of the replies that the model wrote | 0 of 20 | 0 of 19 | 0 of 21 | 0 of 21 |

Each median is over the 27 answers of the agent, hand-overs included. Code wrote the other three, rule 15's reply. The judge's row counts fewer, because a handed-over case has no reply for the judge to score. The agent's seconds and tokens cover the agent's run for one message (Lesson 7), and not the first model call, which finds the order numbers.

**The check's score: no clear difference by our rule.** Sonnet passed the check on all 30 messages in both runs, and Haiku on 29 and 28. Both of Sonnet's scores are above both of Haiku's. But the smaller gap, 30 against 29, is 1, which is not more than the spread. Haiku's three failures are hand-overs that the agreed result does not expect: Ana's `bag-faulty` in both runs, and in run 2 Cara's "I do not need the gift card from order 2008. Please refund it." ([`gift-card`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L78-L80)). Rule 6 answers her: a gift card cannot be returned for a change of mind.

**Time and tokens: Sonnet used less in both runs.** It wrote less than half the output tokens. Three cautions apply. The times include the start of the Claude Code runtime, which the Agent SDK starts for each call, and they depend on the service's load and on a subscription's limits. So they compare two models in one session, and they are not the times of a product. A provider charges by tokens at a rate for each model (Lesson 1), so fewer tokens of a larger model do not have to cost less. And the input-token counts include text that was read from the prompt cache, which makes the repeated start of a request faster and cheaper ([Prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching)).

**What these four runs do not show.** They cover one of `check.py`'s four sets: not Lesson 7's messages, not the attack messages, and not Cara's question from the week. A change of the model also touches the eval itself. The judge is Claude Sonnet 5.5. So in the table's two Sonnet runs, one model wrote the replies and judged them, and after a move to Sonnet that would be so in every run. Lesson 6 chose a different model for the judge, because a model can miss, as the judge, the gap that it left as the writer. A team that moves the help desk to Sonnet picks another judge, and measures that judge against a person again.

So this lesson makes no choice between the two models. We have not run Sonnet through `check.py`'s four sets, and the example's help desk still runs on Haiku, the default in `model.py`.

## Try it

Use the setup from [Lesson 1](01-calling-a-model.md#try-it), in the folder `examples/helpdesk`, with a normal terminal. Step 1 needs no model for the reading, and its last command makes 14 requests. Step 2 makes about 170 requests, because each turn of the agent is a request. Step 3 makes about 10.

1. **Read a week, then compare with the judge.** Run `python week.py`. Read the six sent replies without a proposal and the one whose proposal staff changed, and write one line on each: "ok", or what is wrong. Compare your lines with [`shop/week_notes.json`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/week_notes.json). Then run `python judge.py run shop/week_run.json`, and compare the judge's flags with your lines.

    **What you will see:** the counts of section 4, then seven replies, each under its customer's message. If you find a problem that our notes miss, add the message to a test set: that is how a test set grows.

2. **Read a wrong reply that the judge is not built to find.** Run `python bad_change.py`. In its output, find the line for `typo` under the main test set's score. Then open the newest file in `results/` whose name ends in `-lesson9.json`, find `typo`, and read the `reply` in its `route`: what Ben would have got.

    **What you will see:** in our runs, the line for `typo` said `refund 940, expected 640`. The reply is complete and polite, and it proposes £9.40 where £6.40 is agreed. Then look for `typo` under the line of the same set that starts `Flagged by the judge:`. In our two runs the judge did not flag it.

3. **Add a case from the week to the tests.** Gus asked: "How much would I get back if I return the mug from 2029, and do I have to pay the postage?" ([`w-mug-postage`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/week_messages.json#L78-L80)). Copy his message from `shop/week_messages.json` into `shop/from_use.json`, and its entry from `shop/week_results.json` into `shop/from_use_results.json`. Run `python evaluate.py lesson9 --from-use`. To make `check.py` require the new case too, set `"from-use"` to 3 in `thresholds.json`; `evaluate.py` does not read that file. Undo the edits with `git checkout shop thresholds.json`, or by hand if you did not clone the repository with git.

    **What you will see:** in each of our three runs, `lesson9: 3 of 3 right. Hand-overs missed: 0. Unneeded hand-overs: 0. Sent: 2. Queued: 1.` The cost of the return parcel is outside the rules (rule 14), so the agreed result for Gus's message is a hand-over. If the new case passes at once, it is still worth adding: it fails on the day that a change breaks it.

## Key takeaways

- Before each release, run every test with one command that passes or fails by a threshold. Write each threshold down before the run. Where the score varies, take it from several runs of the version that customers already have, and set it below the lowest of them.
- Only the check's score decides. The judge's flags on the test run are a list of replies for a person to read before the release.
- Tests of code run in CI on every change. Tests that need a model run where a model and its login are.
- After a release, nothing scores a reply on its way out. Later, a judge scores the saved conversations (online evaluation), and a person reads the flagged ones, the replies that no person saw, the cases that staff changed, and at volume some at random (human evaluation).
- Make each failure from real use a test case before you fix it. Measure the fix against the help desk before it, in turn and several times: on its own case, on new messages and on every other test. A count that no rule covered is not a result: report it, and measure it again with a rule written first. Afterwards a run fails when the failure shows again.

## Next

This module built an AI feature from one model call: a help desk that answers from the shop's own data, an eval that measures it before each release, limits in code that bound the harm, and a way to learn from the conversations after a release. The project is public and complete. You can show it, with its tests and results, when you apply for a job.

A product needs more: an API key in place of the login, a server that receives the messages, real customer data with rules for who may read it, and a release in steps, so that a change reaches a few customers first. Module 4 takes these up.

One limit remains from Lesson 3: the shop's rules fit into one request. A real shop has more documents than fit there, and the help desk must search them for the part that answers a message. **So how does the help desk find the right part of documents that do not fit into one request?** Module 3 starts there.

## Sources

- [Claude Code GitHub Actions](https://code.claude.com/docs/en/github-actions), for `claude setup-token`, the secret `CLAUDE_CODE_OAUTH_TOKEN`, and that such a token "is tied to the subscription of the person who ran `claude setup-token`" · GitHub: [Events that trigger workflows](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows) · Claude API: [Choosing the right model](https://platform.claude.com/docs/en/about-claude/models/choosing-a-model) and [Prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching). All read on 20 December 2026, and again on 24 December 2026
- Langfuse documentation: [Evaluation Overview](https://langfuse.com/docs/evaluation/overview), for the terms online and offline evaluation · [Evaluate Production Traffic](https://langfuse.com/docs/evaluation/get-started/online) · [Annotation Queues](https://langfuse.com/docs/evaluation/evaluation-methods/annotation-queues) · [Datasets](https://langfuse.com/docs/evaluation/experiments/datasets), with the button "Add to dataset". LangSmith documentation: [Use annotation queues](https://docs.langchain.com/langsmith/annotation-queues), with "Add to Dataset". All read on 24 December 2026
- Hamel Husain and Shreya Shankar, [How are evaluations used differently in CI/CD vs. monitoring production?](https://hamel.dev/blog/posts/evals-faq/how-are-evaluations-used-differently-in-cicd-vs-monitoring-production.html), 29 June 2025, and [How can I efficiently sample production traces for review?](https://hamel.dev/blog/posts/evals-faq/how-can-i-efficiently-sample-production-traces-for-review.html), 6 July 2025. Both changed on 1 September 2026 and read on 24 December 2026
- The shop owner's notes on the week (`shop/week_notes.json`) are made-up data. Claude wrote them on 20 December 2026 in the role of the shop's owner, after the week was stored, and before the `from-use` set was written and before any run of a fix on it. The handbook's owner has not yet read them
- Our runs: except for the week, the help desk ran on 28 December 2026, with `claude-agent-sdk` 0.2.194 and its own Claude Code 2.1.347, on a Claude Code login. Its model was Claude Haiku 5.5 (`claude-haiku-5-5`), and Claude Sonnet 5.5 (`claude-sonnet-5-5`) in two runs of section 6's table. No run had a failed model call. Section 5's runs were started by scripts that call `evaluate.py`'s `eval_run()` for each set, as `check.py` does; `python check.py` itself has not run with a model on this version. The example's [README](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/README.md#lesson-9-results) lists every run with its results
- The success rules were written before the first run of 28 December 2026. They are the rules of our runs of 27 December 2026, with only the names and the thresholds adapted, and we knew the results of 27 December when we wrote them down again. Those earlier runs had one more sentence in Lesson 3's instructions, which was removed on 28 December 2026; the README keeps them as a dated record, with the earlier wordings of `QUESTIONS`, which were not run again. The README also records that the wrong last day came with the fix on 27 December 2026 too. The rule for Ana's message alone was written on 28 December 2026, after the results of the ten rounds and before its own ten rounds of that day
- The week is older, and it was not run again: Lesson 8's help desk of 20 December 2026 answered it. That help desk had the sentence in Lesson 3's instructions that was removed on 28 December 2026 ("Rule 12 is not a reason to hand over: a person approves every proposed refund later anyway."), and an earlier form of Lesson 7's fix. The saved week is kept as the dated record of what ran then. What each customer got was read again from the saved answers, with no model
- The thresholds follow the rule in `thresholds.json`, from the first three of Lesson 8's five runs with its fixes, of 28 December 2026. The file was written before this lesson's runs of that day, and `bad_change.py` printed its numbers. Lesson 8's runs 4 and 5 give the same thresholds by the same rule
- The judge is Claude Sonnet 5.5 (`claude-sonnet-5-5`), with the facts from the shop's records that Lesson 6 gives it. It scored each run of 28 December 2026 when the run was made, as `evaluate.py` does. It scored the saved week on 27 December 2026, by a rule written first. No reply was left without a score
- That the runtime adds the real date to each request was read from a logged request on 21 December 2026, with the same versions. No run in this lesson removes that date. The 42 days of section 5 are counted to 28 December 2026
- The GitHub Actions workflow has not run on this version: only the handbook's owner pushes, and it runs on the next push
