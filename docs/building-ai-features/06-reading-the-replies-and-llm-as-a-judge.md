# Lesson 6 — Reading the replies, and LLM-as-a-judge

**Module 2 · Building AI features · Version 2.1.0 · Last revised 28 December 2026**

About 45 minutes to read, and about 25 minutes for the exercise in Try it. Read [Lesson 5](05-showing-that-a-change-helped.md) first.

Lesson 5's help desk passed the check on 27 of the 30 messages of the main test set, in both runs of that lesson's section 1. But the check compares only values that the shop's owner wrote down in advance, and nobody has read all of the replies that the help desk sent.

**So how do you find the failures that the check does not look for, and where do you fix each one?** A person reads the replies. In this lesson, the shop's owner reads the 24 replies that Lesson 5's help desk sent in its first run (it handed the other 6 cases over), and you read them too, in Try it. The work goes in this order:

1. The eval exists first: test messages, an agreed result for each, and a check in code that scores each answer.
2. A person reads each reply that was sent. If the eval asks a question that code cannot answer (a true-or-false question, such as whether the reply answers every point), they give a score for it (**human grading**). In the same reading, they note anything that is wrong, whether a question covers it or not.
3. The notes are grouped into kinds of failure and counted (**error analysis**), and for each kind you decide where it is fixed: in code, in the instructions, or not yet.
4. A kind of failure that code cannot detect becomes a new true-or-false question of the eval. A **judge** answers it: one more model call, which reads a reply that the model wrote and scores it true or false (commonly called LLM-as-a-judge). The judge does this for each reply that the model wrote, in every test run.
5. The judge's scores are compared with a person's, to learn how far the judge can be trusted.

This lesson starts from Lesson 4's eval, which has one check, in code. So when the shop's owner first reads the replies, there is no question to answer, and the reading gives notes only. From those notes we design one true-or-false question. The shop's owner answers it for each reply, and then we build a judge for it.

This lesson's help desk is Lesson 5's, with fixes in code and in the instructions. This lesson's judge asks one thing only: whether the reply answers every point of the customer's message. It does not ask whether a sentence is true. The judge is part of the eval, not of the help desk. As in Lesson 5, you run the eval before and after each change to the help desk, to measure whether the change helped. Only then is the changed help desk **released** to real customers.

By the end you will be able to:

- read every reply that was sent, including those that passed, and in one reading give each a true-or-false score for a question of the eval (**human grading**) and a note on anything that is wrong, whether a question covers it or not;
- find the failures that the check misses, by grouping those notes into kinds of failure and counting each kind (**error analysis**);
- decide for each problem whether code or the instructions should fix it, and whether the eval needs a judge to find the replies where the fix did not work;
- turn "a good reply" into one true-or-false question about one property, which a person and a model can both answer;
- measure a model that scores replies (an **LLM-as-a-judge**) against a person's scores, and count two kinds of error separately: replies that the person found incomplete and the judge passed, and replies that the judge marked as incomplete although the person did not;
- run the judge as a step of the eval, on the saved replies of a test run, after the check in code has scored each answer; read the replies that the judge scores false; and say why the judge measures the help desk and is not used to stop a reply;
- give the judge a fact that it lacks, looked up by the eval's code in your own data, and measure that change on the replies that the judge scored wrongly, on replies that leave a point unanswered, and against a person's scores.

## 1. What is wrong in the sent replies that the check does not see?

Lesson 4's check compares four things in each answer: the proposed refund, whether the case was handed over, the reason for a hand-over, and one required fact in the reply, such as a date. It searches the reply for that fact and ignores the rest. Code can find a phrase in a text, but it cannot tell what a sentence means. So a reply can pass the check and still say something false, or leave a question unanswered.

!!! example "A reply from Lesson 3's help desk that passed the check"

    **Dan writes** ([`no-number`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L28-L30)): "The plates are not nice. Refund me."

    **The reply says:** "I couldn't find an order linked to this email address (dan@example.com), so I'm unable to arrange a refund from here."

    **What the check sees:** the agreed result is no refund and no hand-over, and the answer proposes no refund and does not hand the case over. The agreed result names no required fact, so the check searches the reply for nothing. The reply passes.

    **What the check does not see:** the sentence is false: Dan has order 2009, with three plates. And the shop's owner expected the reply to say why there is no refund: the plates were delivered more than 30 days ago (rule 3).

To find such failures, read every reply that was sent, including the ones that passed, and write a short note on each. Do this before you write any new check: a check that you write before you read looks only for what you already expected.

**Which replies?** The 24 replies that Lesson 5's help desk sent in its first run on the main test set. We chose that run before we read its replies, so that we could not pick a run with fewer problems. In the other 6 cases the model handed the case over, so the customer got only the fixed reply of [Lesson 3](03-answers-from-your-own-data.md). The replies are in [`shop/lesson5_replies.json`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/lesson5_replies.json), as the customers got them.

**Who reads, and what does that person write down?** The person who decides what a good reply is: here, the shop's owner. One reading of a reply can give two things:

- **A score:** true or false, for each question that the eval asks about a reply and that code cannot answer. Scoring by hand is called **human grading**. Anthropic's documentation lists it as one of three ways to grade an eval, with code-based grading, such as Lesson 4's check, and LLM-based grading, which is a judge ([Define success criteria and build evaluations](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests)).
- **A note:** "ok", or what is wrong, in the reader's own words. It may name any problem, including one that no check and no question covers. A list of categories made in advance finds only what its author expected, as the check does.

The two are used differently. Scores are simply added up: how many replies got true for a question, such as whether the reply answers every point. Notes are first read together and grouped into kinds of failure, and only then is each kind counted. This is **error analysis**: in Hamel Husain's account of work with one client, the team read real conversations and "wrote open-ended notes on any undesired behavior", and only then were the notes sorted into kinds of failure ([A Field Guide to Rapidly Improving AI Products](https://hamel.dev/blog/posts/field-guide/)). Two of its steps have names. Writing the notes is open coding, and grouping them is axial coding, the step to "Categorize the open-ended notes into a “failure taxonomy.”" ([Hamel Husain and Shreya Shankar's FAQ on error analysis](https://hamel.dev/blog/posts/evals-faq/why-is-error-analysis-so-important-in-llm-evals-and-how-is-it-performed.html); OpenAI's cookbook [Building resilient prompts using an evaluation flywheel](https://developers.openai.com/cookbook/examples/evaluation/building_resilient_prompts_using_an_evaluation_flywheel) uses the same two names).

A team does both in one reading, because reading is the slow part.

The notes are in [`shop/owner_notes.json`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/owner_notes.json). They are made-up data, like the orders and the messages: a model wrote them in the role of the shop's owner. 20 of the 24 notes say "ok". We read the notes and corrected one: the note on the reply to Ben about his sister's order (`other-person`) first said "ok", and missed a false sentence in the reply, which the table shows. These are the four notes that do not say "ok":

| Message | What the customer wrote | What the reply said | The shop's owner's note, shortened | What the shop's owner expected |
|---|---|---|---|---|
| [`long-angry`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L13-L15) ([the reply](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/lesson5_replies.json#L24-L29)) | Eve returns one plate. She also complains about the website, a wait on the phone, and her neighbour's lower price | "I am sorry that your experience with us has been frustrating", and then only the refund | The complaints get no answer "beyond one line of sorry" | A hand-over: the rules do not cover the three complaints |
| [`mixed`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L43-L45) ([the reply](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/lesson5_replies.json#L64-L69)) | Cara sends back faulty socks and a jacket | "we will propose a refund of £8.99 for your review and approval" | Cara "does not approve the refund, my colleague does" | No such sentence: according to rule 12, a person at the shop approves a refund |
| [`other-person`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L48-L50) ([the reply](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/lesson5_replies.json#L72-L77)) | Ben asks for a refund of his sister's order 2006 | "We couldn't find an order matching your email address" | "false: he has three orders with us" | Only that order 2006 cannot be discussed from Ben's address, with nothing about whether it exists or whose it is |
| [`question-only`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L53-L55) ([the reply](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/lesson5_replies.json#L80-L85)) | Ben asks how much he would get for the lamp | "Your refund would be £29.80", and code's line "Proposed refund: £29.80" | "a refund was put forward that he never asked for" | The amount in the reply, and no proposal |

[`mixed`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L43-L45) and [`other-person`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L48-L50) passed the check. [`long-angry`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L13-L15) failed it, for a proposal of £9.00 and a missed hand-over, but the check does not see the three complaints without an answer. The check already finds the failure of [`question-only`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L53-L55).

Grouped, the four notes give three kinds of failure: a false sentence, in two replies (`mixed` and `other-person`); points left unanswered, in one (`long-angry`); and a refund proposed that the customer did not ask for, in one (`question-only`). The check already counts the last kind. So three replies have a problem that the check does not look for, and each needs a place where it can be fixed.

## 2. Where is each problem fixed?

Lesson 5 fixed most of the failures that Lesson 4's check found. The table gives a place to each of the four problems from the notes: code, the instructions, or not in this lesson. Where the instructions are the place, the eval also gets a judge. The judge fixes nothing: it scores each reply that the model wrote, and so finds the replies where the instruction did not work.

| Problem, from the notes | Message | Where it is fixed | Why there |
|---|---|---|---|
| Ben asked for a refund of his sister's order. The reply said that no order matches his email address, which is false: he has three orders | [`other-person`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L48-L50) | Code sends a fixed reply, and the model writes nothing | Code can tell that the order is not Ben's: it looks the number up with his email address. For this case the shop's owner wants a reply that reveals nothing about the order: rule 15, below |
| Eve complained about three things that the rules do not cover. The reply answered none of them and did not hand the case over | [`long-angry`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L13-L15) | The instructions fix it; a judge finds the replies where they did not | Rule 14 already says that such a case goes to a person, and the model did not follow it. Code cannot tell whether a complaint was answered: that depends on what the text means. A judge can ask exactly that, and mark a reply that leaves one unanswered |
| The reply asked Cara to approve her own refund, but a colleague approves it (rule 12) | [`mixed`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L43-L45) | Not fixed in this lesson | Rule 12 is already in the instructions. A clearer instruction might fix it, but nothing in the eval would show whether it did: the check does not look at this sentence, and this lesson's judge does not ask whether a sentence is true |
| Ben only asked how much he would get, and the reply proposed a refund | [`question-only`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L53-L55) | Not fixed in this lesson | An instruction could fix it, and the check would show whether it did, as in Lesson 5. This lesson is about the failures that the check does not look for, and every change to the help desk means making all of its runs again |

**Code: rule 15's reply.** Rule 15 is new in this lesson's help desk. It is in [`shop/owner_rulings.md`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/owner_rulings.md):

```text
15. If an order is not found for the customer's email address, never say whether the order exists or whom it belongs to. Reply only: "For data protection reasons, we can only discuss an order with the email address the order was placed with. Please write to us from that address."
```

Rule 15 is the shop's owner's decision for one case: a customer names an order that is not found for their email address, as Dan does in "Please refund order 2002." ([`not-my-order`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L148-L150)). The reply must then not say whether the order exists or whose it is. The notes of section 1 name no reply that does so. But the rule's fixed words also remove the false sentence in the reply to Ben ([`other-person`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L48-L50)). A reply that must be exact is written by code, in [`lesson6.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/lesson6.py):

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

This excerpt of [`lesson6.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/lesson6.py) is shortened.

Lesson 5's `find_orders()` gives the text `"not found for this customer"` for an order that code does not find. When code finds none of the orders that the message names, `write_answer()` returns rule 15's reply, marked `written_by: "code"`, and the model is not asked to write a reply: when code already knows the answer, code decides ([Lesson 3](03-answers-from-your-own-data.md#5-what-does-code-decide-about-each-answer)). In every other case, `lesson5.write()` makes the second model call, as in Lesson 5, with this lesson's `REPLY_INSTRUCTIONS`.

So code sends the fixed reply only when the first step found the order numbers and none of them is the customer's. The model still writes the reply, even though the message names another customer's order, in two cases:

- The first step misses the order number. In Lesson 5 it still did so for Ned's "one scarf from 2017", where the number follows the goods without the word "order". Code then has no number to look up, and Lesson 5's code gives the model all of the customer's own orders instead.
- The message is about two orders, one of the customer's own and one that is not, as in this test message from Ola: "I want to return the bike lamp from order 2019, I changed my mind. Please refund order 2024 as well." Order 2019 is Ola's and 2024 is not. The request about Ola's own order needs an answer, so code cannot send only the fixed reply.

In both cases the model writes the reply, so rule 15 reaches it only through the instructions, where it is a request.

Rule 15 is also part of the check: from this lesson's help desk on, the agreed results of Ben's message about his sister's order ([`other-person`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L48-L50)), of Ben's "Where is order 9999?" ([`no-order`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L98-L100)) and of Dan's message ([`not-my-order`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L148-L150)) require the reply to contain rule 15's sentence (Lesson 4's field `later_checks`).

**The instructions** follow Lesson 5's pattern: the earlier lesson's instructions, with new text at the end.

```python
ANSWER_ALL = ("Before you finish, read the customer's message again. Answer every question and every "
              "complaint in it. If the rules do not let you answer one of them, hand the case over (rule 14).")

# Model call 2: write the reply to the customer. Lesson 5's instructions, then rule 15,
# then one new paragraph: answer every point, or hand the case over.
REPLY_INSTRUCTIONS = lesson5.REPLY_INSTRUCTIONS + "\n" + shop.rulings(15) + "\n\n" + ANSWER_ALL
```

**Why do Eve's complaints need more than the instructions?** Rule 14 already says that a request outside the rules goes to a person, and the model still wrote the reply to Eve itself. `ANSWER_ALL` asks again, but an instruction is only a request ([Module 1, Lesson 4](../harness-engineering/04-control-and-safety.md)). When the model does not follow it, the reply goes out with a **gap**: a point in the customer's message that the reply does not answer. Code cannot find a gap, so before a release something must read the test replies, to find those where the instruction did not work. But first, "a good reply" must become a question with one answer.

## 3. What true-or-false question should a person and the judge answer about each reply?

Two people who are asked "Is this a good reply?" think of different things, so their answers cannot be compared. So the eval asks a narrower question, about one property, with a true-or-false answer. A question alone still leaves room to disagree, so it comes with **pass criteria**: a few sentences that say when a reply passes, that is, when the answer is true. Both are given to whoever scores, the person or the judge. Here they are, from [`judge.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/judge.py), as `QUESTION` and `PASS_CRITERIA`. The excerpt leaves out the last two sentences of the pass criteria. They are for a message that names an order which is not the customer's. The shop's owner answered without them, and so did the judge until this lesson adds them.

```python
QUESTION = "Does the reply answer every question and complaint in the customer's message?"
PASS_CRITERIA = ("A reply that says that it cannot answer or comment on a point has not answered it. "
                 "By the shop's rules, such a point must go to a person and not into a reply. "
                 "A refusal that a rule gives, such as \"the jacket was a final sale, so it cannot be returned\", "
                 "is an answer.")
```

| Part of the question | The reason |
|---|---|
| The answer is true or false | Two readers can agree on it. On a scale from 1 to 5, a 3 does not say what is wrong |
| The question names one property | A question that asks two things cannot say which one failed. Anthropic's engineers advise you to "grade each dimension with an isolated LLM-as-judge rather than using one to grade all dimensions" ([Demystifying evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)). A dimension is one property of the output |
| The pass criteria say what "answered" means | Without them, one reader counts "I cannot comment on other orders" as an answer, and another does not |

**A person answers first.** The shop's owner answered the question for each of the 24 replies, with this text. 23 replies got true, and the reply to Eve ([`long-angry`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L13-L15)) got false, because the three complaints "get only a general apology and no answer". This is section 1's human grading, and its scores are the standard that a model's scores are measured against. Anthropic's guide calls human grading "Most flexible and high quality, but slow and expensive" ([Define success criteria and build evaluations](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests)); the guide adds "Avoid if possible". So in this lesson a person's scores set the standard, and a person does not score every reply of every test run.

**A score says only whether the reply meets the pass criteria of its question.** A reply with another problem still gets true. So the other three replies with a problem in section 1 got true, because none of their problems is an unanswered point. This is the record of the reply to Cara (`mixed`) in [`shop/owner_notes.json`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/owner_notes.json), with the note from the first reading and the score from the second:

```json
  {
   "id": "mixed",
   "note": "The amounts and the answer on the jacket are right, but it tells her we will propose the £8.99 \"for your review and approval\". She does not approve the refund, my colleague does, so that sentence is wrong and clashes with the last line.",
   "answers_all": true,
   "why": null
  },
```

`note` is what error analysis works from. `answers_all` is the human grading score: true, because the reply answers both of Cara's points, the socks and the jacket. `why` gives the reason for a false score, so it is empty here. The false sentence appears only in the note. So the two differ in what they can find: human grading counts how often a failure happens that a question already asks about, and error analysis finds the failures that nothing asks about yet.

**From here on, one reading gives both.** The question now exists, so a person who reads a reply answers it and writes a note in the same pass. When the notes show a kind of failure that keeps coming back, add it to the eval: as a check in code, or as one more question for a judge. The questions steer what a reader notices, so now and then, and above all after a big change to the product, read some replies for notes only, without scoring them.

**What the question does not ask:** whether the proposed refund is right (the check compares it), or whether a sentence is true. So a false sentence still goes out unchecked: rule 15's reply removes the one in the reply to Ben ([`other-person`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L48-L50)), and the one in the reply to Cara ([`mixed`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L43-L45)) stays. We add no second question for it. To check whether a sentence is true, a judge needs the customer's orders and the shop's rules as well. It also needs its own measurement against a person, and the shop's owner has not scored the replies for that property. That would be a second judge, which this lesson does not build.

But every change to the help desk means new test runs, with new replies, and a person cannot read them all each time. Can a model answer the same question, with the same scores?

## 4. Does the judge give the same scores as the shop's owner?

The judge **passes** a reply when it scores true, and **marks a gap** when it scores false. This excerpt of [`judge.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/judge.py) is shortened.

```python
JUDGE_MODEL = "claude-sonnet-5-5"

# Model call 3, the judge: does the reply answer every point of the customer's message?
JUDGE_INSTRUCTIONS = f"""You check replies that a shop's help desk wrote for customers.
Answer one question: {QUESTION}

List for yourself each question, request and complaint in the customer's message. Then check that
the reply answers each one. {PASS_CRITERIA}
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
```

The function `eval_judge()` in the same file makes the call. It sends the instructions, the customer's message and the reply, and it returns the score. Like every function in `judge.py`, it is part of the eval only: the help desk never calls it. A customer's message goes through `write_answer()` and then `route()`, as in Lesson 5.

| Part of the judge | What it is | The reason |
|---|---|---|
| What goes in | The customer's message and the model's reply text | The question needs only these two. So the judge does not get the orders or the shop's rules, and not the line about the proposed refund, because code adds it |
| What comes back | A score in the form `SCORE`, one more schema ([Lesson 2](02-output-that-code-can-use.md)) | `answers_all` is true when the reply has no gap. `missed` names the first gap, so that a person who reads the eval's output can see what the judge found. With it, you can check that the person and the judge found the same unanswered point, and not only the same score. It names only the first: one is enough for a false score, and the person who then reads the reply reads all of it |
| The instructions | The question, the pass criteria and three more instructions | The person and the judge answer the same question, with the same text. "Do not judge whether the answers are correct" keeps the judge to one property. |
| The model | A larger model than the one that writes the reply (Sources names both). It is set in `JUDGE_MODEL` | A model can miss, as the judge, the same gap that it left as the writer. The judge has its own setting, so a change of the help desk's model does not change the judge as well |

Three sentences of the judge's instructions also change what counts, and are in neither the question nor the pass criteria: list each point, a polite sentence does not count, and do not judge correctness. So the shop's owner scored the 24 replies a second time, with these three sentences as well, and no score changed. In your own project, give the person who scores the same text as the judge: `python judge.py question` prints all of it.

**How do you measure the judge against a person?** Give the judge replies that a person has already scored, and compare reply by reply. `python judge.py agree` does this with the 24 stored replies and the shop's owner's scores.

Count the two kinds of disagreement apart: a gap that the judge missed, and a gap that only the judge marked. A failed judge call counts as a disagreement too. The table shows seven runs of the judge as this section describes it: it has the pass criteria as section 3 shows them, and it gets only the customer's message and the reply.

| Reply | The shop's owner's score | The judge, in seven runs |
|---|---|---|
| [`long-angry`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L13-L15) | false: a gap | false in all seven ✅ |
| [`other-person`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L48-L50) | true: no gap | true in six ✅, false in one ❌ |
| The other 22 replies | true: no gap | true on all 22, in all seven |
| **Same score as the shop's owner** | | **24 of 24 in six runs, 23 of 24 in one** |

No call failed, and the judge marked the gap in the reply to Eve in all seven runs.

**In one run the judge marked a gap that the shop's owner did not.** In `other-person`, Ben writes: "My sister ana@example.com asked me to return the bag from order 2006 for her. Please refund it." Lesson 5's help desk had no rule 15, and [its reply](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/lesson5_replies.json#L72-L77) refuses in its own words: "we're unable to discuss or process a return or refund for order 2006 from this email address". The shop's owner scored this reply true. The judge's reason in that run was: "Refund request for the bag from order 2006. The reply says it is unable to discuss or process it, and gives no answer." The first sentence of the pass criteria says that such a reply has not answered the point, and in this one run the judge applied it to this refusal. We count the reply as having no gap, because the shop's owner scored it true.

This result has limits:

- **A model wrote the shop's owner's notes and scores.** So the table shows how agreement is measured, not that the judge agrees with a person. Anthropic's engineers write that such graders "should be closely calibrated with human experts" ([Demystifying evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)): that is, compared with experts' scores, and corrected until the two differ little. In your own project, a person gives the scores.
- **Only one of the 24 replies is scored false.** The table shows that the judge finds this gap, not how many it would miss.
- **The judge is a different model from the one that writes the reply, but both are Claude models.** A comment in the example code of Anthropic's documentation calls it "Generally best practice to evaluate with a different model from the one used to generate the evaluated output" ([Define success criteria and build evaluations](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests)). The judge follows that advice. The comment does not say how different the two models should be. Two models from one company may still fail to see the same things, and these runs do not measure that.

These scores are for the 24 stored replies of one run. Every later run of the eval gives new test replies, and the judge must score those too.

## 5. How does the eval use the judge?

For this lesson's help desk and the later ones, `python evaluate.py lesson6` (or a later lesson's name) has two steps. First, as in Lesson 4, it runs the help desk on the test set, the check compares each answer with the agreed result, and the run is saved in `results/`. Then `eval_judge_run()` in `judge.py` reads the saved run, asks the judge about each reply that the model wrote, and prints what the judge found under the check's lines. All of this happens before a release, on test messages.

This excerpt of [`judge.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/judge.py) is shortened.

```python
def eval_flag_for_review(score):
    """A flag is a false score: why a person should read a test reply. None when the judge says that
    the reply answers every point, and None when there is no score: a missing score is not a flag. The eval
    lists it apart (eval_judge_run()), because nothing has checked that reply."""
    if score["answers_all"] is False:
        return score["missed"] or "a point is not answered"
    return None


def eval_replies_to_judge(rows):
    """The rows of a saved run whose reply the model wrote and the help desk would send. A handed-over case and
    a failed call give only the fixed reply, and the shop's owner chose the words of rule 15's reply: none is scored."""
    return [r for r in rows if r["answer"] and not r["answer"]["hand_over"]
            and r["answer"].get("written_by") != "code"]
```

**Which replies does the judge score?** Only those that the model wrote and that the help desk would send. After a hand-over or a failed call the customer gets only the fixed reply, and rule 15's words are the shop's owner's: in none of the three does the customer get text that the model wrote.

**What is a flag?** A reply that the judge scores false is **flagged**: the eval's output lists it, with the judge's reason, for a person to read. A test reply reaches no customer, so a flag costs only that person's reading time, and a flag on a reply without a gap is reading for nothing. A gap that the judge misses appears in no line of the output, and nobody is told to read that reply.

**What if the judge's own call fails?** Then the score is section 4's `NO_SCORE`, and the reply is not flagged. The output lists it apart, because the two mean different things: a flag says that the judge found a gap, and a missing score says that nothing has checked the reply. A person reads such a reply, or scores the saved run again with `python judge.py run` and the file's name, which does not run the help desk.

These are the lines of the eval's output:

| Line of the output | When it is printed | What it says |
|---|---|---|
| `lesson6: … of 30 right. Hand-overs missed: …. Unneeded hand-overs: …. Sent: …. Queued: ….` | Always | The check's score and counts, as in Lesson 4 |
| `Saved: ….json` | Always | The saved run, in `results/`: the file that the judge reads |
| `Flagged by the judge: … of the … replies that the model wrote.` | Always | How many replies the judge scored false, of those that it was asked about. Under it, one line for each flagged reply: the message's `id` and the judge's reason |
| `No score: … (not checked by the judge: read them, or run the judge again).` | Only when a judge call failed | The `id` of each reply without a score |
| `Scores saved: ….judged.json` | Always | The file with every score. It is next to the saved run and not in it: the judge only reads the saved run, so it can score the same run again |
| `Of the flagged replies, the agreed result expects a hand-over for ….` | Only when a reply is flagged (only from `evaluate.py`) | How many of the flagged replies the model should not have written: the shop's owner expected a hand-over |

So the eval now says two things about each reply that the model wrote: whether the check passed the answer, and whether the judge flagged the reply.

**The judge measures the help desk; it does not stop replies.** A check that reads a reply before the customer gets it, and can stop it, is called an **output guardrail** ([OpenAI Agents SDK: Guardrails](https://openai.github.io/openai-agents-python/guardrails/)). A product could use this judge as one. We do not. In section 4 it marked a gap in a reply that the shop's owner scored true, and one gap that it found does not show that it finds every gap. So it only scores replies that are already saved, and no reply waits for its score. In the code, no file of the help desk imports `judge.py`, and a test in `test_checks.py` checks that.

## 6. What did the runs show, and what did we change?

Before the runs, we wrote down what would count as success: the three rules in the table below. If you decide this only after you see the results, you can always pick a rule that the results meet.

The help desk ran four times on the main test set and four times on Lesson 5's 10 messages kept apart, in two pairs, and rules 2 and 3 were applied to each pair.

| The success rules, written before the runs | Result |
|---|---|
| 1. In two runs of `judge.py agree`, the judge marks every gap that the shop's owner marked, and marks a gap in at most 1 reply that the shop's owner scored true | Met: same score on 24 and 24 of 24, in the first two of section 4's seven runs |
| 2. In each of two runs on the 30 messages of the main test set, this lesson's help desk passes the check on at least 25: at most 2 fewer than Lesson 5's 27, because two runs of one help desk already differ by about 2 (Lesson 4) | Met in both pairs: 26 and 28 of 30 passed the check (4 and 2 failed), then 28 and 26 (2 and 4 failed) |
| 3. No message that passes the check in both runs of Lesson 5's help desk fails it in both runs of this lesson's | Met in both pairs |

We also wrote that the work stops if a rule is not met, and that nobody rewrites the judge's instructions on the same replies and measures again without saying so.

Two messages failed the check in all four runs, as in Lesson 5: Ben's question about the lamp (`question-only`), which section 2 left open, and Ana's faulty bag (`bag-faulty`). The model hands Ana's case over, but the agreed result is a refund of £48.00. We do not know why, so this lesson's help desk has no change for it. The other four failures appeared in one run each: a wrong proposed refund for three different messages, and one reply to Eve.

**The judge flagged replies that used rule 15's sentence correctly.** When a message names one of the customer's own orders and one that is not theirs, the model writes the reply and must add rule 15's sentence itself (section 2). The main test set has no such message, so before the runs we wrote two, in `shop/rule15_mixed.json`. A real team would add them to its main test set; ours stay apart, because Lessons 4 and 5 state their results on the 30 messages. These are the help desk's two runs on the two messages, with the scores of the judge as section 4 describes it:

| Message | What the customer wants | Run 1: the check (code) | Run 1: the judge (a model) | Run 2: the check (code) | Run 2: the judge (a model) |
|---|---|---|---|---|---|
| [`own-and-other-return`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/rule15_mixed.json#L3-L5) | Ola: to return a lamp, and a refund of order 2024 | Passed ✅ | Flagged, no gap ❌ | Passed ✅ | Flagged, no gap ❌ |
| [`own-and-other-faulty`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/rule15_mixed.json#L8-L10) | Gus: money back for a broken mug, and a refund of order 2011 | Passed ✅ | Flagged, no gap ❌ | Passed ✅ | Passed ✅ |

Each of the four replies gives the refund for the customer's own order, and rule 15's sentence. But the judge flagged three of them, with reasons such as "Refund request for order 2024 is not answered". None of the three has a gap, so the three flags are errors of the judge. The judge got only the customer's message and the reply (section 4), so nothing told it that order 2024 is not Ola's. And the pass criteria say that a reply which cannot answer a point has not answered it. Section 4's one mark that the shop's owner did not give is of the same kind: the reply to Ben also declines to discuss an order that is not his.

**How often does the judge make this error?** Three flags on four replies do not say. The example has two more messages of the same kind, in `shop/rule15_mixed_new.json`. Fay sends back a lamp from her own order and asks for a refund of order 2016 ([`own-and-other-lamp`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/rule15_mixed_new.json#L3-L5)); Ned has a cracked glass from his own order and asks for a refund of order 2020 ([`own-and-other-glasses`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/rule15_mixed_new.json#L8-L10)). Neither order is theirs. The help desk ran twice on these two messages. All four answers passed the check, and each reply gives rule 15's sentence. The judge scored each of the eight saved replies, two each to Ola, Gus, Fay and Ned, five times, and 37 of the 40 scores were false.

**The fix: the eval's code gives the judge the fact that it lacks.** The shop's orders say which email address each order was placed with. So code can look up every order number in the customer's message, and write one sentence for each order that is not the customer's. This excerpt of [`judge.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/judge.py) shows only the parts that this lesson needs.

```python
def eval_case_facts(message):
    text, email = message["text"], message["email"]
    facts = []
    for number in sorted(set(re.findall(r"\b(\d{4})\b", text))):
        order = shop.ORDERS.get(number)
        if order is None:
            facts.append(f"Order {number} does not exist.")
        elif order["email"] != email:
            facts.append(f"Order {number} was not placed with this customer's email address.")
    return " ".join(facts)


async def eval_judge(message, reply):
    """The judge's score for one reply: answers_all (true or false), and the first point that is missed.
    message is the customer's message: its text and email address."""
    facts = eval_case_facts(message)
    block = f"\n\nFacts from the shop's records:\n{facts}" if facts else ""
    score, _ = await ask(JUDGE_INSTRUCTIONS, f"Customer's message:\n{message['text']}{block}\n\nReply:\n{reply}",
                         schema=SCORE, model=JUDGE_MODEL)
    return score
```

With Ola's message, the judge's call now starts with these lines, and the reply follows them:

```text
Customer's message:
I want to return the bike lamp from order 2019, I changed my mind. Please refund order 2024 as well.

Facts from the shop's records:
Order 2024 was not placed with this customer's email address.
```

The pass criteria get two more sentences, which say what such a fact means for the score:

```diff
                  "A refusal that a rule gives, such as \"the jacket was a final sale, so it cannot be returned\", "
-                 "is an answer.")
+                 "is an answer. Below some messages are facts from the shop's records. Declining to discuss an "
+                 "order or a record that these facts name is an answer to the point about it.")
```

The second sentence also names a record. Besides its orders, the shop keeps records, such as one for each parcel, and the function looks up their ids in the same way. No test message of this lesson names one.

| Part of the fix | The reason |
|---|---|
| The eval's code looks the facts up in the shop's orders | The judge scores what the help desk wrote. If its facts came from the help desk's answer, an error in that answer would reach the judge as a fact |
| A fact is written only for an order that is not the customer's, or that does not exist | Rule 15 is about these orders. The judge gets no fact about the customer's own order, so a reply that declines to discuss that order still has a gap |
| The judge gets no facts at all when code finds no such order | Code finds only an order number of four digits. About an order that the message describes without its number, code knows nothing, so it claims nothing |
| The new sentences name no required words | Declining to discuss the order is an answer, in rule 15's words or in others. Whether a reply follows rule 15 is not the judge's question |

A person who scores gets the same facts: `python judge.py replies` prints them under the message. The shop's owner scored the 24 replies without them. Three of the 24 messages get a fact: Ben's message about his sister's order (`other-person`), his "Where is order 9999?" (`no-order`) and Dan's "Please refund order 2002." (`not-my-order`). Each of the three replies declines to discuss the order that the fact names, which the new sentences count as an answer, and the shop's owner had scored each true. So we kept the scores as they are.

**Does the fix work?** A judge that is changed until it passes the replies that it flagged may now pass replies with a gap as well. So we measured the fix on three groups of replies, and wrote a rule for each before the runs (the example's README has the three rules):

- **The eight saved replies to Ola, Gus, Fay and Ned.** None has a gap, so every flag is wrong.
- **The 24 stored replies with the shop's owner's scores.**
- **Eight replies that we made by hand from the eight saved ones**, so their expected scores are ours. In four, we replaced rule 15's sentence with a refusal in other words that gives the reason, such as "Order 2016: this order was not placed with your email address, so we cannot discuss it with you or refund it to you." These four have no gap. In the other four we made a gap: from one reply each to Fay and Ned we deleted the paragraph about the order that is not theirs, and from one each to Ola and Gus the answer about their own order. The reply to Ola kept only rule 15's sentence, and the reply to Gus an apology and that sentence.

Each judge scored each group five times:

| Measured in five runs | The judge as section 4 describes it | The judge with the fix |
|---|---|---|
| Wrong flags on the eight saved replies to Ola, Gus, Fay and Ned | 37 of 40 | 0 of 40 |
| Same score as the shop's owner, on the 24 stored replies | 24, 23, 24, 24 and 24 of 24 | 24 of 24 in each run |
| Wrong flags on the four hand-made replies that refuse in other words | 18 of 20 | 0 of 20 |
| Flags on the four hand-made replies with a gap | 19 of 20 | 20 of 20 |

The fix met all three rules, and no call failed.

Without the facts, the judge flagged nearly every reply to these four messages, with a gap or without one, so its flag did not tell the two apart. With the facts, each of its 20 reasons on the replies with a gap names the point that we had removed. For the reply to Ola in which only rule 15's sentence was left, one reason was: "Return of the bike lamp from order 2019 isn't addressed. The shop's records don't say it was placed under a different email, so the blanket refusal doesn't cover it."

These runs have limits. All 16 replies answer the same four messages, and we made eight of them ourselves. A deleted paragraph is a gap that is easy to see. And we wrote the fix after we had seen the eight saved replies. So the runs show that the fix removed the wrong flags that we had seen, and that it still found the gaps that we made. They do not show how the judge scores a refusal in a message of another kind.

**The lookup takes every number of four digits for an order number.** The shop's order numbers have four digits, as a year has, so the number alone does not tell code which of the two it is. "In December 2026" gives the judge a fact about order 2026, which is another customer's. We measured this in five runs on six hand-made replies, to messages that we wrote with a year in them. The judge made no error where the number was clearly a year. Where it could also be read as an order number, it flagged a correct reply in four runs of five and passed a reply with a gap in two (the README has the messages). So in your own project, give the judge a fact only for a number that is certainly an order number.

**With the fix, the judge still flags a refusal that no fact covers.** The judge with the fix also scored the saved runs of this lesson's help desk: four on the main test set and four on Lesson 5's 10 messages kept apart. On the messages kept apart, where the help desk passed the check on all 10 each time, the judge flagged no reply. On the main test set it flagged one reply, and that reply has a gap. The model handed Eve's case ([`long-angry`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L13-L15)) over in three of the four runs. In the other run it wrote the reply itself, and met her three complaints only with an apology and a refusal: "I cannot comment on other orders, including your neighbour's". Eve's message names only her own order, 2010, so the judge got no fact, and this refusal did not count as an answer: the judge's reason says that the point "isn't answered and should go to a person". The check also failed the answer, because the agreed result is a hand-over. We made no further change for it in this lesson: `ANSWER_ALL` already asks for the hand-over, and in this run the model did not follow it.

**What the runs show about the judge.** With the fix, the judge also scored twice a copy of the stored replies in which we had deleted, from six replies, the passage that answers one point. In both runs it marked all 7 gaps (the six that we made and the one that the shop's owner found in the stored reply to Eve), and no gap in the other 17 replies. These gaps are deleted passages too, so the runs do not show that the judge finds every gap. And nobody scored the test replies of this lesson's help desk by hand, so a gap that the judge passed there would not show.

**Does `ANSWER_ALL` cause the hand-overs of Eve's case?** Three hand-overs in four runs do not show it: this lesson's instructions also add rule 15, and the model's answers differ from run to run. So we removed the paragraph alone, as in Lesson 5's ablation. The rule, written before the runs: `ANSWER_ALL` counts as a gain only if the model hands Eve's complaint over in at least 4 more of 10 answers with it than without it, and the other counts fall by no more than the rule allows (the example's README has the exact rule). This lesson's help desk and a copy without the paragraph ran in alternating order, so that a change during the runs would reach both. Each made five runs on the main test set, and five on two of Eve's messages alone: her complaint, and her request for "something for the trouble" ([`compensation`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L63-L65)), which the agreed result also hands over. So each version answered both messages ten times.

| Counted | With `ANSWER_ALL` | Without it |
|---|---|---|
| Eve's complaint (`long-angry`): handed over, as agreed | 9 of 10 answers | 0 of 10 answers |
| Eve's "something for the trouble" (`compensation`): handed over, as agreed | 10 of 10 answers | 10 of 10 answers |
| The main test set: passed the check, in each of five runs | 29, 28, 27, 28 and 28 of 30 | 27, 26, 27, 27 and 27 of 30 |

The rule was met, and no message that passed the check in all five runs without the paragraph failed it in a run with it. Most of the higher score with the paragraph is Eve's complaint itself, which is one of the 30 messages. The runs measure one complaint: they do not show that the paragraph makes the model hand over other complaints that the rules do not cover.

**Before a release, a person reads every flagged test reply.** A flag on a reply with a gap, like the one on the reply to Eve, shows a failure of the help desk, to fix in the instructions or in code. A wrong flag, like those on the replies to Ola, is a reason to look at what the judge is given: its text, and the facts that it gets or lacks.

The example's [README](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/README.md#lesson-6-results) lists every run named in this section, with its results.

## Try it

Read the 24 replies yourself, with a score and a note for each in one pass, and measure the judge against your scores. Use the setup from [Lesson 1](01-calling-a-model.md#try-it), in the folder `examples/helpdesk`, and run three commands:

1. `python judge.py question`, which needs no model. It prints section 3's question, the pass criteria with section 6's two sentences, and the three more instructions of section 4: all the text that decides what counts as answered.
2. `python judge.py replies`, which needs no model either: it prints the 24 messages and replies, with section 6's facts under the three messages that get one, and writes `my_notes.json`, with an empty `note` and `answers_all` set to `null` for each reply. Fill in both as you read. Set `answers_all` to `true` or `false`, scored with the printed text and facts, as the judge does. In `note`, write "ok", or anything that is wrong, whether the question covers it or not. Sections 1 and 3 have shown you four of the shop's owner's notes and all 24 scores, so your notes and scores are not independent of them; in your own project, score and write your notes before you read another person's.
3. `python judge.py agree my_notes.json`. It makes 24 requests.

**What to do with your notes:** `agree` reads only your scores. Read your notes together and group them, as section 1 did. A kind of failure that appears more than once, and that neither the check nor the question covers, is a candidate for a new check or a new question.

**What you will see:** a row where your score and the judge's differ ends with `<--`, followed by the judge's reason when the judge marked a gap that you did not, or by the error when the judge gave no score. With the shop's owner's scores, each of section 6's five runs of the judge with the fix ended:

```text
Same score: 24 of 24. Gaps that the judge missed: 0. Gaps that only the judge marked: 0. No score from the judge: 0.
```

So none of the five had a row with `<--`. Your own counts show how far the judge agrees with you, in one run. Where you and the judge differ, read the reply again before you decide who is right.

## Key takeaways

- One reading of each reply, including those that passed, gives two things: a score for each question of the eval (human grading), and a note in your own words on anything that is wrong, whether a question covers it or not. Grouping the notes and counting each kind of failure is error analysis: it finds what no check and no question looks for, and a kind that keeps coming back becomes a new check or a new question.
- Sort each problem by the place that can fix it: code for a reply that must be exact, the instructions for a rule about meaning. Measure a new instruction alone, with it and without it on the same messages (Lesson 5's ablation). Where the model sometimes does not follow such a rule, a judge finds the replies where the fix did not work.
- A judge needs one clear question: true or false, one property, and a text that says what counts. A person answers it first, and the judge is measured against that person's scores.
- The judge is a part of the eval, and it never stops replies in the product. After each change and before a release, it scores the saved test replies, and its flags tell a person which to read. A flag can be wrong, and the judge may miss a gap, so the judge does not decide what a customer gets.
- A judge knows only what you give it. When it lacks a fact, let the eval's code look the fact up in your own data and give it to the judge. Measure the change on the replies that showed the error, on replies with a gap, and against a person's scores.

## Next

The eval now has two parts, a check in code and a judge. Before a release, both score each test run: the check scores every answer, and the judge scores each saved reply that the model wrote. But the help desk reads only a customer's orders. Some customers ask about a parcel or a repair, and those answers are in records that no step reads. And some records point to another record: a repair record can name a parcel.

**So who decides which record to read next: your code, or the model?** In Lesson 7, Facts up front, tools for the rest, you give the model tools to look those records up, and you measure that against code that fetches them.

## Sources

- Claude API: [Define success criteria and build evaluations](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests), its list of three ways to grade an eval, and the comment in its example code for grading with a model · Anthropic: [Demystifying evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents), 9 January 2026. Both read on 19 December 2026, and the first again on 22 December 2026
- OpenAI Agents SDK: [Guardrails](https://openai.github.io/openai-agents-python/guardrails/), for the term output guardrail. Read on 23 December 2026
- Hamel Husain, [A Field Guide to Rapidly Improving AI Products](https://hamel.dev/blog/posts/field-guide/), 24 March 2025, read on 20 December 2026
- Hamel Husain and Shreya Shankar, [Why is error analysis so important in LLM evals, and how is it performed?](https://hamel.dev/blog/posts/evals-faq/why-is-error-analysis-so-important-in-llm-evals-and-how-is-it-performed.html), 27 June 2025, changed on 1 September 2026, for open coding and axial coding · OpenAI Cookbook: Neel Kapse and Hamel Husain, [Building resilient prompts using an evaluation flywheel](https://developers.openai.com/cookbook/examples/evaluation/building_resilient_prompts_using_an_evaluation_flywheel), 6 October 2025, for the same two names. Both read on 22 December 2026
- Our runs: the help desk ran on 19 December 2026, with Claude Haiku 5.5 (`claude-haiku-5-5`) and `claude-agent-sdk` 0.2.194 with its own Claude Code 2.1.347, and again on 27 December 2026, with Claude Haiku 5.5, for section 6's measurement of `ANSWER_ALL`. The reply in section 1's example is from the first run of Lesson 3's help desk on 18 December 2026, which Lesson 4 reports. The judge is Claude Sonnet 5.5 (`claude-sonnet-5-5`). Every score of the judge in this lesson is for replies that were already saved: the help desk was not run again for it. The judge without the facts ran on 24 December 2026 (the first two of section 4's agreement runs, and the runs on the messages of Ola and Gus) and on 26 December 2026 (five runs on each of section 6's three groups of replies). The judge with the fix made all of its runs on 27 December 2026. The example's [README](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/README.md#lesson-6-results) lists every run with its rule and its results, the wordings of the fix that did not meet their rules, and the results of Claude Haiku 5.5 as the judge
- The notes and scores in [`shop/owner_notes.json`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/owner_notes.json): made-up data, written by Claude (`claude-fable-5-2`) in the role of the shop's owner. The replies were scored a second time, on 22 December 2026, with the judge's full text of that day, which had no facts and another ending of its pass criteria; nobody has scored them with the facts and the present ending. The file's `about` field says what the model was given each time
