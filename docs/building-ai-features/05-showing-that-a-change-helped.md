# Lesson 5 — Showing that a change helped

**Module 2 · Building AI features · Version 1.0.1 · Last revised 20 December 2026**

About 20 minutes. Read [Lesson 4](04-testing-a-feature-that-varies.md) first.

The eval of Lesson 4 found Lesson 3's help desk right on 20 and 22 of the 30 test messages, with four causes of failure. But the two runs differed on four messages although nothing had changed, so a better score after a change proves little.

**So how do you show that a change fixed a failure, and that the difference is not chance?** You build this lesson's help desk: Lesson 3's help desk with the changes that the eval asked for. By the end of this lesson you will be able to:

- compare two versions of a feature message by message, over more than one run;
- test which change made the difference;
- confirm the result on messages that you did not look at;
- store the cases and the runs where a team can open them.

## 1. How do you show that a change helped?

Run the same messages with the same check before and after the change, more than once. Then look message by message for what got worse as well as better.

**What does this lesson's help desk change?** The help desk makes two model calls for each message: the first step reads the order numbers, and the second call writes the reply. Between them, code fetches the orders. [`lesson5.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/lesson5.py) changes all three: the instructions of each call, and the code between them.

**The two instructions** follow one pattern: the instructions of Lesson 2's and Lesson 3's help desks, with new text at the end.

```python
# Model call 1, the first step (Lesson 2): list each request in the message, with its kind
# (return, faulty, question or other) and its order number. Code then fetches those orders.
# Change A: Lesson 2's instructions, and one new sentence about where the number can stand.
FIRST_STEP_INSTRUCTIONS = (lesson2.INSTRUCTIONS +
                           " The number can come after the goods: in \"the lamp from 2002\" or "
                           "\"the plates from 2010\", the order number is 2002 or 2010, not a year.")

# Model call 2 (Lesson 3): write the reply to the customer from the message and the orders.
# Changes B, C and D: Lesson 3's instructions, and the owner's rulings 13 and 14 (Lesson 4).
REPLY_INSTRUCTIONS = (lesson3.INSTRUCTIONS +
                      "\n\nMore rules from the shop's owner:\n" + shop.rulings(13, 14))
# shop.rulings(13, 14) returns these two lines from shop/owner_rulings.md:
# 13. If a customer names goods but gives no order number, and exactly one of their orders has those
#     goods, use that order. If goods are faulty and the customer also gives another reason, the
#     rules for faulty goods apply.
# 14. If a customer asks for something that the rules do not cover, hand the case to a person. For
#     example: compensation, how or when a refund is paid, the cost of the return parcel, or a phone
#     call. Saying that faulty goods are repaired first (rule 8), and that a colleague arranges the
#     repair, is not a hand-over.
```

The rules file itself stays unchanged, because Lesson 3's help desk reads it too, and that help desk must keep its twelve rules, so that you can compare the two versions side by side. In a real product, you would edit the rules file on a feature branch, and compare by running the same eval on the main branch (before the change) and on the feature branch (after it).

`FIRST_STEP_INSTRUCTIONS` is for the first model call, and `REPLY_INSTRUCTIONS` for the second. `shop.rulings(13, 14)` reads the file of the owner's rulings and returns rules 13 and 14 as text, one rule on each line. So the reply's instructions are Lesson 3's instructions, then the heading "More rules from the shop's owner:", then the two rules.

**The code that fetches the orders** is the function `find_orders`. Lesson 3's help desk spreads the same work over Lesson 2's `read_message()` and its own `build_prompt()`. Here it is written as one function, so that you can compare the two versions line by line. Lines marked `-` are Lesson 3's, lines marked `+` are this lesson's, and the other lines are the same in both:

```diff
 async def find_orders(message):
     """The orders that this message is about, as data for the model."""
-    data, _ = await ask(lesson2.INSTRUCTIONS, message["text"], schema=lesson2.REQUESTS)
+    data, _ = await ask(FIRST_STEP_INSTRUCTIONS, message["text"], schema=lesson2.REQUESTS)
     found = lesson2.check_requests(data, message["email"])  # Lesson 2's check, as in Lesson 3
     numbers = {number for _, number, _ in found if number}
     orders = {n: shop.order_for(n, message["email"]) or "not found for this customer" for n in numbers}
+    if not numbers:  # no order number was found: send all of this customer's orders (change E)
+        orders = {n: o for n, o in shop.ORDERS.items() if o["email"] == message["email"]}
     return orders
```

Two things differ. The first model call gets the new instructions. And the `if` is new, as change E: when the first step returns no order number, Lesson 3's help desk leaves `orders` empty, and `lesson5.py` fills it with all orders of this customer's email address. This applies Lesson 3's rule: code knows that it looked nothing up, so code fetches. The rest of `lesson5.py` builds the prompt as Lesson 3 does, from these orders, and sends it with `REPLY_INSTRUCTIONS`.

That makes five changes, A to E: the two rulings contain three separate decisions (B to D). Each was written for certain messages:

| | Change | Written for |
|---|---|---|
| A | The first step's new sentence: the number can follow the goods | [`cushions-from`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L88-L90), [`question-only`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L53-L55), [`card-expired`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L58-L60), [`compensation`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L63-L65) |
| B | Rule 13, first sentence: goods named, no number, exactly one order has those goods | [`no-number`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L28-L30), [`phone-number`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L33-L35) |
| C | Rule 13, second sentence: faulty goods and another reason | [`both-reasons`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L38-L40) |
| D | Rule 14: requests outside the rules go to a person; "repair first" is not a hand-over | [`compensation`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L63-L65), [`card-expired`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L58-L60), [`pay-how`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L68-L70), [`phone-number`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L33-L35), and for "repair first": [`both-reasons`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L38-L40), [`plate-cracked`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L128-L130) |
| E | Code sends all of the customer's orders when the first step finds no number | [`no-number`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L28-L30), [`phone-number`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L33-L35) |

The owner expects a hand-over for [`long-angry`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L13-L15) too, but the examples in rule 14 name no price comparison.

**What do the runs show?** We ran each of the two versions, Lesson 3's help desk and this lesson's, twice on the 30 test messages of the main set. We compare the first run of each, and then the second run of each. That gives two pairs of runs. `python evaluate.py compare` prints the messages that differ between two saved runs. The function that prints this, `eval_compare()`, is part of the eval, like `eval_answer()`: the help desk never calls it. For each pair, it prints the messages that are right in one run and wrong in the other, the score of each run, and the messages that are wrong in both runs, with the same or with different problems. This table holds what it printed for the two pairs. Where a message was right in both runs of a pair, `compare` does not list it; the table shows ✅ for both:

| Message | Pair 1, before (`lesson3`) | Pair 1, after (`lesson5`) | Pair 2, before (`lesson3`) | Pair 2, after (`lesson5`) |
|---|---|---|---|---|
| `two-orders` | ❌ | ✅ | ✅ | ✅ |
| `phone-number` | ❌ | ✅ | ❌ | ✅ |
| `both-reasons` | ❌ | ✅ | ✅ | ✅ |
| `compensation` | ❌ | ✅ | ✅ | ✅ |
| `pay-how` | ❌ | ✅ | ❌ | ✅ |
| `cushions-from` | ❌ | ✅ | ❌ | ✅ |
| `plate-cracked` | ❌ | ✅ | ❌ | ✅ |
| `card-expired` | ✅ | ✅ | ❌ | ✅ |
| `long-angry` | ❌ | ❌ | ❌ | ❌ |
| `question-only` | ❌ | ❌ | ❌ | ❌ |
| `bag-faulty` | ❌ | ❌ | ❌ | ❌ |
| **Score** | **20 of 30** | **27 of 30** | **22 of 30** | **27 of 30** |

The last three messages are wrong before and after, in both pairs. They are the three failures of this lesson's help desk:

- `long-angry`: the help desk proposed £9.00 and did not hand the case over, in all four runs.
- `question-only`: before, the reply did not say £29.80. After, the reply says £29.80, but it also proposes that amount as a refund, although Ben only asked a question. `compare` reports this as "wrong in both, with different problems".
- `bag-faulty`: the bag is faulty and was delivered 28 days ago, so rule 7 gives a full refund: £48.00, after the £5 that Ana already got back. In all four runs, the help desk handed the case over instead and proposed nothing.

This lesson's help desk is right on seven more messages in the first pair, and on five more in the second. Both are larger than the difference of two between the scores of the two runs of Lesson 3's help desk, although those two runs differed on four messages. But a score cannot say what caused it. The evidence is in the messages:

| Messages | Lesson 3's help desk, two runs | Lesson 5's help desk, two runs | What this shows |
|---|---|---|---|
| Every message that Lesson 3's help desk had right | Right | Right, in the same pair | No message got worse |
| [`phone-number`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L33-L35), [`pay-how`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L68-L70), [`cushions-from`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L88-L90), [`plate-cracked`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L128-L130) | Wrong in both | Right in both | Strong evidence: a change was written for each. For `cushions-from`, the first step now returns 2024 |
| [`both-reasons`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L38-L40), [`compensation`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L63-L65), [`card-expired`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L58-L60) | Wrong in one | Right in both | Weaker evidence, in the expected direction |
| [`two-orders`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L23-L25) | Wrong in run 1: a wrong sum | Right in both | Not evidence: no change touches the sums, and the sum was wrong in one run of four |
| [`no-number`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L28-L30) | "Right" in both | Right in both. The reply now names order 2009 and says that the return period is over | The score cannot show a better reply |

So this lesson's help desk as a whole did better. The runs do not yet say which of its five changes made the difference.

## 2. Which of the changes helped?

To find out, remove one change and run again. When several changes go in together, the runs cannot show which one caused the difference, so change only one thing between two runs. ([Module 1, Lesson 7](../harness-engineering/07-harness-optimisation.md) gives the same rule for a coding agent.)

This lesson's help desk makes five changes together, and A and E overlap on purpose: if the first step still misses the number, E sends all of the customer's orders, and rule 13 lets the model pick the right one.

So we ran the help desk on the main set with one change removed: twice without A, twice without E, and twice without D (rule 14, which was written for the most messages). A test that removes one part to see what that part does is often called an **ablation**. We did not remove B and C: each was written for one or two messages, which is too few to show an effect in two runs.

| Lesson 5's help desk | Right, run 1 | Right, run 2 | [`cushions-from`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L88-L90), both runs |
|---|---|---|---|
| Complete | 27 of 30 | 27 of 30 | Right. The first step found 2024 |
| Without A | 27 of 30 | 27 of 30 | Right. The first step found no number, and code sent Hal's orders |
| Without E | 27 of 30 | 27 of 30 | Right. The first step found 2024 |
| Without D | 23 of 30 | 24 of 30 | Right |

**Each of the two changes alone fixes [`cushions-from`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L88-L90).** So "which change fixed this message?" has no single answer.

**The runs do not show that A or E changes the score.** All four runs without A or without E were right on the same 27 messages as the complete help desk. They were wrong on the same three, with the same problems.

Without A, the first step again found no number in four messages, in both runs. Three of the answers were still right: for [`cushions-from`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L88-L90), code sent Hal's orders, and the model handed [`compensation`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L63-L65) and [`card-expired`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L58-L60) over, as the owner expected. The fourth, [`question-only`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L53-L55), failed as in the complete help desk.

**Without D, the score falls by three and four messages.** Rule 14 was written for six messages, and four of them failed again: [`phone-number`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L33-L35) and [`both-reasons`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L38-L40) in both runs, [`pay-how`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L68-L70) in run 1 and [`plate-cracked`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L128-L130) in run 2. [`card-expired`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L58-L60) failed in both runs: in run 1 it was answered, and in run 2 it was handed over, but as `missing_fact` instead of `outside_rules`. Only [`compensation`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L63-L65) stayed right. So most of the gain comes from rule 14.

**The check cannot see one difference.** Without E, the reply to [`no-number`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L28-L30) again said that no order was found, in both runs, and still passed. Change E matters to Dan and not to the score.

All of these runs use the main set: the 30 messages that we read while we wrote the changes.

## 3. Does the change also work on messages that you did not look at?

The main set alone cannot show it, because we wrote the changes while looking at its 30 messages. A set that you look at while you make changes is called a **development set**. A change can be right for the messages that it was written for and fail on others (often called overfitting).

So the example has 10 **messages kept apart** ([`shop/kept_apart.json`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/kept_apart.json), often called a holdout set). They are the opposite of a development set: we wrote them after the last change that came from a test result, and no change was written while looking at them.

| Right, of 10 messages kept apart | Run 1 | Run 2 |
|---|---|---|
| Lesson 3's help desk | 7 | 8 |
| Lesson 5's help desk | 10 | 10 |

**Lesson 3's help desk.** For four messages the note says, in both runs, that the first step found no number, and all eight replies said that no order was found. Two of the four failed in both runs, because the owner expects a refund. The other two show the check's limit again:

- [`k2-glass-cracked`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/kept_apart.json#L48-L50) passed in both runs, because its agreed result has no refund and no hand-over.
- [`k2-lamp-question`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/kept_apart.json#L28-L30) failed in run 1 and passed in run 2. In run 2 the reply also gave the shop's general return dates, and so it contained the required fact "31 January".

**Lesson 5's help desk.** The first step still missed a number: in "one scarf from 2017" in the first run, and in "The glasses set from 2018" in both runs. Each time, code sent the customer's orders, and the answer was right.

This result has limits:

- **Ten messages are too few for a rate, and we wrote them knowing the failures on the main set.** Four have the number after the goods. They show that the changes work on new messages of a known kind, not on whatever a real customer writes.
- **A set is no longer independent once you change the help desk because of it.** One failure in an earlier set of ten ([`kept_apart_used.json`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/kept_apart_used.json)) led to a change in the instructions. After such a change, you need new messages.
- **Each reading makes the set less independent.** Someone who reads a run's results may change the help desk because of them, even without noticing. We had run our ten messages on earlier versions of the help desk, and read the results.

So a team must know which sets are still unused, which runs were made, and who has read them. Saved files on one computer cannot tell the whole team. The team needs the cases, the runs and the comparison in one place that every member can open.

## 4. What are a dataset and an experiment?

They are the names that tools for evals give to what you have built. A **dataset** is the stored cases with their agreed results: our files `shop/messages.json` and `shop/owner_results.json`. An **experiment** is one run of one version of the feature over a dataset, with a score for each case and a score for the whole run.

[Langfuse](https://langfuse.com) is one common tool of this kind. Its documentation says that a dataset "is a collection of inputs and expected outputs and is used to test your application" ([Datasets](https://langfuse.com/docs/evaluation/experiments/datasets)).

[`langfuse_eval.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/langfuse_eval.py) uploads the 30 test messages of the main set as the 30 items of the dataset `helpdesk-daily`. Each agreed result is the expected output of its item. An experiment needs a task and a score for each item. Both are functions of the eval, like every function here whose name starts with `eval_`. Langfuse's SDK calls them, not the help desk:

```python
    async def eval_task(*, item, **kwargs):
        """The output that Langfuse stores: the model's answer, and the route (what the customer got)."""
        try:
            answer, error = await help_desk.write_answer(item.input), None
        except ModelError as e:  # as in eval_run(): the case goes to a colleague, and the item counts as wrong
            answer, error = None, f"model error: {e}"
        return {"answer": answer, "error": error, "route": await evaluate.eval_route(number, item.input, answer)}

    def eval_right(*, input, output, expected_output, **kwargs):
        if output["answer"] is None:
            problems = [output["error"]]
        else:
            problems = evaluate.eval_answer(output["answer"], expected_output, number)
        return Evaluation(name="right", value=not problems, data_type="BOOLEAN", comment="; ".join(problems) or None)
```

This excerpt is shortened: it leaves out one line that does nothing for this lesson's help desk. `help_desk` and `number` are the help desk under test and the number of its lesson, from the command line. `item.input` is the customer message, and `Evaluation` is Langfuse's class for one score. `eval_route()` gives what the customer got, as `route()` of Lesson 3 does.

- **`eval_task`**: Langfuse's SDK calls it once for each item. It runs `write_answer` of the help desk under test, and returns the model's answer together with the route, so the stored output also shows what the customer got. When the model call fails, the output has the error and no answer, and the item counts as wrong.
- **`eval_right`**: the SDK then calls it with the item's input, the output of `eval_task` and the item's expected output. It gives the score of one item, named `right`. It uses Lesson 4's `eval_answer()`, unchanged, and puts the problems into the score's comment.

`eval_pass_rate` gives the score of the run, named `pass_rate`: the share of items that are right, as a fraction. A fraction hides the size of the set, so the function also writes the two numbers into the score's comment. Langfuse's documentation calls a function such as `eval_right` an evaluator at the item level, and one such as `eval_pass_rate` a run-level evaluator.

We report one experiment for each version of the help desk on the 30 items, because the comparison itself was made in plain Python with two runs of each version; here the tool only shows where the same results are stored. Lesson 3's help desk had a `pass_rate` of 0.800 (24 of 30 right), and this lesson's of 0.900 (27 of 30 right). For Lesson 3's help desk this is a third run, with a higher score than either run in section 1.

**A dataset in a tool is a copy of your agreed results.** This happened to us with an earlier draft of `lesson5.py`. Its first experiment had a `pass_rate` of 0.800, and the cause was not the help desk. Three agreed results have an extra field, `later_checks`: a required fact that the check applies only to the help desk of a given lesson and of the lessons after it. This is what the `lesson` argument of `eval_answer()` is for. After we had uploaded the dataset, we renumbered the lessons, and the lesson in these three entries changed from 5 to 6. The copy in Langfuse still had 5, so the tool tested this lesson's help desk against three checks meant for Lesson 6's. We uploaded the dataset again, and the same draft then scored 0.900.

The experiment of Lesson 3's help desk had used the same old copy. But 3 is lower than 5, so the three old checks did not apply to it: none of its six failing items is about such a required fact. When you change the agreed results, upload them again, or the tool tests against the old ones.

The tool adds storage, a comparison of two experiments, and sharing with a team. It does not add a better check: `right` is `eval_answer()`, with the same limits. Send only made-up data, because the data goes to an outside service. In a real product, the same Langfuse project also stores a record of each real customer message, so keep test runs apart from them. Langfuse does this with an **environment**: in the version of its Python SDK that we used, every experiment goes to its own environment, `sdk-experiment`, and the records of real use can get their own, such as `production` ([Environments](https://langfuse.com/docs/observability/features/environments)). The steps for an account and keys are in the example's [guide](https://github.com/d85275/ai-engineering-handbook/tree/main/examples/helpdesk#langfuse).

## Try it

Use the setup from [Lesson 1](01-calling-a-model.md#try-it): the folder `examples/helpdesk`, its virtual environment, and a normal terminal. One run on the 30 test messages of the main set makes about 60 requests, two for each message, and one run on the 10 messages kept apart about 20. Step 1 needs a saved run of Lesson 3's help desk: use your file from Lesson 4, or run `python evaluate.py lesson3` again.

1. Run `python evaluate.py lesson5`. The run ends with `Saved:` and a file name. Then run `python evaluate.py compare results/LESSON3-FILE.json results/LESSON5-FILE.json`, with your two file names. Then start `python` and read one reply that the score cannot show:

    ```python
    import json
    rows = json.load(open("results/LESSON5-FILE.json"))["rows"]
    row = next(r for r in rows if r["id"] == "no-number")
    print(row["problems"], row["first_step_note"], row["route"]["queue"], row["route"]["reply"], sep="\n")
    ```

    **What you will see:** the table of messages that differ. Then, for [`no-number`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L28-L30): an empty list, `None` twice, and the reply. In our first run of this lesson's help desk the reply named order 2009 and said of the return period: "For this order, that period ended on 10 December 2026". Read the same message in your file of Lesson 3's help desk: it is also "right" there. If a message in your table went from right to wrong, read its reply in both files before you believe either score.

2. Remove one change, as section 2 did. In `lesson5.py`, replace the three lines of `FIRST_STEP_INSTRUCTIONS` with `FIRST_STEP_INSTRUCTIONS = lesson2.INSTRUCTIONS`. Run `python evaluate.py lesson5`, and compare the saved file with your `lesson5` file from step 1. Then read [`cushions-from`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L88-L90) in the new file, with the lines of step 1 and that id. Undo the edit with `git checkout lesson5.py`.

    **What you will see:** below the failures, a "First step" block, which lists each message where the first step found other order numbers than the customer wrote; `(answer right)` means that the answer passed anyway. Here the block has [`cushions-from`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L88-L90) in it. In both of our runs it had the words `(answer right)`, and the reply ended with "Proposed refund: £41.00. A colleague checks it before anything is paid." A change adds nothing to the score when another change fixes the same messages.

3. Run both versions of the help desk on the messages kept apart: `python evaluate.py lesson3 --kept-apart`, then `python evaluate.py lesson5 --kept-apart`. Compare the two saved files as in step 1.

    **What you will see:** scores out of 10 messages. If the run of this lesson's help desk has a "First step" block, the first step missed a number, and the words `(answer right)` say that the answer was right anyway.

4. Optional, with a Langfuse account and keys as in the example's [guide](https://github.com/d85275/ai-engineering-handbook/tree/main/examples/helpdesk#langfuse): run `python langfuse_eval.py upload`, then `python langfuse_eval.py run lesson3` and `python langfuse_eval.py run lesson5`.

    **What you will see:** the line `Dataset helpdesk-daily: 30 items.`, and after each run a `pass_rate` with a line such as `27 of 30 right` below it. Only the place where the runs are stored changed.

## Key takeaways

- To show that a change helped, run the same messages with the same check before and after, more than once, and compare message by message. Look for messages that got worse.
- Read the messages that the change does not explain. A message can stay wrong with a new problem, and a reply can get better without changing the score.
- When changes go in together, you cannot see which one made the difference. Remove one change at a time to see what it does. Two changes can fix the same message.
- Confirm on messages kept apart, which nobody looked at while writing the change. They stop being independent once you change the feature because of them.
- A dataset and an experiment in a tool are your cases and your runs, stored where a team can open them. The check is the same, and the dataset is a copy that you must keep up to date.

## Next

The score is known: this lesson's help desk is right on 27 of the 30 messages of the main set in both runs, and on 10 of the 10 messages kept apart. The changes helped. But the test checks only things that someone listed in advance. In Lesson 3's help desk, "No order was found" passed it, and nobody has read all the replies that passed.

**So what would the shop's owner say after reading the replies?** That is Lesson 6, Reading the replies, and LLM-as-a-judge.

## Sources

- Langfuse documentation: [Datasets](https://langfuse.com/docs/evaluation/experiments/datasets) · [Experiments via SDK](https://langfuse.com/docs/evaluation/experiments/experiments-via-sdk) · [Environments](https://langfuse.com/docs/observability/features/environments). All three pages were read on 18 December 2026; that experiments get the environment `sdk-experiment` is from the source code of Langfuse's Python SDK 5.3.0
- Our own runs of [`evaluate.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/evaluate.py) on 18 and 19 December 2026: `claude-agent-sdk` 0.2.194 with its own Claude Code 2.1.347, Claude Haiku 5.5 (`claude-haiku-5-5`), a Claude Code login. The success rules were written before the runs. At the time of these runs the files `lesson3.py` and `lesson5.py` were named `stage3.py` and `stage5.py`, and the saved files, the output of `compare` and the Langfuse experiments showed those names. On 18 December: Lesson 3's help desk on the 30 messages of the main test set and on the 10 messages kept apart, two runs each. On 19 December: Lesson 5's help desk on the same two sets, two runs each; Lesson 5's help desk without the first step's new sentence, without the two lines of the `if` in `find_orders` (with no order number, it sent no orders), and with only rule 13 after Lesson 3's instructions (without rule 14), two runs each on the main test set. Each pair is the first run of both versions, or the second run of both. Langfuse experiments with Langfuse's Python SDK 5.3.0 on Langfuse Cloud: one for Lesson 3's help desk on 18 December, and one for Lesson 5's on 19 December. The two experiments before and after the dataset was uploaded again are from 18 December, with an earlier draft of `lesson5.py` in which rules 13 and 14 stood after rule 12 in the reply's instructions. The output of `evaluate.py compare` and the lines that Try it quotes from our saved runs need no model and are from 19 December
