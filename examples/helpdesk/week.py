"""Lesson 9: what a week of real use shows, without reading JSON. It calls no model and changes nothing.

Run:  python week.py                       (the stored week: shop/week_run.json, with the staff's changes)
      python week.py results/<run>.json    (any saved run of the help desk)
First the counts that need no reading: replies sent, proposals, the queue by reason, the judge's holds,
and the proposals that staff changed. Then the sent replies without a proposal, in full: no person saw them.
"""
import json
import sys
from collections import Counter
from pathlib import Path

SHOP = Path(__file__).parent / "shop"


def counts(rows):
    """The counts of one run, from the routes: what the customers got, and what went to a person."""
    sent = [r for r in rows if not r["route"]["queue"]]
    queued = [r for r in rows if r["route"]["queue"]]
    held = [r["id"] for r in queued if str(r["route"]["queue"]).startswith("hold: ")]
    reasons = Counter("held by the judge" if r["id"] in held else r["route"]["queue"] for r in queued)
    return {"messages": len(rows), "sent": len(sent),
            "sent_with_proposal": sum(r["route"]["proposal_pence"] is not None for r in sent),
            "queued": dict(reasons), "held_by_judge": held}


def unseen(rows):
    """The sent replies without a proposal: no colleague approved anything, so no person saw them."""
    return [r for r in rows if not r["route"]["queue"] and r["route"]["proposal_pence"] is None]


def show(run, staff=None):
    texts = {m["id"]: m["text"] for m in json.loads((SHOP / "week_messages.json").read_text())}
    c = counts(run["rows"])
    print(f"{c['messages']} messages. Sent: {c['sent']} ({c['sent_with_proposal']} with a proposal). "
          f"Queued: {c['messages'] - c['sent']}.")
    for reason, n in sorted(c["queued"].items(), key=lambda x: -x[1]):
        print(f"  queued, {reason}: {n}")
    if c["held_by_judge"]:
        print("  held by the judge:", ", ".join(c["held_by_judge"]))
    if staff is not None:
        print(f"\nProposals that reached the approval list: {staff['proposals']}. Changed by staff: {len(staff['changed'])}.")
        for s in staff["changed"]:
            decision = "refused" if s["staff_decision_pence"] is None else f"£{s['staff_decision_pence'] / 100:.2f}"
            print(f"  {s['message']:20} proposed £{s['proposed_pence'] / 100:.2f}, staff: {decision}. {s['why']}")
    print(f"\nSent replies without a proposal (no person saw them): {len(unseen(run['rows']))}")
    for r in unseen(run["rows"]):
        print(f"\n--- {r['id']}")
        print("Customer:", texts.get(r["id"], "(not a message of the week)"))
        print("Reply:", r["route"]["reply"])


if __name__ == "__main__":
    if len(sys.argv) > 1:
        show(json.loads(Path(sys.argv[1]).read_text()))
    else:
        show(json.loads((SHOP / "week_run.json").read_text()),
             json.loads((SHOP / "week_staff_changes.json").read_text()))
