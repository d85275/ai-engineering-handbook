# Module 2, Lesson 1 — Calling a model: section plan

Note (20 December 2026): the stage files were renamed; stage N is now the help desk of Lesson N, in lessonN.py (stage7_all.py is lesson7_code.py).

Written on 15 December 2026, before the draft (RUNBOOK section 5, step 3; `write-lesson` step 1). The contract is "Module 2, Lesson 1 — Calling a model" in [CURRICULUM.md](../CURRICULUM.md). The example is `examples/helpdesk/stage1.py`; its real output is in the trial log `stage1-failures.log` (kept outside the repository).

## Does the outline still fit the contract?

Yes. The question, the result and the bridge are unchanged:

- **Question:** what happens when your own code asks a model?
- **Reader can:** say what their code sends and gets back, keep a conversation as a session, and handle a failed or slow call.
- **Bridge in:** Module 1 ended with a harness that someone else built and the reader maintains. Now the reader's own code must ask the model.
- **Bridge out:** the customer asks about an order, and its number is somewhere inside the text (Lesson 2's question: how do you turn a customer's message into data that code can use?).

Three details differ from the wording of the contract. None changes the question, the result or the bridge, so the draft goes ahead; the differences are reported to the owner.

1. **"The SDK raises no error" is true for a session, not for every call.** The Python reference says that a single-shot `query()` raises `ResultError` when the run ends with an error result (SDK 0.2.140 or later). Stage 1 uses `ClaudeSDKClient`, and there our run got no exception. The lesson says both, and says which one we tested.
2. **"Has a time-out" is a time-out per attempt.** `API_TIMEOUT_MS` (default 600000, 10 minutes) limits how long each attempt waits for the start of the response. It does not limit the whole call. `CLAUDE_CODE_MAX_RETRIES` defaults to 10. This is the reason for the reader's own time limit, so the lesson states it this way.
3. **`setting_sources=[]` does not turn off everything.** Managed policy settings and the global `~/.claude.json` are still read. One sentence in the lesson.

## Sections

| Section | Question it answers | Owned concept | Why the next section follows |
|---|---|---|---|
| Opening | — | — | Picks up Module 1's end (you maintained an agent that someone else built) and poses the question: what happens when your own code asks a model? Introduces the shop help desk in two sentences |
| 1. How does your code ask a model? | What does my code send, and what comes back? | The call with the SDK: model, instructions, message; the messages that come back (`AssistantMessage`, `ResultMessage`); that the SDK starts Claude Code's runtime between the code and the model (one diagram) | Only two of the six options describe the request. The other four exist because the runtime is the one that drives a coding agent, and such a runtime adds things by itself |
| 2. What does the runtime add when you do not turn it off? | Why are `tools=[]`, `setting_sources=[]`, `strict_mcp_config=True` and `max_turns=1` there? | Turning off what the SDK would add: built-in tools, settings and `CLAUDE.md` files, MCP servers. One line: what a turn is, and that this stage allows one. Auto memory is read in spite of `setting_sources=[]`, so the example turns it off through `env` (added after review round 1) | The request no longer depends on the files on the reader's computer (section 3 measures the text that the runtime still adds). But a customer writes a second message, and the model keeps nothing between requests |
| 3. How does the second message know about the first? | How do I keep a conversation? | Keeping a session (`ClaudeSDKClient` against `query()`); token counts in the result; cost follows tokens (link, no prices) | Tokens are counted against an account. Which account does the script use? |
| 4. Which login does the call use? | Whose account, and what may I send through it? | The login (the documentation's note, word for word; a product uses an API key, which we did not test). One sentence: only made-up data until Lesson 7 | A login can end, a network can fail, and the model's servers can be busy. Every call so far has worked |
| 5. What happens when a call fails or is slow? | What does the runtime already do, and what must my code add? | Failed and slow calls: the runtime's retries and its time-out per attempt (environment variables); the three things the reader's code adds in `answer_safely` (one time limit for each answer, catching the SDK's error, a report; starting the runtime is outside the guard); the trap of the unknown model (`is_error`) | The session, the retries and the counts were all done by the runtime. Other products and job postings speak of the API below it |
| 6. What does the same request look like without the SDK? | What is under the SDK? | Read, not run: the raw Messages API request beside the SDK (messages sent again, `system`, `max_tokens`, `stop_reason`, `usage`, 429 and 529, one line on streaming) | Leads to Try it and the bridge: the reader can call a model, but the answer is free text |
| Try it | — | Application only | The reader runs `stage1.py` and `stage1.py --fail` and checks three things |
| Key takeaways | — | Nothing new | — |
| Next | — | — | The customer asks about an order; its number is somewhere in the text; code needs the number, not a sentence. Lesson 2 |

**Swap test.** 2 needs the options shown in 1. 3 needs the clean request of 2 (the token counts would otherwise include the reader's own files). 4 follows from the tokens in 3. 5 follows from the login and the runtime in 4. 6 needs the session of 3 and the errors of 5 to fill its table. Sections 4 and 5 are the weakest link: they could trade places with small changes to their last paragraphs. The order chosen puts the login before failures because an expired login is one of the failures.

## Each "Owns" item and its section

| Owns (from the contract) | Section |
|---|---|
| The call with the SDK (model, instructions, message) | 1 |
| Turning off Claude Code's tools (`tools=[]`) | 2 |
| Turning off settings and `CLAUDE.md` files (`setting_sources=[]`) | 2 |
| Turning off MCP servers (`strict_mcp_config`) | 2 |
| Why: the reader's own files would change the results | 2 |
| Keeping a session | 3 |
| Token counts; cost follows tokens (link to the pricing page, no prices) | 3 |
| The login | 4 |
| Failed and slow calls: what the runtime already does (retries, time-out, environment variables) | 5 |
| The three things the reader's code adds: one time limit, catching the SDK's error, a report | 5 |
| The trap: an unknown model arrives as an ordinary answer; check `is_error` first | 5 |
| Read, not run: SDK beside the raw Messages API | 6 |
| One line: a turn; this stage allows one (Lesson 6) | 2 |
| One line: use only made-up data | 4 |

## Recaps and mentions (owned elsewhere)

| Concept | Owner | Form here |
|---|---|---|
| The model request; the model keeps nothing between requests | Module 1, Lesson 1 | Recap, two sentences, with a link (section 3) |
| Runtime, session, harness | Module 1, Lesson 1 | Application, with a link at first use |
| Tokens, context, caching of repeated text | Module 1, Lesson 2 | Recap, one sentence, with a link (section 3) |
| MCP server, `CLAUDE.md`, settings files | Module 1, Lessons 3, 2 and 6 | Mention with a link (section 2) |
| The form of the output | Module 2, Lesson 2 | Left out; named only in Next |
| Shop facts and instructions | Module 2, Lesson 3 | Left out |
| Turns and the loop | Module 2, Lesson 6 | One line (section 2) |
| A tool that acts once when called twice | Module 2, Lesson 7 | One sentence (section 5): the runtime can send a request again |

## Evidence used

- Normal run and `--fail` run of `stage1.py`, 15 December 2026, `claude-agent-sdk` 0.2.194, Claude Haiku 5.5 (`claude-haiku-5-5`), Claude Code login.
- The same log holds the output of an earlier version of the script, which printed the error text of the unknown model as the help desk's answer. Section 5 uses it to show the trap.
- Official pages, each opened on 15 December 2026: Agent SDK overview, quickstart, Python reference, custom tools, Claude Code features in the SDK, system prompts, agent loop, sessions; Claude Code error reference, environment variables, model configuration; Claude API: using the Messages API, errors, stop reasons, streaming, prompt caching, pricing.
