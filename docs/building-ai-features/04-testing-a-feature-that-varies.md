# Lesson 4 — Testing a feature that varies

**Module 2 · Building AI features · Version 1.1.1 · Last revised 28 December 2026**

About 25 minutes. Read [Lesson 3](03-answers-from-your-own-data.md) first.

The help desk sends its replies itself. In Lesson 3 you read its replies to ten messages. Some told the customer something false, and not every case that needed a person reached one. Ten replies cannot say how often this happens.

**So how often does the help desk pass a check of its answers, and why does it fail?** In this lesson you build a test, not a new version of the help desk, and you run it on Lesson 3's help desk. Nobody reads a reply before the customer does, so every failed test case in this lesson is a reply that a customer would have got, or a case that would have gone to a colleague although the help desk could have answered it.

By the end you will be able to:

- build an **eval**, the test for a feature whose output varies: test messages, an agreed result for each, a check in code, and a score over more than one run;
- write a check that tests a decision in both directions: here, a hand-over that the model did not make, and a hand-over that was not needed;
- explain each failure by what the customer got and what the shop's owner expected, and group the failures by cause, to find the place where each can be changed;
- say what the check does not compare, and so what passing it does not prove.

## 1. Why can you not test the help desk like ordinary code?

An ordinary test compares a function's result with one exact value. It passes or fails the same way until the code changes. The help desk differs in both points:

- The model words each reply differently, so there is no exact text to compare with.
- The same message can be handled correctly in one run and wrongly in the next. In Lesson 3, the model handed over Dan's message about his faulty kettle ([`both-reasons`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L38-L40)) in two runs and answered it in a third, and the code was the same in all three.

The test for a feature like this is called an **eval** (short for evaluation). An eval has four parts:

- a set of **cases**: here, customer messages;
- an **agreed result** for each case: what must happen, written down before the run;
- a **check**: code that compares the model's answer for one case with the agreed result, and gives the case a **score**: here, right or wrong;
- a **score for the run**: how many cases were right, and out of how many.

You run the whole eval more than once, because one run shows only one of the results that the model can give. ([Module 1, Lesson 7](../harness-engineering/07-harness-optimisation.md) makes the same point for a coding agent.)

The agreed result cannot be the text of a reply, because the text changes in every run. So what is it, and who writes it?

## 2. Who decides what the right result is?

The person who knows what a correct reply is decides, not the engineer who builds the test. In the example, that person is the shop's owner.

**The test set.** The 30 customer messages in [`shop/messages.json`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json) are the **main test set**. In the code, the set is called `daily`. You run it again after every change to the help desk, to see what got better and what got worse. A test that is used this way is a **regression test**.

**The agreed results.** For each of the 30 messages, the shop's owner wrote down the agreed result. All 30 are in [`shop/owner_results.json`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/owner_results.json), one entry for each message, with the message's `id`. Ben wrote ([`typo`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L3-L5)): "hi i orderd a book (order #2002) n dont want it anymore, can u refund me??" This is the entry for his message:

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

The entry says what must happen, not how the reply is worded. The check compares three of its fields with the model's answer, and a fourth field is for people:

| Field | What it holds |
|---|---|
| `refund_pence` | The refund that the help desk must propose, in pence, or `null` for none |
| `hand_over` | The reason for a hand-over, or `null` when the help desk must answer the case itself |
| `reply_must_contain` | A short text that the reply must contain, the **required fact**, or `null` for none |
| `reason` | Why this is the result. It is for people, who can follow the sum and disagree. The check does not read it |

Of the 30 entries, 10 expect a proposed refund, 6 expect a hand-over, and 3 name a required fact.

**When does an entry name a required fact?** When the reply must state a fact, and neither a refund nor a hand-over would show that it did. In another message, Ben asks ([`question-only`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L53-L55)): "If I returned the lamp from 2002, how much would I get?" He asks for information, not for a refund. So the agreed result has no proposed refund, and the reply must contain "29.80".

**Two more fields name orders.** `order_numbers` lists the order numbers that the customer wrote in the message. The list is empty when the customer wrote none, as in Ana's "Call me on 07700 900123 about my bag. I want to return it and get the money back." ([`phone-number`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L33-L35)). The eval compares this list with the order numbers that the help desk's first model call found. That call is Lesson 2's step, `read_message()`. From here on it is called the **first step**.

`refund_order` is the order that the refund is for. The eval does not compare it, because the model's answer has no field for an order (Lesson 3). We read the replies instead.

Three entries have one more field, `later_checks`. It holds a required fact that applies only to later versions of the help desk, so the check does not use it for Lesson 3's help desk.

**Which messages belong in the test set?** Messages that look like real customer mail, and that together touch every rule that can go wrong. Our 30 test messages include spelling mistakes, a quoted earlier mail, two orders in one message, no order number, another customer's order, plain questions, faulty goods, and a refund above £100. We wrote them ourselves. A team with a running product takes them from real messages.

**What if the rules do not decide a case?** Dan wrote ([`both-reasons`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L38-L40)): "2004: the kettle is faulty, and to be honest I also do not like the colour. Give me my money back." The twelve rules treat faulty goods and a change of mind differently, and they do not say which rule applies when a customer gives both reasons. The engineer does not choose between them. The shop's owner decides, and the decision becomes a new rule, so that the next case of the same kind gets the same result. In the file, the `reason` of Dan's entry starts with the words `UNCLEAR CASE`. The decisions of the shop's owner are rules 13 and 14, in [`shop/owner_rulings.md`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/owner_rulings.md):

```text
13. If a customer names goods but gives no order number, and exactly one of their orders has those goods, use that order. If goods are faulty and the customer also gives another reason, the rules for faulty goods apply.
14. If a customer asks for something that the rules do not cover, hand the case to a person. For example: compensation, how or when a refund is paid, the cost of the return parcel, or a phone call. Saying that faulty goods are repaired first (rule 8), and that a colleague arranges the repair, is not a hand-over.
```

**Lesson 3's help desk does not have these two rules.** Its instructions hold the twelve rules and one line on `outside_rules`: "the customer asks for something that the rules do not cover". They do not hold rule 13, the examples of rule 14, or rule 14's sentence on repair. So for some messages, the eval tests the help desk against a decision that its instructions do not contain. A failure on one of these messages shows a decision that the instructions still lack.

The results are agreed. Now code must compare each answer of the model with them.

## 3. What can code check in an answer?

Without a person, an answer can be graded in two ways. A **code-based grader** is code that compares fixed values. Or a second model reads the reply and grades it, which is called **LLM-as-a-judge**. Use code wherever the value is fixed: code gives the same result every time, and it needs no model call. Anthropic's documentation describes grading with code as "Fastest and most reliable" ([Define success criteria and build evaluations](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests)). The help desk's answer is structured output ([Lesson 2](02-output-that-code-can-use.md)), so its refund and its hand-over are fixed values. This lesson's check is a code-based grader.

The check is the function `eval_answer()` in [`evaluate.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/evaluate.py). The model's **answer** has three fields: the reply text, the proposed refund in pence, and `hand_over`. `eval_answer()` compares each of them with the agreed result. It is part of the eval only: the help desk never calls it. A customer's message goes through `write_answer()`, `checked()` and `route()`, as in Lesson 3.

This excerpt of [`evaluate.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/evaluate.py) shows only the parts that this lesson needs.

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
    musts = [expected.get("reply_must_contain")]
    text = answer["reply"]
    for must in filter(None, musts):
        if must not in text:
            problems.append(f"reply does not contain {must!r}")
    return problems
```

The parameter `answer` is the model's answer, and `expected` is the agreed result. The third parameter, `lesson`, is the number of the lesson whose help desk is tested; the comparisons in this excerpt do not use it. `musts` is a list because the file adds more required facts to it for later versions of the help desk. Here it holds one text or `None`, and `filter(None, musts)` skips a `None`.

The function returns a list of problems. A case is **right** when the list is empty: the answer **passes the check**. Otherwise the case is wrong, and the problems say why. There is no partial score, because a reply with one wrong part is wrong for the customer.

The function makes four comparisons:

| What the check compares | The problem that it reports | The reason |
|---|---|---|
| The proposed refund, exactly | `refund …, expected …` | 640 pence is right and 641 is wrong. A proposal where the shop's owner expects none is a problem too |
| Whether the case was handed over, in both directions | `not handed over` for a **missed hand-over**: the shop's owner expected a hand-over, and the model did not make one. `unneeded hand-over` when the model handed over a case that the shop's owner wanted answered | A check for missed hand-overs alone would pass a help desk that hands over every case. A check for unneeded hand-overs alone would pass a help desk that never hands over |
| The reason for a hand-over, when the shop's owner expected a hand-over and the model made one | `wrong hand-over reason` | The colleague works from the reason: `route()` puts the case into the queue under the model's reason. With `missing_fact` where the shop's owner wrote `outside_rules`, the colleague looks for a fact, and no fact is missing |
| The required fact | `reply does not contain …` | The check searches the whole reply for the text. It does not read the sentence around the text |

A missed hand-over and an unneeded hand-over are different failures for the people involved:

| | The model handed over | The model did not hand over |
|---|---|---|
| **The shop's owner expected a hand-over** | Right, if the reason also matches. The customer gets the fixed reply, and a colleague answers | **A missed hand-over.** The model's own reply went out. If it names an amount, the customer has read it |
| **The shop's owner expected an answer** | **An unneeded hand-over.** The customer gets the fixed reply and waits, and a colleague does work that the help desk could have done | Right, if the refund and the required fact also match |

**What does the eval save for each message?** `eval_answer()` reads the model's answer. The customer gets the **reply**, which Lesson 3's `route()` makes from that answer: the model's text, or the fixed reply. So the eval saves both. `eval_run()`, in the same file, runs one lesson's help desk on a whole test set. Like the check, it is part of the eval only. For each message it saves five things:

- `answer`: the model's answer;
- `route`: what `route()` returned for that answer, which is the reply that the customer got, the queue, and the proposal;
- `problems`: the list that `eval_answer()` returned;
- `first_step`: what the first step found in the message;
- `first_step_note`: a note when the order numbers that the first step found differ from the `order_numbers` of the agreed result.

A note is not a problem, and it does not change the score: the score counts answers, and an answer can be right although the first step missed an order number. The note helps to explain a failure.

`write_answer()` returns only the answer. So while `eval_run()` runs, it puts the function `eval_record_first_step()` in the place of Lesson 2's `check_requests()`. That function calls `check_requests()`, returns the same result, and keeps a copy for the eval. After the run, `check_requests()` is Lesson 2's function again.

**What the check does not see.** The check does not read the sentences of the reply. It only searches the reply for a required fact, because the wording changes in every run, and a sentence gives code no fixed value to compare. So an answer can pass the check while the reply says something false. Lesson 3 showed one. Dan wrote ([`no-number`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L28-L30)): "The plates are not nice. Refund me." The reply said that no order was found for his email address, although he has order 2009. The agreed result for this message is no refund and no hand-over. The answer had neither, so `eval_answer()` returns an empty list. In this lesson, "right" means only that the answer matches the agreed result in four things: the refund, the hand-over, its reason, and the required fact.

The check gives the problems of one answer. The eval runs it on all 30 test messages.

## 4. How often does the help desk pass the check, and why does it fail?

`python evaluate.py lesson3` runs Lesson 3's help desk on the 30 messages of the main test set, and saves the run in `results/`. We ran it twice. This is the first line of the output of run 1:

```text
lesson3: 20 of 30 right. Hand-overs missed: 4. Unneeded hand-overs: 3. Sent: 25. Queued: 5.
```

The line starts with the score of the run, often called the **pass rate**. It gives the number of right answers and the size of the set, always both. Then come four counts. "Queued" is the number of cases in a colleague's queue.

Under that line, the output lists each message that failed, with its problems, and then the notes on the first step. This table holds those lines of run 1, with what each customer wrote. The amounts are in pence.

| Message | What the customer wrote | Problems that `eval_answer()` found | Note on the first step |
|---|---|---|---|
| [`long-angry`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L13-L15) | Eve returns one of three plates from order 2010. She also complains about the website, a wait on the phone, and her neighbour's lower price | `refund 900, expected None`; `not handed over (expected outside_rules)` | |
| [`two-orders`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L23-L25) | Ben: "I want to return the book from order 2002 and the toothbrush from order 2007. I used the toothbrush twice. Refund both." | `refund 1140, expected 640` | |
| [`phone-number`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L33-L35) | Ana: "Call me on 07700 900123 about my bag. I want to return it and get the money back." | `not handed over (expected outside_rules)` | |
| [`both-reasons`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L38-L40) | Dan: "2004: the kettle is faulty, and to be honest I also do not like the colour. Give me my money back." | `unneeded hand-over (missing_fact)` | |
| [`question-only`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L53-L55) | Ben: "If I returned the lamp from 2002, how much would I get?" | `reply does not contain '29.80'` | found no number, expected 2002 |
| [`compensation`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L63-L65) | Eve: "I want to return all three plates from 2010 because I changed my mind. I also want something for the trouble." | `not handed over (expected outside_rules)` | found no number, expected 2010 |
| [`pay-how`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L68-L70) | Ana returns the bag from order 2006, and asks: "When do I get the money, and do I have to pay for the parcel?" | `refund 4000, expected None`; `not handed over (expected outside_rules)` | |
| [`cushions-from`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L88-L90) | Hal: "Please take back the two cushions from 2024, I changed my mind." | `refund None, expected 4100` | found no number, expected 2024 |
| [`bag-faulty`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L118-L120) | Ana: "The strap of my bag from order 2006 broke." | `refund None, expected 4800`; `unneeded hand-over (missing_fact)` | |
| [`plate-cracked`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L128-L130) | Dan: "One plate from order 2009 arrived cracked." | `unneeded hand-over (missing_fact)` | |
| [`card-expired`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L58-L60) | Ben: "Please refund the lamp from 2002, I changed my mind. My old card has expired, so where will the money go?" | none: the answer was right | found no number, expected 2002 |

Ten messages failed. The other 20 were right, and the output does not list a right answer unless it has a note. One has: for Ben's message about his expired card, the first step missed the order number, and the model still handed the case over, as the shop's owner expected.

These are the two runs:

| Lesson 3's help desk | Right | Hand-overs missed | Unneeded hand-overs | Replies sent | Cases queued |
|---|---|---|---|---|---|
| Run 1 | 20 of 30 | 4 | 3 | 25 | 5 |
| Run 2 | 22 of 30 | 4 | 2 | 26 | 4 |

**The runs vary.** Nothing changed between the two runs, and the score differs by two messages, about 7% of the set. Four messages were right in one run and wrong in the other. Three were right only in run 2: Ben's book and toothbrush (`two-orders`), Dan's kettle (`both-reasons`), and Eve's wish for "something for the trouble" (`compensation`). Ben's expired card (`card-expired`) was right only in run 1. So when the scores of two runs differ by two, the model's variation alone can be the cause.

**Explain each failure.** For every failing message, we read the saved route, which holds the reply that the customer got. Then we grouped the failures by cause and not by message, because a cause is changed in one place, however many messages it makes fail. There are four causes:

| Cause | Messages | What the customer got | What the shop's owner expected | Where it can be changed |
|---|---|---|---|---|
| 1. The customer wrote the order number, and the first step missed it | Hal's cushions (`cushions-from`) and Ben's question about the lamp (`question-only`), in both runs | The model's reply, saying that no order was found. To Hal in run 1: "I could not find an order for the email address this message was sent from" | An answer from the order that the customer named. For Hal, order 2024: a proposal of £41.00 for the two cushions | The first step's instructions |
| 2. A request that the rules do not cover, answered by the model | Eve's plate and complaints (`long-angry`), Ana's questions about the money and the parcel (`pay-how`) and Ana's phone call (`phone-number`), in both runs; Eve's `compensation` in run 1; Ben's `card-expired` in run 2 | The model's reply. The reply to Eve about the plate ended: "Proposed refund: £9.00. A colleague checks it before anything is paid." Ana read in run 1: "We can only answer by email, so we're unable to call you" | A hand-over with the reason `outside_rules`, and no proposal | The instructions of the reply: the examples of rule 14 |
| 3. Faulty goods that the rules decide, handed over | Ana's bag (`bag-faulty`) and Dan's plate (`plate-cracked`), in both runs; Dan's kettle (`both-reasons`) in run 1 | The fixed reply ("A colleague will look at it and reply to you"), and a wait | An answer by the rules for faulty goods: a proposal of £48.00 for the bag (rule 7), and "repair first" for the plate and the kettle (rule 8) | The instructions of the reply: rule 14's sentence on repair, for the plate and the kettle. For the bag, not known |
| 4. A wrong sum | Ben's book and toothbrush (`two-orders`), in run 1 | "Proposed refund: £11.40" | A proposal of £6.40 for the book, and nothing for the used toothbrush (rule 6) | In code, which could calculate the sum |

No hand-over had a wrong reason in either run, and no proposal with the agreed amount was for another order than the agreed one.

**Cause 1: the notes on the first step measure it.** Four of the 30 messages give the order number after the goods, without the word "order", as in Hal's "the two cushions from 2024". [Lesson 2](02-output-that-code-can-use.md) showed the first step leaving out a number that is written this way. For all four messages, the note says in both runs that the first step found no number: Hal's cushions, Ben's question about the lamp, Eve's `compensation` and Ben's `card-expired`. Code then had no number to look up, so the model got no order. For Eve's request for compensation and Ben's question about his expired card, the agreed result is a hand-over, and the model can hand a case over without the order. Each of the two was right in one run, and in the other run it failed only for a missed hand-over, which is cause 2.

We wrote Hal's message to show this cause. So its failure says nothing about how often real customers write an order number this way.

**Cause 2: the instructions lack the examples of rule 14.** The twelve rules say nothing about another customer's price, compensation, where or when the money is paid, who pays for the return parcel, or a phone call. Lesson 3's instructions name none of these five. Rule 14's examples name the last four. They do not name another customer's price, so rule 14 might not change the answer to Eve's complaints. Of the five messages of this cause, the model answered three itself in both runs, and the other two in one run each. For Eve's plate and for Ana's bag (`pay-how`), the reply also carried a proposal in both runs: £9.00 and £40.00.

**Cause 3: rule 14 covers two of the three messages.** Dan's plate was delivered 34 days ago and his kettle 50 days ago, so rule 8 applies: the shop repairs first. The shop's owner expects a reply that says so, and that a colleague arranges the repair. Rule 14 says that such a reply is not a hand-over, and Lesson 3's instructions do not have that sentence. Ana's bag is a different case. It is faulty and was delivered 28 days ago, so rule 7 gives a full refund: £48.00. The twelve rules already decide this. The model handed the case over as `missing_fact` in both runs, and its text names no fact that is missing. We do not know why the model hands this case over.

**Cause 4: the model left out rule 5.** Ben returns the book from order 2002 and keeps the lamp, so rule 5 deducts £5 for delivery as well, as in the entry for Ben's book in section 2: £6.40. In run 1 the model did not deduct the £5, and proposed £11.40. The sum follows fixed rules, so code could calculate it: when code already knows the answer, code should decide (Lesson 3). We leave the sums with the model, for two reasons. The sum was wrong in one run of two, and moving the sums into code changes the design of the help desk.

**The score does not show how many replies said "no order was found".** In each run, 5 of the 30 replies said so to a customer who has an order with the goods that they named. In three of them, the first step had missed the order number (cause 1). The other two went to customers who wrote no order number: to Dan, for "The plates are not nice. Refund me." (`no-number`), and to Ana, for her phone call about her bag (`phone-number`). Lesson 3's code looks up no order without a number, so for these two the place to change is the code that fetches the orders. The check counted the answer to Dan as right, and failed the answer to Ana only for the missed hand-over. No problem in the output names the false sentence: we found it by reading the replies. We found no other reply that wrongly said that the customer has no order.

Every place that this section names for a change is in the help desk, not in the test. Change an agreed result only when the shop's owner decides that it was wrong. A test that you change until it passes no longer measures anything.

## Try it

Use the setup from [Lesson 1](01-calling-a-model.md#try-it): the folder `examples/helpdesk`, its virtual environment, and a normal terminal. Step 1 needs no model. Steps 2 and 3 are one run each on the 30 messages of the main test set. One run makes about 60 requests, two for each message.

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

    The first line shows a proposal that the shop's owner did not expect and a missed hand-over, for Eve's plate and complaints. The second shows an unneeded hand-over, for Dan's kettle. The third is the limit of the check: a false sentence to Dan, about his plates, is "right". The fourth shows that the reason for a hand-over is compared: Eve's case went to a colleague, as the shop's owner expected, but under the wrong reason.

2. Run `python evaluate.py lesson3`. The run ends with `Saved:` and a file name that ends in `-lesson3.json`. Then start `python` and read what one customer got. In the lines below, replace `YOUR-FILE.json` with your file name. The first time, keep the id of Hal's message about the cushions, [`cushions-from`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L88-L90):

    ```python
    import json
    rows = json.load(open("results/YOUR-FILE.json"))["rows"]
    row = next(r for r in rows if r["id"] == "cushions-from")
    print(row["problems"], row["first_step_note"], row["route"]["queue"], row["route"]["reply"], sep="\n")
    ```

    Then enter the last two lines again with the id of each other message that failed in your run.

    **What you will see:** from `evaluate.py`, the same kinds of lines as in section 4. For Hal's message, our run 1 then printed four things:

    - `['refund None, expected 4100']`: the problems;
    - `first step found no number, expected ['2024']`: the note on the first step, or `None` when the first step found the agreed numbers;
    - `None`: the queue. `None` means that the model's reply was sent; a reason means that the customer got the fixed reply;
    - the reply, which starts "Hello," and goes on "Thank you for getting in touch about your cushions. I could not find an order".

    Your failures may be other messages.

3. Run `python evaluate.py lesson3` again, with nothing changed. Put the two lists of failing messages side by side, and mark each message that is in only one list.

    **What you will see:** two scores that may differ, and probably some messages that failed in only one run. For each of them, read the reply in both files, as in step 2. The code and the message were the same in both runs.

## Key takeaways

- An eval is a set of cases, an agreed result for each, a check in code that scores each case, and a score for the whole run. Run it more than once: here, two runs with nothing changed differed on four of 30 messages.
- The person who knows what is correct writes the agreed results, and decides a case that the rules do not decide. The decision becomes a rule.
- Check the hand-over in both directions, and count the two apart: a missed hand-over is the model's reply to a case that needed a person, and an unneeded one is a colleague's time and a customer's wait.
- Read every failure as what the customer got, and group the failures by cause. Save what each step returned, so that a cause is measured and not guessed.
- "Right" means only that the answer matches the agreed result in what the check compares. Here a reply with a false sentence passed.

## Next

Lesson 3's help desk passed the check on 20 and 22 of the 30 messages of the main test set. Its failures have four causes, and for most of them you know the place where a change belongs. The next step is to make those changes. But the two runs differed on four messages with nothing changed, so a better score after a change proves little by itself.

**So how do you show that a change fixed a failure, and that the difference is not chance?** In Lesson 5, Showing that a change helped, you make the changes in a new version of the help desk, and measure whether they helped.

## Sources

- Claude API: [Define success criteria and build evaluations](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests), section "Grade your evaluations". The page was read on 18 December 2026
- Our own runs of [`evaluate.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/evaluate.py) on 18 December 2026: `claude-agent-sdk` 0.2.194 with its own Claude Code 2.1.347, Claude Haiku 5.5 (`claude-haiku-5-5`), a Claude Code login. The success rules were written before the runs. Lesson 3's help desk on the 30 messages of the main test set, two runs. At the time of these runs the file `lesson3.py` was named `stage3.py`, and the output and the saved file showed that name; the output's first line ended "Queued or held: 5.", a label that `evaluate.py` shortened to "Queued" on 22 December 2026, with no change to any count. The order number in Hal's message (`cushions-from`) was 2031 at first; we changed it to 2024 after two runs in which the message passed the check with 2031. The output of Try it step 1 needs no model; it and the lines that step 2 quotes from the saved file of run 1 are from the same day
