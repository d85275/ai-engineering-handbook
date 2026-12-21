"""Lesson 2: turn a customer's message into data that code can use.

Run:  python lesson2.py                         (four messages)
      python lesson2.py all                     (all 30 test messages)
      python lesson2.py no-number phone-number  (the messages with these ids)
"""
import asyncio
import sys

import shop
from model import ModelError, ask

INSTRUCTIONS = ("Read the message from a customer of an online shop. List each request, "
                "with its kind and its order number. An order number has four digits. "
                "Use null if the customer gives none.")

REQUESTS = {
    "type": "object",
    "properties": {
        "requests": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "kind": {"type": "string", "enum": ["return", "faulty", "question", "other"]},
                    "order_number": {"type": ["string", "null"]},
                },
                "required": ["kind", "order_number"],
            },
        }
    },
    "required": ["requests"],
}


def check_requests(data, email):
    """Check the model's answer in code. Every request gets a status; an answer that does not fit is an error."""
    if not isinstance(data, dict) or not isinstance(data.get("requests"), list):
        raise ModelError("the answer does not fit the form")
    found = []
    for request in data["requests"]:
        if not isinstance(request, dict):
            raise ModelError("a request does not fit the form")
        number = request.get("order_number")
        if number is None:
            found.append((request.get("kind"), None, "no order number"))
        elif not (isinstance(number, str) and number.isdigit() and len(number) == 4):
            found.append((request.get("kind"), number, "not an order number"))
        elif shop.order_for(number, email) is None:
            found.append((request.get("kind"), number, "not found for this customer"))
        else:
            found.append((request.get("kind"), number, "found"))
    return found


async def read_message(message):
    data, _ = await ask(INSTRUCTIONS, message["text"], schema=REQUESTS)
    return check_requests(data, message["email"])


async def main():
    messages = shop.load("messages.json")
    expected = {r["id"]: r["order_numbers"] for r in shop.load("owner_results.json")}
    ids = [a for a in sys.argv[1:] if a != "all"]
    if ids:
        messages = [m for m in messages if m["id"] in ids]
    elif "all" not in sys.argv:
        messages = [m for m in messages if m["id"] in ("typo", "quoted", "other-person", "card-expired")]
    for m in messages:
        try:
            found = await read_message(m)
        except ModelError as e:
            print(f"{m['id']:20} model error: {e}")
            continue
        numbers = sorted({n for _, n, _ in found if n})
        mark = "ok  " if numbers == sorted(expected[m["id"]]) else "DIFF"
        print(f"{mark} {m['id']:20} {found}   expected numbers: {expected[m['id']]}")


if __name__ == "__main__":
    asyncio.run(main())
