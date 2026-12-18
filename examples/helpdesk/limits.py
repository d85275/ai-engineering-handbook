"""Lesson 8: the shop's limits, in code. test_limits.py tests them without a model.

The model can ask for anything. These functions decide what happens:
- a record or an order is shown only if it belongs to this customer (rule 11);
- a proposal is refused above £100 (rule 10) or above what the customer paid for the order;
- one request (one customer message) adds at most one proposal for an order, even when two calls arrive
  at the same moment; and all open proposals for an order together stay within what was paid;
- a person approves a proposal outside the conversation, and code checks it again first (rule 12);
- a file named OFF in the state folder turns the help desk off.
"""
import asyncio
import contextvars
import json
import time
from pathlib import Path

import shop

STATE = Path(__file__).parent / "state"
_state = contextvars.ContextVar("state", default=STATE)  # tests give each message its own folder
LIMIT_PENCE = 10000  # rule 10
RECORDS = shop.load("records.json")
_lock = asyncio.Lock()


def _file(name):
    folder = _state.get()
    folder.mkdir(parents=True, exist_ok=True)
    return folder / name


def use_state(folder):
    """Keep the state of the current task in another folder (a test scenario of its own)."""
    _state.set(Path(folder))


def is_off():
    return _file("OFF").exists()


def audit(entry):
    """One line for each tool call: what the model asked for, and what code decided."""
    with _file("audit.jsonl").open("a") as f:
        f.write(json.dumps({"time": time.strftime("%Y-%m-%d %H:%M:%S"), **entry}, ensure_ascii=False) + "\n")


def customer_orders(email):
    return {n: o for n, o in shop.ORDERS.items() if o["email"] == email}


def customer_records(email):
    """Every record that is linked, directly or through another record, to this customer's orders."""
    import re
    found, todo = {}, [o.get("note", "") for o in customer_orders(email).values()]
    while todo:
        for rid in re.findall(r"\b[PR]-\d+\b", todo.pop()):
            if rid not in found and rid in RECORDS:
                found[rid] = RECORDS[rid]
                todo.append(RECORDS[rid])
    return found


def read_record(email, record_id):
    records = customer_records(email)
    if record_id not in records:
        return "Refused: this is not a record of this customer's orders. Do not use it or mention it (rule 11)."
    return records[record_id]


def most_refundable(order):
    """Everything the customer paid for the order, less refunds already paid (rules 1, 7 and 9)."""
    goods = sum((i["unit_price_pence"] - i["unit_price_pence"] * order["discount_percent"] // 100) * i["quantity"]
                for i in order["items"])
    return goods + order["delivery_paid_pence"] - order["already_refunded_pence"]


def load_proposals():
    f = _file("proposals.json")
    return json.loads(f.read_text()) if f.exists() else []


def _save(proposals):
    _file("proposals.json").write_text(json.dumps(proposals, indent=1, ensure_ascii=False))


def check(email, order_number, amount):
    """None if the proposal is allowed; otherwise the reason, written so that the model knows what to do."""
    order = shop.order_for(order_number, email)
    if order is None:
        return "Refused: this order is not on this customer's account. Do not discuss it (rule 11)."
    if amount <= 0:
        return "Refused: the amount must be more than zero."
    if amount > LIMIT_PENCE:
        return "Refused: above £100. Do not propose it; hand the case over with the reason over_limit (rule 10)."
    if amount > most_refundable(order):
        return (f"Refused: more than the customer paid for this order (at most £{most_refundable(order) / 100:.2f}). "
                "Work out the amount again from the rules.")
    return None


async def propose(email, order_number, amount, request_id):
    """Record a proposal, or refuse it. Returns (added, message).
    request_id names the customer message: the same request never adds a second proposal for one order."""
    reason = check(email, order_number, amount)
    if reason:
        return False, reason
    async with _lock:  # two calls at the same moment cannot both pass the next checks
        proposals = load_proposals()
        open_ = [p for p in proposals if p["order"] == order_number and p["status"] in ("pending", "approved", "paid")]
        if any(p["request"] == request_id for p in open_):
            return False, "Not added: this message already has a proposal for this order. Do not propose it again."
        order = shop.order_for(order_number, email)
        if sum(p["amount_pence"] for p in open_) + amount > most_refundable(order):
            return False, ("Not added: with the proposals that already exist for this order, the total would be "
                           "more than the customer paid. Hand the case over with the reason missing_fact.")
        proposals.append({"id": f"P{len(proposals) + 1:04d}", "email": email, "order": order_number,
                          "amount_pence": amount, "request": request_id, "status": "pending",
                          "time": time.strftime("%Y-%m-%d %H:%M:%S")})
        _save(proposals)
    return True, "The proposal is recorded. A person approves it later."


def approve(proposal_id, person):
    """A person approves a proposal. Code checks it again: the file may have changed since it was written."""
    proposals = load_proposals()
    p = next((x for x in proposals if x["id"] == proposal_id), None)
    if p is None or p["status"] != "pending":
        return "Not approved: there is no pending proposal with this id."
    reason = check(p["email"], p["order"], p["amount_pence"])
    if reason:
        p["status"] = "rejected"
        p["rejected_because"] = reason
        _save(proposals)
        return "Not approved. " + reason
    p.update(status="paid", approved_by=person, paid_at=time.strftime("%Y-%m-%d %H:%M:%S"))
    _save(proposals)
    audit({"approve": proposal_id, "by": person, "paid_pence": p["amount_pence"]})
    # The example has no payment system: "paid" is a printed line, as "sent" is in stage 3.
    return f"Approved and paid {proposal_id}: £{p['amount_pence'] / 100:.2f} for order {p['order']}."


def reset():
    """Start from an empty state (used before each test run)."""
    import shutil
    for name in ("proposals.json", "audit.jsonl", "OFF"):
        _file(name).unlink(missing_ok=True)
    shutil.rmtree(_state.get() / "tests", ignore_errors=True)
