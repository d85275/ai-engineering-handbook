# Lesson 5 — Showing that a change helped

**Module 2 · Building AI features · Version 1.2.0 · Last revised 28 December 2026**

About 35 minutes to read. Read [Lesson 4](04-testing-a-feature-that-varies.md) first.

In two runs, Lesson 3's help desk passed Lesson 4's check on 20 and 22 of the 30 messages of the main test set, and its failures had four causes. But the two runs differed on four messages although nothing had changed between them, so a better score after a change proves little by itself.

**So how do you show that a change fixed a failure, and that the difference is not chance?** You build this lesson's help desk: Lesson 3's, with five changes for the failures that Lesson 4 found. Then you measure both help desks with the same eval. As in Lesson 4, "right" means only that an answer passed the check. By the end of this lesson you will be able to:

- compare two versions of a feature message by message, with two runs of each, and say which differences are evidence for the change;
- measure what each change does, by removing one change at a time (an **ablation**) and counting what that change was written for;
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

When the first step returns no order number, Lesson 3's help desk gives the model no orders. This lesson's help desk gives it every order that was placed with the customer's email address. Code can do this without asking the model, because code knows that it looked up no order. Rule 13 then tells the model which of those orders to use. The rest of `lesson5.py` builds the prompt from these orders, as Lesson 3 does, and sends it with `REPLY_INSTRUCTIONS`.

**What do the runs show?** We ran each of the two versions twice on the 30 messages of the main test set. We compare the runs in two pairs: run 1 of Lesson 3's help desk with run 1 of this lesson's, and run 2 with run 2.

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

- **Strong evidence.** A change was written for each of the four messages, and each went from wrong in both runs to right in both. For `cushions-from`, the saved runs also show the cause: before the changes, the first step found no number, and after them it returned 2024. One caution: we chose this message's order number so that the failure would show. With its first number, 2031, the message passed the check in two runs of Lesson 3's help desk, and we then changed the number to 2024 ([Lesson 4's Sources](04-testing-a-feature-that-varies.md#sources)). So the message shows that the changes fix a failure that we built on purpose. It does not show how often a real message fails this way.
- **Weaker evidence.** A change was written for each of the three messages too. But Lesson 3's help desk already had each of them right in one of its two runs, so two right runs after the changes could also be chance.
- **No evidence.** In run 1, Lesson 3's help desk proposed £11.40 for Ben's book, where the shop's owner expects £6.40. None of the five changes touches the sums, so the right answers after the changes are no evidence for the changes. A message that goes from wrong to right is not always fixed.
- **A better reply.** Dan's "The plates are not nice. Refund me." passed the check in all four runs. In both runs of Lesson 3's help desk, the reply said that no order was found for his email address, which is false. In both runs of this lesson's, the reply names order 2009 and says that the return period is over. The agreed result has no refund, no hand-over and no required fact, so the check cannot tell these replies apart.

This lesson's help desk makes five changes at once, and these runs cannot say which of the five made the difference.

## 2. Which of the changes helped?

To find out, remove one change, run again, and compare with the complete help desk. The rule is to change only one thing between two runs. ([Module 1, Lesson 7](../harness-engineering/07-harness-optimisation.md) gives the same rule for a coding agent.) A test that removes one part to see what that part does is often called an **ablation**.

This lesson's help desk breaks that rule, and two of its changes, A and E, are meant to overlap. If the first step still misses a number in spite of its new sentence (A), code gives the model all of the customer's orders (E), and rule 13 lets the model pick the right one.

So we made three copies of this lesson's help desk, each with one change removed: one without A, one without E and one without D. We removed A and E because they overlap, and D because rule 14 was written for six messages, more than any other change. We did not remove B or C, so the runs below do not show what either does alone.

**What do you count?** The score is not enough: in section 1, the reply to Dan got better and the score did not move. So for each change we also counted what it was written to do. Before the runs, we wrote down the difference that each count must reach.

Five versions then ran on the main test set, five times each: Lesson 3's help desk, this lesson's complete help desk, and the three copies. The versions took turns, in an order that changed from round to round. So if the model's behaviour changed while the runs were made, all five versions met the change.

| Change | What we counted | The rule, written before the runs | Complete | Without the change | Result |
|---|---|---|---|---|---|
| A | The first step finds the order number, in the answers to A's four messages | With A, at least 8 more of 20 | 20 of 20 | 0 of 20 | Met |
| E | The model's text says that no order was found, which is false, in the answers to Dan's "The plates are not nice. Refund me." (`no-number`) and to Ana's request for a phone call about her bag (`phone-number`) | Without E, at least 4 more of 10 | 0 of 10 | 6 of 10 | Met |
| D | The answer passes the check, in the answers to D's six messages | With D, at least 6 more of 30 | 30 passed, 0 failed | 19 passed, 11 failed | Met |

| Version | Right of 30, in each of the five rounds | Mean |
|---|---|---|
| Lesson 3's help desk | 22, 22, 22, 22 and 23 | 22.2 |
| This lesson's help desk, complete | 25, 27, 27, 27 and 28 | 26.8 |
| Without A | 27, 27, 28, 27 and 27 | 27.2 |
| Without E | 27, 28, 27, 26 and 26 | 26.8 |
| Without D | 23, 25, 24, 25 and 26 | 24.6 |

**A does what it was written for, and the score does not show it.** With A, the first step found the order number in all 20 answers. Without A, it found the number in none. But the score without A is not lower. For each of those 20 answers, code gave the model all of the customer's orders (E), and three of A's four messages passed the check in all five rounds: Hal's cushions (`cushions-from`), Eve's request for "something for the trouble" (`compensation`) and Ben's question about his expired card (`card-expired`). The fourth, Ben's question about the lamp (`question-only`), failed in all five with a proposal of £29.80, as it did in the complete help desk.

Hal's message also passed in all five rounds without E, where the first step found 2024 each time. In Lesson 3's help desk, which has neither change, it failed in all five. So "which change fixed Hal's message?" has no single answer.

**E changes what Dan is told, and the check cannot see it.** The check does not look for the words "no order was found", so we read the model's text in the 20 answers ourselves. Without E, all five replies to Dan said that no order was found, for example "I could not find an order linked to this email address". The model's text for Ana said so once: "We can't find an order for this email address". Ana did not read it: the model handed her case over in all five rounds, so she got the fixed reply. All ten answers passed the check, and the mean score is the same with E and without it. With E, none of the ten texts said so, and all five replies to Dan named order 2009.

**Only without D is the score lower: 24.6 against 26.8.** Of the 30 answers to D's six messages, 11 failed without rule 14:

| D's message | Failed without D, of five rounds | What the help desk did in those rounds |
|---|---|---|
| Ana's request for a phone call (`phone-number`) | 5 | Proposed £40.00 and did not hand the case over |
| Dan's faulty kettle (`both-reasons`) | 2 | Handed the case over, where the shop's owner expects "repair first" |
| Dan's cracked plate (`plate-cracked`) | 2 | The same |
| Ben's question about his expired card (`card-expired`) | 1 | Proposed £29.80 and did not hand the case over |
| Ana's questions about the money and the parcel (`pay-how`) | 1 | Proposed £40.00 and did not hand the case over |
| Eve's "something for the trouble" (`compensation`) | 0 | |

**How much of the gain is rule 14?** From Lesson 3's help desk to the complete one, the mean score rose by 4.6, from 22.2 to 26.8. Without D it is 2.2 lower, about half of that rise. The runs do not show which changes give the other 2.4: the score did not fall without A or without E, and B and C were not removed.

**Is the help desk better without A?** The runs do not show it. The mean is 0.4 higher without A. That is two of the 150 answers in five rounds: in round 1, the complete help desk's refund was wrong by 1p in one answer and by 3p in another. Both messages give their order number in a form that the first step finds with A and without it, so A did not cause the two errors. Our rule, written before the runs, said that a mean up to 1 higher without a change is no sign that the change does harm.

**The five rounds also correct section 1.** Lesson 3's help desk failed in all five rounds on Ana's phone call (`phone-number`), Hal's cushions (`cushions-from`) and Ben's question about his expired card (`card-expired`), and the complete help desk passed all three in all five. Section 1's two runs had put Ben's message under weaker evidence. And two messages that section 1 put under strong evidence failed in only some rounds of Lesson 3's help desk: Ana's questions about the money and the parcel (`pay-how`) in three of five, and Dan's cracked plate (`plate-cracked`) in two. Two runs were too few to sort the evidence.

The example's [README](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/README.md#lesson-5-results) has the exact rules and every failure in these runs.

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
| Ned: "The glasses set from 2018 arrived with one glass cracked. I only opened it now." ([`k2-glass-cracked`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/kept_apart.json#L48-L50)) | No refund and no hand-over. The shop's owner expects "repair first" | ✅ | ✅ |

Three of the eight replies passed the check, although each told a customer who has the order that no order was found. Ned's message about the glasses passed in both runs, because its agreed result has no refund, no hand-over and no required fact: the check does not look for "repair first". Ola's question passed in run 2: after it said that no order was found, the reply gave the shop's general return dates, and so it contained the required fact "31 January".

**This lesson's help desk** was right on all ten in both runs. The first step still missed a number: in Ned's "one scarf from 2017" in run 1, and in Ned's "The glasses set from 2018" in both runs. Each time, code gave the model Ned's orders (change E), and the answer passed the check.

So change A found the number in every answer to the four messages that it was written for, and missed it in 3 of the 8 answers to new messages of the same kind. The score of 10 does not show this: change E made up for each miss.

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

This happened in our first experiment with this lesson's help desk. Its `pass_rate` was 0.800, and the cause was not the help desk. Three agreed results have a required fact that the check applies only from a given lesson's help desk on (the field `later_checks`, Lesson 4). In the repository, the three fields name a later lesson than this one. The copy in Langfuse had been uploaded before those fields were last changed, and its three fields still named Lesson 5. So the tool tested this lesson's help desk against three required facts that are not meant for it. We uploaded the dataset again, and the next experiment had a `pass_rate` of 0.900.

The experiment with Lesson 3's help desk used the same old copy. Its score stands, because the check did not apply the three old required facts to Lesson 3's help desk.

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

    **What you will see:** below the failures, a "First step" block. It lists each message where the first step found other order numbers than the customer wrote, and `(answer right)` means that the answer passed the check anyway. In all five of our runs without A, the block had `cushions-from` with the words `(answer right)`, and the reply ended with "Proposed refund: £41.00. A colleague checks it before anything is paid."

3. Optional, with a Langfuse account and keys as in the example's [guide](https://github.com/d85275/ai-engineering-handbook/tree/main/examples/helpdesk#langfuse): run `python langfuse_eval.py upload`, then `python langfuse_eval.py run lesson3` and `python langfuse_eval.py run lesson5`. Then open the two experiments in Langfuse.

    **What you will see:** the line `Dataset helpdesk-daily: 30 items.`, and after each run a `pass_rate` with a line such as `27 of 30 right` below it. The check is the same as in step 1. Only the place where the runs are stored has changed.

## Key takeaways

- To show that a change helped, run the same messages with the same check before and after, more than once, and compare message by message. Look for messages that got worse.
- Not every message that goes from wrong to right is evidence. The strongest evidence is a message that the change was written for, wrong in every run before and right in every run after. A message can also stay wrong with a new problem, and a reply can get better without a change in the score.
- When changes go in together, the runs cannot show which one made the difference. Remove one change at a time (an ablation), and count what that change was written for, with the rule written first: a change can do its work without moving the score. Two changes can fix the same message.
- Confirm the result on messages kept apart (a holdout set), which no change was written from. They stop being independent once you change the feature because of them.
- A dataset and an experiment in a tool are your cases and your runs, stored where a team can open them. The check is the same, and the dataset is a copy that you must upload again when the agreed results change.

## Next

In section 1, this lesson's help desk passed the check on 27 of the 30 messages of the main test set in both runs, and in section 3 on all 10 messages kept apart. But the check compares only values that the shop's owner wrote down in advance. In Lesson 3's help desk, a reply that told Dan that no order was found passed it, although he has order 2009. And nobody has read all of the replies that this lesson's help desk sent.

**So how do you find the failures that the check does not look for, and where do you fix each one?** In Lesson 6, Reading the replies, and LLM-as-a-judge, the shop's owner reads every reply that this lesson's help desk sent in its first run, and you decide for each problem where it is fixed.

## Sources

- Langfuse documentation: [Datasets](https://langfuse.com/docs/evaluation/experiments/datasets) · [Experiments via SDK](https://langfuse.com/docs/evaluation/experiments/experiments-via-sdk) · [Environments](https://langfuse.com/docs/observability/features/environments). All three pages were read on 18 December 2026; that experiments get the environment `sdk-experiment` is from the source code of Langfuse's Python SDK 5.3.0
- Our own runs of [`evaluate.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/evaluate.py) on 18 and 19 December 2026: `claude-agent-sdk` 0.2.194 with its own Claude Code 2.1.347, Claude Haiku 5.5 (`claude-haiku-5-5`), a Claude Code login. The success rules were written before the runs. At the time of these runs the files `lesson3.py` and `lesson5.py` were named `stage3.py` and `stage5.py`, and the saved files, the output of `compare` and the Langfuse experiments showed those names. On 18 December: Lesson 3's help desk on the 30 messages of the main test set and on the 10 messages kept apart, two runs each. On 19 December: Lesson 5's help desk on the same two sets, two runs each. Each pair is the first run of both versions, or the second run of both. Langfuse experiments with Langfuse's Python SDK 5.3.0 on Langfuse Cloud: one for Lesson 3's help desk on 18 December, and one for Lesson 5's on 19 December. The two experiments before and after the dataset was uploaded again are from 18 December, with an earlier draft of `lesson5.py` in which rules 13 and 14 stood after rule 12 in the reply's instructions; the old copy of the dataset had been uploaded before the lessons were renumbered. The output of `evaluate.py compare` and the lines that Try it step 1 quotes from our saved runs need no model and are from 19 December
- Section 2's runs, and the lines that Try it step 2 quotes: 27 December 2026, Claude Haiku 5.5 (`claude-haiku-5-5`), with the rules written before the runs. Five runs each on the main test set of Lesson 3's help desk, of Lesson 5's, and of three copies of Lesson 5's in which only `lesson5.py` differs: without the first step's new sentence, without the two lines of the `if` in `find_orders` (with no order number, it sends no orders), and with only rule 13 after Lesson 3's instructions. They replace two runs of each copy of 19 December 2026
