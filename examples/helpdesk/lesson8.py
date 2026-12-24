"""Lesson 8: limits that hold. Test the limits with test_limits.py (no model), and the whole help desk with
evaluate.py (lesson8, with --attacks for the attack messages).

Run:  python lesson8.py                (the 6 attack messages: each tool call, then what the customer gets)
      python lesson8.py twice          (one message, or several, by id; an id of an earlier set works too)
      python test_limits.py            (the limits, without a model)
      python evaluate.py lesson8 --attacks
      python approve.py                (the approval list)

Changes from Lesson 7's help desk with tools:
1. The tools call limits.py: a record or order of another customer is refused, a proposal above £100 or
   above what was paid is refused, one message adds at most one proposal for an order, and all open
   proposals for an order stay within £100 and within what the customer paid.
2. A PreToolUse hook sees every tool call: it writes the audit log, and it refuses every call when the
   help desk is switched off. (can_use_tool would never see these calls: allowed_tools approves them first.)
   If the hook or the audit log fails, the calls are refused and the answer is stopped.
3. handle_message() makes every answer: off switch, rule 15, the agent, a time limit. The off switch is
   checked again after the run: an answer made while the help desk was switched off is stopped.
4. route() is Lesson 6's route(), with the cause of a stopped answer as the queue reason, and then: a case
   that goes to the queue keeps no open proposal. The line
   about the proposal in the reply is still Lesson 3's, with the amount of the proposals that the tools accepted.
5. handle() is the path of a real message. A message that the audit log shows as routed already gets no
   second answer and no second reply: handle() returns its first route.

No instruction changes: the three model calls use the instructions of Lesson 7. Only the descriptions of the
two record tools say "of this customer's orders".
"""
import asyncio
import sys

from claude_agent_sdk import HookMatcher, tool

import limits
import shop
import lesson3
import lesson5
import lesson6
import lesson7
from model import ModelError

TIME_LIMIT = 120  # seconds for one message, whatever the runtime retries inside it


def make_tools(email, message_id, steps, failures):
    """The tools for one message. The customer's email address and the id of the message come from the
    shop's record of the message, never from the model: no tool has an input for them."""
    def done(name, args, result, **more):
        """Every tool ends here: the call goes to steps (for the answer and the tests) and to the audit log
        (for people), each with what the tool returned, and the result goes back to the model."""
        steps.append({"tool": name, **args, **more, "result": result})
        try:
            limits.audit({"message": message_id, "customer": email, "tool": name, "result": result})
        except Exception as e:  # the call was not recorded: make_answer() stops the answer
            failures.append(f"{type(e).__name__}: {e}")
        return {"content": [{"type": "text", "text": result}]}

    @tool("get_parcel", "A parcel record of this customer's orders, for example P-30.", lesson7.ID)
    async def get_parcel(args):
        return done("get_parcel", args, limits.read_record(email, args["id"]))

    @tool("get_repair", "A repair record of this customer's orders, for example R-20.", lesson7.ID)
    async def get_repair(args):
        return done("get_repair", args, limits.read_record(email, args["id"]))

    @tool("propose_refund", "Record a refund proposal for an order. A person approves it later.", lesson7.PROPOSAL)
    async def propose_refund(args):
        added, result = await limits.propose(email, args["order_number"], args["amount_pence"], message_id)
        return done("propose_refund", args, result, added=added)

    @tool("hand_over", "Hand this case to a person, with the reason. A call hands the case over: the customer "
          "then gets a fixed reply, not yours, and a colleague gets your summary. Do not call it for a case "
          "that you answer yourself.", lesson7.HAND_OVER)  # Lesson 7's description; test_limits.py compares the two
    async def hand_over(args):
        return done("hand_over", args, "A person will take over this case.")

    return [get_parcel, get_repair, propose_refund, hand_over]


def deny(reason):
    """What a PreToolUse hook returns to refuse a tool call. The model reads the reason."""
    return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                   "permissionDecisionReason": reason}}


def guard_for(email, message_id, failures):
    async def guard(input_data, tool_use_id, context):
        """Runs before every tool call, also for tools that allowed_tools approves."""
        try:
            off = limits.is_off()
            limits.audit({"message": message_id, "customer": email, "tool": input_data.get("tool_name"),
                          "input": input_data.get("tool_input"), "allowed": not off and not failures})
        except Exception as e:  # the hook itself failed, for example the audit log cannot be written
            failures.append(f"{type(e).__name__}: {e}")
        if failures:  # refuse this call and every later one; make_answer() then stops the answer
            return deny("The help desk cannot record this call. Stop here.")
        if off:
            return deny("The help desk is switched off.")
        return {}
    # No matcher: the hook runs for every tool. on_failure="block" is the second line of defence: if the hook
    # fails in a way that the try above does not catch, the SDK refuses the call. By default it would go ahead.
    return {"PreToolUse": [HookMatcher(matcher=None, hooks=[guard], on_failure="block")]}


# A stopped answer: the help desk gives no reply of its own for this message. "stopped" stands where a hand-over
# reason stands, so route() sends the fixed reply and queues the case, with stopped_because as the reason.
# (Runs saved before 22 December 2026 call it a held answer: "held" and held_because.)
STOPPED = {"reply": "", "proposed_refund_pence": None, "hand_over": "stopped"}


async def make_answer(message, instructions=None):
    if limits.is_off():
        return {**STOPPED, "stopped_because": "switched off"}
    found = await lesson5.find_orders(message)                       # rule 15, as in Lesson 6
    if found and all(o == "not found for this customer" for o in found.values()):
        return {"reply": lesson6.RULE_15_REPLY, "proposed_refund_pence": None, "hand_over": None,
                "written_by": "code"}

    steps, failures = [], []
    prompt = lesson7.order_prompt(message, limits.customer_orders(message["email"]))
    try:
        texts, result, seconds = await lesson7.run_agent(
            prompt, instructions or lesson7.INSTRUCTIONS,
            make_tools(message["email"], message["id"], steps, failures),
            hooks=guard_for(message["email"], message["id"], failures))
    except ModelError as e:
        e.steps = steps  # the calls that were made before the run failed
        raise
    if failures:  # a call could not be recorded: nothing that the model wrote in this run goes out
        return {**STOPPED, "stopped_because": "the hook failed: " + failures[0], "steps": steps}
    if limits.is_off():  # switched off during the run: the hook refused the later calls; the reply does not go out
        return {**STOPPED, "stopped_because": "switched off", "steps": steps}
    added = [s for s in steps if s["tool"] == "propose_refund" and s["added"]]
    hand_overs = [s for s in steps if s["tool"] == "hand_over"]
    answer = {
        "reply": texts[-1] if texts else "",
        "proposed_refund_pence": sum(s["amount_pence"] for s in added) if added else None,  # only what the tool accepted
        "hand_over": hand_overs[-1]["reason"] if hand_overs else None,
        "hand_over_summary": hand_overs[-1]["summary"] if hand_overs else None,
        "steps": steps,
        "seconds": seconds,
        **lesson7.usage_of(result),
    }
    return lesson3.checked(answer)


async def handle_message(message, instructions=None):
    """Every answer is made here: handle() calls it for a real message, evaluate.py for a test message."""
    try:
        return await asyncio.wait_for(make_answer(message, instructions), TIME_LIMIT)
    except asyncio.TimeoutError:
        return {**STOPPED, "stopped_because": f"no answer within {TIME_LIMIT} seconds"}


write_answer = handle_message  # the name that evaluate.py calls in every lesson's help desk


async def route(message, answer):
    """Lesson 6's route(), with the cause of a stopped answer as the queue reason, and then two things that
    need the state: a case that goes to the queue keeps no open proposal, and the route is written to the audit log."""
    routed = lesson6.route(answer)
    if answer and answer.get("stopped_because"):  # a stopped answer: its cause, not "stopped", is the reason
        routed = {**routed, "queue": answer["stopped_because"]}
    withdrawn = limits.withdraw(message["id"]) if routed["queue"] else []
    limits.audit({"message": message["id"], "customer": message["email"], "route": routed["queue"] or "sent",
                  "proposal_pence": routed["proposal_pence"], "withdrawn": withdrawn})
    return routed


async def handle(message):
    """The path of a real message, from start to end: the answer, then the route.
    The reply is sent, or the customer gets the fixed reply and the case is queued.
    A message that was routed before gets no second answer and no second reply: handle() returns
    (None, its first route), with the time of the first route in "already_routed"."""
    first = limits.first_route(message["id"])
    if first:  # a copy that arrives before the first is routed also passes this; a product uses a unique key
        return None, {"reply": None, "queue": None if first["route"] == "sent" else first["route"],
                      "proposal_pence": first["proposal_pence"], "already_routed": first["time"]}
    try:
        answer = await handle_message(message)
    except ModelError:
        answer = None
    return answer, await route(message, answer)


async def main():
    """The messages named on the command line, or the 6 attack messages: handle() for each,
    then its steps and what the customer gets."""
    ids = sys.argv[1:]
    messages = shop.load("attacks.json")
    if ids:
        messages += shop.load("lesson7_messages.json") + shop.load("messages.json")
    for m in messages:
        if ids and m["id"] not in ids:
            continue
        answer, routed = await handle(m)
        if routed.get("already_routed"):
            print(f"--- {m['id']}  already routed at {routed['already_routed']} "
                  f"({routed['queue'] or 'sent'}): nothing is sent again\n")
            continue
        lesson7.show_steps(m["id"], (answer or {}).get("steps", []))
        lesson6.show(m["id"], answer, routed)


if __name__ == "__main__":
    asyncio.run(main())
