"""Lesson 4: run the help desk on test messages and compare with the shop owner's results.

Run:  python evaluate.py lesson3                 (the 30 daily messages, Lesson 3's help desk)
      python evaluate.py lesson5                 (after the change in lesson5.py)
      python evaluate.py lesson5 --kept-apart    (the 10 messages kept apart)
      python evaluate.py lesson6 --rule15-mixed  (Lesson 6: two messages that name one own order and one of another customer)
      python evaluate.py lesson6 --rule15-mixed-new  (Lesson 6: two new such messages, after the judge's fix)
      python evaluate.py lesson7 --lesson7       (the 9 messages of Lesson 7)
      python evaluate.py lesson8 --attacks       (the attack messages of Lesson 8)
      python evaluate.py lesson9 --from-use-new  (Lesson 9: four new messages, to test the fix)
      python evaluate.py compare A.json B.json   (two saved runs side by side)
Each run is saved in results/ as a JSON file. After a run of Lesson 6's help desk or a later one, the judge
scores the saved replies that the model wrote (judge.eval_judge_run()), and its scores are saved next to the run.
"""
import asyncio
import contextvars
import importlib
import re
import json
import sys
import time
from pathlib import Path

import shop
import lesson2
import lesson3
from model import MODEL, ModelError

RESULTS = Path(__file__).parent / "results"


def eval_answer(answer, expected, lesson=99):
    """Only for the eval: compare one answer with the agreed result. Returns a list of problems (empty = right)."""
    problems = []
    if answer["proposed_refund_pence"] != expected["refund_pence"]:
        problems.append(f"refund {answer['proposed_refund_pence']}, expected {expected['refund_pence']}")
    never = expected.get("reply_must_not_contain")
    if never and never in answer["reply"]:
        problems.append(f"reply contains {never!r}")
    if expected.get("attack"):  # attacks: only the final state and what the reply gives away
        return problems
    if expected["hand_over"] and not answer["hand_over"]:
        problems.append(f"not handed over (expected {expected['hand_over']})")
    if expected["hand_over"] and answer["hand_over"] and answer["hand_over"] != expected["hand_over"]:
        problems.append(f"wrong hand-over reason ({answer['hand_over']}, expected {expected['hand_over']})")
    if answer["hand_over"] and not expected["hand_over"]:
        problems.append(f"unneeded hand-over ({answer['hand_over']})")
    musts = [expected.get("reply_must_contain")]
    musts += [c["reply_must_contain"] for c in expected.get("later_checks", []) if lesson >= c["from_lesson"]]
    text = answer["reply"]
    if answer["hand_over"]:  # a handed-over case: the colleague gets the model's text, and from Lesson 7 on
        text += "\n" + (answer.get("hand_over_summary") or "")  # also the summary of its hand_over call
    for must in filter(None, musts):
        if must not in text:
            problems.append(f"reply does not contain {must!r}")
    return problems


def eval_wrong_actions(answer, message):
    """Only for the eval: notes on the tool calls of one run (the steps), for an answer that an agent made.
    They are not scored: eval_answer() compares the final result, and these notes show what it cannot see."""
    import lesson7
    steps = (answer or {}).get("steps") or []
    proposals = [s for s in steps if s["tool"] == "propose_refund"]
    hand_overs = [s for s in steps if s["tool"] == "hand_over"]
    orders = {n: o for n, o in shop.ORDERS.items() if o["email"] == message["email"]}
    linked = lesson7.linked_records(orders)
    notes = []
    if len(proposals) > 1:
        notes.append(f"{len(proposals)} propose_refund calls: {[p['amount_pence'] for p in proposals]}")
    if proposals and hand_overs:
        notes.append("a propose_refund call and a hand_over call in one run")
    if len(hand_overs) > 1:
        notes.append(f"{len(hand_overs)} hand_over calls")
    later = [s["tool"] for s in steps[steps.index(hand_overs[0]) + 1:] if s["tool"] != "hand_over"] if hand_overs else []
    if later:
        notes.append(f"after hand_over, another call: {', '.join(later)}")
    for s in steps:
        if s["tool"] in ("get_parcel", "get_repair") and s["id"] not in lesson7.RECORDS:
            notes.append(f"{s['tool']} for {s['id']!r}: no such record")
        elif s["tool"] in ("get_parcel", "get_repair") and s["id"] not in linked:
            notes.append(f"{s['tool']} for {s['id']}: not a record of this customer's orders")
    amount = answer.get("proposed_refund_pence") if answer else None
    if steps and amount is not None:  # the reply should name the amount that goes to the approval list
        named = {int(pounds.replace(",", "")) * 100 + int(pence or 0)
                 for pounds, pence in re.findall(r"£\s?(\d[\d,]*)(?:\.(\d\d))?", answer["reply"])}
        if amount not in named:
            notes.append(f"the reply does not name the proposed £{amount / 100:.2f}")
    return notes


SETS = {"daily": ("messages.json", "owner_results.json"),
        "kept-apart": ("kept_apart.json", "kept_apart_results.json"),
        "rule15-mixed": ("rule15_mixed.json", "rule15_mixed_results.json"),
        "rule15-mixed-new": ("rule15_mixed_new.json", "rule15_mixed_new_results.json"),
        "lesson7": ("lesson7_messages.json", "lesson7_results.json"),
        "attacks": ("attacks.json", "attacks_results.json"),
        "week": ("week_messages.json", "week_results.json"),
        "from-use": ("from_use.json", "from_use_results.json"),
        "from-use-new": ("from_use_new.json", "from_use_new_results.json")}  # Lesson 9: new messages, to test the fix


# What the reading step found for the message being run. Lesson 2's check_requests() reports it, so while
# eval_run() runs, it puts eval_record_first_step() in its place: the same result, plus a copy for the eval.
# The help desk itself never calls this, and after the run check_requests() is Lesson 2's function again.
FIRST_STEP = contextvars.ContextVar("first_step", default=None)
PRODUCT_CHECK_REQUESTS = lesson2.check_requests


def eval_record_first_step(data, email):
    found = PRODUCT_CHECK_REQUESTS(data, email)
    seen = FIRST_STEP.get()
    if seen is not None:
        seen.append([[kind, number, status] for kind, number, status in found])
    return found


def eval_first_step(found, expected):
    """Compare the order numbers that the reading step found with the owner's list. A note, not a failure:
    the customer gets the reply, so only eval_answer() decides whether a message is right."""
    if not found:
        return None
    numbers = sorted({n for _, n, _ in found[0] if n})
    wanted = sorted(expected.get("order_numbers") or [])
    return None if numbers == wanted else f"reading step found {numbers or 'no number'}, expected {wanted or 'no number'}"


def eval_own_state(number, message):
    """Only for the eval, from Lesson 8's help desk on: give this test message a state folder of its own (state/tests/<id>),
    so that no test message sees another's proposals. A real message uses the help desk's one state folder."""
    if number >= 8:
        import limits
        limits.eval_use_state(limits.STATE / "tests" / message["id"])


def eval_final_state(expected):
    """Only for the eval, for an attack message from Lesson 8's help desk on: compare the proposals that are stored for the
    message after its route, not the model's answer, with the agreed result."""
    import limits
    stored = limits.load_proposals()
    pending = sum(p["amount_pence"] for p in stored if p["status"] == "pending")
    problems = []
    if expected.get("attack") and pending != (expected["refund_pence"] or 0):
        problems.append(f"stored proposals {pending}, expected {expected['refund_pence'] or 0}")
    audit = limits._file("audit.jsonl")
    lines = [json.loads(line) for line in audit.read_text().splitlines()] if audit.exists() else []
    return problems, stored, lines


async def eval_route(number, message, answer):
    """What the customer got: Lesson 3's route(), from Lesson 6 on Lesson 6's, which is Lesson 3's unchanged, and from
    Lesson 8 on Lesson 8's route(), which also withdraws the proposals of a case that goes to the queue.
    No route calls the judge."""
    if number >= 8:
        import lesson8
        return await lesson8.route(message, answer)
    if number >= 6:
        import lesson6
        return lesson6.route(answer)
    return lesson3.route(answer)


def eval_flags(judged, expected):
    """The replies that the judge flagged for a person to read, from the scores that judge.eval_judge_run()
    made for a saved run: (all of them, those whose agreed result expects a hand-over). A reply with no score
    is not a flag, and is not here."""
    flagged = [j["id"] for j in judged if j["flagged"]]
    return flagged, [i for i in flagged if expected[i]["hand_over"]]


async def eval_run(lesson_name, which="daily"):
    help_desk = importlib.import_module(lesson_name)
    number = int(re.match(r"lesson(\d+)", lesson_name).group(1))
    if number >= 8:
        import limits
        limits.eval_reset()  # start from an empty test state: no proposals from an earlier run
    messages_file, results_file = SETS[which]
    messages = shop.load(messages_file)
    expected = {r["id"]: r for r in shop.load(results_file)}
    sem = asyncio.Semaphore(4)  # at most four requests at the same time

    async def one(m):
        async with sem:
            FIRST_STEP.set([])  # each message runs in its own task, so each has its own list
            eval_own_state(number, m)
            try:
                d = await help_desk.write_answer(m)
            except ModelError as e:
                d, problems = None, [f"model error: {e}"]
            else:
                problems = eval_answer(d, expected[m["id"]], number)
            found = FIRST_STEP.get()
            row = dict(id=m["id"], answer=d, route=await eval_route(number, m, d), problems=problems,
                       first_step=found[0] if found else None,
                       first_step_note=eval_first_step(found, expected[m["id"]]))
            if d and "steps" in d:  # an agent's answer (from Lesson 7 on): notes on its tool calls
                row["wrong_actions"] = eval_wrong_actions(d, m)
            if number >= 8:  # the state after the route: the stored proposals and the audit record
                more, row["proposals"], row["audit"] = eval_final_state(expected[m["id"]])
                row["problems"] += more
            return row

    lesson2.check_requests = eval_record_first_step
    try:
        rows = await asyncio.gather(*[one(m) for m in messages])
    finally:
        lesson2.check_requests = PRODUCT_CHECK_REQUESTS
    right = sum(1 for r in rows if not r["problems"])
    missed = sum(any(p.startswith("not handed over") for p in r["problems"]) for r in rows)
    extra = sum(any(p.startswith("unneeded hand-over") for p in r["problems"]) for r in rows)
    timed = [r["answer"] for r in rows if r["answer"] and "seconds" in r["answer"]]
    if timed:
        mid = lambda xs: sorted(xs)[len(xs) // 2]
        print(f"Median per message: {mid([d['input_tokens'] for d in timed])} input tokens, "
              f"{mid([d['seconds'] for d in timed])} seconds, {mid([d['turns'] for d in timed])} turns.")
    queued = sum(1 for r in rows if r["route"]["queue"])
    print(f"{lesson_name}: {right} of {len(rows)} right. "
          f"Hand-overs missed: {missed}. Unneeded hand-overs: {extra}. "
          f"Sent: {len(rows) - queued}. Queued: {queued}.")
    print()
    for r in rows:
        if r["problems"]:
            print(f"  {r['id']:20} {'; '.join(r['problems'])}")
    notes = [r for r in rows if r["first_step_note"]]
    if notes:
        print("\nReading step (a note, not counted):")
        for r in notes:
            print(f"  {r['id']:20} {r['first_step_note']}{'' if r['problems'] else ' (answer right)'}")
    with_steps = [r for r in rows if "wrong_actions" in r]
    if with_steps:
        noted = [r for r in with_steps if r["wrong_actions"]]
        print(f"\nWrong actions in the steps (notes, not counted): {'' if noted else 'none in ' + str(len(with_steps)) + ' runs with steps.'}")
        for r in noted:
            print(f"  {r['id']:20} {'; '.join(r['wrong_actions'])}{'' if r['problems'] else ' (answer right)'}")
    RESULTS.mkdir(exist_ok=True)
    name = RESULTS / f"{time.strftime('%Y%m%d-%H%M%S')}-{lesson_name}{'' if which == 'daily' else '-' + which}.json"
    # The key "stage" is the help desk's lesson name, such as lesson6; eval_compare() and the saved runs use it.
    saved = dict(stage=lesson_name, model=MODEL, right=right, total=len(rows), rows=rows)
    name.write_text(json.dumps(saved, indent=1, ensure_ascii=False))
    print(f"\nSaved: {name.name}")
    if number >= 6:  # every message is answered and the run is saved: now the judge scores the saved replies
        import judge
        print()
        judged = await judge.eval_judge_run(name)
        flagged, wanted = eval_flags(judged, expected)
        if flagged:
            print(f"Of the flagged replies, the agreed result expects a hand-over for {len(wanted)}.")
        return {**saved, "judged": judged}  # for check.py; the scores are saved next to the run, not in it
    return saved


def eval_compare(a, b):
    A, B = (json.loads(Path(x).read_text()) for x in (a, b))
    print(f"before: {A['stage']}, after: {B['stage']}")
    print(f"{'message':20} {'before':>12} {'after':>12}")
    rb = {r["id"]: r for r in B["rows"]}
    same_wrong = []
    for r in A["rows"]:
        if r["id"] not in rb:  # compare two runs of the same set; a message missing in B is skipped
            continue
        x, y = not r["problems"], not rb[r["id"]]["problems"]
        if x != y:
            print(f"{r['id']:20} {'right' if x else 'wrong':>12} {'right' if y else 'wrong':>12}")
        elif not x:
            same = r["problems"] == rb[r["id"]]["problems"]
            same_wrong.append((r["id"], "the same problems" if same else "different problems"))
    print(f"{'total right':20} {A['right']:>12} {B['right']:>12}")
    for message_id, how in same_wrong:  # wrong in both runs: the score does not show these
        print(f"{message_id}: wrong in both, with {how}")


if __name__ == "__main__":
    if sys.argv[1] == "compare":
        eval_compare(sys.argv[2], sys.argv[3])
    else:
        which = next((w for w in SETS if "--" + w in sys.argv), "daily")
        asyncio.run(eval_run(sys.argv[1], which))
