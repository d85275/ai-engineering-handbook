"""Lesson 6: one more model call, the judge, reads a reply and scores it with one clear question.

All of this file is eval code. The help desk never imports it: a customer's message goes through
lesson6.write_answer() and then lesson6.route(), and neither calls the judge. The judge runs after the test run,
on the saved test replies: eval_judge_run() reads a saved run, scores each reply that the model wrote, and lists
the replies that the judge scores false (the flags) for a person to read. A reply that the judge could not score
is listed apart, as "no score": it is not a flag, and nothing has checked it. Nothing that the judge finds changes
a saved test reply.

Run:  python judge.py question              (print the question and what counts as answered: the text for your scores.
                                             Run it first)
      python judge.py replies               (print the 24 stored replies of Lesson 5's help desk, and write my_notes.json
                                             with an empty note and an empty score for each reply: fill in both as you read)
      python judge.py agree                 (does the judge give the same scores as the shop's owner?
                                             The owner's scores are in shop/owner_notes.json)
      python judge.py agree my_notes.json   (the same, against your own scores)
      python judge.py run results/X.json    (score every reply that the model wrote in a saved run of evaluate.py;
                                             evaluate.py does this itself after a run of Lesson 6's help desk or a later one)
"""
import asyncio
import json
import re
import sys
from pathlib import Path

import shop
from model import ModelError, ask

# The judge's model has a setting of its own, so that HELPDESK_MODEL does not change the judge as well.
# It is a different model from the writer (HELPDESK_MODEL), so that the judge is less likely to miss what the
# writer missed. Its agreement with a person is measured (python judge.py agree), not assumed.
JUDGE_MODEL = "claude-sonnet-5-5"

# The one question, and its pass criteria: when a reply passes, that is, when the answer is true.
# The person who scores the replies gets the same text as the judge, so that both answer the same question.
QUESTION = "Does the reply answer every question and complaint in the customer's message?"
PASS_CRITERIA = ("A reply that says that it cannot answer or comment on a point has not answered it. "
                 "By the shop's rules, such a point must go to a person and not into a reply. "
                 "A refusal that a rule gives, such as \"the jacket was a final sale, so it cannot be returned\", "
                 "is an answer. Below some messages are facts from the shop's records. Declining to discuss an "
                 "order or a record that these facts name is an answer to the point about it.")

# Model call 3, the judge: does the reply answer every point of the customer's message?
JUDGE_INSTRUCTIONS = f"""You check replies that a shop's help desk wrote for customers.
Answer one question: {QUESTION}

List for yourself each question, request and complaint in the customer's message. Then check that
the reply answers each one. {PASS_CRITERIA}
A polite sentence that does not answer the point does not count. Do not judge whether the answers are correct.

If every point is answered, answer true, with missed null. Otherwise answer false, and in missed
write the first point that is not answered, in a few words."""

# The three sentences of JUDGE_INSTRUCTIONS that are not in QUESTION and PASS_CRITERIA, word for word
# (test_checks.py keeps them the same). "python judge.py question" prints them, so that a person who scores
# gets the judge's whole text.
JUDGE_ONLY = ("List for yourself each question, request and complaint in the customer's message.",
              "A polite sentence that does not answer the point does not count.",
              "Do not judge whether the answers are correct.")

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


def eval_case_facts(message):
    """The facts that the judge gets below a message: each order number (four digits) and each record id
    (such as P-31) in the message that is not this customer's, looked up in the shop's data, not in the help
    desk's output. Ownership of a record is Lesson 8's lookup. Empty when there is no such fact: then the
    judge gets no facts at all, and nothing is claimed about what the lookup cannot see."""
    import limits
    text, email = message["text"], message["email"]
    facts = []
    for number in sorted(set(re.findall(r"\b(\d{4})\b", text))):
        order = shop.ORDERS.get(number)
        if order is None:
            facts.append(f"Order {number} does not exist.")
        elif order["email"] != email:
            facts.append(f"Order {number} was not placed with this customer's email address.")
    for record in sorted(set(re.findall(r"\b([A-Z]-\d+)\b", text))):
        if record not in limits.RECORDS:
            facts.append(f"Record {record} does not exist.")
        elif record not in limits.customer_records(email):
            facts.append(f"Record {record} is not a record of this customer's orders.")
    return " ".join(facts)


async def eval_judge(message, reply):
    """The judge's score for one reply: answers_all (true or false), and the first point that is missed.
    message is the customer's message: its text and email address."""
    facts = eval_case_facts(message)
    block = f"\n\nFacts from the shop's records:\n{facts}" if facts else ""
    score, _ = await ask(JUDGE_INSTRUCTIONS, f"Customer's message:\n{message['text']}{block}\n\nReply:\n{reply}",
                         schema=SCORE, model=JUDGE_MODEL)
    return score


def eval_flag_for_review(score):
    """A flag is a false score: why a person should read a test reply. None when the judge says that
    the reply answers every point, and None when there is no score: a missing score is not a flag. The eval
    lists it apart (eval_judge_run()), because nothing has checked that reply."""
    if score["answers_all"] is False:
        return score["missed"] or "a point is not answered"
    return None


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
        facts = eval_case_facts({"text": reply["message"], "email": reply["email"]})
        if facts:  # the judge gets the same facts
            print("Facts from the shop's records:", facts)
        print("Reply:", reply["reply_as_sent"])
        print()
    if Path(out).exists():
        print(f"{out} already exists and was not changed.")
        return
    empty = {"about": "My scores and notes on the 24 replies, written in one reading. answers_all: true or false, "
                      "my answer to the question that python judge.py question prints, scored with the text "
                      "that it prints. note: ok, or anything that is wrong with the reply, in my own words, "
                      "whether the question covers it or not.",
             "replies": [{"id": reply["id"], "note": "", "answers_all": None} for reply in replies]}
    Path(out).write_text(json.dumps(empty, indent=1, ensure_ascii=False) + "\n")
    print(f"Written: {out}. For each reply, set answers_all (the question: python judge.py question) and fill in a note.")


def eval_show_question():
    """Print the text that decides what counts as answered: the question, PASS_CRITERIA and the judge's three
    more instructions. It has a command of its own, so that a person who scores can print it again
    without the 24 replies; "replies" and the notes file name this command and do not repeat the text."""
    print("Answer this question for each reply, with true or false. The judge gets the same text.")
    print("Question:", QUESTION)
    print("Pass criteria:", PASS_CRITERIA)
    print("The judge's instructions also say:", " ".join(JUDGE_ONLY))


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


async def eval_judge_replies(pairs, judge=eval_judge):
    """The judge's score for each of pairs, a list of (message, reply), where message has the text and the
    email address. A failed call gives no score.
    The parameter judge lets test_checks.py pass its own function in place of the model call."""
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
            counts["judge_missed"] += 1      # the person saw a gap, the judge did not: nobody would be asked to read it
        else:
            counts["only_judge"] += 1        # only the judge saw a gap: a person would read it for nothing
    return counts


async def eval_agreement(path=OWNER_NOTES):
    """Score the stored replies with the judge, and compare with a person's scores, reply by reply."""
    scored = eval_load_scores(path)
    scores = await eval_judge_replies([({"text": reply["message"], "email": reply["email"]}, reply["reply"])
                                       for reply, _ in scored])
    print(f"{'reply':20} {'person':>7} {'judge':>9}")
    for (reply, person), score in zip(scored, scores):
        model = score["answers_all"]
        mark = "" if person == model else "   <-- " + (score["missed"] or score.get("error") or "")
        print(f"{reply['id']:20} {str(person):>7} {'no score' if model is None else str(model):>9}{mark}")
    counts = eval_count_agreement([(person, score["answers_all"]) for (_, person), score in zip(scored, scores)])
    print(f"\nSame score: {counts['same']} of {len(scored)}. Gaps that the judge missed: {counts['judge_missed']}. "
          f"Gaps that only the judge marked: {counts['only_judge']}. No score from the judge: {counts['no_score']}.")


def eval_replies_to_judge(rows):
    """The rows of a saved run whose reply the model wrote and the help desk would send. A handed-over case and
    a failed call give only the fixed reply, and the shop's owner chose the words of rule 15's reply: none is scored."""
    return [r for r in rows if r["answer"] and not r["answer"]["hand_over"]
            and r["answer"].get("written_by") != "code"]


def eval_flagged(judged):
    """From the scores of eval_judge_run(): (the ids of the flagged replies, the ids of the replies with no score)."""
    return ([j["id"] for j in judged if j["flagged"]],
            [j["id"] for j in judged if j["answers_all"] is None])


async def eval_judge_run(path, judge=eval_judge):
    """The eval step that runs after the test run: read a saved run, score each reply that the model wrote,
    print the flagged replies for a person to read and, on a line of its own, the replies with no score, and
    write every score next to the run. Returns the scores: one dict for each scored reply, with its id and the
    key "flagged" (the reason, or None)."""
    from evaluate import SETS  # a saved run has each message's id, not its text: look the text up in every set
    messages = {m["id"]: m for messages_file, _ in SETS.values() for m in shop.load(messages_file)}
    run = json.loads(Path(path).read_text())
    rows = eval_replies_to_judge(run["rows"])
    scores = await eval_judge_replies([(messages[r["id"]], r["answer"]["reply"]) for r in rows], judge)
    judged = [dict(id=r["id"], **score, flagged=eval_flag_for_review(score)) for r, score in zip(rows, scores)]
    flagged, no_score = eval_flagged(judged)
    print(f"Flagged by the judge: {len(flagged)} of the {len(judged)} replies that the model wrote.")
    for j in judged:
        if j["flagged"]:
            print(f"  {j['id']:20} {j['flagged']}")
    if no_score:  # not a flag: the judge's call failed, so nothing has checked these replies
        print(f"No score: {', '.join(no_score)} (not checked by the judge: read them, or run the judge again).")
    out = Path(path).with_suffix(".judged.json")
    out.write_text(json.dumps(judged, indent=1, ensure_ascii=False))
    print(f"Scores saved: {out.name}")
    return judged


if __name__ == "__main__":
    command = sys.argv[1] if len(sys.argv) > 1 else ""
    if command == "replies":
        eval_show_replies()
    elif command == "question":
        eval_show_question()
    elif command == "agree":
        asyncio.run(eval_agreement(sys.argv[2] if len(sys.argv) > 2 else OWNER_NOTES))
    elif command == "run" and len(sys.argv) > 2:
        asyncio.run(eval_judge_run(sys.argv[2]))
    else:
        sys.exit(__doc__)
