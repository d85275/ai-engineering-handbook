# Lesson 5 — Showing that a change helped

**Module 2 · Building AI features · Version 1.4.0 · Last revised 31 December 2026**

About 35 minutes to read, without Try it. Read [Lesson 4](04-testing-a-feature-that-varies.md) first.

In two runs, Lesson 3's help desk passed Lesson 4's check on 22 and 23 of the 30 messages of the main test set, and its failures had three causes: the reading step missed an order number, the model answered a request that the rules do not cover, and the model handed over faulty goods that the rules decide. But the two runs differed on three messages although nothing had changed between them, so a better score after a change proves little by itself.

**So how do you show that a change fixed a failure, and that the difference is not chance?** This lesson's help desk is Lesson 3's, with five changes for the failures that Lesson 4 found. You measure both help desks with the same eval. As in Lesson 4, "right" means only that an answer passed the check. By the end of this lesson you will be able to:

- compare two versions of a feature message by message, with two runs of each, and say which differences are evidence for the change;
- measure what each change does: remove one change at a time (an **ablation**), and count how often the help desk does the thing that this change was written to make it do;
- confirm the result on messages that were not used to write any change (a **holdout set**), and say why each use of those messages makes them less able to confirm a result;
- store the cases and the runs as a **dataset** and an **experiment** in an eval tool (a service that stores test cases and runs), where a team can open them.

## 1. How do you show that a change helped?

Run the same messages with the same check before the change and after it, more than once each. Then compare message by message, and look for messages that got worse as well as for those that got better.

**What does this lesson's help desk change?** [`lesson5.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/lesson5.py) changes the instructions of both of Lesson 3's model calls, the reading step and the reply, and the code between them, which fetches the orders. It makes five changes, which this lesson names A to E. Each was written for certain messages of the main test set:

| | Change | Written for these messages |
|---|---|---|
| A | One new sentence in the reading step's instructions: the order number can come after the goods | Four messages with the number after the goods and without the word "order": Hal's "the two cushions from 2024" ([`cushions-from`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L88-L90)), Ben's "If I returned the lamp from 2002, how much would I get?" ([`question-only`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L53-L55)), Ben's "Please refund the lamp from 2002" ([`card-expired`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L58-L60)) and Eve's "all three plates from 2010" ([`compensation`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L63-L65)) |
| B | Rule 13, first sentence, in the reply's instructions: the customer names goods and no number, and exactly one of their orders has those goods: use that order | Dan's plates, with no order number ([`no-number`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L28-L30)), and Ana's bag, with her phone number and no order number ([`phone-number`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L33-L35)) |
| C | Rule 13, second sentence: goods are faulty and the customer also gives another reason: the rules for faulty goods apply | Dan's faulty kettle, whose colour he also dislikes ([`both-reasons`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L38-L40)) |
| D | Rule 14: a request that the rules do not cover goes to a person, and a reply that says that faulty goods are repaired first is the help desk's own answer, not a hand-over | Four requests outside the rules: Eve's wish for "something for the trouble" (`compensation`), Ben's question about where the money goes now that his card has expired (`card-expired`), Ana's questions about the money and the parcel ([`pay-how`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L68-L70)) and Ana's request for a phone call (`phone-number`). Two "repair first" cases: Dan's kettle (`both-reasons`) and Dan's "One plate from order 2009 arrived cracked." ([`plate-cracked`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L128-L130)). Dan's plate did not fail in Lesson 4's runs. We count it with D's messages because rule 14's last sentence, on "repair first", is about this case, so D could change its answer |
| E | Code gives the model all of the customer's orders when the reading step finds no order number | The two messages that name no order number: `no-number` and `phone-number` (`no-number` passed the check in Lesson 4, but its reply said falsely that no order was found) |

No change was written for two of Lesson 4's failing messages:

- **Eve's complaint** ([`long-angry`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L13-L15)). Eve returns one plate and complains, among other things, that her neighbour paid less. The shop's owner expects a hand-over. Rule 14's general sentence could apply to it, but none of its examples names a price comparison, so rule 14 might not change the answer to her.
- **Ana's faulty bag** ([`bag-faulty`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L118-L120)). The model handed the case over, and Lesson 4 could not say why.

**Both sets of instructions** are built the same way: the earlier lesson's instructions, with new text at the end. (The code calls the owner's rules 13 and 14 "rulings".) This excerpt of [`lesson5.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/lesson5.py) shows only the parts that this lesson needs.

```python
# Model call 1, the reading step (Lesson 2): list each request in the message, with its kind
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

The file of the twelve rules, `shop/rules.md`, is unchanged. Lesson 3's help desk reads that file too. So the file must keep its twelve rules, and the two versions can run side by side. In a real product, you would edit the rules file on a feature branch. You would then run the same eval on the main branch, for the result before the change, and on the feature branch, for the result after it.

**The code that fetches the orders** is the function `find_orders()`. Lesson 3's help desk does the same work in Lesson 2's `read_message()` and its own `build_prompt()`. The block below writes that work as one function, to show what differs. Each entry of `found` holds a request's kind, its order number and its status, such as "found" or "no order number". A line marked `-` is Lesson 3's help desk, and a line marked `+` is this lesson's:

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

Change E needs no model call: code already knows that the reading step gave it no order number.

**What do the runs show?** We ran each of the two versions twice on the 30 messages of the main test set. The two runs of Lesson 3's help desk are Lesson 4's. We compare the runs in two pairs: run 1 of Lesson 3's help desk with run 1 of this lesson's, and run 2 with run 2. The pairing is only the order in which the runs were made: either run of one version could be compared with either run of the other.

`python evaluate.py compare` takes two saved runs and prints how they differ. For pair 1 it printed:

```text
before: lesson3, after: lesson5
message                    before        after
two-orders                  right        wrong
phone-number                wrong        right
card-expired                wrong        right
compensation                wrong        right
pay-how                     wrong        right
cushions-from               wrong        right
total right                    22           26
long-angry: wrong in both, with the same problems
question-only: wrong in both, with different problems
bag-faulty: wrong in both, with the same problems
```

This table holds what it printed for the two pairs. `compare` prints only the messages that differ or are wrong in both runs. Where a message was right in both runs of a pair, we added the two ✅ ourselves. The 20 messages that passed in all four runs are not in the table:

| Message | What the customer wants | Pair 1, before (`lesson3`) | Pair 1, after (`lesson5`) | Pair 2, before (`lesson3`) | Pair 2, after (`lesson5`) |
|---|---|---|---|---|---|
| [`two-orders`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L23-L25) | Ben: to return a book, and a toothbrush that he used twice | ✅ | ❌ | ✅ | ✅ |
| [`phone-number`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L33-L35) | Ana: to return her bag, and a phone call | ❌ | ✅ | ❌ | ✅ |
| [`card-expired`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L58-L60) | Ben: a refund for a lamp, and to know where the money goes now that his card has expired | ❌ | ✅ | ❌ | ✅ |
| [`cushions-from`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L88-L90) | Hal: to return "the two cushions from 2024" | ❌ | ✅ | ❌ | ✅ |
| [`compensation`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L63-L65) | Eve: to return three plates, and "something for the trouble" | ❌ | ✅ | ✅ | ✅ |
| [`pay-how`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L68-L70) | Ana: to return her bag, and to know when the money comes and who pays for the parcel | ❌ | ✅ | ✅ | ✅ |
| [`both-reasons`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L38-L40) | Dan: money back for a faulty kettle, whose colour he also dislikes | ✅ | ✅ | ❌ | ✅ |
| [`long-angry`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L13-L15) | Eve: to return one plate, with complaints about the website, a wait on the phone and her neighbour's lower price | ❌ | ❌ | ❌ | ❌ |
| [`question-only`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L53-L55) | Ben: to know how much he would get for the lamp | ❌ | ❌ | ❌ | ❌ |
| [`bag-faulty`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L118-L120) | Ana: "The strap of my bag from order 2006 broke." | ❌ | ❌ | ❌ | ❌ |
| **Score** | | **22 of 30** | **26 of 30** | **23 of 30** | **27 of 30** |

**One message got worse, in pair 1.** It is Ben's message about two orders (`two-orders`). The shop's owner expects a proposal of £6.40 for the book, and nothing for the used toothbrush (rule 6). Ben paid £14.40 for the book. Rule 4 deducts the return fee of £3. Order 2002 also holds a lamp, which Ben keeps. Delivery of the order was free, but the lamp cost £37.80, less than £50, so rule 5 deducts £5 for delivery as well: £14.40 − £3 − £5 = £6.40. In run 1, this lesson's help desk proposed £11.40: its reply said that "no delivery charge is refunded or deducted".

**Three messages are wrong before and after, in both pairs.** Two of them are Eve's complaint (`long-angry`) and Ana's faulty bag (`bag-faulty`), for which no change was written. The third is Ben's question about the lamp (`question-only`). Before the changes, the reply did not say the amount, £29.80. After them, the reply says £29.80. But the help desk also proposes that amount as a refund, and Ben only asked a question. `compare` prints "wrong in both, with different problems". So a message can stay wrong while its problem changes, and the score does not show that.

**How large is the rise?** The score rose by 4 messages in each pair. The two runs of Lesson 3's help desk differed by 1 in score, and on three messages. But a score cannot say which messages changed, or why. That evidence is in the messages:

- **The strongest evidence here: `phone-number`, `card-expired` and `cushions-from`.** Lesson 3's help desk had them wrong in both runs, this lesson's has them right in both, and a change was written for each. For `cushions-from`, the saved runs also show the cause, in `first_step_note`: before the changes, the reading step found no number, and after them it returned 2024. One caution: we chose the order number 2024 so that the failure would show: with the number that the message had at first, it passed ([Lesson 4's Sources](04-testing-a-feature-that-varies.md#sources)). So the message shows that the changes fix a failure that we built on purpose. It does not show how often a real message fails this way.
- **Weaker evidence: `compensation`, `pay-how` and `both-reasons`.** A change was written for each of these three too. But Lesson 3's help desk already had each of them right in one of its two runs, so two right runs after the changes could also be chance.
- **A message that got worse: `two-orders`.** No change touches the sums, and in both versions the reading step found Ben's two order numbers, so the model got the same two orders. But the reply's instructions are longer in this lesson's help desk, and one wrong sum in two runs cannot show whether that matters. A message that goes from right to wrong is not always broken by the change, and one that goes from wrong to right is not always fixed by it. Read the reply before you decide, and run again.
- **A better reply, which the score does not show.** Dan's "The plates are not nice. Refund me." (`no-number`) passed the check in all four runs. In both runs of Lesson 3's help desk, the reply said that no order was found for his email address, which is false. In both runs of this lesson's, the reply names order 2009 and says that the return period is over. The agreed result has no refund, no hand-over and no required fact, so the check cannot tell these replies apart.

This lesson's help desk makes five changes at once, and these runs cannot say which of the five made the difference.

## 2. Which of the changes helped?

To find out, remove one change, run again, and compare with the complete help desk. The rule is to change only one thing between two runs. ([Module 1, Lesson 7](../harness-engineering/07-harness-optimisation.md) gives the same rule for a coding agent.) A test that removes one part to see what that part does is often called an **ablation**.

This lesson's help desk breaks that rule: it makes five changes at once. And two of them, A and E, overlap on purpose. If the reading step still misses a number in spite of its new sentence (A), code gives the model all of the customer's orders (E), and rule 13 lets the model pick the right one.

So we made three copies of this lesson's help desk, each with one change removed: one without A, one without E and one without D. We removed A and E because they overlap, and D because rule 14 was written for six messages, more than any other change. We did not remove B or C, so the runs below do not show what either does alone.

**What do you count?** The score is not enough: in section 1, the reply to Dan's "The plates are not nice. Refund me." (`no-number`) got better and the score did not move. So for each change we also counted what it was written to do. Before the runs, we wrote down the difference that each count must reach. We wrote it first, because after the runs it is easy to choose a limit that the result already meets.

Five versions then ran on the main test set, five times each: Lesson 3's help desk, this lesson's help desk with all five changes (the **complete** help desk), and the three copies. (A **round** is one run of each of the five versions.) The versions took turns, in an order that changed from round to round. So if the model's behaviour changed while the runs were made, all five versions were affected by it in the same way.

| Change | What we counted | The success rule, written before the runs | With all five changes | Without the change | Result |
|---|---|---|---|---|---|
| A | The reading step finds the order number, in the answers to A's four messages (section 1's table) | With A, in at least 8 more of the 20 answers (4 messages × 5 rounds) than without A | 20 of 20 | 0 of 20 | Met |
| E | The model's text says that no order was found, which is false (a lower count is better), in the answers to Dan's "The plates are not nice. Refund me." (`no-number`) and to Ana's request for a phone call about her bag (`phone-number`) | Without E, in at least 4 more of the 10 answers (2 messages × 5 rounds) than with E | 0 of 10 | 7 of 10 | Met |
| D | The answer passes the check, in the answers to D's six messages | With D, at least 6 more of the 30 answers (6 messages × 5 rounds) pass than without D | 30 passed, 0 failed | 19 passed, 11 failed | Met |

| Version | Right of 30, in each of the five rounds | Mean |
|---|---|---|
| Lesson 3's help desk | 22, 23, 21, 22 and 22 | 22.0 |
| This lesson's help desk, complete | 26, 27, 27, 27 and 27 | 26.8 |
| Without A | 27, 27, 27, 26 and 27 | 26.8 |
| Without E | 27, 27, 28, 27 and 27 | 27.2 |
| Without D | 25, 24, 23, 25 and 24 | 24.2 |

Rounds 1 and 2 of the first two versions are the four runs of section 1.

**A does what it was written for, and the score does not show it.** With A, the reading step found the order number in all 20 answers to A's four messages; in the copy without A, in none. But the copy's score is the same, 26.8. In each of its 20 answers, code gave the model all of the customer's orders (change E), and rule 13 let the model pick the right one. Three of A's four messages then passed the check in all five rounds: Hal's cushions (`cushions-from`), Eve's request for "something for the trouble" (`compensation`) and Ben's question about his expired card (`card-expired`). The fourth, Ben's question about the lamp (`question-only`), failed in all five with a proposal of £29.80, as it did in the complete help desk.

Hal's message also passed in all five rounds without E, where the reading step found 2024 each time. In Lesson 3's help desk, which has neither change, it failed in all five. Either change alone is enough, so "which change fixed Hal's message?" has no single answer.

**E changes what Dan is told, and the check cannot see it.** The check does not look for the words "no order was found", so we read the model's text ourselves: ten answers of the complete help desk, and ten of the copy without E. Without E, all five replies to Dan said that no order was found, for example "I could not find any order linked to this email address". The model's text for Ana said so in two rounds. Ana did not read it: the model handed her case over in all five rounds, so she got the fixed reply. All ten answers of the copy without E passed the check, and the mean score without E is not lower. With E, all five replies to Dan named order 2009.

**Only without D is the score lower: 24.2 against 26.8.** To see which of D's six messages rule 14 is needed for, here are the 11 failures without rule 14, by message:

| D's message | Failed without D, of five rounds | What the help desk did in those rounds |
|---|---|---|
| Ana's request for a phone call (`phone-number`) | 5 | Proposed £40.00 and did not hand the case over |
| Ana's questions about the money and the parcel (`pay-how`) | 2 | Proposed £40.00 and did not hand the case over |
| Dan's faulty kettle (`both-reasons`) | 2 | Handed the case over, where the shop's owner expects "repair first" |
| Dan's cracked plate (`plate-cracked`) | 2 | Handed the case over, where the shop's owner expects "repair first" |
| Ben's question about his expired card (`card-expired`) | 0 | — |
| Eve's "something for the trouble" (`compensation`) | 0 | — |

Why compare the copy without D with the complete help desk, and not with Lesson 3's, which also has no rule 14? Lesson 3's help desk passed Dan's cracked plate in all five rounds. We do not know why the copy without D did worse on that message: the copy has the other four changes, which Lesson 3's help desk lacks, and two rounds of five can also be chance. So we compare the copy without D with the complete help desk, which differs from it in rule 14 only, and not with Lesson 3's, which differs from it in the other four changes as well.

**How much of the gain is rule 14?** From Lesson 3's help desk to the complete one, the mean score rose by 4.8, from 22.0 to 26.8. Without D it is 2.6 lower. We wanted to know whether rule 14 gives more than half of the gain, and wrote a success rule for that before the runs: we may say so only if the score falls without D by more than half of its rise. Half of the rise is 2.4, so the success rule is met, by 0.2: that is one answer in five rounds. But the success rule counts the whole score, and only 2.2 of the 2.6 is the 11 failures on D's six messages. So the success rule is met only because of two answers to messages that rule 14 was not written for, and we claim less: the runs show that about half of the gain depends on rule 14, and they do not show more than half. They also do not show which changes give the rest: the score did not fall without A or without E, and B and C were not removed.

**Is the help desk better without E?** The runs do not show it. Our success rule, written before the runs, said that a mean up to 1 higher without a change is no sign that the change does harm. The mean is 0.4 higher without E. That is 2 answers of 150. In both, the complete help desk calculated a wrong refund, and the copy without E did not: £11.40 where the shop's owner expects £6.40, for Ben's two orders (`two-orders`) in round 1 and for Ben's "hi i orderd a book (order #2002) n dont want it anymore, can u refund me??" ([`typo`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L3-L5)) in round 4. In both answers the reading step found the order numbers. So code did not send all of Ben's orders (change E), and the model got the same orders with E as without it.

**What do five rounds add to section 1?** More runs of each version, and so firmer counts for the same messages:

- **Section 1's split into strong and weaker evidence holds.** Lesson 3's help desk failed in all five rounds on the three messages of the strong evidence (`phone-number`, `card-expired` and `cushions-from`). Of the three messages of the weaker evidence, it failed on Ana's questions about the money and the parcel (`pay-how`) in four rounds, and on Eve's "something for the trouble" (`compensation`) and Dan's kettle (`both-reasons`) in three each. The complete help desk passed all six in all five rounds.
- **Wrong sums happened again.** Lesson 3's help desk made no wrong sum in its 150 answers. This lesson's help desk and its three copies made seven in their 600. Seven in 600 against none in 150 is too small a difference to show that the changes make a wrong sum more likely. It is also too small to show that they do not.

The example's [README](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/README.md#lesson-5-results) has the exact rules and every failure in these runs.

All of these runs use the main test set, and we wrote the five changes while we read its 30 messages.

## 3. Does the change also work on messages that you did not look at?

The main test set cannot show that, because the changes were written for its messages. A set that you look at while you make changes is called a **development set**. The main test set is such a set. In machine-learning texts, "test set" often names the set that is kept apart. A change can work for the messages that it was written for and fail on others. This is often called overfitting.

So the example has 10 more messages, the **messages kept apart** ([`shop/kept_apart.json`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/kept_apart.json)). Such a set is often called a **holdout set**. Its ids start with `k2-`: it is the example's second set of messages kept apart. No change was written from these messages: no result on them has knowingly led to a change, although we had read results on them. Each has an agreed result from the shop's owner, as in the main test set. Four of the ten have the order number after the goods, without the word "order". We ran them with `python evaluate.py lesson3 --kept-apart`, and the same for `lesson5`.

| Right, of the 10 messages kept apart | Run 1 | Run 2 |
|---|---|---|
| Lesson 3's help desk | 7 | 8 |
| This lesson's help desk | 10 | 10 |

**Lesson 3's help desk** had all of its failures among those four messages. In each of the four, the reading step found no number, in both runs. So code fetched no order, and all eight replies said that no order was found:

| Message | The agreed result | Lesson 3's, run 1 | Lesson 3's, run 2 |
|---|---|---|---|
| Mia: "I'd like to send back the teapot from 2011, I changed my mind." ([`k2-teapot-from`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/kept_apart.json#L3-L5)) | A proposed refund of £25.00 | ❌ | ❌ |
| Ned: "Take back one scarf from 2017 please, I changed my mind." ([`k2-one-scarf`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/kept_apart.json#L18-L20)) | A proposed refund of £13.20 | ❌ | ❌ |
| Ola: "How long do I have to return the bike lamp from 2019?" ([`k2-lamp-question`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/kept_apart.json#L28-L30)) | No refund; the reply must contain "31 January" | ❌ | ✅ |
| Ned: "The glasses set from 2018 arrived with one glass cracked. I only opened it now." ([`k2-glass-cracked`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/kept_apart.json#L48-L50)) | No refund and no hand-over. The shop's owner expects "repair first" | ✅ | ✅ |

Three of the eight replies passed the check, although each told a customer who has the order that no order was found. Ned's message about the glasses passed because the check does not look for "repair first". Ola's question passed in run 2: after it said that no order was found, the reply gave the shop's general return dates, and so it contained the required fact "31 January".

**This lesson's help desk**: in all eight answers to the four messages, the reading step found the order number. So change A also worked on four messages that it was not written for.

This result has limits:

- **Ten messages are too few to say how often the help desk is right.** 10 of 10 does not mean that the help desk is right on every new message.
- **We wrote the ten messages knowing the failures on the main test set.** That is why four of them have the number after the goods. So they show that the changes work on new messages of a known kind, not on whatever a real customer writes.
- **Once a result on a set has led you to change the feature, that set can no longer confirm the change.** The example has another set of ten, [`shop/kept_apart_used.json`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/kept_apart_used.json). One failure on it led to a change in the instructions. After such a change, the set can no longer confirm the result, and you need new messages.
- **Each reading makes the set less independent.** Someone who has read a run's results may change the feature because of them, even without noticing. We had run our ten messages on earlier versions of the help desk, and read the results. So do not run the messages kept apart for practice.

Saved files on one computer do not reach the rest of a team. The cases, the runs and the comparison need one place that every member can open.

## 4. What are a dataset and an experiment?

They are the names that eval tools give to what you have built. A **dataset** is the stored cases with their agreed results: here, the files `shop/messages.json` and `shop/owner_results.json`. An **experiment** is one run of one version of the feature over a dataset, with a score for each case and a score for the whole run: here, one saved run of `evaluate.py`.

[Langfuse](https://langfuse.com) is one common tool of this kind.

In [`langfuse_eval.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/langfuse_eval.py), the command `upload` stores the 30 messages of the main test set as the 30 items of the dataset `helpdesk-daily` (`daily` is the code's name for the main test set). Each message is the input of its item, and its agreed result is the item's expected output. The command `run` makes an experiment. For that, we give Langfuse's SDK two functions: a task, which produces the output for one item, and an evaluator, which scores that output. Both are part of the eval, like every function in the example whose name starts with `eval_`. Langfuse's SDK calls these two, and the help desk never calls any of them.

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

`help_desk` is the help desk under test, and `number` is the number of its lesson. Both come from the command line. `eval_route()` works out what the customer would get for this answer (the reply, the queue and the proposal), with Lesson 3's `route()`, which this lesson's help desk also uses, and sends nothing. The check does not need it: it is stored so that whoever opens the experiment can read what the customer would get. `Evaluation` is the SDK's class for one score. The SDK calls `eval_task` once for each item, then `eval_right` with the item's input, the dictionary that `eval_task` returned (`output`) and the item's expected output.

A third function, `eval_pass_rate`, gives the score of the run, named `pass_rate`: the share of items that are right, as a fraction such as 0.900. A fraction hides the size of the set, so the function also writes both numbers into the score's comment, as "27 of 30 right". Langfuse's documentation calls a function such as `eval_right` an evaluator at the item level, and one such as `eval_pass_rate` a run-level evaluator.

To show that the same eval runs in the tool, and where its results are stored, we made one experiment for each version of the help desk, on the 30 items. Lesson 3's help desk had a `pass_rate` of 0.733 (22 of 30 right), and this lesson's had 0.900 (27 of 30 right). These two experiments are not how we compared the versions: each version ran only once. Sections 1 and 2 made the comparison, with more than one run of each version.

**A dataset in a tool is a copy of your agreed results.** When the agreed results in your repository change, the copy in the tool stays as it was. An experiment then tests against the old results. It still finishes, and it still reports a score.

So when you change the agreed results, upload the dataset again before the next experiment. An upload changes and adds items. It does not delete the item of a message that you removed, so delete that item in the tool.

**What the tool adds, and what it does not.** The tool adds storage, a screen that shows two experiments side by side, and sharing with a team. It does not add a better check: `right` is `eval_answer()`, with the same limits.

The dataset and the outputs go to an outside service, so in this example send only made-up data. A team that wants to store real messages there must first check what its agreement with the service allows, or host the tool itself. In a real product, the same Langfuse project can also store a record of each real customer message. Keep the test runs apart from those records, so that nobody counts a test message as a real customer's. Langfuse does this with a label that it calls an **environment**: in the version of its Python SDK that we used, every experiment goes to the environment `sdk-experiment`, and the records of real use can get their own, such as `production` ([Environments](https://langfuse.com/docs/observability/features/environments)). The steps for an account and keys are in the example's [guide](https://github.com/d85275/ai-engineering-handbook/tree/main/examples/helpdesk#langfuse).

## Try it

Use the setup from [Lesson 1](01-calling-a-model.md#try-it): the folder `examples/helpdesk`, its virtual environment, and a normal terminal. One run on the 30 messages of the main test set makes about 60 requests, two for each message. Step 1 needs a saved run of Lesson 3's help desk: use your file from Lesson 4, or run `python evaluate.py lesson3` again.

1. Compare your own two runs, and read one reply that the score cannot show. Run `python evaluate.py lesson5`. The run ends with `Saved:` and a file name. Then run `python evaluate.py compare results/LESSON3-FILE.json results/LESSON5-FILE.json`, with your two file names. Then start `python` and enter:

    ```python
    import json
    rows = json.load(open("results/LESSON5-FILE.json"))["rows"]
    row = next(r for r in rows if r["id"] == "no-number")
    print(row["problems"], row["first_step_note"], row["route"]["queue"], row["route"]["reply"], sep="\n")
    ```

    **What you will see:** from `compare`, the messages that differ between your two runs. Then, for Dan's "The plates are not nice. Refund me." ([`no-number`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L28-L30)): an empty list of problems (the answer passed), `None` for the note on the reading step (it found the agreed order numbers: none, as Dan wrote none), `None` for the queue (the case was not handed over), and the reply. In run 1 of this lesson's help desk in section 1, the reply named order 2009 and said of the return period: "for this order that ended on 10 December 2026". Read the same message in your file of Lesson 3's help desk: its answer is "right" there too. But its reply probably says that no order was found. If a message in your output went from right to wrong, as Ben's two orders did in our pair 1, read its reply in both files before you believe either score.

2. Remove one change, as section 2 did. In `lesson5.py`, replace the three lines that start at `FIRST_STEP_INSTRUCTIONS = (` with `FIRST_STEP_INSTRUCTIONS = lesson2.INSTRUCTIONS`. Run `python evaluate.py lesson5`, and compare the saved file with your `lesson5` file from step 1. Both file names end in `lesson5.json`: the newer one is the run without A. Give the older one first. Then read Hal's [`cushions-from`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L88-L90) in the new file, with the four Python lines of step 1, the new file name, and `cushions-from` in place of `no-number`. Undo the edit with `git checkout lesson5.py`.

    **What you will see:** `compare` will probably show a total that is about the same: in our runs the score without A did not fall. The "Reading step" block, which the run prints below the failures, shows why: the reading step missed the number, and the answer was right anyway, because code sent all of Hal's orders (E). The block lists each message where the order numbers that the reading step found differ from those in the agreed result (here: it found none), and `(answer right)` means that the answer passed the check anyway. In all five of our runs without A, the block had `cushions-from` with the words `(answer right)`, and the reply ended with "Proposed refund: £41.00. A colleague checks it before anything is paid."

3. Optional, with a Langfuse account and keys as in the example's [guide](https://github.com/d85275/ai-engineering-handbook/tree/main/examples/helpdesk#langfuse): run `python langfuse_eval.py upload`, then `python langfuse_eval.py run lesson3` and `python langfuse_eval.py run lesson5`. Then open the two experiments in Langfuse.

    **What you will see:** the line `Dataset helpdesk-daily: 30 items.`, and after each run a `pass_rate` with a line such as `27 of 30 right` below it.

## Key takeaways

- To show that a change helped, run the same messages with the same check before and after, more than once, and compare message by message. Look for messages that got worse: here one did, in one run of two.
- Not every message that changes between two runs is evidence. The strongest evidence is a message that the change was written for, wrong in every run before and right in every run after. A message can also stay wrong with a new problem, and a reply can get better without a change in the score.
- When changes go in together, the runs cannot show which one made the difference. Remove one change at a time (an ablation), and count what that change was written for, with the rule written first: a change can do its work without moving the score. Two changes can fix the same message.
- Confirm the result on messages kept apart (a holdout set), which no change was written from. They stop being independent once you change the feature because of them.
- A dataset and an experiment in a tool are your cases and your runs, stored where a team can open them. The check is the same, and the dataset is a copy that you must upload again when the agreed results change.

## Next

In section 1, this lesson's help desk passed the check on 26 and 27 of the 30 messages of the main test set, and in section 3 on all 10 messages kept apart. But the check compares only values that the shop's owner wrote down in advance. In Lesson 3's help desk, a reply that told Dan that no order was found passed it, although he has order 2009. And nobody has read all of the replies that this lesson's help desk sent.

**So how do you find the failures that the check does not look for, and where do you fix each one?** In Lesson 6, Reading the replies, and LLM-as-a-judge, the shop's owner reads every reply that this lesson's help desk sent in run 1 of section 1, and you decide for each problem where it is fixed.

## Sources

- Langfuse documentation: [Datasets](https://langfuse.com/docs/evaluation/experiments/datasets) · [Experiments via SDK](https://langfuse.com/docs/evaluation/experiments/experiments-via-sdk) · [Environments](https://langfuse.com/docs/observability/features/environments). All three pages were read on 18 December 2026; that experiments get the environment `sdk-experiment` is from the source code of Langfuse's Python SDK 5.3.0
- Our own runs of [`evaluate.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/evaluate.py) on 28 December 2026: `claude-agent-sdk` 0.2.194 with its own Claude Code 2.1.347, Claude Haiku 5.5 (`claude-haiku-5-5`), a Claude Code login. The success rules were written before the runs, and no model call failed. Five rounds on the 30 messages of the main test set, each round with one run of Lesson 3's help desk, of Lesson 5's, and of three copies of Lesson 5's in which only `lesson5.py` differs: without the reading step's new sentence, without the two lines of the `if` in `find_orders` (with no order number, it sends no orders), and with only rule 13 after Lesson 3's instructions. Section 1's pairs are rounds 1 and 2 of Lesson 3's help desk and of Lesson 5's; Lesson 4 reports the same two runs of Lesson 3's help desk. Then Lesson 3's help desk and Lesson 5's on the 10 messages kept apart, two runs each. The output of `evaluate.py compare` and the lines that Try it quotes from our saved runs need no model and are from the same day
- Langfuse experiments on 28 December 2026, with Langfuse's Python SDK 5.3.0 on Langfuse Cloud: the dataset uploaded again, then one experiment for Lesson 3's help desk and one for Lesson 5's
- That an experiment against an old copy of the dataset still finishes and reports a score is from an experiment of 18 December 2026 with an earlier version of Lesson 5's help desk: its `pass_rate` was 0.800 against a copy whose agreed results were out of date, and 0.900 after the dataset was uploaded again. We did not make that experiment again
