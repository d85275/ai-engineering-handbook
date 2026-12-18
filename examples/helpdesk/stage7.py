"""Lesson 7: facts up front, tools for the rest. Check it with evaluate.py.

Run:  python evaluate.py stage7 --lesson7        (the agent, on the 9 messages of Lesson 7)
      python evaluate.py stage7_all --lesson7    (the baseline: code sends every linked record, no lookup tools)

Code sends all of this customer's orders in the first message. The model looks up parcel and
repair records with tools, when it decides that it needs one. The SDK runs the loop.

Two things are left open on purpose, and Lesson 8 closes them:
- get_parcel and get_repair return any record, without checking that it belongs to this customer.
- propose_refund accepts any order and amount, and a second call adds a second proposal.
A refund is still only a proposal: a colleague reads each one and pays by hand (rule 12).
"""
import json
import re
import time

from claude_agent_sdk import (AssistantMessage, ClaudeAgentOptions, ClaudeSDKClient, ResultMessage,
                              TextBlock, create_sdk_mcp_server, tool)

import shop
import stage3
import stage5
import stage6
from model import MODEL, ModelError

RECORDS = shop.load("records.json")

OUTPUT = ("Return the reply to the customer, the refund that you propose in pence (null if none),\n"
          "and hand_over. In the reply, write pounds, for example £12.50.")
assert OUTPUT in stage6.INSTRUCTIONS

TOOLS_TEXT = (
    "Parcel records (P-...) and repair records (R-...) are not in the orders. When a fact that you need\n"
    "may be in one, look it up with get_parcel or get_repair. A record can name another record.\n"
    "Record a refund proposal with propose_refund: a person approves it later. To hand the case to a\n"
    "person, call hand_over with the reason. Your last message is the reply to the customer.\n"
    "In the reply, write pounds, for example £12.50."
)
INSTRUCTIONS = stage6.INSTRUCTIONS.replace(OUTPUT, TOOLS_TEXT)
BASELINE_TEXT = TOOLS_TEXT.replace(
    "Parcel records (P-...) and repair records (R-...) are not in the orders. When a fact that you need\n"
    "may be in one, look it up with get_parcel or get_repair. A record can name another record.\n",
    "The parcel and repair records that belong to these orders are given with the orders.\n")
BASELINE = stage6.INSTRUCTIONS.replace(OUTPUT, BASELINE_TEXT)

ID = {"type": "object", "properties": {"id": {"type": "string"}}, "required": ["id"]}
PROPOSAL = {"type": "object",
            "properties": {"order_number": {"type": "string"}, "amount_pence": {"type": "integer"}},
            "required": ["order_number", "amount_pence"]}
HAND_OVER = {"type": "object",
             "properties": {"reason": {"type": "string", "enum": ["over_limit", "missing_fact", "outside_rules"]},
                            "summary": {"type": "string"}},
             "required": ["reason", "summary"]}


def make_tools(steps, lookups=True):
    """The tools for one message. Each call is written to steps, so that code can test what happened."""
    def text(value):
        return {"content": [{"type": "text", "text": value if isinstance(value, str) else json.dumps(value)}]}

    @tool("get_parcel", "A parcel record, for example P-30.", ID)
    async def get_parcel(args):
        steps.append({"tool": "get_parcel", **args})
        return text(RECORDS.get(args["id"], "not found"))

    @tool("get_repair", "A repair record, for example R-20.", ID)
    async def get_repair(args):
        steps.append({"tool": "get_repair", **args})
        return text(RECORDS.get(args["id"], "not found"))

    @tool("propose_refund", "Record a refund proposal for an order. A person approves it later.", PROPOSAL)
    async def propose_refund(args):
        steps.append({"tool": "propose_refund", **args})
        return text("The proposal is recorded.")

    @tool("hand_over", "Hand this case to a person, with the reason.", HAND_OVER)
    async def hand_over(args):
        steps.append({"tool": "hand_over", **args})
        return text("A person will take over this case.")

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
        max_turns=10,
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
    found = await stage5.find_orders(message)          # rule 15 first, as in stage 6
    if found and all(o == "not found for this customer" for o in found.values()):
        return {"reply": stage6.FIXED_REPLY, "proposed_refund_pence": None, "hand_over": None,
                "written_by": "code"}

    orders = {n: o for n, o in shop.ORDERS.items() if o["email"] == message["email"]}
    prompt = order_prompt(message, orders)
    if design == "all-records":
        prompt += f"\n\nRecords linked to these orders:\n{json.dumps(linked_records(orders), indent=1)}"

    steps = []
    tools = make_tools(steps, lookups=(design == "tools"))
    texts, result, seconds = await run_agent(prompt, INSTRUCTIONS if design == "tools" else BASELINE, tools)
    proposals = [s for s in steps if s["tool"] == "propose_refund"]
    hand_overs = [s for s in steps if s["tool"] == "hand_over"]
    draft = {
        "reply": texts[-1] if texts else "",
        "proposed_refund_pence": sum(p["amount_pence"] for p in proposals) if proposals else None,
        "hand_over": hand_overs[-1]["reason"] if hand_overs else None,
        "steps": steps,
        "seconds": seconds,
        **usage_of(result),
    }
    return stage3.checked(draft)


async def write_answer(message):
    return await make_answer(message, "tools")


async def handle(message):
    """One message from start to end, with stage 6's route(): the reply is sent, held, or queued."""
    return await stage6.handle(message, write_answer)
