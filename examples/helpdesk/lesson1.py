"""Lesson 1: ask a model from your own code, then continue the conversation.

Run:  python lesson1.py           (two messages in one conversation)
      python lesson1.py --fail    (two calls that fail on purpose: an unknown model, and a time limit too short)
Needs Claude Code installed and logged in (see README.md).
"""
import asyncio
import sys
from dataclasses import replace

from claude_agent_sdk import (AssistantMessage, ClaudeAgentOptions, ClaudeSDKClient,
                              ResultMessage, TextBlock)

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

CUSTOMER_MESSAGES = [
    "Hello, my name is Ana. I bought a lamp last week.",
    "What did I say that I bought?",
]


TIME_LIMIT = 60  # seconds for one answer. The runtime already retries failed requests by itself;
                 # this limit stops the whole call, retries included, from running for many minutes.


async def answer(client, text):
    """Send one message and print the answer. Returns False if the call failed."""
    await client.query(text)
    texts = []
    async for message in client.receive_response():
        if isinstance(message, AssistantMessage):
            texts += [block.text for block in message.content if isinstance(block, TextBlock)]
        if isinstance(message, ResultMessage):
            # Check the result before using any text: for some errors, such as an unknown model,
            # the error text arrives as an ordinary answer, and only is_error says that it failed.
            if message.is_error:
                print("  failed:", " ".join(texts)[:200] or message.subtype)
                return False
            print("Help desk:", " ".join(texts))
            usage = message.usage or {}
            # The input is counted in three parts (see the lesson); added up, they are the whole request.
            tokens_in = sum(usage.get(key) or 0 for key in
                            ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"))
            print(f"  model: {', '.join(message.model_usage or {})}")
            print(f"  tokens in: {tokens_in}, out: {usage.get('output_tokens')}")
    return True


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


async def fail_on_purpose():
    print("1. An unknown model:")
    async with ClaudeSDKClient(options=replace(OPTIONS, model="no-such-model")) as client:
        await answer_safely(client, "Hello")
    print("2. A time limit that is too short:")
    async with ClaudeSDKClient(options=OPTIONS) as client:
        await answer_safely(client, "Hello", time_limit=0.01)


async def main():
    # One client = one conversation (a session). Each query continues it.
    async with ClaudeSDKClient(options=OPTIONS) as client:
        for text in CUSTOMER_MESSAGES:
            print("Customer:", text)
            if not await answer_safely(client, text):
                print("  The conversation stops here. Start a new session for the next message.")
                break
            print()


if __name__ == "__main__":
    asyncio.run(fail_on_purpose() if "--fail" in sys.argv else main())
