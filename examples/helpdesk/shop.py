"""The made-up shop: its orders, records, rules and test messages."""
import json
from pathlib import Path

DATA = Path(__file__).parent / "shop"
TODAY = "2026-12-14"  # the shop's date; all orders and rules are written for this day

ORDERS = json.loads((DATA / "orders.json").read_text())
RECORDS = json.loads((DATA / "records.json").read_text())
RULES = (DATA / "rules.md").read_text()


def load(name):
    return json.loads((DATA / name).read_text())


def order_for(order_number, email):
    """An order only if it belongs to this customer (shop rule 11)."""
    order = ORDERS.get(str(order_number))
    if order is None or order["email"] != email:
        return None
    return order


def rulings(*numbers):
    """The shop owner's rulings with these numbers, as text: one ruling on each line, like the rules."""
    lines = (DATA / "owner_rulings.md").read_text().splitlines()
    return "\n".join(line for line in lines if line.startswith(tuple(f"{n}." for n in numbers)))
