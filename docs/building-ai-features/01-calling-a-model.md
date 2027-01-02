# Lesson 1 — Calling a model

**Module 2 · Building AI features · Version 1.3.2 · Last revised 31 December 2026**

About 30 minutes to read, and about ten minutes for Try it. Read Module 1 first, especially [Lesson 1](../harness-engineering/01-agent-architecture.md) and [Lesson 2](../harness-engineering/02-context-engineering.md).

In every lesson of Module 1, a program that someone else built asked the model for you. Claude Code sent each model request, kept the session and counted the tokens. In Module 2 you build an AI feature yourself: a part of a product that asks a model. So your own code has to ask the model.

The example for this module is a help desk: a program that answers customer messages with a model. It belongs to a small, made-up online shop that gets too many messages. Most lessons build a new version of the help desk, in a file named after the lesson: this lesson's file is `lesson1.py`. In each lesson, "the help desk" means that lesson's version. This lesson's help desk answers one customer message, and then the same customer's next message.

**So what happens when your own code asks a model?** By the end of this lesson you will be able to say what your code sends and what comes back, continue a conversation in one session, and handle a call that fails or is slow.

## 1. How does your code ask a model?

The model runs on the servers of its provider, the company that offers the model. Your code needs a way to send a request there and to read the answer.

This module uses the **Claude Agent SDK** for Python, the toolkit that [Module 1, Lesson 1](../harness-engineering/01-agent-architecture.md) mentioned. Its documentation describes it as "a library that runs the Claude Code binary", that is, the Claude Code program file ([Agent SDK overview](https://code.claude.com/docs/en/agent-sdk/overview)). So your code does not talk to the model directly. On most computers, the SDK comes with its own copy of Claude Code ([Quickstart](https://code.claude.com/docs/en/agent-sdk/quickstart)). This copy is not the Claude Code that you installed for Module 1, but in our runs it used that Claude Code's login. The SDK starts its copy as a separate program, the runtime, and the runtime sends the model request:

```mermaid
flowchart LR
 C["Your code"] -->|options once, then each message| R["Runtime: Claude Code, started by the SDK"]
 R -->|model request| M["Model"]
 M -->|answer| R
 R -->|the answer, and a result: how the call ended| C
```

Your code starts the flow. Each arrow shows what one part sends to the next.

This matters when you host the product: a product built with the Agent SDK runs a copy of Claude Code, without its terminal screen, on the same server as your code. Each conversation needs a program that keeps running and keeps files on that server ([Hosting the Agent SDK](https://code.claude.com/docs/en/agent-sdk/hosting)).

The Agent SDK is one way to build an AI feature, not the only one. Many products send their requests to the model's API directly, or use a framework (a library that runs the loop inside your own program). This module uses the SDK for two reasons: it already runs the agentic loop of Module 1, and you can run the examples with your Claude Code login.

You give a request three things: which model, your instructions, and the message. The help desk sets the first two in its options. The excerpts of [`lesson1.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/lesson1.py) in this lesson show only the parts that this lesson needs.

```python
MODEL = "claude-haiku-5-5"  # Claude Haiku 5.5: small and fast. A full id, because an alias moves to newer models
INSTRUCTIONS = "You answer customers of a small online shop. Answer in one or two short sentences."

OPTIONS = ClaudeAgentOptions(
    model=MODEL,
    system_prompt=INSTRUCTIONS,   # our instructions replace the SDK's default system prompt
    tools=[],                     # no built-in tools: no files, no shell
    setting_sources=[],           # ignore CLAUDE.md and settings files on this computer
    strict_mcp_config=True,       # no MCP servers except the ones we give
    max_turns=1,                  # one answer per message, no tool loop
    env={"CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1"},  # no memory notes that Claude Code kept on this computer
)
```

- **The model.** A short name such as `haiku` is an alias, and Claude Code's documentation says that aliases "update over time" ([Model configuration](https://code.claude.com/docs/en/model-config)). With the full id, you can say later which model produced the results that you measure today.
- **The instructions.** The **system prompt** is the part of a request that holds instructions for the whole conversation.

The third thing, the message, goes through the function `answer`. These are its first lines, which only collect the text of the answer:

```python
async def answer(client, text):
    """Send one message and print the answer. Returns False if the call failed."""
    await client.query(text)
    texts = []
    async for message in client.receive_response():
        if isinstance(message, AssistantMessage):
            texts += [block.text for block in message.content if isinstance(block, TextBlock)]
```

Here `client` is a `ClaudeSDKClient`: the SDK's object that holds one conversation. `await` waits for a result without blocking the program; `async for` takes the messages one by one as they arrive. Your code sets the options once, when it creates the client, in the line `async with ClaudeSDKClient(options=OPTIONS) as client:`. The client starts the runtime with the options, and the runtime uses them for every request. So `client.query(text)` passes only the customer's message. From here on, a call is one message that your code sends with `client.query`, together with its answer. In this lesson's help desk, one call is one model request, unless the runtime has to try again; each attempt is one model request.

`receive_response()` then gives your code several message objects from the SDK, one after another. Two kinds matter here, and the code ignores the rest. An `AssistantMessage` holds the model's answer as blocks of text. The last object is a `ResultMessage`, which says how the call ended ([Python reference](https://code.claude.com/docs/en/agent-sdk/python)).

Only two of the seven options, `model` and `system_prompt`, describe our request. Four of the other five are there because the runtime is Claude Code, a coding agent. The fifth limits the number of answers. Without the four, the runtime would bring its tools and load files from your computer, as it does when you use it for coding.

## 2. How do you keep your Claude Code setup out of the help desk?

In Module 1 it was useful that Claude Code brought its built-in tools and loaded your `CLAUDE.md`, your settings, your MCP servers and the notes that auto memory saves. None of it belongs in a product that strangers talk to, for four reasons:

- The help desk would follow your coding instructions while it answers a customer.
- A customer's message would reach a model that can use your tools and your MCP servers.
- Notes about your work could end up in a request.
- The help desk would answer differently on your computer and on a colleague's, because your files differ.

The table shows what four of the options change. Its last row uses one new term: a **turn** is one answer of the model, which may ask for tool calls ([Agent loop](https://code.claude.com/docs/en/agent-sdk/agent-loop)).

| Option in this lesson's help desk | Without this option | With this option |
|---|---|---|
| `tools=[]` | The model can use Claude Code's built-in tools, which read files and run commands | Claude Code's built-in tools are gone: "All built-ins are removed" ([Custom tools](https://code.claude.com/docs/en/agent-sdk/custom-tools)) |
| `setting_sources=[]` | The SDK loads the same files as Claude Code: your personal, project and local settings, `CLAUDE.md` files, and the skills in `.claude/` | None of these files is loaded ([Claude Code features in the SDK](https://code.claude.com/docs/en/agent-sdk/claude-code-features)) |
| `strict_mcp_config=True` | The runtime also connects MCP servers ([Module 1, Lesson 3](../harness-engineering/03-capability-engineering.md)) that are set up in your project, your user settings, your plugins or your claude.ai account | Only MCP servers that the code gives in its options are used. The help desk gives none |
| `max_turns=1` | The model can take many turns for one message: ask for a tool, get the result, and answer again. This is the agentic loop of [Module 1, Lesson 1](../harness-engineering/01-agent-architecture.md) | One turn for each message (one `client.query`), not for the whole conversation. The help desk has no tools, so one is enough; the limit also keeps it at one answer if a tool is ever added |

A model that has no shell cannot run a command, whatever a message tells it to do (prompt injection, [Module 1, Lesson 4](../harness-engineering/04-control-and-safety.md)).

But `setting_sources=[]` does not turn off everything. The page [Claude Code features in the SDK](https://code.claude.com/docs/en/agent-sdk/claude-code-features) lists inputs that the runtime reads even when this option is empty. Two of them are:

- **Auto memory:** the notes that Claude Code saves by itself for a project folder ([Module 1, Lesson 2](../harness-engineering/02-context-engineering.md)). The runtime loads them at the start of a session, so notes on your computer could change an answer. The last option, `env`, gives environment variables to the runtime. Here it sets `CLAUDE_CODE_DISABLE_AUTO_MEMORY`, which turns auto memory off.
- **Managed policy settings:** settings that an organisation sets for its computers or its accounts. The help desk does not change them, so where an organisation has set them, they still apply to it.

The runtime also adds text of its own to every request, and we found no option that removes it. When we looked at a request that the runtime sent, it had added a note that ends with the real date ("Today's date is …"). With a Claude Code login, it also added the email address of the logged-in account. So the model can see both, although your code never sent them.

We saw the model use the date, in a run of one of this module's later help desks. The instructions gave a fixed date for the shop. The model counted the days since a delivery twice: once up to the shop's fixed date, and once up to the real date. Then it wrote in its answer that the two dates conflict. Two things follow. Anything that the runtime adds can appear in an answer, so think of this text when an answer contains something that you did not send. And a date in your own instructions does not replace the runtime's date: the model gets both.

Most of your Claude Code setup is now out of the help desk. But a customer rarely stops after one message.

## 3. How does the second message know about the first?

The model keeps nothing between requests: every fact about the conversation must be in the request. So some program has to keep the earlier messages and send them again ([Module 1, Lesson 1](../harness-engineering/01-agent-architecture.md)).

With the SDK, the runtime does this for you, if you stay in one **session**. The SDK offers two ways to ask ([Python reference](https://code.claude.com/docs/en/agent-sdk/python)):

- The SDK's stand-alone function `query()` starts a new session with each call, unless you tell it to continue an earlier one. It is not the method `client.query()` that the help desk calls. Use it for one question with no follow-up.
- An object of the class `ClaudeSDKClient` keeps one session: with its method `client.query()` you pass only each new message, and the runtime keeps the earlier ones and sends them again. Use it for a conversation.

The help desk uses the second:

```python
async def main():
    # One client = one conversation (a session). Each query continues it.
    async with ClaudeSDKClient(options=OPTIONS) as client:
        for text in CUSTOMER_MESSAGES:
            print("Customer:", text)
            if not await answer_safely(client, text):
                print("  The conversation stops here. Start a new session for the next message.")
                break
            print()
```

`answer_safely` calls `answer`, and returns `False` when the call fails or takes too long. In the output of our run, look for the word "lamp" in the second answer. The script also prints, under each answer, the model that answered and four token counts; the text after the output explains them:

```text
Customer: Hello, my name is Ana. I bought a lamp last week.
Help desk: Hi Ana, thanks for reaching out! I'm sorry, I don't have details about your order here, but I'd be glad to help with questions about your lamp, returns, or anything else. What can I do for you?
  model: claude-haiku-5-5
  tokens in: 2, read from cache: 629, written to cache: 0, out: 68

Customer: What did I say that I bought?
Help desk: You mentioned you bought a lamp last week. I don't have your order details, so I can't see the exact model or order number. If you share the order number, I can help with questions about it.
  model: claude-haiku-5-5
  tokens in: 2, read from cache: 0, written to cache: 732, out: 54
```

The second customer message does not contain the word "lamp", but the second answer does. The runtime sent the first message and the first answer again, together with the second message.

Both answers are longer than the two short sentences that the instructions ask for: instructions guide the model, they do not force it.

### Why count the tokens?

Count the tokens for three reasons:

- **Cost.** A provider charges for each input token and each output token. The price depends on the model, and input that is read from a cache costs less ([Pricing](https://platform.claude.com/docs/en/about-claude/pricing)).
- **Size.** The input tokens and the answer must fit in the model's context window.
- **What the runtime really sends.** Your code passes one message, and the counts show how large the request was.

So print the counts from the start of your project. The `ResultMessage` carries them in its `usage` field. The script prints four of them: three for the input, which is the request, and one for the output, which is the answer (`output_tokens`). It takes the model's name from the field `model_usage`.

### Why are there three input numbers?

Because of the **prompt cache**. The provider can keep the start of a request, its prefix, for a short time, when the request asks for it. Claude Code's requests ask for it. When a later request begins with the same text, the provider reads that part from the cache, which costs less than normal input. Storing a part costs more than normal input, so the cache saves money only when a later request reads it.

So each input token of a request is counted in one of three numbers:

- **Read from the cache** (`cache_read_input_tokens`): the token is in a part of the request that the provider had already stored.
- **Written to the cache** (`cache_creation_input_tokens`): the token is in a part that this request stored, for later requests.
- **Input, not from the cache** (`input_tokens`): the token is in neither part. The script prints this number as `tokens in`: it is not the whole input.

Added together, the three numbers are all the input tokens of the request. These are the counts of our run:

| | Input, not from the cache | Read from the cache | Written to the cache | Input in total (the sum) | Output |
|---|---|---|---|---|---|
| First answer | 2 | 629 | 0 | 631 | 68 |
| Second answer | 2 | 0 | 732 | 734 | 54 |

The first number was 2 in every answer of our runs. Almost all of each request, the new message included, was read from the cache or written to it. We do not know which 2 tokens were left.

**How long is a part kept?** The API's default time is 5 minutes ([Prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching)). Claude Code asks for one hour instead when you log in with a Claude subscription and stay within the usage that your plan includes. This holds for Agent SDK requests too ([How Claude Code uses prompt caching](https://code.claude.com/docs/en/prompt-caching#which-ttl-each-request-gets)).

**The cache is not memory.** Your request must still contain all the text. The cache only lets the provider process the stored part more cheaply and faster. The model sees the same request either way.

**What was already stored decides how many input tokens are counted in each of the three numbers.** In our run, even the first answer read 629 tokens from the cache. An earlier run of the script within the hour had probably stored the start of the same request: the runtime's text, our instructions and the same first message. The second answer read nothing from the cache and wrote 732 tokens. We do not know why. In another run on the same day, hours later, the second answer read 629 tokens and wrote 160. So a read of 0 in your own run does not mean that your code is wrong. In a product, a read of 0 on every request is worth a look: the start of the request may change each time, and writing to the cache costs more than normal input.

### What do the input totals of our run show?

Compare the totals, not the three numbers.

- **The second request is larger: 734 input tokens against 631.** Your code sent only the new message, but the runtime sent the whole conversation so far. So a long conversation uses more input tokens with every message.
- **The first request is larger than our text.** Our instructions and the first message are fewer than 30 words, but the request had 631 input tokens. Our string replaced the SDK's default system prompt, but the runtime still adds text of its own to the request: the date and the email address of section 2, and much more that we did not list.

Every one of these tokens is counted on somebody's account. So far, the script has not said whose account.

## 4. Which login does the call use?

The script contains no key and no password. In our runs, the runtime used the Claude Code login on the computer. So the tokens of every run are counted on the account of that login: in this course, yours.

This module uses this login only to run the examples on your own computer. Check the terms of your own plan before you do. A product must not use it. When you log in to Claude Code with a Claude subscription, that is a claude.ai login, and the SDK's documentation says ([Agent SDK overview](https://code.claude.com/docs/en/agent-sdk/overview)):

> Unless previously approved, Anthropic does not allow third party developers to offer claude.ai login or rate limits for their products, including agents built on the Claude Agent SDK. Use the API key authentication methods described in the Quickstart instead.

That is, a product for other people may not run on your subscription login, or let its users log in with theirs. (Rate limits: how much one account may use in a period.)

So a product uses an API key or a cloud provider's credentials, such as those of Amazon Bedrock, and the [Quickstart](https://code.claude.com/docs/en/agent-sdk/quickstart) describes how. We tested the code of this module only with a Claude Code login, so this module does not show the setup with an API key.

Whichever login you use, the customer's message leaves your computer and goes to the provider's servers. The SDK also writes each session to a file on your disk ([Sessions](https://code.claude.com/docs/en/agent-sdk/sessions)). So **use only made-up data in this course**.

A login can end, a network can fail, and the provider's servers can be busy. Every call in this lesson has worked so far.

## 5. What happens when a call fails or is slow?

The runtime already does two things, so you do not need to write a retry loop:

- **It tries again.** Claude Code retries failures that are likely to be temporary, such as server errors, overloaded responses, timeouts and dropped connections, "up to 10 times with exponential backoff", which means that it waits longer before each new attempt ([Error reference](https://code.claude.com/docs/en/errors#automatic-retries)). The environment variable `CLAUDE_CODE_MAX_RETRIES` changes the number.
- **It has a time-out for each attempt.** `API_TIMEOUT_MS` is how long one attempt may wait until the first part of the response, its HTTP headers, arrives. The default is 600000 milliseconds, which is 10 minutes ([Environment variables](https://code.claude.com/docs/en/env-vars)).

You can set both through the `env` option of `ClaudeAgentOptions`. The help desk keeps the defaults.

These defaults suit a coding agent that may work for an hour, not a customer who is waiting. And the runtime cannot decide what your product does when no answer comes. So your code adds three things: one time limit around each answer, a `try` that catches the SDK's errors, and a printed line that says what failed.

```python
async def answer_safely(client, text, time_limit=TIME_LIMIT):
    """One message in a conversation, with a time limit and every failure caught and reported.
    The time limit covers the answer. Starting the runtime (async with ClaudeSDKClient) is outside it."""
    try:
        return await asyncio.wait_for(answer(client, text), time_limit)
    except asyncio.TimeoutError:
        print(f"  failed: no answer within {time_limit} seconds")
    except Exception as e:  # if the SDK raises an error instead of returning one, report it too
        print(f"  failed: {type(e).__name__}: {str(e)[:200]}")
    return False
```

`TIME_LIMIT` is 60 seconds in this lesson's help desk. We chose this value so that no call runs for many minutes. The 60 seconds include all of the runtime's retries. After that time, `asyncio.wait_for` stops waiting for an answer. But the runtime may still be working on that message, and its late answer stays in the session.

We tested this with a version of the script that goes on after a failure: three messages in one session, with a time limit of 1 second for the first message only and 60 seconds for the others:

| Message | What the script printed |
|---|---|
| "Please list three things to check before returning a lamp." | `failed: no answer within 1 seconds` |
| "Reply with only the word BANANA." | A list of things to check before returning a lamp: the late answer to the first message |
| "Reply with only the word CHERRY." | "BANANA": the answer to the second message |

After the time limit ran out, every answer was one message behind. We do not know what state the session is in after other failures, so `main()` stops the conversation after any failure. The next message needs a new client, and that new session starts without the earlier messages.

`answer_safely` catches an error that happens during an answer, such as `ProcessError` (the Claude Code process fails while it works on the answer). It cannot catch an error that happens when the runtime starts, in the line `async with ClaudeSDKClient`, such as `CLINotFoundError`. The SDK raises that error when it cannot find a Claude Code program to start ([Python reference](https://code.claude.com/docs/en/agent-sdk/python)). The program then stops with the error before it sends any message.

### Why is catching errors not enough?

Because one kind of failure raises no error. In a session, we asked for a model that does not exist, `no-such-model`. The SDK raised nothing. Claude Code's error text arrived in an `AssistantMessage`, like a normal answer:

```text
There's an issue with the selected model (no-such-model). It may not exist or you may not have access to it.
```

Code that prints the text of every `AssistantMessage` would send this text to a customer. Only the `ResultMessage` showed the failure. Its `is_error` field was `True`. Its `subtype` field, a short label for how the call ended (other values name a reason, such as a limit that was reached), was still `"success"`. The SDK's [Python reference](https://code.claude.com/docs/en/agent-sdk/python) describes this case: with that subtype, `is_error` can mean that the turn "ended on an error that Claude Code reported in place of a model response". That is, Claude Code wrote the error text itself, where the model's answer would be. So the next lines of `answer` check the result before they use any text:

```python
        if isinstance(message, ResultMessage):
            # Check the result before using any text: for some errors, such as an unknown model,
            # the error text arrives as an ordinary answer, and only is_error says that it failed.
            if message.is_error:
                print("  failed:", " ".join(texts)[:200] or message.subtype)
                return False
            print("Help desk:", " ".join(texts))
```

`python lesson1.py --fail` makes two calls fail on purpose: one asks for the model `no-such-model`, and one has a time limit of 0.01 seconds. Both end with a report:

```text
1. An unknown model:
  failed: There's an issue with the selected model (no-such-model). It may not exist or you may not have access to it.
2. A time limit that is too short:
  failed: no answer within 0.01 seconds
```

For the stand-alone function `query()` (section 3), which the help desk does not use, the reference says that the SDK raises a `ResultError` when the run ends with an error result. We did not test that. In both cases, do not use the text until you know that the call did not fail: in a session, **check the result before you use the text**; with `query()`, your `except` catches the error.

In this lesson the runtime kept the session and reported the token counts, and it would have tried a failed request again. A product that sends its requests to the model's API directly keeps the conversation and reads the token counts in its own code. The provider's client library, such as Anthropic's Python SDK, tries some failed requests again, up to two times by default ([Python SDK](https://platform.claude.com/docs/en/cli-sdks-libraries/sdks/python#retries)). So it helps to know what that request looks like.

## 6. What does the same request look like without the SDK?

Each model request that the runtime sends is one HTTP request to the provider's API. For Claude, that is the Messages API. This lesson's help desk has no tools and one turn, so each answer comes from one such request, unless the runtime has to try again. **This section is not run in this course**, because it needs an API key. It shows the shape of that request, so that you can read it in logs or write it yourself.

Here is the body of such a request, for Ana's second message. We wrote it ourselves from the format in Anthropic's documentation ([Using the Messages API](https://platform.claude.com/docs/en/build-with-claude/working-with-messages)). The request also has a URL and three HTTP headers, which carry the API key, the API version and the content type.

```json
{
  "model": "claude-haiku-5-5",
  "max_tokens": 1024,
  "system": "You answer customers of a small online shop. Answer in one or two short sentences.",
  "messages": [
    {"role": "user", "content": "Hello, my name is Ana. I bought a lamp last week."},
    {"role": "assistant", "content": "Hi Ana, thanks for reaching out! I'm sorry, I don't have details about your order here, but I'd be glad to help with questions about your lamp, returns, or anything else. What can I do for you?"},
    {"role": "user", "content": "What did I say that I bought?"}
  ]
}
```

In `messages`, `role` says who wrote each entry: `user` for Ana's messages, `assistant` for the model's answer. The request that the runtime really sends also contains the runtime's own text (section 2). In a direct request, `stop_reason` and `usage` come back in the response, together with the answer.

| Part | With the Agent SDK | In a direct request |
|---|---|---|
| Model | The `model` option | The `model` field |
| New message | `client.query(text)` | The last entry of `messages` |
| Earlier messages | The session keeps them, and the runtime sends them again | Your code sends the whole `messages` list every time. The documentation says that the API "is stateless" by default: it keeps nothing between requests |
| Instructions | `system_prompt` | The `system` field |
| Limit on the length of the answer | Not set in this lesson's help desk, so the runtime's own setting applied. We did not look at its value | `max_tokens`: the most tokens that the model may generate. It is required in every request ([Messages API reference](https://platform.claude.com/docs/en/api/messages)) |
| Why the answer ended | `ResultMessage`: `is_error` and `subtype` say whether the call failed; its `stop_reason` says why the model stopped | `stop_reason`, for example `end_turn`, or `max_tokens` when the limit cut the answer short ([Stop reasons](https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons)) |
| Token counts | `ResultMessage.usage` | `usage` |
| Prompt cache | The runtime asks for it | Your code marks in the request which part to store (`cache_control`). Without the mark, nothing is cached ([Prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching)) |
| Too many requests, or busy servers | The runtime tries again | An HTTP error instead of an answer: 429 `rate_limit_error` or 529 `overloaded_error` ([Errors](https://platform.claude.com/docs/en/api/errors)). The provider's client library tries again two times by default; with plain HTTP, your code decides whether to wait and try again |

You will see one more field in other people's requests and logs. With `"stream": true`, the API sends the answer in pieces while the model writes it, so that a product can show the answer as it is written ([Streaming](https://platform.claude.com/docs/en/build-with-claude/streaming)). This module does not use streaming.

## Try it

You need Python 3.12 or later, and Claude Code installed and logged in on this computer, as in Module 1. If you have not logged in, run `claude` in a terminal once and log in. The SDK's own copy of Claude Code uses that login. The commands are for a macOS or Linux shell.

Use a normal terminal, not a terminal inside a Claude Code session. A shell inside a session has Claude Code's own `CLAUDE...` environment variables, which can change how the SDK starts. The example's [guide](https://github.com/d85275/ai-engineering-handbook/tree/main/examples/helpdesk#running-the-help-desk-from-inside-a-claude-code-session) shows how to remove them for one command.

1. Clone the [handbook repository](https://github.com/d85275/ai-engineering-handbook), go to its folder `examples/helpdesk`, and run:

    ```bash
    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    python lesson1.py
    ```

    **What you will see:** the output of section 3, with answers worded differently from ours.

2. Check two things:
    - **Does the second answer name the lamp?**
    - **Is the second request larger?** Add the three input numbers of each answer: "tokens in", "read from cache" and "written to cache". The second total should be larger than the first, as in our table, 734 against 631. This shows that the runtime sent the whole conversation, not only your new message. Do not compare the two cache numbers with ours: how the tokens split between them depends on what was stored before your run.

3. Open `lesson1.py`, add a third message to the list `CUSTOMER_MESSAGES`, for example `"What was my name?"`, and run `python lesson1.py` again.

    **What you will see:** three answers. The third answer should say Ana, although only the first customer message gave the name. The third input total should be the largest of the three. When we ran this step ourselves, the totals were 631, 729 and 822. Totals vary a little between runs, because each answer is worded differently, and earlier answers are part of later requests.

4. Run `python lesson1.py --fail`.

    **What you will see:** the two reports of section 5, each with `failed:`, and the program does not crash. The runtime may also print a line of its own that starts with `[claude-code:unrecognized_model]`.

## Key takeaways

- With the Agent SDK, your code gives the name of a model, instructions and a message to Claude Code's runtime, and the runtime sends the model request. Your code gets back the answer and a result message that says how the call ended.
- Keep your Claude Code setup out of the product: built-in tools, settings and `CLAUDE.md` files, MCP servers and auto memory. They hold your coding instructions and your access, and they make results depend on your computer.
- A session keeps the conversation. Every request still contains all of it, so the input tokens grow with each message.
- The runtime already tries again and has a time-out for each attempt. Your code adds one time limit for each answer, catches the SDK's errors and reports the failure.
- Check `is_error` on the result before you use any text. An error can look like an answer.

## Next

The help desk can now answer, and continue a conversation. But each answer is a sentence for a person to read, and the help desk told Ana that it has no order details. Suppose the next customer asks about an order. Code could look the order up, but code needs the order number, and the number is somewhere inside the customer's text.

**So how do you turn a customer's message into data that code can use?** That is Lesson 2, Output that code can use.

## Sources

- Claude Agent SDK: [Overview](https://code.claude.com/docs/en/agent-sdk/overview) · [Hosting the Agent SDK](https://code.claude.com/docs/en/agent-sdk/hosting) · [Quickstart](https://code.claude.com/docs/en/agent-sdk/quickstart) · [Python reference](https://code.claude.com/docs/en/agent-sdk/python) · [Custom tools](https://code.claude.com/docs/en/agent-sdk/custom-tools) · [Claude Code features in the SDK](https://code.claude.com/docs/en/agent-sdk/claude-code-features) · [Modifying system prompts](https://code.claude.com/docs/en/agent-sdk/modifying-system-prompts) · [Agent loop](https://code.claude.com/docs/en/agent-sdk/agent-loop) · [Sessions](https://code.claude.com/docs/en/agent-sdk/sessions)
- Claude Code: [How Claude Code uses prompt caching](https://code.claude.com/docs/en/prompt-caching) · [Error reference](https://code.claude.com/docs/en/errors) · [Environment variables](https://code.claude.com/docs/en/env-vars) · [Model configuration](https://code.claude.com/docs/en/model-config)
- Claude API: [Messages API reference](https://platform.claude.com/docs/en/api/messages) · [Using the Messages API](https://platform.claude.com/docs/en/build-with-claude/working-with-messages) · [Errors](https://platform.claude.com/docs/en/api/errors) · [Stop reasons](https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons) · [Streaming](https://platform.claude.com/docs/en/build-with-claude/streaming) · [Prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching) · [Pricing](https://platform.claude.com/docs/en/about-claude/pricing) · [Python SDK](https://platform.claude.com/docs/en/cli-sdks-libraries/sdks/python)
- Our own runs, all with `claude-agent-sdk` 0.2.194 and its own Claude Code 2.1.347, Claude Haiku 5.5 (`claude-haiku-5-5`) and a Claude Code login:
    - "Our run" of [`lesson1.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/lesson1.py) and `lesson1.py --fail`: 15 December 2026.
    - Try it step 3 ("when we ran this step ourselves"): `lesson1.py` with a third message, the same day.
    - "Another run on the same day, hours later": a short script that uses `lesson1.py`'s options and messages and prints the whole `usage` field. It showed that the 160 tokens were stored for one hour.
    - The test of a session after a time-out: two runs on 17 December 2026, with the same result in both: no answer in time, then the late answer, then BANANA.
    - The values of `is_error` and `subtype` for the unknown model: a run on 15 December 2026 of a version of the script that printed the text before it checked the result.
    - The runtime's date and the account's email address: read in a logged request on 21 December 2026.
    - The two dates in one answer: a run of Lesson 7's help desk on 19 December 2026.
    - The `env` option was added after the runs of 15 December; the test computer had no memory notes (see the example's README).
- Documentation: all pages were read between 15 and 17 December 2026. Five were read again on 24 December 2026: [Claude Code features in the SDK](https://code.claude.com/docs/en/agent-sdk/claude-code-features), Modifying system prompts, the Quickstart, the Error reference and the Python reference. Prompt caching and the Python SDK were read on 31 December 2026.
