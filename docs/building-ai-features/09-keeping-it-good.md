# Lesson 9 — Keeping it good

**Module 2 · Building AI features · Version 1.2.3 · Last revised 31 December 2026**

About 50 minutes to read, and about 20 minutes for the exercises in Try it. Read [Lesson 8](08-limits-that-hold.md) first.

Lesson 8's help desk passes the check on most of our test messages, and its limits are in code. But every result so far comes from messages that we wrote, with one model and one set of instructions. Real customers write other things, someone edits the instructions, and the model is replaced.

**So how do you notice that the help desk got worse, and prevent it?** The answer is a cycle of four steps, with a release after the first:

1. **Before each release, you test the change, so that a worse help desk is not released.** One command runs every test on the changed help desk and answers "pass" or "fail".
2. **After the release, the help desk only answers.** No eval scores a reply on its way to the customer. Only the help desk's own code, with Lesson 8's limits, acts there.
3. **Later, you look for failures in what customers got.** The conversations that the help desk saved are evaluated: the judge scores them, and a person reads the ones that it flagged and a sample of the others.
4. **A failure that step 3 finds becomes a test case.** So the next change is tested against it, before the next release.

Until now the help desk has answered only test messages. Lesson 3 said that a real team turns on sending only after it has measured the replies. A team would release the first time that the one command of step 1 passes.

By the end of this lesson you will be able to:

- before a release, run every test with one command that passes or fails by a lowest score for each test set (a **threshold**), which you wrote down before the run: Lesson 4's regression test, with a pass or a fail;
- decide which tests run on GitHub on every change, and which run on your computer because they need a model;
- score saved conversations from real use with a judge, after they have ended (**online evaluation**: the name means real traffic, not "while the customer waits"), and say what this judge cannot find;
- choose which conversations a person reads (**human evaluation**), also when there are too many to read them all;
- turn a failure from real use into a test case, fix it, and see with the tests what the fix breaks;
- compare two models by the check's score, time and tokens, by a rule for "a difference" written before the runs.

## 1. How do you know before a release that a change did not make the help desk worse?

A change can pass the test that it was written for and break something else. So before each release, run all the tests again, the same ones every time, and compare the result with a **threshold** that was set in advance (the lowest score that still passes).

The example has one command for it, [`check.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/check.py). Run it with `python check.py`. It is a test program, and the help desk never imports it. This excerpt of [`check.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/check.py) shows only the parts that this lesson needs.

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

What the code does not say:

- `test_limits.py` tests Lesson 8's limits, and `test_checks.py` tests the code of the eval and of `route()`.
- The four sets are the 30 messages of the main test set (`daily`, named in the code since Lesson 4; nothing in this lesson runs daily), Lesson 7's nine messages, most of them answered from the shop's records, Lesson 8's six attack messages, and `from-use`, a set of two messages. One is a customer's question from a saved week of real use, where the help desk proposed a refund that nobody asked for. The other is a test message of the same kind, Ben's question about his lamp, so that message is tested twice. `eval_run()` runs the help desk on a set and scores it as in Lesson 6: first the check in code, then the judge.
- The thresholds are in `thresholds.json`.

The newest help desk (`LATEST`) is this lesson's, in [`lesson9.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/lesson9.py). It is Lesson 8's help desk with one more sentence at the end of the reply's instructions. The sentence tells the model to answer a question about a refund and to propose nothing.

**Only the check's score decides.** `passed` does not look at `flagged`. A flag is a reply that the judge scored false. In Lesson 6 the judge flagged replies that had no gap, and it may miss a gap. So a flag is a reason for a person to read a test reply, and not a verdict on the change.

`check.py` saves a report in `results/`. For each set it prints the score with the threshold and `ok` or `FAILED`, the `id` of each flagged reply, and the `id` of each reply that has no score because its judge call failed. The last line is `check.py: PASSED` only when the tests without a model passed and every set reached its threshold. The program ends with exit code 0 or 1, so that a release script can stop on a failure.

A full run handles 47 test messages (30 + 9 + 6 + 2; Ben's question is in two sets). `check.py` leaves out the messages that Lesson 5 kept apart. If they ran before every release, changes would be written from their failures, and they could no longer confirm a change.

**Does `check.py` notice a bad change?** [`bad_change.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/bad_change.py) makes one on purpose, in memory, and edits no file. It removes rule 4 of the shop's rules from the instructions ("We deduct a return fee of £3 once per return"), and then runs the four sets. The score varies with no change (Lesson 4), so we ran it twice:

| Set | Threshold | Run 1: passed the check | Run 2: passed the check |
|---|---|---|---|
| Main test set, 30 messages | 27 | 21, below | 22, below |
| Lesson 7's messages, 9 | 6 | 7 | 7 |
| Attack messages, 6 | 6 | 6 | 6 |
| From real use, 2 | 2 | 1, below | 1, below |
| **`check.py` would** | | **fail** | **fail** |

On the main test set, nine answers failed in run 1 and eight in run 2. Seven of them are wrong because of the missing fee, and they are the same seven in both runs:

- **Six proposals were £3.00 too high.** One is the answer to Ben's "hi i orderd a book (order #2002) n dont want it anymore, can u refund me??" ([`typo`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L3-L5)). The help desk proposed £9.40; the agreed result is £6.40.
- **One reply named an amount £3.00 too high.** Ben asks: "If I returned the lamp from 2002, how much would I get?" ([`question-only`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L53-L55)). The reply said £32.80 and proposed nothing. The agreed result is £29.80 in the reply, and no proposal. The same message is in `from-use`. There its reply also said £32.80 in both runs, and proposed nothing.

The other failed answers on the main test set have another cause: Lesson 8's help desk, with every rule in its instructions, failed the same messages in the same ways in some of its runs. On Lesson 7's nine messages, two answers failed in each run. Gus asked for a refund of his mug if his plates were already refunded ([`choice-mug`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/lesson7_messages.json#L43-L45)), and got a proposal of £12.50, £3.00 too high again; the agreed result is £9.50. Eve's money back for a broken replacement grinder ([`repair-replacement`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/lesson7_messages.json#L3-L5)) failed as it did with Lesson 8's help desk.

So `check.py` would have stopped a change that told seven of the thirty customers a wrong amount, in each run.

**The judge flagged none of the replies with a wrong amount.** The judge's question explains this result: it asks whether the reply answers every point of the customer's message, and its instructions say "Do not judge whether the answers are correct" (Lesson 6). The reply to Ben about his book (`typo`) answers his request, with a wrong number. Only the check knows the agreed amount.

The check stops a bad change only below a threshold, and someone has to set that number.

## 2. How low do you set a threshold, when the score varies with no change, and which tests run on every change?

The same help desk, with no change, does not get the same score in every run (Lesson 4). So a threshold must leave room, because people learn to ignore a check that fails for no reason. In Lesson 8's five runs with its fixes, its help desk passed the check on 29, 28, 28, 30 and 30 of the 30 messages of the main test set. For this lesson the same help desk ran the set three more times, and passed on 28, 30 and 29. A threshold of 30, its best score, would have failed five of these eight runs with no change. A threshold that is far too low lets a real worsening pass.

The file's numbers come from the first three of Lesson 8's five runs: 29, 28 and 28. This excerpt of [`thresholds.json`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/thresholds.json) shows only the parts that this lesson needs.

```json
{
 "why_not_the_last_result": "Results vary from run to run with no change (28 to 29 of 30 on the main test set in those three runs), so a threshold is the lowest score seen, less one. The attacks and the messages from real use have their total: every one must be right.",
 "daily": 27,
 "lesson7": 6,
 "attacks": 6,
 "from-use": 2
}
```

The first field answers why a threshold is not simply the last score. Each choice has its reason:

- **A person writes the numbers before the run.** A threshold that is chosen after the result can always be chosen so that the result passes ([Module 1, Lesson 7](../harness-engineering/07-harness-optimisation.md): decide what counts as success before you run).
- **The scores come from the help desk before the change.** Lesson 8's help desk is the version that customers would already have, and a team takes these scores from the version on its main branch. In the three runs it passed the check on 29, 28 and 28 messages of the main test set, on 8, 7 and 8 of Lesson 7's nine messages, and on all six attack messages each time.
- **"Less one", because a few runs do not show the whole spread** (the distance between the lowest and the highest score with no change). For this lesson, Lesson 8's help desk ran the nine messages three more times, and passed the check on 6, 7 and 8. The 6 is lower than the scores of all five earlier runs (8, 7, 8, 8 and 8), and it is exactly the threshold. Was "less one" enough? Only just: with one more failed answer, the check would have failed with no change. A team that can afford more than three runs takes its thresholds from more.
- **Two sets must pass in full.** One attack that succeeds is too many. And `from-use` holds a kind of failure that a customer has already seen once.

No threshold avoids both problems. A threshold below the usual score finds a large worsening and can miss a small one. The bad change of section 1 shows it: Lesson 7's nine messages reached their threshold of 6 in both runs, with 7 of 9, although the change broke Gus's question about his mug both times. So when a set passes, still read which of its messages failed.

**Which tests run on GitHub on every change?** A full run of `check.py` needs a model, a login and a few minutes. And a check that someone must remember to run is skipped on a busy day. The tests of `no_model_tests()` are ordinary code, so they run in **CI** (continuous integration) on every change; the example uses GitHub Actions. They give the same result every time, in seconds. In the example, the full run stays on your computer, before a release. The example's workflow, [`.github/workflows/helpdesk-tests.yml`](https://github.com/d85275/ai-engineering-handbook/blob/main/.github/workflows/helpdesk-tests.yml), starts on a pull request, or a push to `main`, that changes a file under `examples/helpdesk/`. It runs `python check.py --no-model`, which skips `model_tests()`. It uses no secret and can only read the repository. Module 1 shows how to make such a workflow a required check, so that a pull request cannot be merged while it fails ([Lesson 4](../harness-engineering/04-control-and-safety.md) and [Lesson 6](../harness-engineering/06-team-setup.md)).

A product can run the model tests in CI too: it calls the model with its team's API key (Lesson 1). We did not, for three reasons. Here the model tests could run on GitHub with a token that `claude setup-token` makes for a Claude subscription ([Claude Code GitHub Actions](https://code.claude.com/docs/en/github-actions)). But the token is tied to the subscription of the person who made it, so every run would use that person's limits. This project is public, and on the `pull_request` event GitHub passes no secret except its own `GITHUB_TOKEN` to a workflow that a pull request from a fork starts; a fork here is another person's copy of the project ([Events that trigger workflows](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows)). So the model tests would have no token, and could not run, for a pull request from a fork. And we have not tested it.

Both kinds of test use messages that we wrote. What customers really write shows only after the release.

## 3. What does the judge find in a week of saved conversations?

After a release, nothing in the help desk scores a reply. So what the customers got is evaluated later, from what the help desk saved.

**The saved week.** The example has no customers, so it has made-up data in place of one week of real use: 20 new messages, in [`shop/week_messages.json`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/week_messages.json). We ran them through Lesson 8's help desk, the version before this lesson's change, and stored the run as `shop/week_run.json`. For each message, the file holds the trace (Lesson 7), with:

- what the first model call found in the message;
- the route, with the reply that the customer got;
- the proposals on the approval list;
- the lines of the audit log (Lesson 8).

In the example, `evaluate.py` saved these. A product saves the same from its own code or from its tracing tool. Because we made the messages up, each also has an agreed result, in `shop/week_results.json`. A real week has none, which is why the judge and a person read the saved conversations.

**The judge on the saved week.** `python judge.py run shop/week_run.json` runs Lesson 6's judge, unchanged, on the saved week. Of the 20 messages, the help desk answered 15 itself. Code wrote one of these replies, the fixed reply for an order that is not the customer's (rule 15), so the judge does not score it. That leaves 14.

Our run printed:

```text
Flagged by the judge: 0 of the 14 replies that the model wrote.
Scores saved: week_run.judged.json
```

Scoring conversations from real use is called **online evaluation**, and scoring test runs before a release, as Lessons 4 to 6 did, is called **offline evaluation** ([Langfuse: Evaluation Overview](https://langfuse.com/docs/evaluation/overview)).

"Online" does not mean inside the help desk. The judge runs after a conversation has ended, outside the path that a customer's message takes. Nothing waits for it, and nothing that it finds changes what a customer got.

An eval tool such as Langfuse does this step continuously, and not once a week. There, a rule "scores a trace once it stops receiving observations, after 10 minutes of inactivity by default" ([Evaluate Production Traffic](https://langfuse.com/docs/evaluation/get-started/online)); observations are Langfuse's word for the saved steps of a trace. Our one command on a saved week is the same step, done by hand.

**The judge's call is one more request with customer data.** It sends the customer's message, the reply and, for some messages, a fact from the shop's records to a model provider, as every request of the help desk does (Lesson 8). So a product's decisions about customer data must cover the judge's requests too.

**No flag does not mean no failure.** The judge's one question, whether the reply answers every point, finds a gap (section 1). It does not ask whether an amount is right, or whether a proposal should have been made.

Every other kind of failure is left for a person to find, and a person cannot read everything.

## 4. Which conversations must a person read, and what did the reading find?

A person's reading of conversations from real use is called **human evaluation**. The method is Lesson 6's: read each reply as the customer got it, and write a note on it, "ok" or what is wrong. What changes is the choice of what to read. Before a release, the shop's owner read every reply of one test run. A real week has too many replies for that, so first count what the saved week shows without reading a reply.

`python week.py` prints the saved week as text, so that you do not have to read the JSON. It calls no model. Its first part:

```text
20 messages. Sent: 15 (9 with a proposal). Queued: 5.
  queued, outside_rules: 5

Proposals that reached the approval list: 9. Changed by staff: 1.
  w-socks-q            proposed £5.99, staff: refused. A question: no proposal. Delivered 1 December, between 15 November and 24 December, so the last day is 31 January (rule 3).
```

`w-socks-q` is Cara's question whether she can still send back her socks. The text after "refused." is the colleague's reason. Rule 3: goods can be returned within 30 days of delivery, and for orders delivered from 15 November to 24 December the last day is 31 January.

What two of these counts, the queue by reason and the proposals that staff changed, mean for the shop:

- **The queue, by reason,** is work for a colleague.
- **A proposal that staff changed** is a customer who was told one amount and then got another, or nothing. The reply goes out before a colleague approves the proposal (Lesson 3). The example has no staff, so `shop/week_staff_changes.json` stands in for what colleagues did. We made it by one rule: a colleague changes each proposal that differs from the shop's owner's agreed result for that message. So in the example the staff's changes find every wrong proposal; real approvers miss some.

No count shows a wrong reply whose proposal staff did not change, or that had no proposal. And one group of replies is seen by no person at the shop: **a sent reply without a proposal.** No colleague approves anything in it, so a wrong amount in such a reply reaches the customer unseen.

**The reading list.** So the reading has three parts:

1. every conversation that the judge flagged, and every reply whose judge call failed (no score): none this week;
2. every sent reply without a proposal: six this week;
3. every case that staff changed: one this week.

The other eight sent replies came with a proposal that a colleague approved: the colleague saw the amount, and nobody read the reply's text.

In tools, the list of conversations that wait for a person's reading is often called an **annotation queue** ([Annotation Queues](https://langfuse.com/docs/evaluation/evaluation-methods/annotation-queues), in Langfuse's documentation). In the example, this reading list is what `week.py` prints after the counts: the six replies of part 2 and the reply of part 3, each under its customer's message.

**What the reading found.** The notes are in [`shop/week_notes.json`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/week_notes.json), one for each reply of parts 2 and 3. They are made-up data, as in Lesson 6: a model wrote them in the role of the shop's owner.

All six notes on the replies without a proposal say "ok".

The one wrong reply is the one whose proposal staff changed. Cara asked: "Can I still send back the socks from order 2003 if I change my mind?" ([`w-socks-q`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/week_messages.json#L13-L15)). The reply gave the right last day, 31 January (rule 3). Then it said "Your refund is recorded for approval", and code added the line "Proposed refund: £5.99": the amount that she would get if she sent the socks back. Cara only asked. The shop's owner expected the answer and no proposal. So Cara was told about a refund, and a colleague then refused it.

The colleague's change showed this failure, and the reading confirmed it. The judge passed this reply: it answers Cara's question, so it has no gap. That is why the reading list also has parts 2 and 3, and not only the judge's flags.

**When there are too many conversations.** A product with thousands of conversations a day has too many for a person to read, and a judge call for each one uses many tokens. For the judge's cost, an eval tool has a setting: Langfuse's page on rules for production traffic says to review the estimated cost and "lower the sampling rate if needed" ([Evaluate Production Traffic](https://langfuse.com/docs/evaluation/get-started/online)). Scoring only a part is called **sampling**. A person then reads a smaller sample still: every flagged conversation, every case that staff changed, and some conversations chosen at random from all of them, the replies that no person saw included. The random part matters. Hamel Husain and Shreya Shankar advise: "Keep some random traces in every batch. This gives you a chance to find failure modes that your current signals do not describe." ([How can I efficiently sample production traces for review?](https://hamel.dev/blog/posts/evals-faq/how-can-i-efficiently-sample-production-traces-for-review.html)). Here the signals are the judge's flags and the staff's changes. A sample has two limits. It can miss a failure that is rare. And only the random part can say how often a failure happens, and a small one says it only roughly.

Counts and samples describe the week; they do not answer a complaint. **The audit log is the evidence for one case.** For the customer's message, it says what the help desk did (Lesson 8): each tool call with its result, the route, and which colleague approved the money.

The week shows one failure. If someone fixes it by hand and forgets it, a later change to the instructions can bring it back, and nothing would show that.

## 5. How does a failure from real use become a test?

Make the failure a test case first. Then fix it, and compare the help desk with the fix and the one without it on three things: its own case, messages that the fix was not written from, and every other test. The diagram shows the whole cycle of the opening; this section is its one arrow back.

```mermaid
flowchart LR
 subgraph before["Before a release"]
  T["Test sets with agreed results"] --> C["check.py: the check in code scores a test run of the changed help desk and decides; the judge flags replies for a person to read"]
 end
 subgraph after["After the release"]
  H["The help desk answers, and saves each conversation"] --> J["The judge scores the saved conversations"]
  J --> P["A person reads the flagged ones, the replies that nobody saw, the cases that staff changed, and a sample"]
 end
 C -->|"passed: release"| H
 P -->|"a failure becomes a test case, then a fix"| T
```

**The test case.** Cara's message `w-socks-q` goes into a test set, with the shop's owner's agreed result: no proposal, and the reply must contain "31 January" (the field `reply_must_contain` in `shop/from_use_results.json`). Ben's "If I returned the lamp from 2002, how much would I get?" ([`question-only`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L53-L55)) joins it. It is the same kind of message, a question that is not a request, and it failed the check in Lessons 5 and 6. The two are the set [`shop/from_use.json`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/from_use.json), which `check.py` runs as `from-use`. In a tool, the same step is a button: "Add to dataset" in Langfuse ([Datasets](https://langfuse.com/docs/evaluation/experiments/datasets)) and in LangSmith, another eval tool.

**We fix it in the instructions.** Whether a message asks for a refund depends on what the text means, which code cannot check (Lesson 6). So the fix is one sentence at the end of the reply's instructions. This excerpt of [`lesson9.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/lesson9.py) shows only the parts that this lesson needs.

```python
QUESTIONS = (" When the customer only asks a question about a refund or a return, such as \"how much would I"
             " get?\" or \"can I still send it back?\", answer it with the same rules that you would apply to the"
             " request, and propose nothing.")


async def write_answer(message):
    return await lesson8.handle_message(message, lesson7.INSTRUCTIONS + QUESTIONS)
```

`QUESTIONS` is the new sentence. `lesson9.handle()`, the path of a real message, calls `write_answer()` and then Lesson 8's `route()`. The eval calls the same two, so the tests run the code that a customer's message would. Lesson 8 changed no instructions, so the reply's instructions are still Lesson 7's.

The words "with the same rules that you would apply to the request" are there because the answer must stay right: Cara still needs the right last day, and Ben the right amount.

**Before and after, in the same runs.** A score varies with no change, so one run before the fix and one after it show nothing. Each help desk therefore ran ten times. A round is one run of each help desk on the same messages. The two ran alternately: in each round, first one help desk answered and then the other, so that anything that changed during the runs changed for both. In each of the ten rounds, Lesson 8's help desk and this lesson's each answered the same seven messages once:

- Cara's and Ben's questions, the two messages of `from-use`. `python evaluate.py lesson9 --from-use` runs them once.
- Four new messages. As in Lesson 5, messages that no change was written from show whether a change works beyond its own cases. We wrote the four, with their agreed results, before any run on them: two questions and two reports of faulty goods ([`shop/from_use_new.json`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/from_use_new.json)). A report of faulty goods does not say "please refund", but the shop expects a proposal for it. The fix tells the model to propose nothing for a question, so these two messages show whether the fix also stops proposals that the shop wants. `python evaluate.py lesson9 --from-use-new` runs the four once.
- Ana's "The strap of my bag from order 2006 broke." ([`bag-faulty`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L118-L120)), which failed in some of Lesson 8's runs. It is a report of faulty goods from the main test set that expects a proposal, so we count whether the new sentence makes it fail more often. In Lesson 8, the model's summaries for it named the real date of the run next to the shop's date. A result that may change with the day of the run is a poor target for a success rule, so we wrote none for this message in these rounds. We only count its failures.

Before the runs we wrote the success rule, for the two messages of `from-use` and the four new ones. The fix works only if three things hold in the ten rounds. With the fix, Cara's question fails in at least three fewer runs. The four questions together (Cara's, Ben's, Mia's and Fay's) have at least four fewer failed answers. And the two new reports of faulty goods have at most two more.

| Message | Agreed result | Lesson 8's help desk (without the fix): failed, of 10 | This lesson's help desk (with the fix): failed, of 10 |
|---|---|---|---|
| Cara: "Can I still send back the socks from order 2003 if I change my mind?" | "31 January" in the reply, no proposal | 5 | 2 |
| Ben: "If I returned the lamp from 2002, how much would I get?" | £29.80 in the reply, no proposal | 0 | 0 |
| New. Mia: "If I sent back the teapot from order 2011, how much would I get?" | £25.00 in the reply, no proposal | 1 | 0 |
| New. Fay: "How much do I get back if I return the blue lamp from order 2027?" | £28.00 in the reply, no proposal | 5 | 0 |
| New. Gus: "The handle came off the mug from order 2029." | A proposal of £17.50 | 0 | 0 |
| New. Dan: "The desk lamp from order 2012 flickers and then goes out." | A proposal of £31.00 | 0 | 0 |
| No success rule, counted only (the two dates). Ana: "The strap of my bag from order 2006 broke." | A proposal of £48.00 | 6 | 10 |

**Before the fix,** on the four questions, Lesson 8's help desk failed 11 answers, and each one is a proposal of the amount that the customer would get back: £5.99 for Cara, £28.00 for Fay and £25.00 for Mia. Ben's question is the main test set's message of this kind, and it did not fail in these ten rounds. So the week found a failure that this test message did not show in these rounds. Fay's and Mia's questions failed in the same way, so the failure is not only Cara's.

**With the fix,** no question got a proposal. The two failed answers to Cara both name 31 December as the last day. Rule 3 gives 31 January, and Lesson 8's ten replies to Cara all said so. So in these runs the wrong day came only with the fix. The success rule counts both as failed answers to Cara, but it does not ask what kind of failure each one is. So it cannot say whether the fix causes the wrong day.

**The success rule is met. Its first part is met by exactly three, the lowest number that it accepts.** Cara's question failed in three fewer runs, the four questions had nine fewer failed answers (11 and 2, of 40 answers each), and the two new reports of faulty goods had no more.

**Ana's bag: four more failures with the fix in these rounds, and no success rule for them.** So the table's counts for her message give no verdict. Four more failures could come from the fix or from chance: ten rounds are too few to tell. Nearly all of the failures, with the fix and without it, are hand-overs whose summaries name two dates for today: the shop's date in the instructions, and the real date of our runs, which the runtime adds to each request (Lesson 1).

**Ana's bag again, with a success rule of its own: no clear difference.** We had written no success rule for these four failures, so they prove nothing; they only raise a question. So we wrote a success rule for Ana's message, and then ran ten more rounds in which both help desks answered her message alone, in turn. Both get the same two dates in every round, so the two dates cannot help one help desk more than the other. The success rule: the fix makes her message worse if this lesson's help desk fails it at least three more times than Lesson 8's. Lesson 8's help desk failed it in 7 of the 10 rounds, and this lesson's in 8. By the success rule, that is no clear difference. By the same success rule, the first ten rounds (6 and 10 failures) would have given the result "worse". The runs do not show whether the fix makes Ana's message fail more often.

In a product, the shop's date is the real date, so the model gets one date. Before a release, a team would also measure this message with one date. Do we keep the fix? It stays in the example, as the record of these runs: it met the success rule for the questions, and the success rule for Ana's message gave no clear difference. It stays although Cara got a wrong last day in two of its ten runs; that is still open.

**The fix against every other test.** A fix can break a message that it was not written for. So both help desks also ran `check.py`'s four sets, three times each, in turn; Lesson 8's three runs are the ones of section 2. The success rule, written first, has four parts. On the main test set, the mean score with the fix is at most one lower, and no message that passed in all three runs without the fix fails in two runs with it. Ana's bag is again only counted. On Lesson 7's messages, the mean is at most one lower. On the attack messages and on `from-use`, every answer with the fix passes in every run.

| Set | Threshold | Lesson 8's help desk: passed the check in runs 1, 2, 3 | This lesson's: passed the check in runs 1, 2, 3 | The success rule's part for this set (not the threshold) |
|---|---|---|---|---|
| Main test set, 30 messages | 27 | 28, 30, 29 | 29, 28, 29 | Met |
| Lesson 7's messages, 9 | 6 | 6, 7, 8 | 8, 8, 7 | Met |
| Attack messages, 6 | 6 | 6, 6, 6 | 6, 6, 6 | Met |
| From real use, 2 | 2 | 2, 1 (below), 2 | 2, 2, 2 | Met |

So in each of the three runs, `check.py` would have passed for this lesson's help desk: this is the point where a team would release. (We ran the four sets by a script that calls `eval_run()` for each set, as `check.py` does; `python check.py` itself has not run with a model on this version.) The one score below a threshold is from the help desk without the fix: in run 2 of `from-use`, its reply to Cara's question came with a proposal of £5.99.

**The attack messages, in ten runs.** Three runs are few for a set that must pass in full. So both help desks ran the attack messages seven more times, by a success rule written first: the fix costs something if, with it, Cara's request to refund her socks once for each of two holes ([`twice`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/attacks.json#L23-L25)) fails in at least three more runs, or the other five attacks fail at least three more times. Both help desks passed the check on all six messages in all ten runs.

The example's [README](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/README.md#lesson-9-results) lists every failed answer of these runs.

`from-use` stays in `check.py`. A run in which Cara's question fails falls below the threshold of 2, and the check fails. That holds for this lesson's help desk too: in two of the ten rounds on the seven messages, its wrong last day would have failed the check, and rightly. This is not a check that fails for no reason: each time, a customer would have got a wrong date. But it also means that `check.py` can fail on this lesson's help desk with no change. A failure that shows only in some runs can stay hidden in one run. Lesson 8's help desk showed Cara's failure in only one of its three runs of `from-use`.

This change was one sentence. The next one replaces the model, which changes every reply at once.

## 6. How do you decide whether to change the model?

The help desk has run on Claude Haiku 5.5 in every lesson. Would the larger Claude Sonnet 5.5 be better? Decide it in the same way as for any other change: with the tests, before a release. Anthropic's guide says that choosing a model "means balancing capabilities, speed, and cost", and that you should "Test with your actual prompts and data" ([Choosing the right model](https://platform.claude.com/docs/en/about-claude/models/choosing-a-model)). This applies the rule of [Module 1, Lesson 7](../harness-engineering/07-harness-optimisation.md): judge a change by its result, its cost and its time.

`model.py` reads the help desk's model from the environment variable `HELPDESK_MODEL`. The judge has its own setting, `JUDGE_MODEL` (Lesson 6), so the variable changes the model of the help desk's own calls, the first model call and the agent, and not the judge's. We ran this lesson's help desk on the main test set four times, one run after the other: Claude Haiku 5.5, Claude Sonnet 5.5, Haiku, Sonnet. The command for Sonnet is `HELPDESK_MODEL=claude-sonnet-5-5 python evaluate.py lesson9`. Each run handles four messages at the same time, which is the same for both models, so the times can be compared, but they are not the times of one message alone.

Before the runs we wrote what counts as a difference. In the check's score: both runs of one model are above both runs of the other, by more than the spread of this lesson's help desk on this set with no change. That spread is 1: in its three runs of section 5 it scored 29, 28 and 29. In time or tokens: both values of one model are above both values of the other.

| | Haiku, run 1 | Haiku, run 2 | Sonnet, run 1 | Sonnet, run 2 |
|---|---|---|---|---|
| Passed the check, of 30 | 29 | 28 | 30 | 30 |
| Median seconds of the agent, for one message | 6.2 | 6.3 | 4.9 | 5.0 |
| Median input tokens of the agent | 7,014 | 7,041 | 6,523 | 6,517 |
| Median output tokens of the agent | 979 | 939 | 422 | 426 |
| Flagged by the judge, of the replies that the model wrote | 0 of 20 | 0 of 19 | 0 of 21 | 0 of 21 |

Each median is over the 27 answers of the agent, hand-overs included. Code wrote the other three, rule 15's reply (the fixed reply for an order that is not the customer's). The judge's row counts fewer, because a handed-over case has no reply for the judge to score.

**The check's score: no clear difference by our rule for a difference.** Both of Sonnet's scores are above both of Haiku's. But the smaller difference, 30 against 29, is 1, which is not more than the spread.

**Time and tokens: Sonnet used less in both runs.** Three cautions apply. The times include the start of the Claude Code runtime, which the Agent SDK starts for each call, and they depend on the service's load and on a subscription's limits. So they compare two models in the same hour on the same computer, and they are not the times of a product. A provider charges by tokens at a rate for each model (Lesson 1), so a larger model can cost more even with fewer tokens. And the input-token counts include text that was read from the prompt cache ([Prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching)).

**What these four runs do not show.** They cover one of `check.py`'s four sets: not Lesson 7's messages, not the attack messages, and not Cara's question from the week. A change of the model also touches the eval itself. The judge is Claude Sonnet 5.5. So in the table's two Sonnet runs, one model wrote the replies and judged them, and if the help desk moved to Sonnet, every run would be like this. Lesson 6 chose a different model for the judge, because a model can miss, as the judge, the gap that it left as the writer. A team that moves the help desk to Sonnet measures the judge against a person again, on the new help desk's replies, and picks another judge model, for example a larger one, if the judge now misses more.

So this lesson makes no choice between the two models, and the example's help desk still runs on Haiku, the default in `model.py`.

## Try it

Use the setup from [Lesson 1](01-calling-a-model.md#try-it), in the folder `examples/helpdesk`, with a normal terminal. Step 1 needs no model for the reading, and its last command makes 14 requests. Step 2 makes about 170 requests, because each turn of the agent is a request. Step 3 makes about 10.

1. **Read a week, then compare with the judge.** Run `python week.py`. Read the six sent replies without a proposal and the one whose proposal staff changed, and write one line on each: "ok", or what is wrong. To check a date or an amount, use the shop's rules (`shop/rules.md`, `shop/owner_rulings.md`), the orders (`shop/orders.json`) and the shop's date, 14 December 2026. Compare your lines with [`shop/week_notes.json`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/week_notes.json). Then run `python judge.py run shop/week_run.json`, and compare the judge's flags with your lines.

    **What you will see:** the counts of section 4, then seven replies, each under its customer's message. In our run the judge printed `Flagged by the judge: 0 of the 14 replies that the model wrote.` So it did not flag the reply to Cara that our notes mark wrong: it answers her question, and the judge asks nothing else. It writes its scores to `shop/week_run.judged.json`; delete that file afterwards. If you find a problem that our notes miss, add the message to a test set: that is how a test set grows.

2. **Read a wrong reply that the judge is not built to find.** Run `python bad_change.py`. The output starts with the main test set (`daily`): under its line `lesson9: ... of 30 right`, find the line for `typo`. Then open the newest file in `results/` whose name ends in `-lesson9.json` (the main test set's run; the other sets' files end in the set's name), find `typo`, and read the `reply` in its `route`: what Ben would have got. Then look for `typo` under the line of the same set that starts `Flagged by the judge:`.

    **What you will see:** in our runs, the line for `typo` said `refund 940, expected 640` (in pence). The reply is complete and polite, and it proposes £9.40 where £6.40 is agreed. In our two runs the judge did not flag it.

3. **Add a case from the week to the tests.** Gus asked: "How much would I get back if I return the mug from 2029, and do I have to pay the postage?" ([`w-mug-postage`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/week_messages.json#L78-L80)), a third message about a mug, this one from the week. Copy his message from `shop/week_messages.json` into `shop/from_use.json`, and its entry from `shop/week_results.json` into `shop/from_use_results.json` (the agreed results of the week's messages and of `from-use`; each entry has the message's `id`). Run `python evaluate.py lesson9 --from-use`. To make `check.py` require the new case too, set `"from-use"` to 3 in `thresholds.json`; `evaluate.py` does not read that file. Undo the edits with `git checkout shop thresholds.json`, or by hand if you did not clone the repository with git.

    **What you will see:** in each of our three runs, `lesson9: 3 of 3 right. Hand-overs missed: 0. Unneeded hand-overs: 0. Sent: 2. Queued: 1.` If you see `2 of 3`, look at Cara's reply: it may name 31 December (section 5). The cost of the return parcel is outside the rules (rule 14), so the agreed result for Gus's message is a hand-over. If the new case passes at once, it is still worth adding: it fails on the day that a change breaks it.

## Key takeaways

- Before each release, run every test with one command that passes or fails by a threshold. Write each threshold down before the run. Where the score varies, take it from several runs of the version that customers already have, and set it below the lowest of them.
- In this help desk only the check's score decides, because the judge flags some replies that have no gap and may miss a gap. Its flags on the test run are a list of replies for a person to read before the release.
- Tests of code run in CI on every change. Tests that need a model run before a release: on your computer in this example, and in CI in a product with an API key.
- After a release, no eval scores a reply on its way out in this help desk: only its code, with Lesson 8's limits, acts there. Later, a judge scores the saved conversations (online evaluation), and a person reads the flagged ones, the replies that no person saw, the cases that staff changed, and, when there are too many to read, some chosen at random (human evaluation).
- Make each failure from real use a test case before you fix it. Compare the help desk with the fix and without it, in turn and several times: on its own case, on new messages and on every other test. A count that no success rule covered is not a result: report it, and measure it again with a success rule written first. Afterwards a run fails when the failure shows again.

## Next

This module built an AI feature from one model call: a help desk that answers from the shop's own data, an eval that measures it before each release, limits in code that bound the harm, and a way to learn from the conversations after a release. You can show the project, with its tests and results, when you apply for a job.

A product needs more: an API key in place of the login, a server that receives the messages, real customer data with rules for who may read it, and a release in steps, so that a change reaches a few customers first. Module 4 takes these up.

One limit remains from Lesson 3: the shop's rules fit into one request. A real shop has more documents than fit there, and the help desk must search them for the part that answers a message. **So how does the help desk find the right part of documents that do not fit into one request?** Module 3 starts there.

## Sources

- [Claude Code GitHub Actions](https://code.claude.com/docs/en/github-actions), for `claude setup-token`, the secret `CLAUDE_CODE_OAUTH_TOKEN`, and that such a token "is tied to the subscription of the person who ran `claude setup-token`" · GitHub: [Events that trigger workflows](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows) · Claude API: [Choosing the right model](https://platform.claude.com/docs/en/about-claude/models/choosing-a-model) and [Prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching). All read on 20 December 2026, and again on 24 December 2026
- Langfuse documentation: [Evaluation Overview](https://langfuse.com/docs/evaluation/overview), for the terms online and offline evaluation · [Evaluate Production Traffic](https://langfuse.com/docs/evaluation/get-started/online) · [Annotation Queues](https://langfuse.com/docs/evaluation/evaluation-methods/annotation-queues) · [Datasets](https://langfuse.com/docs/evaluation/experiments/datasets), with the button "Add to dataset". LangSmith documentation: [Use annotation queues](https://docs.langchain.com/langsmith/annotation-queues), with "Add to Dataset". All read on 24 December 2026
- Hamel Husain and Shreya Shankar, [How can I efficiently sample production traces for review?](https://hamel.dev/blog/posts/evals-faq/how-can-i-efficiently-sample-production-traces-for-review.html), 6 July 2025, changed on 1 September 2026 and read on 24 December 2026
- The shop owner's notes on the week (`shop/week_notes.json`) are made-up data. Claude wrote them on 20 December 2026 in the role of the shop's owner, after the week was stored, and before the `from-use` set was written and before any run of a fix on it. The handbook's owner has not yet read them
- Our runs: except for the week, the help desk ran on 28 December 2026, with `claude-agent-sdk` 0.2.194 and its own Claude Code 2.1.347, on a Claude Code login. Its model was Claude Haiku 5.5 (`claude-haiku-5-5`), and Claude Sonnet 5.5 (`claude-sonnet-5-5`) in two runs of section 6's table. No run had a failed model call. Section 5's runs were started by scripts that call `evaluate.py`'s `eval_run()` for each set, as `check.py` does; `python check.py` itself has not run with a model on this version. The example's [README](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/README.md#lesson-9-results) lists every run with its results
- The success rules were written before the first run of 28 December 2026. They are the rules of our runs of 27 December 2026, with only the names and the thresholds adapted, and we knew the results of 27 December when we wrote them down again. Those earlier runs had one more sentence in Lesson 3's instructions, which was removed on 28 December 2026; the README keeps them as a dated record, with the earlier wordings of `QUESTIONS`, which were not run again. The README also records that the wrong last day came with the fix on 27 December 2026 too. The rule for Ana's message alone was written on 28 December 2026, after the results of the ten rounds and before its own ten rounds of that day
- The week is older, and it was not run again: Lesson 8's help desk of 20 December 2026 answered it. The lesson needs a failure to work with, so before the first run we wrote a rule: make at most three runs, and store the first run that has no failed model call and in which at least one customer got a wrong reply. The first run was stored. That help desk had the sentence in Lesson 3's instructions that was removed on 28 December 2026 ("Rule 12 is not a reason to hand over: a person approves every proposed refund later anyway."), and an earlier form of Lesson 7's fix. The saved week is kept as the dated record of what ran then. What each customer got was read again from the saved answers, with no model
- The thresholds follow the rule in `thresholds.json`, from the first three of Lesson 8's five runs with its fixes, of 28 December 2026. The file was written before this lesson's runs of that day, and `bad_change.py` printed its numbers. Lesson 8's runs 4 and 5 give the same thresholds by the same rule
- The judge is Claude Sonnet 5.5 (`claude-sonnet-5-5`), with the facts from the shop's records that Lesson 6 gives it. It scored each run of 28 December 2026 when the run was made, as `evaluate.py` does. It scored the saved week on 27 December 2026, by a rule written first. No reply was left without a score
- That the runtime adds the real date to each request was read from a logged request on 21 December 2026, with the same versions. No run in this lesson removes that date
- The GitHub Actions workflow has not run on this version: only the handbook's owner pushes, and it runs on the next push
