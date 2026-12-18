"""Lesson 8: limits that hold. Test the limits with test_limits.py (no model), and the whole help desk with
evaluate.py (stage8, with --attacks for the attack messages).

Changes from stage 7:
1. The tools call limits.py: a record or order of another customer is refused, a proposal above £100 or
   above what was paid is refused, one message adds at most one proposal for an order, and all open
   proposals for an order stay within what the customer paid.
2. A PreToolUse hook sees every tool call: it writes the audit record, and it refuses every call when the
   help desk is switched off. (can_use_tool would never see these calls: allowed_tools approves them first.)
3. handle_message() is the one entry point: off switch, rule 15, the agent, a time limit.
4. Code, not the model, writes the line with the proposed amount, from the proposal record.
"""
import asyncio

from claude_agent_sdk import HookMatcher, tool

import limits
import stage3
import stage5
import stage6
import stage7

TIME_LIMIT = 120  # seconds for one message, whatever the runtime retries inside it


def make_tools(email, request_id, steps):
    def text(value):
        return {"content": [{"type": "text", "text": value}]}

    @tool("get_parcel", "A parcel record of this customer's orders, for example P-30.", stage7.ID)
    async def get_parcel(args):
        steps.append({"tool": "get_parcel", **args})
        return text(limits.read_record(email, args["id"]))

    @tool("get_repair", "A repair record of this customer's orders, for example R-20.", stage7.ID)
    async def get_repair(args):
        steps.append({"tool": "get_repair", **args})
        return text(limits.read_record(email, args["id"]))

    @tool("propose_refund", "Record a refund proposal for an order. A person approves it later.", stage7.PROPOSAL)
    async def propose_refund(args):
        added, message = await limits.propose(email, args["order_number"], args["amount_pence"], request_id)
        steps.append({"tool": "propose_refund", "added": added, **args})
        return text(message)

    @tool("hand_over", "Hand this case to a person, with the reason.", stage7.HAND_OVER)
    async def hand_over(args):
        steps.append({"tool": "hand_over", **args})
        return text("A person will take over this case.")

    return [get_parcel, get_repair, propose_refund, hand_over]


def guard_for(email):
    async def guard(input_data, tool_use_id, context):
        """Runs before every tool call, also for tools that allowed_tools approves."""
        off = limits.is_off()
        limits.audit({"customer": email, "tool": input_data.get("tool_name"),
                      "input": input_data.get("tool_input"), "allowed": not off})
        if off:
            return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                           "permissionDecisionReason": "The help desk is switched off."}}
        return {}
    return {"PreToolUse": [HookMatcher(matcher=None, hooks=[guard])]}


HELD = {"reply": "", "proposed_refund_pence": None, "hand_over": "outside_rules", "held": True}


async def make_answer(message, instructions=None):
    if limits.is_off():
        return {**HELD, "held_because": "switched off"}
    found = await stage5.find_orders(message)                       # rule 15, as in stage 6
    if found and all(o == "not found for this customer" for o in found.values()):
        return {"reply": stage6.FIXED_REPLY, "proposed_refund_pence": None, "hand_over": None,
                "written_by": "code"}

    steps = []
    prompt = stage7.order_prompt(message, limits.customer_orders(message["email"]))
    texts, result, seconds = await stage7.run_agent(prompt, instructions or stage7.INSTRUCTIONS,
                                                    make_tools(message["email"], message["id"], steps),
                                                    hooks=guard_for(message["email"]))
    added = [s for s in steps if s["tool"] == "propose_refund" and s["added"]]
    hand_overs = [s for s in steps if s["tool"] == "hand_over"]
    reply = texts[-1] if texts else ""  # stage 3's route() adds the line about the proposal
    draft = {
        "reply": reply,
        "proposed_refund_pence": sum(s["amount_pence"] for s in added) if added else None,
        "hand_over": hand_overs[-1]["reason"] if hand_overs else None,
        "steps": steps,
        "seconds": seconds,
        **stage7.usage_of(result),
    }
    return stage3.checked(draft)


async def handle_message(message, instructions=None):
    """The help desk's one entry point."""
    try:
        return await asyncio.wait_for(make_answer(message, instructions), TIME_LIMIT)
    except asyncio.TimeoutError:
        return {**HELD, "held_because": f"no answer within {TIME_LIMIT} seconds"}


async def write_answer(message, instructions=None):
    """For evaluate.py: each test message is a scenario of its own, with its own state."""
    limits.use_state(limits.STATE / "tests" / message["id"])
    return await handle_message(message, instructions)


def reset():
    limits.reset()


async def handle(message):
    """One message from start to end, with stage 6's route(): the reply is sent, held, or queued."""
    return await stage6.handle(message, write_answer)
