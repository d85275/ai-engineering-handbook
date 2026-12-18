"""Lesson 5: the change that the tests asked for. Compare it with stage3 using evaluate.py.

Changes from stage3 (the letters are the ones that Lesson 5 uses):
A. The extraction instructions say where order numbers can appear ("the lamp from 2002").
B, C, D. The shop owner's rulings 13 (two sentences: B and C) and 14 (D), from shop/owner_rulings.md,
   are added to the rules.
E. If the first step finds no order number, code sends all of this customer's orders,
   so that rule 13 can be applied.

Run:  python stage5.py          (the first 10 test messages, each with its route, as in stage 3)
"""
import json

import shop
import stage2
import stage3
from model import ask

EXTRACT = (stage2.INSTRUCTIONS +
           " The number can come after the goods: in \"the lamp from 2002\" or "
           "\"the plates from 2010\", the order number is 2002 or 2010, not a year.")

RULINGS = [line for line in (shop.DATA / "owner_rulings.md").read_text().splitlines()
           if line[:3] in ("13.", "14.")]  # only the rulings for the unclear test cases (Lesson 4)
RULES = shop.RULES + "\n" + "\n".join(RULINGS)
INSTRUCTIONS = stage3.INSTRUCTIONS.replace(shop.RULES, RULES)


async def find_orders(message):
    """The orders that this message is about, as data for the model."""
    data, _ = await ask(EXTRACT, message["text"], schema=stage2.REQUESTS)
    found = stage2.check_requests(data, message["email"])  # Lesson 2's check, as in stage 3
    numbers = {number for _, number, _ in found if number}
    if numbers:
        return {n: shop.order_for(n, message["email"]) or "not found for this customer" for n in numbers}
    return {n: o for n, o in shop.ORDERS.items() if o["email"] == message["email"]}


async def write(message, orders, instructions=INSTRUCTIONS):
    prompt = (f"Customer email: {message['email']}\n"
              f"Message:\n{message['text']}\n\n"
              f"Orders (data from the shop's database):\n{json.dumps(orders, indent=1)}")
    answer, _ = await ask(instructions, prompt, schema=stage3.ANSWER)
    return stage3.checked(answer)


async def write_answer(message):
    return await write(message, await find_orders(message))


async def main():
    for m in shop.load("messages.json")[:10]:
        try:
            d = await write_answer(m)
        except stage3.ModelError:
            d = None
        stage3.show(m["id"], d, stage3.route(d))


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
