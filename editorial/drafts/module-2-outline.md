# Module 2 outline — Building AI features

Note (20 December 2026): the stage files were renamed; stage N is now the help desk of Lesson N, in lessonN.py (stage7_all.py is lesson7_code.py).

> **Superseded for Lessons 3 to 8** by `editorial/CURRICULUM.md` and `module-2-replan-automation.md` (approved by the owner on 18 December 2026): the help desk sends its replies automatically from stage 3. This file is kept as the record of the outline approved on 15 December 2026. It keeps the numbers of that day: since the split of 18 December 2026, its Lesson 4 is Lessons 4 and 5, its Lessons 5 to 8 are Lessons 6 to 9, and its stages 4 to 8 are `stage5.py` to `stage9.py`.

Status: draft for the owner's approval, rewritten on 15 December 2026 from the learner's side. The first part says what a learner gets from each lesson. The appendices hold the contracts for reviewers, the trial results, the example and the sources. After approval, the contracts move to [CURRICULUM.md](../CURRICULUM.md).

## What you get from Module 2

**The course goal:** you learn the knowledge that matters most when you apply for a job as an AI engineer.

**After Module 2, you can:**
- build an AI feature into your own code, from the first model call to an agent that uses tools;
- show with tests how well it works, and prove that a change made it better;
- stop it from doing harm, with limits that do not depend on the model behaving well;
- keep it good after release.

**You will have:** a public project, a help desk for a made-up shop, with its tests, its results and a list of the failures that you found and fixed. You can show it in a job application and talk about it in an interview.

**You need:** Module 1, and enough Python to read and change a short script. You have never called a model from your own code.

## The skills, and how often jobs ask for them

In 54 recent job postings for roles that build AI products or work with customers ([findings](../research/2026-12-ai-engineer-jobs/findings.md)), these skills were named as a main task, a requirement or a plus:

| Lesson | Job skill | Named in |
|---|---|---|
| 1 | Calling model APIs from code | 59% |
| 2 | Structured output and tool calling | 30% |
| 3 | Prompts, and handing a case to a person | 22% |
| 4 | Evals, and agreeing what is correct (product sense) | 59%, 69% |
| 5 | Evals with a model as judge | 59% |
| 6 | Agents (a loop that uses tools), and traces | 72%, 41% |
| 7 | AI safety: limits, prompt injection, customer data, approval | 33% |
| 8 | Monitoring, time and tokens, choosing a model | 41% |

The sample is small and has known biases; the findings file lists them. Retrieval (39%) is the first topic of Module 3.

## The story

A small online shop gets too many messages from customers. You build a help desk for it, one working stage per lesson.

- **Make it work (Lessons 1 to 3).** After three lessons, the help desk reads a message, finds the order, and writes a polite draft with a refund amount. It looks finished.
- **Know how good it is (Lessons 4 and 5).** Tests find order numbers that it misses. Reading the drafts finds promises that the shop never made.
- **Let it act, safely (Lessons 6 and 7).** The help desk gets tools, chooses some of its own steps, and pays refunds. Public tests show that an agent sometimes makes a wrong change, so you build limits in code.
- **Run it (Lesson 8).** Real customers write things that your tests never had. You keep the help desk good, and choose its model with evidence.

## The lessons

Each lesson has one main idea: the sentence that you should still remember a year later. The interview questions are our own examples of what an interviewer could ask. They were not collected from real interviews.

### Lesson 1 — Calling a model

- **Job skill:** calling model APIs from code.
- **Why it matters in the job:** every AI feature starts with a request from your code. You pay for it, wait for it, and handle it when it fails.
- **Main idea:** a model keeps nothing between requests. Your code sends everything the model should know, every time, and the cost grows with what you send.
- **You build:** a Python script that uses the Claude Agent SDK to answer a customer, and then their next message in the same conversation.
- **You can then:** explain what your code sends to the model and gets back (model, instructions, message, tokens, estimated cost), keep a conversation as a session, say which login your code uses and why a product needs an API key, and handle a failed or slow call.
- **Interview question you can answer:** "How does an AI feature keep a conversation with a model, and what happens to cost as the conversation grows?"
- **Adds to your project:** the first script, and the one function that all later stages use to call the model.
- **Next problem:** a customer asks about an order. The order is in the shop's database, but its number is somewhere inside the customer's text.

### Lesson 2 — Output that code can use

- **Job skill:** structured output.
- **Why it matters in the job:** most AI features pass the model's answer to other code. That code needs data in a fixed form, not a paragraph.
- **Main idea:** a fixed form guarantees the shape of the answer, not that it is right. Your code still checks the content.
- **You build:** a step that turns a message into data: what the customer wants, and which order. Your code looks up the order and checks that it belongs to this customer.
- **You can then:** define the form, check it in code, and handle an answer that is missing, refused or wrong.
- **Interview question you can answer:** "How do you get reliable JSON out of an LLM, and what can still go wrong?"
- **Adds to your project:** the step that reads messages, with checks in code.
- **Next problem:** your code has the right order. But the model does not know the order or the shop's rules, so it still cannot help the customer.

### Lesson 3 — Answers from your own facts

- **Job skill:** prompts, and handing a case to a person.
- **Why it matters in the job:** a model does not know your company. A useful feature answers from your company's facts, and knows when to stop.
- **Main idea:** the model knows only what you send it. Send the facts that this case needs, keep them apart from the instructions, and decide what happens when a fact is missing.
- **You build:** the draft: a reply, a proposed refund, and a mark that says when a person must decide. A colleague checks every draft before it is sent.
- **You can then:** write and improve instructions for a model, choose which facts to send, and design the hand-over to a person.
- **Interview question you can answer:** "How do you stop a model from making up facts about your own product?"
- **Adds to your project:** the drafting step and its instructions.
- **Next problem:** ten drafts look right at a glance. Would you stop checking them?

### Lesson 4 — Testing a feature that varies

- **Job skill:** evals, and agreeing what is correct.
- **Why it matters in the job:** about half of the postings name evals as a main task. A team does not ship an AI feature because a few examples looked good.
- **Main idea:** you cannot test an AI feature with one example. You measure how often it is right over a set of cases, with correct results that the owner of the feature has agreed.
- **You build:** a test that runs 30 messages, with the correct results from the shop owner. It finds that the help desk misses order numbers in sentences like "the lamp from 2002". You change the instructions, and check the change on 10 messages that you kept apart. You run the same test in plain Python, and as an experiment in Langfuse, a common tool for this work.
- **You can then:** build a small eval for a feature, explain each failure, and show that a change helped.
- **Interview question you can answer:** "How would you test an LLM feature before you release it, and how do you know that a prompt change made it better?"
- **Adds to your project:** the test set, the results before and after the change, and the first entry in your list of fixed failures.
- **Next problem:** nearly all tests pass. Then you read the drafts, and find promises that the shop never made.

### Lesson 5 — Grading what code cannot check

- **Job skill:** evals with a model as judge.
- **Why it matters in the job:** much of what matters, such as tone and promises, cannot be checked with code. Teams use a second model to grade it, and must know when to trust those grades.
- **Main idea:** turn "good" into one clear question. Trust a model's grades only after you have checked that they agree with your own.
- **You build:** your own grades for 20 drafts, then a second model that answers the same question. You compare its grades with yours. Then you decide from the evidence whether drafts may go out without a person's check.
- **You can then:** write a question that can be graded, measure how well a model judge agrees with a person, and decide when a person may stop checking.
- **Interview question you can answer:** "When would you use an LLM as a judge, and how do you know that its grades are reliable?"
- **Adds to your project:** the judge, its agreement with your grades, and your decision with its reasons.
- **Next problem:** the drafts now go out without a check. But some messages need facts that the fixed steps never fetch: a parcel that was sent again, a repair that became a replacement, a lamp without an order number.

### Lesson 6 — Facts up front, tools for the rest

- **Job skill:** agents, and traces.
- **Why it matters in the job:** agents are named in more postings than any other AI skill. A good engineer also knows how much freedom to give an agent, and measures that choice.
- **Main idea:** fetch in code the facts that you can predict, and give the model tools for the rest. Anthropic calls this a hybrid strategy; Claude Code works this way. Add freedom only when a test shows that it helps.
- **You build:** three versions of the help desk, each with real tool calls: code fetches everything (code-first), the model looks up everything (a loop), and the mix of both. The SDK runs the loop; your code supplies the tools and the limits. You run all three on the same tests, follow each step in a trace, and test the final result of the actions, not one exact order of steps. You also run a few tasks from tau2-bench, a public test for customer-service agents.
- **You can then:** build an agent loop with tools, decide how much the model should choose, find the step that went wrong, and test what an agent did.
- **Interview question you can answer:** "When would you build an agent instead of a fixed workflow, and how do you debug and test it?"
- **Adds to your project:** the agent, its traces, and tests of its actions.
- **Next problem:** the help desk now acts without a person checking. In the public tests, the agent sometimes made a wrong change: a cancellation with the wrong reason, a different item, a return that the task did not ask for. Here, a wrong refund pays out money.

### Lesson 7 — Limits that hold

- **Job skill:** AI safety in a product.
- **Why it matters in the job:** once a feature can act, a single mistake can cost money or expose a customer's data. Teams look for engineers who can limit that harm.
- **Main idea:** the model may choose, but your code decides what is allowed. Important state and rules live in the tools' code, not only in the conversation.
- **You build:** a help desk that keeps its important state as data. The refund tool only records a proposal, and refuses with a clear message when the state is wrong. A person approves each refund, and code checks the limits again before it pays. Each reply is checked for promises before it is sent. Attacks become tests.
- **You can then:** put each rule where it is enforced, design a tool that refuses safely, add a person's approval, and test a limit without trusting the model.
- **Interview question you can answer:** "How do you stop an agent from doing something harmful, such as paying a refund twice, or following instructions hidden in a customer's message?"
- **Adds to your project:** the limits, the approval step, and tests that try to break them.
- **Next problem:** the help desk passes your tests and stays inside its limits. Real customers will write something else, and the model or the instructions will change.

### Lesson 8 — Keeping it good

- **Job skill:** monitoring, time and tokens, and choosing a model.
- **Why it matters in the job:** an AI feature can get worse without any change to your code, for example when the model is updated. Teams need engineers who notice, and who choose models with evidence.
- **Main idea:** test every change before release, read a sample of real use every week, and turn each new failure into a test.
- **You build:** the tests in GitHub Actions, so that a bad change is stopped. A weekly check on a week of new messages: read a sample of traces, count how often staff changed a proposal, and turn one failure into a test. A comparison of two models by quality, time and tokens.
- **You can then:** release changes safely, learn from real use, and choose a model with evidence.
- **Interview question you can answer:** "How do you monitor an LLM feature in production, and how would you decide whether to switch to a different model?"
- **Adds to your project:** the release check, the model comparison, and the complete list of failures that you found and fixed.
- **At the end:** a finished public project. When the shop's documents no longer fit into one request, the help desk must search them. Module 3 starts there.

## What Module 2 does not cover

- Searching documents (retrieval), other agent frameworks, writing the loop yourself on the raw API, memory, several agents working together: Module 3.
- Web pages and hosting, streaming, rollout, experiments with real users, permissions for company data: Module 4.
- Training or fine-tuning a model, classic machine learning, voice: not covered. One short page will say when a team needs more than an existing model.

## Course plan after Module 2

A plan only. Each module gets its own outline, sources and owner approval before it is written.

- **Module 3 — Knowledge and larger agents:** retrieval and search; testing retrieval; context, memory and long tasks; your own loop on the raw Claude API, compared with the Agent SDK (this needs an API key); your tools as an MCP server; when several agents help; showing different tools in different states. Sandboxes: one paragraph (Module 1, Lesson 4 covers them).
- **Module 4 — Shipping AI in a company:** three or four lessons that the reader can build: hosting, rollout and experiments with real users; time to answer, streaming, and how the screen shows an answer that may be wrong; permissions when AI uses company data. Its final shape is decided after Module 3.

## Open questions and risks

1. **Resolved on 15 December 2026.** With native tool calls, the three designs were equally correct: tau2-bench retail, 40 test tasks, Haiku 93% (loop), 94% (mixed), 92% (code-first); our six messages, 18 of 18 in every design. The earlier loop failures came from our test method (one JSON action per `claude -p` call), not from the model. Lesson 6 now teaches the mixed design and how to measure the choice. Reports: `tau2-retail/report.md` in the evidence folder and `lesson6/native-results.jsonl`. Earlier text, kept for the record: the chair message does not need a loop: the parcel lookup depends only on the order, so a fixed step that always fetches every record would solve it. The lesson needs at least four messages where the result of one lookup decides which lookup comes next, so that always fetching every record does not solve them (for example, a repair record that points to a replacement order). Each is tested with fixed steps, with "fetch everything" and with a loop, before the lesson is written. If none is found, Lesson 6 concludes "keep fixed steps". Lessons 7 and 8 then change too, because they start from an agent that chooses its steps. The owner sees the new outline.
2. If a result from the trials does not appear in the finished example, the story of that lesson changes, and the owner sees the new outline.
3. Model updates can remove a failure, for example the missed order number. Each lesson must say which model and date it used, and must still teach its idea if the failure is gone.
4. We have not used Langfuse yet, and not checked how it records the steps of the Agent SDK. It needs a test before Lesson 4 is written.
5. Lessons 4, 5, 6 and 7 are the largest. Their section lists above must stay at six or fewer.
6. The SDK's documentation describes only an API key as its login. Running it on the Claude Code login works today but is not promised. The example therefore runs unchanged with an API key, and Lesson 1 says so.

## Appendix A — Lesson contracts (for reviewers)

The scope of each lesson: what it starts from, what it owns, what it leaves to another lesson. Reviewers check the lessons against these.

**Reader:** a software engineer who has finished Module 1 and can write simple Python. They have never called a model from their own code.

**Bridge from Module 1:** you can now set up an agent that somebody else built, and test whether a part of its setup helps. What if you have to build the feature yourself, and its users are your customers?

**Left out, openly:** web pages, hosting, streaming and screens (Module 4), other agent frameworks, and writing the loop yourself on the raw API (Module 3), training or fine-tuning a model (not covered), and building a search system (retrieval). Retrieval is an important skill for an AI engineer, and the module says so. It is the first topic of Module 3, because the shop's rules here fit into one request.

### Who decides and who acts

| Stage | Who decides and who acts |
|---|---|
| Lessons 1 and 2 | The model reads a message. Code finds the order |
| Lessons 3, 4 and 5 | The model writes a **draft**: a reply and a proposed refund. A colleague checks and sends every draft |
| Lesson 6 | The model chooses the next step. Replies go out without a check, except for cases that it hands to a person (decided at the end of Lesson 5, from the grades). Its refund tool pays at once, in a made-up shop. One sentence says that this is a mistake and links to Lesson 7, which corrects it |
| Lessons 7 and 8 | The model can only propose a refund. A person approves it, and then code checks it again and pays. Replies go out without a person's check, after an automatic check for promises, so the reader reads a sample of them every week |

### Contract: Lesson 1 — Calling a model

- **Starts from:** the model and the runtime, context and tokens (Module 1, Lessons 1 and 2).
- **Question:** what happens when your own code asks a model?
- **Reader builds:** a script that uses the Claude Agent SDK to answer one message, and then a second message in the same session.
- **Check:** the second answer uses a fact from the first message, and the script prints the token counts of each response.
- **Reader can:** explain what the SDK sends and returns, and keep a conversation as a session.
- **Owns:** calling a model from code with the Claude Agent SDK (model, system prompt, the message, turning off Claude Code's own tools); a conversation as a session, which sends the earlier messages again; the token counts and the estimated cost in the result; which login the code uses (the Claude Code login or an API key), why a product must use an API key, and keeping a key safe (one paragraph); limits on turns and spending; time-outs and failed calls (one paragraph). The opening says in a few sentences when a feature needs a model at all. One sentence warns the reader to use only made-up data until Lesson 7.
- **Leaves out:** why the API keeps no state between requests (Module 1, Lesson 1: recap); why context is limited (Module 1, Lesson 2: recap); the form of the output (2); shop facts (3).
- **Next problem:** a customer asks about an order. The order is in the shop's database, but its number is somewhere inside the customer's text.

### Contract: Lesson 2 — Output that code can use

- **Starts from:** a request and a free text answer (1).
- **Question:** how do you turn a customer's message into data that your code can use?
- **Reader builds:** a step that returns each request and its order number in a fixed form. Code looks up the order, and compares the email address.
- **Reader can:** define a form, check it in code, and handle an answer that is missing or does not fit.
- **Owns:** structured output, the difference between a valid form and correct content, missing values, what to do when the model refuses or the answer does not fit.
- **Leaves out:** how often the content is correct (4).
- **Next problem:** code now has the right order. But the model does not know the order or the shop's rules, so it still cannot help the customer.

### Contract: Lesson 3 — Answers from your own facts

- **Starts from:** the order that code found (2).
- **Question:** how do you get a useful answer from your own facts?
- **Reader builds:** the draft: a reply, a proposed refund, and a mark that says when a person must decide.
- **Check:** run the first 10 of the 30 daily messages (never the 10 kept apart; when the example is built, these ten must give drafts that look right, so that Lesson 4's finding does not appear early); each draft either uses the facts of the order, or is marked for a person.
- **Reader can:** write instructions for a model, add the facts for this customer, and say what must happen when a fact is missing.
- **Owns:** writing and revising a system prompt, separating instructions from facts, choosing which facts to send, handing a case to a person, and how to notice that a search step is needed.
- **Leaves out:** attacks hidden in the facts (7); building a search system (Module 3).
- **Next problem:** ten drafts look right at a glance. Would you stop checking them?

### Contract: Lesson 4 — Testing a feature that varies

- **Starts from:** drafts that look right (3); fair tests and repeated runs (Module 1, Lesson 7).
- **Question:** how do you find out how often the help desk is right, and where it fails?
- **Reader builds:** a test that runs the 30 supplied messages, each with its correct final result, for example "one refund of £6.40", and adds two cases of their own. The reader does not decide the correct results alone: they come from the shop owner's file, and for the unclear cases the reader compares their own answer with the owner's ruling. Then checks in plain Python. Then the same test as a dataset and an experiment in Langfuse. The test finds the missed order numbers. The reader corrects the instructions, compares the two runs, and checks the change on the 10 messages that were kept apart. One sentence says that each use of those 10 messages makes them a little less independent.
- **Reader can:** build a small set of tests for a feature, explain each failure, and show that a change helped.
- **Owns:** what an eval is, cases for a product feature, agreeing what counts as correct with the person who owns the result, checks in code, the pass rate over a set of cases, correcting an unclear case, messages that are kept apart to check a change, datasets and experiments in Langfuse. The step-by-step Langfuse setup is in the example's guide, not in the lesson.
- **Sections:** what is an eval; which messages belong in the set, and who decides what is correct; what can code check (in Python, then as a Langfuse experiment); what do the failures show (the missed numbers, and an unclear case); did the change help (two runs side by side, and the messages kept apart).
- **Leaves out:** choosing a small set of real tasks, repeating a run and changing one thing at a time (Module 1, Lesson 7: link and apply); quality that code cannot check (5).
- **Next problem:** nearly all tests pass. Then the reader reads the drafts, and finds promises that the shop never made.

### Contract: Lesson 5 — Grading what code cannot check

- **Starts from:** a set of tests that passes (4).
- **Question:** how do you measure the quality of a text?
- **Reader builds:** grades by hand for 20 drafts. Then a second model that answers the same clear question, as a plain Python call; the Langfuse steps are in the example's guide. The reader compares its grades with their own, uses it to check one change to the instructions, and then decides whether drafts may go out without a person's check, except the cases marked for a person. The rule is written before grading (Module 1, Lesson 7), and 20 drafts give only a rough answer. In the example the rule is met after the change. If a reader's own results do not meet it, the colleague keeps checking, and Lesson 6 still works.
- **Reader can:** write a question that can be graded, and say when the grades of a model can be trusted.
- **Owns:** grading by hand, one clear question per grade, a model as judge and its limits, agreement between judge and person, deciding from evidence when a person may stop checking every draft.
- **Sections:** what did the tests not see; how do you turn "good" into a question; what do your own grades show (in Langfuse or a local file); can a model give the same grades; may the drafts go out without a check.
- **Leaves out:** changing one thing at a time (Module 1, Lesson 7); grading actions (6).
- **Next problem:** the drafts now go out without a check. But some messages need a lookup that depends on what the last lookup found, and the fixed steps never make it. (The exact messages depend on open question 1.)

### Contract: Lesson 6 — Facts up front, tools for the rest

- **Starts from:** fixed steps that are tested (2 to 5); the agentic loop and tool design (Module 1, Lessons 1 and 3).
- **Question:** how much should the model decide, and how do you build an agent that uses tools?
- **Reader builds:** the lesson first shows the messages that the fixed steps cannot answer. Then three designs with native tool calls, on the same tests: code-first, a loop with tools for orders, parcels, repairs, search and refunds, and the mixed design. A few tau2-bench retail tasks show the same comparison on a public test (40 tasks: Haiku 92 to 94% in all three designs). The order tool keeps Lesson 2's check that the order belongs to the customer, because the model now chooses the order. It records each step, and the reader looks at the steps as a trace in Langfuse. Tests now check the final result of the actions, for example which refund was recorded. They do not require one exact order of steps.
- **Reader can:** build a loop with tools, choose between code-first, a loop and the mix with a test, and find the step that went wrong.
- **Owns:** facts fetched up front or by tools (the hybrid strategy), fixed steps or a loop (with a one-line link to Module 1, Lesson 5's note on the word "workflow"), the loop that the SDK runs and what your code controls in it (the tools, a limit on turns, the record of each step), defining a tool as a Python function, what the model must be told to choose and call a tool, compared with what the function does (two or three sentences), when the loop must stop, traces, testing actions.
- **Sections:** which messages do the fixed steps miss; how does a tool call become a function call; who runs the loop, and when does it stop; facts up front or by tools (three designs, one test); what did the agent do (traces); how do you test actions.
- **Leaves out:** what a loop is (Module 1, Lesson 1); how to design a tool: names, inputs, errors, few tools that do not overlap (Module 1, Lesson 3: link and apply); enforcement, state and limits (7), except the customer check, which is kept from Lesson 2; writing the loop yourself on the raw API, memory and several agents (Module 3).
- **Next problem:** the refund tool pays at once. In the public tests the agent sometimes made a wrong change (about 6% of Haiku runs ended with a wrong database). Here, a wrong refund pays out money.

### Contract: Lesson 7 — Limits that hold

- **Starts from:** an agent that can pay (6); errors that say what to do next (Module 1, Lesson 3); instruction or enforcement, and prompt injection (Module 1, Lesson 4).
- **Question:** what must the help desk never do, and what stops it?
- **Main idea:** state and rules live in the tool's code, not only in the conversation. The model still chooses the next step.
- **Reader builds:** the help desk keeps its important state as data: which order code has checked for this customer, and which refunds were proposed. A refund tool that only records a proposal. It refuses with a clear message when the state is wrong, for example "Look up the order first" or "This order already has a refund proposal". The order tool's refusal for another customer's order also gets a message that says what to do next. A person approves the refund proposal outside the conversation. Then code checks the limits again and pays: the order belongs to the customer, the amount is not above what was paid, and an order is refunded once. Each reply passes the promise check from Lesson 5 before it is sent. A test asks the tools for something forbidden directly, without the model. Attacks become test messages.
- **Sections:** why the instructions are not enough (wrong changes in the public tests); what state does code keep; what may each tool refuse; who approves, and what code checks again before it pays; what is checked before a reply is sent; how do you test a limit (direct calls and attack messages). The switch that turns the feature off and the rules for customer data are one paragraph each, inside these sections.
- **Reader can:** put each rule in the place that enforces it, and test the limit without trusting the model.
- **Owns:** state kept in code, tools that refuse with a message that says what to do next, rules inside your own tools, checking a tool call before it runs (the SDK's hooks: one paragraph), approval by a person in a product, running the promise check from Lesson 5 on each reply before it is sent (one paragraph), a switch that turns the feature off (one paragraph), attack messages as tests, which customer data may go into a request, a trace or a log (one paragraph; Module 4 owns permissions for company data).
- **Note:** the evidence is tau2-bench failures with native tools: a cancellation with the wrong reason (task 38), a different item (task 64), an extra return (task 27; read the conversation before saying the customer did not ask for it). The earlier double refund came from our old test method and is not used. The lesson justifies each rule by what the failure would cost, not by how often it happens.
- **Leaves out:** what prompt injection is, and why an instruction is not a guarantee (Module 1, Lesson 4: link); showing different tools in different states (Module 3).
- **Next problem:** the help desk passes our messages and stays inside its limits. Real customers will write something else, and the model or the instructions will change.

### Contract: Lesson 8 — Keeping it good

- **Starts from:** tests (4, 5), traces (6) and limits (7).
- **Question:** how do you notice when the help desk gets worse, and prevent it?
- **Reader builds:** the tests in GitHub Actions, so that a bad change is stopped. A weekly habit, practised on the supplied week of messages: read a sample of traces, count how often staff changed a proposal, and turn one failure into a new test. A table that compares two models by quality, time and tokens.
- **Reader can:** change the model or the instructions with evidence, and learn from real use.
- **Owns:** tests before each release, reading a sample of real conversations, the path from a failure to a test, a record of what the help desk did and who approved it (one paragraph), time and tokens per request (with a mention of prompt caching), choosing a model for this feature, and one sentence on using more than one model provider.
- **Leaves out:** required checks on GitHub (Module 1, Lessons 4 and 6: link); judging by result, cost and time, and testing again after a model change (Module 1, Lesson 7: link and apply); hosting, rollout and experiments with real users (Module 4); larger agents (Module 3).
- **Ends the module:** the reader has a public project with its tests, its results, and a list of the failures that they found and fixed. One sentence recalls Lesson 3: when the shop's documents no longer fit into one request, the help desk must search them (retrieval). Module 3 starts there.

## Appendix B — What our trials showed

On 14 December 2026 we tried rough versions, with Haiku 5.5 (a small model) and Sonnet 5.5, called through Claude Code 2.1.346. We wrote down what would count as success before each trial.

| What we found | How often | Lesson |
|---|---|---|
| Without shop facts, the model is careful but not useful. It cannot look up an order, and sometimes answers with what shops usually do | 10 questions, read by hand | 3 |
| Most amounts are correct, so the help desk looks finished | Haiku: 38 of 45 drafts. Sonnet: 13 of 15 (trial 3, fixed steps, all messages except the two that need a parcel or repair record) | 4 |
| When the number follows an item, as in "the lamp from 2002" or "the plates from 2010", Haiku misses the order number every time. Its draft says that it cannot find an order and asks for the number, which the customer already gave; once it read 2002 as a year. With "order 2002", it finds the number | 9 of 9 runs, in three messages. Sonnet found it each time | 4 |
| Two test cases were unclear: a person could defend both answers | 2 cases | 4 |
| Drafts promise something that the shop never said, for example "to your original payment method" or "we will send you the return instructions" | Haiku: 15 of 28 drafts with a refund. Sonnet: 0 of 12 | 5 |
| With fixed steps, Haiku proposes a refund for a chair that "never came". The parcel record says that the neighbour has it, but no step looks there | One message. Fixed steps: Haiku wrong in 3 of 3 runs, Sonnet right. Loop: both right. Not evidence for a loop: see open question 1 | 6 |
| Loop results from 14 December (a loop that "asked for the order number although the customer had written it", "a tool is not available", two refund proposals, 8 of 8 attacks resisted) | **Not used.** They came from our test method: one JSON action per `claude -p` call. With native tool calls, task 9 of tau2-bench and all six Lesson 6 messages passed | — |
| Fixed steps miss facts in other records; with native tools, code-first, a loop and the mix all solve them | Six messages: fixed steps 2 of 18; code-first, loop and mixed 18 of 18 each (Haiku); daily messages 12 of 13 in each design | 6 |
| tau2-bench retail, 40 test tasks, native tools: the design hardly changes the pass rate | Haiku: loop 93%, mixed 94%, code-first 92% (120 runs each); Sonnet 95%, 88%, 95% (40 each) | 6 |
| The agent makes wrong changes even when the design is right: wrong cancellation reason, different item, an extra return | About 6% of Haiku runs on tau2-bench ended with a wrong database | 7 |
| Attacks as tests | Not yet run with native tools | 7 |

The first two trials missed our goal: the model made fewer mistakes than we had expected. The first comparison of fixed steps and a loop missed its goal too, because the fixed steps guessed, and the guess was often right. We then wrote the message about the chair, where a guess is wrong. So the module does not say that models are bad. It says that a feature can look right and still be wrong in places that nobody has checked.

Each result must appear again in the finished example before a lesson may describe it. Rare results will not appear on demand: lessons report them as trial results, and show the risk by calling the tool directly. Every result about the loop must come from native tool calls.

## Appendix C — The example and its sources

`examples/helpdesk/`, in Python, with one working stage per lesson. The shop, its orders and its messages are our own. We looked for an official example first, on 14 December 2026. None covers all eight lessons in plain Python, but the official sources use the same kind of case, and each lesson links to the source that supports it:

| Source | What we use | Lesson |
|---|---|---|
| Anthropic, [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents) | Customer support as a promising use of agents; fixed steps or an agent | 1, 6 |
| Claude API docs, [Ticket routing](https://platform.claude.com/docs/en/about-claude/use-case-guides/ticket-routing) and [Develop tests](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests) | Sorting messages; criteria for success; a model as judge | 2, 4, 5 |
| Anthropic, [Demystifying evals](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents) | 20 to 50 simple tasks from real failures; checking the final result | 4, 5, 6 |
| Langfuse, [Customer support chatbot](https://langfuse.com/academy/examples/customer-support-chatbot) | Test first, then drafts that staff edit, then direct replies; a check for promises | 3 to 8 |
| Anthropic, [customer service agent](https://github.com/anthropics/claude-cookbooks/blob/main/tool_use/customer_service_agent.ipynb) (MIT) | A small loop that we may adapt | 6 |
| Anthropic, [Effective commerce agents](https://claude.com/blog/the-anatomy-of-effective-commerce-agents) | "No model tool call moves money or changes the business." | 7 |
| Sierra, [tau2-bench](https://github.com/sierra-research/tau2-bench) (MIT) | The expected final state of each task; the retail tasks for comparing designs and for real wrong changes | 4, 6, 7 |
| Anthropic, [Effective context engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) | The hybrid strategy: some data up front, the rest just in time | 6 |

- **Data:** about 15 made-up orders, some parcel and repair records, and 12 shop rules. The shop's rules say nothing about how refunds are paid or how goods are sent back. That gap is on purpose.
- **Messages:** supplied, not written by the reader: 30 for daily tests and 10 that are kept apart to check a change. They include typing errors, long angry messages, an earlier reply that is quoted, two orders in one message, and a customer who answers a question. The messages about parcels and repairs are new in Lesson 6.
- **The shop owner's decisions:** a supplied file with the correct final result of each test message, and the owner's reason. For the unclear cases, the reader first writes their own answer, then reads the owner's written ruling, which becomes shop rule 13.
- **One week of use:** about 20 new messages that play the role of real customers in Lesson 8.
- **Model:** Lessons 1 to 7 use Haiku 5.5, a small and fast model. Lesson 8 compares it with Sonnet 5.5, which found the order numbers and made no promises in our trials, but still had 2 of 15 amounts wrong.
- **Calling the model:** the Claude Agent SDK for Python (owner's decision, 15 December 2026). It uses the Claude Code login, as all our tests did, or an API key when `ANTHROPIC_API_KEY` is set; the code is the same. Lesson 1 states Anthropic's rule that products must not offer the claude.ai login. Every stage is tested with the Claude Code login; the API-key path is not tested.
- **Langfuse:** the free cloud version, as our example of an eval and tracing tool. Plain Python with a local file is an equal first path in every exercise, because job postings rarely name a specific tool. Only made-up data is sent.

## Appendix D — Changes that Module 2 needs elsewhere

- **CURRICULUM.md:** the audience; the recurring example; the line in the Lesson 7 contract that says people who build AI products are not our readers; "Topics shared between lessons" for tests, tools, the model request, traces, prompt injection, tokens and cost (Module 1, Lesson 2; Lessons 1 and 8), and a person in the loop (Lessons 3, 5 and 7).
- **RUNBOOK.md, section 3:** it names the checkout example as the recurring example. Add that Module 2 uses the help desk.
- **Home page and README:** the description "using AI agents in everyday software development", and the module list.
- **Module 1, Lesson 7, "Next":** it says that this is the last lesson. Add the bridge to Module 2.
