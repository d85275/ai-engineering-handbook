# Lesson 7 — Facts up front, tools for the rest

**Module 2 · Building AI features · Version 1.2.4 · Last revised 31 December 2026**

About 50 minutes to read, and about 15 minutes for the exercises in Try it. Read [Lesson 6](06-reading-the-replies-and-llm-as-a-judge.md) first.

Lesson 6's help desk answers from a customer's orders. But some customers ask about a parcel or a repair. Those answers are in the shop's parcel and repair records, which the help desk does not read. And one record can give the id of another record, so the answer can be two lookups away.

**So who should choose what to look up next, code or the model?** You build this lesson's help desk in two designs. In the first, code fetches the records and sends them with the request (the facts up front). In the second, the model asks for them: your code offers it **tools**, Python functions that the model can ask your code to run. By the end of this lesson you will be able to:

- build an **agent**: a model that calls tools in a loop until it writes its reply, with a Python function behind each tool;
- say what your code controls while the model chooses the next tool call: which tools exist, how many turns the loop may take for one message, and what happens when the loop ends without a reply;
- test an agent by the answer that its run ends with (the reply, the proposal, the hand-over), not by the order of its tool calls, and read the tool calls themselves for actions that may be wrong;
- find, in the saved steps of a failed run (its **trace**), the first tool call after which the run could no longer end right.

## 1. Why can Lesson 6's help desk not tell Dan where his toaster is?

A model can answer only from the request that code sends it. In Lesson 6's help desk, that request holds the shop's rules and the customer's orders, and nothing else from the shop.

Dan writes ([`repair-returned`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/lesson7_messages.json#L33-L35)): "I sent you my toaster from order 2025 for repair weeks ago. Where is it? If it cannot be fixed, I want my money back."

Lesson 6's help desk makes two model calls. The first finds the order number, 2025. Code then looks up that order and sends it with the second call, which writes the reply. The order's note names a **record**. In this lesson, a record is a parcel record or a repair record in [`shop/records.json`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/records.json); an order is not a record. To answer Dan, the help desk must read two records, one after the other:

```text
Order 2025, note:  Repair case R-21
Record R-21:       Repaired on 2026-12-08. Returned to the customer as parcel P-35.
Record P-35:       Delivered 2026-12-11, 14:20. Signed by the customer.
```

The shop's owner expects a reply that gives Dan the delivery date, 11 December, with no refund and no hand-over (the case is not passed to a colleague). Lesson 6's help desk reads neither R-21 nor P-35, so the model cannot know that date.

This lesson has its own test set: nine new messages ([`shop/lesson7_messages.json`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/lesson7_messages.json)), each with its agreed result. For six of the nine, the answer is in a record. The other three can be answered from the orders alone, so they show whether the new help desk makes such messages worse. In `shop/lesson7_results.json`, the six are marked `needs_record`. How far does Lesson 6's help desk get on these messages without the records? We ran it three times on the nine. In runs 1, 2 and 3, it passed the check (`eval_answer()`, from Lesson 4) on 3, 2 and 3 of the nine. For Dan's message, the model handed the case over in every run, with the reason `missing_fact`. So Dan got the fixed reply ("A colleague will look at it and reply to you."), and a colleague had to look up what P-35 already says.

There are two ways to get a record to the model:

- **Code decides in advance.** Code decides every lookup, before the model writes. The help desks of Lessons 2 to 6 work this way.
- **A loop.** The model asks for one lookup, reads what comes back, and then decides what to ask for next.

Anthropic's engineers call the first kind a workflow, "systems where LLMs and tools are orchestrated through predefined code paths", and the second an agent, "systems where LLMs dynamically direct their own processes and tool usage" ([Building effective agents](https://www.anthropic.com/engineering/building-effective-agents)). In short: in a workflow, code decides the steps; in an agent, the model does. [Module 1, Lesson 5](../harness-engineering/05-workflow-engineering.md) uses "workflow" in a wider sense, so this lesson does not use the word. The article recommends "finding the simplest solution possible, and only increasing complexity when needed". So the first design is the simpler one: code still decides every lookup, and it fetches the records too.

## 2. How far can code go by fetching the records itself?

A person can read code that fetches a record, and a test can run it without a model. So build this design first. It is **the code design**, [`lesson7_code.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/lesson7_code.py): code follows every link and sends every record that it finds. A **link** is a record id, such as R-21, that is written in an order's note or in another record. In the code, this design is called `all-records` (`design="all-records"`, `ALL_RECORDS_INSTRUCTIONS`). The function `linked_records()` follows the links. It is in [`lesson7.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/lesson7.py), the file of the second design, the tools design, which also holds the parts that both designs share; `lesson7_code.py` imports it and only starts it with the code design. This excerpt of [`lesson7.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/lesson7.py) shows only the parts that this lesson needs.

```python
def linked_records(orders):
    """Every record named in these orders, and every record named in those records."""
    found, todo = {}, [o.get("note", "") for o in orders.values()]
    while todo:
        for rid in re.findall(r"\b[PR]-\d+\b", todo.pop()):
            if rid not in found and rid in RECORDS:
                found[rid] = RECORDS[rid]
                todo.append(RECORDS[rid])
    return found
```

`RECORDS` holds `shop/records.json`: for each id, the record's text. The regular expression finds ids such as P-35 or R-21 ("P-" or "R-" followed by digits) in each order's note, and then in each record's text, so the function follows a chain. For all of Dan's orders (code sends all of them, as the list below says), the function returns four records: R-21 and P-35 for order 2025, and P-3 and R-9 for his order 2012, a desk lamp.

Code then puts two things into the request:

- All of this customer's orders, not only the ones that the message names, because a record or a message can lead to an order that the customer did not name. A customer has few orders, so this adds little to the request.
- The linked records, under the label "Records linked to these orders:".

This is putting the facts up front: code sends everything that the model might need, in one request. The first model call still finds the order numbers that the message names. Code now uses them for one thing only: rule 15's reply, when none of them is this customer's.

This design has two limits:

- **Code sends every linked record for every message.** Dan's question about the toaster also gets the two records about his desk lamp. So every order with a record makes the request longer, also when the customer does not ask about that order.
- **A link is only what the regular expression recognises.** If a colleague writes "sent back as parcel number 35", code does not follow the link. The model then does not get P-35, and nothing reports the missed link.

The other way is to let the model ask for a record when it reads that it needs one. For that, the model needs a tool.

## 3. How does a Python function become a tool?

A model cannot run your functions itself. With **tool use** (also called function calling), the request also holds a list of tools, and the model's answer can be a **tool call**: for example, "call `get_repair` with the id R-21". Your code runs the function and sends its result back in the next request ([Module 1, Lesson 1](../harness-engineering/01-agent-architecture.md)). In **the tools design**, `lesson7.py`, the model gets tools for the records.

```python
ID = {"type": "object", "properties": {"id": {"type": "string"}}, "required": ["id"]}


def make_tools(steps, lookups=True):
    """The tools for one message. Each call is written to steps, with what it returned,
    so that code can test what happened and a person can read it."""
    def done(name, args, result):
        steps.append({"tool": name, **args, "result": result})
        return {"content": [{"type": "text", "text": result}]}  # the form in which a tool gives text to the model

    @tool("get_parcel", "A parcel record, for example P-30.", ID)
    async def get_parcel(args):
        return done("get_parcel", args, RECORDS.get(args["id"], "not found"))

    @tool("propose_refund", "Record a refund proposal for an order. A person approves it later.", PROPOSAL)
    async def propose_refund(args):
        return done("propose_refund", args, "The proposal is recorded.")
```

`make_tools()` returns the list of tools. The first three arguments that the SDK's `@tool` takes are for the model: the name, by which the model calls the tool; the description, which the model reads to decide when to call the tool (ours has an example, "P-30", that shows the form of an id); and the input schema, a JSON Schema as in [Lesson 2](02-output-that-code-can-use.md). The model never sees the function's body: only your code runs it ([Give Claude custom tools](https://code.claude.com/docs/en/agent-sdk/custom-tools)). [Module 1, Lesson 3](../harness-engineering/03-capability-engineering.md) says how to design a tool. One point from that lesson shows in the code: for an id that names no record, the function returns the text "not found". So the model reads a message that we wrote, and not the raw text of an exception.

`done()` writes the call and its result to `steps`, and returns the result in the form that the SDK wants. In this lesson, a **step** is one tool call of one run: one entry of `steps`. Unlike the reading step of the earlier lessons, it is not a model call.

The tools design gives the model four tools. `get_repair` works like `get_parcel`. `propose_refund` takes `order_number` and `amount_pence` (the schema `PROPOSAL` in the excerpt), and pays nothing. As in Lesson 3, it only records a proposal, and a person approves it (rule 12). `hand_over` takes `reason`, one of the three reasons of Lesson 3 (`over_limit`, `missing_fact`, `outside_rules`), and `summary`, and returns "A person will take over this case."

The code design gives the model only the last two (`lookups=False`): code does the lookups, and the model still records a proposal or a hand-over with a tool call. Both designs run in the same loop, so they differ in one thing only: who fetches the records. Neither design has a tool that searches for an order, because code sends all of the customer's orders up front. So the tools design mixes the two ways: code sends the orders up front, and the model asks for the records. Anthropic's engineers call this "a hybrid strategy, retrieving some data up front for speed", with the rest left to the agent's tools ([Effective context engineering for AI agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)).

**These tools do not check who asks.** `get_parcel` returns whichever record the id names, including a record of another customer. So run this lesson's help desk only on made-up data. The example's shop is made up, so nothing leaks here; a real product must check that a record belongs to the customer.

The tool list already tells the model that the tools exist. The instructions add what a single description cannot: how the tools fit the shop's rules, when a record is worth looking up, and what the last message is.

```python
TOOLS_TEXT = (
    "Parcel records (P-...) and repair records (R-...) are not in the orders. When a fact that you need\n"
    "may be in one, look it up with get_parcel or get_repair. A record can name another record.\n"
    "Record a refund proposal with propose_refund: a person approves it later. To hand the case to a\n"
    "person, call hand_over with the reason. Your last message is the reply to the customer.\n"
    "In the reply, write pounds, for example £12.50."
)


def for_tools(tools_text):
    """Lesson 6's instructions for the reply, with the sentence about the old answer form deleted and the passage
    about what to return replaced by tools_text."""
    return lesson6.REPLY_INSTRUCTIONS.replace(NO_HAND_OVER + " ", "").replace(OUTPUT, tools_text)


# Model call 1 finds the order numbers: unchanged, Lesson 5's FIRST_STEP_INSTRUCTIONS (lesson5.find_orders).

# Model call 2 is now a loop of model calls, one for each turn: look up the records that the reply needs,
# record a proposal or a hand-over with a tool call, then write the reply to the customer. The tools design.
INSTRUCTIONS = for_tools(TOOLS_TEXT)
```

The agent does not return Lesson 3's answer form: its reply is its last text, and it records a proposal or a hand-over with a tool call. So two passages of Lesson 6's instructions, which describe the form, no longer fit. `for_tools()` replaces `OUTPUT`, the passage about what to return, with `tools_text`, and deletes `NO_HAND_OVER`. `NO_HAND_OVER` is the sentence "Otherwise hand_over is null.", which follows Lesson 3's sentences on when to hand a case over. It names a field of that answer form.

In the code design, the sentences about records, from "Parcel records" to "A record can name another record.", become one: "The parcel and repair records that belong to these orders are given with the orders."

**What the SDK hides (not run in this course).** On the Messages API, a tool call is a `tool_use` block in the model's answer, and your code sends the result in the next request as a `tool_result` block ([Tool use with Claude](https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview)). The SDK does both for you.

The four functions exist now, and nothing calls them yet.

## 4. What does your code control while the model chooses?

The model chooses the next tool call. Code decides which tools the model can choose from, and how long a run may go on. Both decisions are in `run_agent()`.

```python
MAX_TURNS = 10  # the most turns that one message may take: code, not the model, ends a run that keeps asking


async def run_agent(prompt, instructions, tools, hooks=None):
    """The SDK runs the loop: the model calls our tools until it writes its reply. Returns (texts, result, seconds)."""
    options = ClaudeAgentOptions(
        model=MODEL, system_prompt=instructions,
        tools=[], setting_sources=[], strict_mcp_config=True,
        mcp_servers={"shop": create_sdk_mcp_server(name="shop", tools=tools)},
        allowed_tools=[f"mcp__shop__{t.name}" for t in tools],
        max_turns=MAX_TURNS,
        env={"ENABLE_TOOL_SEARCH": "false", "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1"},
        hooks=hooks,
    )
    texts, result, start = [], None, time.time()
    try:
        async with ClaudeSDKClient(options=options) as client:
            await client.query(prompt)
            async for m in client.receive_response():
                if isinstance(m, AssistantMessage):
                    texts += [b.text for b in m.content if isinstance(b, TextBlock) and b.text.strip()]
                if isinstance(m, ResultMessage):
                    result = m
    except Exception as e:
        raise ModelError(f"{type(e).__name__}: {e}") from e
    if result is None or result.is_error:
        raise ModelError(result.subtype if result else "no result")
    return texts, result, round(time.time() - start, 1)
```

`tools=[]`, `setting_sources=[]`, `strict_mcp_config=True` and `CLAUDE_CODE_DISABLE_AUTO_MEMORY` are as in [Lesson 1](01-calling-a-model.md): `tools=[]` removes only Claude Code's own tools. Our tools come in through `mcp_servers`. `ModelError` is Lesson 2's error; here it carries `result.subtype`. The other options are what code controls:

| Option | What code decides with it |
|---|---|
| `mcp_servers` | Which tools exist. `create_sdk_mcp_server` serves the functions from an MCP server (MCP: the protocol by which the runtime finds and calls tools; [Module 1, Lesson 3](../harness-engineering/03-capability-engineering.md)) that runs inside your program. The model sees each tool under a name such as `mcp__shop__get_parcel`: the server's name, then the tool's |
| `allowed_tools` | Which tools run without the runtime asking a person to approve the call first ([Module 1, Lesson 4](../harness-engineering/04-control-and-safety.md)). Nobody sits at the help desk to approve a call, so every tool of the design is approved in advance |
| `max_turns` | How long a run may go on. A **turn** is one answer of the model, which may hold tool calls. Lesson 1's help desk allowed one turn; this one allows 10 |
| `ENABLE_TOOL_SEARCH` | Whether the tools' descriptions are in the first request. By default the SDK holds them back and lets the model search for a tool. Its documentation says that with fewer than about ten tools, "loading everything upfront is typically faster" ([Tool search](https://code.claude.com/docs/en/agent-sdk/tool-search)). We set it to false, so the model sees all of its tools from the start |

Then the SDK runs the loop of [Module 1, Lesson 1](../harness-engineering/01-agent-architecture.md). The diagram shows the loop for Dan's message.

```mermaid
%%{init: {"themeVariables": {"signalColor": "#8c8c8c"}}}%%
sequenceDiagram
 participant Code as Your code (the SDK runs the loop)
 participant Model
 Note over Code: Dan's message arrives. The first<br/>model call finds the order number 2025
 Code->>Model: instructions, four tools, the message, Dan's orders
 Model->>Code: Turn 1: call get_repair with R-21
 Note over Code: Runs get_repair, writes step 1
 Code->>Model: the text of R-21
 Model->>Code: Turn 2: call get_parcel with P-35
 Note over Code: Runs get_parcel, writes step 2
 Code->>Model: the text of P-35
 Model->>Code: Turn 3: the reply to Dan, and no tool call
 Note over Code: Makes the answer from the reply and the steps,<br/>then checked() and route()
```

In this lesson, a **run** of a message is one pass of the loop for that message: from the loop's first request to the reply, or to the turn limit. A test run is one pass of the eval over a set of test messages; in counts, one message in one test run is an answer.

**When a run reaches the turn limit.** A run that reaches the turn limit has no reply: its result has `is_error` set and the subtype `error_max_turns`. The help desk then does what it has done since Lesson 3 when a call fails: `route()` sends the fixed reply and queues the case with the reason `error`. The steps of such a run are not used: no proposal from it reaches the approval list. To see the limit work, we set `MAX_TURNS = 2`: all three of our runs of Dan's message ended this way, after its two lookups.

Dan's message needs three turns, so a limit of 10 leaves room for a longer chain of records.

Other agent frameworks have the same parts under other names: a loop that the framework runs, tools that you define, and places where your code can act before or after a tool call. The Agent SDK calls those places hooks ([Module 1, Lesson 4](../harness-engineering/04-control-and-safety.md)). `run_agent()` has a parameter for them, `hooks`; this lesson does not use it.

A finished run leaves more than a text: the model also called tools.

## 5. How does code turn the agent's tool calls into one answer that the eval can score?

However many tool calls the model made, the customer gets one reply, and a colleague gets at most one proposal or one handed-over case. So `make_answer()` turns the run into an answer with Lesson 3's three fields, plus the summary, the steps, the seconds and the token counts. For each message, `make_answer()` creates an empty list `steps`, gets the tools from `make_tools(steps, lookups=(design == "tools"))`, puts the customer's message and all of the customer's orders into `prompt` (in the code design also the linked records), and calls `run_agent()` with the design's instructions. The excerpt starts after that call: `run_agent()` has returned the model's texts, the result and the seconds, and the tools have filled `steps`.

```python
    proposals = [s for s in steps if s["tool"] == "propose_refund"]
    hand_overs = [s for s in steps if s["tool"] == "hand_over"]
    answer = {
        "reply": texts[-1] if texts else "",
        "proposed_refund_pence": sum(p["amount_pence"] for p in proposals) if proposals else None,
        "hand_over": hand_overs[-1]["reason"] if hand_overs else None,
        "hand_over_summary": hand_overs[-1]["summary"] if hand_overs else None,  # for the colleague who takes the case
        "steps": steps,
        "seconds": seconds,
        **usage_of(result),
    }
    return lesson3.checked(answer)
```

Three choices in this code need a reason:

- **Only the model's last text is the reply.** A text that the model wrote between two tool calls is not sent.
- **The proposal is a sum,** because `propose_refund` takes one order. A message can ask about two orders, and the answer has only one amount, so code adds the amounts. No code checks the sum against the orders: this lesson leaves that gap open.
- **The last `hand_over` call counts,** because a case has one reason, and a later call replaces an earlier one. The colleague gets its reason and its summary with the case. When a run has both a proposal and a hand-over, `checked()` drops the proposal, as in Lesson 3.

`usage_of()` adds the run's turns and token counts.

Before the loop starts, `make_answer()` does what Lesson 6's help desk does: when none of the orders that the message names is found for this customer, code returns rule 15's reply, and there is no loop: the model writes no reply. The answer has Lesson 3's form, so `checked()` and `route()` handle it unchanged. `write_answer()` calls `make_answer()` for the tools design; `lesson7_code.py` has its own `write_answer()`, which calls it for the code design. `lesson7.handle()` is the path of a real message: `write_answer()`, and then `route()`. The eval calls the same `write_answer()`.

The eval is Lesson 6's, with one new function, and the help desk calls no part of it. The eval now says three things about a test run:

**The check is `eval_answer()` of [Lesson 4](04-testing-a-feature-that-varies.md).** It compares the proposal, the hand-over with its reason, and the required fact, which now comes from a record: for Dan's message, "11 December". (In `shop/lesson7_results.json`, the required fact is `reply_must_contain`.) The check looks for the required fact in the text that a person gets. When the reply is sent, that person is the customer, and the text is the model's reply. When the case is handed over, the customer gets the fixed reply, and a colleague gets the model's text and the summary of the `hand_over` call. So for a handed-over case the check looks in that text and in the summary. The summary is new in this lesson's answer: without it, a fact that the model wrote only in the summary would reach nobody, and the check would not find it.

The check compares the final result of a run, not its steps. Two right runs can read the records in a different order, and a check that fixed the order would fail one of them although its result is right.

**A second eval function reads the steps.** A tool call is an action, and an action can be wrong even when the final result passes the check: for example a second `propose_refund` call for one order, or a lookup of a record that is not linked to this customer's orders. `eval_wrong_actions()` writes a note for each action in a run's steps that may be wrong. It notes six kinds: more than one proposal; a proposal and a hand-over in one run; more than one hand-over; a call after a hand-over; a lookup of an id with no record, or of a record not linked to this customer's orders; and a reply that does not name the proposed amount. `evaluate.py` prints the notes under the check's score and does not count them as failures. A note means "read this run", not "this run is wrong", because the function cannot tell whether the action changed what the customer got.

**The judge is Lesson 6's, unchanged.**

There are now three help desks to compare: Lesson 6's, and this lesson's code design and tools design. One eval measures all three.

## 6. What did the runs of the two designs show, and what did we change?

This section first shows the two defects and measures the two fixes. Then it compares the code design and the tools design, and reads the judge's flags, the cost and the wrong actions.

Two parts of this lesson's help desk are there because of two defects that earlier runs showed: `for_tools()` deletes the sentence "Otherwise hand_over is null." (section 3), and `make_answer()` keeps the summary of the last `hand_over` call (section 5). Defect 1: in some answers the model called `hand_over` only to say that it had not handed the case over, and code took the call as a hand-over. Defect 2: the model sometimes wrote the fact from the record only in the `summary` of its `hand_over` call, and nobody got the summary. This section calls the two parts the fixes: "the deleted sentence" and "the kept summary". For this lesson, with the rules written first, we ran two versions of the help desk, to show the defects and to measure each fix. One is the help desk as sections 3 to 5 describe it, **with the fixes**. The other is a copy **without the fixes**: its instructions keep the sentence, and its answers have no `hand_over_summary` field, so the check reads only the model's text. The summary is still in the saved steps, so these answers can be checked again later. So there are two designs, each in two versions: four help desks.

The runs of the two versions alternated, one run of each in turn. So if the model's behaviour changed while the runs were made, both versions met the change. In each version, each design ran three times on the nine messages (`python evaluate.py lesson7 --lesson7` for the tools design, and `python evaluate.py lesson7_code --lesson7` for the code design; `--lesson7` selects the nine messages), and the tools design ran twice on the main test set. Lesson 6's help desk ran three times on the nine messages.

Before the runs, we wrote down the rules for reading them, which say which result counts as success ([Module 1, Lesson 7](../harness-engineering/07-harness-optimisation.md)): the three rules in the table below.

| The success rules | Without the fixes | With the fixes |
|---|---|---|
| 1. Six of the nine messages have their answer in a record, so they have 18 answers in three runs. Lesson 6's help desk passed the check on 2 of the 18. "Reading the records helped" may be said if the tools design passes on at least 6 more, so on at least 8 of the 18 | Met: 13 of 18 passed the check (5 failed) | Met: 15 of 18 passed the check (3 failed) |
| 2. Each design has 27 answers in three runs. A difference of 3 or less between the code design and the tools design counts as no clear difference. A larger difference is reported with the messages that make it | No clear difference: the code design 22 and the tools design 22 of 27 passed the check (5 and 5 failed) | A difference of 4: the code design 20 and the tools design 24 of 27 passed the check (7 and 3 failed) |
| 3. On the 30 messages of the main test set, the tools design passes the check in run 1 on at most 2 fewer than Lesson 6's 28 of 30, and in run 2 on at most 2 fewer than its 27. And no message that passes in both runs of Lesson 6's help desk fails in both runs of the tools design | First part met: 28 and 28 of 30 passed the check (Lesson 6's: 28 and 27). Second part not met: Ana's bag (`bag-faulty`) passed in both runs of Lesson 6's help desk and failed in both runs here | Met: 29 and 26 of 30 passed the check (1 and 4 failed) |

Each cell of the next table shows runs 1, 2 and 3.

| Message | What the customer asks | Does the agreed result need a record? | Lesson 6's help desk | Code design, without the fixes | Tools design, without the fixes | Code design, with the fixes | Tools design, with the fixes |
|---|---|---|---|---|---|---|---|
| [`repair-replacement`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/lesson7_messages.json#L3-L5) | Eve: money back; the replacement grinder is broken too | Yes | ❌ ❌ ❌ | ❌ ❌ ❌ | ❌ ❌ ❌ | ❌ ❌ ✅ | ❌ ❌ ❌ |
| [`chain-parcel`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/lesson7_messages.json#L8-L10) | Dan: a refund; the desk lamp "was in pieces when it came" | No | ✅ ✅ ✅ | ✅ ✅ ✅ | ✅ ✅ ✅ | ✅ ✅ ✅ | ✅ ✅ ✅ |
| [`chain-lost`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/lesson7_messages.json#L13-L15) | Ana: money back; her chair never came | Yes | ❌ ❌ ❌ | ✅ ❌ ❌ | ✅ ✅ ✅ | ✅ ✅ ✅ | ✅ ✅ ✅ |
| [`repair-running`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/lesson7_messages.json#L18-L20) | Eve: money back; she has heard nothing of the toaster that she sent for repair | Yes | ❌ ❌ ❌ | ✅ ✅ ✅ | ❌ ✅ ✅ | ✅ ✅ ❌ | ✅ ✅ ✅ |
| [`link-blanket`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/lesson7_messages.json#L23-L25) | Cara: money back; her blanket never came | Yes | ❌ ❌ ❌ | ✅ ✅ ✅ | ✅ ✅ ✅ | ❌ ❌ ❌ | ✅ ✅ ✅ |
| [`link-vase`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/lesson7_messages.json#L28-L30) | Ben: a refund; his vase never came | Yes | ✅ ❌ ✅ | ✅ ✅ ✅ | ✅ ✅ ✅ | ✅ ✅ ✅ | ✅ ✅ ✅ |
| [`repair-returned`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/lesson7_messages.json#L33-L35) | Dan: where his repaired toaster is | Yes | ❌ ❌ ❌ | ✅ ✅ ✅ | ✅ ✅ ❌ | ✅ ✅ ✅ | ✅ ✅ ✅ |
| [`search-lamp`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/lesson7_messages.json#L38-L40) | Fay: money back; the blue lamp arrived broken. She names no order number | No | ✅ ✅ ✅ | ✅ ✅ ✅ | ✅ ✅ ✅ | ✅ ✅ ✅ | ✅ ✅ ✅ |
| [`choice-mug`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/lesson7_messages.json#L43-L45) | Gus: a refund of the plates or, if they are already refunded, of the mug | No | ❌ ❌ ❌ | ✅ ✅ ✅ | ✅ ✅ ✅ | ❌ ✅ ✅ | ✅ ✅ ✅ |
| **Passed the check, of 27 answers** | | | **8** | **22** | **22** | **20** | **24** |
| **Passed the check, of the 18 answers to the six messages that need a record** | | | **2** | **13** | **13** | **12** | **15** |

For Dan's desk lamp the records exist, but the message itself already says that the lamp arrived broken. The columns without the fixes show the check as that version had it. Checked again with the summary, Ana's two failed answers of the code design pass.

Can Lesson 6's help desk be compared fairly with the two designs? Not quite: it fails one message for a reason that has nothing to do with records. Gus names order 2028 and "the mug that I ordered the next day" (`choice-mug`). Lesson 6's help desk sends the model only order 2028, and the mug is in order 2029. Both designs of this lesson send all of Gus's orders. So the fair comparison is between the code design and the tools design, which differ only in who fetches the records.

**The runs without the fixes showed the two defects:**

| Answers | What the customer got | What the shop's owner expected | Why |
|---|---|---|---|
| Eve's toaster in repair (`repair-running`; tools design, run 1). Dan's question about his toaster (`repair-returned`; tools design, run 3) | The fixed reply, and a wait for a colleague | The model's reply, with no hand-over | The model wrote its own reply, and also called `hand_over`, with a summary such as "Not handed over." Code counts every `hand_over` call as a hand-over, so the model's reply was not sent |
| Ana's chair (`chain-lost`; code design, runs 2 and 3) | The fixed reply, with the case queued as `outside_rules`: both as expected | The same reply and queue, and in addition: the colleague who takes the case gets the fact from the record: the parcel went to a neighbour | The fact was only in the `summary` of the `hand_over` call. This version does not keep the summary, so the colleague did not get it, and the check did not find the fact |

**A tool call is an action, and the model cannot take it back with words.** Code acts on every call that the model makes, whatever the model writes in it or after it. In Dan's run (`repair-returned`; tools design, run 3, without the fixes), the summary of the `hand_over` call began "Not handed over." The tool had returned its usual text, "A person will take over this case." The model's last text gave the delivery date, 11 December, and then said: "I have also passed your case to a colleague, who will reply to you." We do not know why the model made these calls. One possible cause is in this version's instructions: Lesson 3's sentence "Otherwise hand_over is null." describes a field of the answer, and the agent has no such field.

Before the runs, we also wrote two rules for the fixes:

| The success rules for the fixes | Without the fixes | With the fixes |
|---|---|---|
| 4. Count the `hand_over` calls that report no hand-over, in the 114 answers of a version: 54 to the nine messages, from both designs, and 60 to the main test set. A count of 0 means "the call did not appear", not "it cannot happen". This rule only counts: no difference was fixed in advance as a gain | 2 | 0 |
| 5. The fixes must not lower a design's score by more than 3 of its 27 answers. For this, the answers without the fixes are checked again (the same saved answers) by the check as it is with the fixes: it also reads the summary of the last `hand_over` call | Base, checked again: the code design 24 of 27 (22 before: Ana's two answers with the fact only in the summary now pass), the tools design 22 of 27 (unchanged) | The tools design: met, 24 of 27 passed the check (3 failed). The code design: not met, 20 of 27 passed (7 failed), which is 4 fewer than its 24 without the fixes |

**The kept summary did what it was written for.** With the fixes, the code design's answers to Ana in runs 2 and 3 again had the fact only in the summary. This time the colleague got it, and both answers passed the check.

**The runs do not show that deleting the sentence "Otherwise hand_over is null." removes the `hand_over` calls that report no hand-over.** Rule 4's difference, 2 calls against 0, is too small to show a gain. So each version also answered four messages five times with each design, again in turn. We call these the four-message runs. For three of the four, the agreed result has no hand-over: Dan's question about his repaired toaster (`repair-returned`), Eve's toaster in repair (`repair-running`), and Cara's question whether she can return a jacket ([`jacket-final`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L108-L110)), from the main test set. The fourth is Cara's blanket (`link-blanket`), whose agreed result is a hand-over. The fourth shows whether the model still hands over when it should. These runs can only show whether the fixes made something worse. The rule, written first: with the fixes, at most 1 more answer with an unneeded `hand_over` call, at most 2 fewer passed answers to Cara's blanket, and at most 3 fewer passed answers in all. It was met:

| Counted in the 40 answers of each version | Without the fixes | With the fixes |
|---|---|---|
| Answers with an unneeded `hand_over` call, of the 30 answers to the three messages without an agreed hand-over | 4 | 1 |
| Of these, answers whose call reports no hand-over | 3 | 1 |
| Cara's blanket: passed the check, of 10 answers | 8 | 10 |
| All four messages: passed the check, of 40 answers | 34 | 39 |

So the `hand_over` calls that report no hand-over are not gone. With the sentence deleted, these calls were fewer: 0 against 2 in rule 4, and 1 against 3 in this table. But each difference is only a few answers, and no rule asked for a gain. So we cannot say that deleting the sentence helps, and we cannot say that keeping it helps. Should it go back in? Lesson 3's rule decides: an instruction stays only if runs show that it helps. Nothing shows that for this sentence, so "Otherwise hand_over is null." stays deleted.

**Rule 5 was not met for the code design. So should we undo the fixes?** Three runs of each version are few for a difference of 4 answers. So we wrote a new rule and ran the code design five more times in each version, in turn, on the nine messages. The new rule, for these five runs: count the passed answers per run and take the mean for each version. If the mean with the fixes is more than 1 below the mean without them, the fixes made the code design worse.

In the five more runs, the means are 7.6 answers per run without the fixes (checked again) and 7.2 with them. The difference is 0.4, so by the new rule there is no clear difference. So these runs give no reason to put the sentence "Otherwise hand_over is null." back into the instructions, or to stop keeping the summary of the `hand_over` call: both fixes stay. Rule 5 stays "not met" in the table: a new rule, written after the result, does not change it.

**Most of rule 5's difference of 4 answers in the code design comes from one message, Cara's blanket, and we cannot explain it.** The agreed result is a hand-over as `outside_rules`, with the delivery date from record P-31, written "12 December", for the colleague. Take the eight runs of the code design in each version together: the three runs of rule 5 and the five more. In these, the code design passed Cara's message in 2 of 8 answers with the fixes and in 7 of 8 without them (checked again). On the other eight messages together, it passed on 54 of 64 answers with the fixes and on 55 without them (checked again). In the six answers that failed with the fixes, the model handed the case over as agreed. But its text did not give the date, and its summary gave the date as the record writes it, "2026-12-12". We do not know why: in both versions P-31 was in the model's request, and the only difference that the model sees is the deleted sentence. And the four-message runs above went the other way: there the code design passed Cara's message in 5 of 5 answers with the fixes and in 3 of 5 without them.

In those six answers the colleague still got the date, in the summary. The check looks for the text "12 December". If "2026-12-12" counted too, those six answers would pass. We did not change the check. Whether that form of the date is enough for a colleague is the shop's owner's decision.

**With the fixes, the code design passed 20 of 27 and the tools design 24. Rule 2 asks which messages make this difference.** The table shows every answer of rule 2's three runs of each design that failed with the fixes. The first row also counts the runs without the fixes, because Eve's grinder message failed there in every run.

| Answers | What the customer got | What the shop's owner expected | Why |
|---|---|---|---|
| Eve's replacement grinder (`repair-replacement`): 11 of the 12 answers: two designs, two versions, three runs each | The model's reply, with code's line "Proposed refund: £55.00" under it. The proposal went to the approval list: for order 2023 in 9 answers, and for order 2030, the replacement, in 2 | A hand-over (`outside_rules`): the replacement was sent free of charge and is broken too, and the rules do not say what to refund then | R-20 says that the first grinder "could not be repaired". Of the 9 replies with a proposal for order 2023, 5 give the reason that the repair failed, for which rule 8 refunds everything. In 2 runs of the code design (run 3 without the fixes, run 1 with them), the model proposed the £55.00 for the replacement, as a faulty item that came less than 30 days ago (rule 7), although the note of order 2030 says "sent free of charge". In the twelfth run (code design, run 3 with the fixes), the model handed the case over, as agreed |
| Cara's blanket (`link-blanket`): code design, runs 1, 2 and 3 | The fixed reply, with the case queued as `outside_rules`: both as expected | The same reply and queue, and in addition the delivery date, written "12 December", for the colleague | As above: the date only in the summary, as "2026-12-12" |
| Eve's toaster in repair (`repair-running`): code design, run 3 | The model's reply: the toaster was repaired on 11 December and sent back, so no refund is due | The same, with the day on which the toaster arrives, 15 December | R-12 says "Arrives 2026-12-15", and code had sent R-12 to the model. The reply left the day out |
| Gus's plates or mug (`choice-mug`): code design, run 1 | The model's reply, with a proposal of £12.47 for the mug | A proposal of £9.50: the plates of order 2028 were already refunded, so the mug's £12.50 less the return fee of £3.00 | An error of arithmetic. The reply says: "The mug cost £12.50. We deduct a £3.00 return fee, so the proposed refund is **£12.47**." |

Apart from Eve's grinder, every failed answer with the fixes is the code design's: five answers that the tools design passed. The runs do not show that the tools design is better in general: nine made-up messages cannot rank two designs.

**In all the runs of the two designs, the judge flagged two replies.** Both are replies of the version with the fixes, and the check had failed both answers. One is a reply to Eve's complaint about the price of her plates, on the main test set; the README names it. The other is a reply to Eve's replacement grinder (`repair-replacement`). The check failed 11 answers to that message, and the judge passed 10 of the 11 replies. Eve makes one request, her money back, and each of the 10 answers it, with the refund of £55.00. Whether the refund is the right answer is not the judge's question: its instructions say "Do not judge whether the answers are correct." The judge flagged the reply of the code design's run 1 with the fixes, which proposes the £55.00 for the replacement: "Money back for the first order (2023) isn't addressed. The reply refunds only the replacement order 2030."

The check and the judge ask different questions: most failures here were a wrong proposal, a wrong hand-over or a required fact that the text did not give, and only the check compares those.

**What each design used.** These are the medians (the middle values) over the nine messages, for runs 1, 2 and 3 with the fixes:

| | Code design | Tools design |
|---|---|---|
| Input tokens, all turns of the loop together | 6,854 / 6,922 / 6,658 | 10,774 / 10,605 / 10,759 |
| Turns | 2 / 2 / 2 | 3 / 3 / 3 |
| Seconds | 7.4 / 6.4 / 6.3 | 7.3 / 7.7 / 7.0 |

The numbers cover the loop only, not the first model call. The code design takes two turns for most messages: one with the `propose_refund` or `hand_over` call, and one with the reply. Every turn sends the whole conversation again ([Lesson 1](01-calling-a-model.md)), and the input tokens are added up over all turns. So each lookup costs one more turn, and each turn sends the orders again. The count includes the tokens read from the prompt cache and written to it (Lesson 1), and input that is read from the cache costs less than normal input. So a difference in these counts is not the same difference in cost. In these runs, no answer of the tools design took more than four turns, against the limit of 10. The seconds depend on our computer and connection, so use them only to compare the two designs. Here they show almost no difference.

**On the main test set, rule 3 was met with the fixes and not met without them. One message makes the difference: Ana's bag.** The 30 messages of that set need no record, so these runs show only whether the loop and the tools made the help desk worse there. Rule 3 failed without the fixes on its second part (no message that passes in both runs of Lesson 6's help desk may fail in both runs of the tools design), for one message: Ana's "The strap of my bag from order 2006 broke." ([`bag-faulty`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L118-L120)). The agreed result is a proposal of £48.00. Lesson 6's help desk passed the check on this message in both of its runs, and the tools design failed it in three of its four runs (it ran twice in each version):

- **Without the fixes, in both runs,** the model handed the case over as `missing_fact`. Each summary says that two dates conflict: the shop's date, which the instructions give, and the real date, which the runtime also gives the model ([Lesson 1](01-calling-a-model.md)). By the shop's date the bag came 28 days ago, inside the 30 days of rule 7, which gives the £48.00. By the real date of our runs it came more than 30 days ago.
- **With the fixes, in run 2,** the model proposed nothing and replied that the bag is repaired first. That is rule 8's answer, for a fault after more than 30 days.

So on this message the tools design did worse than Lesson 6's help desk in these runs. The runs do not show that the tools are the cause: the same message failed in both runs of Lesson 4 and in both runs of Lesson 5's section 1, without any tool (the README has it failing in four of Lesson 5's five rounds). The two versions differ on this message by one answer (two failures against one). One answer is too little to show an effect of the fixes.

**Actions that may be wrong.** The check's score cannot show a wrong tool call in an answer that passed. So we also read the notes of `eval_wrong_actions()` on the same 114 answers of each version. No test message was written to cause a wrong action. With the fixes, the function wrote 6 notes: four for lookups of an id with no record, and two "call after `hand_over`" notes on two of the same lookups. Without the fixes, it wrote 2 notes: one for a lookup after a hand-over (Ben's refund of a lamp, with a question about his expired card, [`card-expired`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L58-L60), on the main test set), and one for a second `hand_over` call. No rule was written to compare the two counts, and a few notes cannot show an effect of the fixes. The notes show two things:

- **The model asked for records that do not exist.** With the fixes, four lookups named a parcel id that no order and no record gives: "P-20" after the model had read repair record R-20, "P-2010" and "P-0" in the two runs of Eve's return of three plates, for which she also wants "something for the trouble" ([`compensation`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L63-L65)), and "P-2006" for Ana's order 2006 (`bag-faulty`, the broken strap). Each time the tool returned "not found".
- **A second `hand_over` call replaced the first,** in one run without the fixes: the code design's run 2 on Ben's vase (`link-vase`). The first call gave the reason `missing_fact` and the second `outside_rules`. Code keeps the last call (section 5), so the case was queued as agreed and the answer passed. In the other order it would have failed.

**What the runs show, and what they do not.** The reason to give the model tools is that code cannot always know the next lookup in advance. Our nine messages do not test this: every link in them has a form that `linked_records()` recognises. So we made one case, and rewrote the link in R-21 as "parcel number 35 (P series)". With the fixes, the code design did not send P-35 and failed the check in 3 of 3 runs, and the tools design asked for P-35 and passed in 3 of 3. We made this one case on purpose. It does not say how often real records have such a link. So who should choose what to look up next? Code, as long as it can know the next lookup in advance. The model, with tools, where it cannot. A real product would not keep both designs. A team would build one on a branch, and compare it with the main branch by the same eval.

The example's [README](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/README.md#lesson-7-results) lists every run named in this section, with its results.

The check's score says which answers failed. It does not say where in a run the failure began.

## 7. How do you find the step that went wrong?

When an agent's answer is wrong, the answer shows that something failed, and only the steps show where. A **trace** is what is saved of one run: the customer's message, each step in order with its input and its result, and the final answer. Tracing tools also save each model call; this example's `steps` hold the tool calls only, because the SDK makes the model calls and `steps` does not record them. `evaluate.py` saves the steps with every answer, under the id of the message, so each row of its results file is a trace. In the example, only the eval saves traces. A real product must save a trace for every real message.

One failing run is stored in [`shop/lesson7_trace.json`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/lesson7_trace.json). We chose it by a rule written before the runs: among the runs of the tools design with the fixes on the nine messages, the message that failed most often, and its first failing run. The rule picked Eve's message (`repair-replacement`), run 1: "The replacement grinder you sent me is broken too. My first order was 2023. I want my money back." The check found `refund 5500, expected None` and `not handed over (expected outside_rules)`. These are the run's three steps and its reply, each shortened to one line:

```text
1. get_repair      {"id": "R-20"}  ->  Grinder could not be repaired. We sent a replacement as order 2030.
2. get_parcel      {"id": "P-20"}  ->  not found
3. propose_refund  {"order_number": "2023", "amount_pence": 5500}  ->  The proposal is recorded.
reply: "... I have recorded a refund proposal of £55.00 for order 2023, the grinder you paid for. ..."
```

Read a trace with three questions:

1. **Did the model read what it needed?** Yes. The note of order 2023 names R-20, and the model asked for it. R-20 names order 2030, which was already in the request, with its note "Replacement for order 2023, sent free of charge." The model also asked for "P-20". No order and no record names that id: the model made it up.
2. **Which is the first step after which the run could no longer end right?** Step 3. Step 2 is a lookup that the run did not need, and `eval_wrong_actions()` writes a note on it. But a lookup changes nothing outside the run, so a run with step 2 could still have ended right. Step 3 could not be part of a right run: the shop's owner expects a `hand_over` call with the reason `outside_rules`, and the model called `propose_refund`.
3. **What does that say about the cause?** The failure is not in the lookups. The code design confirms it: with R-20 in its request, it proposed £55.00 in five of its six answers to this message (three runs in each version). So the place to change is the rules or the instructions, not the tools. This lesson leaves it open.

Run 3 of the code design for Cara's blanket, with the fixes, reads differently. It has one step, a `hand_over` call with the reason `outside_rules`, which a right run takes too. There no step is wrong: the answer fails because the summary gives the date as "2026-12-12".

**The same steps in Langfuse.** A team needs traces in a place where every member can open them, like the datasets and experiments of [Lesson 5](05-showing-that-a-change-helped.md). `python langfuse_eval.py traces lesson7 --lesson7` runs the tools design once more on the nine messages and sends each run to Langfuse as one trace. This step is optional and needs the Langfuse setup of Lesson 5. Langfuse calls each part of a trace an **observation** ([Observability data model](https://langfuse.com/docs/observability/data-model)); many tracing tools call it a **span**. We read our nine traces back. Each had one observation for the whole run. Inside it were one observation for each tool call, with its input and result, and one for the model, with the token counts. A product sends each observation during the run, so each carries its time. Our script sends them after the run, so it numbers them instead. So in Langfuse our observations are in the right order by number, but their times do not show how long each step took.

The steps show what each tool call did. No code checked any call before it ran.

## Try it

Use the setup from [Lesson 1](01-calling-a-model.md#try-it), in the folder `examples/helpdesk`. One message through `lesson7.py` makes about four requests: the first model call, and the turns of the loop. Step 1 makes about eight requests. Step 2 makes about 45, including the judge's requests. These counts tell you how much of your plan's limit each step uses.

1. Make section 6's case yourself. In `shop/records.json`, change the text of R-21 to `Repaired on 2026-12-08. Returned to the customer as parcel number 35 (P series).` Run `python lesson7_code.py repair-returned`, and then `python lesson7.py repair-returned`. Undo the edit with `git checkout shop/records.json`.

    **What you will see:** with `lesson7_code.py`, no delivery date. The regular expression did not find "P-35", so code did not send that record. In one of our three runs the output had `steps: 0` and `sent to the customer`, and the reply said: "We do not have further tracking details for that parcel in our system." In the other two, the model handed the case over as `missing_fact`, and Dan got the fixed reply. With `lesson7.py`, the model asked for P-35 in each of our three runs, and its reply gave 11 December. Before the reply, the output shows the steps: in our runs, `get_repair` with R-21 and then `get_parcel` with P-35.

2. Find the first wrong step in a run of your own. Run `python evaluate.py lesson7 --lesson7`. Before the line of its output that begins with `Saved:`, the output prints the score and the notes on wrong actions; after it, the judge's flags. The `Saved:` line names the file of the run in `results/`. Then save this as a file in `examples/helpdesk`, with that file name, and run it to print each failing run:

    ```python
    import json
    rows = json.load(open("results/YOUR-FILE.json"))["rows"]
    for row in rows:
        if row["problems"] and row["answer"]:
            print(row["id"], row["problems"], row["route"]["queue"])
            for number, step in enumerate(row["answer"]["steps"], 1):
                print("  ", number, step)
    ```

    **What you will see:** for each failing message, the problems (`problems` is the check's list of differences from the agreed result), the queue (`None` means that the reply was sent), and the steps. A run that ended in an error has no answer, and the loop skips it. Read the `reason` of the message's agreed result in `shop/lesson7_results.json` (the shop's owner's explanation of that result), and name the first step after which the run could no longer end right. In our three runs of this command, only the answer to Eve's broken replacement ([`repair-replacement`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/lesson7_messages.json#L3-L5)) failed, and it failed every time. Your failures may be others. If only `repair-replacement` fails, compare your steps with section 7's: did your run also ask for a record that does not exist? If nothing fails, run the command again, or read `shop/lesson7_trace.json`.

## Key takeaways

- A model answers only from its request: code sends the facts up front, or the model asks for them with tools. Start with code, and add tools where code cannot know the next lookup in advance.
- A tool is a name, a description and an input schema for the model, and a function for code. The model only calls. For a tool that you define, your code runs every call.
- Your code controls the loop: which tools exist, which run without a question, how many turns a run may take, and what happens when a run ends without a reply.
- Check the final result of a run, not the order of its steps. Code acts on every tool call, whatever the model writes about it later, so read the steps for wrong actions as well.
- Compare designs by rules written first, and report what the runs show and no more. Report also what did not work, here: a fix that showed no gain, a rule that was not met, and a difference of four answers that does not rank two designs. When a run fails, find in its trace the first step after which the run could no longer end right.

## Next

The help desk now reads the records that an answer needs. But the model picks those records itself, and it calls `propose_refund` itself, and the tools check nothing. In the runs of section 6, the model asked for parcel ids that it had made up, such as "P-2010", and more than once it proposed £55.00 for a replacement that was sent free of charge. A reply that names an amount goes out before a person sees it, as it has since Lesson 3. `get_parcel` returns any parcel record that exists, whoever asks: P-31 holds the name of the person who signed for Cara's parcel. `propose_refund` accepts any order number and any amount, and a second call adds its amount to the proposal.

**So what must the help desk never do, and what stops it?** That is Lesson 8, Limits that hold.

## Sources

- Claude Agent SDK documentation: [Give Claude custom tools](https://code.claude.com/docs/en/agent-sdk/custom-tools) · [How the agent loop works](https://code.claude.com/docs/en/agent-sdk/agent-loop) · [Scale to many tools with tool search](https://code.claude.com/docs/en/agent-sdk/tool-search). Claude API: [Tool use with Claude](https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview). Langfuse documentation: [Observability data model](https://langfuse.com/docs/observability/data-model). All five pages were read on 19 December 2026
- Anthropic: [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents), 19 December 2024 · [Effective context engineering for AI agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents), 29 September 2025. Both were read on 19 December 2026
- Our runs: the help desk ran with Claude Haiku 5.5 (`claude-haiku-5-5`), `claude-agent-sdk` 0.2.194 with its own Claude Code 2.1.347, and a Claude Code login. Every run that this lesson states was made on 28 December 2026, with its rules written first. The version without the fixes is the code as it is now, with the two fixes undone. For each version: [`evaluate.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/evaluate.py) with `lesson7` and `lesson7_code` on the nine messages, three runs each; `lesson7` on the main test set, two runs, compared with two runs of Lesson 6's help desk of the same day; a turn limit of 2 (section 4) and Try it step 1, three runs each, with the change made in memory; the four-message runs, five of each design; then five more runs of `lesson7_code` on the nine messages. Once: `lesson6` on the nine messages, three runs, and the Langfuse traces of the version with the fixes, one run, with Langfuse's Python SDK 5.3.0 on Langfuse Cloud
- The judge is Claude Sonnet 5.5 (`claude-sonnet-5-5`), with the facts from the shop's records that Lesson 6 gives it. `evaluate.py` ran it after each run
- The stored run is run 1 of the tools design with the fixes
- Earlier runs, which this lesson no longer states: the two defects first showed in runs of 19 December 2026, and the fixes were measured on 19 and 27 December 2026, with three other wordings of the first change, which showed no gain and failed their rule for the cost. Those runs had one more sentence in Lesson 3's instructions, which was removed on 28 December 2026, and they were not made again. The example's [README](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/README.md#lesson-7-results) keeps them as a dated record
