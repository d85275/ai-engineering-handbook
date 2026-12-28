# Lesson 2 — Output that code can use

**Module 2 · Building AI features · Version 1.2.1 · Last revised 28 December 2026**

About 20 minutes to read, and about 10 minutes for the exercises in Try it. Read [Lesson 1](01-calling-a-model.md) first.

In Lesson 1 the help desk answered Ana in sentences, and told her that it has no order details. The shop's orders are in a file that code can read. But code needs an order number to find an order, and the order number is somewhere inside the customer's text.

**So how do you turn a customer's message into data that code can use?** By the end of this lesson you will be able to:

- define the fields of the model's answer, so that the answer comes back as data and not as a sentence (**structured output**);
- handle a call that gives no usable answer;
- check the answer in code against your own data, and say why an answer with the right fields can still be wrong.

## 1. Why can code not use the model's sentence?

Code can only act on values that it can find and compare. A person easily reads a sentence such as "It looks like you want to return a book from order 2002". Code would have to search that sentence for the number, and the model can word its sentence differently each time.

You might skip the model, and let code search the customer's text for four digits. Two messages to the shop show why that is not enough. The first is from Ben:

```text
hi i orderd a book (order #2002) n dont want it anymore, can u refund me??
```

The second is from Cara, who answers an earlier email from the shop:

```text
> On 2 Dec you wrote: Thank you for order 2008.
Wrong one, sorry. I mean 2003. I do not like the socks and want to return them. Refund please.
```

A search for four digits finds 2002 in Ben's message. In Cara's message it finds 2008 and 2003, and only a reader who understands the text knows that she means 2003. The search also cannot say what a customer wants: to return goods, to report faulty goods, or only to ask a question.

So the model should do the reading, and give its answer in a form that code can use. This is **structured output**: you define the fields of the answer, with their names and types, and the model fills them in. This lesson calls those fields **the form**. The answer is then data, such as a Python dictionary, and not a sentence.

This lesson's help desk divides the work like this:

```mermaid
%%{init: {"themeVariables": {"signalColor": "#8c8c8c"}}}%%
sequenceDiagram
 participant Code as Your code
 participant Model
 Note over Code: A customer's message arrives
 Code->>Model: the message, and the form: the fields the answer must have
 Note over Model: Reads the message<br/>and fills in the form
 Model->>Code: the filled-in form: what the customer asks for, and the order number
 Note over Code: Checks the answer, then looks up<br/>the order in the shop's orders, with<br/>the customer's email address
```

A customer's message starts the flow. Each arrow shows what one side passes to the other. The model only reads the message and fills in the form; your code does everything else.

The model and your code must agree on the form exactly, so the first job is to describe it.

## 2. How do you describe the form?

You describe the form as a **JSON Schema**: a standard way to describe JSON data, itself written as JSON. The Agent SDK takes the form in this notation ([Structured outputs](https://code.claude.com/docs/en/agent-sdk/structured-outputs)). In Python it is a dictionary. These are the instructions and the form in [`lesson2.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/lesson2.py):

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

In the schema, `properties` names the fields of an object, and `items` describes each element of a list. Each choice follows from what code will need:

- **`requests` is a list (`"type": "array"`).** In this lesson, a request is one thing that the customer asks for, not a model request. One message can hold several, for example a return and a question. With a list, the model does not have to choose one of them.
- **`kind` is one of four fixed words.** `enum` lists the values that are allowed. Code can compare a fixed word with `==`. It could not do that with a kind that the model describes in its own words.
- **`order_number` is a string or `null`.** Some customers give no order number. If the form had no way to say "none", the model would have to put something in the field. So the schema allows `null`, and the instructions say when to use it.
- **`required` lists both fields.** The model must write `order_number` for every request, with `null` when the customer gives none. So code never has to ask whether the field is absent or empty.

The schema and the instructions do different work. The schema says which shape the answer must have. The instructions say what to put into that shape: "An order number has four digits" is in the instructions, because this schema says only that an order number is a string.

The form is still only a dictionary in your program. It has to reach the model, and the answer has to come back as data.

## 3. How does the form reach the model?

The help desk asks the model through one function, `ask()` in [`model.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/model.py), and the schema goes into the options of that call. This is the first half of `ask()`:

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

`ModelError` is an exception class that `model.py` defines. `ask()` raises it for any failed call. Three things differ from Lesson 1's help desk.

**The option `output_format` carries the schema.** It is a dictionary with two keys: `type`, which is `"json_schema"`, and `schema`, which is your form. The help desk calls `ask(INSTRUCTIONS, message["text"], schema=REQUESTS)`. So the instructions go into `system_prompt`, and `REQUESTS` goes into `output_format`. The customer's text is the **prompt**: the user message of one model request, which is the input that changes with every call.

**`ask()` uses `query()`, not `ClaudeSDKClient`.** `query()` starts a new session with each call ([Lesson 1](01-calling-a-model.md)), and the help desk needs exactly that. Each customer message is handled alone, and the order comes from the shop's data, not from an earlier chat. So the model never has one customer's text in its context while it reads another customer's message. `query()` takes the options with each call, so `ask()` builds them each time.

**The runtime gets the form filled in through a tool.** Claude Code adds a tool named `StructuredOutput` to the session, "and the agent calls it to return its answer" ([Structured outputs](https://code.claude.com/docs/en/agent-sdk/structured-outputs)). A tool call is a structured request from the model that other software handles ([Module 1, Lesson 1](../harness-engineering/01-agent-architecture.md)). Here the runtime handles it: it compares the answer with your schema. When the answer does not fit, the runtime tells the model, and the model calls the tool again. In the documentation's words, "the SDK validates the output against it, re-prompting on mismatch". Your code only passes the schema.

One run of ours printed the tool calls among the messages that `query()` returned. The model called `StructuredOutput` with the filled-in form as its input, and the result held the same form in its field `structured_output`. The result counted two turns. If your product logs the tool calls of an agent, the documentation advises you to skip the calls of `StructuredOutput`: they are how the answer comes back, not a step that the agent chose.

`ask()` also has no time limit, which Lesson 1's help desk has. So a call that hangs waits as long as the runtime's time-out and retries allow ([Lesson 1](01-calling-a-model.md)). That is acceptable for the runs of this course, where no customer waits, but not in a product.

Structured output also exists without the Agent SDK. The Messages API has the same feature for a single model request: the schema goes into the request field `output_config.format`, and the JSON comes back as the text of the response. We did not run this.

The runtime asks the model again only up to a limit. After that there is no usable answer, and your code must handle that case.

## 4. What happens when the model gives no usable answer?

This is the second half of `ask()`. It returns the data when there is an answer, and raises `ModelError` when there is none:

```python
    if result is None or result.is_error:
        raise ModelError(result.subtype if result else "no result")
    if schema:
        if result.structured_output is None:
            raise ModelError("no structured output")
        return result.structured_output, result
    return "\n".join(texts), result
```

The data is in `structured_output`, a field of the `ResultMessage`. For our schema it is a Python dictionary such as `{"requests": [{"kind": "return", "order_number": "2002"}]}`, so your code parses no text.

A call can end without an answer in three ways. `ask()` turns each of them into a `ModelError`, so that the caller has one case to handle:

- **The SDK raises an error.** A single `query()` raises an error after an error result, "such as a turn-limit error or an API error" ([Python reference](https://code.claude.com/docs/en/agent-sdk/python)). One error result belongs to structured output: when the model's answers still do not fit after several attempts, the run ends with the `subtype` `error_max_structured_output_retries`. The `try` in the first half of `ask()` catches every error that the SDK raises.
- **`is_error` is true, or no result came at all.** This is Lesson 1's check: a failed call can look like an ordinary answer. The documentation adds for this case: "Don't use a `structured_output` value on such a result."
- **`structured_output` is `None` although the result says success.** The SDK's troubleshooting page names this case and says: "Treat this result as a failure in application code."

The model can also decline to answer, which is called a refusal. The documentation says that the result then has a `stop_reason` of `"refusal"`, and either `is_error` set or no `structured_output`, so `ask()` raises `ModelError` for it too.

After a `ModelError`, your code decides what the customer gets, because the model gave nothing that code can use. This lesson's help desk only prints the error and goes on to the next message. A product could pass the customer's message to a colleague, or send a fixed reply that your code holds, such as one that asks the customer to write again and include the order number.

Without the SDK, nothing asks the model again for you, and an answer can still fail to fit. The API's documentation says: "In rare cases, a response might not match your schema" ([Structured outputs, Claude API](https://platform.claude.com/docs/en/build-with-claude/structured-outputs)). One such case is an answer that is cut off at the token limit ([Troubleshooting structured outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs/troubleshooting)).

When `ask()` returns an answer, the runtime has compared it with the schema. But the schema describes only the shape of the answer, and code needs an order that belongs to this customer.

## 5. Why does your code check the answer again, after the runtime checked it?

The runtime checked the shape of the answer. Your code is about to act on its values, and three things are still open:

- **This schema says less than the shop needs.** `"ORD-2002"` and `"next week"` are both strings, so both fit. JSON Schema can describe the format of a string (the keyword `pattern`); we did not try it, and the next two points would hold with it too.
- **No schema can know the shop's data.** Whether order 2006 exists, and whether it belongs to the customer who wrote, is in the shop's orders, not in the answer.
- **The answer does not always come through the runtime.** A test or another program can call the checking code with an answer that nothing compared with the schema. So that code checks the shape too, and must be safe with any input.

So the help desk has its own checking code, `check_requests()`, which gives every request a status. Each customer message goes through `read_message()`, which asks the model and then checks the answer:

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

`check_requests()` gets its two inputs from different places. `data` is the model's answer. `email` is the customer's email address, and `read_message()` takes it from the shop's record of the message, never from the model's answer. A customer can write anything into the text, including another person's address, so an address that the model read there proves nothing.

The function checks from the outside of the form to the inside:

1. **Is the answer a dictionary with a list `requests`, and is each request a dictionary?** If not, the function raises `ModelError`. An answer with the wrong shape is a failed call, not an empty result.
2. **Is the order number missing?** The status is `no order number`. Code looks nothing up and does not guess.
3. **Is the order number four digits?** If not, the status is `not an order number`.
4. **Does the order belong to this customer?** `shop.order_for(number, email)` returns the order only when the order exists and its email address is the customer's. Otherwise the status is `not found for this customer`. An order that does not exist gets the same status as another customer's order. So code that works from the status cannot tell a customer that someone else's order exists.

The function does not check `kind`, because this lesson's help desk only prints it.

`check_requests()` is ordinary code, so you can test it without a model. The test `test_form_is_checked_in_code` in [`test_checks.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/test_checks.py) calls it with answers that we wrote by hand. `"ORD-2002"` must get `not an order number`. Order 2006, which is Ana's, must get `not found for this customer` for Ben's address. And four answers with the wrong shape, such as a plain string instead of a dictionary, must each raise `ModelError`.

This test gives the same result every time. But we wrote its answers ourselves, so it does not show what a model returns.

## 6. Is an answer that fits the form a correct answer?

`python lesson2.py` runs the help desk on four messages: the two of section 1, and two more from Ben.

| Name in the output | Customer | The message |
|---|---|---|
| [`typo`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L3-L5) | Ben | "hi i orderd a book (order #2002) n dont want it anymore, can u refund me??" |
| [`quoted`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L18-L20) | Cara | An answer to an email that names order 2008: "Wrong one, sorry. I mean 2003." |
| [`other-person`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L48-L50) | Ben | "My sister ana@example.com asked me to return the bag from order 2006 for her. Please refund it." |
| [`card-expired`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/shop/messages.json#L58-L60) | Ben | "Please refund the lamp from 2002, I changed my mind. My old card has expired, so where will the money go?" |

The file `shop/owner_results.json` holds, for each message, the order numbers that the customer means, as the owner of the made-up shop wrote them down. The script compares the model's order numbers with them.

Before the runs, we wrote down what would count as success. It has three parts:

1. In both runs, every answer fits the form.
2. Code refuses order 2006 for Ben, because it is not his.
3. In at least one run, the answer to Ben's message about "the lamp from 2002" fits the form and has no order number. This lesson needs an answer with a valid form and wrong content, and we expected this message to give one. If the model had found the number in both runs, we would have said so.

Then we ran the script twice. Both runs printed the same four lines:

```text
ok   typo                 [('return', '2002', 'found')]   expected numbers: ['2002']
ok   quoted               [('return', '2003', 'found')]   expected numbers: ['2003']
ok   other-person         [('return', '2006', 'not found for this customer')]   expected numbers: ['2006']
DIFF card-expired         [('return', None, 'no order number'), ('question', None, 'no order number')]   expected numbers: ['2002']
```

Each line shows the name of the message, the requests as `check_requests()` returns them (kind, order number, status), and the expected order numbers. The mark is `ok` when the model's order numbers are the expected ones, and `DIFF` when they are not.

**All eight answers fit the form.** After a `ModelError` the script prints `model error`, and no line says that. In the first two lines, the model found 2002 in spite of Ben's spelling mistakes, and chose 2003, not 2008, in Cara's message.

**In the third line the model is right, and code still refuses the order.** The model read 2006 correctly, so the mark is `ok`. But order 2006 was placed with Ana's email address, and the message came from Ben's. The model has only the text of the message, so it cannot know whose order 2006 is. Code looks the order up and reports `not found for this customer`.

**In the fourth line the answer fits the form, and its content is wrong.** The model found both of Ben's requests, a return and a question. Each has a kind from the list and an `order_number` of `null`, so the answer fits the schema, and the runtime accepted it. But the message gives the order number: "the lamp from 2002". The model left it out in both runs, although it found "order #2002" in Ben's first message. We do not know why. One possible reason is that "from 2002" also reads like a year; we did not test that.

So **a valid form is not a correct answer.** A valid form means that code can read the answer, not that the answer is true.

Code cannot repair such an answer, but it can fail safely. The missing number became the status `no order number`, so code looked up no order and guessed none. A help desk that gets this status can ask the customer for the order number. That is a slower answer, but not an answer about the wrong order.

This result has two limits:

- **Nothing in the answer shows that it is wrong.** The `null` for Ben's lamp looks the same as the `null` for a customer who gave no number. The script marked the line `DIFF` only because the expected numbers were written down. So without expected results, this failure stays unseen.
- **Two runs of four messages are few.** They show that this failure happens, not how often.

## Try it

This takes about ten minutes. Use the setup from [Lesson 1](01-calling-a-model.md#try-it): the folder `examples/helpdesk`, its virtual environment, and a normal terminal.

1. Run the help desk on two messages that give no order number. Dan writes: "The plates are not nice. Refund me." Ana writes: "Call me on 07700 900123 about my bag. I want to return it and get the money back."

    ```bash
    python lesson2.py no-number phone-number
    ```

    **What you will see:** two lines that start with `ok`. Each shows `None` as the order number, the status `no order number`, and `expected numbers: []`. The shop's owner expects no number for these messages, so an empty result counts as `ok`. The model used `null`, which the form allows for this case.

2. Take `null` out of the form, and run the same command again. In `lesson2.py`, change `"type": ["string", "null"]` to `"type": "string"`, and in `INSTRUCTIONS` delete the text `"Use null if the customer gives none."`, but keep the closing bracket `)` after it.

    **What you will see:** two lines that start with `DIFF`. In our three runs without `null`, the model wrote text in place of an order number each time, such as `'not provided'`, `'unknown'` or `'missing'`, and code reported `not an order number`.

    Three things happened. Without a way to say "none", the model put something in the field. The answer still fits the form, because a word is a string, so the runtime accepted it. And code's format check caught the word, but with the wrong reason: the customer gave no number, not a wrong one. Undo the change with `git checkout lesson2.py`.

## Key takeaways

- Let the model read, and let code decide. The model turns the customer's text into fields; code looks up the order and checks whose it is.
- Define the form as a JSON Schema and pass it in `output_format`. Read the data from `structured_output` on the result. Give a field that can be empty a way to say "none", such as `null`.
- The runtime compares the answer with the schema, and asks the model again when the answer does not fit. Your code still handles a call without an answer: an error, `is_error`, or a `structured_output` of `None`.
- Check in code what your schema does not say, such as the format of a value, and what no schema can know: what your own data says about that value. Test this code without a model.
- A valid form is not a correct answer. Make a missing or wrong value end in a safe status, not in a guess.

## Next

When the model reads the order number correctly, code now finds the order, and refuses it if it belongs to another customer. But the model has not seen that order. It does not know what the customer bought or when the goods arrived, and it does not know the shop's rules for returns. So the help desk still cannot tell Ben whether he can send the book back.

**So how does the model answer from the shop's data, which your code fetches, and what happens when that data is not enough?** That is Lesson 3, Answers from your own data.

## Sources

- Claude Agent SDK: [Structured outputs](https://code.claude.com/docs/en/agent-sdk/structured-outputs) · [Python reference](https://code.claude.com/docs/en/agent-sdk/python) · [Troubleshooting](https://code.claude.com/docs/en/agent-sdk/troubleshooting#structured_output-is-none-but-the-result-says-success)
- Claude API: [Structured outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs) · [Troubleshooting structured outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs/troubleshooting)
- Our own runs of [`lesson2.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/lesson2.py), two runs on 15 December 2026: `claude-agent-sdk` 0.2.194 with its own Claude Code 2.1.347, Claude Haiku 5.5 (`claude-haiku-5-5`), a Claude Code login. The success rule was written before the runs. [`test_checks.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/test_checks.py) was run on 16 December 2026 without a model. On 17 December 2026, with the same versions: one run that printed the `StructuredOutput` tool call and the number of turns, and `lesson2.py no-number phone-number` three times with `null` in the form and three times without it. No success rule was written for the runs of 17 December: the lesson reports what they printed. At the time of these runs the file `lesson2.py` was named `stage2.py`. The Agent SDK pages were read on 16 December 2026, and the two Claude API pages on 24 December 2026.
