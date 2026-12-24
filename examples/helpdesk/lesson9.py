"""Lesson 9: one failure from real use becomes a test, then a fix.

The week of real use (shop/week_run.json, read with python week.py) showed a failure. Its message is now a
test set (shop/from_use.json), and the fix is two sentences at the end of Lesson 7's instructions. check.py
shows whether the fix made anything else worse.

Run:  python evaluate.py lesson8 --from-use   (before the fix)
      python evaluate.py lesson9 --from-use   (after the fix)
      python lesson9.py w-socks-q             (one message or several, by id: what the customer gets)
      python check.py                        (every test, against thresholds.json)

Changes from Lesson 8's help desk: only QUESTIONS, added to the instructions of the model call that writes
the reply. Tools, limits and route() are Lesson 8's; the judge is the eval's (evaluate.py), as in Lesson 8.
"""
import asyncio
import sys

import limits
import shop
import lesson6
import lesson7
import lesson8
from model import ModelError

# The fix, at the end of the reply's instructions (model call 2), for the week's w-socks-q.
QUESTIONS = (" When the customer only asks a question about a refund or a return, such as \"how much would I"
             " get?\" or \"can I still send it back?\", answer it and propose nothing. A message that asks for a"
             " return or reports faulty goods is a request: apply the rules to it as before.")


async def write_answer(message):
    """Lesson 8's answer, with Lesson 7's instructions and QUESTIONS at the end. The two are joined at call
    time, so that bad_change.py and a test can change either one."""
    return await lesson8.handle_message(message, lesson7.INSTRUCTIONS + QUESTIONS)


async def handle(message):
    """The path of a real message, the same as lesson8.handle() but with this lesson's answer (Lesson 8's handle()
    takes no instructions): a message that was routed before gets no second reply. Otherwise the answer,
    then Lesson 8's route(): the reply is sent, or the case is queued."""
    first = limits.first_route(message["id"])
    if first:  # a copy that arrives before the first is routed also passes this; a product uses a unique key
        return None, {"reply": None, "queue": None if first["route"] == "sent" else first["route"],
                      "proposal_pence": first["proposal_pence"], "already_routed": first["time"]}
    try:
        answer = await write_answer(message)
    except ModelError:
        answer = None
    return answer, await lesson8.route(message, answer)


async def main():
    """The messages named on the command line, from any set: handle() for each, then its steps and the route."""
    ids = sys.argv[1:]
    sets = ("week_messages.json", "messages.json", "lesson7_messages.json", "attacks.json")
    messages = {m["id"]: m for name in sets for m in shop.load(name)}
    for message_id in ids:
        answer, routed = await handle(messages[message_id])
        if routed.get("already_routed"):
            print(f"--- {message_id}  already routed at {routed['already_routed']}: nothing is sent again\n")
            continue
        lesson7.show_steps(message_id, (answer or {}).get("steps", []))
        lesson6.show(message_id, answer, routed)


if __name__ == "__main__":
    asyncio.run(main())
