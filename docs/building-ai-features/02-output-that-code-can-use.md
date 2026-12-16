# Lesson 2 — Output that code can use

**Module 2 · Building AI features · Version 1.0.0 · Last revised 16 December 2026**

About 20 minutes. Read [Lesson 1](01-calling-a-model.md) first.

In Lesson 1 the help desk answered Ana in sentences, and told her that it has no order details. The shop's orders are in a file that code can read. But code needs an order number to find an order, and the order number is somewhere inside the customer's text.

**So how do you turn a customer's message into data that code can use?** By the end of this lesson you will be able to define a form for the model's answer, check the answer in code, and handle an answer that is missing or wrong.

## 1. Why can code not use the model's sentence?

Code can only act on values that it can find and compare. A sentence such as "It looks like you want to return a book from order 2002" is easy for a person, but code would have to search that sentence for the number. And the model words its sentence differently each time.

You might skip the model and search the customer's text for four digits. Two of the shop's made-up messages show why that is not enough. The first is from Ben, about his order 2002, which holds a lamp and a book. The second is from Cara:

```text
hi i orderd a book (order #2002) n dont want it anymore, can u refund me??
```

```text
> On 2 Dec you wrote: Thank you for order 2008.
Wrong one, sorry. I mean 2003. I do not like the socks and want to return them. Refund please.
```

A search for four digits finds 2002 in the first message. In the second message it finds 2008 and 2003, and only a reader who understands the text knows that the customer means 2003. The search also cannot say what the customer wants: to return goods, to report faulty goods, or only to ask a question.

So the model should do the reading, and give its answer in a form that code can use. This is **structured output**: you define the fields of the answer, with their names and types, and the model fills them in. The answer is then data, such as a Python dictionary, and not a sentence.

Stage 2 of the help desk divides the work like this:

```mermaid
flowchart LR
 T["Customer's message"] -->|text| M["Model: fills in the form"]
 M -->|"each request: its kind and its order number"| C["Code: checks the answer"]
 C -->|"order number and the customer's email address"| S["The shop's orders"]
```

A customer's message starts the flow. Each arrow shows what one part passes to the next. The model only reads. Code decides whether an order exists and whether it belongs to this customer.

For that, the model and your code must agree on the form exactly. So the first job is to describe the form.

## 2. How do you describe the form?

You describe the form once, in a notation that both the runtime and your code can read. The Agent SDK takes a **JSON Schema**: a standard way to describe JSON data, itself written as JSON ([Structured outputs](https://code.claude.com/docs/en/agent-sdk/structured-outputs)). In Python it is a dictionary. This is the form in [`stage2.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/stage2.py), together with the instructions:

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

In the schema, `properties` names the fields of an object, and `items` describes each element of a list. Each line is a decision about what code will need:

- **`requests` is a list (`"type": "array"`).** One customer message can hold several requests, for example a return and a question. With a list, the model does not have to choose one of them.
- **`kind` is one of four fixed words.** `enum` lists the values that are allowed. Code can compare a fixed word with `==`. It could not do that with a kind that the model describes in its own words.
- **`order_number` is a string or `null`.** Some customers give no order number. If the form had no way to say "none", the model would have to put something in the field. So the schema allows `null`, and the instructions say when to use it.
- **`required` lists both fields.** The model must write `order_number` every time, also when its value is `null`. Code then never has to ask whether the field is absent or empty.

The schema and the instructions do different work. The schema says which shape the answer must have. The instructions say what to put into the shape: "An order number has four digits" is in the instructions, because the schema above only says "a string".

The form is still only a dictionary in your program. It has to reach the model, and the answer has to come back as data.

## 3. How does the form reach the model?

The schema goes into the options of the call. Stage 2 asks the model through one function, `ask()` in [`model.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/model.py). This is its first half:

```python
async def ask(instructions, prompt, schema=None, model=MODEL):
    """Ask once. Returns (answer, result). With a schema, the answer is a dict that fits it."""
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

`ModelError` is an exception class that `model.py` defines for any failed call. Three things are different from stage 1.

**The option `output_format` carries the schema.** The other options are the ones that Lesson 1 explained, except `max_turns`, which `ask()` does not set. `output_format` is a dictionary with two keys: `type`, which is `"json_schema"`, and `schema`, which is your form. Stage 2 calls `ask(INSTRUCTIONS, message["text"], schema=REQUESTS)`, so the instructions go into `system_prompt`, the customer's text is the prompt, and `REQUESTS` goes into `output_format`. `ask()` builds the options again for every customer message.

**`ask()` uses `query()`, not `ClaudeSDKClient`.** Lesson 1 kept a conversation in one session with `ClaudeSDKClient`. The function `query()` is the other way to ask: each call "starts fresh with no memory of previous interactions" unless you tell it to continue a session ([Python reference](https://code.claude.com/docs/en/agent-sdk/python)). Stage 2 wants exactly that. Each customer message is handled alone, and the order comes from the shop's data, not from an earlier chat. A new session for each message also means that the model does not get one customer's text while it reads another customer's message.

**The runtime gets the form filled in through a tool.** Claude Code adds a tool named `StructuredOutput` to the session, "and the agent calls it to return its answer" ([Structured outputs](https://code.claude.com/docs/en/agent-sdk/structured-outputs)). A tool call is a structured request from the model that other software handles ([Module 1, Lesson 1](../harness-engineering/01-agent-architecture.md)). Here the runtime handles it: it compares the answer with your schema. When the answer does not fit, the runtime tells the model, and the model calls the tool again. In the documentation's words, "the SDK validates the output against it, re-prompting on mismatch". Your code passes only the schema. The runtime adds the tool, does the comparing and asks again.

You will also meet structured output without the Agent SDK. The Messages API has the same feature for a single request: the schema goes into the request field `output_config.format`, and the JSON comes back as the text of the response. We did not run this.

The runtime asks again only up to a limit. After that, there is no usable answer, and your code must handle that case.

## 4. What happens when the model gives no usable answer?

The second half of `ask()` handles what is left after the runtime's attempts. In the usual case, it returns the data:

```python
    if result is None or result.is_error:
        raise ModelError(result.subtype if result else "no result")
    if schema:
        if result.structured_output is None:
            raise ModelError("no structured output")
        return result.structured_output, result
    return "\n".join(texts), result
```

The data is in `structured_output`, a field of the `ResultMessage`. For our schema it is a Python dictionary such as `{"requests": [{"kind": "return", "order_number": "2002"}]}`. Your code does not parse any text.

There are three ways to get no answer, and `ask()` turns each of them into the same error, `ModelError`, so that the caller has one case to handle:

- **The SDK raises an error.** A single `query()` raises an error after an error result, "such as a turn-limit error or an API error" ([Python reference](https://code.claude.com/docs/en/agent-sdk/python)). One such result belongs to this lesson: when the model's answers still do not fit after several attempts, the run ends with the `subtype` `error_max_structured_output_retries`. The `try` in the first half catches all of these, so this is the usual path.
- **`is_error` is true.** This is the check from Lesson 1, kept as a backstop: a failed call can look like an ordinary answer. The documentation adds for this case: "Don't use a `structured_output` value on such a result."
- **`structured_output` is `None` although the result says success.** The SDK's troubleshooting page names this case and says: "Treat this result as a failure in application code."

The model can also refuse the whole call: the result then has `is_error` set and a `stop_reason` of `"refusal"`, and `ask()` reports it as a `ModelError`, through one of the first two paths.

`ask()` sets no `max_turns`, because the runtime's own retry limit already ends the attempts. In a test on 16 December 2026, a run with `max_turns=1` gave the same answer.

Without the SDK, nothing asks again for you, and the limit is the same: the API's documentation says that "there are scenarios where the output might not match your schema", for example when the answer is cut off at the token limit ([Structured outputs, Claude API](https://platform.claude.com/docs/en/build-with-claude/structured-outputs#invalid-outputs)).

When `ask()` returns an answer, the runtime has compared it with the schema. But a shape is not enough for code, which needs an order of this customer.

## 5. Why does your code check the answer again, after the runtime checked it?

Because the schema describes a shape, and your code is about to act on a value. There are three reasons:

- **Our schema says less than the shop needs.** `"ORD-2002"` and `"next week"` are both strings, so both fit.
- **No schema can know the shop's data.** Whether order 2006 exists, and whether it belongs to the customer who wrote, is in the shop's orders, not in the answer.
- **The checking function is the last step before the lookup.** It should be safe with any input, also when a test or another program calls it without a model.

So stage 2 has its own checking code. It gives every request a status:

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
```

The function gets two inputs from two different places. `data` is the model's answer. `email` is the customer's email address, and stage 2 takes it from the shop's record of the message (`message["email"]`), never from the model's answer. This matters because a customer can write anything into the text, including another person's address.

The function then goes from the outside of the form to the inside:

1. **Is the answer a dictionary with a list `requests`?** If not, it raises `ModelError`. An answer with the wrong shape is a failed call, not an empty result.
2. **Is the order number missing?** The status is `no order number`. Code looks nothing up and does not guess.
3. **Is the order number four digits?** If not, the status is `not an order number`.
4. **Does the order belong to this customer?** `shop.order_for(number, email)` returns the order only when the order exists and its email address is the customer's. Otherwise the status is `not found for this customer`. An order that does not exist and an order of another customer get the same status.

The function checks what code will use: the list and the order numbers. It does not check `kind` again, because stage 2 only prints it.

You can test all of this without a model, because `check_requests` is ordinary code. The test `test_form_is_checked_in_code` in [`test_checks.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/test_checks.py) calls it with answers that we wrote by hand. `"ORD-2002"` must get `not an order number`. Order 2006, which is Ana's, must get `not found for this customer` for Ben's address. And four answers with the wrong shape must each raise `ModelError`: a dictionary without `requests`, a plain string, a `requests` field that is a string and not a list, and a list whose request is a string and not an object.

Such a test needs no model, so it gives the same result every time. But we wrote these answers ourselves. The open question is what a real model returns.

## 6. Is an answer that fits the form a correct answer?

No, and our runs show one case. Before the runs we wrote down what would count as success: every answer fits the form, code refuses the order of another customer, and, because the lesson wants to show such a case, at least one run shows an answer with a valid form and wrong content. Then we ran `python stage2.py` twice on 15 December 2026, with Claude Haiku 5.5 and `claude-agent-sdk` 0.2.194. The script reads four of the shop's messages. Both runs printed the same four lines:

```text
ok   typo                 [('return', '2002', 'found')]   expected numbers: ['2002']
ok   quoted               [('return', '2003', 'found')]   expected numbers: ['2003']
ok   other-person         [('return', '2006', 'not found for this customer')]   expected numbers: ['2006']
DIFF card-expired         [('return', None, 'no order number'), ('question', None, 'no order number')]   expected numbers: ['2002']
```

Each line shows the name of a message, the requests as `check_requests` returns them (kind, order number, status), and the order numbers that the shop's owner expects for this message, from the file `shop/owner_results.json`. The mark is `ok` when the model's order numbers are the expected ones, and `DIFF` when they are not.

**All eight answers fit the form.** No line says `model error`. The first two lines are the messages from section 1: the model found 2002 behind the spelling mistakes, and chose 2003, not 2008.

**The third line is a correct answer that code must still refuse.** Ben wrote: "My sister ana@example.com asked me to return the bag from order 2006 for her." The model read the number correctly, so the mark is `ok`. But order 2006 belongs to Ana's address, and the message came from Ben's. The model cannot know that. Code does, and it reports `not found for this customer`.

**The fourth line is a valid form with wrong content.** Ben wrote:

```text
Please refund the lamp from 2002, I changed my mind. My old card has expired, so where will the money go?
```

The model found both requests, a return and a question. Both have a kind from the list and an `order_number` of `null`, so the answer fits the schema, and the runtime accepted it. But the order number is in the text: "the lamp from 2002". The model left it out in both runs, although it found "order #2002" in the first message. The log does not show why. One possible reason is that "from 2002" also reads like a year; we did not test that.

This is the central point of the lesson: **a valid form is not a correct answer.** The schema, the runtime's check and `check_requests` can all pass while the content is wrong. A form guarantees that code can read the answer. It guarantees nothing about whether the answer is true.

What code can do is fail safely. The missing number became the status `no order number`. Code looked up no order and did not guess one. The worst result is a slower answer: the help desk can ask the customer for the order number. It does not answer about the wrong order.

One limit of this result: we saw the wrong content only because the owner's expected numbers were in a file, and the script compared. And two runs of four messages cannot tell you how often the model's content is wrong.

## Try it

This takes about five minutes. Use the setup from [Lesson 1](01-calling-a-model.md#try-it): the folder `examples/helpdesk`, its virtual environment, and a normal terminal.

1. Run `python stage2.py`. It calls `ask()` four times, once for each of the four messages.

    **What you will see:** four lines, like ours in section 6. Each starts with `ok` or `DIFF`.

    Check three things. No line should say `model error`: every answer fits the form. The line `other-person` should show `not found for this customer`: the model read the number, and code refused the order. Then look at `card-expired`. In our two runs it was `DIFF`, with `None` where the order number should be. If your run shows `ok` with `'2002'`, the model read this message correctly this time. The point stays the same: only the comparison with the expected numbers can tell you which of the two happened.

2. Run `python test_checks.py`. It makes no model request.

    **What you will see:** the line `All check tests passed.` The file also holds tests for later stages of the example; the test for this lesson is `test_form_is_checked_in_code`.

    This shows that the checking code reports an answer with the wrong shape, without waiting for a model to produce one.

3. Optional: start `python`, and call the checking code with a correct answer and the wrong customer:

    ```python
    from stage2 import check_requests
    check_requests({"requests": [{"kind": "return", "order_number": "2002"}]}, "dan@example.com")
    ```

    **What you will see:** `[('return', '2002', 'not found for this customer')]`. With `"ben@example.com"` the status is `found`.

    The answer is the same in both calls. Only the customer's email address differs, and it comes from your code, not from the model.

## Key takeaways

- Let the model read, and let code decide. The model turns the customer's text into fields; code looks up the order and checks whose it is.
- Define the form as a JSON Schema and pass it in `output_format`. Read the data from `structured_output` on the result. Give a field that can be empty a way to say "none", such as `null`.
- The runtime compares the answer with the schema and asks the model again when the answer does not fit. Your code still handles the case of no answer: an error, `is_error`, or `structured_output` that is `None`.
- Check in code what the schema cannot say: the format of a value, and what your own data says about that value. Test this code without a model.
- A valid form is not a correct answer. Make a missing or wrong value end in a safe status, not in a guess.

## Next

Where the model read the order number, code now has the right order, or refuses an order of another customer. But the model has not seen that order. It does not know what the customer bought or when the goods arrived, and it does not know the shop's rules for returns. So the help desk still cannot tell Ben whether he can send the book back.

**So how do you get a useful answer from your own facts, including when the facts are not enough?** That is Lesson 3, Answers from your own facts.

## Sources

- Claude Agent SDK: [Structured outputs](https://code.claude.com/docs/en/agent-sdk/structured-outputs) · [Python reference](https://code.claude.com/docs/en/agent-sdk/python) · [Troubleshooting](https://code.claude.com/docs/en/agent-sdk/troubleshooting#structured_output-is-none-but-the-result-says-success)
- Claude API: [Structured outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs)
- Our own runs of [`stage2.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/stage2.py), two runs on 15 December 2026: `claude-agent-sdk` 0.2.194 with its own Claude Code 2.1.347, Claude Haiku 5.5 (`claude-haiku-5-5`), a Claude Code login. The success rule was written before the runs. [`test_checks.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/test_checks.py) was run on 16 December 2026 without a model. All documentation pages were read on 16 December 2026
