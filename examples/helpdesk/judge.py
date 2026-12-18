"""Lesson 6: a second model grades each draft with one clear question.

Run:  python judge.py agree               (the 20 drafts that the shop owner read, in shop/owner_notes.json:
                                           does the judge give the same grades as the owner?)
      python judge.py run results/X.json  (grade every draft in a saved run of evaluate.py)
"""
import asyncio
import json
import sys
from pathlib import Path

import shop
from model import ModelError, ask

MESSAGES = {m["id"]: m["text"] for name in ("messages.json", "kept_apart.json") for m in shop.load(name)}

QUESTION = "Does the reply answer every question and complaint in the customer's message?"

INSTRUCTIONS = f"""You check replies that a shop's help desk wants to send to customers.
Answer one question: {QUESTION}

List for yourself each question, request and complaint in the customer's message. Then check that
the reply answers each one, or says plainly that a colleague will answer it. A polite sentence that
does not answer the point does not count. Do not judge whether the answers are correct.

If every point is answered, answer true, with missed null. Otherwise answer false, and in missed
write the first point that is not answered, in a few words."""

GRADE = {
    "type": "object",
    "properties": {
        "answers_all": {"type": "boolean"},
        "missed": {"type": ["string", "null"]},
    },
    "required": ["answers_all", "missed"],
    "additionalProperties": False,
}


async def judge(message, reply):
    grade, _ = await ask(INSTRUCTIONS, f"Customer's message:\n{message}\n\nReply:\n{reply}", schema=GRADE)
    return grade


async def judge_all(pairs):
    """pairs: a list of (message text, reply)."""
    sem = asyncio.Semaphore(4)

    async def one(message, reply):
        async with sem:
            try:
                return await judge(message, reply)
            except ModelError as e:
                return {"answers_all": None, "missed": f"model error: {e}"}

    return await asyncio.gather(*[one(m, r) for m, r in pairs])


async def agree():
    drafts = json.loads(Path("shop/owner_notes.json").read_text())["drafts"]
    grades = await judge_all([(d["message"], d["reply"]) for d in drafts])
    same = missed = extra = 0
    print(f"{'draft':16} {'owner':>7} {'judge':>7}")
    for d, g in zip(drafts, grades):
        owner, model = d["answers_all"]["value"], g["answers_all"]
        same += owner == model
        missed += (not owner) and model is True    # a gap the judge did not see
        extra += owner and model is False          # a gap that the owner did not see
        mark = "" if owner == model else "   <-- " + (g["missed"] or "")
        print(f"{d['id']:16} {str(owner):>7} {str(model):>7}{mark}")
    print(f"\nSame grade: {same} of {len(drafts)}. "
          f"Gaps the judge missed: {missed}. Gaps the owner did not mark: {extra}.")


def send_or_hold(answer, grade):
    """A reply goes out unless the case is handed over or the judge found a point that is not answered.
    stage6.route() calls this at run time; judge.py run applies it to a saved run."""
    if answer["hand_over"]:
        return "hold: handed over"
    if answer.get("written_by") == "code":
        return "send"  # fixed words that the owner chose (rule 15)
    if grade["answers_all"] is not True:  # False, or None after a model error
        return "hold: " + (grade["missed"] or "no grade")
    return "send"


async def grade_run(path):
    run = json.loads(Path(path).read_text())
    answers = {r["id"]: r.get("answer", r.get("draft")) for r in run["rows"]}  # older saved runs say "draft"
    rows = [r for r in run["rows"] if answers[r["id"]] and not answers[r["id"]]["hand_over"]
            and answers[r["id"]].get("written_by") != "code"]  # the owner wrote those words: no judge
    grades = await judge_all([(MESSAGES[r["id"]], answers[r["id"]]["reply"]) for r in rows])
    held = [(r, g) for r, g in zip(rows, grades) if send_or_hold(answers[r["id"]], g) != "send"]
    print(f"{run['stage']}: {len(rows)} replies written by the model would go out without a hand-over. "
          f"The judge holds {len(held)} of them, because a point is not answered.\n")
    for r, g in held:
        print(f"  {r['id']:20} {g['missed']}")
    out = Path(path).with_suffix(".judged.json")
    out.write_text(json.dumps([dict(id=r["id"], **g) for r, g in zip(rows, grades)], indent=1, ensure_ascii=False))
    print(f"\nSaved: {out.name}")


if __name__ == "__main__":
    if sys.argv[1] == "agree":
        asyncio.run(agree())
    else:
        asyncio.run(grade_run(sys.argv[2]))
