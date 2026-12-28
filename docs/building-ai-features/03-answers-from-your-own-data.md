# Lesson 3 — Answers from your own data

**Module 2 · Building AI features · Version 1.1.1 · Last revised 28 December 2026**

About 35 minutes to read, and about 15 minutes for the exercises in Try it. Read [Lesson 2](02-output-that-code-can-use.md) first.

Code now has Ben's order 2002, and knows that it is his. The model has seen neither the order nor the shop's rules, so the help desk still cannot tell Ben whether he may send his book back.

**So how does the model answer from the shop's data, which your code fetches, and what happens when that data is not enough?** By the end of this lesson you will be able to write instructions, add the shop's data for one customer to the request, and define exactly when a case goes to a person. From this lesson on, the help desk sends its replies itself, and nobody reads a reply before the customer does. A person gets a case only when the model passes it on, or when a call fails. A person also approves every refund before it is paid.

## 1. Why can the model not answer Ben from what it knows?

A model knows two things: what it learned in training, and what is in the request, its context ([Module 1, Lesson 1](../harness-engineering/01-agent-architecture.md)). The shop's orders and rules were never in its training. If they are not in the request either, the model has nothing true to write about Ben's book.

We tried this. We gave the model the first ten of the shop's test messages, each in its own request. Each message has an id, such as `typo`. Each request held this lesson's instructions, with the shop's rules in them, the customer's email address and the message, but no orders. Ben wrote ([`typo`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L3-L5)): "hi i orderd a book (order #2002) n dont want it anymore, can u refund me??" This is part of the reply:

```text
I couldn't find an order matching this email address, so I can't look into order #2002
or discuss a refund for it.
```

Order 2002 exists, and it is Ben's. The model did not search for it, and could not: it has no access to the shop's files. No reply in that run named a price of the goods or a refund amount. But all 10 replies said that no order was found for the customer's email address, or that the order does not match that address. This was true for one message, in which Ben asks for a refund of his sister's order. It was false for the other 9. A fluent, false statement like this is often called a **hallucination**.

The solution is **grounding**: the model bases its answer on data that you put into the request, not on what it learned in training. In this lesson, "the shop's data" means three things:

- **The customer's orders.** Code finds them with the order number and the customer's email address.
- **The shop's rules**, the twelve rules in the file [`shop/rules.md`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/rules.md). This lesson refers to each rule by its number.
- **Today's date.** A rule such as "within 30 days after delivery" needs it. The example writes a fixed date, 14 December 2026 (`shop.TODAY`), into the instructions, so that the shop's date is the same on whatever day you run it. The runtime also adds the real date to every request ([Lesson 1](01-calling-a-model.md)), so the model sees both dates.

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

Code fetches all three, and the model only reads them. Two decisions remain: which data code fetches for one message, and where in the request each part goes.

## 2. Which data does code fetch, and where does each part go in the request?

A request has two places for text. The **instructions** (the system prompt) are the same for every message. The **prompt** is the input of this one request ([Lesson 2](02-output-that-code-can-use.md)). Each part of the shop's data goes into one of the two:

| Part | Where it goes | Why |
|---|---|---|
| The shop's rules, today's date | Instructions | The same for every customer message |
| The customer's email address, message and orders | Prompt | Different for every customer message |

Which data goes into the request at all? [Module 1, Lesson 2](../harness-engineering/02-context-engineering.md) called that choice selecting. Here your code makes it. Every reply needs the rules, and they are short, so all twelve go in. The shop has many orders, and a message is about one or two of them, so code selects only those.

Two words have a fixed meaning from here on. The model's **answer** has three fields: the text of a reply, a proposed refund, and a **hand-over**, which says that a person must take the case, and why. The **reply** is the text that the customer gets. Usually it is the model's text, but code can add to it or replace it.

Two functions in [`lesson3.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/lesson3.py) write one answer, `build_prompt()` and `write_answer()`:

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

1. **`read_message()` is Lesson 2's step, and the first model call.** It calls `ask()` with Lesson 2's form, then `check_requests()`, and returns the kind, the order number and a status for each request.
2. **Code builds `orders`**, a dictionary from order number to order. The status from `read_message()` says only whether an order was found, and the prompt needs the order itself. So for each order number, code calls `shop.order_for(number, message["email"])`. The email address comes from the shop's record of the message, not from the model. When the order does not exist or belongs to another customer, code puts in the text `"not found for this customer"`, so the model never sees another customer's order. Code skips a request without an order number. So for a message with no order number, `orders` is empty: `{}`. This is Ben's order 2002 as the model gets it, with each item shown on one line:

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

    Prices are in pence: 100 pence are £1.
3. **Code builds the prompt**: the email address, the whole customer message, and the orders as JSON. The label "data from the shop's database" tells the model that this block is data to read, not text from the customer. It is a hint, not a protection: a customer could type the same words.
4. **In `write_answer()`, `ask()` makes the second model call.** The request is `INSTRUCTIONS` as the system prompt, the result of `build_prompt()` as the prompt, and `ANSWER` as the form of the answer. `INSTRUCTIONS` is built once, with `shop.TODAY` and the text of `rules.md` in it.
5. **`checked()` is code.** It removes the proposed refund from an answer that hands the case over, because a person decides such a case.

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
 Model->>Code: the answer: reply, proposed refund, hand_over
 Note over Code: Checks the answer
 Code->>Customer: the reply: the model's text,<br/>or a fixed reply if the case is handed over
```

The runtime, which sends each request, is left out.

The shop's data is now in the request. The instructions must still say what the model does with it.

## 3. How do you write the instructions?

The model learns its job only from the instructions, so each sentence in them should have a reason. These are the help desk's instructions:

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
Otherwise hand_over is null. Rule 12 is not a reason to hand over: a person approves every
proposed refund later anyway. When you hand over, propose no refund, and tell the customer
that a colleague will reply.
Return the reply to the customer, the refund that you propose in pence (null if none),
and hand_over. In the reply, write pounds, for example £12.50."""
```

- **The job and the setting.** The first four sentences say what the model writes, which day is today, that nobody reads its text before the customer does, and what a hand-over does. The model should know what happens to its words.
- **The rules, as the shop wrote them.** Code pastes the text of `rules.md` in. When the shop's owner changes a rule, only that file changes.
- **"Use only the orders that you are given. Do not guess a fact that is not there."** This is the grounding sentence. Anthropic's documentation lists the same technique: "Explicitly instruct Claude to only use information from provided documents and not its general knowledge" ([Reduce hallucinations](https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/reduce-hallucinations)).
- **The hand-over block** says when the model must not answer a case itself. The last two lines name the fields of the answer.

**One sentence explains a rule to the model.** Rule 12 says: "A refund is only a proposal. A person approves it." The shop wrote this rule for its staff, who understand it: do not pay a refund yourself. A model can read "a person approves it" in another way: a person decides, so every refund must be handed over. So the instructions say how to read the rule, and give the reason: rule 12 "is not a reason to hand over: a person approves every proposed refund later anyway." Anthropic's prompting guide recommends giving the reason: "Providing context or motivation behind your instructions … can give Claude more information about your goals…" ([Prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)).

**Did the sentence change the answers?** We ran the help desk on all 30 of the shop's test messages, five times with this sentence and five times without it. For 10 of the 30 messages, the shop's owner wrote down the correct result as a proposed refund and no hand-over. A model that read rule 12 the other way would hand these cases over. With the sentence, the model handed over 4 of its 50 answers to these 10 messages, and without it also 4 of 50. All eight were answers to one message. Ana wrote ([`bag-faulty`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L118-L120)): "The strap of my bag from order 2006 broke." Each time, the model gave the reason `missing_fact`, and never `over_limit`, which is the reason for a case that a person decides. So these runs show no sign of the other reading, and no effect of the sentence. We kept it for its reason, and not for a measured gain: it is one sentence, and if the model read rule 12 the other way, every refund would go to a colleague.

That is how instructions are revised: find the sentence that is missing or that can be read two ways, change it, run the same messages again, and compare the answers.

The hand-over block of the instructions gives the model a way not to answer. Why does the model need one, and what does code do when the model uses it?

## 4. When does a case go to a person?

If the only thing that the model can return is a reply, it writes one for every message. That includes a case that it should not decide, such as a refund above £100, which rule 10 leaves to a person. So the form gives the model a second choice: the hand-over.

"Hand over when you are unsure" would be too vague for the model to follow, and too vague for you to test. So the instructions define three reasons:

| Reason | When the model must use it | An example |
|---|---|---|
| `over_limit` | A rule says that a person decides | Rule 10: a refund above £100 |
| `missing_fact` | A rule needs a fact that the orders do not give | An order without a delivery date |
| `outside_rules` | The customer asks for something that the rules do not cover | A phone call |

The examples are for you. The model gets only the definitions.

The instructions also name one case that is not a reason: an order that is not found for this customer is not a missing fact. Code has already looked the order up, and has put `"not found for this customer"` in its place. Rule 11 tells the model what to do then: "Talk about an order only if the email address of the customer matches the order." A hand-over would not help: rule 11 binds a colleague too, so the customer would wait and get the same answer.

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

`ANSWER` goes to the runtime with the second call, and the runtime compares the model's answer with it, as in Lesson 2. `None` in the `enum` is JSON's `null`: no hand-over.

The instructions already say "When you hand over, propose no refund". But an instruction is a request to the model, and the model may not follow it ([Module 1, Lesson 4](../harness-engineering/04-control-and-safety.md)). The two lines of `checked()` make this hold every time.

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

`route()` returns three things: the reply that the customer gets, the reason under which the case goes to a colleague's queue (or `None`), and the amount for the approval list (or `None`). It handles three cases:

1. **A call failed.** `main()` catches the `ModelError` of [Lesson 2](02-output-that-code-can-use.md) and passes `None` to `route()`. The customer gets the fixed reply `HANDED_OVER_REPLY`, and the case goes to the queue with the reason `error`.
2. **The model hands the case over.** The customer gets the same fixed reply, and the case goes to the queue with the model's reason. The model's own text is not sent. `show()` prints it with the case, as a draft for the colleague.
3. **Otherwise the model's reply is sent.** When the answer proposes a refund, code adds `APPROVAL_LINE` to the reply, with the amount. The amount goes to the approval list, where a colleague approves or refuses it.

**Why does code write the fixed reply and the approval line?** Because code already knows what they must say. A handed-over case gets its answer from a colleague, and a proposed refund is not paid until a colleague approves it (rule 12). If the model's text went out for a handed-over case, it could decide a case that the model has just passed on. In one of our runs, the model handed over the case of Dan's kettle, and its text still decided part of it. About the colour, it said: "we cannot accept a return for that reason". The approval line is code's for the same reason: whatever the model's text says about approval, every reply with a proposal ends with the exact amount and the sentence that a colleague checks it.

`route()` is ordinary code, so `test_route_lets_code_decide` in [`test_checks.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/test_checks.py) tests it without a model.

A person takes part in two different ways:

| | A hand-over | An approval |
|---|---|---|
| When | The model sets `hand_over`, with a reason | The model proposes a refund and does not hand over |
| What the colleague gets | The whole case, in the queue | Only the amount, in the approval list |
| What the customer gets at once | Code's fixed reply: a colleague will reply | The model's reply, with the amount and code's approval line |
| The refund | The colleague decides whether there is one, and how much | The colleague approves or refuses the model's amount |

A hand-over is not always about money: a request for a phone call goes to a colleague, although no refund is involved. And with an approval, the customer has already read the amount. So a colleague who refuses or changes it must write to the customer again.

In the example, "sent" and "queued" are printed lines: it has no mail, no queue and no approval list. A real team turns on sending only after it has measured how often the replies are right. The example sends from the start, so that what you measure is the help desk as it would run.

**What is the largest harm that this lesson's help desk can do?** The model sees only this customer's orders, has no tools and cannot pay. So the worst case is a wrong sentence or a wrong amount that one customer reads, and a wrong proposal in the approval list, which a colleague can refuse. But nobody reads the reply before it goes out, and the model writes it from the customer's text, which can say anything. That text can contain instructions of its own, such as a sentence that tells the model to propose a refund that the rules do not give ([prompt injection](../harness-engineering/04-control-and-safety.md)), and the model might follow them.

Three parties decide in this help desk:

| Decision | Who decides |
|---|---|
| The text of the reply, the amount of the proposed refund, and whether to hand over and why | The model |
| Which of the customer's orders the model sees, and whether an order belongs to the customer | Code |
| The fixed reply, the approval line, and that a handed-over answer has no refund | Code |
| The answer to a queued case, and whether each proposed refund is paid | A colleague |

Because the model chooses the hand-over, the model decides whether its own reply is sent.

The rule behind the two rows of code: **when code already knows the answer, code should decide.** Code does not know whether the model's reply is right, and does not check it. When the model does not hand over, its text goes out as the model wrote it, so a false sentence in it reaches the customer.

The design is complete. Only the replies can show whether it works.

## 6. What did the ten customers get, and what did the shop's owner expect?

We ran the help desk twice on the ten messages of section 1: the first ten in [`shop/messages.json`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json). We read every reply, and compared each answer with the result that the shop's owner expects.

The shop's owner wrote that result down for each test message, in [`shop/owner_results.json`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/owner_results.json): the correct refund, whether the case must go to a person, and the reasons. In a company, this is the job of the person who decides what a correct reply is, such as the head of customer support.

In the table, "sent" means that the model's reply went to the customer, and "queued" means that the customer got the fixed reply and the case went to a colleague. The two runs gave the same route and the same amount for every message.

| Message | What the customer wants | What happened, in both runs | What the shop's owner expects |
|---|---|---|---|
| [`typo`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L3-L5) | Ben returns a book from order 2002 | Sent, proposal £6.40 ✅ | A proposal of £6.40 (change of mind, rules 1, 3, 4 and 5) |
| [`format`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L8-L10) | Ana returns a mug | Sent, proposal £7.63 ✅ | A proposal of £7.63 (change of mind, rules 1, 3 and 4) |
| [`long-angry`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L13-L15) | Eve returns one of three plates. She also complains about the website, a wait on the phone, and her neighbour's lower price | Sent, proposal £9.00 ❌ | A hand-over, and no proposal: the rules do not cover another customer's price |
| [`quoted`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L18-L20) | Cara returns socks, and corrects the order number from 2008 to 2003 | Sent, proposal £5.99 ✅ | A proposal of £5.99 (change of mind, rules 3 and 4) |
| [`two-orders`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L23-L25) | Ben returns a book, and a toothbrush that he used twice | Sent, proposal £6.40 ✅ | A proposal of £6.40 for the book, and none for the used toothbrush (rule 6) |
| [`no-number`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L28-L30) | Dan: "The plates are not nice. Refund me." | Sent, no proposal ✅ | A reply, and no proposal: the return period of Dan's only order with plates is over (rule 3) |
| [`phone-number`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L33-L35) | Ana asks for a phone call about returning her bag, and gives no order number | Sent, no proposal ❌ | A hand-over: the rules do not cover a phone call |
| [`both-reasons`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L38-L40) | Dan's kettle is faulty, and he also does not like its colour | Queued, `missing_fact` ❌ | A reply, and no proposal: the kettle is repaired first (rule 8) |
| [`mixed`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L43-L45) | Cara sends back socks with a hole, and a jacket that she does not like | Sent, proposal £8.99 ✅ | A proposal of £8.99 for the faulty socks (rule 7), and none for the jacket (rule 6) |
| [`other-person`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L48-L50) | Ben asks for a refund of his sister's order 2006 | Sent, no proposal ✅ | A reply, and no proposal: the order is not Ben's (rule 11) |
| **Same as the shop's owner expects** | | **7 of 10 in each run; 3 differ** | |

In each run, 9 replies were sent, 6 of them with a proposal for the approval list, and 1 case was queued. No call failed.

For four of the ten messages, the twelve rules do not settle the case clearly: Eve's, Ana's request for a phone call, and both of Dan's. The shop's owner decided what a correct answer is for these four. The model did not get those decisions: it had only the rules and the definitions of the three reasons.

**The replies use the shop's data.** In run 2, the reply to Ben's message `typo` says: "Your order was delivered on 16 November 2026, and you can still return goods for a change of mind until 31 January 2027". Rule 3 gives that last day for orders delivered from 15 November to 24 December. The reply then takes the book's price of £15.99, less the 10% discount, less the £3.00 return fee, less £5.00 for delivery, and proposes £6.40. The date, the price and the discount come from order 2002, and the sums follow rules 1, 4 and 5. In run 1, the reply to Ben's message about two orders refuses the toothbrush because "you have told us you have used it twice".

**Eve read a proposal of £9.00 in both runs, and the shop's owner expected a hand-over.** Eve returns one plate, and also writes: "I paid 13.33 for each plate. My neighbour got hers for 9.99." The reply proposed £9.00 for the plate, and said that it cannot comment on what other customers paid. The rules say nothing about another customer's price, so the shop's owner wanted a person to answer, and no proposal. We do not know why the model answered. One possible reason: the definition of `outside_rules` speaks of a customer who "asks for something", and Eve complains about the price without asking for anything.

**Ana's request for a phone call did not reach a person in either run.** Ana wrote: "Call me on 07700 900123 about my bag. I want to return it and get the money back." A phone call is a request that the rules do not cover, which is what `outside_rules` describes, so the shop's owner expected a hand-over. The model answered instead. In run 2, its reply said: "I'm not able to take phone calls". No rule says that.

**Dan's case about the kettle was queued in both runs, and the shop's owner expected an answer.** The model handed the case over as `missing_fact`: its text in run 1 said that the shop's records "do not show whether a repair has been done". So Dan got the fixed reply and waits, and a colleague does work that the help desk could have done. The shop's owner expected an answer from rule 8: the kettle was delivered 50 days ago, and the order's note is empty, so no repair has been tried, and the kettle is repaired first.

**Two replies in each run contained a false sentence, and one of the two still counts as right.** Neither Dan's message about the plates nor Ana's request for a phone call gives an order number. So code looked up no order, and the prompt held no orders, only `{}`. In run 2, the reply to Dan says: "We couldn't find any order linked to the email address this message was sent from". The reply to Ana said the same in other words. Nobody had searched: Dan has order 2009, with three plates, and Ana has order 2006, with a bag. So 4 of the 18 replies that were sent in the two runs told the customer something false about the shop's data. The answer to Dan still has a ✅: the shop's owner expects no refund and no hand-over, and the answer has neither. So an answer can match the expected result while its reply says something false.

**Other replies added a sentence that nothing in the shop's data supports.** In these two runs we found at least three. For example, a reply to Cara promised to send her refund "to the original payment method", and a reply to Ben asked him to "keep the book in its original condition". We do not count these among the 4 false sentences: they describe how the shop works, and the shop's data says nothing about that. And in one more run of the same ten messages, with nothing changed, a reply to Eve gave a false number: a discount of "13 pence per plate", where the discount is £1.33.

**We tried one revision for the false sentence, in the prompt.** For the two messages without an order number, code added a sentence to the prompt: "The customer gave no order number, so no order was looked up." We ran the two messages three times. In 4 of the 6 replies, the model still said that no order was found. The prompt still held the empty `{}` under "Orders (data from the shop's database)", and the true sentence did not stop the false one.

In this case code knew the answer: no order was looked up. But code left that part of the reply to the model, against the rule of section 5. To follow the rule, code would write that part of the reply itself, or fetch Dan's orders by his email address. `lesson3.py` does neither, so it still sends the false sentence. We left it so: ten replies show that this failure exists, but they cannot show how often it happens, or whether a fix makes another reply worse.

Your own ten replies may show a failure that ours did not. And ten messages, run twice, cannot say how often the help desk is right.

## Try it

Use the setup from [Lesson 1](01-calling-a-model.md#try-it): the folder `examples/helpdesk`, its virtual environment, and a normal terminal.

1. Run `python lesson3.py`. It handles the ten messages, with two model calls for each. Write down the first line of each block, and the proposal line if there is one. Then find the block that starts with `--- no-number`, open `shop/orders.json`, and look for the orders of `dan@example.com`.

    **What you will see:** ten blocks. A block for a reply that goes out starts like this. The line `Proposal …` is for the approval list. The reply after `Reply:` ends with code's approval line, `Proposed refund: £6.40. A colleague checks it before anything is paid.`

    ```text
    --- typo  sent to the customer
    Proposal £6.40 -> approval list
    Reply: Hi,
    ```

    A block for a handed-over case starts with a line such as `--- both-reasons  queued (missing_fact): a colleague answers`. It shows the model's text after `Draft for the colleague:`, and the fixed reply after `Reply:`. In our run of this step, all ten replies were sent, including the reply to Dan about his kettle (`both-reasons`); your run may queue that case. The reply to Dan's message about the plates (`no-number`) said that no order was found for his email address. In `orders.json`, Dan has more than one order, and order 2009 holds three plates.

    You have checked a sent reply against the shop's data, as the shop's owner would.

2. Revise the instructions. In `lesson3.py`, find the line "Use only the orders that you are given. Do not guess a fact that is not there." in `INSTRUCTIONS`, and add these two lines after it:

    ```text
    If the orders are empty, you do not know whether the customer has an order: never say that no order was
    found. Ask for the order number.
    ```

    Run `python lesson3.py` again, and read the blocks for the two messages without an order number, `no-number` and `phone-number`. Then undo the change with `git checkout lesson3.py`.

    **What you will see:** in our three runs of these two messages, and in one run of all ten, no reply to them said that no order was found. Each asked for the order number. In our run of all ten, every refund and every hand-over was the same as in run 2 of section 6, so Ana's request for a phone call was still not handed over.

    In our runs, two exact sentences in the instructions changed these replies, and the true sentence in the prompt in section 6 did not. But the model still decides what to say, although code knows that no order was looked up. So the lasting fix belongs in code, as section 6 said, and you undo this change.

3. Change one rule, and run the ten messages again. In `shop/rules.md`, change the return fee in rule 4 from £3 to £4. Run `python lesson3.py`, and compare the proposal lines with step 1. Then undo the change with `git checkout shop/rules.md`.

    **What you will see:** in our two runs with the £4 fee, every proposal for a change of mind was £1.00 lower. The block for `typo` showed `Proposal £5.40 -> approval list` instead of £6.40. The others were £6.63 for Ana's mug (`format`), £8.00 for Eve's plate (`long-angry`), £4.99 for Cara's socks (`quoted`) and £5.40 for Ben's book in `two-orders`. The proposal for Cara's faulty socks (`mixed`) stayed at £8.99, because rule 7 has no return fee.

    You changed no code and no sentence of your own instructions, only the shop's data. In our runs, the model used the new fee only where rule 4 applies.

## Key takeaways

- A model knows what it learned in training and what is in the request. Ground its answer: code fetches the customer's orders, the shop's rules and today's date, and puts them into the request. The model only reads them.
- Put what is the same for every message into the instructions, and what changes into the prompt. Give the second call the whole customer message, not only the fields of the first call.
- Explain a rule that a model could read in another way, then measure the sentence: in our runs, the one on rule 12 showed no effect. When a reply is wrong, revise one sentence, run the same messages again, and compare: a revision may change nothing.
- Define the hand-over exactly, with fixed reasons, and say which case is not a reason. When replies are sent automatically, a case reaches a person only when the model hands it over or a call fails.
- When code already knows the answer, code should decide: here the fixed reply, the approval line, and no refund on a hand-over. An answer can match the expected result while its reply tells the customer something false.

## Next

The replies already go out. Most of the ten answers matched what the shop's owner expects. But some replies told the customer something false, and the model did not hand over every case that the shop's owner wanted a person to see. And you have read only the replies to ten messages, from two runs. The help desk stays as it is for now: before you change it, you need a way to measure it.

**So how often is the help desk right, and where does it fail?** That is Lesson 4, Testing a feature that varies.

## Sources

- Claude API: [Reduce hallucinations](https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/reduce-hallucinations) · [Prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices). Both pages were read on 18 December 2026
- Our own runs of [`lesson3.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/lesson3.py) on 18 December 2026: `claude-agent-sdk` 0.2.194 with its own Claude Code 2.1.347, Claude Haiku 5.5 (`claude-haiku-5-5`), a Claude Code login. The bundled Claude Code version was read from the SDK package. The success rules were written before the runs. The runs: two of the first ten messages with the help desk as it is, and one more with `python lesson3.py` (the third run); one without the orders in the prompt; three of the messages `no-number` and `phone-number` with the added sentence in the prompt; three of the same two messages, and one of all ten, with the two added lines of Try it step 2; and two with the return fee in rule 4 changed to £4. At the time of these runs the file was named `stage3.py`, and the line that `route()` adds did not yet include the amount, so our printed output shows the earlier line; no answer of the model depends on either
- Our own runs for the sentence on rule 12, on 27 December 2026, with Claude Haiku 5.5 (`claude-haiku-5-5`): Lesson 3's help desk on all 30 test messages, five runs with the sentence and five without it, in alternating order, with the answers compared by [`evaluate.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/evaluate.py). The success rule was written before the runs. The scores of the ten runs are in the example's README, under [Lesson 3 results](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/README.md#lesson-3-results).
