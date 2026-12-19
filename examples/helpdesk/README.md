# The shop help desk (Module 2 example)

A small, made-up online shop gets too many customer messages. In Module 2 you build its help desk over nine
lessons. Each lesson adds a stage, except Lesson 4, which builds the test (the eval) and no stage. The stage
files follow the lesson numbers, so there is no `stage4.py`. Every name, order, email address and message in
`shop/` is made up. Use only made-up data until Lesson 8, and never send real customer data to a model or to
Langfuse while you learn.

## Setup

1. Python 3.12 or later, and Claude Code installed and logged in (`claude` in a terminal).
2. In this folder:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

3. Run the first stage: `python stage1.py`.

### Which login the code uses

The code uses the Claude Agent SDK, which runs Claude Code. In this course it runs on your own Claude Code
login. That is for learning only. The SDK's documentation says: "Unless previously approved, Anthropic does
not allow third party developers to offer claude.ai login or rate limits for their products, including agents
built on the Claude Agent SDK. Use the API key authentication methods described in the Quickstart instead."
A product uses an API key; see the
[Agent SDK quickstart](https://code.claude.com/docs/en/agent-sdk/quickstart). We tested this code only with
a Claude Code login.

The runs use your subscription's limits. One run of `evaluate.py` on the 30 messages of the main test set makes
about 60 requests (two for each message).

### Running a stage from inside a Claude Code session

If you start a stage from a terminal inside a Claude Code session, the `CLAUDE...` environment variables of
that session can change how the SDK starts. Run the stages from a normal terminal, or remove those variables
for the command, for example:

```bash
env $(env | grep '^CLAUDE' | cut -d= -f1 | sed 's/^/-u /') python evaluate.py stage5
```

## The stages

| Lesson | Files | What it adds |
|---|---|---|
| 1 | `stage1.py` | Ask the model from code; a conversation as a session; token counts |
| 2 | `stage2.py`, `model.py` | Output in a fixed form; code finds the order and checks the customer |
| 3 | `stage3.py` | A reply from the shop's own data, which code fetches. Replies are sent automatically; `route()` sends a fixed reply and puts the case in a colleague's queue on a hand-over or an error. In the example, "sent" and "queued" are printed lines |
| 4 | `evaluate.py` | The eval, and no stage: a test over the main test set with the owner's agreed results. It measures stage 3 |
| 5 | `stage5.py`, `langfuse_eval.py` | The change that the tests asked for, compared with stage 3; the messages kept apart; the same test as a dataset and an experiment in Langfuse |
| 6 | `stage6.py`, `judge.py` | The owner's reading; a fixed reply written by code (rule 15); LLM-as-a-judge that holds a reply with an unanswered point, at run time |
| 7 | `stage7.py`, `stage7_all.py`, `scale.py` | An agent with tools; the same task with every record sent by code |
| 8 | `stage8.py`, `limits.py`, `approve.py`, `test_limits.py` | Limits in code, a hook, approval, the off switch |
| 9 | `stage9.py`, `check.py`, `thresholds.json`, `test_checks.py`, `bad_change.py` | A failure from real use becomes a test and a fix; tests before each change; GitHub Actions |

The shop's data is in `shop/`: `orders.json`, `records.json`, `rules.md` (rules 1 to 12),
`owner_rulings.md` (rules 13 to 15, added during the module), and the message sets with the owner's results:
`messages.json` (30 messages: the main test set; the code calls it `daily`), `kept_apart.json` (10),
`lesson7_messages.json` (9), `attacks.json` (6) and `week_messages.json` (20, Lesson 9). Records hold facts
only; every rule is in `rules.md` or `owner_rulings.md`.

In `evaluate.py` and `langfuse_eval.py`, a function named `eval_...` is part of the test only: `eval_answer`
compares one answer with the agreed result, `eval_run` runs a stage on a set, `eval_compare` puts two saved
runs side by side. The help desk never calls them. A customer's message goes through the stage's own
functions and `route()`.

Common commands:

```bash
python evaluate.py stage3                 # Lesson 4: stage 3 on the main test set (30 messages)
python evaluate.py stage5                 # Lesson 5: stage 5 on the same set
python evaluate.py stage5 --kept-apart    # the 10 messages kept apart
python evaluate.py compare A.json B.json  # two saved runs side by side
python judge.py agree                     # Lesson 6: does the judge agree with the owner's notes?
python evaluate.py stage7 --lesson7       # Lesson 7: the agent, on the 9 messages of Lesson 7
python evaluate.py stage8 --attacks       # Lesson 8: the attack messages
python test_limits.py                     # Lesson 8, no model
python check.py                           # Lesson 9: every test, against thresholds.json
python check.py --no-model                # what GitHub Actions runs
```

The set names after `--` are `kept-apart`, `lesson7`, `attacks`, `week` and `from-use` (`SETS` in
`evaluate.py`); with no set name, a run uses the main test set.

Each run is saved in `results/`. The state of Lesson 8 (proposals, the audit record, the off switch) is in
`state/`. Neither folder is part of the project.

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
   python langfuse_eval.py run stage3           # an experiment, checked with evaluate.eval_answer
   python langfuse_eval.py run stage5           # a second one, to compare in Langfuse
   python langfuse_eval.py traces stage7 --lesson7   # Lesson 7: each run's steps as a trace
   ```

The dataset in Langfuse (`helpdesk-daily`) is a copy of `shop/messages.json` and `shop/owner_results.json`.
When the agreed results change, run `upload` again before the next experiment. If you do not, the experiment
tests against the old results and still reports a score: our first stage 5 experiment, on 18 December 2026 with
the stage 5 of that day, scored 0.800 against a stale copy, and 0.900 after the upload. An experiment stores two scores, `right` for
each item and `pass_rate` for the run.

Notes for Langfuse's Python SDK 5.3.0 (pinned in `requirements.txt`): older documentation shows a different
API. `lf.api.trace.get` does not exist in 5.3.0; to read observations back with their token counts, ask for the
fields, for example `lf.api.observations.get_many(trace_id=..., fields="core,basic,usage,model")`. The tool
steps of stage 7 are sent after the run and carry no times of their own, so they are numbered.

## What was tested, and when

On 18 December 2026 the design changed: replies are sent automatically from stage 3 (`route()`). On the same
day the stage files were renumbered to follow the lessons: `stage4.py` became `stage5.py`, and so on up to
`stage9.py`; `shop/lesson6_*` became `shop/lesson7_*`, and the set flag `--lesson6` became `--lesson7`. Saved
runs and reports from before that day carry the old numbers.

| Lessons | What was run | When |
|---|---|---|
| 1 to 3 | Stages 1 to 3, for the current text of the lessons | 15 to 18 December 2026; each lesson's Sources gives the date of its runs |
| 4 and 5 | `evaluate.py` with stage 3 and stage 5, two runs each, on the main test set and on the messages kept apart; stage 5 with one change removed, two runs each; Langfuse experiments: one for stage 3, one for stage 5 | Stage 3: 18 December 2026 (the third set of runs that day; it replaces the two earlier ones). Stage 5, the runs with one change removed and the stage 5 experiment: 19 December 2026, after the two new rules moved to the end of the reply's instructions; they replace the stage 5 runs of 18 December |
| 6 to 9 | Stages 6 to 9, the judge, the limits, `check.py` and the week | 15 December 2026, before the design changed and under the old stage numbers. They are rerun lesson by lesson, and until then no result of these stages is current |

Results of 18 December 2026 (stage 3) and 19 December 2026 (stage 5) for Lessons 4 and 5, with the success
rules written before the runs:

- Main test set: stage 3 right on 20 and 22 of 30; stage 5 on 27 and 27.
- Kept apart: stage 3 right on 7 and 8 of 10; stage 5 on 10 and 10.
- Stage 5 with one change removed, on the main test set: without the first step's new sentence 27 and 27;
  without the code that sends all of a customer's orders 27 and 27; without rule 14 23 and 24.
- Langfuse `pass_rate`: 0.800 for stage 3 and 0.900 for stage 5. The experiment against a stale
  copy was an earlier one, of 18 December (see "Langfuse" above).

All runs: Claude Haiku 5.5 (`claude-haiku-5-5`) through `claude-agent-sdk` 0.2.194 on a Claude Code login (the
SDK's bundled Claude Code 2.1.347), Python 3.12, Langfuse SDK 5.3.0 on Langfuse Cloud.
The setting `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1` was added to every stage after the runs of 15 December 2026, so
that Claude Code's memory notes on a reader's computer cannot change the results. No such notes existed on the
test computer, and stage 1 gave the same token counts with and without it. Your results will differ a little
from run to run, and from the lessons': each lesson says what to look for when your run does not show the same
failure.
