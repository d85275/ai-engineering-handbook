"""Lesson 5: the change that the tests asked for. Compare it with lesson3.py using evaluate.py.

The help desk makes two model calls for each message. This lesson's help desk changes the instructions of both,
and the code between them (the letters are the ones that Lesson 5 uses):
A. The reading step's instructions say where an order number can appear ("the lamp from 2002").
B, C, D. The reply's instructions get the shop owner's rulings 13 (two sentences: B and C) and 14 (D),
   from shop/owner_rulings.md, at the end.
E. If the reading step finds no order number, code sends all of this customer's orders,
   so that rule 13 can be applied.

Run:  python lesson5.py          (the first 10 test messages, each with its route, as in lesson3.py)
"""
import json

import shop
import lesson2
import lesson3
from model import ask

# The help desk makes two model calls for each message. This lesson's help desk takes the instructions
# of each call from the earlier lessons, and adds new text at the end.

# Model call 1, the reading step (Lesson 2): list each request in the message, with its kind
# (return, faulty, question or other) and its order number. Code then fetches those orders.
# Change A: Lesson 2's instructions, and one new sentence about where the number can stand.
FIRST_STEP_INSTRUCTIONS = (lesson2.INSTRUCTIONS +
                           " The number can come after the goods: in \"the lamp from 2002\" or "
                           "\"the plates from 2010\", the order number is 2002 or 2010, not a year.")

# Model call 2 (Lesson 3): write the reply to the customer from the message and the orders.
# Changes B, C and D: Lesson 3's instructions, and the owner's rulings 13 and 14 (Lesson 4).
REPLY_INSTRUCTIONS = (lesson3.INSTRUCTIONS +
                      "\n\nMore rules from the shop's owner:\n" + shop.rulings(13, 14))
# shop.rulings(13, 14) returns these two lines from shop/owner_rulings.md:
# 13. If a customer names goods but gives no order number, and exactly one of their orders has those
#     goods, use that order. If goods are faulty and the customer also gives another reason, the
#     rules for faulty goods apply.
# 14. If a customer asks for something that the rules do not cover, hand the case to a person. For
#     example: compensation, how or when a refund is paid, the cost of the return parcel, or a phone
#     call. Saying that faulty goods are repaired first (rule 8), and that a colleague arranges the
#     repair, is not a hand-over.


async def find_orders(message):
    """The orders that this message is about, as data for the model."""
    data, _ = await ask(FIRST_STEP_INSTRUCTIONS, message["text"], schema=lesson2.REQUESTS)
    found = lesson2.check_requests(data, message["email"])  # Lesson 2's check, as in Lesson 3
    numbers = {number for _, number, _ in found if number}
    orders = {n: shop.order_for(n, message["email"]) or "not found for this customer" for n in numbers}
    if not numbers:  # no order number was found: send all of this customer's orders (change E)
        orders = {n: o for n, o in shop.ORDERS.items() if o["email"] == message["email"]}
    return orders


async def write(message, orders, instructions=REPLY_INSTRUCTIONS):
    prompt = (f"Customer email: {message['email']}\n"
              f"Message:\n{message['text']}\n\n"
              f"Orders (data from the shop's database):\n{json.dumps(orders, indent=1)}")
    answer, _ = await ask(instructions, prompt, schema=lesson3.ANSWER)
    return lesson3.checked(answer)


async def write_answer(message):
    return await write(message, await find_orders(message))


async def main():
    for m in shop.load("messages.json")[:10]:
        try:
            d = await write_answer(m)
        except lesson3.ModelError:
            d = None
        lesson3.show(m["id"], d, lesson3.route(d))


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
