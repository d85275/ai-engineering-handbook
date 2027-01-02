# Lesson 2 — Output that code can use

**Module 2 · Building AI features · Version 1.3.0 · Last revised 31 December 2026**

About 20 minutes to read, and about 10 minutes for the exercises in Try it. Read [Lesson 1](01-calling-a-model.md) first.

In Lesson 1 the help desk answered Ana in sentences, and told her that it has no order details. The shop's orders are in a file that code can read. But code needs an order number to find an order, and the order number is somewhere inside the customer's text.

**So how do you turn a customer's message into data that code can use?** By the end of this lesson you will be able to:

- use **structured output**: define the fields of the model's answer, so that the answer comes back as data and not as a sentence;
- handle a call that ends without data that fits your fields, also when the result says success;
- check the answer in code against your own data (here, the shop's orders), and say why an answer with the right fields can still be wrong.

## 1. Why can code not use the model's sentence?

Code can only act on values that it can find and compare. A person easily reads a sentence such as "It looks like you want to return a book from order 2002". Code would have to search that sentence for the number, and the model can word its sentence differently each time.

The shop's order numbers have four digits. You might skip the model, and let code search the customer's text for four digits. Two messages to the shop show where that works and where it does not. The first is from Ben:

```text
hi i orderd a book (order #2002) n dont want it anymore, can u refund me??
```

The second is from Cara, who answers an earlier email from the shop:

```text
> On 2 Dec you wrote: Thank you for order 2008.
Wrong one, sorry. I mean 2003. I do not like the socks and want to return them. Refund please.
```

A search for four digits finds 2002 in Ben's message. In Cara's message it finds 2008 and 2003, and only a reader who understands the text knows that she means 2003. The search also cannot say what a customer wants: to return goods, to report faulty goods, or only to ask a question.

So the model should do the reading, and give its answer in a form that code can use. This is **structured output**: you define the fields of the answer, with their names and types, and the model fills them in. This lesson calls those fields **the form**.

This lesson's help desk divides the work like this:

```mermaid
%%{init: {"themeVariables": {"signalColor": "#8c8c8c"}}}%%
sequenceDiagram
 participant Code as Your code
 participant Model
 Note over Code: A customer's message arrives,<br/>with the address it was sent from
 Code->>Model: the instructions, the message, and the form: the fields the answer must have
 Note over Model: Reads the message<br/>and fills in the form
 Model->>Code: the filled-in form: each request, with its kind and its order number
 Note over Code: Checks the answer, then looks up the order<br/>and checks that it belongs to the address<br/>that the message came from
```

The model only reads the message and fills in the form; your code does everything else. The runtime of Lesson 1 sits between the two and is left out here.

The model and your code must agree on the form exactly, so the first job is to describe it.

## 2. How do you describe the form?

You describe the form as a **JSON Schema**: a standard way to describe JSON data, itself written as JSON. The Agent SDK takes the form in this notation ([Structured outputs](https://code.claude.com/docs/en/agent-sdk/structured-outputs)). These are the instructions and the form in [`lesson2.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/lesson2.py):

```python
INSTRUCTIONS = ("Read the message from a customer of an online shop. List each request, "
                "with its kind and its order number. An order number has four digits. "
                "Use null if the customer gives none.")

REQUESTS = {
    "type": "object",
    "properties": {
        "requests": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "kind": {"type": "string", "enum": ["return", "faulty", "question", "other"]},
                    "order_number": {"type": ["string", "null"]},
                },
                "required": ["kind", "order_number"],
            },
        }
    },
    "required": ["requests"],
}
```

`REQUESTS` is the form, written down as a schema: from here on, "the form" and "the schema" mean the same thing. In the schema, `properties` names the fields of an object, and `items` describes each element of a list.

- **`requests` is a list (`"type": "array"`).** In this lesson, a request is one thing that the customer asks for, not a model request. One message can hold several, for example a return and a question. With a list, the model does not have to choose one of them.
- **`kind` is one of four fixed words.** `faulty` is for goods that are broken, and `other` is for a request that fits none of the other three. `enum` lists the values that are allowed. Code can compare a fixed word with `==`. It could not do that with a kind that the model describes in its own words.
- **`order_number` is a string or `null`.** Some customers give no order number. If the form had no way to say "none", the model would have to put something in the field. So the schema allows `null`, and the instructions say when to use it. It is a string, not a number, because code looks it up as the name of an order and never counts with it.
- **The inner `required` lists both fields of a request** (the outer one says that `requests` itself must be there). The model must write `order_number` for every request, with `null` when the customer gives none. So code never has to ask whether the field is absent or empty.

The schema says which shape the answer must have. The model reads the schema too, so the names of the fields and of the `enum` values also guide it; a schema can carry a `description` for each field, which we did not use. The instructions say what to put into that shape: "An order number has four digits" is in the instructions, because this schema says only that an order number is a string.

The form is still only a dictionary in your program. It has to reach the model, and the answer has to come back as data.

## 3. How does the form reach the model?

The help desk asks the model through one function, `ask()` in [`model.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/model.py), and the schema goes into the options of that call. `MODEL` is set at the top of `model.py`, to the same model as in Lesson 1. This is the first half of `ask()`:

```python
async def ask(instructions, prompt, schema=None, model=MODEL):
    """Ask the model once. Each call is a new session, with no earlier messages.

    From Lesson 2 on, the help desk asks the model through this function, so
    the options that keep most of your Claude Code setup out are set in one place.

    instructions: the system prompt. It tells the model its job, and it is
        the same for every message that the help desk handles.
    prompt: the user message of this request: the input that the model does
        its job on. It changes with every call. In Lesson 2's help desk it is
        the customer's message.
    schema: a JSON Schema. With a schema, the answer is a dict that fits it.
        Without one, the answer is the model's text.

    Returns (answer, result). result is the SDK's ResultMessage, which holds
    the token counts. Raises ModelError when there is no usable answer.
    """
    options = ClaudeAgentOptions(
        model=model, system_prompt=instructions, tools=[], setting_sources=[],
        strict_mcp_config=True,
        env={"CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1"},
        output_format={"type": "json_schema", "schema": schema} if schema else None,
    )
    texts, result = [], None
    try:
        async for message in query(prompt=prompt, options=options):
            if isinstance(message, AssistantMessage):
                texts += [b.text for b in message.content if isinstance(b, TextBlock)]
            if isinstance(message, ResultMessage):
                result = message
    except Exception as e:  # the SDK raises after an error result; report it the same way
        raise ModelError(f"{type(e).__name__}: {e}") from e
```

`ModelError` is an exception class that `model.py` defines. It means "no usable answer", not "a wrong answer".

Three things differ from Lesson 1's help desk in how the answer is requested. Two more follow below: there is no `max_turns`, and no time limit.

**The option `output_format` carries the schema.** The help desk calls `ask(INSTRUCTIONS, message["text"], schema=REQUESTS)`. Each test message is a dictionary in `shop/messages.json` with an `id`, the `email` address that the message was sent from, and the `text`. The customer's text goes into `prompt`: the SDK's name for the user message of this call, the input that changes with every call. This course calls that input the **prompt**. Elsewhere you will also see "prompt" used for everything that the model is given, the instructions included.

**`ask()` uses `query()`, not `ClaudeSDKClient`.** `query()` starts a new session with each call ([Lesson 1](01-calling-a-model.md)), and the help desk needs exactly that. Each customer message is handled alone, and the order comes from the shop's data, not from an earlier chat. With one shared session, one customer's text would be in the model's context while it reads another customer's message. A new session for each call prevents that.

**The model fills in the form by calling a tool that the runtime adds.** Claude Code adds a tool named `StructuredOutput` to the session, and the model calls it to return its answer ([Structured outputs](https://code.claude.com/docs/en/agent-sdk/structured-outputs)). `tools=[]` removes only Claude Code's built-in tools; the runtime adds `StructuredOutput` itself when `output_format` is set. A tool call is what Module 1, Lesson 1 called a tool request: a structured request from the model that other software handles ([Module 1, Lesson 1](../harness-engineering/01-agent-architecture.md)). Here the runtime handles it: it compares the answer with your schema. When the answer does not fit, the runtime tells the model, and the model calls the tool again. Your code only passes the schema.

In one run of ours, the result counted two turns for this one answer. Lesson 1's help desk sets `max_turns=1`; `ask()` sets no turn limit.

Lesson 1's help desk has a time limit. `ask()` has none. So a call that gets no response waits as long as the runtime's time-out and retries allow ([Lesson 1](01-calling-a-model.md)). That is acceptable for the runs of this course, where no customer waits, but not in a product. In a product, wrap the call in a time limit as Lesson 1's help desk does.

If your product calls the API directly, without the Agent SDK, the Messages API has a feature of the same name for a single model request: the schema goes into the request field `output_config.format`, and the JSON comes back as the text of the response. It works differently: the API compiles the schema into a grammar before the model runs, so that the model generates only text that fits the schema, and nothing is compared and asked again afterwards. We did not run this.

The runtime asks the model again only up to a limit. The documentation does not say how many times. After that there is no usable answer, and your code must handle that case.

## 4. What happens when the model gives no usable answer?

This is the second half of `ask()`:

```python
    if result is None or result.is_error:
        raise ModelError(result.subtype if result else "no result")
    if schema:
        if result.structured_output is None:
            raise ModelError("no structured output")
        return result.structured_output, result
    return "\n".join(texts), result
```

The data is in `structured_output`, a field of the `ResultMessage`. For our schema it is a Python dictionary such as `{"requests": [{"kind": "return", "order_number": "2002"}]}`, so your code does not have to parse any text. The text that the loop collected in `texts` is used only when there is no schema.

A call can end without an answer in three ways. `ask()` turns each of them into a `ModelError`, so that the caller has one case to handle:

- **The SDK raises an error.** When a run ends with an error result, "such as a turn-limit error or an API error", `query()` raises an exception ([Python reference](https://code.claude.com/docs/en/agent-sdk/python)). One error result belongs to structured output: when the model's answers still do not fit after several attempts, the run ends with the `subtype` `error_max_structured_output_retries`. The `try` in the first half of `ask()` catches every error that the SDK raises.
- **The SDK raises nothing, but `is_error` is true, or no result came at all.** The reference says that `query()` raises after an error result, but `ask()` checks the field too, so that it does not depend on that. This is Lesson 1's check of `is_error` on the result: a failed call can look like an ordinary answer.
- **`structured_output` is `None` although the result says success.** The SDK's troubleshooting page names this case and says: "Treat this result as a failure in application code."

A refusal, where the model declines to answer, is not a fourth way. The documentation says that the `ResultMessage` then has a field `stop_reason` with the value `"refusal"`, and either `is_error` set or no `structured_output`, so `ask()` raises `ModelError` for it too.

After a `ModelError`, your code decides what the customer gets. This lesson's help desk only prints the error and goes on to the next message. A product could pass the customer's message to a colleague, or send a fixed reply that your code holds, such as one that asks the customer to write again and include the order number.

When you call the Messages API yourself (section 3), nothing asks the model again for you, and in most cases nothing needs to: the API lets the model generate only text that fits the schema. An answer can still fail to fit, when the model refuses or when the answer is cut off at the token limit ([Troubleshooting structured outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs/troubleshooting)). The API's documentation says: "In rare cases, a response might not match your schema" ([Structured outputs, Claude API](https://platform.claude.com/docs/en/build-with-claude/structured-outputs)).

When `ask()` returns an answer, the runtime has compared it with the schema. But the schema describes only the shape of the answer, and code needs an order that belongs to this customer.

## 5. Why does your code check the answer again, after the runtime checked it?

Your code is about to act on the values of the answer, and three things are still not checked:

- **This schema says less than the shop needs.** `"ORD-2002"` and `"next week"` are both strings, so both fit. JSON Schema can also describe the format of a string, with the keyword `pattern`. We did not try it. Even with it, the next two points stay true.
- **No schema can know the shop's data.** Whether an order, say 2006, exists, and whether it belongs to the customer who wrote, is in the shop's orders, not in the answer.
- **The answer does not always come through the runtime.** A test or another program can call the checking code directly. Then nothing has compared the answer with the schema. So that code checks the shape too, and must be safe with any input.

So the help desk has its own checking code, `check_requests()`, which gives every request a status. It returns one tuple for each request: the kind, the order number and the status.

```python
def check_requests(data, email):
    """Check the model's answer in code. Every request gets a status; an answer that does not fit is an error."""
    if not isinstance(data, dict) or not isinstance(data.get("requests"), list):
        raise ModelError("the answer does not fit the form")
    found = []
    for request in data["requests"]:
        if not isinstance(request, dict):
            raise ModelError("a request does not fit the form")
        number = request.get("order_number")
        if number is None:
            found.append((request.get("kind"), None, "no order number"))
        elif not (isinstance(number, str) and number.isdigit() and len(number) == 4):
            found.append((request.get("kind"), number, "not an order number"))
        elif shop.order_for(number, email) is None:
            found.append((request.get("kind"), number, "not found for this customer"))
        else:
            found.append((request.get("kind"), number, "found"))
    return found


async def read_message(message):
    data, _ = await ask(INSTRUCTIONS, message["text"], schema=REQUESTS)
    return check_requests(data, message["email"])
```

`email` is the address that the message was sent from, which the shop stores with each message (in a product, the sender of the email or the account that is logged in). `read_message()` takes it from there, never from the model's answer. A customer can write anything into the text, including another person's address, so an address that the model read there proves nothing.

An answer with the wrong shape is a failed call, not an empty result, so the function raises `ModelError` for it.

`shop` is the module `shop.py`, which reads the shop's orders. `shop.order_for(number, email)` returns the order only when the order exists and its email address is the customer's; only then is the status `found`. An order that does not exist gets the same status as another customer's order. So a reply that is built from the status never reveals that a number belongs to another customer's order.

One field is left unchecked: `kind`. This lesson's help desk only prints it, so a wrong kind can do no harm yet.

Many Python teams write the form as a Pydantic class, which produces the schema and also checks the answer's shape; your own data still needs your own check.

`check_requests()` is ordinary code, so you can test it without a model. Run the tests with `python test_checks.py`; the file also holds tests of later lessons. The test `test_form_is_checked_in_code` in [`test_checks.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/test_checks.py) calls it with answers that we wrote by hand.

This test gives the same result every time. But we wrote its answers ourselves, so it does not show what a model returns.

## 6. Is an answer that fits the form a correct answer?

`python lesson2.py` runs the help desk on four messages: the two of section 1, and two more from Ben. One is about an order that is not his. In the other, we expected the model to miss the order number.

| Id of the message (the name in the output) | Customer | The message |
|---|---|---|
| [`typo`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L3-L5) | Ben | "hi i orderd a book (order #2002) n dont want it anymore, can u refund me??" |
| [`quoted`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L18-L20) | Cara | A reply to an email from the shop that names order 2008: "Wrong one, sorry. I mean 2003. I do not like the socks and want to return them. Refund please." |
| [`other-person`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L48-L50) | Ben | "My sister ana@example.com asked me to return the bag from order 2006 for her. Please refund it." |
| [`card-expired`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L58-L60) | Ben | "Please refund the lamp from 2002, I changed my mind. My old card has expired, so where will the money go?" |

The names come from the full test set and say what each message tests there. The file `shop/owner_results.json` holds, for each message, the order numbers that the customer means (the field `order_numbers`), as the owner of the made-up shop wrote them down. The script compares the model's order numbers with the owner's. Ben's order 2002 holds a book and a lamp, so his message about the book and his message about the lamp both name the right order.

We planned two runs. Before them, we wrote down a rule: what the runs must show for this section to make its point. With the rule written first, we could not fit it to the result afterwards. The rule has three parts:

1. In both runs, every answer fits the form.
2. Code refuses order 2006 for Ben (status `not found for this customer`), because the order is not his.
3. In at least one run, the answer to Ben's message about "the lamp from 2002" fits the form and has no order number.

Then we ran the script twice, because a model's answer can change from one run to the next. Both runs printed the same four lines:

```text
ok   typo                 [('return', '2002', 'found')]   expected numbers: ['2002']
ok   quoted               [('return', '2003', 'found')]   expected numbers: ['2003']
ok   other-person         [('return', '2006', 'not found for this customer')]   expected numbers: ['2006']
DIFF card-expired         [('return', None, 'no order number'), ('question', None, 'no order number')]   expected numbers: ['2002']
```

The mark is `ok` when the model's order numbers are the expected ones, and `DIFF` when they are not. The mark compares only the order numbers, not the status.

**All eight answers (four messages in each of two runs) fit the form.** After a `ModelError` the script prints `model error`, and no line says that.

**In the third line the model is right, and code still refuses the order.** The model read 2006 correctly, so the mark is `ok`. But order 2006 was placed with Ana's email address, and the message came from Ben's. The model has only the text of the message, so it cannot know whose order 2006 is. Ben's text even contains Ana's address. Code ignores it and uses the address that the message came from.

**In the fourth line the answer fits the form, and its content is wrong.** The model found both of Ben's requests, a return and a question. Each has a kind from the list and an `order_number` of `null`, so the answer fits the schema, and the runtime accepted it. But the message gives the order number: "the lamp from 2002". The model left it out in both runs, although it found "order #2002" in Ben's first message (`typo`). We do not know why. One possible reason is that "from 2002" also reads like a year; we did not test that.

So **a valid form is not a correct answer.** A valid form means that code can read the answer, not that the answer is true.

Code cannot repair such an answer, but it can stop without doing harm. The missing number became the status `no order number`, so code did not look up an order and did not guess one. A help desk that gets this status can ask the customer for the order number. The customer waits longer, but does not get an answer about the wrong order.

Two cautions about these runs:

- **Nothing in the answer shows that it is wrong.** The `null` for Ben's lamp looks the same as the `null` for a customer who gave no number. The script marked the line `DIFF` only because the expected numbers were written down. So without expected results, this failure stays unseen.
- **Two runs of four messages are few.** They show that this failure happens, not how often.

## Try it

Use the setup from [Lesson 1](01-calling-a-model.md#try-it): the folder `examples/helpdesk`, its virtual environment, and a normal terminal.

1. Run the help desk on two messages that give no order number. Dan writes: "The plates are not nice. Refund me." Ana writes: "Call me on 07700 900123 about my bag. I want to return it and get the money back." Ana's message has a phone number, whose digits are not an order number.

    ```bash
    python lesson2.py no-number phone-number
    ```

    **What you will see:** two lines that start with `ok`. Each shows `None` as the order number, the status `no order number`, and `expected numbers: []`. (If the model lists two requests for Ana, a return and a call, that is still the expected result.) The shop's owner expects no number for these messages, so an empty result counts as `ok`. The model used `null`, which the form allows for this case.

2. Take `null` out of the form, and run the same command again. In `lesson2.py`, change `"type": ["string", "null"]` to `"type": "string"`, and in `INSTRUCTIONS` delete the text `"Use null if the customer gives none."`, but keep the closing bracket `)` after it.

    **What you will see:** two lines that start with `DIFF`. In our three runs without `null`, the model wrote text in place of an order number each time, such as `'not provided'`, `'unknown'` or `'missing'`, and code reported `not an order number`. The word that the model writes may differ in your run. The script counts the word as an order number from the model, and the owner expects none, so the mark is `DIFF`.

    Code's format check caught the word, but with the wrong reason: the customer gave no number, not a wrong one. Undo the change with `git checkout lesson2.py`.

## Key takeaways

- Let the model read, and let code decide. The model turns the customer's text into fields; code looks up the order and checks whose it is.
- Define the form as a JSON Schema and pass it in `output_format`. Read the data from `structured_output` on the result. Give a field that can be empty a way to say "none", such as `null`.
- The runtime compares the answer with the schema, and asks the model again when the answer does not fit. Your code still handles a call without an answer: an error, `is_error`, or a `structured_output` of `None`.
- Check in code what your schema does not say, such as the format of a value, and what no schema can know: what your own data says about that value. Test this code without a model.
- A valid form is not a correct answer. Make a missing or wrong value end in a safe status, not in a guess.

## Next

The model has not seen the order that code found. It does not know what the customer bought or when the goods arrived, and it does not know the shop's rules for returns. So the help desk still cannot tell Ben whether he can send the book back.

**So how does the model answer from the shop's data, which your code fetches, and what happens when that data is not enough?** That is Lesson 3, Answers from your own data.

## Sources

- Claude Agent SDK: [Structured outputs](https://code.claude.com/docs/en/agent-sdk/structured-outputs) · [Python reference](https://code.claude.com/docs/en/agent-sdk/python) · [Troubleshooting](https://code.claude.com/docs/en/agent-sdk/troubleshooting#structured_output-is-none-but-the-result-says-success)
- Claude API: [Structured outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs) · [Troubleshooting structured outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs/troubleshooting)
- Our own runs of [`lesson2.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/lesson2.py), two runs on 15 December 2026: `claude-agent-sdk` 0.2.194 with its own Claude Code 2.1.347, Claude Haiku 5.5 (`claude-haiku-5-5`), a Claude Code login. The success rule was written before the runs. [`test_checks.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/test_checks.py) was run on 16 December 2026 without a model. On 17 December 2026, with the same versions: one run that printed the `StructuredOutput` tool call and the number of turns, and `lesson2.py no-number phone-number` three times with `null` in the form and three times without it. No success rule was written for the runs of 17 December: the lesson reports what they printed. The Agent SDK pages were read on 16 December 2026, and the two Claude API pages on 24 December 2026 and again on 31 December 2026.
