"""Lesson 7: what happens when a customer has many orders? A made-up customer, kept in memory only.

Run:  python scale.py
For N = 5, 20 and 80 orders, each with a parcel record, the customer asks about one order whose
answer is in its record. The script compares the tools design (lesson7.py) with the code design, which sends every record (lesson7_code.py),
and prints input tokens and time. It is part of the eval: the help desk never calls it.
"""
import asyncio
import statistics

import shop
import lesson7

EMAIL = "kim@example.com"


def eval_make_customer(n):
    """n orders for one customer; order 3001 is the one the customer asks about."""
    orders, records = {}, {}
    for i in range(n):
        number, parcel = str(3001 + i), f"P-{900 + i}"
        orders[number] = {"email": EMAIL, "items": [{"name": f"item {i + 1}", "unit_price_pence": 1500,
                                                     "quantity": 1, "tag": ""}],
                          "discount_percent": 0, "delivery_paid_pence": 500, "delivered_on": "2026-12-08",
                          "already_refunded_pence": 0, "note": f"Parcel {parcel}"}
        records[parcel] = f"Delivered 2026-12-08, 10:{i % 60:02d}. Signed by the customer."
    records["P-900"] = "Delivered 2026-12-08, 10:00, to the neighbour at number 7. Signed."
    return orders, records


async def eval_scale():
    message = {"id": "scale", "email": EMAIL, "text": "My order 3001 never came. Where is it?"}
    print(f"{'orders':>6} {'design':12} {'input tokens':>12} {'seconds':>8}  right")
    for n in (5, 20, 80):
        orders, records = eval_make_customer(n)
        shop.ORDERS.update(orders)
        lesson7.RECORDS.update(records)
        for design in ("tools", "all-records"):
            rows = []
            for _ in range(2):
                d = await lesson7.make_answer(message, design)
                right = "neighbour" in d["reply"] and d["proposed_refund_pence"] is None
                rows.append((d["input_tokens"], d["seconds"], right))
            print(f"{n:>6} {design:12} {statistics.median(r[0] for r in rows):>12.0f} "
                  f"{statistics.median(r[1] for r in rows):>8.1f}  {sum(r[2] for r in rows)} of 2")
        for k in orders:
            shop.ORDERS.pop(k)
        for k in records:
            lesson7.RECORDS.pop(k)


if __name__ == "__main__":
    asyncio.run(eval_scale())
