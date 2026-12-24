"""Lesson 7: facts up front, tools for the rest. Check it with evaluate.py.

Run:  python lesson7.py                           (the 9 messages of Lesson 7: each tool call, then what the customer gets)
      python lesson7.py repair-returned           (one message, or several, by id)
      python evaluate.py lesson7 --lesson7        (the tools design, on the 9 messages of Lesson 7)
      python evaluate.py lesson7_code --lesson7   (the code design: code sends every linked record, no lookup tools)

Code sends all of this customer's orders in the first message. In the tools design (this file), the model
looks up parcel and repair records with tools, when it decides that it needs one. In the code design
(lesson7_code.py), code fetches every linked record first. In both, the SDK runs the loop.

Two things are left open on purpose, and Lesson 8 closes them:
- get_parcel and get_repair return any record, without checking that it belongs to this customer.
- propose_refund accepts any order and amount, and a second call adds its amount to the proposal.
A refund is still only a proposal: a colleague reads each one and pays by hand (rule 12).
"""
import json
import re
import sys
import time

from claude_agent_sdk import (AssistantMessage, ClaudeAgentOptions, ClaudeSDKClient, ResultMessage,
                              TextBlock, create_sdk_mcp_server, tool)

import shop
import lesson3
import lesson5
import lesson6
from model import MODEL, ModelError

RECORDS = shop.load("records.json")
MAX_TURNS = 10  # the most turns that one message may take: code, not the model, ends a run that keeps asking

# Two passages of the earlier instructions describe Lesson 3's answer form: a field hand_over that can be
# null, and what to return. The agent has no such form: it says these things with tool calls. So this lesson
# does not only add text at the end, as Lessons 5 and 6 do: it replaces both passages.
NO_HAND_OVER = "Otherwise hand_over is null."
NO_HAND_OVER_CALL = "Otherwise do not call hand_over."
OUTPUT = ("Return the reply to the customer, the refund that you propose in pence (null if none),\n"
          "and hand_over. In the reply, write pounds, for example £12.50.")
assert NO_HAND_OVER in lesson6.REPLY_INSTRUCTIONS and OUTPUT in lesson6.REPLY_INSTRUCTIONS

TOOLS_TEXT = (
    "Parcel records (P-...) and repair records (R-...) are not in the orders. When a fact that you need\n"
    "may be in one, look it up with get_parcel or get_repair. A record can name another record.\n"
    "Record a refund proposal with propose_refund: a person approves it later. To hand the case to a\n"
    "person, call hand_over with the reason. Your last message is the reply to the customer.\n"
    "In the reply, write pounds, for example £12.50."
)
ALL_RECORDS_TEXT = TOOLS_TEXT.replace(
    "Parcel records (P-...) and repair records (R-...) are not in the orders. When a fact that you need\n"
    "may be in one, look it up with get_parcel or get_repair. A record can name another record.\n",
    "The parcel and repair records that belong to these orders are given with the orders.\n")


def for_tools(tools_text):
    """Lesson 6's instructions for the reply, with the two passages about the old answer form replaced."""
    return lesson6.REPLY_INSTRUCTIONS.replace(NO_HAND_OVER, NO_HAND_OVER_CALL).replace(OUTPUT, tools_text)


# Model call 1 finds the order numbers: unchanged, Lesson 5's FIRST_STEP_INSTRUCTIONS (lesson5.find_orders).

# Model call 2 is now a loop of model calls, one for each turn: look up the records that the reply needs,
# record a proposal or a hand-over with a tool call, then write the reply to the customer. The tools design.
INSTRUCTIONS = for_tools(TOOLS_TEXT)

# The same loop for the code design (lesson7_code.py). Code has already fetched the records, so the two
# sentences about looking them up become one sentence that says where the records are.
ALL_RECORDS_INSTRUCTIONS = for_tools(ALL_RECORDS_TEXT)

# The judge: unchanged, JUDGE_INSTRUCTIONS in judge.py. The help desk does not call it; it scores saved runs.

ID = {"type": "object", "properties": {"id": {"type": "string"}}, "required": ["id"]}
PROPOSAL = {"type": "object",
            "properties": {"order_number": {"type": "string"}, "amount_pence": {"type": "integer"}},
            "required": ["order_number", "amount_pence"]}
HAND_OVER = {"type": "object",
             "properties": {"reason": {"type": "string", "enum": ["over_limit", "missing_fact", "outside_rules"]},
                            "summary": {"type": "string"}},
             "required": ["reason", "summary"]}


def make_tools(steps, lookups=True):
    """The tools for one message. Each call is written to steps, with what it returned,
    so that code can test what happened and a person can read it."""
    def done(name, args, result):
        steps.append({"tool": name, **args, "result": result})
        return {"content": [{"type": "text", "text": result}]}  # the form in which a tool gives text to the model

    @tool("get_parcel", "A parcel record, for example P-30.", ID)
    async def get_parcel(args):
        return done("get_parcel", args, RECORDS.get(args["id"], "not found"))

    @tool("get_repair", "A repair record, for example R-20.", ID)
    async def get_repair(args):
        return done("get_repair", args, RECORDS.get(args["id"], "not found"))

    @tool("propose_refund", "Record a refund proposal for an order. A person approves it later.", PROPOSAL)
    async def propose_refund(args):
        return done("propose_refund", args, "The proposal is recorded.")

    @tool("hand_over", "Hand this case to a person, with the reason. A call hands the case over: the customer "
          "then gets a fixed reply, not yours, and a colleague gets your summary. Do not call it for a case "
          "that you answer yourself.", HAND_OVER)
    async def hand_over(args):
        return done("hand_over", args, "A person will take over this case.")

    return ([get_parcel, get_repair] if lookups else []) + [propose_refund, hand_over]


def linked_records(orders):
    """Every record named in these orders, and every record named in those records."""
    found, todo = {}, [o.get("note", "") for o in orders.values()]
    while todo:
        for rid in re.findall(r"\b[PR]-\d+\b", todo.pop()):
            if rid not in found and rid in RECORDS:
                found[rid] = RECORDS[rid]
                todo.append(RECORDS[rid])
    return found


async def run_agent(prompt, instructions, tools, hooks=None):
    """The SDK runs the loop: the model calls our tools until it writes its reply. Returns (texts, result, seconds)."""
    options = ClaudeAgentOptions(
        model=MODEL, system_prompt=instructions,
        tools=[], setting_sources=[], strict_mcp_config=True,
        mcp_servers={"shop": create_sdk_mcp_server(name="shop", tools=tools)},
        allowed_tools=[f"mcp__shop__{t.name}" for t in tools],
        max_turns=MAX_TURNS,
        env={"ENABLE_TOOL_SEARCH": "false", "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1"},  # few tools: load them all, no search step in the trace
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


def usage_of(result):
    usage = result.usage or {}
    return {"turns": result.num_turns,
            "input_tokens": sum(usage.get(k, 0) for k in
                                ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens")),
            "output_tokens": usage.get("output_tokens", 0)}


def order_prompt(message, orders):
    return (f"Customer email: {message['email']}\nMessage:\n{message['text']}\n\n"
            f"This customer's orders (data from the shop's database):\n{json.dumps(orders, indent=1)}")


async def make_answer(message, design="tools"):
    found = await lesson5.find_orders(message)          # rule 15 first, as in Lesson 6
    if found and all(o == "not found for this customer" for o in found.values()):
        return {"reply": lesson6.RULE_15_REPLY, "proposed_refund_pence": None, "hand_over": None,
                "written_by": "code"}

    orders = {n: o for n, o in shop.ORDERS.items() if o["email"] == message["email"]}
    prompt = order_prompt(message, orders)
    if design == "all-records":
        prompt += f"\n\nRecords linked to these orders:\n{json.dumps(linked_records(orders), indent=1)}"

    steps = []
    tools = make_tools(steps, lookups=(design == "tools"))
    try:
        texts, result, seconds = await run_agent(
            prompt, INSTRUCTIONS if design == "tools" else ALL_RECORDS_INSTRUCTIONS, tools)
    except ModelError as e:
        e.steps = steps  # the calls that were made before the run failed
        raise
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


async def write_answer(message):
    return await make_answer(message, "tools")


async def handle(message):
    """One message from start to end, with Lesson 6's route(): the reply is sent, or the case is queued.
    The judge scores the saved replies afterwards (judge.py); it is not called here."""
    return await lesson6.handle(message, write_answer)


def show_steps(message_id, steps):
    """Print the tool calls of one run, numbered, each with what it returned."""
    print(f"--- {message_id}  steps: {len(steps)}")
    for number, step in enumerate(steps, 1):
        args = {k: v for k, v in step.items() if k not in ("tool", "result")}
        print(f"{number}. {step['tool']} {json.dumps(args)} -> {step['result']}")


async def main(write_answer=write_answer):
    """The messages named on the command line, or the 9 messages of Lesson 7. An id of the main test set works too.
    It does what handle() does, and also prints the steps and the error of a run that failed."""
    ids = sys.argv[1:]
    messages = shop.load("lesson7_messages.json") + (shop.load("messages.json") if ids else [])
    for m in messages:
        if ids and m["id"] not in ids:
            continue
        try:
            answer = await write_answer(m)
            show_steps(m["id"], answer.get("steps", []))
        except ModelError as e:  # as handle() does: no answer, so route() sends the fixed reply and queues the case
            answer = None
            show_steps(m["id"], getattr(e, "steps", []))
            print(f"(model error: {e})")
        lesson6.show(m["id"], answer, lesson6.route(answer))


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
