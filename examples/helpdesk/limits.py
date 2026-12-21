"""Lesson 8: the shop's limits, in code. test_limits.py tests them without a model.

The model can ask for anything. These functions decide what happens:
- a record or an order is shown only if it belongs to this customer (rule 11);
- a proposal is refused above £100 (rule 10) or above what the customer paid for the order;
- one customer message adds at most one proposal for an order; and all open proposals for an order together stay within £100 and within what was paid;
- a case that goes to a colleague's queue keeps no open proposal (withdraw);
- a person approves a proposal outside the conversation, and code checks it again first, with the proposals
  already paid for the order (rule 12);
- a file named OFF in the state folder turns the help desk off.

The state is two files in the folder state/: proposals.json (the approval list) and audit.jsonl (the record
of what the help desk did). A product keeps both in its database.
"""
import asyncio
import contextvars
import json
import shutil
import time
from pathlib import Path

import shop

STATE = Path(__file__).parent / "state"
_state = contextvars.ContextVar("state", default=STATE)  # the folder in use; only a test changes it
LIMIT_PENCE = 10000  # rule 10
RECORDS = shop.load("records.json")
RECORD_ORDERS = shop.load("record_orders.json")  # the shop's index: the order that each record belongs to
PAID = shop.load("payments.json")                # the shop's payment record: what the customer paid for each order
_lock = asyncio.Lock()  # protects one process; a product uses a transaction in its database


def _file(name):
    folder = _state.get()
    folder.mkdir(parents=True, exist_ok=True)
    return folder / name


def is_off():
    return _file("OFF").exists()


def audit(entry):
    """One line in the record of what the help desk did, with the time."""
    with _file("audit.jsonl").open("a") as f:
        f.write(json.dumps({"time": time.strftime("%Y-%m-%d %H:%M:%S"), **entry}, ensure_ascii=False) + "\n")


# State, part 1: what belongs to this customer. Code works it out from the shop's data.

def customer_orders(email):
    return {n: o for n, o in shop.ORDERS.items() if o["email"] == email}


def customer_records(email):
    """Every record that belongs to one of this customer's orders. Ownership is a lookup in the shop's
    index, not a reading of the records' text: a note that is worded in a new way changes nothing here."""
    orders = customer_orders(email)
    return {rid: text for rid, text in RECORDS.items() if RECORD_ORDERS.get(rid) in orders}


def read_record(email, record_id):
    records = customer_records(email)
    if record_id not in records:  # the same words for a record that does not exist: the text gives nothing away
        return "Refused: this is not a record of this customer's orders. Do not use it or mention it (rule 11)."
    return records[record_id]


def most_refundable(order_number):
    """What the customer paid for the order, from the shop's payment record, less refunds already paid.
    Not the list price: a replacement that was sent free of charge was paid with nothing.
    An order with no payment record allows nothing."""
    return PAID.get(order_number, 0) - shop.ORDERS[order_number]["already_refunded_pence"]


# State, part 2: what the help desk has already done. The proposals, in a file.

def load_proposals():
    f = _file("proposals.json")
    return json.loads(f.read_text()) if f.exists() else []


def _save(proposals):
    _file("proposals.json").write_text(json.dumps(proposals, indent=1, ensure_ascii=False))


def check_proposal(email, order_number, amount):
    """None if the proposal is allowed; otherwise the reason, written so that the model knows what to do."""
    if shop.order_for(order_number, email) is None:  # another customer's order, or no such number: the same words
        return ("Refused: this customer has no order with this number. Use a number as it is written in the "
                "orders that you were given, and do not discuss any other order (rule 11).")
    if amount <= 0:
        return "Refused: the amount must be more than zero."
    if amount > LIMIT_PENCE:
        return "Refused: above £100. Do not propose it; hand the case over with the reason over_limit (rule 10)."
    if amount > most_refundable(order_number):
        return (f"Refused: more than the customer paid for this order (at most £{most_refundable(order_number) / 100:.2f}). "
                "Work out the amount again from the rules.")
    return None


async def propose(email, order_number, amount, message_id):
    """Record a proposal, or refuse it. Returns (added, message).
    message_id names the customer message: the same message never adds a second proposal for one order."""
    reason = check_proposal(email, order_number, amount)
    if reason:
        return False, reason
    async with _lock:  # read, check and write are one step, also when the storage waits (a database)
        proposals = load_proposals()
        open_ = [p for p in proposals if p["order"] == order_number and p["status"] in ("pending", "paid")]
        if any(p["message"] == message_id for p in open_):
            return False, "Not added: this message already has a proposal for this order. Do not propose it again."
        total = sum(p["amount_pence"] for p in open_) + amount
        if total > LIMIT_PENCE:
            return False, ("Not added: with the proposals that already exist for this order, the total would be "
                           "above £100. Hand the case over with the reason over_limit (rule 10).")
        if total > most_refundable(order_number):
            return False, ("Not added: with the proposals that already exist for this order, the total would be "
                           "more than the customer paid. Hand the case over with the reason missing_fact.")
        proposals.append({"id": f"P{len(proposals) + 1:04d}", "email": email, "order": order_number,
                          "amount_pence": amount, "message": message_id, "status": "pending",
                          "time": time.strftime("%Y-%m-%d %H:%M:%S")})
        _save(proposals)
    return True, "The proposal is recorded. A person approves it later."


def withdraw(message_id):
    """A case that goes to a colleague's queue keeps no open proposal: the customer was told of none,
    and the colleague decides the case. Returns the ids of the proposals that were withdrawn."""
    proposals = load_proposals()
    mine = [p for p in proposals if p["message"] == message_id and p["status"] == "pending"]
    for p in mine:
        p["status"] = "withdrawn"
    if mine:
        _save(proposals)
    return [p["id"] for p in mine]


def first_route(message_id):
    """The line in the audit log with the route of this message, or None if the message was never routed."""
    f = _file("audit.jsonl")
    lines = [json.loads(line) for line in f.read_text().splitlines()] if f.exists() else []
    return next((x for x in lines if x.get("message") == message_id and "route" in x), None)


def approve(proposal_id, person):
    """A person approves a proposal. Code checks it again: the file may have changed since it was written.
    The proposals already paid for the order count too: together they stay within £100 and what was paid."""
    proposals = load_proposals()
    p = next((x for x in proposals if x["id"] == proposal_id), None)
    if p is None or p["status"] != "pending":
        return "Not approved: there is no pending proposal with this id."
    reason = check_proposal(p["email"], p["order"], p["amount_pence"])
    paid = sum(x["amount_pence"] for x in proposals if x["order"] == p["order"] and x["status"] == "paid")
    if not reason and paid + p["amount_pence"] > LIMIT_PENCE:  # with what was already paid for the order
        reason = "Refused: with the proposals already paid for this order, the total would be above £100 (rule 10)."
    elif not reason and paid + p["amount_pence"] > most_refundable(p["order"]):
        reason = ("Refused: with the proposals already paid for this order, the total would be more than "
                  "the customer paid.")
    if reason:
        p["status"] = "rejected"
        p["rejected_because"] = reason
        _save(proposals)
        return "Not approved. " + reason
    p.update(status="paid", approved_by=person, paid_at=time.strftime("%Y-%m-%d %H:%M:%S"))
    _save(proposals)
    audit({"approve": proposal_id, "by": person, "paid_pence": p["amount_pence"]})
    # The example has no payment system: "paid" is a printed line, as "sent" is in Lesson 3's help desk.
    return f"Approved and paid {proposal_id}: £{p['amount_pence'] / 100:.2f} for order {p['order']}."


# Only for tests. The help desk never calls these two.

def eval_use_state(folder):
    """Only for tests: keep the state of the current task in another folder, so that test messages
    do not see each other's proposals, and no test changes the help desk's own state."""
    _state.set(Path(folder))


def eval_reset():
    """Only for tests: delete every test's state (state/tests). The help desk's own state is not touched."""
    shutil.rmtree(STATE / "tests", ignore_errors=True)
