# Lesson 4 — Testing a feature that varies

**Module 2 · Building AI features · Version 1.0.2 · Last revised 20 December 2026**

About 20 minutes. Read [Lesson 3](03-answers-from-your-own-data.md) first.

The help desk sends its replies itself. Of the ten that you have read, some told the customer something false, and ten replies cannot say how often that happens.

**So how often does the help desk pass a check of its answers, and why does it fail?** By the end of this lesson you will be able to build a small test for a feature whose output varies, explain each failure, and say what the test does not check. Nobody reads a reply before the customer does, so every failed test case in this lesson is a reply that a customer already has, or a case that went to a colleague although the help desk could have answered it.

## 1. Why can you not test the help desk like ordinary code?

An ordinary test compares a function's result with one exact value, and it passes or fails the same way until the code changes. Neither is true for the help desk. The model words each reply differently, so there is no exact text to compare with. And the same message can be handled correctly in one run and wrongly in the next: in Lesson 3, Dan's message about his faulty kettle ([`both-reasons`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L38-L40)) was queued in two runs and answered in a third, with no change to the code.

The test for such a feature is called an **eval** (short for evaluation). An eval has four parts:

- a set of **cases**: here, customer messages;
- an **agreed result** for each case: what must happen, written down before the run;
- a **check**: code that compares one answer of the model with the agreed result, and gives the case a **score**: here, right or wrong;
- a **score for the run**, over the whole set: "right on 20 of 30 cases", not "passed".

You run the whole eval more than once, because the model's output varies between runs: one success proves little. ([Module 1, Lesson 7](../harness-engineering/07-harness-optimisation.md) makes the same point for a coding agent.)

The agreed result cannot be the text of a reply, because the text changes in every run. So what is it, and who writes it?

## 2. Who decides what the right result is?

The person who knows what a correct reply is decides, not the engineer who builds the test. In the example this is the shop's owner (Lesson 3).

For each of the 30 messages of the **main test set** (the file [`shop/messages.json`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json)), the shop's owner wrote down the **agreed result**. You run this set after every change, as a **regression test**: to see what got better and what got worse. In the code, the set is called `daily`. All 30 agreed results are in the file [`shop/owner_results.json`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/owner_results.json), one entry for each message, matched by the message's `id`. This is the agreed result for Ben's message [`typo`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L3-L5) ("hi i orderd a book (order #2002) n dont want it anymore, can u refund me??"), as one entry in the file:

```json
{
 "id": "typo",
 "order_numbers": ["2002"],
 "refund_pence": 640,
 "refund_order": "2002",
 "hand_over": null,
 "reply_must_contain": null,
 "reason": "Book £15.99 less 10% = £14.40, less the £3 return fee (rule 4). Delivery was free and the lamp that remains costs £37.80, under £50, so £5 is also deducted (rule 5): £6.40."
}
```

This entry describes what must happen, not how the reply is worded. `refund_pence` is the refund that the help desk must propose, or `null` for none. `hand_over` is the reason for a hand-over, or `null` when the help desk must answer the case itself. `reply_must_contain` is a short text that the reply must contain, the **required fact**, or `null` for none. `reason` is for people, who can follow the sum and disagree. Of the 30 entries, 10 expect a proposed refund, 6 expect a hand-over, and 3 name a required fact.

Two more fields name orders. `order_numbers` lists the order numbers that the customer wrote in the message; it can be empty for a message about an order, as in Ana's [`phone-number`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L33-L35). The help desk under test is **Lesson 3's help desk**, in `lesson3.py`. Its first model call, `read_message`, is Lesson 2's step: the **first step**. The eval compares `order_numbers` with what the first step found. `refund_order` is the order of the refund. The eval does not compare it, because the answer form of Lesson 3 has no field for an order. We read the replies instead: in our runs, no proposal with the agreed amount was for another order. Three entries also have `later_checks`, which this lesson does not use.

`reply_must_contain` is part of the test, not of the help desk: the owner writes it when the reply must state a key fact, and the check looks for that exact text in the reply. Most entries have `null`, because the refund and the hand-over already check what matters. A refund is an action; a required fact is information. They differ when a customer only asks: Ben's [`question-only`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L53-L55) asks how much he would get, so the agreed result has no refund, but the reply must say "29.80".

**Which messages should the test set contain?** Messages that look like real customer mail, and that together touch every rule that can go wrong. Our 30 test messages include spelling mistakes, a quoted earlier mail, two orders in one message, no order number, another customer's order, plain questions, faulty goods, and a refund above £100. We wrote them ourselves; a team with a running product takes them from real messages.

**What if the rules do not decide a case?** Dan wrote that his kettle is faulty and that he also does not like its colour. The twelve rules treat faulty goods and a change of mind differently. The engineer does not choose between them. The owner decides, and the owner's decision becomes a new rule, so that the next case of the same kind gets the same result. The file marks such an entry with the words `UNCLEAR CASE` at the start of its `reason`, and the owner's decisions are rules 13 and 14 in [`shop/owner_rulings.md`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/owner_rulings.md):

```text
13. If a customer names goods but gives no order number, and exactly one of their orders has those goods, use that order. If goods are faulty and the customer also gives another reason, the rules for faulty goods apply.
14. If a customer asks for something that the rules do not cover, hand the case to a person. For example: compensation, how or when a refund is paid, the cost of the return parcel, or a phone call. Saying that faulty goods are repaired first (rule 8), and that a colleague arranges the repair, is not a hand-over.
```

The instructions of Lesson 3's help desk have the twelve rules and Lesson 3's definition of `outside_rules`, but not rule 13, nor the examples and the sentence on repair that rule 14 adds. Where an agreed result depends on these, the help desk is tested against a decision that it was never given. Its failures there show which decisions the instructions still lack.

The results are now agreed. Code must compare each answer of the model with them.

## 3. What can code check in an answer?

There are two ways to grade an answer without a person. A **code-based grader** compares fixed values: the check of section 1 is one. Or a second model reads the reply and grades it: this is called **LLM-as-a-judge**, and that model is the **judge**. Use code wherever the value is fixed: its result is the same in every run, and it needs no model call. Anthropic's documentation describes grading with code as "Fastest and most reliable" ([Define success criteria and build evaluations](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests)). The help desk's answer is structured output ([Lesson 2](02-output-that-code-can-use.md)), so the refund and the hand-over are fixed values.

The model's **answer** has three fields (the reply text, the proposed refund in pence, and `hand_over`), and `eval_answer()` in [`evaluate.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/evaluate.py) compares each with the agreed result. `eval_answer()` is used only in the eval: the help desk itself never calls it. A customer's message goes through `write_answer()`, `checked()` and `route()`, as in Lesson 3. This excerpt is shortened and simplified: the file has more lines, for checks that this lesson does not use.

```python
def eval_answer(answer, expected, lesson=99):
    """Only for the eval: compare one answer with the agreed result. Returns a list of problems (empty = right)."""
    problems = []
    if answer["proposed_refund_pence"] != expected["refund_pence"]:
        problems.append(f"refund {answer['proposed_refund_pence']}, expected {expected['refund_pence']}")
    if expected["hand_over"] and not answer["hand_over"]:
        problems.append(f"not handed over (expected {expected['hand_over']})")
    if expected["hand_over"] and answer["hand_over"] and answer["hand_over"] != expected["hand_over"]:
        problems.append(f"wrong hand-over reason ({answer['hand_over']}, expected {expected['hand_over']})")
    if answer["hand_over"] and not expected["hand_over"]:
        problems.append(f"unneeded hand-over ({answer['hand_over']})")
    must = expected.get("reply_must_contain")
    if must and must not in answer["reply"]:
        problems.append(f"reply does not contain {must!r}")
    return problems
```

The parameter `answer` is the model's answer, and `expected` is the agreed result. The third argument, `lesson`, is the number of the lesson whose help desk is tested; it does not change these four comparisons. The function returns the problems, not only right or wrong: the score of the case is "right" when the list is empty, and the problems say why a case failed. There is no partial score, because a reply with one wrong part is wrong for the customer. The function makes four comparisons:

1. **The refund, exactly.** 640 pence is right and 641 is wrong. A proposal where the owner expects none is a problem too.
2. **The hand-over, in both directions.** The second `if` finds a **missed hand-over**: the owner expected a hand-over, and the model did not make one. The fourth `if` finds an **unneeded hand-over**: the model handed over a case that the owner wanted answered. With only the second `if`, a help desk that hands over every case would pass the hand-over check; with only the fourth, one that never hands over would.
3. **The reason of a hand-over.** When the owner expected a hand-over and the model made one, the third `if` compares the two reasons. The reason matters because the colleague works from it: `route()` puts the case into the queue under the model's reason. With `missing_fact` where the owner wrote `outside_rules`, the colleague looks for a fact, and no fact is missing.
4. **The required fact**, as text inside the reply. The check finds the text anywhere in the reply, and does not judge the sentence around it.

The two directions are different failures for the people involved:

| | The model handed over | The model did not hand over |
|---|---|---|
| **The owner expected a hand-over** | Right, if the reason also matches. The customer gets the fixed reply, and a colleague answers | **A missed hand-over.** The model's own reply went out. If it names an amount, the customer has read it |
| **The owner expected an answer** | **An unneeded hand-over.** The customer gets the fixed reply and waits, and a colleague does work that the help desk could have done | Right, if the refund and the required fact also match |

`eval_answer()` reads the model's answer. The customer gets the **reply**, which `route()` of Lesson 3 makes from that answer. So `eval_run()` in the same file, which runs one lesson's help desk on a whole test set and is also only part of the eval, saves three things for each message under the keys `answer`, `route` and `problems`: the model's answer, the route (the reply that the customer got, the queue, and the proposal), and the problems. It also saves what the first step found (`first_step`), and a note when those order numbers differ from `order_numbers` (`first_step_note`). The note does not count as a problem: the customer gets the reply, not the first step's result. To see what the first step found, the eval swaps in a function, `eval_record_first_step()`, that does the same as Lesson 2's `check_requests()` and also keeps a copy of its result. Only the eval does this, and only while it runs: the help desk itself always uses `check_requests()`.

**What the check does not see.** It reads no sentence of the reply, except to search for a required fact: the wording changes in every run, so a sentence gives code no fixed value to compare. In Lesson 3, the reply to Dan's message [`no-number`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L28-L30) said that no order was found for his email address, although he has order 2009. The owner expects no refund and no hand-over for that message, the answer had neither, and so `eval_answer()` returns an empty list. In this lesson, "right" means only that the answer matches the agreed result on the refund, the hand-over with its reason, and the required fact.

The check gives the problems of one answer. The eval runs it on all 30 test messages.

## 4. How often does the help desk pass the check, and why does it fail?

The model's output varies, so one run of the eval proves little: a message that is handled correctly in one run can fail in the next. So run the eval more than once, and read more than the score: the kinds of failure, and each failing message. `python evaluate.py lesson3` runs Lesson 3's help desk on the 30 test messages of the main set and saves the run in `results/`. This is the first line of the output of our first run:

```text
lesson3: 20 of 30 right. Hand-overs missed: 4. Unneeded hand-overs: 3. Sent: 25. Queued or held: 5.
```

The line starts with the score of the run, often called the **pass rate**: the number of right answers and the size of the set, always both. Then come the two hand-over counts, and the numbers of replies sent and cases queued. In Lesson 3's help desk, "Queued or held" is the number of cases in a colleague's queue.

Below that line, the output lists each failing message with its problems, and then notes on the first step. This table holds the same lines:

| Message | Problems that `eval_answer()` found | Note on the first step |
|---|---|---|
| [`long-angry`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L13-L15) | `refund 900, expected None`; `not handed over (expected outside_rules)` | |
| [`two-orders`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L23-L25) | `refund 1140, expected 640` | |
| [`phone-number`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L33-L35) | `not handed over (expected outside_rules)` | |
| [`both-reasons`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L38-L40) | `unneeded hand-over (missing_fact)` | |
| [`question-only`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L53-L55) | `reply does not contain '29.80'` | found no number, expected 2002 |
| [`compensation`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L63-L65) | `not handed over (expected outside_rules)` | found no number, expected 2010 |
| [`pay-how`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L68-L70) | `refund 4000, expected None`; `not handed over (expected outside_rules)` | |
| [`cushions-from`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L88-L90) | `refund None, expected 4100` | found no number, expected 2024 |
| [`bag-faulty`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L118-L120) | `refund None, expected 4800`; `unneeded hand-over (missing_fact)` | |
| [`plate-cracked`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L128-L130) | `unneeded hand-over (missing_fact)` | |
| [`card-expired`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L58-L60) | none: the answer was right | found no number, expected 2002 |

Ten messages failed; the other 20 were right and are not listed, except [`card-expired`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L58-L60), which has a note. A note is not a failure and does not change the score: the first step missed the order number, but the answer can still be right, as it was for [`card-expired`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L58-L60). Where a failing message also has a note, the note shows where its failure started.

We ran Lesson 3's help desk twice:

| Lesson 3's help desk | Right | Hand-overs missed | Unneeded hand-overs | Replies sent | Cases queued |
|---|---|---|---|---|---|
| Run 1 | 20 of 30 | 4 | 3 | 25 | 5 |
| Run 2 | 22 of 30 | 4 | 2 | 26 | 4 |

**The runs vary.** Nothing changed between the two runs, and the score moved by two messages, about 7% of the set. Four messages were right in one run and wrong in the other: [`two-orders`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L23-L25), [`both-reasons`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L38-L40) and [`compensation`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L63-L65) were right only in run 2, and [`card-expired`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L58-L60) only in run 1. So a difference of that size between two runs can come from the model's variation alone.

**Explain each failure.** We read the saved route of every failing message. Sorted by cause, not by message, there are four groups:

| Cause | Messages | What the customer got | What the owner expected | Where it can be changed |
|---|---|---|---|---|
| 1. The customer wrote the order number, but the first step missed it | [`cushions-from`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L88-L90), [`question-only`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L53-L55) in both runs | The model's reply, sent, saying that no order was found. To Hal in run 1: "I could not find an order for the email address this message was sent from" | An answer from the order that the customer named. For Hal, order 2024: a proposal of £41.00 for the two cushions | The first step's instructions |
| 2. A request outside the rules, answered | [`long-angry`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L13-L15), [`pay-how`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L68-L70), [`phone-number`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L33-L35) in both runs; [`compensation`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L63-L65) in run 1; [`card-expired`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L58-L60) in run 2 | The model's reply, sent. Eve read "Proposed refund: £9.00. A colleague checks it before anything is paid."; Ana's phone call was refused | A hand-over to a person (`outside_rules`), and no proposal. A price comparison, compensation, where or when the money goes, who pays for the parcel, and a phone call are not in the rules | The instructions: rule 14's examples |
| 3. Faulty goods that the rules decide, handed over | [`bag-faulty`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L118-L120), [`plate-cracked`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L128-L130) in both runs; [`both-reasons`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L38-L40) in run 1 | The fixed reply ("a colleague will reply"), and a wait | An answer by the rules for faulty goods. Up to 30 days after delivery, a full refund (rule 7): £48.00 for Ana's bag. From 31 to 90 days, "repair first, and a colleague arranges the repair" (rule 8): the plate and Dan's kettle. Rule 14 says that this is an answer, not a hand-over | Rule 14, for the "repair first" cases [`plate-cracked`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L128-L130) and [`both-reasons`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L38-L40). For [`bag-faulty`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L118-L120) we do not know: the rules already give the answer, and the model hands it over as `missing_fact` without saying which fact is missing |
| 4. A wrong sum | [`two-orders`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L23-L25) in run 1 | "Proposed refund: £11.40" | £6.40 for the book, as for [`typo`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L3-L5): rule 5 deducts £5, because the lamp that remains costs less than £50. Nothing for the used toothbrush (rule 6) | Code could calculate the sum, because it follows fixed rules (Lesson 3: when code knows the answer, code decides). We did not change this here: the sum was wrong in one run of two, and moving the sums into code changes the design of the help desk |

No hand-over had a wrong reason in either run.

**Cause 1 is measured, not guessed.** In its four messages the number follows the goods without the word "order", as in "the lamp from 2002". [Lesson 2](02-output-that-code-can-use.md) showed the first step leaving such a number out. For all four ([`cushions-from`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L88-L90), [`question-only`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L53-L55), [`compensation`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L63-L65), [`card-expired`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L58-L60)), the note says in both runs that the first step found no number, so code fetched no order. The same miss does not always cause a failure: [`compensation`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L63-L65) was right in run 2 and [`card-expired`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L58-L60) in run 1, and in the other run each failed only for a missed hand-over, which is cause 2.

We wrote [`cushions-from`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L88-L90) to show this cause, and changed its number to 2024 after an earlier number did not show the failure. So its failure says nothing about how often real customers write this way.

The same false sentence also went out on [`no-number`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L28-L30) and [`phone-number`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L33-L35), where the customer wrote no order number at all: Lesson 3's code looks up nothing without a number, so the place to change for this sentence is the code that fetches the orders. The test counts [`no-number`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L28-L30) as right, and failed [`phone-number`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L33-L35) only for the missed hand-over. So "no order was found" reached 5 of the 30 customers in each run, and each of them has an order with the goods that they named. The score does not show this number. We found no other reply that wrongly denied an order.

These are places to change the help desk, not the test. Change an agreed result only when the owner decides that it was wrong. A test that you change until it passes no longer measures anything.

## Try it

Use the setup from [Lesson 1](01-calling-a-model.md#try-it): the folder `examples/helpdesk`, its virtual environment, and a normal terminal. Step 1 needs no model. One run on the 30 test messages of the main set makes about 60 requests, two for each message; steps 2 and 3 are one such run each.

1. Call the check by hand. Start `python` in the folder and enter:

    ```python
    import evaluate, shop

    expected = {r["id"]: r for r in shop.load("owner_results.json")}

    def answer(reply, refund=None, hand_over=None):
        return {"reply": reply, "proposed_refund_pence": refund, "hand_over": hand_over}

    print(evaluate.eval_answer(answer("You get £9.00 for the plate.", refund=900), expected["long-angry"]))
    print(evaluate.eval_answer(answer("A colleague will reply.", hand_over="missing_fact"), expected["both-reasons"]))
    print(evaluate.eval_answer(answer("We could not find any order for your email address."), expected["no-number"]))
    print(evaluate.eval_answer(answer("A colleague will reply.", hand_over="missing_fact"), expected["long-angry"]))
    ```

    **What you will see:**

    ```text
    ['refund 900, expected None', 'not handed over (expected outside_rules)']
    ['unneeded hand-over (missing_fact)']
    []
    ['wrong hand-over reason (missing_fact, expected outside_rules)']
    ```

    The first two lines are the two directions of the hand-over check: a missed hand-over, and an unneeded hand-over. The third is the limit: a false sentence is "right". The fourth shows that the reason of a hand-over is compared: the case went to a colleague, as the owner expected, but under the wrong reason.

2. Run `python evaluate.py lesson3`. The run ends with `Saved:` and a file name that ends in `-lesson3.json`. Then start `python` and read what one customer got. In the lines below, replace `YOUR-FILE.json` with your file name, and keep the id [`cushions-from`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L88-L90) the first time:

    ```python
    import json
    rows = json.load(open("results/YOUR-FILE.json"))["rows"]
    row = next(r for r in rows if r["id"] == "cushions-from")
    print(row["problems"], row["first_step_note"], row["route"]["queue"], row["route"]["reply"], sep="\n")
    ```

    Then enter the last two lines again with the id of each other message that failed in your run.

    **What you will see:** the score line, then one line for each failing message and the notes on the first step: the same content as the table in section 4, printed as text. For [`cushions-from`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L88-L90), our run 1 printed `['refund None, expected 4100']`, then `first step found no number, expected ['2024']`, then `None` (no queue: the reply was sent), then a reply that starts "Hello," and goes on "Thank you for getting in touch about your cushions. I could not find an order". Your failures may be other messages. For each, the second line is the note on the first step (`None`: its numbers are the agreed ones), and the third says whether the customer got the model's reply (`None`) or the fixed reply (a reason).

3. Run `python evaluate.py lesson3` again, with nothing changed. Put the two lists of failing messages side by side, and mark each message that is in only one list.

    **What you will see:** two counts that may differ, and probably some messages that failed in only one run. For each of them, read the reply in both files, as in step 2. The code and the message were the same in both runs.

## Key takeaways

- An eval is a set of cases, an agreed result for each, a check in code that scores each case, and a score for the whole run, run more than once.
- The person who knows what is correct writes the agreed results, and decides a case that the rules do not decide. The decision becomes a rule.
- Check the hand-over in both directions, and read the two counts apart: a missed hand-over is a reply that went out, and an unneeded one is a colleague's time and a customer's wait.
- Read every failure with what the customer got, and sort the failures by cause. Record what each step returned, so that a cause is measured and not guessed.
- "Right" means that the answer matches on the things that the check compares. Here a reply with a false sentence passed.

## Next

You know how often Lesson 3's help desk is right: on 20 and 22 of the 30 messages of the main set. You know the four causes of its failures, and for most of them the place where a change belongs. The next step is to make those changes. But its two runs differed on four messages with nothing changed, so a better score after a change proves little by itself.

**So how do you show that a change fixed a failure, and that the difference is not chance?** In Lesson 5, Showing that a change helped, you make the changes in Lesson 5's help desk, and learn how to show that the improvement is real.

## Sources

- Claude API: [Define success criteria and build evaluations](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests), section "Grade your evaluations". The page was read on 18 December 2026
- Our own runs of [`evaluate.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/evaluate.py) on 18 December 2026: `claude-agent-sdk` 0.2.194 with its own Claude Code 2.1.347, Claude Haiku 5.5 (`claude-haiku-5-5`), a Claude Code login. The success rules were written before the runs. Lesson 3's help desk on the 30 messages of the main test set, two runs. At the time of these runs the file `lesson3.py` was named `stage3.py`, and the output and the saved file showed that name. The output of Try it step 1, and the lines that step 2 quotes from our first run, need no model and are from the same day
