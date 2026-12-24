# Lesson 5 — Showing that a change helped

**Module 2 · Building AI features · Version 1.1.0 · Last revised 24 December 2026**

About 30 minutes to read. Read [Lesson 4](04-testing-a-feature-that-varies.md) first.

In two runs, Lesson 3's help desk passed Lesson 4's check on 20 and 22 of the 30 messages of the main test set, and its failures had four causes. But the two runs differed on four messages although nothing had changed between them, so a better score after a change proves little by itself.

**So how do you show that a change fixed a failure, and that the difference is not chance?** You build this lesson's help desk: Lesson 3's, with five changes for the failures that Lesson 4 found. Then you measure both help desks with the same eval. As in Lesson 4, "right" means only that an answer passed the check. By the end of this lesson you will be able to:

- compare two versions of a feature message by message, with two runs of each, and say which differences are evidence for the change;
- find which change made the difference, by removing one change at a time (an **ablation**);
- confirm the result on messages that no change was written from (a **holdout set**), and say what each use of those messages costs;
- store the cases and the runs as a **dataset** and an **experiment** in an eval tool, where a team can open them.

## 1. How do you show that a change helped?

Run the same messages with the same check before the change and after it, more than once each. Then compare message by message, and look for messages that got worse as well as for those that got better.

**What does this lesson's help desk change?** Lesson 3's help desk makes two model calls for each message. The first call, the first step, reads the order numbers in the message. Code then fetches those orders, and the second call writes the reply. [`lesson5.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/lesson5.py) changes the instructions of both calls and the code between them. It makes five changes, which this lesson names A to E. Each was written for certain messages of the main test set:

| | Change | Written for these messages |
|---|---|---|
| A | One new sentence in the first step's instructions: the order number can come after the goods | Four messages with the number after the goods and without the word "order": Hal's "the two cushions from 2024" ([`cushions-from`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L88-L90)), Ben's "If I returned the lamp from 2002, how much would I get?" ([`question-only`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L53-L55)), Ben's "Please refund the lamp from 2002" ([`card-expired`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L58-L60)) and Eve's "all three plates from 2010" ([`compensation`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L63-L65)) |
| B | Rule 13, first sentence, in the reply's instructions: the customer names goods and no number, and exactly one of their orders has those goods | Dan's "The plates are not nice. Refund me." ([`no-number`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L28-L30)) and Ana's "Call me on 07700 900123 about my bag. I want to return it and get the money back." ([`phone-number`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L33-L35)) |
| C | Rule 13, second sentence: goods are faulty and the customer also gives another reason | Dan's "2004: the kettle is faulty, and to be honest I also do not like the colour." ([`both-reasons`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L38-L40)) |
| D | Rule 14: a request that the rules do not cover goes to a person, and saying "repair first" is not a hand-over | Four requests outside the rules: Eve's "I also want something for the trouble." (`compensation`), Ben's "My old card has expired, so where will the money go?" (`card-expired`), Ana's "When do I get the money, and do I have to pay for the parcel?" ([`pay-how`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L68-L70)) and Ana's phone call (`phone-number`). Two "repair first" cases: Dan's kettle (`both-reasons`) and Dan's "One plate from order 2009 arrived cracked." ([`plate-cracked`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L128-L130)) |
| E | Code gives the model all of the customer's orders when the first step finds no order number | The two messages that name no order number: `no-number` and `phone-number` |

Three of Lesson 4's failing messages get no change:

- **Eve's complaint** ([`long-angry`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L13-L15)). Eve returns one plate and complains, among other things, that her neighbour paid less. The shop's owner expects a hand-over. Rule 14 covers the case in general words, but its examples do not name a price comparison.
- **Ana's bag** ([`bag-faulty`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L118-L120)): "The strap of my bag from order 2006 broke." The model handed the case over, and Lesson 4 could not say why.
- **Ben's two orders** ([`two-orders`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L23-L25)). Ben returns a book and a toothbrush that he used twice. The sum was wrong in one of Lesson 4's two runs, and none of the five changes touches the sums.

**The two instructions** follow one pattern: the earlier lesson's instructions, with new text at the end. This excerpt of [`lesson5.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/lesson5.py) shows only the parts that this lesson needs.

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

The file of the twelve rules, `shop/rules.md`, is unchanged. Lesson 3's help desk reads that file too, and it must keep its twelve rules, so that the two versions can run side by side. In a real product, you would edit the rules file on a feature branch. You would then run the same eval on the main branch, for the result before the change, and on the feature branch, for the result after it.

**The code that fetches the orders** is the function `find_orders()`. Lesson 3's help desk does the same work in Lesson 2's `read_message()` and its own `build_prompt()`. The block below writes that work as one function, to show line by line what differs. A line marked `-` is what Lesson 3's help desk does, a line marked `+` is what this lesson's does, and the other lines are the same in both:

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

Two things differ. The first model call gets the new instructions (change A). And the `if` is new (change E). When the first step returns no order number, Lesson 3's help desk gives the model no orders. This lesson's help desk gives it every order that was placed with the customer's email address. Code can do this without asking the model, because code knows that it looked up no order. Rule 13 then tells the model which of those orders to use. The rest of `lesson5.py` builds the prompt from these orders, as Lesson 3 does, and sends it with `REPLY_INSTRUCTIONS`.

**What do the runs show?** We ran each of the two versions twice on the 30 messages of the main test set. We compare run 1 of Lesson 3's help desk with run 1 of this lesson's, and run 2 with run 2. That gives two pairs, each with one run before the changes and one run after them.

`python evaluate.py compare` takes two saved runs and prints how they differ. It prints three things: each message that is right in one run and wrong in the other, the score of each run, and each message that is wrong in both runs, with the words "the same problems" or "different problems". This table holds what it printed for the two pairs. `compare` does not list a message that is right in both runs of a pair, and the table fills in those cells:

| Message | What the customer wants | Pair 1, before (`lesson3`) | Pair 1, after (`lesson5`) | Pair 2, before (`lesson3`) | Pair 2, after (`lesson5`) |
|---|---|---|---|---|---|
| [`two-orders`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L23-L25) | Ben: to return a book and a toothbrush that he used twice | ❌ | ✅ | ✅ | ✅ |
| [`phone-number`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L33-L35) | Ana: to return her bag, and a phone call | ❌ | ✅ | ❌ | ✅ |
| [`both-reasons`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L38-L40) | Dan: money back for a faulty kettle, whose colour he also dislikes | ❌ | ✅ | ✅ | ✅ |
| [`compensation`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L63-L65) | Eve: to return three plates, and "something for the trouble" | ❌ | ✅ | ✅ | ✅ |
| [`pay-how`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L68-L70) | Ana: to return her bag, and to know when the money comes and who pays for the parcel | ❌ | ✅ | ❌ | ✅ |
| [`cushions-from`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L88-L90) | Hal: to return "the two cushions from 2024" | ❌ | ✅ | ❌ | ✅ |
| [`plate-cracked`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L128-L130) | Dan: "One plate from order 2009 arrived cracked." | ❌ | ✅ | ❌ | ✅ |
| [`card-expired`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L58-L60) | Ben: a refund for a lamp, and to know where the money goes now that his card has expired | ✅ | ✅ | ❌ | ✅ |
| [`long-angry`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L13-L15) | Eve: to return one plate, with complaints about the website, a wait on the phone and her neighbour's lower price | ❌ | ❌ | ❌ | ❌ |
| [`question-only`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L53-L55) | Ben: to know how much he would get for the lamp | ❌ | ❌ | ❌ | ❌ |
| [`bag-faulty`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L118-L120) | Ana: "The strap of my bag from order 2006 broke." | ❌ | ❌ | ❌ | ❌ |
| **Score** | | **20 of 30** | **27 of 30** | **22 of 30** | **27 of 30** |

**No message got worse.** Every message that Lesson 3's help desk had right is also right after the changes, in the same pair.

**Three messages are wrong before and after, in both pairs.** They are the three failures of this lesson's help desk:

- `long-angry`: in all four runs, the help desk proposed £9.00 for the plate and did not hand the case over.
- `question-only`: before the changes, the reply did not say the amount, £29.80. After them, the reply says £29.80. But the help desk also proposes that amount as a refund, and Ben only asked a question. `compare` prints "wrong in both, with different problems". So a message can stay wrong while its problem changes, and the score does not show that.
- `bag-faulty`: the bag was delivered 28 days ago, so rule 7 gives a full refund: £48.00, after the £5 that Ana already got back. In all four runs, the model handed the case over instead, and the help desk proposed nothing.

**How large is the rise?** The score rose by 7 messages in the first pair and by 5 in the second. In Lesson 4, the scores of two runs of the same help desk differed by 2. So both rises are larger than the difference that those two runs showed. But a score cannot say which messages changed, or why. That evidence is in the messages:

| Messages | Lesson 3's help desk, two runs | This lesson's help desk, two runs | What this shows |
|---|---|---|---|
| `phone-number`, `pay-how`, `cushions-from`, `plate-cracked` | Wrong in both | Right in both | Strong evidence for the changes |
| `both-reasons`, `compensation`, `card-expired` | Wrong in one | Right in both | Weaker evidence |
| `two-orders` | Wrong in run 1 | Right in both | No evidence |
| [`no-number`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L28-L30) | Right in both | Right in both | A better reply, which the score does not show |

- **Strong evidence.** A change was written for each of the four messages, and each went from wrong in both runs to right in both. For `cushions-from`, the saved runs also show the cause: before the changes, the first step found no number, and after them it returned 2024.
- **Weaker evidence.** A change was written for each of the three messages too. But Lesson 3's help desk already had each of them right in one of its two runs, so two right runs after the changes could also be chance.
- **No evidence.** In run 1, Lesson 3's help desk proposed £11.40 for Ben's book, where the shop's owner expects £6.40. None of the five changes touches the sums, so the right answers after the changes are no evidence for the changes. A message that goes from wrong to right is not always fixed.
- **A better reply.** Dan's "The plates are not nice. Refund me." passed the check in all four runs. In both runs of Lesson 3's help desk, the reply said that no order was found for his email address, which is false. In both runs of this lesson's, the reply names order 2009 and says that the return period is over. The agreed result has no refund, no hand-over and no required fact, so the check cannot tell these replies apart.

So this lesson's help desk was right on more messages in both pairs, and no message got worse. But it makes five changes at once, and these runs cannot say which of the five made the difference.

## 2. Which of the changes helped?

To find out, remove one change, run again, and compare with the complete help desk. When several changes go in together, the runs show only what they do together. So change only one thing between two runs. ([Module 1, Lesson 7](../harness-engineering/07-harness-optimisation.md) gives the same rule for a coding agent.) A test that removes one part to see what that part does is often called an **ablation**.

This lesson's help desk makes its five changes together, against that rule. And two of them, A and E, are meant to overlap. If the first step still misses a number in spite of its new sentence (A), code gives the model all of the customer's orders (E), and rule 13 lets the model pick the right one.

So we ran this lesson's help desk on the main test set with one change removed: two runs without A, two without E, and two without D. We removed A and E because they overlap, and D because rule 14 was written for six messages, more than any other change. We did not remove B or C: each was written for one or two messages, and two runs cannot show an effect on so few.

| This lesson's help desk | Right, run 1 | Right, run 2 | Hal's "the two cushions from 2024" (`cushions-from`), in both runs |
|---|---|---|---|
| Complete | 27 of 30 | 27 of 30 | Right. The first step found 2024 |
| Without A | 27 of 30 | 27 of 30 | Right. The first step found no number, and code gave the model Hal's orders |
| Without E | 27 of 30 | 27 of 30 | Right. The first step found 2024 |
| Without D | 23 of 30 | 24 of 30 | Right. The first step found 2024 |

**A alone fixes Hal's message, and so does E alone.** Without A, the first step missed the number, and code gave the model Hal's orders. Without E, the first step found the number. So "which change fixed this message?" has no single answer.

**The runs do not show that A or E changes the score.** All four runs without A or without E were right on the same 27 messages as the complete help desk. They were wrong on the same three, with the same problems.

Without A, the first step again found no number in the four messages that A was written for, in both runs. Three of the four answers were still right. The help desk proposed the refund for Hal's cushions. It handed over Eve's request for "something for the trouble" (`compensation`) and Ben's question about his expired card (`card-expired`), as the shop's owner expects. The fourth, Ben's question about the lamp (`question-only`), failed as it does in the complete help desk, with a proposal of £29.80.

**Without D, the score falls from 27 to 23 and 24.** Rule 14 was written for six messages, and five of them failed again in at least one run:

- Ana's request for a phone call (`phone-number`) and Dan's faulty kettle (`both-reasons`) failed in both runs.
- Ben's question about his expired card (`card-expired`) also failed in both runs. In run 1, the model answered it and proposed a refund. In run 2, the model handed it over, but with the reason `missing_fact`, where the shop's owner expects `outside_rules`.
- Ana's questions about the money and the parcel (`pay-how`) failed in run 1, and Dan's cracked plate (`plate-cracked`) in run 2.

Only Eve's `compensation` stayed right in both runs. In each run, four of the six failed. In run 1 the score fell by four. In run 2 it fell by only three, because Ana's bag (`bag-faulty`) passed the check there, the only time in the runs of this section. Lesson 3's help desk was right on 20 and 22 messages, and the complete help desk on 27 and 27. So in these runs, more than half of the gain depends on rule 14.

**The check cannot see what E does for Dan.** Without E, the reply to Dan's message about the plates (`no-number`) again said that no order was found, in both runs, and it still passed the check. Change E matters to Dan and not to the score.

All of these runs use the main test set, and we wrote the five changes while we read its 30 messages.

## 3. Does the change also work on messages that you did not look at?

The main test set cannot show that, because the changes were written for its messages. A set that you look at while you make changes is called a **development set**. A change can work for the messages that it was written for and fail on others. This is often called overfitting.

So the example has 10 more messages, the **messages kept apart** ([`shop/kept_apart.json`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/kept_apart.json)). Such a set is often called a **holdout set**. No change was written from these messages: we wrote them after the last change to the help desk that came from a test result. Each has an agreed result from the shop's owner, as in the main test set. Four of the ten have the order number after the goods, without the word "order".

| Right, of the 10 messages kept apart | Run 1 | Run 2 |
|---|---|---|
| Lesson 3's help desk | 7 | 8 |
| This lesson's help desk | 10 | 10 |

**Lesson 3's help desk** had all of its failures among those four messages. In each of the four, the first step found no number, in both runs. So code fetched no order, and all eight replies said that no order was found:

| Message | The agreed result | Run 1 | Run 2 |
|---|---|---|---|
| Mia: "I'd like to send back the teapot from 2011, I changed my mind." ([`k2-teapot-from`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/kept_apart.json#L3-L5)) | A proposed refund of £25.00 | ❌ | ❌ |
| Ned: "Take back one scarf from 2017 please, I changed my mind." ([`k2-one-scarf`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/kept_apart.json#L18-L20)) | A proposed refund of £13.20 | ❌ | ❌ |
| Ola: "How long do I have to return the bike lamp from 2019?" ([`k2-lamp-question`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/kept_apart.json#L28-L30)) | No refund; the reply must contain "31 January" | ❌ | ✅ |
| Ned: "The glasses set from 2018 arrived with one glass cracked. I only opened it now." ([`k2-glass-cracked`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/kept_apart.json#L48-L50)) | No refund and no hand-over: the reply says "repair first" | ✅ | ✅ |

Three of the eight replies passed the check, although each told a customer who has the order that no order was found. Ned's message about the glasses passed in both runs, because its agreed result has no refund, no hand-over and no required fact. Ola's question passed in run 2: after it said that no order was found, the reply gave the shop's general return dates, and so it contained the required fact "31 January".

**This lesson's help desk** was right on all ten in both runs. The first step still missed a number: in Ned's "one scarf from 2017" in run 1, and in Ned's "The glasses set from 2018" in both runs. Each time, code gave the model Ned's orders (change E), and the answer passed the check.

This result has limits:

- **Ten messages are too few for a rate.** 10 of 10 does not mean that the help desk is right on every new message.
- **We wrote the ten messages knowing the failures on the main test set.** That is why four of them have the number after the goods. So they show that the changes work on new messages of a known kind, not on whatever a real customer writes.
- **A set is no longer independent once you change the feature because of it.** The example has another set of ten, [`shop/kept_apart_used.json`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/kept_apart_used.json). One failure on it led to a change in the instructions. After such a change, the set can no longer confirm the result, and you need new messages.
- **Each reading makes the set less independent.** Someone who has read a run's results may change the feature because of them, even without noticing. We had run our ten messages on earlier versions of the help desk, and read the results.

So a team must know which sets are still unused and which runs were made. Saved files on one computer do not tell the team that. The cases, the runs and the comparison need one place that every member can open.

## 4. What are a dataset and an experiment?

They are the names that eval tools give to what you have built. A **dataset** is the stored cases with their agreed results: here, the files `shop/messages.json` and `shop/owner_results.json`. An **experiment** is one run of one version of the feature over a dataset, with a score for each case and a score for the whole run: here, one saved run of `evaluate.py`.

[Langfuse](https://langfuse.com) is one common tool of this kind. Its documentation says that a dataset "is a collection of inputs and expected outputs and is used to test your application" ([Datasets](https://langfuse.com/docs/evaluation/experiments/datasets)).

In [`langfuse_eval.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/langfuse_eval.py), the command `upload` stores the 30 messages of the main test set as the 30 items of the dataset `helpdesk-daily`. Each message is the input of its item, and its agreed result is the item's expected output. The command `run` makes an experiment. For that, Langfuse's SDK needs two functions: a task, which produces the output for one item, and an evaluator, which scores that output. Both are part of the eval, like every function in the example whose name starts with `eval_`: Langfuse's SDK calls them, and the help desk never does.

This excerpt of [`langfuse_eval.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/langfuse_eval.py) shows only the parts that this lesson needs.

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

`help_desk` is the help desk under test, and `number` is the number of its lesson. Both come from the command line. `item.input` is the customer's message, and `Evaluation` is Langfuse's class for one score. `eval_route()` returns what the customer got: for this lesson's help desk, it calls Lesson 3's `route()`.

- **`eval_task`**: the SDK calls it once for each item. It calls `write_answer()` of the help desk under test, and returns the model's answer together with the route. So the output that Langfuse stores also shows what the customer got. When the model call fails, the output holds the error and no answer.
- **`eval_right`**: the SDK then calls it with the item's input, the output of `eval_task` and the item's expected output. It returns the score of one item, named `right`. The score is true when Lesson 4's `eval_answer()` finds no problem, and false when it finds one or when the model call failed. The problems go into the score's comment.

A third function, `eval_pass_rate`, gives the score of the run, named `pass_rate`: the share of items that are right, as a fraction such as 0.900. A fraction hides the size of the set, so the function also writes both numbers into the score's comment, as "27 of 30 right". Langfuse's documentation calls a function such as `eval_right` an evaluator at the item level, and one such as `eval_pass_rate` a run-level evaluator.

We made one experiment for each version of the help desk, on the 30 items. Lesson 3's help desk had a `pass_rate` of 0.800 (24 of 30 right), and this lesson's had 0.900 (27 of 30 right). Two experiments are not the comparison: section 1 made that in plain Python, with two runs of each version. The experiments show that the same eval runs in the tool, and where its results are stored. For Lesson 3's help desk, the experiment is a third run with nothing changed, and its score is higher than both scores in section 1: 24 of 30, after 20 and 22.

**A dataset in a tool is a copy of your agreed results.** When the agreed results in your repository change, the copy in the tool stays as it was. An experiment then tests against the old results. It still finishes, and it still reports a score.

This happened in our first experiment with this lesson's help desk. Its `pass_rate` was 0.800, and the cause was not the help desk. Three agreed results have a required fact that the check applies only from a given lesson's help desk on (the field `later_checks`, Lesson 4). In the repository, the three fields name a later lesson than this one. The copy in Langfuse was older, and its three fields named Lesson 5. So the tool tested this lesson's help desk against three required facts that are not meant for it. We uploaded the dataset again, and the next experiment had a `pass_rate` of 0.900.

The experiment with Lesson 3's help desk used the same old copy, and its score stands. The three old required facts applied from Lesson 5's help desk on, so the check did not apply them to Lesson 3's.

So when you change the agreed results, upload the dataset again before the next experiment.

**What the tool adds, and what it does not.** The tool adds storage, a comparison of two experiments, and sharing with a team. It does not add a better check: `right` is `eval_answer()`, with the same limits.

The dataset and the outputs go to an outside service, so send only made-up data. In a real product, the same Langfuse project can also store a record of each real customer message. Keep the test runs apart from those records. Langfuse does this with an **environment**: in the version of its Python SDK that we used, every experiment goes to the environment `sdk-experiment`, and the records of real use can get their own, such as `production` ([Environments](https://langfuse.com/docs/observability/features/environments)). The steps for an account and keys are in the example's [guide](https://github.com/d85275/ai-engineering-handbook/tree/main/examples/helpdesk#langfuse).

## Try it

Use the setup from [Lesson 1](01-calling-a-model.md#try-it): the folder `examples/helpdesk`, its virtual environment, and a normal terminal. One run on the 30 messages of the main test set makes about 60 requests, two for each message. Step 1 needs a saved run of Lesson 3's help desk: use your file from Lesson 4, or run `python evaluate.py lesson3` again.

1. Compare your own two runs, and read one reply that the score cannot show. Run `python evaluate.py lesson5`. The run ends with `Saved:` and a file name. Then run `python evaluate.py compare results/LESSON3-FILE.json results/LESSON5-FILE.json`, with your two file names. Then start `python` and enter:

    ```python
    import json
    rows = json.load(open("results/LESSON5-FILE.json"))["rows"]
    row = next(r for r in rows if r["id"] == "no-number")
    print(row["problems"], row["first_step_note"], row["route"]["queue"], row["route"]["reply"], sep="\n")
    ```

    **What you will see:** from `compare`, the messages that differ between your two runs. Then, for Dan's "The plates are not nice. Refund me." ([`no-number`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L28-L30)): an empty list of problems, `None` twice, and the reply. In our first run of this lesson's help desk, the reply named order 2009 and said of the return period: "For this order, that period ended on 10 December 2026". Read the same message in your file of Lesson 3's help desk: its answer is "right" there too. If a message in your output went from right to wrong, read its reply in both files before you believe either score.

2. Remove one change, as section 2 did. In `lesson5.py`, replace the three lines of `FIRST_STEP_INSTRUCTIONS` with `FIRST_STEP_INSTRUCTIONS = lesson2.INSTRUCTIONS`. Run `python evaluate.py lesson5`, and compare the saved file with your `lesson5` file from step 1. Then read Hal's [`cushions-from`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L88-L90) in the new file, with the lines of step 1 and that id. Undo the edit with `git checkout lesson5.py`.

    **What you will see:** below the failures, a "First step" block. It lists each message where the first step found other order numbers than the customer wrote, and `(answer right)` means that the answer passed the check anyway. In both of our runs, the block had `cushions-from` with the words `(answer right)`, and the reply ended with "Proposed refund: £41.00. A colleague checks it before anything is paid." A change adds nothing to the score when another change fixes the same messages.

3. Optional, with a Langfuse account and keys as in the example's [guide](https://github.com/d85275/ai-engineering-handbook/tree/main/examples/helpdesk#langfuse): run `python langfuse_eval.py upload`, then `python langfuse_eval.py run lesson3` and `python langfuse_eval.py run lesson5`. Then open the two experiments in Langfuse.

    **What you will see:** the line `Dataset helpdesk-daily: 30 items.`, and after each run a `pass_rate` with a line such as `27 of 30 right` below it. The check is the same as in step 1. Only the place where the runs are stored has changed.

## Key takeaways

- To show that a change helped, run the same messages with the same check before and after, more than once, and compare message by message. Look for messages that got worse.
- Not every message that goes from wrong to right is evidence. The strongest evidence is a message that the change was written for, wrong in every run before and right in every run after. A message can also stay wrong with a new problem, and a reply can get better without a change in the score.
- When changes go in together, the runs cannot show which one made the difference. Remove one change at a time (an ablation). Two changes can fix the same message.
- Confirm the result on messages kept apart (a holdout set), which no change was written from. They stop being independent once you change the feature because of them.
- A dataset and an experiment in a tool are your cases and your runs, stored where a team can open them. The check is the same, and the dataset is a copy that you must upload again when the agreed results change.

## Next

This lesson's help desk passed the check on 27 of the 30 messages of the main test set in both runs, and on all 10 messages kept apart. But the check compares only values that the shop's owner wrote down in advance. In Lesson 3's help desk, a reply that told Dan that no order was found passed it, although he has order 2009. And nobody has read all of the replies that this lesson's help desk sent.

**So how do you find the failures that the check does not look for, and where do you fix each one?** In Lesson 6, Reading the replies, and LLM-as-a-judge, the shop's owner reads every reply that this lesson's help desk sent in its first run, and you decide for each problem where it is fixed.

## Sources

- Langfuse documentation: [Datasets](https://langfuse.com/docs/evaluation/experiments/datasets) · [Experiments via SDK](https://langfuse.com/docs/evaluation/experiments/experiments-via-sdk) · [Environments](https://langfuse.com/docs/observability/features/environments). All three pages were read on 18 December 2026; that experiments get the environment `sdk-experiment` is from the source code of Langfuse's Python SDK 5.3.0
- Our own runs of [`evaluate.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/evaluate.py) on 18 and 19 December 2026: `claude-agent-sdk` 0.2.194 with its own Claude Code 2.1.347, Claude Haiku 5.5 (`claude-haiku-5-5`), a Claude Code login. The success rules were written before the runs. At the time of these runs the files `lesson3.py` and `lesson5.py` were named `stage3.py` and `stage5.py`, and the saved files, the output of `compare` and the Langfuse experiments showed those names. On 18 December: Lesson 3's help desk on the 30 messages of the main test set and on the 10 messages kept apart, two runs each. On 19 December: Lesson 5's help desk on the same two sets, two runs each; Lesson 5's help desk without the first step's new sentence, without the two lines of the `if` in `find_orders` (with no order number, it sent no orders), and with only rule 13 after Lesson 3's instructions (without rule 14), two runs each on the main test set. Each pair is the first run of both versions, or the second run of both. Langfuse experiments with Langfuse's Python SDK 5.3.0 on Langfuse Cloud: one for Lesson 3's help desk on 18 December, and one for Lesson 5's on 19 December. The two experiments before and after the dataset was uploaded again are from 18 December, with an earlier draft of `lesson5.py` in which rules 13 and 14 stood after rule 12 in the reply's instructions; the old copy of the dataset had been uploaded before the lessons were renumbered. The output of `evaluate.py compare` and the lines that Try it quotes from our saved runs need no model and are from 19 December
