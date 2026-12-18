# The shop help desk (Module 2 example)

A small, made-up online shop gets too many customer messages. In Module 2 you build its help desk in eight
stages, one for each lesson. Every name, order, email address and message in `shop/` is made up. Use only
made-up data until Lesson 7, and never send real customer data to a model or to Langfuse while you learn.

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

The runs use your subscription's limits. One run of `evaluate.py` on the 30 daily messages makes about 60
requests (two for each message).

### Running a stage from inside a Claude Code session

If you start a stage from a terminal inside a Claude Code session, the `CLAUDE...` environment variables of
that session can change how the SDK starts. Run the stages from a normal terminal, or remove those variables
for the command, for example:

```bash
env $(env | grep '^CLAUDE' | cut -d= -f1 | sed 's/^/-u /') python evaluate.py stage4
```

## The stages

| Lesson | Files | What it adds |
|---|---|---|
| 1 | `stage1.py` | Ask the model from code; a conversation as a session; token counts |
| 2 | `stage2.py`, `model.py` | Output in a fixed form; code finds the order and checks the customer |
| 3 | `stage3.py` | A reply from the shop's own data, which code fetches. Replies are sent automatically; `route()` sends a fixed reply and puts the case in a colleague's queue on a hand-over or an error. In the example, "sent" and "queued" are printed lines |
| 4 | `stage4.py`, `evaluate.py`, `langfuse_eval.py` | Tests with the owner's results; the change that the tests asked for |
| 5 | `stage5.py`, `judge.py` | The owner's reading; a fixed reply written by code (rule 15); a model as judge that holds a reply with an unanswered point, at run time |
| 6 | `stage6.py`, `stage6_all.py`, `scale.py` | An agent with tools; the same task with every record sent by code |
| 7 | `stage7.py`, `limits.py`, `approve.py`, `test_limits.py` | Limits in code, a hook, approval, the off switch |
| 8 | `check.py`, `thresholds.json`, `test_checks.py`, `bad_change.py` | Tests before each change; GitHub Actions |

The shop's data is in `shop/`: `orders.json`, `records.json`, `rules.md` (rules 1 to 12),
`owner_rulings.md` (rules 13 to 15, added during the module), and the message sets with the owner's results:
`messages.json` (30 daily messages), `kept_apart.json` (10), `lesson6_messages.json` (9), `attacks.json` (6) and
`week_messages.json` (20, Lesson 8). Records hold facts only; every rule is in `rules.md` or `owner_rulings.md`.

Common commands:

```bash
python evaluate.py stage4                 # the 30 daily messages
python evaluate.py stage4 --kept-apart    # the 10 messages kept apart
python evaluate.py compare A.json B.json  # two saved runs side by side
python judge.py agree                     # does the judge agree with the owner's notes?
python evaluate.py stage6 --lesson6       # Lesson 6
python test_limits.py                     # Lesson 7, no model
python check.py                           # Lesson 8: every test, against thresholds.json
python check.py --no-model                # what GitHub Actions runs
```

Each run is saved in `results/`. The state of Lesson 7 (proposals, the audit record, the off switch) is in
`state/`. Neither folder is part of the project.

## Langfuse

Lessons 4 and 6 also use [Langfuse](https://langfuse.com). Plain Python (`evaluate.py`) stays the first way in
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
   python langfuse_eval.py upload               # once: the 30 daily messages as a dataset
   python langfuse_eval.py run stage4           # an experiment, checked with evaluate.check
   python langfuse_eval.py traces stage6 --lesson6
   ```

Notes for Langfuse's Python SDK 5.3.0 (pinned in `requirements.txt`): older documentation shows a different
API. `lf.api.trace.get` does not exist in 5.3.0; to read observations back with their token counts, ask for the
fields, for example `lf.api.observations.get_many(trace_id=..., fields="core,basic,usage,model")`. The tool
steps of stage 6 are sent after the run and carry no times of their own, so they are numbered.

## What was tested, and when

On 18 December 2026 the design changed: replies are sent automatically from stage 3 (`route()`). Every stage inherits stage 3's instructions, so the results below for stages 3 to 8 were measured before that change and are rerun lesson by lesson. All runs: 15 December 2026, except the runs for the current text of Lessons 1 to 3 (the time-out test of stage 1, and stages 2 and 3), which are from 17 December 2026 with the same versions. Claude Haiku 5.5 (`claude-haiku-5-5`) through `claude-agent-sdk` 0.2.194 on a
Claude Code login (the SDK's bundled Claude Code 2.1.347), Python 3.12, Langfuse SDK 5.3.0 on Langfuse Cloud.
The setting `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1` was added to every stage after these runs, so that Claude Code's
memory notes on a reader's computer cannot change the results. No such notes existed on the test computer, and
stage 1 gave the same token counts with and without it. Your results will differ a little from
run to run, and from the lessons': each lesson says what to look for when your run does not show the same
failure.
