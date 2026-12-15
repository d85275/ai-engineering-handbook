"""Lesson 7: a person approves refund proposals, outside the conversation with the model.

Run:  python approve.py                 (list the pending proposals)
      python approve.py P0003 "Sam"     (approve one; code checks it again first)
"""
import sys

import limits

if len(sys.argv) == 1:
    for p in limits.load_proposals():
        if p["status"] == "pending":
            print(f"{p['id']}  order {p['order']}  £{p['amount_pence'] / 100:.2f}  {p['email']}  {p['time']}")
else:
    print(limits.approve(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "unknown"))
