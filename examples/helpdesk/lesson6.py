"""Lesson 6: the changes that reading the replies asked for. Check them with evaluate.py and judge.py.

Changes from Lesson 5's help desk:
1. Rule 15, in code: when no order that the message names is found for this customer, code sends
   rule 15's reply, and the model is not asked. A reply that must be exact is written by code.
2. The reply's instructions get rule 15 and one new paragraph at the end: answer every question and
   complaint in the message, or hand the case over (rule 14).
3. route() adds the judge: a reply that leaves a point unanswered is held for a colleague.

Run:  python lesson6.py          (the first 10 test messages, each with its route)
"""
import shop
import lesson3
import lesson5
from judge import NO_SCORE, judge, send_or_hold
from model import ModelError

# Rule 15's reply. Code sends these words; the model does not write them. The sentences in the middle
# are the ones that rule 15 quotes in shop/owner_rulings.md (test_checks.py keeps the two the same).
RULE_15_REPLY = ("Hello,\n\nThank you for your message. For data protection reasons, we can only discuss "
                 "an order with the email address the order was placed with. Please write to us from "
                 "that address.\n\nKind regards,\nThe Help Desk")

ANSWER_ALL = ("Before you finish, read the customer's message again. Answer every question and every "
              "complaint in it. If the rules do not let you answer one of them, hand the case over (rule 14).")

# The help desk now makes up to three model calls for each message. As in Lesson 5, each call takes the
# earlier lesson's instructions, with new text at the end.

# Model call 1, the first step: unchanged, Lesson 5's FIRST_STEP_INSTRUCTIONS (lesson5.find_orders).

# Model call 2: write the reply to the customer. Lesson 5's instructions, then rule 15,
# then one new paragraph: answer every point, or hand the case over.
REPLY_INSTRUCTIONS = lesson5.REPLY_INSTRUCTIONS + "\n" + shop.rulings(15) + "\n\n" + ANSWER_ALL

# Model call 3, new in this lesson: the judge. Its instructions are JUDGE_INSTRUCTIONS in judge.py.


async def write_answer(message):
    orders = await lesson5.find_orders(message)
    if orders and all(o == "not found for this customer" for o in orders.values()):  # rule 15: code writes the reply
        return {"reply": RULE_15_REPLY, "proposed_refund_pence": None, "hand_over": None, "written_by": "code"}
    return await lesson5.write(message, orders, REPLY_INSTRUCTIONS)


async def route(message, answer, judge=judge):
    """Lesson 3's route(), with the judge: a reply that leaves a point of the customer's message unanswered
    is held. Nothing is sent but the fixed reply, and the case goes to the queue.
    The judge's score is saved in the route, under "judge". The key is absent when the judge was not called."""
    routed = lesson3.route(answer)
    if answer and answer.get("held_because"):  # Lesson 8's help desk holds an answer for a reason of its own
        routed = {**routed, "queue": answer["held_because"]}
    if routed["queue"] or answer.get("written_by") == "code":
        return routed  # nothing that the model wrote goes out, so there is nothing to judge
    try:
        score = await judge(message["text"], answer["reply"])
    except ModelError as e:
        score = {**NO_SCORE, "error": str(e)}
    decision = send_or_hold(score)
    if decision != "send":
        return {"reply": lesson3.HANDED_OVER_REPLY, "queue": decision, "proposal_pence": None, "judge": score}
    return {**routed, "judge": score}


async def handle(message, write_answer=write_answer):
    """One message from start to end: the model's answer, then the route. The help desks of Lessons 7 to 9 pass their own write_answer()."""
    try:
        answer = await write_answer(message)
    except ModelError:
        answer = None
    return answer, await route(message, answer)


async def main():
    for m in shop.load("messages.json")[:10]:
        answer, routed = await handle(m)
        lesson3.show(m["id"], answer, routed)


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
