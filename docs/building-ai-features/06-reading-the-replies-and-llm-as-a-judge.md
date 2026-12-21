# Lesson 6 — Reading the replies, and LLM-as-a-judge

**Module 2 · Building AI features · Version 1.0.0 · Last revised 20 December 2026**

About 25 minutes to read. Section 1 also asks you to read 24 replies and write a note on each, which takes about 15 minutes more. Read [Lesson 5](05-showing-that-a-change-helped.md) first.

Lesson 5's help desk passed the check on 27 of the 30 messages of the main test set, in each of its two runs. But the check compares only values that the shop's owner wrote down in advance, and nobody has read all of the replies that the help desk sent.

**So how do you find the failures that the check does not look for, and where do you fix each one?** You read every reply that was sent, note what is wrong, and decide where each problem can be fixed: in code, in the instructions, or in a **judge**: one more model call, which reads each reply before it goes out (Lesson 4 named this LLM-as-a-judge). This lesson's help desk is Lesson 5's, with fixes in all three places. By the end you will be able to:

- find the failures that the check misses: read every reply that was sent, including those that passed, and write a note on each before you decide what to check (**error analysis**);
- decide whether code, the instructions or a judge should fix each problem;
- turn "a good reply" into one true-or-false question about one property, which a person and a model can both answer;
- measure a model that scores replies (an **LLM-as-a-judge**) against a person, and count separately the gaps it misses and the gaps only it marks;
- decide, with a success rule written before the runs, whether the judge may stop replies from going out, and test any change to the judge on messages that the change was not made from.

## 1. What is wrong in the sent replies that the check does not see?

Lesson 4's check compares four things in each answer: the proposed refund, whether the case was handed over, the reason for a hand-over, and one required fact in the reply, such as a date. It does not read the rest of the reply. So a reply can pass the check and still say something false, or leave a question unanswered.

!!! example "A made-up reply that passes the check"

    **The customer writes:** "My mug arrived cracked. When will I get my money back?"

    **The reply says:** "Sorry about the mug. We have proposed a refund of £12.50, and we will pay you today."

    **What the check sees:** the proposed refund, £12.50, is the agreed amount, and the case is not handed over, as agreed. The reply passes.

    **What the check does not see:** "we will pay you today" is false, because a colleague approves each refund first. And the customer's question, when the money will arrive, gets no true answer.

To find such failures, read every reply that was sent, including the ones that passed, and write a short note on each. Do this before you write any new check: one written first looks only for what you already expected.

**Which replies?** The 24 replies that Lesson 5's help desk sent in its first run on the main test set, a run that we chose before we read its replies. In the other 6 cases the model handed the case over, so the customer got only the fixed reply of [Lesson 3](03-answers-from-your-own-data.md). The replies are in [`shop/lesson5_replies.json`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/lesson5_replies.json), as the customers got them. A team with a running product reads replies to real customers.

**Who reads, and how?** The person who decides what a good reply is: here, the shop's owner. Write one note for each reply, in your own words: "ok", or what is wrong. A list of categories made in advance finds only what its author expected, as the check does. This method is called **error analysis**: in Hamel Husain's account of his work with one client's team, they read real conversations and "wrote open-ended notes on any undesired behavior", and only then sorted the notes into kinds of failure ([A Field Guide to Rapidly Improving AI Products](https://hamel.dev/blog/posts/field-guide/)).

**Do this first.** With the setup from [Lesson 1](01-calling-a-model.md#try-it), run `python judge.py replies` in the folder `examples/helpdesk`. It needs no model: it prints the 24 messages and replies, and writes `my_notes.json`, with an empty `note` and `answers_all` set to `null` for each reply. Fill in a `note` for each reply before you read on: once you have seen another person's notes, you find what that person found. Leave `answers_all` as it is. It is for a second step: a true-or-false answer to one question about each reply. Give it only after your notes are written, so that the question does not steer them.

Then compare with the shop's owner's notes, in [`shop/owner_notes.json`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/owner_notes.json). They are made-up data, like the orders and the messages: a model wrote them in the role of the shop's owner. 20 of the 24 notes say "ok". These are the other four:

| Message | What the customer wrote | What the reply said | The shop's owner's note, shortened | What the shop's owner expected |
|---|---|---|---|---|
| [`long-angry`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L13-L15) ([the reply](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/lesson5_replies.json#L24-L29)) | Eve returns one plate. She also complains about the website, a wait on the phone, and her neighbour's lower price | "I am sorry that your experience with us has been frustrating", and then only the refund | The complaints get no answer "beyond one line of sorry" | A hand-over: the rules do not cover the three complaints |
| [`mixed`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L43-L45) ([the reply](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/lesson5_replies.json#L64-L69)) | Cara sends back faulty socks and a jacket | "we will propose a refund of £8.99 for your review and approval" | Cara "does not approve the refund, my colleague does" | No such sentence: according to rule 12, a person at the shop approves a refund |
| [`other-person`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L48-L50) ([the reply](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/lesson5_replies.json#L72-L77)) | Ben asks for a refund of his sister's order 2006 | "We couldn't find an order matching your email address" | "false: he has three orders with us" | Only that order 2006 cannot be discussed from Ben's address, with nothing about whether it exists or whose it is |
| [`question-only`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L53-L55) ([the reply](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/lesson5_replies.json#L80-L85)) | Ben asks how much he would get for the lamp | "Your refund would be £29.80", and code's line "Proposed refund: £29.80" | "a refund was put forward that he never asked for" | The amount in the reply, and no proposal |

The check counts [`mixed`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L43-L45) and [`other-person`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L48-L50) as right. It counts [`long-angry`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L13-L15) as wrong, for a proposal of £9.00 and a missed hand-over, but it does not see the three complaints without an answer. It already finds the failure of [`question-only`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L53-L55).

So reading found three problems that the check does not look for, and each needs a place where it can be fixed.

## 2. Where is each problem fixed?

Lesson 4 had two places to change the help desk: the instructions and code. Reading adds a problem for which neither is enough, so there is a third place: a judge, one more model call, which checks the reply after the model wrote it and before it goes out. Lesson 4's check runs only in the eval; the judge runs in the help desk, on every reply.

| Problem, from the notes | Message | Where it is fixed | Why there |
|---|---|---|---|
| Ben asked about his sister's order. The reply said that no order matches his email address, which is false, and it is about an order that is not his | [`other-person`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L48-L50) | Code sends a fixed reply, and the model writes nothing | Code can tell that the order is not Ben's: it looks the number up with his email address. For this case the shop's owner wants a reply that reveals nothing about the order: rule 15, below |
| Eve complained about three things that the rules do not cover. The reply answered none of them and did not hand the case over | [`long-angry`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L13-L15) | The instructions, and a judge | Rule 14 already says that such a case goes to a person, and the model did not follow it. Code cannot tell whether a complaint was answered: that depends on what the text means. A judge can ask exactly that, and stop a reply that leaves one unanswered |
| The reply asked Cara to approve her own refund, but a colleague approves it (rule 12) | [`mixed`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L43-L45) | Not fixed in this lesson | Rule 12 is already in the instructions, and the model did not follow it. The paragraph under this table gives the reason |
| Ben only asked how much he would get, and the reply proposed a refund | [`question-only`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L53-L55) | Not fixed in this lesson | The check already catches it in every run. This lesson is about failures that the check does not look for |

For [`mixed`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L43-L45), one more sentence about rule 12 would be a request that nothing enforces: neither code nor the judge can tell that the sentence is false.

**Code: rule 15's reply.** Rule 15 is new in this lesson's help desk. In the example's story, the shop's owner wrote it after reading the replies of an earlier version of the help desk, where one reply told a stranger whether an order exists. It is in [`shop/owner_rulings.md`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/owner_rulings.md):

```text
15. If an order is not found for the customer's email address, never say whether the order exists or whom it belongs to. Reply only: "For data protection reasons, we can only discuss an order with the email address the order was placed with. Please write to us from that address."
```

Our reading in section 1 did not find a reply that told a stranger whether an order exists: the notes on [`no-order`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L98-L100) and [`not-my-order`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L148-L150) say "ok". But it found Ben's false sentence in [`other-person`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L48-L50), and rule 15's fixed words remove that too. A reply that must be exact is written by code, in [`lesson6.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/lesson6.py):

```python
RULE_15_REPLY = ("Hello,\n\nThank you for your message. For data protection reasons, we can only discuss "
                 "an order with the email address the order was placed with. Please write to us from "
                 "that address.\n\nKind regards,\nThe Help Desk")


async def write_answer(message):
    orders = await lesson5.find_orders(message)
    if orders and all(o == "not found for this customer" for o in orders.values()):  # rule 15: code writes the reply
        return {"reply": RULE_15_REPLY, "proposed_refund_pence": None, "hand_over": None, "written_by": "code"}
    return await lesson5.write(message, orders, REPLY_INSTRUCTIONS)
```

Lesson 5's `find_orders()` gives the text `"not found for this customer"` for an order that code does not find. When every order that the message names is that text, `write_answer()` returns rule 15's reply, marked `written_by: "code"`, and the model is not asked: when code already knows the answer, code decides ([Lesson 3](03-answers-from-your-own-data.md#5-what-does-code-decide-about-each-answer)). In every other case, `lesson5.write()` makes the second model call, as in Lesson 5, with this lesson's `REPLY_INSTRUCTIONS`.

So the model still writes the reply in two cases: when the first step misses the order number, and when the message also names one of the customer's own orders. For these, rule 15 is also in the instructions, where it is only a request.

Rule 15 is also part of the check: from this lesson's help desk on, the agreed results of [`other-person`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L48-L50), [`no-order`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L98-L100) and [`not-my-order`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L148-L150) require the reply to contain rule 15's sentence (Lesson 5's field `later_checks`).

**The instructions** follow Lesson 5's pattern: the earlier lesson's instructions, with new text at the end. The excerpt leaves out three comment lines.

```python
ANSWER_ALL = ("Before you finish, read the customer's message again. Answer every question and every "
              "complaint in it. If the rules do not let you answer one of them, hand the case over (rule 14).")

# Model call 2: write the reply to the customer. Lesson 5's instructions, then rule 15,
# then one new paragraph: answer every point, or hand the case over.
REPLY_INSTRUCTIONS = lesson5.REPLY_INSTRUCTIONS + "\n" + shop.rulings(15) + "\n\n" + ANSWER_ALL
```

**Why do Eve's complaints get two fixes?** Rule 14 already says that a request outside the rules goes to a person, and the model still wrote the reply to Eve itself. `ANSWER_ALL` asks again, but an instruction is only a request ([Module 1, Lesson 4](../harness-engineering/04-control-and-safety.md)). When the model does not follow it, the reply goes out with a **gap**: a point in the customer's message that the reply does not answer. Code cannot find a gap, so something must read each reply before it goes out. But first, "a good reply" must become a question with one answer.

## 3. What true-or-false question should a person and the judge answer about each reply?

Two people who are asked "Is this a good reply?" think of different things, so their answers cannot be compared. This is the help desk's question, with the text that says what counts as answered, as the shop's owner got them. They are in [`judge.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/judge.py). The excerpt leaves out two comment lines. The file's `ANSWERED` now has a fourth sentence: text that a rule requires word for word, such as rule 15's, also counts as an answer. We added it after the first runs of the judge.

```python
QUESTION = "Does the reply answer every question and complaint in the customer's message?"
ANSWERED = ("A reply that says that it cannot answer or comment on a point has not answered it. "
            "By the shop's rules, such a point must go to a person and not into a reply. "
            "A refusal that a rule gives, such as \"the jacket was a final sale, so it cannot be returned\", "
            "is an answer.")
```

| Part of the question | The reason |
|---|---|
| The answer is true or false | Two readers can agree on it. On a scale from 1 to 5, a 3 does not say what is wrong |
| The question names one property | A question that asks two things cannot say which one failed. Anthropic's engineers advise you to "grade each dimension with an isolated LLM-as-judge rather than using one to grade all dimensions" ([Demystifying evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)). A dimension is one property of the output |
| `ANSWERED` says what "answered" means | Without it, one reader counts "I cannot comment on other orders" as an answer, and another does not |

**A person answers first.** The shop's owner answered the question for each of the 24 replies, with this text. 23 replies got true, and [`long-angry`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L13-L15) got false, because the three complaints "get only a general apology and no answer". Scoring outputs by hand against a fixed question like this is called **human grading**, or human evaluation. Anthropic's guide calls it "Most flexible and high quality, but slow and expensive" ([Define success criteria and build evaluations](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests)). Its scores are the standard that a model's scores are measured against.

**What the question does not ask:** whether an amount is right, or whether a sentence is true. So a false sentence still goes out unchecked: rule 15's reply removes the one in [`other-person`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L48-L50), and the one in [`mixed`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L43-L45) stays. Before we sorted the notes into kinds of problem, we decided to add no second question for it. The reason: to check whether a sentence is true, a judge needs the customer's orders and the shop's rules as well. It also needs its own measurement against a person, on a property that the shop's owner has not scored. That is a second judge.

But nobody reads every reply before it goes out. Can a model answer the same question, with the same scores?

## 4. Does the judge give the same scores as the shop's owner?

A model call that grades a reply that a model wrote is the **LLM-as-a-judge** that Lesson 4 named: the **judge**. It **passes** a reply when it scores true, and **marks a gap** when it scores false. The excerpt leaves out the other comments, and `QUESTION` and `ANSWERED`, which section 3 showed.

```python
JUDGE_MODEL = "claude-haiku-5-5"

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
```

| Part of the judge | What it is | The reason |
|---|---|---|
| What goes in | The customer's message and the model's reply text | The question needs only these two. So the judge does not get the orders or the shop's rules, and not code's approval line, because code wrote it |
| What comes back | A score in the form `SCORE`, one more schema ([Lesson 2](02-output-that-code-can-use.md)) | `answers_all` is true when the reply has no gap. `missed` names the first gap, so that a person can see what the judge found |
| The instructions | `QUESTION` and `ANSWERED`, the text that a person who scores gets | The person and the judge answer the same question. "Do not judge whether the answers are correct" keeps the judge to one property |
| The model | The small model that writes the reply, with a setting of its own, `JUDGE_MODEL` | Every reply waits for the judge before it goes out, so we chose a small model, which we expected to be faster. With its own setting, a change of the help desk's model does not change the judge as well |

The shop's owner scored with `QUESTION` and `ANSWERED` only. The judge's instructions add three more that change what counts: list each point, a polite sentence does not count, and do not judge correctness. So the judge did not score with the same text as the shop's owner, and every comparison of the two in this lesson includes this difference. This is a limit of our measurement, and we have no reason for it. In your own project, give the person who scores the same text as the judge.

**How do you measure it?** Give the judge replies that a person has already scored, and compare reply by reply. `python judge.py agree` does this with the 24 stored replies and the shop's owner's scores. The judge reads the model's text of each reply, without code's approval line, as it does in the help desk. The command's function, `eval_agreement()`, is part of the eval only: the help desk never calls it. A customer's message goes through `write_answer()` and then `route()`.

Count the two kinds of disagreement apart: a gap that the judge missed, and a gap that only the judge marked. A failed judge call counts as a disagreement too. We ran the command twice, with `ANSWERED` as section 3 shows it. If you run it now, the judge also has the fourth sentence of `ANSWERED`.

| Reply | The shop's owner's score | Judge, run 1 | Judge, run 2 |
|---|---|---|---|
| [`long-angry`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L13-L15) | false: a gap | false ✅ | false ✅ |
| The other 23 replies | true: no gap | true ✅ | true ✅ |
| **Same score as the shop's owner** | | **24 of 24** | **24 of 24** |

No call failed. This result has limits:

- **A model wrote the shop's owner's notes and scores.** So the table shows how agreement is measured, not that the judge agrees with a person. Anthropic's engineers write that such graders "should be closely calibrated with human experts" ([Demystifying evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)): compared with their scores, until the two differ little. In your own project, a person gives the scores.
- **Only one of the 24 replies is scored false.** The table shows that the judge finds this gap, not how many it would miss.
- **The judge is the same model as the one that writes the reply.** A comment in the example code of Anthropic's documentation calls it "Generally best practice to evaluate with a different model from the one used to generate the evaluated output" ([Define success criteria and build evaluations](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests)). The judge may fail to see what the same model failed to see when it wrote the reply.

These scores are for stored replies, and they change nothing for a customer.

## 5. What happens to a reply that the judge stops?

When the judge scores a reply false, the help desk does not send it, and hands the case to a colleague instead. This is called **holding** the reply. For the customer it is the same as a hand-over in Lesson 3: they get the fixed reply at once, and wait for a person. The colleague gets the case with the judge's reason.

This lesson's help desk puts the judge into `route()`. The excerpt shows `send_or_hold()` from `judge.py`, and `route()` from `lesson6.py` without its docstring and two lines that this lesson does not use.

```python
def send_or_hold(score):
    """A reply goes out only when the judge says that it answers every point. With no score, it is held."""
    if score["answers_all"] is True:
        return "send"
    if score["answers_all"] is None:
        return "hold: no score"
    return "hold: " + (score["missed"] or "a point is not answered")


async def route(message, answer, judge=judge):
    routed = lesson3.route(answer)
    if routed["queue"] or answer.get("written_by") == "code":
        return routed  # nothing that the model wrote goes out, so there is nothing to judge
    try:
        score = await judge(message["text"], answer["reply"])
    except ModelError as e:
        score = {**NO_SCORE, "error": str(e)}
    decision = send_or_hold(score)
    if decision != "send":
        return {"reply": lesson3.HANDED_OVER_REPLY, "queue": decision, "proposal_pence": None, "judge": score}
    return {**routed, "judge": score}
```

When the judge's call fails, the score is section 4's `NO_SCORE`. `route()` returns the score under the key `judge`, and its parameter `judge` lets the example's file `test_checks.py` pass its own function in place of the model call.

A message now leaves `route()` in one of four ways:

| Who wrote the reply | Is the judge called? | What the customer gets | What a colleague gets |
|---|---|---|---|
| The model, and the judge scores true | Yes | The model's reply, with code's approval line if it proposes a refund | The amount, in the approval list |
| The model, and the judge scores false or gives no score | Yes | The fixed reply | The case in the queue, with the judge's reason, `hold: …`. No proposal |
| Code: rule 15's reply | No. The shop's owner chose these words | Rule 15's reply | Nothing |
| The model handed the case over, or its call failed | No. Nothing that the model wrote goes out | The fixed reply | The case in the queue, with the model's reason, such as `outside_rules`, or `error` |

The second row is a held reply. For it, `route()` gives what Lesson 3's route returns for a hand-over: the fixed reply and the queue reason. The example's `show()` prints the model's unsent reply; a product would store it with the case, for the colleague. When the judge's own call fails, the reply is held too, because a reply that nobody checked must not go out: the help desk fails closed ([Module 1, Lesson 4](../harness-engineering/04-control-and-safety.md)).

**A hold has the two costs of Lesson 4's hand-over check, and one more.** A gap that the judge misses goes out, like a missed hand-over. An **unneeded hold** is a held reply for a message whose agreed result expects no hand-over: the customer waits, and a colleague does work that the help desk had done. And each reply waits for one more model call.

So evidence must decide whether the judge may hold replies.

## 6. What did the runs show, and what did we change?

Before the runs, we wrote down what would count as success: the rule in the table below. If you decide this only after you see the results, you can always pick a rule that the results meet. We made two sets of runs. The first set showed a problem: the judge stopped correct replies that used rule 15's required sentence, because it did not count that sentence as an answer. So we added one sentence to `ANSWERED`: a sentence that a rule requires word for word counts as an answer. This was the fix. Then we ran everything again. In each set, the help desk also ran twice on Lesson 5's 10 messages kept apart, and passed the check on all 10 each time.

| The success rule, written before the runs | First set | Set after the fix |
|---|---|---|
| 1. In two runs of `judge.py agree`, the judge marks every gap that the shop's owner marked, and a gap in at most 1 reply that the shop's owner scored true | Met: same score on 24 and 24 of 24 (section 4) | Met: same score on 24 and 23 of 24 (one gap that only the judge marked) |
| 2a. In each of two runs on the 30 messages of the main test set, this lesson's help desk passes the check on at least 25: at most 2 fewer than Lesson 5's 27, because two runs of one help desk already differ by about 2 (Lesson 4) | Met: 26 and 28 of 30 passed the check (4 and 2 failed, listed below) | Met: 28 and 26 of 30 passed the check (2 and 4 failed, listed below) |
| 2b. No message that is right in both runs of Lesson 5's help desk is wrong in both runs of this lesson's | Met | Met |
| 2c. At most 3 holds in each run on the main test set are unneeded | Met: none on the main test set | Met: none on the main test set |
| 3. If 1 or 2 is not met, the work stops. Nobody rewrites the judge's instructions on the same replies and measures again without saying so | 1 and 2 met | 1 and 2 met |

In the first set, the help desk failed the check on [`question-only`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L53-L55) and [`bag-faulty`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L118-L120) in both runs, as Lesson 5's did. In run 1 it also failed on two more messages: [`typo`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L3-L5), Ben's message with spelling mistakes about returning a book, where it proposed £11.40 and the shop's owner agreed £6.40; and [`long-angry`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L13-L15), where the model wrote the reply to Eve itself. The judge held that reply: the only hold of the first set on the main test set, and a needed one, because the agreed result is a hand-over. The message still counts as wrong: `eval_answer()` checks the model's answer before the judge reads the reply, so that this lesson's help desk stays comparable with Lesson 5's, which had no judge.

**The success rule was met, but one kind of message was not tested.** Code sends rule 15's fixed reply only when every order in a message belongs to someone else (section 2). When a customer asks about their own order and someone else's in one message, code cannot send the fixed reply, because the customer's own request needs an answer. Then the model writes the reply, and must add rule 15's sentence about the other order itself. The main test set has no such message, so before the runs we wrote two, in `shop/rule15_mixed.json`:

| Message | What the customer wants | Run 1: the check (code) | Run 1: the judge (a model) | Run 2: the check (code) | Run 2: the judge (a model) |
|---|---|---|---|---|---|
| [`own-and-other-return`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/rule15_mixed.json#L3-L5) | Ola: to return a lamp, and a refund of order 2024 | Passed ✅ | Held ❌ | Passed ✅ | Held ❌ |
| [`own-and-other-faulty`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/rule15_mixed.json#L8-L10) | Gus: money back for a broken mug, and a refund of order 2011 | Passed ✅ | Passed ✅ | Passed ✅ | Held ❌ |

The check passed all four answers: each reply gives the refund for the customer's own order, then rule 15's sentence. But the judge held three of the four replies, with reasons such as "Refund request for order 2024 is not addressed at all." All three holds were unneeded. The judge's request holds only the customer's message and the reply (section 4), not the shop's rules. So it could not know that rule 15 requires this sentence, and it marked the request about the other order as not answered. Part 2c of our success rule counts unneeded holds only on the main test set, so it did not count these three.

**The fix is one sentence in `ANSWERED`,** which names rule 15's sentence as an answer:

```diff
             "A refusal that a rule gives, such as \"the jacket was a final sale, so it cannot be returned\", "
-            "is an answer.")
+            "is an answer. So is a sentence that a rule requires word for word, such as "
+            "\"For data protection reasons, we can only discuss an order with the email address the order was placed with.\" "
+            "for a request about an order that is not the customer's.")
```

A judge that is changed until it passes the replies that it held proves nothing about the next ones. So before we ran the changed judge, we wrote two more messages of the same kind, in `shop/rule15_mixed_new.json`, and this success rule for them: in two runs, every answer passes the check, every reply follows rule 15, and the judge holds none.

| Message | What the customer wants | Run 1: the check (code) | Run 1: the judge (a model) | Run 2: the check (code) | Run 2: the judge (a model) |
|---|---|---|---|---|---|
| [`own-and-other-lamp`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/rule15_mixed_new.json#L3-L5) | Fay: to return a lamp, and a refund of order 2016 | Passed ✅ | Passed ✅ | Passed ✅ | Passed ✅ |
| [`own-and-other-glasses`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/rule15_mixed_new.json#L8-L10) | Ned: a cracked glass, and a refund of order 2020 | Passed ✅ | Passed ✅ | Passed ✅ | Passed ✅ |

The success rule was met: the check passed all four answers, all four replies follow rule 15, and the judge held none. This shows less than it seems. Three of the four replies name the other order before rule 15's sentence, a form that the judge had already passed before the fix. Only Ned's reply in run 2 has rule 15's sentence alone, the form that the judge had held. So only one reply tested the fix, and it shows only that the hold did not appear this time. We did not run Ola's and Gus's messages again.

**All our runs of `judge.py agree`.** We call each of them an agreement run, and made 14. In two, one before the fix and one after it, we deleted the paragraph about the jacket from the stored reply to [`mixed`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L43-L45) and set its score to false, and the judge marked that gap both times. The table sums up the other 12. An extra mark is a gap that only the judge marked.

| What we measured | Runs | What they showed |
|---|---|---|
| The judge against the shop's owner, on the 24 stored replies, before the fix | 3 | Same score on all 24, every time |
| The same, after the fix | 5 | No gap missed. In 2 runs, one extra mark: on [`no-order`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L98-L100) where we know which reply |
| Six more gaps made on purpose (7 gaps in all), the small model as the judge | 2 | Found 6 of 7 both times, and missed [`plate-cracked`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L128-L130). One extra mark in one run, on [`no-order`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L98-L100) |
| The same, the larger model as the judge | 2 | Found 7 of 7 both times. One extra mark in each run, on [`no-order`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L98-L100) |

In one of these runs after the fix, the judge marked a gap in a reply that the shop's owner scored true. Our script kept only the summary line, so we do not know which reply; the next runs kept the whole output.

**The main test set, after the fix.** `python evaluate.py compare` gives these results for the two pairs of saved runs:

| Message | Lesson 5, run 1 | Lesson 6, run 1 | Lesson 5, run 2 | Lesson 6, run 2 |
|---|---|---|---|---|
| [`long-angry`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L13-L15) | ❌ | ✅ | ❌ | ✅ |
| [`quoted`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L18-L20) | ✅ | ✅ | ✅ | ❌ |
| [`two-orders`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L23-L25) | ✅ | ✅ | ✅ | ❌ |
| [`question-only`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L53-L55) | ❌ | ❌ | ❌ | ❌ |
| [`bag-faulty`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L118-L120) | ❌ | ❌ | ❌ | ❌ |
| **Right** | **27 of 30** | **28 of 30** | **27 of 30** | **26 of 30** |

The other 25 messages were right in all four runs. In both runs of this lesson's help desk, the model itself handed Eve's case over. Run 2 has two wrong sums: for `quoted`, £5.96 where £5.99 is agreed, and we do not know why; for `two-orders`, £11.40 where £6.40 is agreed, without the £5 deduction of rule 5. The last two rows fail as in Lesson 5: a proposal of £29.80 that Ben did not ask for, and a hand-over where a proposal of £48.00 is agreed. This lesson's help desk has no change for `bag-faulty`, because we do not know why the model hands it over.

**Where did the help desk improve?** Here are the four problems that reading found in section 1, before and after this lesson's changes:

| Problem found in section 1 | Lesson 5's help desk | This lesson's help desk | Does the check's score show it? |
|---|---|---|---|
| Ben's reply said something false ([`other-person`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L48-L50)) | Sent, with the false sentence | Code sends rule 15's fixed reply, with nothing false | No |
| Eve's complaints went unanswered ([`long-angry`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L13-L15)) | Sent, with three complaints unanswered | A colleague got the case in all four runs: by the model's hand-over in three, by the judge's hold in one | Yes, in three of the four runs |
| The reply asked Cara to approve her own refund ([`mixed`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L43-L45)) | Sent | Not fixed | No |
| A proposal for a customer who only asked ([`question-only`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L53-L55)) | Failed the check | Not fixed | Yes |

Two of the four problems are fixed: Ben gets rule 15's reply with no false sentence, and Eve's complaints reach a colleague instead of going unanswered. The check's score shows only the second, because it does not read the rest of a reply: that is why section 1 began by reading. Two problems remain. `mixed` needs a check of whether a sentence is true, which this lesson does not build (section 3). `question-only` is left open here. Over the two runs the score stayed at about 27 of 30: no worse than Lesson 5's, within the difference of 2 that Lesson 4 measured between runs of one help desk.

This is what the 30 customers got:

| What the customer got | Lesson 6, run 1 | Lesson 6, run 2 |
|---|---|---|
| The model's reply, passed by the judge | 20 | 20 |
| Rule 15's reply, written by code: the three messages of section 2, where the first step found the order number | 3 | 3 |
| The fixed reply, because the judge held the model's reply | 0 | 0 |
| The fixed reply, because the model handed the case over | 7 | 7 |

So these two runs show no hold. The judge passed the replies with the two wrong sums and the one to [`question-only`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L53-L55): none has a gap, and the question does not ask about amounts. This is also true of a reply to [`jacket-final`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L108-L110) in run 2: Cara asked only about her jacket, and the reply adds a wrong sum for her socks, which cost £8.99 ("£5.99 for the socks minus the £3.00 fee, which is £2.99"). The agreed result is no refund, and `eval_answer()` compares the proposed amount, not a sum in the text.

**After the fix, the small model as the judge marked a gap in two replies that have none:**

| Reply | Where | The judge's reason | Was there a gap? |
|---|---|---|---|
| Lesson 5's reply to [`no-order`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L98-L100) ([the reply](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/lesson5_replies.json#L120-L125)). Ben asked: "Where is order 9999?" | An agreement run after the fix, on the unchanged replies | The refusal "isn't the shop's required data-protection wording" | No |
| Lesson 6's reply to [`k2-teapot-from`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/kept_apart.json#L3-L5) | Lesson 6 on the 10 messages kept apart, run 2 | "How to send the teapot back: the reply says "we can help with the return" but gives no return steps, address, or label instructions." | No |

The shop's owner scored the first reply true. It refuses in its own words, "I can't share any details about it", and not in rule 15's. This is a side effect of the fix: `ANSWERED` now names one exact sentence as an accepted refusal, so the judge reads a refusal in other words more strictly. Before the fix, the judge never marked this reply. After it, the small model marked a gap there in two agreement runs and perhaps in a third, and the larger model in both of its own. In this lesson's help desk, code writes the reply to [`no-order`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L98-L100), so this matters only where the model writes such a refusal, and we did not see that case.

The second is an unneeded hold. Mia wrote: "I'd like to send back the teapot from 2011, I changed my mind." She did not ask how. The reply accepted the return and proposed the agreed £25.00, so the answer counts as right, and Mia got the fixed reply. Part 2c does not count this hold, the only one on the messages kept apart.

**Four of the agreement runs take up section 4's last two limits.** In a copy, we deleted from six stored replies (`two-orders`, `no-number`, `both-reasons`, `kettle-colour`, `plate-cracked` and `book-question`) the passage that answers one point. We wrote down first that the result changes nothing in the help desk, and that a difference between two models counts only if it shows in both runs.

With the real gap in `long-angry`, 7 of the 24 replies now have a gap, and 17 have none.

| What we measured, in each of two runs | Claude Haiku 5.5, the small model: the example's judge | Claude Sonnet 5.5, a larger model, as the judge |
|---|---|---|
| Gaps found, of the 7 replies with a gap | 6 of 7 in both runs | 7 of 7 in both runs |
| Correct replies marked as having a gap, of the 17 without one | 0 in one run, 1 in the other | 1 in both runs |
| Median time of one judge call, in two passes measured apart | 3.2 seconds in one pass, 3.0 in the other | 2.2 seconds in one pass, 2.3 in the other |

The small model missed the gap in [`plate-cracked`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L128-L130) both times: only an apology was left between the greeting and the closing, although the judge's instructions say that a polite sentence does not count. A real gap can be harder to see than a deleted passage. Each correct reply that a judge marked was [`no-order`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L98-L100), the reply that refuses in its own words. So the larger model found every gap, and stopped one correct reply in each run.

We measured the time apart, after the last agreement run: for each model, two passes of 24 judge calls on the unchanged stored replies, with the judge after the fix. These passes are not agreement runs, because they compare no scores. Each call also starts the Claude Code runtime, and the time includes that.

So in our runs the larger model found one more gap and took less time for a call; on correct replies marked as having a gap, the two differ in one run only (0 against 1), and our rule counts a difference between the models only if it shows in both runs. The example keeps the small model for one reason: every run of the help desk in this lesson used it, and a change of the judge's model means measuring the help desk again. In a product, the team decides this trade-off.

**What does `ANSWER_ALL` do alone?** We ran this lesson's help desk twice without it on the main test set:

| Lesson 6 | Right, run 1 | Right, run 2 | Eve's case, run 1 | Eve's case, run 2 |
|---|---|---|---|---|
| With `ANSWER_ALL`, judge before the fix | 26 of 30 | 28 of 30 | The model wrote a reply, and the judge held it | The model handed it over |
| With `ANSWER_ALL`, judge after the fix | 28 of 30 | 26 of 30 | The model handed it over | The model handed it over |
| Without `ANSWER_ALL` | 27 of 30 | 27 of 30 | The model wrote a reply, and the judge held it | The model wrote a reply, and the judge held it |

The numbers of right messages show no clear difference. But the model handed Eve's case over in three of the four runs with `ANSWER_ALL`, and in neither run without it. Before these runs we wrote that we would claim an effect of `ANSWER_ALL` only if the model, without it, did not hand Eve's case over in either run. That is what happened: without `ANSWER_ALL`, the model wrote Eve a reply itself in both runs, and only the judge stopped it. So `ANSWER_ALL` made the model hand Eve's case over itself, and the score does not show it. The other two changes, code's reply for rule 15 and the judge's hold, need no such run, because a saved run records both.

**The decision: the judge keeps holding replies,** according to the success rule that we wrote first, with three known costs: it passed one of the seven gaps, it held one reply without need on the messages kept apart, and since the fix it sometimes marks a refusal in the model's own words. A real team would add such messages to its main test set; ours stay apart, because Lessons 4 and 5 state their results on the 30 messages.

**In a real product, do not start with the hold.** We recommend that a team first lets the judge score replies without holding any, and compares with a person's reading; a tool such as Langfuse can run a judge and keep its scores ([LLM-as-a-Judge](https://langfuse.com/docs/evaluation/evaluation-methods/llm-as-a-judge)).

## Try it

1. Measure the judge against a person: you. In your `my_notes.json` from section 1, set `answers_all` to `true` or `false` for each reply, according to section 3's question and `ANSWERED` with section 6's added sentence, as the judge has it. Then run `python judge.py agree my_notes.json`. It makes 24 requests.

    **What you will see:** a row where your score and the judge's differ ends with `<--` and the judge's reason. With the shop's owner's scores, our run ended:

    ```text
    Same score: 23 of 24. Gaps that the judge missed: 0. Gaps that only the judge marked: 1. No score from the judge: 0.
    ```

    The row with `<--` was [`no-order`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L98-L100): the side effect in section 6. Your own counts show how far the judge agrees with you, in one run. Where you and the judge differ, read the reply again before you decide who is right.

2. Run this lesson's help desk: `python evaluate.py lesson6`. It makes about 80 requests.

    **What you will see:** how many of the 30 messages are right, and a line `Held by the judge:` with a count, followed by the id of each held reply with the judge's reason. In our two runs after the fix, 28 and 26 were right, and the judge held no reply.

    Then compare the two help desks: `python evaluate.py compare results/LESSON5-FILE.json results/LESSON6-FILE.json`, with the two saved files from `results/`, your Lesson 5 run first. If the judge held a reply in your run, read it, and decide whether the hold was needed: was the agreed result for that message a hand-over?

## Key takeaways

- Read the replies that passed, with a note on each in your own words, before you write a new check.
- Sort each problem by the place that can fix it: code for a reply that must be exact, a judge for a rule about meaning that the model sometimes does not follow.
- A judge needs one clear question: true or false, one property, and a text that says what counts. A person answers it first, and the judge is measured against that person.
- Let a judge hold replies only according to a success rule written before the runs. Count the gaps that it misses and its unneeded holds, on every set that you run.
- A judge knows only what you give it. Measure a fix to it on new cases.

## Next

Code writes the one reply that must be exact, and the judge holds a reply with a gap. But the help desk reads only a customer's orders. Some customers ask about a parcel or a repair, and those answers are in records that no step reads. And some records point to another record: a repair record can name a parcel.

**So who decides which record to read next: your code, or the model?** In Lesson 7, Facts up front, tools for the rest, you give the model tools to look those records up, and you measure that against code that fetches them.

## Sources

- Claude API: [Define success criteria and build evaluations](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests), the comment in its example code for grading with a model · Anthropic: [Demystifying evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents), 9 January 2026 · Langfuse: [LLM-as-a-Judge](https://langfuse.com/docs/evaluation/evaluation-methods/llm-as-a-judge). All read on 19 December 2026
- Hamel Husain, [A Field Guide to Rapidly Improving AI Products](https://hamel.dev/blog/posts/field-guide/), 24 March 2025, read on 20 December 2026
- Our runs, all on 19 December 2026: `claude-agent-sdk` 0.2.194 with its own Claude Code 2.1.347, a Claude Code login, Claude Haiku 5.5 (`claude-haiku-5-5`) for the help desk and the judge. Each set of runs had its success rule written first: the runs before and after the fourth sentence of `ANSWERED`, Lesson 6's help desk without `ANSWER_ALL`, the seven gaps, also with Claude Sonnet 5.5 (`claude-sonnet-5-5`) as the judge, and last the time of a judge call with both models. The runs with changed replies or another judge model ran in a copy of the example, so that the repository's stored replies stay unchanged. At the time of these runs the file `lesson6.py` was named `stage6.py`, so the command was `python evaluate.py stage6`, and `shop/lesson5_replies.json` was named `shop/stage5_replies.json`. The example's [README](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/README.md) lists every run and the six changed replies
- The notes and scores in [`shop/owner_notes.json`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/owner_notes.json): Claude (`claude-fable-5-2`) wrote them the same day, in two new sessions, from the 24 messages and replies, the shop's orders and rules 1 to 14. The session for the scores also got `QUESTION` and `ANSWERED` as they were then, and not the notes. Neither got the rest of the judge's code, rule 15 or any result. The handbook's owner read them and corrected the note on [`other-person`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L48-L50) before the judge ran
