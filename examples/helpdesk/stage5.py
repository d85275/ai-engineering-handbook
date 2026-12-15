"""Lesson 5: the changes that reading the drafts asked for. Check them with evaluate.py and judge.py.

Changes from stage4:
1. Rule 15, in code: when no order in the message belongs to this customer, code sends a fixed
   reply, and the model is not asked. A reply that must be exact is written by code.
2. The instructions ask the reply to answer every question and complaint in the message,
   or to hand the case over (rule 14).
"""
import shop
import stage4

RULE_15 = next(line for line in (shop.DATA / "owner_rulings.md").read_text().splitlines()
               if line.startswith("15."))
FIXED_REPLY = ("Hello,\n\nThank you for your message. For data protection reasons, we can only discuss "
               "an order with the email address the order was placed with. Please write to us from "
               "that address.\n\nKind regards,\nThe Help Desk")

ANSWER_ALL = (" Before you finish, read the customer's message again. Answer every question and every "
              "complaint in it. If the rules do not let you answer one of them, hand the case over (rule 14).")

INSTRUCTIONS = stage4.INSTRUCTIONS.replace(stage4.RULES, stage4.RULES + "\n" + RULE_15) + ANSWER_ALL


async def draft(message):
    orders = await stage4.find_orders(message)
    if orders and all(o == "not found for this customer" for o in orders.values()):
        return {"reply": FIXED_REPLY, "proposed_refund_pence": None, "hand_over": None, "written_by": "code"}
    return await stage4.write(message, orders, INSTRUCTIONS)
