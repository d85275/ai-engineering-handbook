# Lesson 4 — Testing a feature that varies

**Module 2 · Building AI features · Version 1.2.3 · Last revised 31 December 2026**

About 25 minutes to read, without Try it. Read [Lesson 3](03-answers-from-your-own-data.md) first.

In Lesson 3 you read the help desk's replies to ten messages. Some told the customer something false, and not every case that needed a person reached one. Replies to ten messages cannot say how often this happens.

**So how often does the help desk pass a check of its answers, and why does it fail?** In this lesson you build a test, not a new version of the help desk, and you run it on Lesson 3's help desk. Nobody reads a reply before the customer does, so every failed test case in this lesson is a reply that a customer would have got, or a case that would have gone to a colleague although the help desk could have answered it.

By the end you will be able to:

- build an **eval**, the test for a feature whose output varies: test messages, the result that the shop's owner expects for each, a check (here, in code), a score for each run, and more than one run;
- write a check that tests a decision in both directions: here, a hand-over that the model did not make, and a hand-over that was not needed;
- explain each failure by what the customer got and what the shop's owner expected, and group the failures by cause, to find for each cause the place in the help desk to change;
- say what the check does not compare, and so what passing it does not prove.

## 1. Why can you not test the help desk like ordinary code?

An ordinary test compares a function's result with one exact value. It passes or fails the same way until the code changes. The help desk differs in both points:

- The model words each reply differently, so there is no exact text to compare with.
- The same message can be handled correctly in one run and wrongly in the next. In Lesson 3, the model answered Dan's message about his faulty kettle ([`both-reasons`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L38-L40)) in one run and handed it over in the next, and the code was the same in both.

The test for a feature like this is called an **eval** (short for evaluation). An eval has four parts:

- a set of **cases**: here, customer messages;
- an **agreed result** for each case: what must happen, written down before the run (elsewhere often called the expected output or the reference answer);
- a **check**: here, code that compares the model's answer for one case with the agreed result, and gives the case a **score**: here, right or wrong;
- a **score for the run**: how many cases were right, and out of how many.

You run the whole eval more than once, because one run shows only one of the results that the model can give. ([Module 1, Lesson 7](../harness-engineering/07-harness-optimisation.md) makes the same point for a coding agent.)

The agreed result cannot be the text of a reply, because the text changes in every run. So what is it, and who writes it?

## 2. Who decides what the right result is?

The engineer who builds the feature usually builds its test too: the messages, the code that runs them, and the check, and often a draft of the agreed results. But a correct result is a decision about the business, not about the code. So the person who knows what a correct reply is makes that decision. They check the draft, and they decide the cases that the rules leave open. In the example, that person is the shop's owner.

The 30 customer messages in [`shop/messages.json`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json) are the **main test set**. In the code, the set is called `daily` (the name does not mean that it runs every day). You run it again after every change to the help desk, to see what got better and what got worse. A test that is run again after every change, to see that the change broke nothing that worked before, is a **regression test**.

For each of the 30 messages, the shop's owner wrote down the **agreed result**. All 30 are in [`shop/owner_results.json`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/owner_results.json), one entry for each message, with the message's `id`. In the code, the agreed result is `expected`. Ben wrote ([`typo`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L3-L5)): "hi i orderd a book (order #2002) n dont want it anymore, can u refund me??" This is the entry for his message:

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

The entry says what must happen, not how the reply is worded. The table shows four of the fields. The check compares the first three with the model's answer. The two fields with order numbers follow below.

| Field | What it holds |
|---|---|
| `refund_pence` | The refund that the help desk must propose, in pence, or `null` for none |
| `hand_over` | The reason for a hand-over (`over_limit`, `missing_fact` or `outside_rules`, from Lesson 3), or `null` when the help desk must answer the case itself |
| `reply_must_contain` | A short text that the reply must contain, the **required fact**, or `null` for none |
| `reason` | Why this is the result. It is for people, who can follow the sum and disagree. The check does not read it |

Of the 30 entries, 10 expect a proposed refund, 6 expect a hand-over, and 3 name a required fact. The other 11 expect a reply with no refund, no hand-over and no required fact, as for Dan's "The plates are not nice. Refund me." (`no-number`).

**When does an entry name a required fact?** An entry fills `reply_must_contain` when the reply must state a fact, and neither a refund nor a hand-over would show that it did. In another message, Ben asks ([`question-only`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L53-L55)): "If I returned the lamp from 2002, how much would I get?" He asks for information, not for a refund. So the agreed result has no proposed refund, and `reply_must_contain` is "29.80": the £29.80 that Ben would get for the lamp (£37.80, less the £3 return fee and £5 by rule 5), which the reply must state.

**Two more fields hold order numbers.** `order_numbers` lists the order numbers that the customer wrote in the message. The list is empty when the customer wrote none. The eval compares this list with the order numbers that the help desk's first model call found. That call is Lesson 2's step, `read_message()`. From here on it is called the **reading step**: it reads the message into requests, each with its kind and order number. This comparison is not part of the check: a difference is saved as a note and does not make the answer wrong. The note shows later whether a failure began in the reading step.

`refund_order` is the order that the refund is for. The eval does not compare it, because the model's answer has no field for an order (Lesson 3). We read the replies instead.

When you open the file you will also see three other entries with one more field, `later_checks`. It holds a required fact that applies only to later versions of the help desk, so the check does not use it for Lesson 3's help desk.

**Which messages belong in the test set?** Messages that look like real customer mail, and that together need every rule that the help desk could apply wrongly. Our 30 test messages include spelling mistakes, a quoted earlier mail, two orders in one message, no order number, another customer's order, plain questions, faulty goods, and a refund above £100. We wrote them ourselves. A team with a running product takes most of them from real messages, and writes the rest for rules that real messages seldom need.

**What if the rules do not decide a case?** In four of Lesson 3's ten messages, the twelve rules leave a point open. One is Dan's ([`both-reasons`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L38-L40)): "2004: the kettle is faulty, and to be honest I also do not like the colour. Give me my money back." The rules treat faulty goods and a change of mind differently, and they do not say which applies when a customer gives both reasons. The engineer does not choose between them. The shop's owner decides, and writes the decision down as a new rule, so that the next case of the same kind gets the same result. In the file, the `reason` of Dan's entry starts with `UNCLEAR CASE`. The owner's decisions are rules 13 and 14, in [`shop/owner_rulings.md`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/owner_rulings.md):

```text
13. If a customer names goods but gives no order number, and exactly one of their orders has those goods, use that order. If goods are faulty and the customer also gives another reason, the rules for faulty goods apply.
14. If a customer asks for something that the rules do not cover, hand the case to a person. For example: compensation, how or when a refund is paid, the cost of the return parcel, or a phone call. Saying that faulty goods are repaired first (rule 8), and that a colleague arranges the repair, is not a hand-over.
```

The other three of the four messages are Dan's plates (`no-number`), Ana's phone call about her bag (`phone-number`) and Eve's complaints (`long-angry`). Rule 13's first sentence decides which order Dan's plates are in, and which order holds the bag that Ana calls about: neither customer gave an order number. Its second sentence decides Dan's kettle. Ana's phone call was not open: Lesson 3's instructions already had the reason `outside_rules` for a request that the rules do not cover, and rule 14 now names a phone call as an example. The shop's owner also applied rule 14 to Eve's complaint about her neighbour's price, although Eve asks for nothing because of that price and none of the rule's examples names a price.

Lesson 3's help desk does not have rules 13 and 14: its instructions hold only the twelve rules. The agreed results follow all fourteen, so the eval also shows what the help desk does without them.

The results are agreed. Now code must compare each answer of the model with them.

## 3. What can code check in an answer?

Without a person, an answer can be graded in two ways. A **code-based grader** is code that checks the answer by a fixed rule, such as an exact comparison or a search for a text. Or a second model call reads the reply and grades it, which is called **LLM-as-a-judge** (LLM, large language model, is another word for the model). Use code wherever the value is fixed: it gives the same result every time, and it needs no model call. Anthropic's documentation describes grading with code as "Fastest and most reliable" ([Define success criteria and build evaluations](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests)). The help desk's answer is structured output (Lesson 2), so its refund and its hand-over are fixed values. The check therefore works like a unit test: it compares each field of the answer with the agreed result.

The check is `eval_answer()` in `evaluate.py`, a code-based grader. It is part of the eval only: the help desk never calls it. This excerpt of [`evaluate.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/evaluate.py) shows only the parts that this lesson needs.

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

There is no partial score, because a reply with one wrong part is wrong for the customer. `musts` is a list because, for later versions of the help desk, the check adds the required facts of `later_checks` to it. `filter(None, musts)` leaves out a `None`, so an entry without a required fact checks nothing here. The parameter `lesson` names the lesson whose help desk is tested, and this excerpt does not use it. The default, 99, means the newest help desk.

Two things about the hand-over need a comment:

- **The hand-over is checked in both directions.** In a **missed hand-over**, the shop's owner expected a person, and the model's own reply went out. In an **unneeded hand-over**, the customer got the fixed reply and waited for work that the help desk could have done. A check that looks only for missed hand-overs would pass a help desk that hands over every case. A check that looks only for unneeded ones would pass a help desk that hands over none.
- **The reason for the hand-over is checked too** (the value of `hand_over`, not the field `reason`). Lesson 3's `route()`, which runs for every real message, queues the case under the model's reason, and the colleague works from it. If the model gives `missing_fact` and the shop's owner wrote `outside_rules`, the colleague looks for a missing fact, and none is missing.

**What does the eval save?** To explain a failure later, the eval saves more than the score. `eval_run()`, in the same file, runs one help desk on a whole test set. It calls the help desk's own `write_answer()` and `route()`, the same functions that a real message goes through. For each message it saves the model's answer (`answer`), what `route()` made of it (`route`: the reply that the customer got, the queue and the proposal, saved as `reply`, `queue` and `proposal_pence`), the problems (`problems`), and what the reading step found (`first_step`). When the order numbers that the reading step found differ from the agreed result's, it also saves a note (`first_step_note`).

**What the check does not see.** The wording of the reply changes in every run, so the check does not read its sentences. It only searches the model's text (`answer["reply"]`) for the required fact, when the entry names one. So an answer can pass while its reply says something false. Lesson 3 showed one: the reply to Dan's "The plates are not nice. Refund me." said that no order was found, although he has order 2009, and the answer still matched what the shop's owner expected. And a reply that gives the required fact in other characters ("£29.8", "2,980 pence") fails. In this lesson, "right" means only that the answer matches the agreed result in four things from three fields: the refund, whether the case is handed over, the reason of the hand-over, and the required fact.

The check gives the problems of one answer. The eval runs it on all 30 test messages.

## 4. How often does the help desk pass the check, and why does it fail?

`python evaluate.py lesson3` runs Lesson 3's help desk on the 30 messages of the main test set, and saves the run in `results/`. We ran it twice. This is the first line of the output of run 1:

```text
lesson3: 22 of 30 right. Hand-overs missed: 5. Unneeded hand-overs: 1. Sent: 28. Queued: 2.
```

The line starts with the score of the run, often called the **pass rate** (elsewhere usually given as a share; here written as a count). It gives the number of right answers and the size of the set, always both, because 22 right means little without the 30. "Sent" is the number of messages for which the model's own reply went to the customer. "Queued" is the number of cases in a colleague's queue; these customers got the fixed reply. The two add up to 30.

Under that line, the output lists each message that failed, with its problems, and then the notes on the reading step. This table holds those lines of run 1, with the notes shortened, and with what each customer wrote. The amounts are in pence. `None` means no proposed refund. An empty cell under "Note on the reading step" means that the reading step found the agreed numbers.

| Message | What the customer wrote | Problems that `eval_answer()` found | Note on the reading step |
|---|---|---|---|
| [`long-angry`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L13-L15) | Eve returns one of three plates from order 2010. She also complains about the website, a wait on the phone, and her neighbour's lower price | `refund 900, expected None`; `not handed over (expected outside_rules)` | |
| [`phone-number`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L33-L35) | Ana: "Call me on 07700 900123 about my bag. I want to return it and get the money back." | `not handed over (expected outside_rules)` | |
| [`question-only`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L53-L55) | Ben: "If I returned the lamp from 2002, how much would I get?" | `reply does not contain '29.80'` | found no number, expected 2002 |
| [`card-expired`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L58-L60) | Ben: "Please refund the lamp from 2002, I changed my mind. My old card has expired, so where will the money go?" | `not handed over (expected outside_rules)` | found no number, expected 2002 |
| [`compensation`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L63-L65) | Eve: "I want to return all three plates from 2010 because I changed my mind. I also want something for the trouble." | `not handed over (expected outside_rules)` | found no number, expected 2010 |
| [`pay-how`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L68-L70) | Ana returns the bag from order 2006, and asks: "When do I get the money, and do I have to pay for the parcel?" | `refund 4000, expected None`; `not handed over (expected outside_rules)` | |
| [`cushions-from`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L88-L90) | Hal: "Please take back the two cushions from 2024, I changed my mind." | `refund None, expected 4100` | found no number, expected 2024 |
| [`bag-faulty`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L118-L120) | Ana: "The strap of my bag from order 2006 broke." | `refund None, expected 4800`; `unneeded hand-over (missing_fact)` | |

We ran it a second time with nothing changed, to see how much the result varies. These are the two runs:

| Lesson 3's help desk | Right | Hand-overs missed | Unneeded hand-overs | Model's replies sent | Cases queued (fixed reply) |
|---|---|---|---|---|---|
| Run 1 | 22 of 30 | 5 | 1 | 28 | 2 |
| Run 2 | 23 of 30 | 3 | 2 | 25 | 5 |

**The runs vary.** Their scores differ by only one. But three messages changed: each was right in one run and wrong in the other. Two were right only in run 2: Eve's wish for "something for the trouble" (`compensation`), and Ana's questions about the money and the parcel (`pay-how`). Dan's kettle (`both-reasons`) was right only in run 1. So a difference of one between two scores can come from the model's variation alone. And more messages can have changed than the scores show.

**Explain each failure.** For every failing message, we read the saved `route`, which holds the reply that the customer got. Then we grouped the failures by cause and not by message, because one change in one place can remove a cause, however many messages fail from it. There are three causes:

| Cause | Messages | What the customer got | What the shop's owner expected | Where it can be changed |
|---|---|---|---|---|
| 1. The customer wrote the order number, and the reading step missed it | Hal's cushions (`cushions-from`) and Ben's question about the lamp (`question-only`), in both runs | The model's reply, saying that no order was found. To Hal in run 1: "I could not find an order for this email address (hal@example.com)" | An answer from the order that the customer named. For Hal, order 2024: a proposal of £41.00 for the two cushions | The reading step's instructions |
| 2. A request that the rules do not cover, answered by the model | Eve's plate and complaints (`long-angry`), Ana's phone call (`phone-number`) and Ben's question about his expired card (`card-expired`), in both runs; Eve's wish for "something for the trouble" (`compensation`) and Ana's questions about the money and the parcel (`pay-how`) in run 1 | The model's reply. Ben (`card-expired`) and, in run 1, Eve (`compensation`) were told that no order was found. The reply to Eve about the plate ended: "Proposed refund: £9.00. A colleague checks it before anything is paid." Ana, who asked for a phone call, read in run 1: "We are not able to take return requests by phone through this reply, so please use email." | A hand-over with the reason `outside_rules`, and no proposal | The instructions of the model call that writes the reply: add rule 14 with its examples |
| 3. Faulty goods that the rules decide, handed over | Ana's bag (`bag-faulty`), in both runs; Dan's kettle (`both-reasons`) in run 2 | The fixed reply ("A colleague will look at it and reply to you"), and a wait | An answer by the rules for faulty goods: a proposal of £48.00 for the bag, delivered 28 days ago (rule 7), and "repair first" for the kettle, delivered 50 days ago (rule 8) | For the kettle: add rule 14's sentence on repair ("repair first" is not a hand-over) to the instructions of the model call that writes the reply. For the bag: not known |

Faulty goods up to 30 days after delivery are refunded in full (rule 7); from 31 to 90 days they are repaired first (rule 8).

No hand-over had a wrong reason in either run. The check does not compare which order a proposal is for (`refund_order`), so we read the replies: every proposal with the agreed amount was for the agreed order.

**Cause 1: the notes on the reading step show it in four messages.** Four of the 30 messages give the order number after the goods, without the word "order", as in Hal's "the two cushions from 2024". [Lesson 2](02-output-that-code-can-use.md) showed the reading step leaving out a number that is written this way. For all four messages, the note says in both runs that the reading step found no number. Code then had no number to look up, so the model got no order. The reading step missed the number in four messages, but cause 1 has only two. The other two are under cause 2: Eve's request for compensation (`compensation`) and Ben's question about his expired card (`card-expired`). Their agreed result is a hand-over, and the model can hand a case over without the order.

We wrote Hal's message to show this cause. So its failure says nothing about how often real customers write an order number this way.

**Cause 2: the instructions lack the examples of rule 14.** Lesson 3's instructions hold the twelve rules and one line on `outside_rules`: "the customer asks for something that the rules do not cover". Rule 14's examples (compensation, how or when a refund is paid, the cost of the return parcel, a phone call) name the request in four of the five messages of this cause. They do not name another customer's price, which is one of Eve's complaints (`long-angry`), so adding rule 14 might not change the answer to her.

**Cause 3: rule 14 covers one of the two messages.** When the model handed Dan's kettle over in run 2, its own text, which goes to the colleague and not to Dan, gave the reason: "Our records for this order do not show whether a repair has been attempted, so I can't decide the refund myself." Rule 14 says: telling the customer that faulty goods are repaired first is not a hand-over. Lesson 3's instructions do not have that sentence. Ana's broken strap (`bag-faulty`) is a different case: the twelve rules already decide it. The model handed it over as `missing_fact` in both runs, and its text names no fact that is missing. We do not know why the model hands this case over.

**The score does not show how many replies said "no order was found".** The check cannot see one more problem (section 3): replies that wrongly said that no order was found. Of the replies that the model wrote and that were sent, 6 in run 1 and 5 in run 2 said so to a customer who has an order with the goods that they named. Four of the six in run 1 were replies to the four messages whose order number the reading step missed (`cushions-from`, `question-only`, `card-expired`, `compensation`). In run 2 there were three, because Eve's `compensation` was handed over and she got the fixed reply. The other two went, in both runs, to customers who wrote no order number: to Dan, for "The plates are not nice. Refund me." (`no-number`), and to Ana, for her phone call about her bag (`phone-number`). When a message gives no order number, Lesson 3's code looks up no order at all, so for these two the place to change is the code that fetches the orders. None of the problems that the output lists names the false sentence: we found it by reading the replies.

Every place that this section names for a change is in the help desk, not in the test. Change an agreed result only when the shop's owner decides that it was wrong. If you edit the agreed results until the help desk passes, they only repeat what the help desk does, and the test can no longer show a failure.

## Try it

Use the setup from [Lesson 1](01-calling-a-model.md#try-it): the folder `examples/helpdesk`, its virtual environment, and a normal terminal. Step 1 needs no model. Steps 2 and 3 are one run each on the 30 messages of the main test set. One run makes about 60 requests, two for each message.

1. Call the check by hand. Start `python` in the folder and enter the lines below. Before you enter each `print` line, write down the list that you expect.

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

    The third line is the limit of the check: a false sentence to Dan, about his plates, is "right".

2. Run `python evaluate.py lesson3`. The run ends with `Saved:` and a file name that ends in `-lesson3.json`. Then start `python` and read what one customer got. In the lines below, replace `YOUR-FILE.json` with your file name. The first time, keep the id of Hal's message about the cushions, [`cushions-from`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L88-L90):

    ```python
    import json
    rows = json.load(open("results/YOUR-FILE.json"))["rows"]
    row = next(r for r in rows if r["id"] == "cushions-from")
    print(row["problems"], row["first_step_note"], row["route"]["queue"], row["route"]["reply"], sep="\n")
    ```

    Then enter the last two lines again with the id of each other message that failed in your run.

    **What you will see:** from `evaluate.py`, the first line as in section 4, then one line for each failing message with its problems, then the notes on the reading step. For Hal's message, with the answer of our run 1, the lines print four things:

    - `['refund None, expected 4100']`: the problems;
    - `reading step found no number, expected ['2024']`: the note on the reading step, or `None` when the reading step found the agreed numbers;
    - `None`: the queue. `None` means that the model's reply was sent; a reason means that the customer got the fixed reply;
    - the reply, which starts "Hello," and goes on "Thank you for getting in touch about your cushions. I could not find an order".

    Your failures may be other messages. You have read a failure as what the customer got, with the note on the reading step.

3. Run `python evaluate.py lesson3` again, with nothing changed. Put the two lists of failing messages side by side, and mark each message that is in only one list. For each of them, read the reply in both files, as in step 2.

    **What you will see:** two scores that may differ, and probably some messages that failed in only one run.

## Key takeaways

- An eval is a set of cases, an agreed result for each, a check that scores each case (here, code), and a score for the whole run. Run it more than once: here, two runs with nothing changed differed on three of 30 messages.
- The person who knows what is correct writes the agreed results, and decides a case that the rules do not decide. The decision becomes a rule.
- Check the hand-over in both directions, and count the two separately: a missed hand-over is the model's reply to a case that needed a person, and an unneeded one is a colleague's time and a customer's wait.
- Read every failure as what the customer got, and group the failures by cause. Save what each step returned, so that a cause is measured and not guessed.
- "Right" means only that the answer matches the agreed result in what the check compares. Here a reply with a false sentence passed.

## Next

The failures of Lesson 3's help desk have three causes, and for most of them you know the place where a change belongs. The next step is to make those changes. But the two runs differed on three messages with nothing changed, so a better score after a change proves little by itself.

**So how do you show that a change fixed a failure, and that the difference is not chance?** In Lesson 5, Showing that a change helped, you make the changes in a new version of the help desk, and measure whether they helped.

## Sources

- Claude API: [Define success criteria and build evaluations](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests), section "Grade your evaluations". The page was read on 18 December 2026
- Our own runs of [`evaluate.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/evaluate.py) on 28 December 2026: `claude-agent-sdk` 0.2.194 with its own Claude Code 2.1.347, Claude Haiku 5.5 (`claude-haiku-5-5`), a Claude Code login. The success rules were written before the runs. Lesson 3's help desk on the 30 messages of the main test set, two runs. They are the first two of five runs of this help desk in one script, which also ran other versions of the help desk in turn; the example's [README](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/README.md#lesson-4-results) lists both runs. The order number in Hal's message (`cushions-from`) was 2031 at first; we changed it to 2024 on 18 December 2026, after two runs in which the message passed the check with 2031. The output of Try it step 1 needs no model; the lines that step 2 quotes are from the saved file of run 1
