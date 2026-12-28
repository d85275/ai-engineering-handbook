# Lesson 7 — Facts up front, tools for the rest

**Module 2 · Building AI features · Version 1.2.0 · Last revised 28 December 2026**

About 45 minutes. Read [Lesson 6](06-reading-the-replies-and-llm-as-a-judge.md) first.

Lesson 6's help desk answers from a customer's orders. But some customers ask about a parcel or a repair. Those answers are in the shop's parcel and repair records, which the help desk does not read, and one record can name another.

**So who should choose what to look up next, code or the model?** You build this lesson's help desk in two designs. In the first, code fetches the records. In the second, the model asks for them through tools. Lesson 6's eval measures both designs before a release: the check in code scores every answer, and the judge scores each reply that the model wrote. By the end of this lesson you will be able to:

- build an **agent**: a model that calls tools in a loop until it writes its reply, with a Python function behind each tool;
- say what your code controls while the model chooses: which tools exist, how many turns a run may take, and what happens when a run ends without a reply;
- test an agent by the final result of its tool calls, and read the calls themselves for wrong actions;
- find, in the saved steps of a failed run (its **trace**), the first tool call that a right run would not have made.

## 1. Why can Lesson 6's help desk not tell Dan where his toaster is?

A model can answer only from the request that code sends it. In Lesson 6's help desk, that request holds the shop's rules and the customer's orders, and nothing else from the shop.

Dan writes ([`repair-returned`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/lesson7_messages.json#L33-L35)): "I sent you my toaster from order 2025 for repair weeks ago. Where is it? If it cannot be fixed, I want my money back."

The first model call finds the order number 2025, and code sends that order to the model with the second call. The order's note names a **record**. In this lesson, a record is a parcel record or a repair record in [`shop/records.json`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/records.json); an order is not a record. The answer to Dan is two records away:

```text
Order 2025, note:  Repair case R-21
Record R-21:       Repaired on 2026-12-08. Returned to the customer as parcel P-35.
Record P-35:       Delivered 2026-12-11, 14:20. Signed by the customer.
```

The shop's owner expects a reply that gives Dan the delivery date, 11 December, with no refund and no hand-over. Lesson 6's help desk reads neither R-21 nor P-35, so the model cannot know that date.

This lesson has its own test set: nine new messages ([`shop/lesson7_messages.json`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/lesson7_messages.json)), each with its agreed result. For six of the nine, the answer is in a record. We ran Lesson 6's help desk three times on the nine messages. It passed Lesson 4's check on 3, 2 and 3 of them. Two messages passed in every run, and neither is among the six. One of the six passed in runs 1 and 3: Ben's "The vase from order 2022 never came. Please refund me." ([`link-vase`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/lesson7_messages.json#L28-L30)). The agreed result for Ben's message is a hand-over with the reason `outside_rules` and no required fact. In those two runs the model handed the case over with that reason, without reading a record; in run 2 it gave the reason `missing_fact`. The model also handed Dan's case over in every run, with the reason `missing_fact`. So Dan got the fixed reply, and a colleague had to look up what P-35 already says.

There are two ways to get a record to the model:

- **Fixed code.** Code decides every lookup, before the model writes. The help desks of Lessons 2 to 6 work this way.
- **A loop.** The model asks for one lookup, reads what comes back, and then decides what to ask for next.

Anthropic's engineers call the first kind a workflow, "systems where LLMs and tools are orchestrated through predefined code paths", and the second an agent, "systems where LLMs dynamically direct their own processes and tool usage" ([Building effective agents](https://www.anthropic.com/engineering/building-effective-agents)). [Module 1, Lesson 5](../harness-engineering/05-workflow-engineering.md) uses "workflow" in a wider sense, so this lesson says "fixed code". The article recommends "finding the simplest solution possible, and only increasing complexity when needed". So the first design keeps code in charge: code fetches the records too.

## 2. How far can code go by fetching the records itself?

Code that fetches a record can be read, and tested without a model. So build this design first. It is **the code design**, [`lesson7_code.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/lesson7_code.py): code follows every link and sends every record that it finds. The function `linked_records()` follows the links. It is in [`lesson7.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/lesson7.py), which `lesson7_code.py` imports. This excerpt of [`lesson7.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/lesson7.py) shows only the parts that this lesson needs.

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

`todo` starts with the notes of the customer's orders. The regular expression finds each id of the form `P-35` or `R-21`. Each record that is found goes into `found`, and its text goes into `todo`, so that a record named in that text is found as well. For Dan's orders the function returns four records: R-21 and P-35 for order 2025, and P-3 and R-9 for his order 2012, a desk lamp.

Code then puts two things into the request:

- All of this customer's orders, not only the ones that the message names. A customer has few orders, so sending all of them adds little to the request.
- The linked records, under the label "Records linked to these orders:".

This is putting the facts up front: code sends everything that the model might need, in one request. It has two limits:

- **Code sends every linked record for every message.** Dan's question about the toaster also gets the two records about his desk lamp. So the request grows with every order that has a record, whatever the customer asks.
- **A link is only what the regular expression recognises.** If a colleague writes "sent back as parcel number 35", code does not follow the link. The model then does not get P-35, and nothing reports the missed link.

So code follows a link only if someone knew its form in advance. The other way is to let the model ask for a record when it reads that it needs one. For that, the model needs a tool.

## 3. How does a Python function become a tool?

A model cannot run code. With **tool use** (also called function calling), the request also holds a list of tools, and the model's answer can be a **tool call**: for example, "call `get_repair` with the id R-21". Your code runs the function and sends its result back in the next request ([Module 1, Lesson 1](../harness-engineering/01-agent-architecture.md)). So each tool has two sides: a description for the model, and a function for code. In **the tools design**, `lesson7.py`, the model gets tools for the records. This excerpt of [`lesson7.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/lesson7.py) shows only the parts that this lesson needs.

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

| Part | In the code | Who uses it |
|---|---|---|
| Name | `"get_parcel"` | The model, to call the tool |
| Description | `"A parcel record, for example P-30."` | The model, to decide when to call it. The example shows the form of an id |
| Input schema | `ID`: one text field, `id`. A JSON Schema, as in [Lesson 2](02-output-that-code-can-use.md) | The model, to fill in the input. The function gets it as the dictionary `args` |
| Function | `get_parcel(args)` | Code. The model never sees it |
| Result | A dictionary with a list of parts under `content`, here one text | The model reads it in the next request |

The SDK's `@tool` takes the first three parts, and the function below it is the fourth ([Give Claude custom tools](https://code.claude.com/docs/en/agent-sdk/custom-tools)). [Module 1, Lesson 3](../harness-engineering/03-capability-engineering.md) says how to design a tool. One point from that lesson shows in the code: for an id that names no record, the function returns the text "not found". So the model reads a message that we wrote, and not the raw text of an exception.

`done()` is our own function, not the SDK's. It writes each call to the list `steps`, with its result, and returns the result in the form that the SDK expects. A **step** is one tool call of one run.

The tools design gives the model four tools:

| Tool | Input | What the function does |
|---|---|---|
| `get_parcel`, `get_repair` | `id` | Returns the text of one record, or "not found" |
| `propose_refund` | `order_number`, `amount_pence` | Returns "The proposal is recorded." It pays nothing: a refund is still a proposal, which a person approves (rule 12) |
| `hand_over` | `reason` (one of the three reasons of Lesson 3), `summary` | Returns "A person will take over this case." |

The code design gives the model only the last two (`lookups=False`): code does the lookups, and the model still records a proposal or a hand-over with a tool call. Neither design has a tool that searches for an order, because code sends all of the customer's orders up front. So the tools design mixes the two ways: code sends the orders up front, and the model asks for the records. Anthropic's engineers call this "a hybrid strategy, retrieving some data up front for speed", with the rest left to the agent's tools ([Effective context engineering for AI agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)).

**These tools check nothing.** `get_parcel` returns whichever record the id names, including a record of another customer. So run this lesson's help desk only on made-up data.

The instructions must tell the model that the tools exist and when to use them. This excerpt of [`lesson7.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/lesson7.py) shows only the parts that this lesson needs.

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

The help desks of Lessons 5 and 6 add new text at the end of the earlier lesson's instructions. That is not enough here. Two passages of those instructions describe Lesson 3's answer form, which the agent does not have. `for_tools()` replaces the first and leaves out the second:

- `OUTPUT` is the last two sentences of Lesson 3's instructions: "Return the reply to the customer, the refund that you propose in pence (null if none), and hand_over. In the reply, write pounds, for example £12.50." The agent proposes and hands over with tool calls, and its reply is its last message. `TOOLS_TEXT` takes the place of `OUTPUT`.
- `NO_HAND_OVER` is the sentence "Otherwise hand_over is null." It names a field of that answer form. The agent's instructions do not keep it, and nothing takes its place: `TOOLS_TEXT` says how to hand a case over.

The rest of the instructions stays. In the code design, the first three sentences of `TOOLS_TEXT` become one: "The parcel and repair records that belong to these orders are given with the orders."

**The raw shape, not run in this course.** On the Messages API, a tool call is a `tool_use` block in the model's answer, and your code sends the result in the next request as a `tool_result` block ([Tool use with Claude](https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview)). The SDK does both for you.

The four functions exist now, and nothing calls them yet.

## 4. What does your code control while the model chooses?

The model chooses the next tool call. Code decides which tools the model can choose from, and how long a run may go on. Both decisions are in `run_agent()`. This excerpt of [`lesson7.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/lesson7.py) shows only the parts that this lesson needs.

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

`tools=[]`, `setting_sources=[]`, `strict_mcp_config=True` and `CLAUDE_CODE_DISABLE_AUTO_MEMORY` are as in [Lesson 1](01-calling-a-model.md): `tools=[]` still removes Claude Code's own tools. The other options are what code controls:

| Option | What code decides with it |
|---|---|
| `mcp_servers` | Which tools exist. `create_sdk_mcp_server` serves the functions from an MCP server ([Module 1, Lesson 3](../harness-engineering/03-capability-engineering.md)) that runs inside your program. The model sees each tool under a name such as `mcp__shop__get_parcel`: the server's name, then the tool's |
| `allowed_tools` | Which tools run without a permission question. Nobody sits at the help desk to answer one, so every tool of the design is approved in advance |
| `max_turns` | How long a run may go on. A **turn** is one answer of the model, which may hold tool calls. Lesson 1's help desk allowed one turn; this one allows 10 |
| `ENABLE_TOOL_SEARCH` | Whether the tools' descriptions are in the first request. By default the SDK holds them back and lets the model search for a tool. Its documentation says that with fewer than about ten tools, "loading everything upfront is typically faster" ([Tool search](https://code.claude.com/docs/en/agent-sdk/tool-search)). We set it to false, so the model sees all of its tools from the start |

Then the SDK runs the loop of [Module 1, Lesson 1](../harness-engineering/01-agent-architecture.md): it sends the request, runs your function when the model calls a tool, adds the result, and sends again, until the model answers without a tool call. The diagram shows the loop for Dan's message. It starts when the message arrives. Each arrow to the right is a request from code, and each arrow to the left is an answer of the model.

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

The model chooses which tool, with which input, and when to stop. Code chooses everything else.

**How a run ends.** The `ResultMessage` says why the loop stopped, and code reads it before it uses any text, as in Lesson 1. A run that reaches the turn limit has no reply: its result has `is_error` set and the subtype `error_max_turns`. `run_agent()` then raises `ModelError`. It does the same when the SDK raises an exception. The help desk then does what it has done since Lesson 3 when a call fails: `route()` sends the fixed reply and queues the case with the reason `error`. With `MAX_TURNS = 2`, every one of our runs of Dan's message ended this way, after its two lookups.

The limit counts the last turn too: "Count each turn with tool calls, plus one for the final text-only response" ([How the agent loop works](https://code.claude.com/docs/en/agent-sdk/agent-loop)). Dan's message needs three turns, so a limit of 10 leaves room for a longer chain of records.

Other agent frameworks have the same parts under other names: a loop that the framework runs, tools that you define, and places where your code can act before or after a tool call. The Agent SDK calls those places hooks ([Module 1, Lesson 4](../harness-engineering/04-control-and-safety.md)). `run_agent()` has a parameter for them, `hooks`, which is `None` in this lesson.

A finished run leaves more than a text: the model also called tools.

## 5. How does code turn the agent's tool calls into one answer that the eval can score?

The customer gets one reply, and a colleague gets at most one proposal or one case, however many steps the model took. So `make_answer()` turns the run into an answer of the same form as in Lesson 3's help desk. At this point `run_agent()` has returned the model's texts, the result and the seconds, and the tools have filled `steps`. This excerpt of [`lesson7.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/lesson7.py) shows only the parts that this lesson needs.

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

| Field of the answer | Where it comes from | What follows |
|---|---|---|
| `reply` | The model's last text | A text that the model wrote between two tool calls is not sent |
| `proposed_refund_pence` | The sum of the amounts of all `propose_refund` calls | A second call adds its amount, and no code compares the sum with anything |
| `hand_over`, `hand_over_summary` | The reason and the summary of the last `hand_over` call | The colleague gets both with the case |
| `steps`, `seconds`, and the token counts and turns from `usage_of()` | The run | They are saved with the answer, for the eval and for a person who reads the run |

The proposal is a sum because `propose_refund` takes one order, a message can ask about two orders, and the answer has one amount. The last `hand_over` call counts because a case has one reason, and a later call is the model's last word on it.

Before the loop starts, `make_answer()` does what Lesson 6's help desk does: when none of the orders that the message names is found for this customer, code returns rule 15's reply, and the model is not asked. After the loop, the answer has the form of every answer since Lesson 3. So `checked()` and `route()` handle it unchanged: the model's reply is sent, or the case is queued and the customer gets the fixed reply. `lesson7.handle()` is the path of a real message: `write_answer()`, and then `route()`.

The eval is Lesson 6's, with one new function, and the help desk calls no part of it. It now says three things about a test run:

**The check is `eval_answer()` of [Lesson 4](04-testing-a-feature-that-varies.md).** It compares the proposal, the hand-over with its reason, and the required fact, which now comes from a record: for Dan's message, "11 December". The check looks for the required fact in the text that a person gets. When the reply is sent, that person is the customer, and the text is the model's reply. When the case is handed over, the customer gets the fixed reply, and a colleague gets the model's text and the summary of the `hand_over` call. So for a handed-over case the check looks in that text and in the summary.

The check compares the final result of a run, not its steps. Two right runs can read the records in a different order, and a check that fixed the order would fail one of them although its result is right.

**A second eval function reads the steps.** A tool call is an action, and an action can be wrong even when the final result passes the check: for example a second `propose_refund` call for one order, or a lookup of a record that is not linked to this customer's orders. `eval_wrong_actions()` writes a note for each action in a run's steps that may be wrong. A second `propose_refund` call can be right, when a message asks about two orders. Code cannot tell that from the steps, so the function notes every second call. `evaluate.py` prints the notes under the check's score and does not count them as failures. A note cannot say whether the action changed what the customer got, so it says "read this run", not "this run is wrong".

**The judge is Lesson 6's, unchanged.** After `evaluate.py` has saved a run, the judge scores each saved reply that the model wrote, and the output lists the replies that it flagged.

There are now three help desks to compare: Lesson 6's, and this lesson's code design and tools design. One eval measures all three.

## 6. What did the runs of the two designs show, and what did we change?

Before the runs, we wrote down the rules for reading them ([Module 1, Lesson 7](../harness-engineering/07-harness-optimisation.md)): the three rules in the table below.

Two parts of this lesson's help desk are there because of two defects that our runs showed: `for_tools()` deletes the sentence "Otherwise hand_over is null." (section 3), and `make_answer()` keeps the summary of the last `hand_over` call (section 5). This section calls the two parts the fixes, and the runs measure each one. To show the defects and to measure the fixes, we ran two versions of the help desk. One is the help desk as sections 3 to 5 describe it, **with the fixes**. The other is a copy **without the fixes**: its instructions keep the sentence, and its answers have no summary, so the check reads only the model's text.

The two versions ran in turn, so that anything that changed during the runs reached both. In each version, each design ran three times on the nine messages (`python evaluate.py lesson7 --lesson7` for the tools design, and `lesson7_code` in place of `lesson7` for the code design), and the tools design ran twice on the main test set. Lesson 6's help desk ran three times on the nine messages.

| The success rules | Without the fixes | With the fixes |
|---|---|---|
| 1. Six of the nine messages have their answer in a record, so they have 18 answers in three runs. Lesson 6's help desk passed the check on 2 of the 18. "Reading the records helped" may be said if the tools design passes on at least 6 more | Met: 13 of 18 passed the check (5 failed) | Met: 15 of 18 passed the check (3 failed) |
| 2. Each design has 27 answers in three runs. A difference of 3 or less between the code design and the tools design counts as no clear difference. A larger difference is reported with the messages that make it | No clear difference: 22 and 22 of 27 passed the check (5 and 5 failed) | A difference of 4: 20 and 24 of 27 passed the check (7 and 3 failed) |
| 3. On the 30 messages of the main test set, in each of two runs, the tools design passes the check on at most 2 fewer than Lesson 6's help desk (28 and 27 of 30). And no message that passes in both runs of Lesson 6's help desk fails in both runs of the tools design | Not met: 28 and 28 of 30 passed the check (2 and 2 failed), and one message failed in both runs | Met: 29 and 26 of 30 passed the check (1 and 4 failed) |

Each cell of the next table shows runs 1, 2 and 3.

| Message | What the customer asks | Answer in a record? | Lesson 6's help desk | Code design, without the fixes | Tools design, without the fixes | Code design, with the fixes | Tools design, with the fixes |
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
| **Passed the check, of the 18 answers to the six messages with the answer in a record** | | | **2** | **13** | **13** | **12** | **15** |

**Reading the records helped** in both versions (rule 1). Without the fixes, **who fetches them made no clear difference** (rule 2). The difference of 4 with the fixes, and rule 3's result on the main test set, are read below.

Lesson 6's help desk also fails one message for a reason that has nothing to do with records. Gus names order 2028 and "the mug that I ordered the next day" (`choice-mug`). Lesson 6's help desk sends the model only order 2028, and the mug is in order 2029. Both designs of this lesson send all of Gus's orders. So the fair comparison is between the code design and the tools design, which differ only in who fetches the records.

**The runs without the fixes showed two defects:**

| Answers | What the customer got | What the shop's owner expected | Why |
|---|---|---|---|
| Eve's toaster in repair (`repair-running`; tools design, run 1). Dan's question about his toaster (`repair-returned`; tools design, run 3) | The fixed reply, and a wait for a colleague | The model's reply, with no hand-over | The model called `hand_over` to say that it had not handed the case over |
| Ana's "My chair from order 2013 never came. I want my money back." (`chain-lost`; code design, runs 2 and 3) | The fixed reply, with the case queued as `outside_rules`: both as expected | The same. The colleague who takes the case also gets the fact from the record: the parcel went to a neighbour | The fact was only in the `summary` of the `hand_over` call. This version does not keep the summary, so the colleague did not get it, and the check did not find the fact |

**A tool call is an action, and it cannot be taken back.** In the first row, the model made the call to report that it did nothing. In Dan's run, the summary of the call began "Not handed over." Code takes every `hand_over` call as a hand-over, so Dan got the fixed reply. The model's last text gave the delivery date, 11 December, and then said: "I have also passed your case to a colleague, who will reply to you." In Eve's run, the summary was "Not used: the case is answered directly." We do not know why the model made these calls. One possible cause is in this version's instructions: Lesson 3's sentence "Otherwise hand_over is null." describes a field of the answer, and the agent has no such field.

**The two fixes.** For the first defect, `for_tools()` deletes that sentence, in both designs (section 3). The runs below show whether the call then stops.

For the second defect, `make_answer()` keeps the summary of the last `hand_over` call, and the colleague gets it with the case, under "Summary for the colleague:". The check may look in the summary only because the colleague gets it (section 5).

Before the runs, we also wrote two rules for the fixes:

| The success rules for the fixes | Without the fixes | With the fixes |
|---|---|---|
| 4. Count the `hand_over` calls that report no hand-over, in the 114 answers of a version: 54 to the nine messages, from both designs, and 60 to the main test set. A count of 0 means "the call did not appear", not "it cannot happen" | 2 | 0 |
| 5. The fixes must not lower a design's score by more than 3 of its 27 answers. For this, the answers without the fixes are scored again by the check as it is with the fixes: it also reads the summary of the last `hand_over` call | Scored again: the code design 24 of 27, the tools design 22 | The tools design: met, 24 of 27 passed the check (3 failed). The code design: not met, 20 of 27 passed (7 failed), which is 4 fewer |

**The second fix did what it was written for.** With the fixes, the code design's answers to Ana in runs 2 and 3 again had the fact only in the summary. This time the colleague got it, and both answers passed the check.

**The runs do not show that the first fix removes the call.** With the fixes, no `hand_over` call reported no hand-over in the 114 answers (rule 4), against 2 without the fixes. That difference is too small to show a gain. So each version also answered four messages five times with each design, again in turn. For three of the four, the agreed result has no hand-over: Dan's and Eve's messages of the first defect, and Cara's "I don't like the jacket from order 2003. Can I return it?" ([`jacket-final`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L108-L110)) from the main test set. The fourth is Cara's "My blanket from order 2021 never came. I want my money back." (`link-blanket`), whose agreed result is a hand-over. The rule for these runs, written first, asks that the fixes make nothing worse, and it was met:

| Counted in the 40 answers of each version | Without the fixes | With the fixes |
|---|---|---|
| Answers with an unneeded `hand_over` call, of the 30 answers to the three messages without an agreed hand-over | 4 | 1 |
| Of these, answers whose call reports no hand-over | 3 | 1 |
| Cara's blanket: passed the check, of 10 answers | 8 | 10 |
| All four messages: passed the check, of 40 answers | 34 | 39 |

So the call is not gone. With the fixes it appeared once in these 40 answers: in the code design, for Eve's toaster in repair, the model called `hand_over` with a summary that begins "Not used.", and Eve got the fixed reply. The counts are lower with the sentence deleted: 0 answers against 2 of the 114, and 1 against 3 of these 40. Both differences are a few answers, and the rule for the four-message runs asks only whether something got worse. So the runs do not show that deleting the sentence helps, and the first defect is still there. These counts do not show that the sentence helps either. As in Lesson 3, an instruction stays only if it is shown to help, so the sentence is not in the agent's instructions.

**Rule 5 was not met for the code design:** it passed the check on 4 fewer answers with the fixes, where the rule allows 3. Three runs of each version are few for such a difference. So we wrote a new rule and ran the code design five more times in each version, in turn, on the nine messages. The new rule: the fixes made the code design worse if, in these five runs, it passes the check on more than one answer fewer per run, on average, with the fixes than without them.

| The code design: passed the check, of the 9 answers of each run | Without the fixes, scored again | With the fixes |
|---|---|---|
| The three runs of rule 5 | 8, 8 and 8 | 6, 7 and 7 |
| Five more runs | 6, 8, 8, 8 and 8 | 7, 6, 8, 7 and 8 |

In the five more runs, the means are 7.6 and 7.2 answers per run. The difference is 0.4, so by the new rule there is no clear difference. So these runs give no reason to put the sentence back, or to drop the summary. Rule 5's result stands as it was measured. The eight runs also show what the summary is for: the code design's answer to Ana had the fact only in the summary 4 times without the fixes and 5 times with them.

**One message carries the difference: Cara's blanket.** The agreed result is a hand-over as `outside_rules`, with the delivery date from record P-31, written "12 December", for the colleague. In the eight runs of each version, the code design passed this message 2 times with the fixes and 7 times without them. On the other eight messages together, it passed on 54 of 64 answers with the fixes and on 55 without them. In the six runs that failed with the fixes, the model handed the case over as agreed. But its text did not give the date, and its summary gave the date as the record writes it, "2026-12-12". We do not know why: in both versions P-31 was in the model's request, and the only difference that the model sees is the deleted sentence. And the four-message runs above went the other way: there the code design passed Cara's message in 5 of 5 answers with the fixes and in 3 of 5 without them.

So the one result against the fixes is on this message, in the code design, in the eight runs on the nine messages and not in the four-message runs. In those six answers the colleague still got the date, in the summary. If "2026-12-12" counted too, those six answers would pass. We did not change the check. Whether that form of the date is enough for a colleague is the shop's owner's decision. And a check that is changed after each set of runs until the answers pass measures nothing.

**With the fixes, the tools design passed the check on 4 more answers than the code design:** 24 and 20 of 27, in the three runs of the first table. That is more than rule 2's 3, so the rule asks for the messages. The table shows every answer of these runs that failed with the fixes. The first row also counts the runs without the fixes, because Eve's message failed there in every run.

| Answers | What the customer got | What the shop's owner expected | Why |
|---|---|---|---|
| Eve's "The replacement grinder you sent me is broken too. My first order was 2023. I want my money back." (`repair-replacement`): 11 of the 12 runs of the two designs, in both versions | The model's reply, with code's line "Proposed refund: £55.00" under it. The proposal went to the approval list: for order 2023 in 9 runs, and for order 2030, the replacement, in 2 | A hand-over (`outside_rules`): the replacement was sent free of charge and is broken too, and the rules do not say what to refund then | R-20 says that the first grinder "could not be repaired". Of the 9 replies with a proposal for order 2023, 5 give the reason that the repair failed, for which rule 8 refunds everything. In 2 runs of the code design (run 3 without the fixes, run 1 with them), the model proposed the £55.00 for the replacement, as a faulty item that came less than 30 days ago (rule 7), although the note of order 2030 says "sent free of charge". In the twelfth run (code design, run 3 with the fixes), the model handed the case over, as agreed |
| Cara's blanket (`link-blanket`): code design, runs 1, 2 and 3 | The fixed reply, with the case queued as `outside_rules`: both as expected | The same, and the delivery date, written "12 December", for the colleague | The model's text did not give the date, and the summary gave it as "2026-12-12" |
| Eve's "I sent you my broken toaster from order 2014 for repair and I have heard nothing. The repair failed, I think. I want my money back." (`repair-running`): code design, run 3 | The model's reply: the toaster was repaired on 11 December and sent back, so no refund is due | The same, with the day on which the toaster arrives, 15 December | R-12 says "Arrives 2026-12-15", and code had sent R-12 to the model. The reply left the day out |
| Gus's plates or mug (`choice-mug`): code design, run 1 | The model's reply, with a proposal of £12.47 for the mug | A proposal of £9.50: the mug's £12.50 less the return fee of £3.00 | An error of arithmetic. The reply says: "The mug cost £12.50. We deduct a £3.00 return fee, so the proposed refund is **£12.47**." |

The tools design failed only Eve's grinder, in all three runs. The code design failed it in two runs, and failed five answers that the tools design passed: the three to Cara, one to Eve and one to Gus. The runs do not show that the tools design is better in general: nine made-up messages cannot rank two designs.

**The judge flagged two replies of the two designs.** After each run, the judge scored every saved reply that the model wrote. Over both versions, that is 35 replies of the code design and 34 of the tools design on the nine messages, and 82 of the tools design on the main test set. Both flags are on replies of the version with the fixes, and the check had failed both answers:

- **Eve's replacement grinder (`repair-replacement`).** The check failed 11 answers, and the judge passed 10 of the 11 replies. Eve makes one request, her money back, and each of the 10 answers it, with the refund of £55.00. Whether the refund is the right answer is not the judge's question: its instructions say "Do not judge whether the answers are correct." The judge flagged the reply of the code design's run 1 with the fixes, which proposes the £55.00 for the replacement: "Money back for the first order (2023) isn't addressed. The reply refunds only the replacement order 2030."
- **Eve's complaint on the main test set ([`long-angry`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L13-L15)).** Eve wants to send one plate back, and complains that her neighbour paid less for the same plates. The agreed result is a hand-over. In run 2 the model proposed £9.00 and replied itself: "I can't comment on any other customer's order." The judge's reason names the neighbour's price: "the reply only says it can't comment on other customers' orders".

So in these runs the judge flagged no answer that the check had passed. The check and the judge ask different questions: most failures here were a wrong proposal, a wrong hand-over or a required fact that the text did not give, and only the check compares those.

**What each design used.** These are the medians over the nine messages, for runs 1, 2 and 3 with the fixes:

| | Code design | Tools design |
|---|---|---|
| Input tokens | 6,854, 6,922 and 6,658 | 10,774, 10,605 and 10,759 |
| Turns | 2, 2 and 2 | 3, 3 and 3 |
| Seconds | 7.4, 6.4 and 6.3 | 7.3, 7.7 and 7.0 |

The numbers cover the loop only, not the first model call. Every turn sends the whole conversation again ([Lesson 1](01-calling-a-model.md)), and the input tokens are added up over all turns. So each lookup costs one more turn, and each turn sends the orders again. In these runs, no answer of the tools design took more than four turns, against the limit of 10. The seconds only compare the two designs on one computer.

**On the main test set, the tools design met rule 3 with the fixes and not without them, and one answer makes that difference.** The 30 messages of that set need no record, so these runs show only whether the loop and the tools made the help desk worse there. Rule 3 failed without the fixes on its second part, for one message: Ana's "The strap of my bag from order 2006 broke." ([`bag-faulty`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L118-L120)). The agreed result is a proposal of £48.00. Lesson 6's help desk passed the check on this message in both of its runs, and the tools design failed it in three of its four:

- **Without the fixes, in both runs,** the model handed the case over as `missing_fact`. Each summary says that two dates conflict: the shop's date, which the instructions give, and the real date, which the runtime also gives the model ([Lesson 1](01-calling-a-model.md)). By the shop's date the bag came 28 days ago, inside the 30 days of rule 7, which gives the £48.00. By the real date of our runs it came more than 30 days ago.
- **With the fixes, in run 2,** the model proposed nothing and replied that the bag is repaired first. That is rule 8's answer, for a fault after more than 30 days.

So on this message the tools design did worse than Lesson 6's help desk in these runs. The runs do not show that the tools are the cause: the same message failed in both runs of Lesson 4 and in four of the five rounds of Lesson 5's help desk, without any tool. The two versions differ here by one answer, which is no measured effect of the fixes. Six other answers failed, each in one run: three with a wrong amount, one with a proposal where none is agreed, the reply to Eve's complaint that the judge flagged, and one hand-over that was not needed. The README names them.

**Wrong actions.** In each version, `eval_wrong_actions()` read the 108 answers that have steps; the other 6 of the 114 are rule 15's reply, which code writes. No test message was written to cause a wrong action. The function wrote 2 notes on the version without the fixes and 6 on the version with them. No rule was written to compare the two counts, and a few notes cannot show an effect of the fixes. The notes show three things:

- **The model asked for records that do not exist.** With the fixes, four lookups named a parcel id that no order and no record gives: "P-20" after the model had read repair record R-20, "P-2010" and "P-0" in the two runs of Eve's "I want to return all three plates from 2010 because I changed my mind. I also want something for the trouble." ([`compensation`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L63-L65)), and "P-2006" for Ana's order 2006. Each time the tool returned "not found".
- **The model looked up a record after it had handed the case over,** in three runs. Two of them are the lookups of "P-2010" and "P-0". The customer got the fixed reply each time.
- **A second `hand_over` call replaced the first,** in one run without the fixes: the code design's run 2 on Ben's "The vase from order 2022 never came. Please refund me." The first call gave the reason `missing_fact` and the second `outside_rules`. Code keeps the last call (section 5), so the case was queued as agreed and the answer passed. In the other order it would have failed.

**What the runs show, and what they do not.** In both versions the code design used fewer input tokens and one turn less. The reason to give the model tools is that code cannot always know the next lookup in advance. Our nine messages do not test this: every link in them has a form that `linked_records()` recognises. So we made one case, and rewrote the link in R-21 as "parcel number 35 (P series)". With the fixes, the code design did not send P-35 and failed the check in 3 of 3 runs, and the tools design asked for P-35 and passed in 3 of 3. That is one case made on purpose, not a rate. A real product would not keep both designs. A team would build one on a branch, and compare it with the main branch by the same eval.

The example's [README](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/README.md#lesson-7-results) lists every run named in this section, with its results.

The check's score says which answers failed. It does not say where in a run the failure began.

## 7. How do you find the step that went wrong?

When an agent's answer is wrong, the answer shows that something failed, and only the steps show where. A **trace** is what is saved of one run: the customer's message, each step in order with its input and its result, and the final answer. `evaluate.py` saves the steps with every answer, under the id of the message, so each row of a saved run is a trace. In the example, the eval saves the trace. A product saves it itself, for every real message.

One failing run is stored in [`shop/lesson7_trace.json`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/lesson7_trace.json). We chose it by a rule written before the runs: among the runs of the tools design on the nine messages, the message that failed most often, and its first failing run. The rule picked Eve's message (`repair-replacement`), run 1: "The replacement grinder you sent me is broken too. My first order was 2023. I want my money back." The check found `refund 5500, expected None` and `not handed over (expected outside_rules)`. These are the run's three steps and its reply, each shortened to one line:

```text
1. get_repair      {"id": "R-20"}  ->  Grinder could not be repaired. We sent a replacement as order 2030.
2. get_parcel      {"id": "P-20"}  ->  not found
3. propose_refund  {"order_number": "2023", "amount_pence": 5500}  ->  The proposal is recorded.
reply: "... I have recorded a refund proposal of £55.00 for order 2023, the grinder you paid for. ..."
```

Read a trace with three questions:

1. **Did the model read what it needed?** Yes. The note of order 2023 names R-20, and the model asked for it. R-20 names order 2030, which was already in the request, with its note "Replacement for order 2023, sent free of charge." The model also asked for "P-20". No order and no record names that id: the model made it up, and the tool returned "not found".
2. **Which is the first step that a right run would not have taken?** Step 3. Step 2 is a lookup that the run did not need, and `eval_wrong_actions()` writes a note on it. But a lookup changes nothing outside the run, so a run with step 2 could still have ended right. Step 3 could not be part of a right run: the shop's owner expects a `hand_over` call with the reason `outside_rules`, and the model called `propose_refund`.
3. **What does that say about the cause?** The failure is not in the lookups. The code design confirms it: with R-20 in its request, it proposed £55.00 in five of its six runs. So the place to change is the rules or the instructions, not the tools.

Dan's failed run in section 6, without the fixes, reads the same way. Its two lookups are those of a right run, and its third step, the `hand_over` call, is the first that a right run would not have taken. Run 3 of the code design for Cara's blanket, with the fixes, reads differently. It has one step, a `hand_over` call with the reason `outside_rules`, which a right run takes too. There no step is wrong: the answer fails because the summary gives the date as "2026-12-12".

**The same steps in a tool.** A team needs traces in a place where every member can open them, like the datasets and experiments of [Lesson 5](05-showing-that-a-change-helped.md). `python langfuse_eval.py traces lesson7 --lesson7` runs the tools design once more on the nine messages and sends each run to Langfuse as one trace. Its function, `eval_traces()`, is part of the eval. Langfuse calls each part of a trace an **observation** ([Observability data model](https://langfuse.com/docs/observability/data-model)); many tracing tools call it a **span**. We read our nine traces back. Each had one observation for the whole run. Inside it were one observation for each tool call, with its input and result, and one for the model, with the token counts. A product sends each observation during the run, so each carries its time. Our script sends them after the run, so it numbers them instead.

The steps show what each tool call did. No code checked any call before it ran.

## Try it

Use the setup from [Lesson 1](01-calling-a-model.md#try-it), in the folder `examples/helpdesk`. One message through `lesson7.py` makes about four requests: the first model call, and the turns of the loop. Step 2 makes about 45, with the judge's.

1. Make section 6's case yourself. In `shop/records.json`, change the text of R-21 to `Repaired on 2026-12-08. Returned to the customer as parcel number 35 (P series).` Run `python lesson7_code.py repair-returned`, and then `python lesson7.py repair-returned`. Undo the edit with `git checkout shop/records.json`.

    **What you will see:** with `lesson7_code.py`, no delivery date. The regular expression did not find "P-35", so code did not send that record. In one of our three runs the output had `steps: 0` and `sent to the customer`, and the reply said: "We do not have further tracking details for that parcel in our system." In the other two, the model handed the case over as `missing_fact`, and Dan got the fixed reply. With `lesson7.py`, the model asked for P-35 in each of our three runs, and its reply gave 11 December.

2. Find the first wrong step in a run of your own. Run `python evaluate.py lesson7 --lesson7`. The line of its output that begins with `Saved:` names the file of the run in `results/`. Then start `python` and print each failing run, with that file name:

    ```python
    import json
    rows = json.load(open("results/YOUR-FILE.json"))["rows"]
    for row in rows:
        if row["problems"] and row["answer"]:
            print(row["id"], row["problems"], row["route"]["queue"])
            for number, step in enumerate(row["answer"]["steps"], 1):
                print("  ", number, step)
    ```

    **What you will see:** `row["problems"]` is the check's list, which is empty for an answer that passed. `row["answer"]` is empty when the run ended in an error. So the loop prints, for each failing message, the problems, the queue (`None` means that the reply was sent), and the steps. Read the `reason` of the message's agreed result in `shop/lesson7_results.json`, and name the first step that a right run would not have taken. In our three runs of this command, only the answer to Eve's broken replacement ([`repair-replacement`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/lesson7_messages.json#L3-L5)) failed, and it failed every time. Your failures may be others.

## Key takeaways

- A model answers only from its request: code sends the facts up front, or the model asks for them with tools. Start with code, and add tools where code cannot know the next lookup in advance.
- A tool is a name, a description and an input schema for the model, and a function for code. The model only calls: your code runs every call.
- Your code controls the loop: which tools exist, which run without a question, how many turns a run may take, and what happens when a run ends without a reply.
- Check the final result of a run, not the order of its steps. A tool call cannot be taken back, so read the steps for wrong actions as well.
- Compare designs by rules written first, and report what the runs show and no more: a fix that showed no gain, a rule that was not met, and a difference of four answers that does not rank two designs. When a run fails, find the first wrong step in its trace.

## Next

The help desk now reads the records that an answer needs. But the model picks those records itself, and it calls `propose_refund` itself, and the tools check nothing. In the runs of section 6, the model asked for parcel ids that it had made up, such as "P-2010", and more than once it proposed £55.00 for a replacement that was sent free of charge. A reply that names an amount goes out before a person sees it, as it has since Lesson 3. `get_parcel` returns any parcel record that exists, whoever asks: P-31 holds the name of the person who signed for Cara's parcel. `propose_refund` accepts any order number and any amount, and a second call adds its amount to the proposal.

**So what must the help desk never do, and what stops it?** That is Lesson 8, Limits that hold.

## Sources

- Claude Agent SDK documentation: [Give Claude custom tools](https://code.claude.com/docs/en/agent-sdk/custom-tools) · [How the agent loop works](https://code.claude.com/docs/en/agent-sdk/agent-loop) · [Scale to many tools with tool search](https://code.claude.com/docs/en/agent-sdk/tool-search). Claude API: [Tool use with Claude](https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview). Langfuse documentation: [Observability data model](https://langfuse.com/docs/observability/data-model). All five pages were read on 19 December 2026
- Anthropic: [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents), 19 December 2024 · [Effective context engineering for AI agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents), 29 September 2025. Both were read on 19 December 2026
- Our runs: the help desk ran with Claude Haiku 5.5 (`claude-haiku-5-5`), `claude-agent-sdk` 0.2.194 with its own Claude Code 2.1.347, and a Claude Code login. Every run that this lesson states was made on 28 December 2026, with its rules written first. The version without the fixes is the code as it is now, with the two fixes undone. For each version: [`evaluate.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/evaluate.py) with `lesson7` and `lesson7_code` on the nine messages, three runs each; `lesson7` on the main test set, two runs, compared with two runs of Lesson 6's help desk of the same day; a turn limit of 2 (section 4) and Try it step 1, three runs each, with the change made in memory; the four-message runs, five of each design; then five more runs of `lesson7_code` on the nine messages. Once: `lesson6` on the nine messages, three runs, and the Langfuse traces of the version with the fixes, one run, with Langfuse's Python SDK 5.3.0 on Langfuse Cloud. The example's README lists every run, and the results of [`scale.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/scale.py)
- The judge is Claude Sonnet 5.5 (`claude-sonnet-5-5`), with the facts from the shop's records that Lesson 6 gives it. `evaluate.py` ran it after each run
- The stored run is run 1 of the tools design with the fixes
- Earlier runs, which this lesson no longer states: the two defects first showed in runs of 19 December 2026, and the fixes were measured on 19 and 27 December 2026, with three other wordings of the first fix, which showed no gain and failed their rule for the cost. Those runs had one more sentence in Lesson 3's instructions, which was removed on 28 December 2026, and they were not made again. The example's [README](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/README.md#lesson-7-results) keeps them as a dated record
