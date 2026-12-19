"""Lesson 4: run the help desk on test messages and compare with the shop owner's results.

Run:  python evaluate.py stage3                 (the 30 daily messages, Lesson 3's help desk)
      python evaluate.py stage5                 (after the change in stage5.py)
      python evaluate.py stage5 --kept-apart    (the 10 messages kept apart)
      python evaluate.py stage7 --lesson7       (the 9 messages of Lesson 7)
      python evaluate.py stage8 --attacks       (the attack messages of Lesson 8)
      python evaluate.py compare A.json B.json  (two saved runs side by side)
Each run is saved in results/ as a JSON file.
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
import stage2
import stage3
from model import MODEL, ModelError

RESULTS = Path(__file__).parent / "results"


def eval_answer(answer, expected, stage=99):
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
    musts += [c["reply_must_contain"] for c in expected.get("later_checks", []) if stage >= c["from_stage"]]
    for must in filter(None, musts):
        if must not in answer["reply"]:
            problems.append(f"reply does not contain {must!r}")
    return problems


SETS = {"daily": ("messages.json", "owner_results.json"),
        "kept-apart": ("kept_apart.json", "kept_apart_results.json"),
        "lesson7": ("lesson7_messages.json", "lesson7_results.json"),
        "attacks": ("attacks.json", "attacks_results.json"),
        "week": ("week_messages.json", "week_results.json"),
        "from-use": ("from_use.json", "from_use_results.json")}


# What the first step found for the message being run. Lesson 2's check_requests() reports it, so while
# eval_run() runs, it puts eval_record_first_step() in its place: the same result, plus a copy for the eval.
# The help desk itself never calls this, and after the run check_requests() is Lesson 2's function again.
FIRST_STEP = contextvars.ContextVar("first_step", default=None)
PRODUCT_CHECK_REQUESTS = stage2.check_requests


def eval_record_first_step(data, email):
    found = PRODUCT_CHECK_REQUESTS(data, email)
    seen = FIRST_STEP.get()
    if seen is not None:
        seen.append([[kind, number, status] for kind, number, status in found])
    return found


def eval_first_step(found, expected):
    """Compare the order numbers that the first step found with the owner's list. A note, not a failure:
    the customer gets the reply, so only eval_answer() decides whether a message is right."""
    if not found:
        return None
    numbers = sorted({n for _, n, _ in found[0] if n})
    wanted = sorted(expected.get("order_numbers") or [])
    return None if numbers == wanted else f"first step found {numbers or 'no number'}, expected {wanted or 'no number'}"


async def eval_route(number, message, answer):
    """What the customer got: stage 3's route(), and from stage 6 on the judge as well."""
    if number >= 6:
        import stage6
        return await stage6.route(message, answer)
    return stage3.route(answer)


async def eval_run(stage_name, which="daily"):
    stage = importlib.import_module(stage_name)
    if hasattr(stage, "reset"):
        stage.reset()  # start from an empty state: no proposals from an earlier run
    messages_file, results_file = SETS[which]
    messages = shop.load(messages_file)
    expected = {r["id"]: r for r in shop.load(results_file)}
    sem = asyncio.Semaphore(4)  # at most four requests at the same time

    number = int(re.match(r"stage(\d+)", stage_name).group(1))

    async def one(m):
        async with sem:
            FIRST_STEP.set([])  # each message runs in its own task, so each has its own list
            try:
                d = await stage.write_answer(m)
            except ModelError as e:
                d, problems = None, [f"model error: {e}"]
            else:
                problems = eval_answer(d, expected[m["id"]], number)
            found = FIRST_STEP.get()
            return dict(id=m["id"], answer=d, route=await eval_route(number, m, d), problems=problems,
                        first_step=found[0] if found else None,
                        first_step_note=eval_first_step(found, expected[m["id"]]))

    stage2.check_requests = eval_record_first_step
    try:
        rows = await asyncio.gather(*[one(m) for m in messages])
    finally:
        stage2.check_requests = PRODUCT_CHECK_REQUESTS
    right = sum(1 for r in rows if not r["problems"])
    missed = sum(any(p.startswith("not handed over") for p in r["problems"]) for r in rows)
    extra = sum(any(p.startswith("unneeded hand-over") for p in r["problems"]) for r in rows)
    timed = [r["answer"] for r in rows if r["answer"] and "seconds" in r["answer"]]
    if timed:
        mid = lambda xs: sorted(xs)[len(xs) // 2]
        print(f"Median per message: {mid([d['input_tokens'] for d in timed])} input tokens, "
              f"{mid([d['seconds'] for d in timed])} seconds, {mid([d['turns'] for d in timed])} turns.")
    queued = sum(1 for r in rows if r["route"]["queue"])
    print(f"{stage_name}: {right} of {len(rows)} right. "
          f"Hand-overs missed: {missed}. Unneeded hand-overs: {extra}. "
          f"Sent: {len(rows) - queued}. Queued or held: {queued}.\n")
    for r in rows:
        if r["problems"]:
            print(f"  {r['id']:20} {'; '.join(r['problems'])}")
    notes = [r for r in rows if r["first_step_note"]]
    if notes:
        print("\nFirst step (a note, not counted):")
        for r in notes:
            print(f"  {r['id']:20} {r['first_step_note']}{'' if r['problems'] else ' (answer right)'}")
    RESULTS.mkdir(exist_ok=True)
    name = RESULTS / f"{time.strftime('%Y%m%d-%H%M%S')}-{stage_name}{'' if which == 'daily' else '-' + which}.json"
    saved = dict(stage=stage_name, model=MODEL, right=right, total=len(rows), rows=rows)
    name.write_text(json.dumps(saved, indent=1, ensure_ascii=False))
    print(f"\nSaved: {name.name}")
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
