# Lesson 1 — Calling a model

**Module 2 · Building AI features · Version 1.0.0 · Last revised 15 December 2026**

About 20 minutes. Read Module 1 first, especially [Lesson 1](../harness-engineering/01-agent-architecture.md) and [Lesson 2](../harness-engineering/02-context-engineering.md).

Module 1 ended with a setup that you can test and keep small. But in every lesson, a program that someone else built asked the model for you. Claude Code sent each model request, kept the session and counted the tokens. In Module 2 you build an AI feature yourself, so your own code has to ask.

The example for this module is a help desk for a small, made-up online shop that gets too many customer messages. You build the help desk in eight stages, one for each lesson. Stage 1 answers one customer message, and then the same customer's next message.

**So what happens when your own code asks a model?** By the end of this lesson you will be able to say what your code sends and what comes back, keep a conversation as a session, and handle a call that fails or is slow.

## 1. How does your code ask a model?

The model runs on its provider's servers. Your code needs a way to send a request there and to read the answer.

This module uses the **Claude Agent SDK** for Python, the toolkit that [Module 1, Lesson 1](../harness-engineering/01-agent-architecture.md) mentioned. Its documentation describes it as "a library that runs the Claude Code binary" ([Agent SDK overview](https://code.claude.com/docs/en/agent-sdk/overview)). So your code does not talk to the model directly. The SDK comes with its own copy of Claude Code ([Quickstart](https://code.claude.com/docs/en/agent-sdk/quickstart)). It starts that copy as a separate program, the runtime, and the runtime sends the model request:

```mermaid
flowchart LR
 C["Your code"] -->|options and a message| R["Runtime: Claude Code, started by the SDK"]
 R -->|model request| M["Model"]
 M -->|answer| R
 R -->|the answer and a result| C
```

Your code starts the flow. Each arrow shows what one part sends to the next.

A request needs three things from you: which model, your instructions, and the message. This is the start of [`stage1.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/stage1.py):

```python
MODEL = "claude-haiku-5-5"  # Claude Haiku 5.5: small and fast. A full id, because an alias moves to newer models
INSTRUCTIONS = "You answer customers of a small online shop. Answer in one or two short sentences."

OPTIONS = ClaudeAgentOptions(
    model=MODEL,
    system_prompt=INSTRUCTIONS,   # our instructions replace Claude Code's own
    tools=[],                     # no built-in tools: no files, no shell
    setting_sources=[],           # ignore CLAUDE.md and settings files on this computer
    strict_mcp_config=True,       # no MCP servers except the ones we give
    max_turns=1,                  # one answer per message, no tool loop
    env={"CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1"},  # no memory notes that Claude Code kept on this computer
)
```

- **The model.** The code uses the full name. A short name such as `haiku` is an alias, and Claude Code's documentation says that aliases "update over time" ([Model configuration](https://code.claude.com/docs/en/model-config)). With the full name, a result that you measure today belongs to a known model.
- **The instructions.** The **system prompt** is the part of a request that holds instructions for the whole conversation. A string in `system_prompt` replaces the default system prompt completely ([Modifying system prompts](https://code.claude.com/docs/en/agent-sdk/modifying-system-prompts)).

The message is sent by the function `answer`. These are its first lines:

```python
async def answer(client, text):
    """Send one message and print the answer. Returns False if the call failed."""
    await client.query(text)
    texts = []
    async for message in client.receive_response():
        if isinstance(message, AssistantMessage):
            texts += [block.text for block in message.content if isinstance(block, TextBlock)]
```

Here `client` is a `ClaudeSDKClient`: the SDK's object that holds one conversation. `client.query(text)` sends the customer's message. `receive_response()` then gives your code several message objects from the SDK, one after another. An `AssistantMessage` holds the model's answer as blocks of text. The last object is a `ResultMessage`, which says how the call ended ([Python reference](https://code.claude.com/docs/en/agent-sdk/python)).

Only two of the seven options, `model` and `system_prompt`, describe our request. The other five are there because this runtime normally drives a coding agent, and a coding agent's runtime adds things without being asked.

## 2. What does the runtime add when you do not turn it off?

In Module 1 it was useful that Claude Code loaded your `CLAUDE.md`, your settings and your tools. If the help desk also loaded these files, it would answer differently on your computer and on a colleague's, and your results would not match ours.

First, one word that the table uses. A **turn** is one answer of the model, which may ask for tool calls ([Agent loop](https://code.claude.com/docs/en/agent-sdk/agent-loop)).

| Option in stage 1 | Without this option | With this option |
|---|---|---|
| `tools=[]` | The model can use Claude Code's built-in tools, which read files and run commands | "All built-ins are removed" ([Custom tools](https://code.claude.com/docs/en/agent-sdk/custom-tools)) |
| `setting_sources=[]` | The SDK loads the same files as Claude Code: your personal, project and local settings, `CLAUDE.md` files, and the skills in `.claude/` | None of these files is loaded ([Claude Code features in the SDK](https://code.claude.com/docs/en/agent-sdk/claude-code-features)) |
| `strict_mcp_config=True` | The runtime also connects MCP servers ([Module 1, Lesson 3](../harness-engineering/03-capability-engineering.md)) that are set up in your project, your user settings, your plugins or your claude.ai account | Only servers that the code passes are used. Stage 1 passes none |
| `max_turns=1` | The model can ask for tools again and again | One turn. Stage 1 has no tools, so one is enough |

A help desk reads messages from strangers, so the first row is also a safety decision. A model that has no shell cannot run a command, whatever a message tells it to do (prompt injection, [Module 1, Lesson 4](../harness-engineering/04-control-and-safety.md)).

One limit: `setting_sources=[]` does not turn off everything. The page [Claude Code features in the SDK](https://code.claude.com/docs/en/agent-sdk/claude-code-features) also lists inputs that are read anyway. Among them are managed policy settings, the global `~/.claude.json` file, and auto memory: the notes that Claude Code saves by itself for a project folder ([Module 1, Lesson 2](../harness-engineering/02-context-engineering.md)). Such notes on your computer could change an answer, so the last option, `env`, sets a variable that turns auto memory off.

The request no longer depends on these files on your computer. But a customer rarely stops after one message.

## 3. How does the second message know about the first?

The model keeps nothing between requests. Each request must contain whatever the model still needs from the conversation, so some program has to keep the earlier messages and send them again ([Module 1, Lesson 1](../harness-engineering/01-agent-architecture.md)).

With the SDK, the runtime does this for you, if you stay in one **session**. The SDK offers two ways to ask ([Python reference](https://code.claude.com/docs/en/agent-sdk/python)):

- The function `query()` starts a new session with each call, unless you tell it to continue an earlier one. Use it for one question with no follow-up.
- An object of the class `ClaudeSDKClient` keeps one session for all the messages that you send through it. Use it for a conversation.

Stage 1 uses the second:

```python
async def main():
    # One client = one conversation (a session). Each query continues it.
    async with ClaudeSDKClient(options=OPTIONS) as client:
        for text in CUSTOMER_MESSAGES:
            print("Customer:", text)
            await answer_safely(client, text)
            print()
```

`answer_safely` calls `answer`, and also stops a call that takes too long or fails. This is the output of our run on 15 December 2026, with `claude-agent-sdk` 0.2.194, which includes Claude Code 2.1.347, and Claude Haiku 5.5:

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

The second customer message does not contain the word "lamp", but the second answer does. The runtime sent the first message and the first answer again, together with the second message. Your answers will be worded differently.

### What do the token counts show?

The `ResultMessage` carries the token counts of the answer in its `usage` field. Tokens are the small pieces of text in which a model measures its input and output ([Module 1, Lesson 2](../harness-engineering/02-context-engineering.md)). The script prints three numbers for the input because of the **prompt cache**. The provider can keep the start of a request, its prefix, for a short time: by default 5 minutes, and each use starts the 5 minutes again. When a later request begins with the same text, that part is read from the cache, which costs less than normal input. "Written to cache" means that this request stored a part for later requests ([Prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching)). Which column a token lands in depends on what was already stored, so the split can look surprising: here, an earlier run had probably stored the runtime's text and our instructions, so even the first answer read 629 tokens from the cache.

Added together, the three numbers are all the input tokens of the request. For this lesson, look at the total:

| | Not from the cache | Read from the cache | Written to the cache | Input in total | Output |
|---|---|---|---|---|---|
| First answer | 2 | 629 | 0 | 631 | 68 |
| Second answer | 2 | 0 | 732 | 734 | 54 |

- **The second request is larger: 734 input tokens against 631.** It contains the whole conversation so far, so a long conversation uses more input tokens with every message.
- **The first request is larger than our text.** Our instructions and the first message are fewer than 30 words, but the request had 631 input tokens. Our string replaced Claude Code's system prompt, but the runtime still adds text of its own to the request. We did not look at that text.

**Cost follows tokens.** A provider charges by the number of input and output tokens, at different rates for each model and for cached text ([Pricing](https://platform.claude.com/docs/en/about-claude/pricing)). So print the counts from the start of your project.

Every one of these tokens is counted on somebody's account. So far, the script has not said whose account.

## 4. Which login does the call use?

The script contains no key and no password. In our runs, the runtime used the Claude Code login on the computer. The SDK documentation describes only an API key; using the Claude Code login is what we tested, not what the documentation promises.

That is acceptable for learning, and only for learning. The SDK's documentation says ([Agent SDK overview](https://code.claude.com/docs/en/agent-sdk/overview)):

> Unless previously approved, Anthropic does not allow third party developers to offer claude.ai login or rate limits for their products, including agents built on the Claude Agent SDK. Use the API key authentication methods described in the Quickstart instead.

So a product uses an API key; the [Quickstart](https://code.claude.com/docs/en/agent-sdk/quickstart) describes how. We tested the code of this module only with a Claude Code login, so we say nothing more about the API key.

Whichever login you use, the customer's message leaves your computer and goes to the provider's servers. The SDK also writes each session to a file on your disk ([Sessions](https://code.claude.com/docs/en/agent-sdk/sessions)). **Use only made-up data until Lesson 7**, which covers what customer data may go into a request.

A login can end, a network can fail, and the provider's servers can be busy. Every call in this lesson has worked so far.

## 5. What happens when a call fails or is slow?

First, what the runtime already does. You do not need to write a retry loop:

- **It tries again.** Claude Code retries failures that are likely to pass, such as server errors, overloaded responses, timeouts and dropped connections, "up to 10 times with exponential backoff", which means that it waits longer before each new attempt ([Error reference](https://code.claude.com/docs/en/errors#automatic-retries)). The environment variable `CLAUDE_CODE_MAX_RETRIES` changes the number.
- **It has a time-out for each attempt.** `API_TIMEOUT_MS` is how long one attempt may wait for the response to begin (its headers). The default is 600000 milliseconds, which is 10 minutes ([Environment variables](https://code.claude.com/docs/en/env-vars)).

You can set both through the `env` option of `ClaudeAgentOptions`. Stage 1 keeps the defaults.

These defaults suit a coding agent that may work for an hour, not a customer who is waiting: ten minutes for each attempt, with up to ten more attempts, can become a very long call. And the runtime cannot decide what your product does when no answer comes. So your code adds three things: one time limit around each answer, a `try` that catches the SDK's errors, and a report.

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

`TIME_LIMIT` is 60 seconds in stage 1. `asyncio.wait_for` stops waiting for an answer after that time, with all the runtime's retries included.

The guard covers the answer only. Starting the runtime, in the line `async with ClaudeSDKClient`, is outside it. So `answer_safely` can catch an SDK error such as `ProcessError`, when the Claude Code process fails. It cannot catch `CLINotFoundError`, which the SDK raises when it cannot find a Claude Code program to start ([Python reference](https://code.claude.com/docs/en/agent-sdk/python)): then the program stops with that error before any message is sent.

### Why is catching errors not enough?

Because one kind of failure raises no error. We asked for a model that does not exist, `no-such-model`. An earlier version of our script printed this:

```text
Help desk: There's an issue with the selected model (no-such-model). It may not exist or you may not have access to it.
```

In the session, the SDK raised nothing. Claude Code's error text arrived in an `AssistantMessage`, like a normal answer, and the script would have sent that text to a customer. Only the `ResultMessage` showed the failure: its `is_error` field was `True`, although its `subtype` field, a short label for how the run ended, was `"success"`. The reference describes this case: with that subtype, `is_error` can mean that the turn "ended on an error that Claude Code reported in place of a model response". So `answer` continues like this, and checks the result before it uses any text:

```python
        if isinstance(message, ResultMessage):
            # Check the result before using any text: for some errors, such as an unknown model,
            # the error text arrives as an ordinary answer, and only is_error says that it failed.
            if message.is_error:
                print("  failed:", " ".join(texts)[:200] or message.subtype)
                return False
            print("Help desk:", " ".join(texts))
```

The lines that print the token counts are left out here. `python stage1.py --fail` makes two calls fail on purpose. Both now end with a report:

```text
1. An unknown model:
  failed: There's an issue with the selected model (no-such-model). It may not exist or you may not have access to it.
2. A time limit that is too short:
  failed: no answer within 0.01 seconds
```

This result is for a session. For a single `query()` call, the reference says that the SDK raises a `ResultError` when the run ends with an error result. We did not test that. In both cases the rule is the same: **check the result before you use the text.**

The session, the retries and the token counts were all work that the runtime did. Many other tools, and many job descriptions, work with the request that the runtime sends: the raw request to the model's API. So it helps to know what that request looks like.

## 6. What does the same request look like without the SDK?

Each model request that the runtime sends is one HTTP request to the provider's API. For Claude, that is the Messages API. **This section is not run in this course**, because it needs an API key.

This is the body of a request from Anthropic's documentation, for the second message of a conversation ([Using the Messages API](https://platform.claude.com/docs/en/build-with-claude/working-with-messages)). We left out the URL and the three HTTP headers, which carry the API key, the API version and the content type:

```json
{
  "model": "claude-opus-5-5",
  "max_tokens": 1024,
  "messages": [
    {"role": "user", "content": "Hello, Claude"},
    {"role": "assistant", "content": "Hello!"},
    {"role": "user", "content": "Can you describe LLMs to me?"}
  ]
}
```

The response contains the answer and, among other fields, `"stop_reason": "end_turn"` and `"usage": {"input_tokens": 30, "output_tokens": 309}`.

| Part | With the Agent SDK | In the raw request |
|---|---|---|
| Earlier messages | The session keeps them, and the runtime sends them again | Your code sends the whole `messages` list every time. The page says that the API "is stateless" by default |
| Instructions | `system_prompt` | The `system` field |
| Length of the answer | Not set in stage 1 | `max_tokens`: the most tokens that the model may generate |
| Why the answer ended | `ResultMessage`: `is_error` and `subtype` | `stop_reason`, for example `end_turn`, or `max_tokens` when the limit cut the answer short ([Stop reasons](https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons)) |
| Token counts | `ResultMessage.usage` | `usage` |
| Too many requests, or busy servers | The runtime tries again | An HTTP error instead of an answer: 429 `rate_limit_error` or 529 `overloaded_error` ([Errors](https://platform.claude.com/docs/en/api/errors)). Your code decides whether to wait and try again |

**Streaming** is one more word that you will meet: with `"stream": true`, the API sends the answer in pieces while the model writes it ([Streaming](https://platform.claude.com/docs/en/build-with-claude/streaming)). This module does not use it.

## Try it

This takes about ten minutes. You need Python 3.12 or later, and a Claude Code login on your computer: log in once with Claude Code. The SDK brings its own copy of Claude Code, and in our runs that copy used this login.

Use a normal terminal, not a terminal inside a Claude Code session. A shell inside a session has Claude Code's own `CLAUDE...` environment variables, which change how the SDK starts. The example's [guide](https://github.com/d85275/ai-engineering-handbook/tree/main/examples/helpdesk#running-a-stage-from-inside-a-claude-code-session) shows how to remove them for one command.

1. Clone the [handbook repository](https://github.com/d85275/ai-engineering-handbook), go to its folder `examples/helpdesk`, and run:

    ```bash
    python -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    python stage1.py
    ```

    `python stage1.py` makes two model requests.

2. Check two things. Does the second answer name the lamp? Add the three input numbers of each answer: is the second total larger than the first?
3. Run `python stage1.py --fail`. Each of the two calls must end with a line that contains `failed:`, and the program must not crash. The runtime may also print a line of its own that starts with `[claude-code:unrecognized_model]`.

## Key takeaways

- With the Agent SDK, your code sends a model, instructions and a message to Claude Code's runtime, and the runtime sends the model request. Your code gets back the answer and a result.
- Turn off what the runtime would add by itself: tools, settings and `CLAUDE.md` files, MCP servers and auto memory. Otherwise your results depend on your computer.
- A session keeps the conversation. Every request still contains all of it, so the input tokens grow with each message.
- The runtime already tries again and has a time-out for each attempt. Your code adds one time limit for each answer, catches the SDK's errors and reports the failure.
- Check `is_error` on the result before you use any text. An error can look like an answer.

## Next

The help desk can now answer, and continue a conversation. But each answer is a sentence for a person to read, and the help desk told Ana that it has no order details. Suppose the next customer asks about an order. Code could look the order up, but code needs the order number, and the number is somewhere inside the customer's text.

**So how do you turn a customer's message into data that code can use?** That is Lesson 2, Output that code can use.

## Sources

- Claude Agent SDK: [Overview](https://code.claude.com/docs/en/agent-sdk/overview) · [Quickstart](https://code.claude.com/docs/en/agent-sdk/quickstart) · [Python reference](https://code.claude.com/docs/en/agent-sdk/python) · [Custom tools](https://code.claude.com/docs/en/agent-sdk/custom-tools) · [Claude Code features in the SDK](https://code.claude.com/docs/en/agent-sdk/claude-code-features) · [Modifying system prompts](https://code.claude.com/docs/en/agent-sdk/modifying-system-prompts) · [Agent loop](https://code.claude.com/docs/en/agent-sdk/agent-loop) · [Sessions](https://code.claude.com/docs/en/agent-sdk/sessions)
- Claude Code: [Error reference](https://code.claude.com/docs/en/errors) · [Environment variables](https://code.claude.com/docs/en/env-vars) · [Model configuration](https://code.claude.com/docs/en/model-config)
- Claude API: [Using the Messages API](https://platform.claude.com/docs/en/build-with-claude/working-with-messages) · [Errors](https://platform.claude.com/docs/en/api/errors) · [Stop reasons](https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons) · [Streaming](https://platform.claude.com/docs/en/build-with-claude/streaming) · [Prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching) · [Pricing](https://platform.claude.com/docs/en/about-claude/pricing)
- Our own runs of [`stage1.py`](https://github.com/d85275/ai-engineering-handbook/blob/main/examples/helpdesk/stage1.py) and `stage1.py --fail`, 15 December 2026: `claude-agent-sdk` 0.2.194 with its own Claude Code 2.1.347, Claude Haiku 5.5 (`claude-haiku-5-5`), a Claude Code login. All documentation pages were read on the same day
