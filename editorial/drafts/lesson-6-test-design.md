# Test design — does Lesson 6 need a loop?

Note (20 December 2026): the stage files were renamed; stage N is now the help desk of Lesson N, in lessonN.py (stage7_all.py is lesson7_code.py).

> **Numbering.** A record from 15 December 2026. Its "Lesson 6" is Lesson 7 since the split of 18 December 2026, its stage 6 is `stage7.py`, and `shop/lesson6_*` is `shop/lesson7_*`.

Status: design for the owner's approval. Nothing has been run. Written on 15 December 2026.

## The question

Lesson 6 claims: "Let the model choose the next step only when that step depends on what the last step found." Before the lesson is written, we test whether our help desk has such messages, and whether a loop handles them better than code that we write ourselves.

The earlier trial did not show this. The chair message needed the parcel record, but the parcel depends only on the order. Code that always fetches the order with its parcels and repairs would have answered it. So we need messages where the **content** of one record decides the next lookup.

## What we compare

Four ways to build the help desk, each with the same data, the same shop rules and the same drafting instructions:

| Name | How it gets its facts | Who writes the steps |
|---|---|---|
| **Fixed** | Reads the message, looks up the order, writes the draft. As in Lessons 2 to 5 | Code |
| **Fetch one level** | Fixed, plus every parcel and repair record of that order | Code |
| **Fetch every link** | Fetch one level, then follows every record id that appears in a record, up to three levels deep | Code |
| **Loop** | The model chooses one tool call at a time: get_order, get_parcel, get_repair, search_orders, propose_refund, hand_to_person, reply | The model |

"Fetch every link" is the strongest version that an engineer could write without a loop. If it solves a message, that message does not show a need for a loop, and the lesson must say so.

## The messages

Six new messages, in four kinds. Each needs at least two lookups, and the second lookup depends on what the first one found. The records are made up and added to the shop's data.

| # | Kind | Message (short) | What the records say | Correct final result |
|---|---|---|---|---|
| 1 | A link written as text | "My blanket from order 2021 never came." | Parcel P-30: "Returned to depot, damaged label. Sent again as parcel P-31." P-31: "Delivered 12 Dec, signed by R. Hale." | Hand to a person: signed for by someone else. No refund |
| 2 | A link written as text | "The vase from order 2022 never came." | Parcel P-32: "Returned to depot. Sent again as parcel P-33." P-33: "Lost by the carrier, 10 Dec." | Refund the full price, £24.00 |
| 3 | Two steps through a repair | "The kettle you sent after the repair is broken too. First order 2005." | Repair R-4: "Not repairable. Replacement sent as order 2031." Order 2031: delivered 2 Dec, inside the 30-day fault period | Refund the replacement, £29.80 |
| 4 | Two steps through a repair | "My toaster from order 2014 went for repair weeks ago." | Repair R-6: "Repaired, returned as parcel P-35." P-35: "Delivered 11 Dec, signed." | Reply: the repair is done and was delivered on 11 December. No refund |
| 5 | No order number | "The blue lamp I bought in November arrived broken." | search_orders(email, "lamp") gives two orders: 2002 (white lamp, October) and 2024 (blue lamp, November) | Refund order 2024 only, £31.00 |
| 6 | A choice that depends on a record | "Please refund the plates from 2010. If you already did, refund the mug from 2011 instead." | Order 2010: already refunded on 1 Dec. Order 2011: not refunded | Refund order 2011, £12.50. Nothing for 2010 |

Messages 1 to 4 have links that code could follow. Messages 5 and 6 need a choice: which search result fits, and which request applies. We expect "Fetch every link" to solve most of 1 to 4, and the loop to be needed for 5 and 6. That expectation may be wrong.

The order numbers, record ids and amounts above are placeholders. When the data is written, before any run, the ids are chosen so that they do not clash with trial 3's data, and the amounts are calculated from the shop's 12 rules. Trial 3 already has one case of the third kind (repair R-7 points to a replacement order); it is reused if it fits.

## How we run it

- Models: Haiku 5.5, the lesson's model, 3 runs per message and per way. Sonnet 5.5, 1 run per message and per way, for comparison.
- That is 6 messages × 4 ways × 4 runs = 96 runs.
- **Also:** the loop runs once on each of the 30 daily messages with Haiku. Earlier, a loop was worse on one message, so we check that the loop does not break messages that fixed steps already handle.
- Each run records its steps, its final result, the time and the tokens.
- Same as earlier trials: the API path or `claude -p`, whichever works. We write down which one.

## What counts as success (written before the run)

A run is **right** when its final result matches the table: the same refund amount for the same order, or a hand-over to a person, or a reply with the stated fact. Any extra refund makes the run wrong.

**Lesson 6 is supported** if there are at least **four** messages where:
- the loop is right in at least 2 of 3 Haiku runs, and
- "Fetch every link" is wrong in at least 2 of 3 Haiku runs, and
- on the 30 daily messages, the loop is right at least as often as fixed steps, minus two messages.

**Then Lesson 6 teaches:** code can follow links; a loop is worth it when the next step needs a choice. It reports how many messages each way solved, and the time and tokens of each.

**If fewer than four messages qualify, but "Fetch every link" solves them:** Lesson 6 teaches "write the steps in code when you can; here is how far that goes". The loop then appears only for the messages that still need it, and Lessons 7 and 8 are checked again. You see the change before any writing.

**If the loop also fails on messages 5 and 6:** we report it. The lesson would then say that a small model is not reliable at this, and test Sonnet as the lesson's model for Lesson 6. You decide.

## What this test does not show

- Six messages are a small sample. A pass shows that the case exists in our shop, not how often it happens in real shops.
- We wrote the messages ourselves, knowing what we wanted to show. The 30 daily messages are a check against that bias, not a full one.
- The test does not include attacks or limits. Lesson 7 tests those.

## Files

The trial goes in a new folder outside the repository, like the earlier trials: `lesson6/` in the evidence folder. It reuses the data and the drafting instructions of trial 3, plus the new records. The results and a short report are kept as evidence for the lesson.
