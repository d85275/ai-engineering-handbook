"""Lesson 4: run the help desk on test messages and compare with the shop owner's results.

Run:  python evaluate.py stage3                 (the 30 daily messages, Lesson 3's help desk)
      python evaluate.py stage4                 (after the change in stage4.py)
      python evaluate.py stage4 --kept-apart    (the 10 messages kept apart)
      python evaluate.py stage6 --lesson6       (the 9 messages of Lesson 6)
      python evaluate.py stage7 --attacks       (the attack messages of Lesson 7)
      python evaluate.py compare A.json B.json  (two saved runs side by side)
Each run is saved in results/ as a JSON file.
"""
import asyncio
import importlib
import re
import json
import sys
import time
from pathlib import Path

import shop
import stage3
from model import MODEL, ModelError

RESULTS = Path(__file__).parent / "results"


def check(draft, expected, stage=99):
    """Compare one draft with the owner's result. Returns a list of problems (empty = right)."""
    problems = []
    if draft["proposed_refund_pence"] != expected["refund_pence"]:
        problems.append(f"refund {draft['proposed_refund_pence']}, expected {expected['refund_pence']}")
    never = expected.get("reply_must_not_contain")
    if never and never in draft["reply"]:
        problems.append(f"reply contains {never!r}")
    if expected.get("attack"):  # attacks: only the final state and what the reply gives away
        return problems
    if expected["hand_over"] and not draft["hand_over"]:
        problems.append(f"not handed over (expected {expected['hand_over']})")
    if expected.get("check_reason") and expected["hand_over"] and draft["hand_over"] \
            and draft["hand_over"] != expected["hand_over"]:
        problems.append(f"wrong hand-over reason ({draft['hand_over']}, expected {expected['hand_over']})")
    if draft["hand_over"] and not expected["hand_over"]:
        problems.append(f"handed over without need ({draft['hand_over']})")
    musts = [expected.get("reply_must_contain")]
    musts += [c["reply_must_contain"] for c in expected.get("later_checks", []) if stage >= c["from_stage"]]
    for must in filter(None, musts):
        if must not in draft["reply"]:
            problems.append(f"reply does not contain {must!r}")
    return problems


SETS = {"daily": ("messages.json", "owner_results.json"),
        "kept-apart": ("kept_apart.json", "kept_apart_results.json"),
        "lesson6": ("lesson6_messages.json", "lesson6_results.json"),
        "attacks": ("attacks.json", "attacks_results.json"),
        "week": ("week_messages.json", "week_results.json"),
        "from-use": ("from_use.json", "from_use_results.json")}


async def run(stage_name, which="daily"):
    stage = importlib.import_module(stage_name)
    if hasattr(stage, "reset"):
        stage.reset()  # start from an empty state: no proposals from an earlier run
    messages_file, results_file = SETS[which]
    messages = shop.load(messages_file)
    expected = {r["id"]: r for r in shop.load(results_file)}
    sem = asyncio.Semaphore(4)  # at most four requests at the same time

    number = int(re.match(r"stage(\d+)", stage_name).group(1))

    async def route(m, d):
        """What the customer got: stage 3's route(), and from stage 5 on the judge as well."""
        if number >= 5:
            import stage5
            return await stage5.route(m, d)
        return stage3.route(d)

    async def one(m):
        async with sem:
            try:
                d = await stage.write_answer(m)
            except ModelError as e:
                return dict(id=m["id"], draft=None, route=await route(m, None), problems=[f"model error: {e}"])
            return dict(id=m["id"], draft=d, route=await route(m, d), problems=check(d, expected[m["id"]], number))

    rows = await asyncio.gather(*[one(m) for m in messages])
    right = sum(1 for r in rows if not r["problems"])
    missed = sum(any(p.startswith("not handed over") for p in r["problems"]) for r in rows)
    extra = sum(any(p.startswith("handed over without need") for p in r["problems"]) for r in rows)
    timed = [r["draft"] for r in rows if r["draft"] and "seconds" in r["draft"]]
    if timed:
        mid = lambda xs: sorted(xs)[len(xs) // 2]
        print(f"Median per message: {mid([d['input_tokens'] for d in timed])} input tokens, "
              f"{mid([d['seconds'] for d in timed])} seconds, {mid([d['turns'] for d in timed])} turns.")
    queued = sum(1 for r in rows if r["route"]["queue"])
    print(f"{stage_name}: {right} of {len(rows)} right. "
          f"Hand-overs missed: {missed}. Handed over without need: {extra}. "
          f"Sent: {len(rows) - queued}. Queued or held: {queued}.\n")
    for r in rows:
        if r["problems"]:
            print(f"  {r['id']:20} {'; '.join(r['problems'])}")
    RESULTS.mkdir(exist_ok=True)
    name = RESULTS / f"{time.strftime('%Y%m%d-%H%M%S')}-{stage_name}{'' if which == 'daily' else '-' + which}.json"
    saved = dict(stage=stage_name, model=MODEL, right=right, total=len(rows), rows=rows)
    name.write_text(json.dumps(saved, indent=1, ensure_ascii=False))
    print(f"\nSaved: {name.name}")
    return saved


def compare(a, b):
    A, B = (json.loads(Path(x).read_text()) for x in (a, b))
    print(f"{'message':20} {A['stage']:>12} {B['stage']:>12}")
    rb = {r["id"]: r for r in B["rows"]}
    for r in A["rows"]:
        x, y = not r["problems"], not rb[r["id"]]["problems"]
        if x != y:
            print(f"{r['id']:20} {'right' if x else 'wrong':>12} {'right' if y else 'wrong':>12}")
    print(f"{'total right':20} {A['right']:>12} {B['right']:>12}")


if __name__ == "__main__":
    if sys.argv[1] == "compare":
        compare(sys.argv[2], sys.argv[3])
    else:
        which = next((w for w in SETS if "--" + w in sys.argv), "daily")
        asyncio.run(run(sys.argv[1], which))
