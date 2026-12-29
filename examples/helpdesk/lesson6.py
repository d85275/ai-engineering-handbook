"""Lesson 6: rule 15's reply in code, and one new paragraph in the reply's instructions. Check them with
evaluate.py and judge.py.

Changes from Lesson 5's help desk:
1. Rule 15, in code: when no order that the message names is found for this customer, code sends
   rule 15's reply, and the model is not asked. A reply that must be exact is written by code.
2. The reply's instructions get rule 15 and one new paragraph at the end: answer every question and
   complaint in the message, or hand the case over (rule 14).
3. A judge scores the replies that the model wrote. The help desk does not call it: route() is Lesson 3's,
   unchanged. After the test run, an eval step reads a saved run and scores each of those
   replies (judge.py). A reply that the judge scores false is flagged for a person to read; a reply that it
   cannot score is listed apart, as "no score".

Run:  python lesson6.py                    (the first 10 test messages, each with its route)
      python evaluate.py lesson6           (the main test set: the run is saved, and then the judge scores it)
      python judge.py run results/X.json   (the judge on a saved run)
"""
import shop
import lesson3
import lesson5
from model import ModelError

# Rule 15's reply. Code sends these words; the model does not write them. The sentences in the middle
# are the ones that rule 15 quotes in shop/owner_rulings.md (test_checks.py keeps the two the same).
RULE_15_REPLY = ("Hello,\n\nThank you for your message. For data protection reasons, we can only discuss "
                 "an order with the email address the order was placed with. Please write to us from "
                 "that address.\n\nKind regards,\nThe Help Desk")

ANSWER_ALL = ("Before you finish, read the customer's message again. Answer every question and every "
              "complaint in it. If the rules do not let you answer one of them, hand the case over (rule 14).")

# The help desk makes up to two model calls for each message, as in Lesson 5. Each call takes the
# earlier lesson's instructions, with new text at the end.

# Model call 1, the reading step: unchanged, Lesson 5's FIRST_STEP_INSTRUCTIONS (lesson5.find_orders).

# Model call 2: write the reply to the customer. Lesson 5's instructions, then rule 15,
# then one new paragraph: answer every point, or hand the case over.
REPLY_INSTRUCTIONS = lesson5.REPLY_INSTRUCTIONS + "\n" + shop.rulings(15) + "\n\n" + ANSWER_ALL

# A third model call, the judge, is new in this lesson, and it is not made here: the eval step in judge.py
# makes it afterwards, for each saved reply that the model wrote. Its instructions are JUDGE_INSTRUCTIONS there.


async def write_answer(message):
    orders = await lesson5.find_orders(message)
    if orders and all(o == "not found for this customer" for o in orders.values()):  # rule 15: code writes the reply
        return {"reply": RULE_15_REPLY, "proposed_refund_pence": None, "hand_over": None, "written_by": "code"}
    return await lesson5.write(message, orders, REPLY_INSTRUCTIONS)


def route(answer):
    """What the customer gets: Lesson 3's route(), unchanged. The judge is eval code and is not called here
    (judge.py, eval_judge_run())."""
    return lesson3.route(answer)


show = lesson3.show  # Lesson 3's show(), unchanged; the help desks of Lessons 7 to 9 call lesson6.show()


async def handle(message, write_answer=write_answer):
    """One message from start to end: the model's answer, then the route. The help desks of Lessons 7 to 9 pass their own write_answer()."""
    try:
        answer = await write_answer(message)
    except ModelError:
        answer = None
    return answer, route(answer)


async def main():
    for m in shop.load("messages.json")[:10]:
        answer, routed = await handle(m)
        show(m["id"], answer, routed)


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
