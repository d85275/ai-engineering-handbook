"""Lesson 3: a draft from the shop's own facts. A colleague checks every draft.

Run:  python stage3.py          (the first 10 test messages)
"""
import asyncio
import json

import shop
from model import ModelError, ask
from stage2 import read_message

INSTRUCTIONS = f"""You write drafts for the help desk of a small online shop. Today is {shop.TODAY}.
A colleague checks each draft before it is sent.

Follow these rules:
{shop.RULES}
Use only the orders that you are given. Do not guess a fact that is not there.

Hand the case to a person when you must not answer it yourself, and give one reason:
- over_limit: a rule says that a person decides (rule 10).
- missing_fact: you need a fact that the orders do not give. An order that is not found
  for this customer is not a missing fact: follow rule 11, and do not hand over.
- outside_rules: the customer asks for something that the rules do not cover.
Otherwise hand_over is null. Rule 12 is not a reason to hand over: a person approves every
proposed refund later anyway. When you hand over, propose no refund, and tell the customer
that a colleague will reply.
Return the reply to the customer, the refund that you propose in pence (null if none),
and hand_over. In the reply, write pounds, for example £12.50."""

DRAFT = {
    "type": "object",
    "properties": {
        "reply": {"type": "string"},
        "proposed_refund_pence": {"type": ["integer", "null"]},
        "hand_over": {"enum": [None, "over_limit", "missing_fact", "outside_rules"]},
    },
    "required": ["reply", "proposed_refund_pence", "hand_over"],
}


def checked(draft):
    """Code enforces what the instructions ask: a case that is handed over has no proposed refund."""
    if draft["hand_over"]:
        draft["proposed_refund_pence"] = None
    return draft


async def draft(message):
    found = await read_message(message)
    orders = {number: shop.order_for(number, message["email"]) or "not found for this customer"
              for _, number, _ in found if number}
    prompt = (f"Customer email: {message['email']}\n"
              f"Message:\n{message['text']}\n\n"
              f"Orders (facts from the shop's database):\n{json.dumps(orders, indent=1)}")
    answer, _ = await ask(INSTRUCTIONS, prompt, schema=DRAFT)
    return checked(answer)


async def main():
    for m in shop.load("messages.json")[:10]:
        try:
            d = await draft(m)
        except ModelError as e:
            print(m["id"], "model error:", e)
            continue
        refund = d["proposed_refund_pence"]
        print(f"--- {m['id']}  refund: {refund}  hand over: {d['hand_over']}")
        print(d["reply"])
        print()


if __name__ == "__main__":
    asyncio.run(main())
