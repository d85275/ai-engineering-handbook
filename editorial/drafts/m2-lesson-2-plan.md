# Module 2, Lesson 2 — Output that code can use: section plan

Note (20 December 2026): the stage files were renamed; stage N is now the help desk of Lesson N, in lessonN.py (stage7_all.py is lesson7_code.py).

Written on 16 December 2026, before the draft (RUNBOOK section 5, step 3). The contract is "Module 2, Lesson 2 — Output that code can use" in [CURRICULUM.md](../CURRICULUM.md). The example is `examples/helpdesk/stage2.py` with `model.py` and `shop.py`. The measured output is in the trial log `stage2.log`, with its success rule `stage2-success.txt` (both kept outside the repository).

## Does the outline still fit the contract?

Yes. The question, the result and the bridge are unchanged:

- **Question:** how do you turn a customer's message into data that code can use?
- **Reader can:** define a form, check it in code, and handle an answer that is missing or wrong.
- **Bridge in:** Lesson 1's `Next`: each answer is a sentence for a person; code could look the order up, but the order number is somewhere inside the customer's text.
- **Bridge out:** code has the right order, but the model does not know the order or the shop's rules (Lesson 3: how do you get a useful answer from your own facts, including when the facts are not enough?).

Details that the draft states more exactly than the contract. None changes the question, the result or the bridge.

1. **"Code checks the form" means the parts that code uses.** `check_requests` checks that the answer is a dictionary with a list `requests`, and checks each order number. It does not check `kind`, and it does not check that each list item is an object (a list item that is a plain string raises `AttributeError`, not `ModelError`). The lesson describes what the function checks and says that it does not check `kind`. The gap for list items is reported to the owner, because this task may not edit the example.
2. **"Refuses another customer's order"** is the status `not found for this customer`. An order that does not exist gets the same status (checked by calling `check_requests` with order 9999, no model).
3. **"Code handles it safely"** for `card-expired` means: the status is `no order number`, code looks nothing up and does not guess. The script marks the line `DIFF` only because `owner_results.json` holds the expected number.
4. **The log has no date and no version.** The date (15 December 2026) comes from `stage2-success.txt` and the contract; the versions come from the example's README ("All runs").
5. **`ask()` sets no `max_turns`**, although stage 1 set `max_turns=1`. The documentation says that the answer comes back through a tool call named `StructuredOutput`, and that the model calls it again when the answer does not fit. The lesson gives this as the reason. We did not test `output_format` together with `max_turns=1`.
6. **Why "the lamp from 2002" loses its number** is not shown by the log. The outline's risk note (a number that reads as a year) is given only as a possible reason that we did not test for this lesson.

## Sections

| Section | Question it answers | Owned concept | Code or log used | Why the next section follows |
|---|---|---|---|---|
| Opening | — | — | Lesson 1's `Next` | Picks up: the order number is inside the customer's text. Poses the question |
| 1. Why can code not use the model's sentence? | Why is a free text answer not enough, and why not search the text for four digits? | Structured output, plain definition; who does what: the model reads, code looks up and decides (one diagram) | Messages `typo`, `quoted` from `shop/messages.json` | The model must answer in a form. Someone has to describe that form exactly |
| 2. How do you describe the form? | What do I write so that the answer has the fields my code needs? | Defining a form as a JSON Schema; a list for several requests; `enum`; missing values as `null` in a field that must be present | `REQUESTS` and `INSTRUCTIONS` in `stage2.py` | The form is only a Python dictionary so far. It has to reach the model, and the answer has to come back as data |
| 3. How does the form reach the model, and how does the answer come back? | Where does the schema go, what does the runtime add, and where is the data? | `output_format`; `query()` for one message handled alone; what the runtime does (the `StructuredOutput` tool, checking, asking again); `ResultMessage.structured_output`; a missing answer (`is_error`, `None`, an exception) becomes one `ModelError`; the refusal sentence; one paragraph on the raw API, not run | `ask()` in `model.py` | The runtime has checked the answer against the schema. But the schema says "a string or null", and code needs "an order of this customer" |
| 4. Why does your code check the answer again, after the runtime checked it? | What can the schema not say, and what does the checking code do with each case? | Checking in code; an answer that does not fit is an error; each request gets a status; the customer's email address comes from the shop's data, not from the model; tests without a model | `check_requests`, `shop.order_for`, `test_form_is_checked_in_code` | The checking code is tested with answers that we wrote ourselves. What does a real model return? |
| 5. Is an answer that fits the form a correct answer? | What did the two runs show? | A valid form is not a correct answer; handling a missing value safely; what two runs of four messages cannot show | `stage2.log`, `stage2-success.txt`, `owner_results.json` | Leads to Try it and `Next`: code has the right order for three messages, but the model knows nothing about the order |
| Try it | — | Application only | `python stage2.py`, `python test_checks.py`, one call of `check_requests` by hand | — |
| Key takeaways | — | Nothing new | — | — |
| Next | — | — | Contract | Code has the right order; the model does not know the order or the shop's rules. Lesson 3 |

**Swap test.** 2 needs the reason for a form from 1. 3 passes the schema that 2 defines. 4 starts from the limit of the runtime's check in 3. 5 needs the statuses of 4 to read the log. No two neighbours can trade places.

## Each contract item and its section

| Contract item | Section |
|---|---|
| Owns: structured output | 1 (what it is), 2 (the form), 3 (`output_format`, `structured_output`) |
| Owns: a valid form is not a correct answer | 5 |
| Owns: missing values | 2 (`null`), 4 (status `no order number`), 5 (the missing number in the runs) |
| Owns: an answer that does not fit | 3 (the runtime asks again; error result; `None`), 4 (`ModelError` from `check_requests`; the test without a model) |
| A refusal is one sentence | 3, one sentence |
| Builds: a step that returns each request and its order number; code looks up the order and compares the email address | 2, 3, 4 |
| Check: four messages, two runs, every answer fits the form | 5 |
| Check: code refuses another customer's order | 4 (code), 5 (run) |
| Check: "the lamp from 2002", valid form, number missing in both runs, handled safely | 5 |
| Check: `test_checks.py` gives answers that do not fit, no model | 4, Try it |
| Reader can: define a form | 2 |
| Reader can: check it in code | 4 |
| Reader can: handle an answer that is missing or wrong | 3, 4, 5 |
| Leaves out: how often the content is wrong (4) | 5 says only that two runs of four messages give no rate; no lesson is named |
| Next problem | `Next` |

## Recaps and mentions (owned elsewhere)

| Concept | Owner | Form here |
|---|---|---|
| Options that keep the reader's setup out (`tools=[]`, `setting_sources=[]`, `strict_mcp_config`, `env`) | Module 2, Lesson 1 | Application: "the same options as stage 1", no second explanation |
| `query()` against `ClaudeSDKClient` | Module 2, Lesson 1 | Recap, two sentences, then the reason for the choice in stage 2 |
| `is_error`; `ResultError` from a single `query()` | Module 2, Lesson 1 | Application |
| A turn; `max_turns` | Module 2, Lesson 1 (one line), Lesson 6 | Recap, one sentence: why `ask()` does not set it |
| A tool call (the model asks, other software runs) | Module 1, Lesson 1 | Mention with a link |
| How often the content is wrong | Module 2, Lesson 4 | Left out |
| Shop facts and rules | Module 2, Lesson 3 | Left out; named only in `Next` |

## Applied from the owner's notes on Lesson 1

No forward references (only `Next` names a later lesson). Headings are the reader's questions. Each section starts with its reason. Every code block is followed by the mechanism: where the option goes, what the code passes, what the runtime adds, who keeps what. Try it says for each step what the reader will see and what it shows. No prices. Made-up data only.

## Evidence used

- `stage2.log`: two runs of `python stage2.py`, identical output; `stage2-success.txt`, written on 15 December 2026 before the runs.
- `test_checks.py` run on 16 December 2026 with `claude-agent-sdk` 0.2.194 installed in a temporary environment, no model: "All check tests passed." Three calls of `check_requests` by hand, no model, for the Try it step and for the plan notes above.
- Official pages, opened on 16 December 2026: Agent SDK overview, Agent SDK structured outputs, Agent SDK Python reference, Agent SDK troubleshooting, Claude API structured outputs.
