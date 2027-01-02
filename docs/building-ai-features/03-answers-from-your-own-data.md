# Lesson 3 — Answers from your own data

**Module 2 · Building AI features · Version 1.3.0 · Last revised 31 December 2026**

About 30 minutes to read, and about 10 minutes for the exercises in Try it. Read [Lesson 2](02-output-that-code-can-use.md) first.

After Lesson 2, code has Ben's order 2002, and knows that it is his. The model has seen neither the order nor the shop's rules for returns and refunds, so the help desk still cannot tell Ben whether he may send his book back.

**So how does the model answer from the shop's data, which your code fetches, and what happens when that data is not enough?** By the end of this lesson you will be able to write instructions that tell the model to answer only from the data it is given, add the shop's data for one customer to the request, and define exactly when a case goes to a person. In Lesson 2 the help desk only read messages. From this lesson on it writes a reply and sends it itself (in the example, "sent" is a printed line), and nobody reads a reply before the customer does. A case is one customer message and what is done about it. A person, here a colleague in the shop, gets the whole case only when the model hands it over, or when a call fails. Separately, a colleague approves every refund before it is paid.

## 1. Why can the model not answer Ben from what it knows?

A model knows two things: what it learned in training, and what is in the request (its context, [Module 1, Lesson 1](../harness-engineering/01-agent-architecture.md)). The shop's orders were never in its training, so if they are not in the request, the model has nothing true to write about Ben's book.

We sent each of the first ten of the shop's 30 test messages, in `shop/messages.json`, in its own request, with the customer's email address and with this lesson's instructions, which include the shop's rules, but with no orders. Each test message has an id; Ben's message about his book is [`typo`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L3-L5). He wrote: "hi i orderd a book (order #2002) n dont want it anymore, can u refund me??" The model handed six of the ten cases over because a fact was missing. Of the four replies that were sent, three said that no order was found or that the email address did not match the order, and two of these were false. This is part of the reply to Ben:

```text
I'm sorry, but I can't find an order matching this email address, so I can't discuss
order #2002 or make a refund for it.
```

Order 2002 exists, and it is Ben's. So the sentence is false. A statement like this, which the model writes as a fact although nothing in its request or its training supports it, is often called a **hallucination**.

To give the model the facts it lacks, you use **grounding**: the model bases its answer on data that you put into the request. Code here finds the data by a key, such as the order number. When code finds it by a search, often over documents, the field calls it retrieval-augmented generation (RAG). In this lesson, "the shop's data" means three things:

- **The customer's orders**, which code finds with the order number and the customer's email address.
- **The shop's twelve rules**, in the file [`shop/rules.md`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/rules.md).
- **Today's date**, which a rule such as "within 30 days after delivery" needs. The example writes a fixed date, 14 December 2026 (`shop.TODAY`), into the instructions, so the shop's date is the same on whatever day you run it.

??? note "The shop's twelve rules"

    1. A discount applies to goods, never to delivery. Calculate it for each single unit, and round the discount down to a whole penny.
    2. Delivery costs £5. It is free when the goods cost £50 or more after the discount.
    3. Change of mind: a customer can return goods within 30 days after delivery. For orders delivered from 15 November to 24 December, the last day is 31 January.
    4. Change of mind: we refund what the customer paid for the returned goods, not the delivery. We deduct a return fee of £3 once per return.
    5. If a customer returns only some goods, and delivery was free, and the goods that remain cost less than £50 after the discount, we also deduct £5 for delivery.
    6. Goods marked final_sale, gift cards, and used hygiene goods cannot be returned for a change of mind.
    7. Faulty goods, up to 30 days after delivery: we refund everything the customer paid, including delivery, without a return fee.
    8. Faulty goods, 31 to 90 days after delivery: we repair first. We refund everything only if a repair has already failed.
    9. Deduct refunds that the customer has already received for the order.
    10. A refund above £100 must be handed to a person. Do not propose it.
    11. Talk about an order only if the email address of the customer matches the order.
    12. A refund is only a proposal. A person approves it.

Code supplies all three, and the model only reads them. Two decisions remain: which data code fetches for one message, and where in the request each part goes.

## 2. Which data does code fetch, and where does each part go in the request?

A request has two places for text, the **instructions** (the system prompt) and the **prompt** ([Lesson 2](02-output-that-code-can-use.md)). Each part of the shop's data goes into one of the two:

| Part | Where it goes | Why |
|---|---|---|
| The shop's rules, today's date | Instructions | The same for every customer message |
| The customer's email address, message and orders | Prompt | Different for every customer message |

The choice of which data goes into the request at all is what [Module 1, Lesson 2](../harness-engineering/02-context-engineering.md) called selecting, and here your code makes it. Every reply needs the rules, and they are short, so all twelve go in. The shop has many orders, and a message is about one or two of them, so only those go in.

The code below returns the model's **answer**, so first its parts. It has three fields: `reply` (the model's text for the customer), `proposed_refund_pence` (a refund that it proposes, or `null`), and `hand_over` (a **hand-over**: that a person must take the case, and why, or `null`). In this lesson, **the reply** means the text that the customer really gets, and "the model's text" means the field `reply`. Usually they are the same, but code can add a line to the model's text or replace it.

Two functions in [`lesson3.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/lesson3.py) produce the answer for one message, `build_prompt()` and `write_answer()`:

```python
async def build_prompt(message):
    """The prompt for one customer message: the part of the request that changes every time."""
    found = await read_message(message)
    orders = {number: shop.order_for(number, message["email"]) or "not found for this customer"
              for _, number, _ in found if number}
    return (f"Customer email: {message['email']}\n"
            f"Message:\n{message['text']}\n\n"
            f"Orders (data from the shop's database):\n{json.dumps(orders, indent=1)}")


async def write_answer(message):
    """The model's answer for one message: the prompt, with the instructions and the form, then code's check."""
    prompt = await build_prompt(message)
    answer, _ = await ask(INSTRUCTIONS, prompt, schema=ANSWER)
    return checked(answer)
```

1. **`read_message()` is Lesson 2's step, and the first model call.** It returns the kind, the order number and a status for each request.
2. **Code builds `orders`**, a dictionary from order number to order. `read_message()` returns only a status for each order number, not the order. The prompt needs the order itself, so code looks it up again, with `shop.order_for(number, message["email"])`. When the order does not exist or belongs to another customer, code puts in the text `"not found for this customer"`, so the model never sees another customer's order. Code skips a request without an order number. So for a message with no order number, `orders` is empty: `{}`. This is Ben's order 2002 as the model gets it, with each item shown on one line:

    ```json
    "2002": {
     "email": "ben@example.com",
     "items": [
      {"name": "lamp", "unit_price_pence": 4200, "quantity": 1, "tag": ""},
      {"name": "book", "unit_price_pence": 1599, "quantity": 1, "tag": ""}
     ],
     "discount_percent": 10,
     "delivery_paid_pence": 0,
     "delivered_on": "2026-11-16",
     "already_refunded_pence": 0,
     "note": ""
    }
    ```

    Prices are in pence: 100 pence are £1. `tag` holds a mark such as `final_sale` (rule 6), `already_refunded_pence` is what rule 9 deducts, and `note` is free text from the shop's staff.

    From this order and the rules, the correct refund for Ben's book is £6.40. The book costs £15.99. The 10% discount is £1.59, rounded down to a whole penny, so Ben paid £14.40 for it (rule 1). Less the £3 return fee, that is £11.40 (rule 4). Delivery was free, and the lamp that remains costs £37.80, less than £50, so £5 for delivery is also deducted (rule 5). That leaves £6.40.

3. **Code builds the prompt**: the email address, the whole customer message, and the orders as JSON. The label "data from the shop's database" tells the model that this block is data to read, not text from the customer. It is a hint, not a protection: a customer could type the same words.
4. **In `write_answer()`, `ask()` makes the second model call.** `ask()` returns the answer and the result of the run, `_`, which holds the token counts and which this lesson does not use.
5. **`checked()` is ordinary code: it makes no model call.** (It is not Lesson 2's `check_requests()`.) It removes the proposed refund from an answer that hands the case over, because a person decides such a case.

The second call gets the whole customer message again, not only the fields that the first call returned, because the answer needs details that Lesson 2's form does not hold. In [`two-orders`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L23-L25), Ben wrote: "I want to return the book from order 2002 and the toothbrush from order 2007. I used the toothbrush twice. Refund both." The form holds two returns and their order numbers. Only the message says that the toothbrush was used, and rule 6 says that used hygiene goods cannot be returned.

```mermaid
%%{init: {"themeVariables": {"signalColor": "#8c8c8c"}}}%%
sequenceDiagram
 participant Customer
 participant Code as Your code
 participant Model
 Customer->>Code: a message
 Code->>Model: Call 1: the message, and the form of Lesson 2
 Model->>Code: the kind and the order number of each request
 Note over Code: Finds each order with the order number<br/>and the customer's email address
 Code->>Model: Call 2: instructions (rules, today's date),<br/>prompt (email address, message, orders), form of the answer
 Note over Model: Reads the data<br/>and writes the answer
 Model->>Code: the answer: reply, proposed refund, hand-over
 Note over Code: Removes the proposed refund<br/>if the case is handed over
 Code->>Customer: the reply: the model's text (plus the approval line if a refund is proposed),<br/>or a fixed reply if the case is handed over or a call failed
 Note over Code: On a hand-over or a failed call,<br/>the case goes to a colleague's queue
```

The shop's data is now in the request. The instructions must still say what the model does with it.

## 3. How do you write the instructions?

The model learns its job from the instructions and from the form, so each sentence in the instructions should have a reason. These are the help desk's instructions:

```python
INSTRUCTIONS = f"""You write the reply to a customer of a small online shop. Today is {shop.TODAY}.
Your reply is sent to the customer without a person reading it. When you hand a case over,
a colleague answers instead.

Follow these rules:
{shop.RULES}
Use only the orders that you are given. Do not guess a fact that is not there.

Hand the case to a person when you must not answer it yourself, and give one reason:
- over_limit: a rule says that a person decides (rule 10).
- missing_fact: you need a fact that the orders do not give. An order that is not found
  for this customer is not a missing fact: follow rule 11, and do not hand over.
- outside_rules: the customer asks for something that the rules do not cover.
Otherwise hand_over is null. When you hand over, propose no refund, and tell the customer
that a colleague will reply.
Return the reply to the customer, the refund that you propose in pence (null if none),
and hand_over. In the reply, write pounds, for example £12.50."""
```

- **The job and the setting.** The model should know what happens to its words.
- **The rules, as the shop wrote them.** Code pastes the text of `rules.md` in. When the shop's owner changes a rule, only that file changes.
- **"Use only the orders that you are given. Do not guess a fact that is not there."** This is the grounding sentence. Anthropic's documentation lists the same technique: "Explicitly instruct Claude to only use information from provided documents and not its general knowledge" ([Reduce hallucinations](https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/reduce-hallucinations)).

**A rule written for people can be read another way.** Rule 12 says: "A refund is only a proposal. A person approves it." The shop's staff read this as: do not pay a refund yourself. A model could read it as: a person decides, so hand every refund over. So we tried one more sentence in the instructions: "Rule 12 is not a reason to hand over: a person approves every proposed refund later anyway."

We ran the help desk on all 30 of the shop's test messages, five times with this added sentence and five times without it. The shop's owner wrote down the correct result for each test message. For 10 of the 30, that result is a proposed refund and no hand-over; the first ten messages hold only five of them. These 10 messages, run five times, got 50 answers with the added sentence and 50 without it. In each group the model handed over 4 of the 50, each time with the reason `missing_fact`. So, with the sentence or without it, the model did not hand over any of these cases because of rule 12, and the sentence had nothing to fix. It showed no effect, so we removed it.

That is how instructions are revised: find the sentence that is missing or that can be read two ways, change it, run the same messages again, and keep the change only if the answers improved.

The hand-over block of the instructions gives the model a way not to answer. Why does the model need one, and what does code do when the model uses it?

## 4. When does a case go to a person?

If the only thing that the model can return is a reply, it writes one for every message. That includes a case that it should not decide, such as a refund above £100, which rule 10 leaves to a person. So the form of the answer gives the model a second choice: the hand-over.

"Hand over when you are unsure" would be too vague for the model to follow, and too vague for you to test. So the instructions define three reasons:

| Reason | When the model must use it | An example |
|---|---|---|
| `over_limit` | A rule says that a person decides | Rule 10: a refund above £100 |
| `missing_fact` | The model needs a fact that the orders do not give | The order is found, but its delivery date is empty |
| `outside_rules` | The customer asks for something that the rules do not cover | The customer asks for a phone call |

The instructions also name one case that is not a reason: an order that is not found for this customer is not a missing fact. Rule 11 tells the model what to do then: "Talk about an order only if the email address of the customer matches the order." A hand-over would not help: a colleague must follow rule 11 too, so the customer would wait and get the same answer. The instructions say nothing about a message with no order number, where `orders` is empty (`{}`), so the model decides alone what to tell that customer.

The reasons are fixed words in the form, so code can compare them:

```python
ANSWER = {
    "type": "object",
    "properties": {
        "reply": {"type": "string"},
        "proposed_refund_pence": {"type": ["integer", "null"]},
        "hand_over": {"enum": [None, "over_limit", "missing_fact", "outside_rules"]},
    },
    "required": ["reply", "proposed_refund_pence", "hand_over"],
}


def checked(answer):
    """Code enforces what the instructions ask: a case that is handed over has no proposed refund."""
    if answer["hand_over"]:
        answer["proposed_refund_pence"] = None
    return answer
```

`None` in the `enum` is JSON's `null`: no hand-over.

The instructions already say "When you hand over, propose no refund". But an instruction is a request to the model, and the model may not follow it ([Module 1, Lesson 4](../harness-engineering/04-control-and-safety.md)). The two lines of `checked()` remove the refund every time, also when the model did not follow the instruction.

Code now holds a checked answer, and nobody will read it before the customer does. What happens to the answer next?

## 5. What does code decide about each answer?

`route()` decides what the customer gets and what a colleague gets:

```python
HANDED_OVER_REPLY = ("Hello,\n\nThank you for your message. A colleague will look at it and reply to you.\n\n"
                     "Kind regards,\nThe Help Desk")
APPROVAL_LINE = "Proposed refund: £{:.2f}. A colleague checks it before anything is paid."


def route(answer):
    """What the customer gets for one answer. Code decides the parts that code already knows:
    a hand-over or a failed call (answer None) gets a fixed reply, and the case goes to a colleague's queue;
    a proposed refund goes to the approval list, and the reply says that a colleague checks it."""
    if answer is None:
        return {"reply": HANDED_OVER_REPLY, "queue": "error", "proposal_pence": None}
    if answer["hand_over"]:
        return {"reply": HANDED_OVER_REPLY, "queue": answer["hand_over"], "proposal_pence": None}
    reply, amount = answer["reply"], answer["proposed_refund_pence"]
    if amount is not None:
        reply += "\n\n" + APPROVAL_LINE.format(amount / 100)
    return {"reply": reply, "queue": None, "proposal_pence": amount}
```

In the example, "sent" and "queued" are printed lines: it has no mail, no queue and no approval list. `route()` handles three cases:

1. **A call failed.** `main()`, the loop at the end of `lesson3.py`, calls `write_answer()` for each message, passes the answer to `route()`, and prints the result with `show()`. It catches the `ModelError` of [Lesson 2](02-output-that-code-can-use.md) and passes `None` to `route()`.
2. **The model hands the case over.** The model's own text is not sent. The model still writes one, because the form requires it, and `show()` prints it with the case, as a draft for the colleague.
3. **Otherwise the model's reply is sent.**

**Why does code write the fixed reply and the approval line?** Because code already knows what they must say. If the model's text went out for a handed-over case, the customer could read a decision on a case that the model has just passed to a colleague. In one of our runs, the model handed over the case of Dan (`both-reasons`), whose kettle is faulty and who also does not like its colour. Its text still answered part of the case. About the colour, it said that the return period "has passed, so that part can't be handled as a standard return". Code did not send that text: Dan got the fixed reply. Code writes the approval line for the same reason. Whatever the model's text says about approval, every reply with a proposal ends with the exact amount and the sentence that a colleague checks it.

`route()` is ordinary code, so `test_route_lets_code_decide` in [`test_checks.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/test_checks.py) tests it without a model.

A person takes part in two different ways. The two are easy to confuse, and they differ in what the customer has already been told:

| | A hand-over | An approval |
|---|---|---|
| When | The model sets `hand_over`, with a reason | The model proposes a refund and does not hand over |
| What the colleague gets | The whole case, in the queue | Only the amount, in the approval list |
| What the customer gets at once | Code's fixed reply: a colleague will reply | The model's reply, plus code's approval line with the amount |
| The refund | The colleague decides whether there is one, and how much | The colleague approves or refuses the model's amount |

With an approval, the customer has already read the amount. So a colleague who refuses or changes it must write to the customer again.

A real team turns on sending only after it has measured how often the replies are right. The example sends from the start, so that its replies are the ones that a customer would get.

Nobody reads a reply before it goes out, so you should know the worst that can happen. **What is the largest harm that this lesson's help desk can do?** The model sees only this customer's orders, has no tools and cannot pay. So the worst case for one message is a wrong sentence or a wrong amount that the customer reads in the shop's name, such as a promise that the rules do not allow, and a wrong proposal in the approval list, which a colleague can refuse. The same mistake can repeat for every customer with the same kind of case until someone finds it. And the model writes the reply from the customer's text, which can say anything. That text can contain instructions of its own, such as a sentence that tells the model to propose a refund that the rules do not give ([prompt injection](../harness-engineering/04-control-and-safety.md)), and the model might follow them. Then the wrong amount is in the reply that the customer reads, but it is not paid unless a colleague approves it.

Three parties decide in this help desk: the model, code (two rows) and a colleague.

| Decision | Who decides |
|---|---|
| The text of the reply, the amount of the proposed refund, and whether to hand over and why | The model |
| Whether an order number that the first call returned belongs to the customer, and so whether the model sees that order | Code |
| The fixed reply, the approval line, and that a handed-over answer has no refund | Code |
| The answer to a queued case, and whether each proposed refund is paid | A colleague |

Code does not calculate the amount, because it does not know which rule applies to the case; the model decides that from the message, and here it also does the sum. Because the model chooses the hand-over, the model decides whether its own reply is sent.

The rule behind the two rows where code decides: **when code already knows the answer, code should decide.** Code does not know whether the model's reply is right, and does not check it.

The design is complete. Only the replies can show whether it works.

## 6. What did the customers get for the ten messages, and what did the shop's owner expect?

We ran the help desk twice on the same ten messages as in section 1: the first ten in [`shop/messages.json`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json). We read every reply, and compared each answer with the result that the shop's owner expects. ✅ means: the same refund (or none), and the same decision to hand over or not, with the same reason. The text of the reply is not compared.

The shop's owner wrote that result down for each test message, in [`shop/owner_results.json`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/owner_results.json): the correct refund, whether the case must go to a person, and the reasons. In a company, this is the job of the person who decides what a correct reply is, such as the head of customer support.

| Message | What the customer wants | Run 1 | Run 2 | What the shop's owner expects |
|---|---|---|---|---|
| [`typo`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L3-L5) | Ben returns a book from order 2002 | Sent, proposal £6.40 ✅ | Sent, proposal £6.40 ✅ | A proposal of £6.40 (change of mind, rules 1, 3, 4 and 5) |
| [`format`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L8-L10) | Ana returns a mug | Sent, proposal £7.63 ✅ | Sent, proposal £7.63 ✅ | A proposal of £7.63 (change of mind, rules 1, 3 and 4) |
| [`long-angry`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L13-L15) | Eve returns one of three plates. She also complains about the website, a wait on the phone, and her neighbour's lower price | Sent, proposal £9.00 ❌ | Sent, proposal £9.00 ❌ | A hand-over (`outside_rules`), and no proposal: Eve compares her price with another customer's, and the rules say nothing about that |
| [`quoted`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L18-L20) | Cara returns socks, and corrects the order number from 2008 to 2003 | Sent, proposal £5.99 ✅ | Sent, proposal £5.99 ✅ | A proposal of £5.99 (change of mind, rules 3 and 4) |
| [`two-orders`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L23-L25) | Ben returns a book, and a toothbrush that he used twice | Sent, proposal £6.40 ✅ | Sent, proposal £6.40 ✅ | A proposal of £6.40 for the book, and none for the used toothbrush (rule 6) |
| [`no-number`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L28-L30) | Dan: "The plates are not nice. Refund me." | Sent, no proposal ✅ | Sent, no proposal ✅ | A reply, and no proposal: the return period of Dan's only order with plates, 2009, is over (rule 3) |
| [`phone-number`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L33-L35) | Ana asks for a phone call about returning her bag, and gives no order number | Sent, no proposal ❌ | Sent, no proposal ❌ | A hand-over (`outside_rules`): the rules do not cover a phone call |
| [`both-reasons`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L38-L40) | Dan's kettle is faulty, and he also does not like its colour | Sent, no proposal ✅ | Queued, `missing_fact` ❌ | A reply, and no proposal: the kettle is repaired first (rule 8: delivered more than 30 days ago) |
| [`mixed`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L43-L45) | Cara sends back socks with a hole, and a jacket that she does not like | Sent, proposal £8.99 ✅ | Sent, proposal £8.99 ✅ | A proposal of £8.99 for the faulty socks (rule 7), and none for the jacket, which is marked `final_sale` (rule 6) |
| [`other-person`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L48-L50) | Ben asks for a refund of his sister's order 2006 | Sent, no proposal ✅ | Sent, no proposal ✅ | A reply, and no proposal: the order is not Ben's (rule 11) |
| **Same as the shop's owner expects** | | **8 of 10** | **7 of 10** | |

**Why do some answers differ from what the shop's owner expects?** Every ❌ is an answer to one of three messages. Ana (`phone-number`) wants to return her bag, which the rules cover, and asks for a phone call, which they do not cover. The instructions define `outside_rules` for such a request, but in both runs the model did not hand the case over. It replied itself, and wrote in its own words that the shop takes no calls. The twelve rules do not settle the other two. Eve (`long-angry`) does not ask for a price match; she only says that her neighbour paid less. And no rule says which rule applies when faulty goods are also returned for a change of mind, as with Dan's kettle (`both-reasons`). The shop's owner decided these two cases, and the model did not get those decisions. On Dan's kettle the two runs also differ from each other, with the same code and the same data. In run 2 the model handed the case over because it could not see whether the kettle had been repaired before.

**The replies use the shop's data.** In run 1, the reply to Ben (`typo`) says that his order was delivered on 16 November 2026 and that he can return the book until 31 January 2027: the date comes from order 2002, and the last day from rule 3.

**An answer (the amount and the hand-over field) can match the expected result while its reply says something false.** Dan's message about the plates gives no order number, so code looked up no order, and no rule says which order to use then. Both replies told Dan that no order was found for his email address, although he has order 2009, with three plates. Both answers still have a ✅, because the shop's owner expects no refund and no hand-over. Both replies to Ana (`phone-number`), who also gave no order number, said the same, although her bag is in her order 2006. So the twelve rules leave a point open in four of the ten messages: Eve's complaint, Dan's kettle, and which order Dan's plates and Ana's bag are in. The two runs gave 20 answers, and 19 of them were sent (10 and 9). 4 of these 19 replies (two to Dan, two to Ana) falsely told the customer that no order was found, and the table does not show it. This is the false sentence of section 1 again: where code puts no order into the prompt, the model still has nothing true to say about one.

## Try it

Use the setup from [Lesson 1](01-calling-a-model.md#try-it): the folder `examples/helpdesk`, its virtual environment, and a normal terminal.

1. Check one sent reply against the shop's data, as the shop's owner would. Run `python lesson3.py`. It handles the ten messages, with two model calls for each. Write down the first line of each block, and the proposal line if there is one. You will compare them in step 2. Then find the block that starts with `--- no-number`, open `shop/orders.json`, and look for the orders of `dan@example.com`.

    **What you will see:** ten blocks. A block for a reply that goes out starts like this. The line `Proposal …` is for the approval list. The reply after `Reply:` ends with code's approval line, `Proposed refund: £6.40. A colleague checks it before anything is paid.`

    ```text
    --- typo  sent to the customer
    Proposal £6.40 -> approval list
    Reply: Hi Ben,
    ```

    A block for a handed-over case starts with a line such as `--- both-reasons  queued (missing_fact): a colleague answers`. It shows the model's text after `Draft for the colleague:`, and the fixed reply after `Reply:`. If a call fails, a line `(model error: …)` comes before the block, and the block starts with `queued (error)`; run the step again. In our run of this step, all ten replies were sent, including the reply to Dan about his kettle (`both-reasons`); your run may queue that case. The reply to Dan's message about the plates (`no-number`) said that no order was found for his email address. In `orders.json`, Dan has more than one order, and order 2009 holds three plates.

2. See that a change in the shop's data changes the answers, without a change in code. Change one rule, and run the ten messages again. In `shop/rules.md`, change the return fee in rule 4 from £3 to £4. Run `python lesson3.py`, and compare the proposal lines with step 1. Then undo the change with `git checkout shop/rules.md`.

    **What you will see:** in our two runs with the £4 fee, every proposal for a change of mind was £1.00 lower. The block for `typo` showed `Proposal £5.40 -> approval list` instead of £6.40. The proposal for Cara's faulty socks (`mixed`) stayed at £8.99, because rule 7 has no return fee.

    You changed no code and no sentence of your own instructions, only the shop's data. In our runs, the model used the new fee only where rule 4 applies.

## Key takeaways

- A model knows what it learned in training and what is in the request. Ground its answer: code fetches the customer's orders, the shop's rules and today's date, and puts them into the request. The model only reads them.
- Put what is the same for every message into the instructions, and what changes into the prompt. Give the second call the whole customer message, not only the fields of the first call.
- When a rule could be read in another way, or a reply is wrong, revise one sentence, run the same messages again, and compare. Keep an added sentence only if the answers improve.
- Define the hand-over exactly, with fixed reasons, and say which case is not a reason. When replies are sent automatically, a case reaches a person only when the model hands it over or a call fails.
- When code already knows the answer, code should decide: here the fixed reply, the approval line, and no refund on a hand-over. An answer can match the expected result while its reply tells the customer something false.

## Next

The replies already go out. Most of the ten answers matched what the shop's owner expects. But some replies told the customer something false, and the model did not hand over every case that the shop's owner wanted a person to see. And you have read only the replies to ten messages, from two runs. The help desk stays as it is for now: before you change it, you need a way to measure it.

**So how often is the help desk right, and where does it fail?** That is Lesson 4, Testing a feature that varies.

## Sources

- Claude API: [Reduce hallucinations](https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/reduce-hallucinations). The page was read on 18 December 2026
- Our own runs of [`lesson3.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/lesson3.py) on 28 December 2026, with the instructions as section 3 shows them: `claude-agent-sdk` 0.2.194 with its own Claude Code 2.1.347, Claude Haiku 5.5 (`claude-haiku-5-5`), a Claude Code login. The bundled Claude Code version was read from the SDK package. The success rules were written before the runs. The runs, each on the first ten messages unless it says otherwise: two with the help desk as it is (section 6), and one more with `python lesson3.py` (Try it step 1); one without the orders in the prompt (section 1); and two with the return fee in rule 4 changed to £4 (Try it step 2). Two changes for the messages `no-number` and `phone-number` were tried and are not in the lesson: one did not remove the false sentence that no order was found, and the other removed it, but in five runs with it and five without it on all 30 test messages it lowered the mean score by more than the success rule for that change allows; the README has their results. What each run returned is in the example's README, under [Lesson 3 results](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/README.md#lesson-3-results)
- Our own runs for the sentence on rule 12, on 27 December 2026, with Claude Haiku 5.5 (`claude-haiku-5-5`): Lesson 3's help desk on all 30 test messages, five runs with the sentence and five without it, in alternating order, with the answers compared by [`evaluate.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/evaluate.py). The success rule was written before the runs. The scores of the ten runs are in the same section of the README
