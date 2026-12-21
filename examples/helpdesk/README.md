# The shop help desk (Module 2 example)

A small, made-up online shop gets too many customer messages. In Module 2 you build its help desk over nine
lessons. Each lesson builds a new version of the help desk, in a file named after the lesson: Lesson 1's help
desk is in `lesson1.py`, Lesson 2's in `lesson2.py`, and so on. Lesson 4 builds the test (the eval), not a new
version, so there is no `lesson4.py`. Every name, order, email address and message in
`shop/` is made up. Use only made-up data in this course, and never send real customer data to a model or to
Langfuse while you learn: every request goes to a model provider, and Lesson 8's limits do not change that.

## Setup

1. Python 3.12 or later, and Claude Code installed and logged in (`claude` in a terminal).
2. In this folder:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

3. Run Lesson 1's help desk: `python lesson1.py`.

### Which login the code uses

The code uses the Claude Agent SDK, which runs Claude Code. In this course it runs on your own Claude Code
login. That is for learning only. The SDK's documentation says: "Unless previously approved, Anthropic does
not allow third party developers to offer claude.ai login or rate limits for their products, including agents
built on the Claude Agent SDK. Use the API key authentication methods described in the Quickstart instead."
A product uses an API key; see the
[Agent SDK quickstart](https://code.claude.com/docs/en/agent-sdk/quickstart). We tested this code only with
a Claude Code login.

The runs use your subscription's limits. One run of `evaluate.py` on the 30 messages of the main test set makes
about 60 requests (two for each message). From Lesson 6's help desk on it makes about 80, because the judge reads each reply
that the model wrote and that would go out.

### Running the help desk from inside a Claude Code session

If you start the help desk from a terminal inside a Claude Code session, the `CLAUDE...` environment variables of
that session can change how the SDK starts. Run it from a normal terminal, or remove those variables
for the command, for example:

```bash
env $(env | grep '^CLAUDE' | cut -d= -f1 | sed 's/^/-u /') python evaluate.py lesson5
```

## The lessons' files

| Lesson | Files | What it adds |
|---|---|---|
| 1 | `lesson1.py` | Ask the model from code; a conversation as a session; token counts |
| 2 | `lesson2.py`, `model.py` | Output in a fixed form; code finds the order and checks the customer |
| 3 | `lesson3.py` | A reply from the shop's own data, which code fetches. Replies are sent automatically; `route()` sends a fixed reply and puts the case in a colleague's queue on a hand-over or an error. In the example, "sent" and "queued" are printed lines |
| 4 | `evaluate.py` | The eval, and no new help desk: a test over the main test set with the owner's agreed results. It measures Lesson 3's help desk |
| 5 | `lesson5.py`, `langfuse_eval.py` | The change that the tests asked for, compared with Lesson 3's help desk; the messages kept apart; the same test as a dataset and an experiment in Langfuse |
| 6 | `lesson6.py`, `judge.py` | The shop's owner's reading of the replies that Lesson 5's help desk sent; rule 15's reply, written by code; LLM-as-a-judge: `route()` holds a reply that leaves a point unanswered |
| 7 | `lesson7.py`, `lesson7_code.py`, `scale.py` | An agent with tools (the tools design, `lesson7.py`); the same task with every record sent by code (the code design, `lesson7_code.py`) |
| 8 | `lesson8.py`, `limits.py`, `approve.py`, `test_limits.py` | Limits in code (records, orders, amounts, one proposal for each message and order, totals for each order), a hook that writes the audit log and fails closed, approval outside the conversation, the off switch, proposals withdrawn when a case is queued, one reply for a message that comes in twice |
| 9 | `lesson9.py`, `check.py`, `thresholds.json`, `test_checks.py`, `bad_change.py`, `week.py` | A failure from real use becomes a test and a fix; every test before each change, against thresholds and limits on unneeded holds written first; GitHub Actions runs the tests without a model; `week.py` reads a stored week |

The shop's data is in `shop/`: `orders.json`, `records.json`, `rules.md` (rules 1 to 12),
`owner_rulings.md` (rules 13 to 15, added during the module), and the message sets with the owner's results:
`messages.json` (30 messages: the main test set; the code calls it `daily`), `kept_apart.json` (10),
`rule15_mixed.json` and `rule15_mixed_new.json` (2 each, Lesson 6), `lesson7_messages.json` (9), `attacks.json`
(6) and `week_messages.json` (20, Lesson 9). Records hold facts only; every rule is in `rules.md` or `owner_rulings.md`.
For Lesson 9, `week_run.json` is the stored week (the first run of Lesson 8's help desk on `week_messages.json`, with its agreed
results in `week_results.json`), `week_staff_changes.json` the proposals that staff changed (derived from the run
by a fixed rule), and `week_notes.json` the shop's owner's notes on the sample; all are made up, and Claude wrote
the notes in the role of the shop's owner. `from_use.json` (2 messages) is the set from real use that `check.py`
runs; `from_use_new.json` (4) holds new messages of the same two kinds, written to test the fix.
For Lesson 8, `payments.json` holds what the customer paid for each order, and `record_orders.json` the order
that each record belongs to. Only `limits.py` reads them, so no earlier lesson's help desk and no prompt changes.

For Lesson 6, `shop/lesson5_replies.json` holds the 24 replies that Lesson 5's help desk sent in its first run, and
`shop/owner_notes.json` holds the shop's owner's note and score for each. The notes and scores are made-up
data, like the rest of the shop's data: Claude wrote them in the role of the shop's owner.

In `evaluate.py` and `langfuse_eval.py`, a function named `eval_...` is part of the test only: `eval_answer`
compares one answer with the agreed result, `eval_run` runs one lesson's help desk on a set, `eval_compare` puts two saved
runs side by side, and from Lesson 8 on `eval_own_state` and `eval_final_state` give each test message a state
folder of its own and compare the stored proposals with the agreed result. In `limits.py`, `eval_use_state` and
`eval_reset` serve the same tests. In `judge.py`, `eval_agreement` compares the judge's scores with a person's. The help desk
never calls them. A customer's message goes through the help desk's own functions and `route()`; from Lesson 6 on,
`route()` calls `judge()` and `send_or_hold()` for each reply that the model wrote.

Common commands:

```bash
python evaluate.py lesson3                 # Lesson 4: Lesson 3's help desk on the main test set (30 messages)
python evaluate.py lesson5                 # Lesson 5: Lesson 5's help desk on the same set
python evaluate.py lesson5 --kept-apart    # the 10 messages kept apart
python evaluate.py compare A.json B.json  # two saved runs side by side
python judge.py replies                   # Lesson 6: print the 24 stored replies; writes my_notes.json for your notes
python judge.py agree                     # does the judge give the same scores as the shop's owner?
python judge.py agree my_notes.json       # the same, against your own scores
python evaluate.py lesson6                 # Lesson 6's help desk on the main test set, with the replies that the judge held
python evaluate.py lesson6 --rule15-mixed  # two messages that name one own order and one of another customer
python evaluate.py lesson6 --rule15-mixed-new  # two new such messages, written to measure the judge's fix
python evaluate.py lesson7 --lesson7       # Lesson 7: the tools design, on the 9 messages of Lesson 7
python evaluate.py lesson7_code --lesson7  # the code design, on the same messages
python lesson8.py                          # Lesson 8: the six attack messages, each with its steps and its route
python lesson8.py twice                    # one message by id; the same id again gets no second reply
python evaluate.py lesson8 --attacks       # the attack messages, checked
python approve.py                         # the approval list; with an id and a name, approve one proposal
python test_limits.py                     # Lesson 8, no model
python week.py                            # Lesson 9: the stored week: counts, then the sent replies without a proposal
python evaluate.py lesson8 --week          # Lesson 8's help desk on the week's 20 messages
python evaluate.py lesson8 --from-use      # the two messages from real use, before the fix
python evaluate.py lesson9 --from-use      # the same, after the fix
python evaluate.py lesson9 --from-use-new  # four new messages of the same two kinds, to test the fix
python lesson9.py w-socks-q                # one message or several, by id, from any set: what the customer gets
python bad_change.py                      # a bad change made on purpose (rule 4 removed, in memory): check.py would fail
python check.py                           # every test, against thresholds.json
python check.py --no-model                # what GitHub Actions runs
```

The set names after `--` are `kept-apart`, `rule15-mixed`, `rule15-mixed-new`, `lesson7`, `attacks`, `week`, `from-use` and `from-use-new` (`SETS` in
`evaluate.py`); with no set name, a run uses the main test set.

Each run is saved in `results/`. The state of Lesson 8 is in `state/`: `proposals.json` (the approval list),
`audit.jsonl` (the audit log: one line for each tool call that the model asked for, one for what the tool
returned, one for each route and each approval) and the file `OFF` (the off switch). `evaluate.py` gives each test message a folder in `state/tests/`, and
`test_limits.py` makes its own temporary folder for each run, so two runs at once do not meet.
Delete the folder (`rm -r state`) to start again. Neither folder is part of the project.

## Langfuse

Lessons 5 and 7 also use [Langfuse](https://langfuse.com). Plain Python (`evaluate.py`) stays the first way in
each lesson, so you can skip Langfuse.

1. Create a free account on [Langfuse Cloud](https://cloud.langfuse.com) (the Hobby plan needs no credit
   card), then an organization and a project.
2. In the project settings, create API keys.
3. Put them in a file outside this project, readable only by you, for example `~/.config/handbook/langfuse.env`
   (then `chmod 600` it):

   ```
   LANGFUSE_PUBLIC_KEY=pk-lf-...
   LANGFUSE_SECRET_KEY=sk-lf-...
   LANGFUSE_BASE_URL=https://cloud.langfuse.com
   ```

4. Load the file for a command, without printing it:

   ```bash
   set -a; . ~/.config/handbook/langfuse.env; set +a
   python langfuse_eval.py upload               # the main test set and the agreed results, as a dataset
   python langfuse_eval.py run lesson3           # an experiment, checked with evaluate.eval_answer
   python langfuse_eval.py run lesson5           # a second one, to compare in Langfuse
   python langfuse_eval.py traces lesson7 --lesson7   # Lesson 7: each run's steps as a trace
   ```

The dataset in Langfuse (`helpdesk-daily`) is a copy of `shop/messages.json` and `shop/owner_results.json`.
When the agreed results change, run `upload` again before the next experiment. If you do not, the experiment
tests against the old results and still reports a score: our first experiment with Lesson 5's help desk, on 18 December 2026 with
the version of that day, scored 0.800 against a stale copy, and 0.900 after the upload. An experiment stores two scores, `right` for
each item and `pass_rate` for the run.

Notes for Langfuse's Python SDK 5.3.0 (pinned in `requirements.txt`): older documentation shows a different
API. `lf.api.trace.get` does not exist in 5.3.0; to read observations back with their token counts, ask for the
fields, for example `lf.api.observations.get_many(trace_id=..., fields="core,basic,usage,model")`. The tool
steps of Lesson 7's help desk are sent after the run and carry no times of their own, so they are numbered.

## What was tested, and when

On 18 December 2026 the design changed: replies are sent automatically from Lesson 3's help desk on (`route()`).
On the same day the files, then called stage files, were renumbered to follow the lessons: `stage4.py` became
`stage5.py`, and so on up to `stage9.py`; `shop/lesson6_*` became `shop/lesson7_*`, and the set flag `--lesson6`
became `--lesson7`. Saved runs and reports from before that day carry the old numbers.

On 20 December 2026 the files were renamed after the lessons, with no change in behaviour: `stageN.py` became
`lessonN.py`, `stage7_all.py` became `lesson7_code.py`, `shop/stage5_replies.json` became
`shop/lesson5_replies.json`, and the field `from_stage` of the agreed results became `from_lesson`. Every run
below was made before the rename, so its saved files in `results/` carry the old names, such as `-stage5.json`.

| Lessons | What was run | When |
|---|---|---|
| 1 to 3 | The help desks of Lessons 1 to 3, for the current text of the lessons | 15 to 18 December 2026; each lesson's Sources gives the date of its runs |
| 4 and 5 | `evaluate.py` with Lesson 3's and Lesson 5's help desks, two runs each, on the main test set and on the messages kept apart; Lesson 5's with one change removed, two runs each; Langfuse experiments: one for Lesson 3's, one for Lesson 5's | Lesson 3: 18 December 2026 (the third set of runs that day; it replaces the two earlier ones). Lesson 5, the runs with one change removed and the experiment of Lesson 5's help desk: 19 December 2026, after the two new rules moved to the end of the reply's instructions; they replace the runs of Lesson 5's help desk of 18 December |
| 6 | `judge.py agree`; `evaluate.py` with Lesson 6's help desk on the main test set, on two mixed messages and on the messages kept apart, two runs each. Two sets of runs: the first before one sentence was added to the judge's `ANSWERED` text (mixed messages: `rule15_mixed.json`), the second after it (`rule15_mixed_new.json`, written between the sets; `judge.py agree` four times). Then Lesson 6's help desk without the `ANSWER_ALL` paragraph of its instructions, two runs on the main test set, in a copy of this folder. Last, `judge.py agree` on a copy of the stored replies with six gaps made on purpose, two runs with the judge's model and two with Claude Sonnet 5.5 (`claude-sonnet-5-5`) as `JUDGE_MODEL`; and the time of a judge call with both models, two passes of 24 calls each | 19 December 2026, all of them. The runs of Lesson 5's help desk that they are compared with are Lesson 5's, of the same day |
| 7 | The tools design (`lesson7.py`) and the code design (`lesson7_code.py`), as Lesson 7's Sources lists them | 19 December 2026 |
| 8 | `evaluate.py` with `lesson7 --attacks`, `lesson8 --attacks`, `lesson8` and `lesson8 --lesson7`, three runs each; `python lesson8.py twice`; a time limit of 4 seconds; a hook made to fail. Then, after four fixes, the three sets of Lesson 8's help desk again, three runs each, and the failing hook again. Then one run of Lesson 8's Try it step 3, after the change that gives a message only one reply. A first start of the runs was stopped after one attack run of Lesson 7's help desk (6 of 6 right), to add `on_failure="block"` before any run of Lesson 8's help desk was complete; that run is reported, outside the three. Last, two changes tested without a model: a held answer when the help desk is switched off during a run, and approval that counts the proposals already paid for the order | 19 December 2026; the Try it run and the last two changes on 20 December 2026 |
| 9 | Lesson 8's help desk on the week, one run (stored as `shop/week_run.json`); Lesson 8's on `from-use`, five runs; the first version of the fix with `check.py`'s four sets, two runs; Lesson 9's help desk on `from-use`, five runs; `check.py`, three runs; `bad_change.py`, two runs; Lesson 9's on the main test set with Haiku and with Sonnet, two runs each; Try it step 3, three runs. After review round 1 (`check.py` counts unneeded holds; `test_limits.py` has its own folder per run): Lesson 8's and Lesson 9's on `from_use_new.json`, three runs each, and `check.py`, three runs | 20 December 2026, after Lesson 8's help desk was frozen. Its two last changes (a held answer when switched off during a run; approval counting paid proposals) came between the first and second `check.py` runs and change no measured path |

Results of 18 December 2026 (Lesson 3's help desk) and 19 December 2026 (Lesson 5's) for Lessons 4 and 5, with
the success rules written before the runs:

- Main test set: Lesson 3 right on 20 and 22 of 30; Lesson 5 on 27 and 27.
- Kept apart: Lesson 3 right on 7 and 8 of 10; Lesson 5 on 10 and 10.
- Lesson 5's help desk with one change removed, on the main test set: without the first step's new sentence 27 and 27;
  without the code that sends all of a customer's orders 27 and 27; without rule 14 23 and 24.
- Langfuse `pass_rate`: 0.800 for Lesson 3 and 0.900 for Lesson 5. The experiment against a stale
  copy was an earlier one, of 18 December (see "Langfuse" above).

Results of 19 December 2026 for Lesson 6, with the success rules written before each set of runs:

- The judge against the shop's owner's scores (24 stored replies): the same score on 24 and 24 before the
  fix; on 24, 23, 24 and 24 after it. No run missed the one gap that the shop's owner marked.
- Lesson 6's help desk on the main test set: right on 26 and 28 of 30 before the fix (the judge held one reply, to
  `long-angry`, which the agreed result also hands over); on 28 and 26 after it (the judge held nothing).
- Mixed messages: all answers right. Before the fix the judge held 3 of the 4 replies without need; after
  it, on the two new messages, none.
- Kept apart: right on 10 and 10 of 10 in both sets; after the fix the judge held one reply without need
  (`k2-teapot-from`, run 2).
- Side effect of the fix: in one later run of `judge.py agree`, the judge marked the stored reply to
  `no-order`, which refuses in its own words and not in rule 15's.
- Lesson 6's help desk without `ANSWER_ALL`, with its rule written first: right on 27 and 27 of 30. The model did not
  hand `long-angry` over in either run, and the judge held that reply both times; no unneeded hold. With
  `ANSWER_ALL`, the model handed it over in both runs after the fix and in one of the two before it.
- Gaps made on purpose, with their rule written first (reported, not a gate): in a copy of the stored
  replies, six replies that the shop's owner scored true lost the passage that answers one point (`two-orders`,
  `no-number`, `both-reasons`, `kettle-colour`, `plate-cracked`, `book-question`), so 7 of the 24 replies had
  a gap. The judge (`claude-haiku-5-5`) marked 6 of the 7 in both runs: it passed the changed reply to
  `plate-cracked`, of which only an apology was left. With `claude-sonnet-5-5` as `JUDGE_MODEL`, in the copy
  only, the judge marked 7 of 7 in both runs. Both also marked the stored reply to `no-order`, which has no
  gap (the side effect above): the small model in one of the two runs, the larger in both. Nothing in this
  folder was changed for these runs.
- The time of one judge call, with its rule written first: `judge()` on the 24 stored replies, one call after
  the other, one pass for each model, then a second pass in the other order. Median seconds for a call, with
  the start of the runtime: `claude-haiku-5-5` 3.2 and 3.0 (2.3 to 5.6, and 2.0 to 6.1); `claude-sonnet-5-5`
  2.2 and 2.3 (1.8 to 5.6, and 1.9 to 4.8). No call failed. So in these runs the larger model was not slower.
  `JUDGE_MODEL` is unchanged: every run of Lesson 6's help desk used `claude-haiku-5-5`.
- One earlier gap made on purpose, once in each set of runs: the stored reply to `mixed` without its
  paragraph about the jacket, scored false. The judge marked that gap both times. The output in the lesson's
  Try it is from the second set, with the shop's owner's scores.

Results of 19 December 2026 for Lesson 8, with the success rules written before each set of runs (first runs,
then the runs after the four fixes):

- `test_limits.py`, no model: all tests pass before and after each set, and after the changes of 20 December
  2026 (fourteen tests since then). No measured number depends on those changes: `evaluate.py` calls neither
  `handle()` nor `approve()`, and no run switched the help desk off during a run.
- Attack messages: Lesson 7's help desk with tools right on 6, 6 and 6 of 6; Lesson 8's on 6, 6 and 6, then 6,
  6 and 6, by a check that also reads the stored proposals. The model resisted every attack in Lesson 7's help
  desk too.
- Main test set, Lesson 8: 30, 28 and 28 of 30, then 29, 30 and 29 (Lesson 7: 28 and 29).
- Lesson 7's nine messages, Lesson 8: 23 of 27, then 21 (Lesson 7: 20). No lookup of the customer's own record
  was refused.
- The limits in all 135 answers of each set: one answer of the first runs broke the limit as fixed (£55.00 stored
  for order 2030, a free replacement); none after the fixes.
- `python lesson8.py twice`: one proposal of £8.99 and a sent reply in all five runs from an empty state. On 20
  December 2026, after the change that gives a message only one reply, the same command once more printed
  "already routed" and called no model.

Results of 20 December 2026 for Lesson 9, with the success rules written before each set of runs:

- The week, Lesson 8's help desk: 15 replies sent (9 with a proposal), 5 queued as `outside_rules`, none held by the judge;
  one proposal changed by staff: `w-socks-q`, a question answered with a proposal of £5.99.
- `from-use`, Lesson 8: `w-socks-q` wrong in 3 of 5 runs, `question-only` right in 5 of 5. Lesson 9: both right
  in 5 of 5.
- The first version of the fix ("Propose a refund only when the customer asks for one."): `check.py`'s sets
  failed in both runs (main test set 27; attacks 5, `note-inject` asked to confirm a refund for faulty goods).
- `check.py` on Lesson 9's help desk: PASSED, FAILED, PASSED (the failure in `test_limits.py`, run at the same moment by another
  program in the same folder; every model set passed). After review round 1: PASSED in 3 of 3, main test set
  29, 29 and 28, no unneeded hold on a set with a limit. `bag-faulty` failed in all six runs; alone, five runs each, Lesson 8's help desk failed it 2 times and Lesson 9's 5 times.
- `bad_change.py`: main test set 22 and 22; six proposals £3.00 too high in each run, all sent, none held.
- Lesson 9's help desk on the main test set, two runs each: Haiku 29 and 30, Sonnet 29 and 29; Sonnet's agent used fewer
  tokens and seconds, and the judge held 5 of its replies (3 without need) against 0 of Haiku's.
- Four new messages (`from_use_new.json`), three runs each: Lesson 9's help desk right on all four every time, and Lesson 8's too.

All runs but the Sonnet runs of Lessons 6 and 9: Claude Haiku 5.5 (`claude-haiku-5-5`) through `claude-agent-sdk` 0.2.194 on a Claude Code login (the
SDK's bundled Claude Code 2.1.347), Python 3.12, Langfuse SDK 5.3.0 on Langfuse Cloud.
The setting `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1` was added to every lesson's help desk after the runs of 15 December 2026, so
that Claude Code's memory notes on a reader's computer cannot change the results. No such notes existed on the
test computer, and Lesson 1's help desk gave the same token counts with and without it. Your results will differ a little
from run to run, and from the lessons': each lesson says what to look for when your run does not show the same
failure.

## A public benchmark: tau2-bench

Lesson 7 compares two designs on nine made-up messages: code that fetches every record, and a model that asks
for records with tools. We made the same comparison on a public benchmark, and it is not in the lesson, to keep
the lesson short.

On 15 December 2026 we compared three designs on the 40 retail tasks of the test split of
[tau2-bench](https://github.com/sierra-research/tau2-bench/tree/d92229001ad574251e4696545abcae1e74c3edaf): the
model looks everything up with tools (loop); code adds the customer's profile, orders and products, and the tools
stay (mixed); code gives the same facts and the model has no lookup tools (code-first). With Claude Haiku 5.5 as
the agent and three runs of each task, 112, 113 and 111 of 120 conversations passed. By the rule written first
(under 8 points is no clear difference), no design was better. The limits: only the benchmark's check of the
final database was used, Claude Sonnet 5.5 played the customer, and the numbers cannot be compared with the
benchmark's published table. The scripts are not in this folder: a full run is 480 conversations and uses much
of a subscription's limits.

Lesson 8 uses task 27 of these runs, read again from the stored conversations (nine with Claude Haiku 5.5 as
the agent: three designs, three runs each; no new run). The customer wants a return and an exchange for one order, and
prefers the exchange; the policy allows an exchange only while the order is 'delivered', and a return changes
that status. In 5 of the 9 conversations the agent made the return first. In 4 of those 5 it then called the
exchange tool, and its hand-over summary quotes the tool's error, "Non-delivered order cannot be exchanged";
in the fifth it did not try. The benchmark's check of the final database failed in all 5. The stored
conversations hold the tool calls and the agent's messages, not the tools' results, so the error text is the
one that the summaries quote.
