"""Lesson 3: a reply from the shop's own data, which code fetches. Replies go out automatically;
a case goes to a colleague only when it is handed over, with a reason.

Run:  python lesson3.py          (the first 10 test messages)
"""
import asyncio
import json

import shop
from model import ModelError, ask
from lesson2 import read_message

INSTRUCTIONS = f"""You write the reply to a customer of a small online shop. Today is {shop.TODAY}.
Your reply is sent to the customer without a person reading it. When you hand a case over,
a colleague answers instead.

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

ANSWER = {
    "type": "object",
    "properties": {
        "reply": {"type": "string"},
        "proposed_refund_pence": {"type": ["integer", "null"]},
        "hand_over": {"enum": [None, "over_limit", "missing_fact", "outside_rules"]},
    },
    "required": ["reply", "proposed_refund_pence", "hand_over"],
}


def checked(answer):
    """Code enforces what the instructions ask: a case that is handed over has no proposed refund."""
    if answer["hand_over"]:
        answer["proposed_refund_pence"] = None
    return answer


async def build_prompt(message):
    """The prompt for one customer message: the part of the request that changes every time."""
    found = await read_message(message)
    orders = {number: shop.order_for(number, message["email"]) or "not found for this customer"
              for _, number, _ in found if number}
    return (f"Customer email: {message['email']}\n"
            f"Message:\n{message['text']}\n\n"
            f"Orders (data from the shop's database):\n{json.dumps(orders, indent=1)}")


async def write_answer(message):
    """The model's answer for one message: the prompt, with the instructions and the form, then code's check."""
    prompt = await build_prompt(message)
    answer, _ = await ask(INSTRUCTIONS, prompt, schema=ANSWER)
    return checked(answer)


HANDED_OVER_REPLY = ("Hello,\n\nThank you for your message. A colleague will look at it and reply to you.\n\n"
                     "Kind regards,\nThe Help Desk")
APPROVAL_LINE = "Proposed refund: £{:.2f}. A colleague checks it before anything is paid."


def route(answer):
    """What the customer gets for one answer. Code decides the parts that code already knows:
    a hand-over or a failed call (answer None) gets a fixed reply, and the case goes to a colleague's queue;
    a proposed refund goes to the approval list, and the reply says that a colleague checks it."""
    if answer is None:
        return {"reply": HANDED_OVER_REPLY, "queue": "error", "proposal_pence": None}
    if answer["hand_over"]:
        return {"reply": HANDED_OVER_REPLY, "queue": answer["hand_over"], "proposal_pence": None}
    reply, amount = answer["reply"], answer["proposed_refund_pence"]
    if amount is not None:
        reply += "\n\n" + APPROVAL_LINE.format(amount / 100)
    return {"reply": reply, "queue": None, "proposal_pence": amount}


def show(message_id, answer, routed):
    """Print what the customer gets and what a colleague gets. The example has no mail and no queue."""
    if routed["queue"]:
        print(f"--- {message_id}  queued ({routed['queue']}): a colleague answers")
        if answer and answer.get("reply"):
            print("Draft for the colleague:", answer["reply"])
        if answer and answer.get("hand_over_summary"):  # only an answer that was made from tool calls has one
            print("Summary for the colleague:", answer["hand_over_summary"])
    else:
        print(f"--- {message_id}  sent to the customer")
        if routed["proposal_pence"] is not None:
            print(f"Proposal £{routed['proposal_pence'] / 100:.2f} -> approval list")
    print("Reply:", routed["reply"])
    print()


async def main():
    for m in shop.load("messages.json")[:10]:
        try:
            d = await write_answer(m)
        except ModelError as e:
            print(f"(model error: {e})")
            d = None
        show(m["id"], d, route(d))


if __name__ == "__main__":
    asyncio.run(main())
