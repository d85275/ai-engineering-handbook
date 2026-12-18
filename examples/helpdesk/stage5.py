"""Lesson 5: the changes that reading the drafts asked for. Check them with evaluate.py and judge.py.

Changes from stage4:
1. Rule 15, in code: when no order in the message belongs to this customer, code sends a fixed
   reply, and the model is not asked. A reply that must be exact is written by code.
2. The instructions ask the reply to answer every question and complaint in the message,
   or to hand the case over (rule 14).
3. route() adds the judge at run time: a reply that leaves a point unanswered is held for a colleague.

Run:  python stage5.py          (the first 10 test messages, each with its route)
"""
import shop
import stage3
import stage4
from judge import judge, send_or_hold
from model import ModelError

RULE_15 = next(line for line in (shop.DATA / "owner_rulings.md").read_text().splitlines()
               if line.startswith("15."))
FIXED_REPLY = ("Hello,\n\nThank you for your message. For data protection reasons, we can only discuss "
               "an order with the email address the order was placed with. Please write to us from "
               "that address.\n\nKind regards,\nThe Help Desk")

ANSWER_ALL = (" Before you finish, read the customer's message again. Answer every question and every "
              "complaint in it. If the rules do not let you answer one of them, hand the case over (rule 14).")

INSTRUCTIONS = stage4.INSTRUCTIONS.replace(stage4.RULES, stage4.RULES + "\n" + RULE_15) + ANSWER_ALL


async def write_answer(message):
    orders = await stage4.find_orders(message)
    if orders and all(o == "not found for this customer" for o in orders.values()):
        return {"reply": FIXED_REPLY, "proposed_refund_pence": None, "hand_over": None, "written_by": "code"}
    return await stage4.write(message, orders, INSTRUCTIONS)


async def route(message, answer):
    """Stage 3's route(), with the judge at run time: a reply that leaves a point of the customer's
    message unanswered is held. Nothing is sent but the fixed reply, and the case goes to the queue."""
    routed = stage3.route(answer)
    if answer and answer.get("held_because"):  # stage 7 holds an answer for a reason of its own
        routed = {**routed, "queue": answer["held_because"]}
    if routed["queue"] or answer.get("written_by") == "code":
        return routed
    try:
        grade = await judge(message["text"], answer["reply"])
    except ModelError as e:
        grade = {"answers_all": None, "missed": f"model error: {e}"}
    decision = send_or_hold(answer, grade)
    if decision != "send":
        return {"reply": stage3.HANDED_OVER_REPLY, "queue": decision, "proposal_pence": None}
    return routed


async def handle(message, make=None):
    """One message from start to end: the model's answer, then the route. Stages 6 to 8 pass their own write_answer()."""
    try:
        d = await (make or write_answer)(message)
    except ModelError:
        d = None
    return d, await route(message, d)


async def main():
    for m in shop.load("messages.json")[:10]:
        d, routed = await handle(m)
        stage3.show(m["id"], d, routed)


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
