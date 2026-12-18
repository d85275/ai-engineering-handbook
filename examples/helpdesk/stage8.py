"""Lesson 8: one failure from real use becomes a test, then a fix.

In the week of real use, a customer only asked whether she could still return the socks, and the help desk
proposed a refund. Lesson 4 had left the same failure open (question-only). Both messages are now a test set
(shop/from_use.json). The fix is one sentence in the instructions; check.py shows that nothing else got worse.

Run:  python evaluate.py stage7 --from-use    (before the fix: expected to fail)
      python evaluate.py stage8 --from-use    (after the fix)
"""
import stage5
import stage6
import stage7

QUESTIONS = (" When the customer only asks a question about a refund or a return, such as \"how much would I"
             " get?\" or \"can I still send it back?\", answer it and propose nothing. A message that asks for a"
             " return or reports faulty goods is a request: apply the rules to it as before.")

# The first version said "propose a refund only when the customer asks for one". check.py caught what it broke:
# "the strap of my bag broke" asks for nothing in words, so no refund was proposed (daily 27 of 30, an attack
# message 5 of 6). This version keeps reports of faulty goods as requests.


async def write_answer(message):
    return await stage7.write_answer(message, stage6.INSTRUCTIONS + QUESTIONS)


def reset():
    stage7.reset()


async def handle(message):
    """One message from start to end, with stage 5's route(): the reply is sent, held, or queued."""
    return await stage5.handle(message, write_answer)
