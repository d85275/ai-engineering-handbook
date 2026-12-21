"""One function that asks the model for one answer, in a new session."""
import os

from claude_agent_sdk import (AssistantMessage, ClaudeAgentOptions, ResultMessage, TextBlock,
                              query)

# The full id: an alias such as "haiku" moves to newer models. Lesson 9 compares models with HELPDESK_MODEL.
MODEL = os.environ.get("HELPDESK_MODEL", "claude-haiku-5-5")


class ModelError(Exception):
    pass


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
    if result is None or result.is_error:
        raise ModelError(result.subtype if result else "no result")
    if schema:
        if result.structured_output is None:
            raise ModelError("no structured output")
        return result.structured_output, result
    return "\n".join(texts), result
