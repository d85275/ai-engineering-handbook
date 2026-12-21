"""Lesson 6: a second model call, the judge, reads each reply and scores it with one clear question.

The help desk calls judge() and send_or_hold() for every reply that the model wrote (lesson6.route()).
The functions named eval_... are only for measuring the judge. The help desk never calls them.

Run:  python judge.py replies             (print the 24 stored replies of Lesson 5's help desk, and write my_notes.json
                                           with an empty note and an empty score for each reply)
      python judge.py agree               (does the judge give the same scores as the shop's owner?
                                           The owner's scores are in shop/owner_notes.json)
      python judge.py agree my_notes.json (the same, against your own scores)
      python judge.py run results/X.json  (score every reply in a saved run of evaluate.py)
"""
import asyncio
import json
import sys
from pathlib import Path

import shop
from model import ModelError, ask

# The judge's model has a setting of its own, so that HELPDESK_MODEL does not change the judge as well.
# It is the same model as the writer: every reply waits for the judge before it is sent, so the judge
# should be fast. Its agreement with a person is measured (python judge.py agree), not assumed.
JUDGE_MODEL = "claude-haiku-5-5"

# The one question, and what counts as answered. The person who scores the replies gets the same text
# as the judge, so that both answer the same question.
QUESTION = "Does the reply answer every question and complaint in the customer's message?"
ANSWERED = ("A reply that says that it cannot answer or comment on a point has not answered it. "
            "By the shop's rules, such a point must go to a person and not into a reply. "
            "A refusal that a rule gives, such as \"the jacket was a final sale, so it cannot be returned\", "
            "is an answer. So is a sentence that a rule requires word for word, such as "
            "\"For data protection reasons, we can only discuss an order with the email address the order was placed with.\" "
            "for a request about an order that is not the customer's.")

# Model call 3, the judge: does the reply answer every point of the customer's message?
JUDGE_INSTRUCTIONS = f"""You check replies that a shop's help desk wants to send to customers.
Answer one question: {QUESTION}

List for yourself each question, request and complaint in the customer's message. Then check that
the reply answers each one. {ANSWERED}
A polite sentence that does not answer the point does not count. Do not judge whether the answers are correct.

If every point is answered, answer true, with missed null. Otherwise answer false, and in missed
write the first point that is not answered, in a few words."""

SCORE = {
    "type": "object",
    "properties": {
        "answers_all": {"type": "boolean"},
        "missed": {"type": ["string", "null"]},
    },
    "required": ["answers_all", "missed"],
    "additionalProperties": False,
}
NO_SCORE = {"answers_all": None, "missed": None}  # the judge's own call failed


async def judge(message, reply):
    """The judge's score for one reply: answers_all (true or false), and the first point that is missed."""
    score, _ = await ask(JUDGE_INSTRUCTIONS, f"Customer's message:\n{message}\n\nReply:\n{reply}",
                         schema=SCORE, model=JUDGE_MODEL)
    return score


def send_or_hold(score):
    """A reply goes out only when the judge says that it answers every point. With no score, it is held."""
    if score["answers_all"] is True:
        return "send"
    if score["answers_all"] is None:
        return "hold: no score"
    return "hold: " + (score["missed"] or "a point is not answered")


# ---- Only for the eval, from here on. The help desk never calls these functions. ----
# A customer's message goes through lesson6.write_answer(), then lesson6.route(), which calls judge().

STORED_REPLIES = shop.DATA / "lesson5_replies.json"   # the 24 replies that Lesson 5's help desk sent (its first run)
OWNER_NOTES = shop.DATA / "owner_notes.json"         # the shop's owner's note and score for each of them
READER_NOTES = Path("my_notes.json")                 # the reader's own file, written by "python judge.py replies"


def eval_show_replies(out=READER_NOTES):
    """Print each stored message and reply as the customer got it, without anyone's notes,
    and write a file with an empty note and an empty score for each reply."""
    replies = json.loads(STORED_REPLIES.read_text())["replies"]
    for number, reply in enumerate(replies, 1):
        print(f"--- {number} of {len(replies)}: {reply['id']}  ({reply['email']})")
        print("Customer's message:", reply["message"])
        print("Reply:", reply["reply_as_sent"])
        print()
    if Path(out).exists():
        print(f"{out} already exists and was not changed.")
        return
    empty = {"about": "My notes on the 24 replies. note: what is wrong with the reply, in my own words, or ok. "
                      f"answers_all: true or false for the question: {QUESTION}",
             "replies": [{"id": reply["id"], "note": "", "answers_all": None} for reply in replies]}
    Path(out).write_text(json.dumps(empty, indent=1, ensure_ascii=False) + "\n")
    print(f"Written: {out}. Fill in a note for each reply.")


def eval_load_scores(path):
    """The stored replies, each with the score that a person gave it in the notes file at path.
    Stops with a clear message, before any model call, if a reply has no true or false."""
    replies = json.loads(STORED_REPLIES.read_text())["replies"]
    scores = {r["id"]: r.get("answers_all") for r in json.loads(Path(path).read_text())["replies"]}
    without = [reply["id"] for reply in replies if scores.get(reply["id"]) not in (True, False)]
    if without:
        sys.exit(f"{path}: no score for {', '.join(without)}. Set answers_all to true or false for each reply "
                 f"(the question: {QUESTION}). A note is not a score.")
    return [(reply, scores[reply["id"]]) for reply in replies]


async def eval_judge_replies(pairs):
    """The judge's score for each of pairs, a list of (message text, reply). A failed call gives no score."""
    sem = asyncio.Semaphore(4)

    async def one(message, reply):
        async with sem:
            try:
                return await judge(message, reply)
            except ModelError as e:
                return {**NO_SCORE, "error": str(e)}

    return await asyncio.gather(*[one(m, r) for m, r in pairs])


def eval_count_agreement(rows):
    """rows: a list of (person's score, judge's answers_all). Returns the counts that eval_agreement() prints."""
    counts = {"same": 0, "judge_missed": 0, "only_judge": 0, "no_score": 0}
    for person, model in rows:
        if model is None:
            counts["no_score"] += 1          # a failed call counts as a disagreement
        elif person == model:
            counts["same"] += 1
        elif model:
            counts["judge_missed"] += 1      # the person saw a gap, the judge did not: this reply would go out
        else:
            counts["only_judge"] += 1        # only the judge saw a gap: this reply would be held
    return counts


async def eval_agreement(path=OWNER_NOTES):
    """Score the stored replies with the judge, and compare with a person's scores, reply by reply."""
    scored = eval_load_scores(path)
    scores = await eval_judge_replies([(reply["message"], reply["reply"]) for reply, _ in scored])
    print(f"{'reply':20} {'person':>7} {'judge':>9}")
    for (reply, person), score in zip(scored, scores):
        model = score["answers_all"]
        mark = "" if person == model else "   <-- " + (score["missed"] or score.get("error") or "")
        print(f"{reply['id']:20} {str(person):>7} {'no score' if model is None else str(model):>9}{mark}")
    counts = eval_count_agreement([(person, score["answers_all"]) for (_, person), score in zip(scored, scores)])
    print(f"\nSame score: {counts['same']} of {len(scored)}. Gaps that the judge missed: {counts['judge_missed']}. "
          f"Gaps that only the judge marked: {counts['only_judge']}. No score from the judge: {counts['no_score']}.")


async def eval_judge_saved_run(path):
    """Score every reply of a saved run that the model wrote and that was not handed over."""
    messages = {m["id"]: m["text"] for name in ("messages.json", "kept_apart.json", "rule15_mixed.json")
                for m in shop.load(name)}
    run = json.loads(Path(path).read_text())
    rows = [r for r in run["rows"] if r["answer"] and not r["answer"]["hand_over"]
            and r["answer"].get("written_by") != "code"]  # the shop's owner chose those words: no judge
    scores = await eval_judge_replies([(messages[r["id"]], r["answer"]["reply"]) for r in rows])
    held = [(r, score) for r, score in zip(rows, scores) if send_or_hold(score) != "send"]
    print(f"{run['stage']}: {len(rows)} replies written by the model would go out without a hand-over. "
          f"The judge holds {len(held)} of them.\n")
    for r, score in held:
        print(f"  {r['id']:20} {send_or_hold(score)}")
    out = Path(path).with_suffix(".judged.json")
    out.write_text(json.dumps([dict(id=r["id"], **score) for r, score in zip(rows, scores)], indent=1, ensure_ascii=False))
    print(f"\nSaved: {out.name}")


if __name__ == "__main__":
    command = sys.argv[1] if len(sys.argv) > 1 else ""
    if command == "replies":
        eval_show_replies()
    elif command == "agree":
        asyncio.run(eval_agreement(sys.argv[2] if len(sys.argv) > 2 else OWNER_NOTES))
    elif command == "run" and len(sys.argv) > 2:
        asyncio.run(eval_judge_saved_run(sys.argv[2]))
    else:
        sys.exit(__doc__)
